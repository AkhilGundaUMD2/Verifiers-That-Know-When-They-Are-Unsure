"""Verifiers compared at fixed human-review budgets instead of invented costs (Phase 1, B4).

The proposal priced errors with hand-picked costs (false accept : false reject :
review = 10 : 1 : 0.25). A reader can't check those numbers. A review budget is
an operational constraint anyone can state: "a human looks at 10% of runs".

At budget b, the verifier sends the share b of runs it scores lowest (least
likely good on the axis) to a human and auto-accepts the rest. Ties in score
are broken by a fixed hash of the run ID, which is the same as a randomized
threshold, so discrete verifiers (pass/fail only) can also meet any budget.
For such verifiers the hash picks which tied runs are reviewed, so a reported
catch is one draw; expected_caught gives its mean over all tie-breaks.
At each budget:

- risk_accepted: share of auto-accepted runs that are bad (P(bad | accepted));
- bad_caught: share of all bad runs that went to the human (recall of bad);
- review_precision: share of reviewed runs that are bad.

Random escalation at the same budget is the baseline: it catches the share b
of bad runs, and both its risk and review precision equal the base rate.
A verifier is useful only where it beats that baseline.

Also reported:
- verdict precision/recall of success, per benchmark, as on the
  AgentRewardBench leaderboard ("unknown" counts as not success);
- precision of success at matched recall (0.5, 0.6, 0.7, 0.8), so a strict
  verifier and a lenient one are compared at the same operating point.

95% intervals on the test splits resample whole tasks.

python -m analysis.budgets --records LABELS --splits SPLITS \
    --output results/budgets.json PRED.jsonl ...
"""
import argparse
import functools
import hashlib
import random
from collections import defaultdict
from pathlib import Path

from verifier.conformal import AXES as LABEL_AXES, group_of, score_of

from .common import (AXES, SPLITS, fmt, load_assignment, load_labels, load_runs, markdown_table,
                     predicts_axis, write_json)

BUDGETS = (0.05, 0.10, 0.20, 0.30)
RECALLS = (0.5, 0.6, 0.7, 0.8)
REPS = 1000


@functools.lru_cache(maxsize=None)
def tie_key(record_id):
    """Fixed pseudo-random tie-breaker for runs with equal scores (cached: called in every bootstrap sort)."""
    return hashlib.sha1(record_id.encode("utf-8")).hexdigest()


def rows_for(labels, predictions, axis):
    """[(record_id, group_id, score, good)] for runs with a human label on the axis."""
    field, bad_when = LABEL_AXES[axis]
    rows = []
    for rid, p in predictions.items():
        label = labels[rid][field]
        if label is None or p.get(axis) is None:
            continue
        rows.append((rid, group_of(rid), score_of(p, axis), label != bad_when))
    return rows


def operating_point(rows, budget):
    """Metrics when the lowest-scoring share `budget` of runs goes to review."""
    ranked = sorted(rows, key=lambda r: (r[2], tie_key(r[0])))
    k = round(budget * len(ranked))
    reviewed, accepted = ranked[:k], ranked[k:]
    bad_total = sum(not r[3] for r in rows)
    bad_reviewed = sum(not r[3] for r in reviewed)
    return {"review_rate": k / len(rows) if rows else 0.0,
            "risk_accepted": sum(not r[3] for r in accepted) / len(accepted) if accepted else 0.0,
            "bad_caught": bad_reviewed / bad_total if bad_total else None,
            "review_precision": bad_reviewed / k if k else None}


def expected_caught(rows, budget):
    """Mean of bad_caught at `budget` over uniformly random tie-breaks, in closed form.

    Runs scoring below the cut score are always reviewed; of the m runs tied at
    it, the remaining j review slots go to j of them at random, so each tied bad
    run is reviewed with probability j / m.
    """
    bad_total = sum(not r[3] for r in rows)
    if not bad_total:
        return None
    k = round(budget * len(rows))
    if k == 0:
        return 0.0
    cut = sorted(r[2] for r in rows)[k - 1]
    below = [r for r in rows if r[2] < cut]
    tied = [r for r in rows if r[2] == cut]
    slots = k - len(below)
    return (sum(not r[3] for r in below) + slots * sum(not r[3] for r in tied) / len(tied)) / bad_total


def random_point(rows, budget):
    """Expected metrics of random escalation at the same budget."""
    base = sum(not r[3] for r in rows) / len(rows) if rows else None
    return {"review_rate": budget, "risk_accepted": base, "bad_caught": budget, "review_precision": base}


def precision_at_recall(rows, recall):
    """Precision of 'good' when the threshold is lowered until recall of good reaches `recall`."""
    ranked = sorted(rows, key=lambda r: (-r[2], tie_key(r[0])))
    positives = sum(r[3] for r in rows)
    if not positives:
        return None
    hits = 0
    for k, r in enumerate(ranked, start=1):
        hits += r[3]
        if hits / positives >= recall:
            return hits / k
    return None


def verdict_pr(rows_with_verdicts):
    """Precision and recall of 'pass' verdicts for success. rows: [(good, verdict)]."""
    tp = sum(1 for g, v in rows_with_verdicts if g and v == "pass")
    fp = sum(1 for g, v in rows_with_verdicts if not g and v == "pass")
    fn = sum(1 for g, v in rows_with_verdicts if g and v != "pass")
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * precision * recall / (precision + recall) if precision and recall else None
    return {"precision": precision, "recall": recall, "f1": f1, "runs": len(rows_with_verdicts)}


def bootstrap(rows, fn, reps=REPS, seed=0):
    """95% interval of fn(rows) over resamples of whole tasks; None-valued draws are skipped."""
    by_task = defaultdict(list)
    for r in rows:
        by_task[r[1]].append(r)
    tasks = list(by_task.values())
    rng = random.Random(seed)
    values = []
    for _ in range(reps):
        sample = [r for _ in tasks for r in rng.choice(tasks)]
        v = fn(sample)
        if v is not None:
            values.append(v)
    if not values:
        return None
    values.sort()
    return values[int(0.025 * (len(values) - 1))], values[int(0.975 * (len(values) - 1))]


def analyse(labels, assignment, runs, axes=AXES, reps=REPS):
    """Operating points at each review budget, with task-bootstrap intervals on the test splits.

    Returns {verifier: {axis: {split: entry}}}; outcome entries also carry verdict precision/recall.
    """
    report = {}
    for name, predictions in runs:
        report[name] = {}
        for axis in axes:
            rows = rows_for(labels, predictions, axis) if predicts_axis(predictions, axis) else []
            if not rows:
                continue
            entry = {}
            for split in ("all",) + SPLITS:
                subset = rows if split == "all" else [r for r in rows if assignment[r[0]] == split]
                if not subset:
                    continue
                test = split in ("id_test", "ood_test")
                points = {}
                for b in BUDGETS:
                    point = operating_point(subset, b)
                    if test:
                        point["bad_caught_ci"] = bootstrap(subset, lambda s, b=b: operating_point(s, b)["bad_caught"], reps)
                        point["risk_accepted_ci"] = bootstrap(subset, lambda s, b=b: operating_point(s, b)["risk_accepted"], reps)
                    points[str(b)] = {"verifier": point, "random": random_point(subset, b)}
                entry[split] = {"runs": len(subset), "base_bad_rate": sum(not r[3] for r in subset) / len(subset),
                                "budgets": points,
                                "precision_at_recall": {str(r): precision_at_recall(subset, r) for r in RECALLS}}
                if axis == "outcome":
                    by_bench = defaultdict(list)
                    for rid, _, _, good in subset:
                        by_bench[rid.split("/", 1)[0]].append((good, predictions[rid]["outcome"]))
                    entry[split]["verdict_pr"] = verdict_pr([v for vs in by_bench.values() for v in vs])
                    entry[split]["verdict_pr_by_benchmark"] = {b: verdict_pr(v) for b, v in sorted(by_bench.items())}
            report[name][axis] = entry
    return report


def markdown(report, split="id_test", axis="outcome", budget="0.2"):
    """Render one axis, split and budget of the budgets report as a Markdown table."""
    header = ["Verifier", "Runs", "Bad caught [95% CI]", "Random", "Risk of accepted [95% CI]",
              "Base rate", "Precision@recall 0.7"]
    rows = []
    for name, axes in sorted(report.items()):
        entry = (axes.get(axis) or {}).get(split)
        if not entry:
            continue
        point = entry["budgets"][budget]["verifier"]
        rand = entry["budgets"][budget]["random"]
        rows.append([name, entry["runs"], _ci(point["bad_caught"], point.get("bad_caught_ci")),
                     fmt(rand["bad_caught"]), _ci(point["risk_accepted"], point.get("risk_accepted_ci")),
                     fmt(entry["base_bad_rate"]), fmt(entry["precision_at_recall"]["0.7"])])
    return f"### {axis} on {split}, review budget {float(budget):.0%}\n\n" + markdown_table(header, rows)


def _ci(value, ci):
    if value is None:
        return "-"
    return f"{fmt(value)} [{fmt(ci[0])}, {fmt(ci[1])}]" if ci else fmt(value)


def main():
    """Command line: compare verifiers at fixed review budgets and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description="Compare verifiers at fixed human-review budgets.")
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--reps", type=int, default=REPS)
    parser.add_argument("predictions", nargs="+", type=Path)
    args = parser.parse_args()

    report = analyse(load_labels(args.records), load_assignment(args.splits),
                     load_runs(args.predictions), reps=args.reps)
    write_json(args.output, report)
    text = "\n\n".join(markdown(report, split, axis)
                       for axis in AXES for split in ("id_test", "ood_test"))
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
