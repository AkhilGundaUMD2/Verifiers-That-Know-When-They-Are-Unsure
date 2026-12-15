"""Map where conformal guarantees hold and where they break (RQ4).

CRC promises expected risk <= alpha only for tasks exchangeable with the
calibration tasks. This module fits the CRC threshold once on calibration
and measures realized risk on slices that are more and more shifted:

1. split x benchmark and split x agent: every slice of id_test (no shift by
   construction, apart from slicing) and ood_test (held-out WorkArena).
2. leave-one-benchmark-out: for each in-distribution benchmark B, refit CRC
   on calibration tasks from the other benchmarks and test on id_test tasks
   from B. This adds one controlled shift per benchmark on top of WorkArena.

Each slice reports the base risk (risk if everything is accepted), realized
risk at the threshold, review rate, and excess = risk - alpha. A slice whose
risk is under alpha only because its base risk is under alpha is marked
"trivially_safe": the guarantee looks fine there for the wrong reason.

Usage:
    python -m analysis.ood results/rules_agentrewardbench.jsonl results/llm_agentrewardbench.jsonl ... \
        --records data/processed/agentrewardbench.labels.jsonl --splits data/splits/agentrewardbench.json --output results/ood.json
"""
import argparse
from collections import defaultdict
from pathlib import Path

from verifier.conformal import build_tasks, crc_threshold, evaluate

from .ablations import ALPHAS
from .common import AXES, fmt, load_assignment, load_labels, load_runs, markdown_table, write_json

MIN_TASKS = 5


def parts(record_id):
    """(benchmark, agent) from a record ID of the form benchmark/agent/task."""
    benchmark, agent, _ = record_id.split("/", 2)
    return benchmark, agent


def slice_result(labels, subset, axis, lam, alpha):
    """Risk and review rate of threshold `lam` on one slice of runs, and whether risk stays <= alpha.

    Returns None if the slice has no labeled tasks.
    """
    tasks = build_tasks(labels, subset, axis)
    if not tasks:
        return None
    result = evaluate(tasks, lam)
    base = evaluate(tasks, float("-inf"))["risk"]
    return {"tasks": result["tasks"], "runs": result["runs"], "base_risk": base,
            "risk": result["risk"], "review_rate": result["review_rate"],
            "excess": result["risk"] - alpha, "holds": result["risk"] <= alpha,
            "trivially_safe": base <= alpha, "small": result["tasks"] < MIN_TASKS}


def slices(predictions, assignment):
    """Group test-split predictions by (split, 'benchmark' | 'agent' | 'all', value)."""
    groups = defaultdict(dict)
    for record_id, prediction in predictions.items():
        split = assignment[record_id]
        if split == "calibration":
            continue
        benchmark, agent = parts(record_id)
        groups[(split, "benchmark", benchmark)][record_id] = prediction
        groups[(split, "agent", agent)][record_id] = prediction
        groups[(split, "all", "all")][record_id] = prediction
    return groups


def leave_one_out(labels, predictions, assignment, axis, alpha):
    """For each benchmark, fit CRC on calibration without it and test on its ID-test runs."""
    rows = []
    benchmarks = sorted({parts(i)[0] for i, split in assignment.items() if split == "calibration"
                         and i in predictions})
    for held in benchmarks:
        calibration = {i: p for i, p in predictions.items()
                       if assignment[i] == "calibration" and parts(i)[0] != held}
        test = {i: p for i, p in predictions.items()
                if assignment[i] == "id_test" and parts(i)[0] == held}
        cal_tasks = build_tasks(labels, calibration, axis)
        if not cal_tasks or not test:
            continue
        lam = crc_threshold(cal_tasks, alpha)
        result = slice_result(labels, test, axis, lam, alpha)
        if result:
            rows.append({"held_out": held, "lambda": lam, **result})
    return rows


def analyse(labels, assignment, runs, alphas=None):
    """Fit CRC per verifier and axis on calibration, then evaluate it on every slice; returns the report."""
    alphas = alphas or {axis: values[len(values) // 2] for axis, values in ALPHAS.items()}
    report = {"alphas": alphas, "min_tasks": MIN_TASKS, "verifiers": {}}
    for name, predictions in runs:
        report["verifiers"][name] = {}
        for axis in AXES:
            alpha = alphas[axis]
            calibration = {i: p for i, p in predictions.items() if assignment[i] == "calibration"}
            lam = crc_threshold(build_tasks(labels, calibration, axis), alpha)
            rows = []
            for (split, kind, value), subset in sorted(slices(predictions, assignment).items()):
                result = slice_result(labels, subset, axis, lam, alpha)
                if result:
                    rows.append({"split": split, "kind": kind, "slice": value, **result})
            report["verifiers"][name][axis] = {
                "alpha": alpha, "lambda": lam, "slices": rows,
                "leave_one_benchmark_out": leave_one_out(labels, predictions, assignment, axis, alpha)}
    return report


def _verdict(row):
    if row["small"]:
        return "too few tasks"
    if not row["holds"]:
        return "BREAKS"
    return "holds (trivially)" if row["trivially_safe"] else "holds"


def markdown(report):
    """Render the OOD report as one Markdown table per verifier and axis."""
    sections = []
    for name, axes in report["verifiers"].items():
        for axis, result in axes.items():
            rows = [[r["split"], f"{r['kind']}: {r['slice']}", r["tasks"], fmt(r["base_risk"]),
                     fmt(r["risk"]), fmt(r["review_rate"]), fmt(r["excess"]), _verdict(r)]
                    for r in result["slices"]]
            rows += [["leave-one-out", f"benchmark: {r['held_out']}", r["tasks"], fmt(r["base_risk"]),
                      fmt(r["risk"]), fmt(r["review_rate"]), fmt(r["excess"]), _verdict(r)]
                     for r in result["leave_one_benchmark_out"]]
            sections.append(
                f"### {name}, {axis} (alpha = {result['alpha']}, calibration lambda = {fmt(result['lambda'])})\n\n"
                + markdown_table(["split", "slice", "tasks", "base risk", "risk", "review", "risk - alpha",
                                  "guarantee"], rows))
    return "\n\n".join(sections)


def main():
    """Command line: map where CRC guarantees break under shift and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description="Map where CRC guarantees break under shift.")
    parser.add_argument("predictions", nargs="+", type=Path)
    parser.add_argument("--records", required=True, type=Path, help="Labels JSONL")
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="JSON output; a .md table is written beside it")
    args = parser.parse_args()
    report = analyse(load_labels(args.records), load_assignment(args.splits), load_runs(args.predictions))
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
