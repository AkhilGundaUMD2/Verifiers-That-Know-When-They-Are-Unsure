"""Certify an auto-accept threshold on P(bad | accepted), with tasks as the unit (Phase 1, B3).

Policy for one axis: auto-accept a run when its score s >= lambda; send the
rest to a human. A reader asks "of the runs the verifier auto-accepted, how
many were actually bad?", which is the conditional risk

    R(lambda) = P(bad | s >= lambda),

not the joint rate P(accepted and bad) that verifier.conformal (CRC, LTT)
controls. This module picks lambda so that R(lambda) <= alpha with confidence
1 - delta, three ways, and checks which of them hold up when runs cluster by
task (several agents attempt each task, so their runs are correlated):

- naive_cp: a one-sided Clopper-Pearson upper bound on the error rate of the
  accepted calibration runs, treating runs as independent. Expected to be
  overconfident when runs cluster (Gan et al., 2026, arXiv 2609.34320).
- task_cp: the same bound on one run drawn at random from each calibration
  task. Tasks are exchangeable, so this is valid, at the cost of discarding
  the other runs.
- taskboot: the (1 - delta) quantile of the accepted-run error rate over
  bootstrap resamples of whole tasks (Gan et al.'s TaskBoot). Not exact, but
  uses every run and respects clustering.

All three walk the thresholds from strictest to most lenient and stop at the
first one whose bound exceeds alpha (fixed-sequence testing, as in Learn then
Test and Trust or Escalate), so no multiple-testing correction is needed.
The walk starts at the first threshold that accepts at least
min_accepted(alpha, delta) = ceil(log delta / log(1 - alpha)) runs, the fewest
for which even zero errors could pass (29 at alpha 0.1, delta 0.05). Stricter
thresholds would fail at once and end the walk with nothing certified. This
start depends only on the scores, never the labels, so it keeps the guarantee.

resplit() repeats the whole procedure on many random task-level half splits
of the in-distribution tasks and reports how often the realized test risk
exceeds alpha, next to the coverage (share of runs auto-accepted). CRC and
LTT from verifier.conformal are run through the same splits for comparison,
on both their own (joint) target and the conditional risk.

Only the standard library is used.

python -m verifier.certify --records LABELS --splits SPLITS --axis outcome \
    --alpha 0.1 --delta 0.05 --output results/certify.json PRED.jsonl ...
"""
import argparse
import json
import math
import random
from pathlib import Path

from .conformal import INF, build_tasks, crc_threshold, empirical_risk, ltt_threshold

GRID = 100          # at most this many candidate thresholds (quantiles of calibration scores)
BOOT_REPS = 200     # TaskBoot resamples per fit


# ----- exact binomial bound ------------------------------------------------------------

def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p), summed in log space for large n."""
    if k < 0:
        return 0.0
    if k >= n or p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0
    log_p, log_q = math.log(p), math.log1p(-p)
    total = 0.0
    for i in range(k + 1):
        log_term = (math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                    + i * log_p + (n - i) * log_q)
        total += math.exp(log_term)
    return min(total, 1.0)


def cp_upper(k, n, delta):
    """One-sided (1 - delta) Clopper-Pearson upper bound for k errors in n trials."""
    if n == 0 or k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > delta:
            lo = mid
        else:
            hi = mid
    return hi


# ----- thresholds and risks ------------------------------------------------------------

def grid(tasks, size=GRID):
    """Candidate thresholds, strictest first: up to `size` quantiles of the scores."""
    scores = sorted({s for runs in tasks.values() for s, _ in runs}, reverse=True)
    if len(scores) <= size:
        return scores
    step = (len(scores) - 1) / (size - 1)
    return sorted({scores[round(i * step)] for i in range(size)}, reverse=True)


def counts(runs, lam):
    """(accepted, bad among accepted) for one list of (score, bad) runs."""
    accepted = [bad for s, bad in runs if s >= lam]
    return len(accepted), sum(accepted)


def conditional_risk(tasks, lam):
    """Share of bad runs among accepted runs (0 when nothing is accepted)."""
    accepted = errors = 0
    for runs in tasks.values():
        a, e = counts(runs, lam)
        accepted += a
        errors += e
    return errors / accepted if accepted else 0.0


def coverage(tasks, lam):
    """Share of runs auto-accepted."""
    runs = [s for task in tasks.values() for s, _ in task]
    return sum(s >= lam for s in runs) / len(runs) if runs else 0.0


def min_accepted(alpha, delta):
    """Fewest accepted runs for which a Clopper-Pearson bound with 0 errors can be <= alpha."""
    return math.ceil(math.log(delta) / math.log(1 - alpha))


def start_at(thresholds, runs, n_min):
    """Drop the strictest thresholds that accept fewer than n_min of `runs` (label-free)."""
    return [lam for lam in thresholds if counts(runs, lam)[0] >= n_min]


def fixed_sequence(thresholds, bound, alpha):
    """Most lenient threshold reached before the first bound above alpha (inf if none)."""
    chosen = INF
    for lam in thresholds:
        if bound(lam) > alpha:
            break
        chosen = lam
    return chosen


# ----- the three certificates ------------------------------------------------------------

def naive_cp(tasks, alpha, delta):
    """Threshold certified by Clopper-Pearson on all accepted runs, as if runs were independent.

    tasks: {task: [(score, bad)]}; alpha: target P(bad | accepted); delta: failure probability.
    Returns the most lenient certified threshold, or inf if none.
    """
    # Pool every run of every task: this ignores the correlation between runs of one task.
    runs = [run for task in tasks.values() for run in task]

    def bound(lam):
        n, k = counts(runs, lam)
        return cp_upper(k, n, delta)
    return fixed_sequence(start_at(grid(tasks), runs, min_accepted(alpha, delta)), bound, alpha)


def task_cp(tasks, alpha, delta, seed=0):
    """Threshold certified by Clopper-Pearson on one random run per task (valid under clustering).

    Same arguments as naive_cp, plus the seed that picks each task's run. Returns a threshold or inf.
    """
    rng = random.Random(seed)
    # One run per task makes the sample independent, since tasks are exchangeable.
    one_each = [rng.choice(tasks[key]) for key in sorted(tasks)]

    def bound(lam):
        n, k = counts(one_each, lam)
        return cp_upper(k, n, delta)
    return fixed_sequence(start_at(grid(tasks), one_each, min_accepted(alpha, delta)), bound, alpha)


def taskboot(tasks, alpha, delta, reps=BOOT_REPS, seed=0):
    """Threshold certified by TaskBoot: the (1 - delta) bootstrap quantile of P(bad | accepted).

    Resamples whole tasks `reps` times (seeded by `seed`). Returns a threshold or inf.
    """
    keys = sorted(tasks)
    runs = [run for task in tasks.values() for run in task]
    # Same label-free start as the exact bounds, so all three are compared on one grid.
    thresholds = start_at(grid(tasks), runs, min_accepted(alpha, delta))
    # Per-task (accepted, errors) at each threshold, so a resample is a weighted sum.
    table = {lam: [counts(tasks[k], lam) for k in keys] for lam in thresholds}
    rng = random.Random(seed)
    # Each resample is stored as how many times each task was drawn (with replacement).
    weights = []
    for _ in range(reps):
        w = [0] * len(keys)
        for _ in keys:
            w[rng.randrange(len(keys))] += 1
        weights.append(w)

    def bound(lam):
        rates = []
        for w in weights:
            accepted = sum(wi * a for wi, (a, _) in zip(w, table[lam]) if wi)
            errors = sum(wi * e for wi, (_, e) in zip(w, table[lam]) if wi)
            rates.append(errors / accepted if accepted else 0.0)
        rates.sort()
        # The bound is the empirical (1 - delta) quantile of the resampled error rates.
        return rates[min(len(rates) - 1, math.ceil((1 - delta) * len(rates)) - 1)]
    return fixed_sequence(thresholds, bound, alpha)


METHODS = {
    "naive_cp": lambda tasks, a, d, seed: naive_cp(tasks, a, d),
    "task_cp": lambda tasks, a, d, seed: task_cp(tasks, a, d, seed),
    "taskboot": lambda tasks, a, d, seed: taskboot(tasks, a, d, seed=seed),
    "crc": lambda tasks, a, d, seed: crc_threshold(tasks, a),
    "ltt": lambda tasks, a, d, seed: ltt_threshold(tasks, a, d),
}
CONDITIONAL = ("naive_cp", "task_cp", "taskboot")


def outcome(tasks, lam):
    """Conditional risk, joint risk and coverage of threshold `lam` on {task: [(score, bad)]}."""
    return {"conditional_risk": conditional_risk(tasks, lam),
            "joint_risk": empirical_risk(tasks, lam) if tasks else 0.0,
            "coverage": coverage(tasks, lam)}


def resplit(tasks, alpha, delta, reps=200, seed=0, methods=tuple(METHODS)):
    """Fit each method on a random half of the tasks and test on the other half, reps times."""
    rng = random.Random(seed)
    keys = sorted(tasks)
    results = {m: [] for m in methods}
    for rep in range(reps):
        rng.shuffle(keys)
        half = len(keys) // 2
        cal = {k: tasks[k] for k in keys[:half]}
        test = {k: tasks[k] for k in keys[half:]}
        for m in methods:
            lam = METHODS[m](cal, alpha, delta, seed + rep)
            results[m].append(outcome(test, lam))
    report = {}
    for m, rows in results.items():
        target = "conditional_risk" if m in CONDITIONAL else "joint_risk"
        report[m] = {
            "target": target,
            "share_above_alpha": sum(r[target] > alpha for r in rows) / len(rows),
            "share_conditional_above_alpha": sum(r["conditional_risk"] > alpha for r in rows) / len(rows),
            "mean_conditional_risk": sum(r["conditional_risk"] for r in rows) / len(rows),
            "mean_coverage": sum(r["coverage"] for r in rows) / len(rows),
        }
    return {"reps": reps, "tasks": len(tasks), "methods": report}


def certify(labels, predictions, assignment, axis, alpha, delta, reps=200, seed=0):
    """Fit every method on the calibration split; report test splits and the resplit check."""
    by_split = {"calibration": {}, "id_test": {}, "ood_test": {}}
    for rid, prediction in predictions.items():
        by_split[assignment[rid]][rid] = prediction
    tasks = {split: build_tasks(labels, subset, axis) for split, subset in by_split.items()}
    report = {"axis": axis, "alpha": alpha, "delta": delta, "fits": {}}
    for m in METHODS:
        lam = METHODS[m](tasks["calibration"], alpha, delta, seed)
        report["fits"][m] = {"lambda": lam,
                             **{split: outcome(t, lam) for split, t in tasks.items() if t}}
    pooled = {**tasks["calibration"], **tasks["id_test"]}
    report["resplit"] = resplit(pooled, alpha, delta, reps, seed)
    return report


def main():
    """Command line: certify each predictions file at every alpha and write the report as JSON."""
    from analysis.common import load_assignment, load_labels, load_runs, predicts_axis, write_json

    parser = argparse.ArgumentParser(description="Certify P(bad | accepted) with task-aware bounds.")
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--axis", default="outcome", choices=["outcome", "side_effect"])
    parser.add_argument("--alpha", type=float, nargs="+", default=[0.1])
    parser.add_argument("--delta", type=float, default=0.05)
    parser.add_argument("--reps", type=int, default=200)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("predictions", nargs="+", type=Path)
    args = parser.parse_args()

    labels = load_labels(args.records)
    assignment = load_assignment(args.splits)
    report = {}
    for name, predictions in load_runs(args.predictions):
        if not predicts_axis(predictions, args.axis):
            print(f"{name}: no verdicts on {args.axis}; skipped")
            continue
        report[name] = {str(a): certify(labels, predictions, assignment, args.axis, a, args.delta, args.reps)
                        for a in args.alpha}
        for a, entry in report[name].items():
            summary = {m: (round(v["share_above_alpha"], 3), round(v["mean_coverage"], 3))
                       for m, v in entry["resplit"]["methods"].items()}
            print(f"{name} alpha={a}: (share of resplits above alpha, mean coverage) {json.dumps(summary)}")
    write_json(args.output, report)


if __name__ == "__main__":
    main()
