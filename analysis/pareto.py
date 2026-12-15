"""Risk vs. human-review trade-off curves for each verifier (RQ1 and RQ3).

For the accept-if-score-above-lambda policy, every threshold lambda gives a
point (review rate, risk): review rate is the share of runs escalated and risk
is the task-level share of bad runs accepted, as in verifier.conformal. The
sweep over all thresholds traces the verifier's whole trade-off; a verifier
whose curve sits lower and further left needs less review for the same risk.

Summaries per verifier, axis, and split:
- area: area under the curve over review rate in [0, 1], by the trapezoid
  rule, with the curve closed at (1, 0) and (0, risk of accepting everything).
  Lower is better.
- review_at_risk: the smallest review rate whose risk is at most each target.
  This is read off the evaluated split itself, so it describes how well the
  score ranks runs, not a calibrated deployment choice.

python -m analysis.pareto --records LABELS --splits SPLITS --output results/pareto.json PRED.jsonl ...
"""
import argparse
from pathlib import Path

from verifier.conformal import build_tasks, candidates, evaluate

from .common import AXES, SPLITS, by_split, fmt, load_assignment, load_labels, load_runs, \
    markdown_table, write_json

TARGETS = (0.01, 0.02, 0.05, 0.10)


def curve(tasks):
    """[(lambda, review rate, risk)] from escalate-all to accept-all."""
    points = []
    for lam in candidates(tasks):
        result = evaluate(tasks, lam)
        points.append((lam, result["review_rate"], result["risk"]))
    return points


def area(points):
    """Trapezoid area under risk over review rate, closed at both ends."""
    xy = sorted({(review, risk) for _, review, risk in points})
    if not xy:
        return None
    if xy[0][0] > 0:
        xy.insert(0, (0.0, xy[0][1]))
    if xy[-1][0] < 1:
        xy.append((1.0, 0.0))
    return sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(xy, xy[1:]))


def review_at_risk(points, target):
    """Smallest review rate among `points` (lambda, review, risk) whose risk is at most `target`, or None."""
    feasible = [review for _, review, risk in points if risk <= target + 1e-12]
    return min(feasible) if feasible else None


def analyse(labels, assignment, runs):
    """Risk-review curves, their area and review needed at each target risk, per verifier, axis and split."""
    report = {}
    for name, predictions in runs:
        report[name] = {}
        for axis in AXES:
            report[name][axis] = {}
            for split, subset in by_split(predictions, assignment).items():
                tasks = build_tasks(labels, subset, axis)
                if not tasks:
                    continue
                points = curve(tasks)
                report[name][axis][split] = {
                    "points": [{"lambda": lam, "review_rate": review, "risk": risk}
                               for lam, review, risk in points],
                    "area": area(points),
                    "base_risk": points[-1][2],
                    "review_at_risk": {str(t): review_at_risk(points, t) for t in TARGETS},
                }
    return report


def markdown(report, split="id_test"):
    """Render one split of the Pareto report as one Markdown table per axis."""
    sections = []
    for axis in AXES:
        rows = []
        for name, axes in report.items():
            entry = axes.get(axis, {}).get(split)
            if not entry:
                continue
            rows.append([name, fmt(entry["base_risk"]), fmt(entry["area"])]
                        + [fmt(entry["review_at_risk"][str(t)]) for t in TARGETS])
        header = ["verifier", "risk if all accepted", "curve area"] + \
                 [f"review needed for risk <= {t}" for t in TARGETS]
        sections.append(f"### {axis} ({split})\n\n" + markdown_table(header, rows))
    return "\n\n".join(sections)


def main():
    """Command line: compute risk vs. review curves and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description="Risk vs. review trade-off curves.")
    parser.add_argument("predictions", nargs="+", type=Path, help="Verifier prediction JSONL files")
    parser.add_argument("--records", required=True, type=Path, help="Labels JSONL")
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="JSON output; a .md table is written beside it")
    args = parser.parse_args()
    report = analyse(load_labels(args.records), load_assignment(args.splits), load_runs(args.predictions))
    write_json(args.output, report)
    text = "\n\n".join(markdown(report, split) for split in SPLITS[1:])
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
