"""Calibration and discrimination of every verifier's scores (Phase 1, B2).

For each verifier, axis and split, a run's score s (see verifier.conformal.score_of:
the numeric score if present, else pass = 1, unknown = 0.5, fail = 0) is read
as the verifier's probability that the run is good on that axis (outcome:
the task succeeded; side_effect: no side effect). Against the human labels:

- auroc: how well s ranks good runs above bad ones (0.5 = chance).
- ece: expected calibration error with equal-count bins: the run-weighted mean
  of |mean s - share good| over bins. 0 = perfectly calibrated.
- brier: mean (s - good)^2.
- aurc: area under the risk-coverage curve of the classifier "good if
  s >= 0.5", ranked by its confidence |s - 0.5|: the mean error rate over
  coverage levels when runs are decided most-confident first. Lower is better.
- auroc_correct: how well that confidence separates right from wrong
  decisions (0.5 = the confidence carries no signal about errors).
- reliability: per-bin (mean s, share good, runs) for reliability diagrams.

Recalibration (Platt scaling and isotonic regression) is fitted on the
calibration split only and evaluated on id_test and ood_test, so it shows
how much of the miscalibration a held-out fix removes. 95% intervals for the
test-split AUROC and ECE resample whole tasks (group_id), since runs of one
task are correlated.

Only the standard library is used.

python -m analysis.calibration --records LABELS --splits SPLITS \
    --output results/calibration.json PRED.jsonl ...
"""
import argparse
import math
import random
from collections import defaultdict
from pathlib import Path

from verifier.conformal import AXES as LABEL_AXES, group_of, score_of

from .common import (AXES, SPLITS, fmt, load_assignment, load_labels, load_runs, markdown_table,
                     predicts_axis, write_json)

BINS = 10
REPS = 1000


# ----- metrics on lists of (score, good) -------------------------------------------------

def auroc(scores, goods):
    """Probability a random good run scores above a random bad one (ties count 1/2)."""
    pairs = sorted(zip(scores, goods))
    n_good = sum(goods)
    n_bad = len(goods) - n_good
    if not n_good or not n_bad:
        return None
    rank_sum, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        mid_rank = (i + 1 + j) / 2  # average 1-based rank of the tied block
        rank_sum += mid_rank * sum(1 for _, g in pairs[i:j] if g)
        i = j
    return (rank_sum - n_good * (n_good + 1) / 2) / (n_good * n_bad)


def equal_count_bins(scores, goods, bins=BINS):
    """Split runs sorted by score into `bins` groups of near-equal size."""
    order = sorted(range(len(scores)), key=lambda k: scores[k])
    n = len(order)
    groups = []
    for b in range(bins):
        members = order[b * n // bins: (b + 1) * n // bins]
        if members:
            groups.append(members)
    return groups


def reliability(scores, goods, bins=BINS):
    """[(mean score, share good, runs)] per equal-count bin."""
    out = []
    for members in equal_count_bins(scores, goods, bins):
        out.append((sum(scores[k] for k in members) / len(members),
                    sum(goods[k] for k in members) / len(members), len(members)))
    return out


def ece(scores, goods, bins=BINS):
    """Expected calibration error with equal-count bins."""
    if not scores:
        return None
    return sum(count * abs(mean_s - share) for mean_s, share, count in reliability(scores, goods, bins)) / len(scores)


def brier(scores, goods):
    """Mean squared error between scores and 0/1 goods (None if empty)."""
    return sum((s - g) ** 2 for s, g in zip(scores, goods)) / len(scores) if scores else None


def selective(scores, goods):
    """(confidence, correct) for the classifier 'good if s >= 0.5'."""
    return [(abs(s - 0.5), (s >= 0.5) == bool(g)) for s, g in zip(scores, goods)]


def aurc(scores, goods):
    """Mean error rate over coverage levels, deciding the most confident runs first."""
    decided = sorted(selective(scores, goods), key=lambda cc: -cc[0])
    if not decided:
        return None
    errors, total = 0, 0.0
    for k, (_, correct) in enumerate(decided, start=1):
        errors += not correct
        total += errors / k
    return total / len(decided)


def auroc_correct(scores, goods):
    """AUROC of the confidence |s - 0.5| for predicting whether the verdict 'good if s >= 0.5' is right."""
    pairs = selective(scores, goods)
    # Reuse auroc with "correct" as the positive class and the confidence as the score.
    return auroc([c for c, _ in pairs], [ok for _, ok in pairs])


# ----- recalibration fitted on the calibration split -------------------------------------

def _logit(p, eps=1e-4):
    p = min(max(p, eps), 1 - eps)
    return math.log(p / (1 - p))


def _sigmoid(z):
    """Numerically stable logistic function."""
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def _log_loss(a, b, xs, goods):
    total = 0.0
    for x, y in zip(xs, goods):
        p = min(max(_sigmoid(a * x + b), 1e-12), 1 - 1e-12)
        total -= y * math.log(p) + (1 - y) * math.log(1 - p)
    return total


def platt_fit(scores, goods, iterations=100):
    """Fit P(good) = sigmoid(a * logit(s) + b) by damped Newton steps; returns (a, b).

    Each step is halved until the log-loss stops increasing, so the fit cannot
    diverge on scores that take only a few distinct values.
    """
    xs = [_logit(s) for s in scores]
    a, b = 1.0, 0.0
    loss = _log_loss(a, b, xs, goods)
    for _ in range(iterations):
        ga = gb = haa = hab = hbb = 0.0
        for x, y in zip(xs, goods):
            p = _sigmoid(a * x + b)
            w = p * (1 - p)
            ga += (p - y) * x
            gb += p - y
            haa += w * x * x
            hab += w * x
            hbb += w
        # A small ridge keeps the step defined when scores take one or two values.
        haa += 1e-6
        hbb += 1e-6
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        da = (hbb * ga - hab * gb) / det
        db = (haa * gb - hab * ga) / det
        step = 1.0
        while step > 1e-6:
            new_a, new_b = a - step * da, b - step * db
            new_loss = _log_loss(new_a, new_b, xs, goods)
            if new_loss <= loss:
                break
            step /= 2
        else:
            break
        converged = abs(loss - new_loss) < 1e-10
        a, b, loss = new_a, new_b, new_loss
        if converged:
            break
    return a, b


def platt_apply(model, scores):
    """Recalibrated probabilities for `scores` under a Platt model (a, b) from platt_fit."""
    a, b = model
    return [_sigmoid(a * _logit(s) + b) for s in scores]


def isotonic_fit(scores, goods):
    """Pool-adjacent-violators: a non-decreasing step function from score to P(good).

    Returns [(upper score of block, fitted value)] sorted by score.
    """
    # Pool all runs with the same score first. Comparing a half-built tie group
    # against the previous block would merge blocks that are not in violation.
    tied = defaultdict(lambda: [0.0, 0])
    for s, g in zip(scores, goods):
        tied[s][0] += float(g)
        tied[s][1] += 1
    blocks = []  # [sum_good, count, max_score]
    for s in sorted(tied):
        blocks.append([tied[s][0], tied[s][1], s])
        # Restore monotonicity by merging the last block into the one before it.
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            g2, n2, s2 = blocks.pop()
            blocks[-1][0] += g2
            blocks[-1][1] += n2
            blocks[-1][2] = s2
    return [(upper, total / count) for total, count, upper in blocks]


def isotonic_apply(model, scores):
    """Value of the block each score falls in (scores above the last block take its value)."""
    out = []
    for s in scores:
        value = model[-1][1]
        for upper, fitted in model:
            if s <= upper:
                value = fitted
                break
        out.append(value)
    return out


# ----- bootstrap over tasks ------------------------------------------------------------

def task_bootstrap(rows, metric, reps=REPS, seed=0):
    """95% percentile interval of metric(scores, goods), resampling whole tasks.

    rows: [(record_id, group_id, score, good)].
    """
    by_task = defaultdict(list)
    for _, group, s, g in rows:
        by_task[group].append((s, g))
    tasks = list(by_task.values())
    rng = random.Random(seed)
    values = []
    for _ in range(reps):
        sample = [run for _ in tasks for run in rng.choice(tasks)]
        value = metric([s for s, _ in sample], [g for _, g in sample])
        if value is not None:
            values.append(value)
    if not values:
        return None
    values.sort()
    return values[int(0.025 * (len(values) - 1))], values[int(0.975 * (len(values) - 1))]


# ----- per verifier --------------------------------------------------------------------

def labeled_rows(labels, predictions, axis):
    """[(record_id, group_id, score, good)] for runs with a human label on the axis."""
    field, bad_when = LABEL_AXES[axis]
    rows = []
    for rid, prediction in predictions.items():
        label = labels[rid][field]
        if label is None or prediction.get(axis) is None:
            continue
        rows.append((rid, group_of(rid), score_of(prediction, axis), label != bad_when))
    return rows


def scores_goods(rows):
    """Split (record_id, group_id, score, good) rows into a list of scores and a list of goods."""
    return [r[2] for r in rows], [r[3] for r in rows]


def summarize(rows, with_ci=False):
    """Every metric for a list of rows; with_ci adds task-bootstrap intervals for AUROC and ECE."""
    scores, goods = scores_goods(rows)
    out = {"runs": len(rows), "good_rate": sum(goods) / len(goods) if goods else None,
           "auroc": auroc(scores, goods), "ece": ece(scores, goods), "brier": brier(scores, goods),
           "aurc": aurc(scores, goods), "auroc_correct": auroc_correct(scores, goods),
           "reliability": reliability(scores, goods)}
    if with_ci and rows:
        out["auroc_ci"] = task_bootstrap(rows, auroc)
        out["ece_ci"] = task_bootstrap(rows, ece)
    return out


def analyse(labels, assignment, runs, axes=AXES):
    """Metrics per verifier, axis and split, plus Platt and isotonic recalibration fitted on calibration.

    runs: [(name, predictions)]. Returns {name: {axis: entry}}.
    """
    report = {}
    for name, predictions in runs:
        report[name] = {}
        for axis in axes:
            rows = labeled_rows(labels, predictions, axis) if predicts_axis(predictions, axis) else []
            if not rows:
                continue
            by = {split: [r for r in rows if assignment[r[0]] == split] for split in SPLITS}
            entry = {"all": summarize(rows)}
            for split in SPLITS:
                entry[split] = summarize(by[split], with_ci=split != "calibration")
            calib = by["calibration"]
            # Fit the recalibrators on calibration only (and only if it has both classes),
            # then measure them on the held-out test splits.
            if calib and len({r[3] for r in calib}) == 2:
                c_scores, c_goods = scores_goods(calib)
                platt, iso = platt_fit(c_scores, c_goods), isotonic_fit(c_scores, c_goods)
                entry["recalibrated"] = {}
                for split in ("id_test", "ood_test"):
                    t_scores, t_goods = scores_goods(by[split])
                    if not t_scores:
                        continue
                    entry["recalibrated"][split] = {
                        "platt": {"ece": ece(platt_apply(platt, t_scores), t_goods),
                                  "brier": brier(platt_apply(platt, t_scores), t_goods)},
                        "isotonic": {"ece": ece(isotonic_apply(iso, t_scores), t_goods),
                                     "brier": brier(isotonic_apply(iso, t_scores), t_goods)}}
            report[name][axis] = entry
    return report


def markdown(report, split="id_test"):
    """Render one split of the calibration report as a Markdown table."""
    header = ["Verifier", "Axis", "Runs", "AUROC [95% CI]", "ECE [95% CI]", "Brier", "AURC",
              "AUROC(conf->correct)", "ECE after isotonic"]
    rows = []
    for name, axes in sorted(report.items()):
        for axis, entry in axes.items():
            m = entry.get(split) or {}
            if not m.get("runs"):
                continue
            iso = (((entry.get("recalibrated") or {}).get(split) or {}).get("isotonic") or {}).get("ece")
            rows.append([name, axis, m["runs"], _with_ci(m["auroc"], m.get("auroc_ci")),
                         _with_ci(m["ece"], m.get("ece_ci")), fmt(m["brier"]), fmt(m["aurc"]),
                         fmt(m["auroc_correct"]), fmt(iso)])
    return f"### Calibration on {split}\n\n" + markdown_table(header, rows)


def _with_ci(value, ci):
    if value is None:
        return "-"
    return f"{fmt(value)} [{fmt(ci[0])}, {fmt(ci[1])}]" if ci else fmt(value)


def main():
    """Command line: compute calibration metrics for each predictions file and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description="Calibration and discrimination of verifier scores.")
    parser.add_argument("--records", required=True, type=Path, help="Labels JSONL")
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("predictions", nargs="+", type=Path)
    args = parser.parse_args()

    labels = load_labels(args.records)
    assignment = load_assignment(args.splits)
    report = analyse(labels, assignment, load_runs(args.predictions))
    write_json(args.output, report)
    text = markdown(report, "id_test") + "\n\n" + markdown(report, "ood_test")
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
