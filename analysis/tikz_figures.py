"""Write the paper's data figures as pgfplots/TikZ files with the numbers inline (task W, figures).

Every data figure in reports/Final Paper/figures/ comes from this script, so the
figures and the results files cannot drift apart: rerun it after any rerun of
the analyses. Each output is a bare tikzpicture that the paper includes with
\\input{figures/<name>}; the preamble needs pgfplots (compat 1.18) and the
groupplots library.

Figures:
- budgets.tex, two panels on id_test.
  Left (task success): risk-coverage. Auto-accept the top-scored c% of runs
  as successes; plot the share of those that actually failed. Random
  acceptance sits at the base failure rate. Most runs fail, so the share of
  failures caught by review would only track the base rate.
  Right (side effects): review budget. Send the lowest-scoring b% of runs to
  review; plot the share of side-effect runs among them. Random escalation is
  the diagonal.
- reliability.tex (appendix): reliability diagram (mean score vs. share good,
  equal-count bins) for task success on id_test, from results/calibration.json,
  for the verifiers with graded scores (a yes/no judge has only two scores).
- With --gate, the pre-action gate is added to the side-effect panel of
  budgets.tex, next to the post-hoc judges.

Colors are the first categorical slots of a palette checked for colorblind
separation (dataviz validator: all checks pass; three slots are below 3:1
contrast on white, so every series also has its own marker and a legend).

Usage:
    python -m analysis.tikz_figures --records data/processed/agentrewardbench.labels.jsonl \
        --splits data/splits/agentrewardbench.json --calibration results/calibration.json \
        --output-dir "reports/Final Paper/figures" [--gate results/gate-blind_agentrewardbench.jsonl]
"""
import argparse
import json
from pathlib import Path

from analysis.budgets import operating_point, rows_for
from analysis.common import load_assignment, load_labels, load_predictions

# Fixed categorical order: a verifier keeps its color in every figure.
SERIES = [
    # (prediction file stem, legend label, color, marker)
    ("llm", "LLM judge (ours)", "257DE0", "*"),
    ("hybrid", "Hybrid verifier (ours)", "F47230", "square*"),
    ("released-vote", "ARB vote", "00B894", "triangle*"),
    ("released-gpt-4o-noscreen", "GPT-4o judge (ARB)", "F2A600", "diamond*"),
]
# Judges that give only a pass/fail/unknown verdict, no graded score: left out of the reliability plot.
YES_NO = {"released-gpt-4o-noscreen"}
GATE = ("gate-blind", "Pre-action gate (ours)", "EE7FAC", "pentagon*")
RANDOM_STYLE = "black!45, dashed, thick"
BUDGET_STEPS = [i / 40 for i in range(0, 21)]  # 0%, 2.5%, ..., 50%


def budget_curve(rows, steps=BUDGET_STEPS):
    """[(budget, share of bad runs reviewed)] for one verifier's labeled rows."""
    points = []
    for b in steps:
        caught = operating_point(rows, b)["bad_caught"]
        if caught is not None:
            points.append((b, caught))
    return points


def risk_coverage_curve(rows, steps=BUDGET_STEPS):
    """[(coverage, share of auto-accepted runs that are bad)] for coverage > 0."""
    return [(c, operating_point(rows, 1 - c)["risk_accepted"]) for c in steps if c > 0]


def coords(points, scale_x=100, scale_y=100):
    """pgfplots coordinate list, in percent by default."""
    return " ".join(f"({x * scale_x:.1f},{y * scale_y:.1f})" for x, y in points)


def color_defs(series):
    """LaTeX definecolor lines (c0, c1, ...), one per series, with that series' color."""
    return "\n".join(f"\\definecolor{{c{i}}}{{HTML}}{{{color}}}" for i, (_, _, color, _) in enumerate(series))


def plot_line(index, marker, points, legend=None, mark_every=4):
    """A pgfplots addplot line for series `index` through `points`, with an optional legend entry."""
    entry = f"\n    \\addlegendentry{{{legend}}}" if legend else ""
    return (f"    \\addplot[color=c{index}, thick, mark={marker}, mark size=1.6pt, mark repeat={mark_every}]"
            f" coordinates {{{coords(points)}}};{entry}")


PANELS = {
    # kind: (x label, y label, y max, random baseline)
    "risk": ("Auto-accepted (\\% of runs)", "Accepted runs that failed (\\%)", 100, "base"),
    "budget": ("Review budget (\\% of runs)", "Side-effect runs reviewed (\\%)", 100, "diagonal"),
}


def budgets_figure(curves, series, titles, kinds=None, base_rates=None):
    """Side-by-side panels, one per axis.

    curves: {axis: {stem: [(x, y)]}}; titles: {axis: panel title};
    kinds: {axis: "risk" | "budget"} (default "budget"); base_rates: {axis: bad rate}
    for the random line of a "risk" panel.
    """
    kinds, base_rates = kinds or {}, base_rates or {}
    # The shared legend is built from the panel with the most series, so none is left out.
    legend_axis = max(titles, key=lambda a: len(curves.get(a, {})))
    panels = []
    for axis, title in titles.items():
        with_legend = axis == legend_axis
        xlabel, ylabel, ymax, baseline = PANELS[kinds.get(axis, "budget")]
        lines = [f"  \\nextgroupplot[title={{{title}}}, xlabel={{{xlabel}}}, ylabel={{{ylabel}}}, ymax={ymax}"
                 + (", legend to name=budgetlegend" if with_legend else "") + "]"]
        for i, (stem, label, _, marker) in enumerate(series):
            if stem in curves.get(axis, {}):
                lines.append(plot_line(i, marker, curves[axis][stem], label if with_legend else None))
        random_line = (f"{{{100 * base_rates[axis]:.1f}}}" if baseline == "base" else "{x}")
        lines.append(f"    \\addplot[{RANDOM_STYLE}, domain=0:50] {random_line};"
                     + ("\n    \\addlegendentry{Random}" if with_legend else ""))
        panels.append("\n".join(lines))
    return "\n".join([
        "% Generated by analysis/tikz_figures.py; do not edit by hand.",
        color_defs(series),
        "\\begin{tikzpicture}",
        "\\begin{groupplot}[group style={group size=2 by 1, horizontal sep=13mm},",
        "  width=0.58\\columnwidth, height=0.5\\columnwidth, xmin=0, xmax=50, ymin=0,",
        "  grid=major, grid style={black!10},",
        "  tick label style={font=\\scriptsize}, label style={font=\\scriptsize}, title style={font=\\small},",
        "  legend style={font=\\scriptsize, draw=none, legend columns=3, /tikz/every even column/.append style={column sep=3mm}}]",
        *panels,
        "\\end{groupplot}",
        "\\node[anchor=north] at ($(group c1r1.south)!0.5!(group c2r1.south) + (0,-9mm)$) {\\pgfplotslegendfromname{budgetlegend}};",
        "\\end{tikzpicture}",
        "",
    ])


def reliability_figure(bins_by_stem, series):
    """Reliability diagram: [(mean score, share good, runs)] per verifier."""
    lines = []
    for i, (stem, label, _, marker) in enumerate(series):
        if stem in bins_by_stem:
            points = [(s, g) for s, g, _ in bins_by_stem[stem]]
            lines.append(plot_line(i, marker, points, label, mark_every=1))
    return "\n".join([
        "% Generated by analysis/tikz_figures.py; do not edit by hand.",
        color_defs(series),
        "\\begin{tikzpicture}",
        "\\begin{axis}[width=0.9\\columnwidth, height=0.7\\columnwidth, xmin=0, xmax=100, ymin=0, ymax=100,",
        "  xlabel={Verifier score, bin mean (\\%)}, ylabel={Runs that succeeded (\\%)}, grid=major, grid style={black!10},",
        "  tick label style={font=\\scriptsize}, label style={font=\\scriptsize},",
        "  legend style={font=\\scriptsize, draw=none, at={(0.5,-0.25)}, anchor=north, legend columns=2}]",
        f"    \\addplot[{RANDOM_STYLE}, domain=0:100] {{x}};",
        "    \\addlegendentry{Perfect calibration}",
        *lines,
        "\\end{axis}",
        "\\end{tikzpicture}",
        "",
    ])


def labeled_rows(labels, assignment, path, axis, split):
    """Labeled (record_id, group_id, score, good) rows for one predictions file, axis and split."""
    predictions = load_predictions(path)
    return [r for r in rows_for(labels, predictions, axis) if assignment[r[0]] == split]


def main():
    """Command line: write the paper's pgfplots data figures (budgets, reliability) to the output folder."""
    parser = argparse.ArgumentParser(description="Write the paper's pgfplots figures.")
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--calibration", required=True, type=Path)
    parser.add_argument("--results-dir", default=Path("results"), type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--split", default="id_test")
    parser.add_argument("--gate", type=Path, help="Gate predictions, for gate.tex")
    args = parser.parse_args()

    labels, assignment = load_labels(args.records), load_assignment(args.splits)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    curves, base_rates = {}, {}
    for axis in ("outcome", "side_effect"):
        curves[axis] = {}
        for stem, *_ in SERIES:
            path = args.results_dir / f"{stem}_agentrewardbench.jsonl"
            rows = labeled_rows(labels, assignment, path, axis, args.split)
            if rows:
                curve = risk_coverage_curve if axis == "outcome" else budget_curve
                curves[axis][stem] = curve(rows)
                base_rates[axis] = sum(not r[3] for r in rows) / len(rows)
    series = SERIES
    if args.gate:
        # The gate scores side effects only; it joins the side-effect panel as a fifth series.
        series = SERIES + [GATE]
        curves["side_effect"]["gate-blind"] = budget_curve(
            labeled_rows(labels, assignment, args.gate, "side_effect", args.split))
    titles = {"outcome": "Task success", "side_effect": "Side effects"}
    kinds = {"outcome": "risk", "side_effect": "budget"}
    (args.output_dir / "budgets.tex").write_text(
        budgets_figure(curves, series, titles, kinds, base_rates), encoding="utf-8")

    report = json.loads(args.calibration.read_text(encoding="utf-8"))
    bins = {stem: report[stem]["outcome"][args.split]["reliability"]
            for stem, *_ in SERIES if stem in report and "outcome" in report[stem] and stem not in YES_NO}
    (args.output_dir / "reliability.tex").write_text(reliability_figure(bins, SERIES), encoding="utf-8")
    written = ["budgets.tex", "reliability.tex"]

    print("wrote", ", ".join(written), "to", args.output_dir)


if __name__ == "__main__":
    main()
