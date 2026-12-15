"""Compare hybrid verdicts with baselines on shared held-out trajectories.

Usage:
    python -m analysis.paired results/rules_agentrewardbench.jsonl results/llm_agentrewardbench.jsonl ... \
        --records data/processed/agentrewardbench.labels.jsonl --splits data/splits/agentrewardbench.json --output results/paired-comparison.json
"""
import argparse
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import quantiles

from baselines.score import AXES as LABEL_FIELDS, is_good, ratio
from verifier.conformal import group_of

from .common import AXES, SPLITS, by_split, load_assignment, load_labels, load_runs, markdown_table, write_json

TEST_SPLITS = SPLITS[1:]
BASELINES = ("rules", "llm", "checklist")
DEFAULT_REPS = 2000
STATUSES = {"pass", "fail", "unknown"}


def paired_metric(tasks, status, reps, seed):
    """Compute rates and a percentile interval for hybrid minus baseline."""
    counts = [
        (len(pairs), sum(left == status for left, _ in pairs), sum(right == status for _, right in pairs))
        for pairs in tasks.values()
    ]
    runs = sum(n for n, _, _ in counts)
    baseline_hits = sum(left for _, left, _ in counts)
    hybrid_hits = sum(right for _, _, right in counts)
    contributing_tasks = sum(n > 0 for n, _, _ in counts)
    draws = []
    if contributing_tasks >= 2:
        rng = random.Random(seed)
        changes = [(n, right - left) for n, left, right in counts]
        for _ in range(reps):
            sample = rng.choices(changes, k=len(changes))
            sample_runs = sum(n for n, _ in sample)
            if sample_runs:
                draws.append(100 * sum(change for _, change in sample) / sample_runs)
    interval = None
    if len(draws) >= 2:
        cutoffs = quantiles(draws, n=40, method="inclusive")
        interval = [cutoffs[0], cutoffs[-1]]
    return {
        "eligible_runs": runs,
        "eligible_tasks": contributing_tasks,
        "baseline_rate": ratio(baseline_hits, runs),
        "hybrid_rate": ratio(hybrid_hits, runs),
        "delta_pp": ratio(100 * (hybrid_hits - baseline_hits), runs),
        "ci95_pp": interval,
        "valid_bootstrap_reps": len(draws),
    }


def compare_pair(labels, baseline, hybrid, reps, seed):
    """Paired task-bootstrap comparison of a baseline and the hybrid on the runs both scored.

    Returns false-accept and review-rate differences per axis, with shared run and task counts.
    """
    shared = sorted(baseline.keys() & hybrid.keys())
    task_groups = defaultdict(list)
    for record_id in shared:
        task_groups[group_of(record_id)].append(record_id)

    axes = {}
    for axis in AXES:
        labeled_tasks, bad_tasks = {}, {}
        for group_id, record_ids in task_groups.items():
            labeled, bad = [], []
            for record_id in record_ids:
                label = labels[record_id][LABEL_FIELDS[axis]]
                if label is None:
                    continue
                statuses = baseline[record_id][axis], hybrid[record_id][axis]
                labeled.append(statuses)
                if not is_good(axis, label):
                    bad.append(statuses)
            labeled_tasks[group_id] = labeled
            bad_tasks[group_id] = bad
        axes[axis] = {
            "false_accept_rate": paired_metric(bad_tasks, "pass", reps, seed),
            "review_rate": paired_metric(labeled_tasks, "unknown", reps, seed),
        }
    return {"shared_runs": len(shared), "shared_tasks": len(task_groups), "axes": axes}


def analyse(labels, assignment, runs, reps=DEFAULT_REPS, seed=0):
    """Compare the hybrid with each baseline on every test split; validates verdicts first."""
    if reps < 2:
        raise ValueError("At least two bootstrap replicates are required")
    expected = Counter(assignment.values())
    subsets = {}
    for name, predictions in runs:
        for record_id, prediction in predictions.items():
            if record_id not in labels:
                raise ValueError(f"Prediction for unknown record: {record_id}")
            for axis in AXES:
                if prediction.get(axis) not in STATUSES:
                    raise ValueError(f"Invalid {axis} verdict for {record_id} in {name}")
        subsets[name] = by_split(predictions, assignment)

    report = {"bootstrap_reps": reps, "seed": seed, "splits": {}}
    for split in TEST_SPLITS:
        comparisons = {}
        if "hybrid" in subsets:
            comparisons = {
                name: compare_pair(labels, subsets[name][split], subsets["hybrid"][split], reps, seed)
                for name in BASELINES if name in subsets
            }
        report["splits"][split] = {
            "expected_runs": expected[split],
            "coverage": {name: len(by_split_data[split]) for name, by_split_data in subsets.items()},
            "comparisons": comparisons,
        }
    return report


def percent(rate):
    """A rate as a percentage string, or a dash when it is None."""
    return "—" if rate is None else f"{rate:.1%}"


def markdown(report):
    """Render the paired comparison report as Markdown tables."""
    sections = [
        "Each comparison uses the trajectories shared by hybrid and that baseline. "
        "Changes are hybrid minus baseline in percentage points (pp). "
        "Intervals resample whole tasks, keeping all matched trajectories for a task together. "
        "A dash marks an unavailable estimate."
    ]
    for split, result in report["splits"].items():
        coverage = [[name, count, result["expected_runs"]] for name, count in result["coverage"].items()]
        sections.append(f"### {split}\n\n" + markdown_table(["Verifier", "Scored runs", "Expected runs"], coverage))
        rows = []
        for name, comparison in result["comparisons"].items():
            for axis, metrics in comparison["axes"].items():
                error_label = "False success" if axis == "outcome" else "Missed side effect"
                for label, metric in ((error_label, metrics["false_accept_rate"]),
                                      (f"{axis.replace('_', ' ').capitalize()} review", metrics["review_rate"])):
                    delta = metric["delta_pp"]
                    ci = metric["ci95_pp"]
                    rows.append([
                        name, label, comparison["shared_runs"], comparison["shared_tasks"], metric["eligible_runs"],
                        percent(metric["baseline_rate"]), percent(metric["hybrid_rate"]),
                        "—" if delta is None else f"{delta:+.1f}",
                        "—" if ci is None else f"[{ci[0]:+.1f}, {ci[1]:+.1f}]",
                    ])
        if rows:
            sections.append(markdown_table(
                ["Baseline", "Metric", "Shared runs", "Shared tasks", "Eligible runs",
                 "Baseline rate", "Hybrid rate", "Change (pp)", "95% CI (pp)"], rows))
        else:
            sections.append("Paired results require hybrid predictions and at least one baseline.")
    return "\n\n".join(sections)


def main():
    """Command line: run the paired comparison and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", nargs="+", type=Path)
    parser.add_argument("--records", required=True, type=Path, help="Labels JSONL")
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="JSON output with a companion Markdown table")
    parser.add_argument("--reps", type=int, default=DEFAULT_REPS, help="Bootstrap replicates (default: %(default)s)")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.reps < 2:
        parser.error("--reps must be at least 2")
    report = analyse(load_labels(args.records), load_assignment(args.splits), load_runs(args.predictions),
                     reps=args.reps, seed=args.seed)
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
