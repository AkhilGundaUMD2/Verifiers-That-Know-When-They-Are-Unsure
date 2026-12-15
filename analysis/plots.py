"""Static figures for the report and slides, drawn from the analysis JSON.

Each figure is skipped (with a message) when its input file is missing, so
this can run after any subset of the experiments.

- comparison.png       error and review rates per verifier on id_test
- pareto_<axis>.png    risk vs. review rate curves on id_test
- ood_<axis>.png       base risk vs. realized risk per benchmark slice
- ablation_typing.png  review and cost with and without uncertainty typing

Colors follow the verifier, never its rank, and every bar or line end is
labeled directly; the Markdown tables beside each JSON are the table view.

python -m analysis.plots --results results --output results/figures
"""
import argparse
import json
from pathlib import Path

# Validated categorical slots (light surface), assigned per entity in fixed order.
COLORS = {"hybrid": "#257de0", "checklist": "#f47230", "llm": "#00b894", "rules": "#f2a600"}
PAIR = ("#257de0", "#f47230")
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e5e5e5"
MAIN = ("rules", "llm", "checklist", "hybrid")
LABELS = {"rules": "Rule-based", "llm": "Single LLM judge", "checklist": "Checklist LLM",
          "hybrid": "Hybrid (ours)"}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "sans-serif", "font.size": 11, "axes.edgecolor": GRID,
        "axes.labelcolor": TEXT_2, "xtick.color": TEXT_2, "ytick.color": TEXT_2,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1, "grid.linestyle": "-",
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlecolor": TEXT,
        "axes.titlesize": 12, "axes.titleweight": "bold", "figure.dpi": 200,
    })
    return plt


def _load(path):
    path = Path(path)
    if not path.exists():
        print(f"skip: {path} not found")
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _inf(value):
    return float("inf") if value == "inf" else value


def _save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    print(f"wrote {path}")


def _hbar_panel(ax, names, values, title, colors):
    positions = range(len(names))
    ax.barh(list(positions), [v or 0 for v in values], height=0.42, color=colors, zorder=2)
    ax.set_yticks(list(positions), [LABELS.get(n, n) for n in names])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.grid(axis="y", visible=False)
    ax.set_title(title, loc="left")
    for y, value in zip(positions, values):
        text = "n/a" if value is None else f"{value:.0%}"
        ax.text((value or 0) + 0.02, y, text, va="center", color=TEXT, fontsize=10)


def comparison(report, output, split="id_test"):
    """Draw the verifier comparison bar chart for `split` into `output`/comparison.png."""
    plt = _plt()
    reports = report["comparisons"]
    names = [n for n in MAIN if n in reports] + [n for n in reports if n not in MAIN]
    names = [n for n in names if split in reports[n].get("splits", {})]
    if not names:
        print(f"skip: no {split} results in the comparison")
        return
    panels = [("outcome", "false_accept_rate", "False success rate (lower is better)"),
              ("side_effect", "false_accept_rate", "Missed side-effect rate (lower is better)"),
              ("outcome", "false_reject_rate", "Good runs rejected (lower is better)"),
              ("side_effect", "false_reject_rate", "Side-effect false alarms (lower is better)"),
              ("outcome", "review_rate", "Outcome review rate"),
              ("side_effect", "review_rate", "Side-effect review rate")]
    fig, axes = plt.subplots(3, 2, figsize=(11, 1.4 + 0.55 * len(names) * 3), sharey=True)
    colors = [COLORS.get(n, "#6a4ce2") for n in names]
    for ax, (axis, metric, title) in zip(axes.flat, panels):
        values = [reports[n]["splits"][split][axis].get(metric) for n in names]
        _hbar_panel(ax, names, values, title, colors)
    fig.suptitle(f"Verifier comparison against human labels ({split})", x=0.01, ha="left",
                 color=TEXT, fontweight="bold")
    fig.tight_layout()
    _save(fig, output / "comparison.png")
    plt.close(fig)


def pareto(report, output, alphas, split="id_test"):
    """Draw one risk vs. review curve figure per axis into `output`, with the target alpha marked."""
    plt = _plt()
    for axis in ("outcome", "side_effect"):
        fig, ax = plt.subplots(figsize=(7.5, 4.8))
        drawn = 0
        for name in MAIN:
            entry = report.get(name, {}).get(axis, {}).get(split)
            if not entry:
                continue
            points = sorted((p["review_rate"], p["risk"]) for p in entry["points"])
            xs, ys = zip(*points)
            ax.plot(xs, ys, color=COLORS[name], linewidth=2, solid_capstyle="round",
                    drawstyle="steps-post", zorder=3, label=LABELS[name])
            # One end-dot at accept-all, ringed in the surface color; no per-point markers.
            ax.scatter([xs[0]], [ys[0]], s=40, color=COLORS[name], edgecolor="white", linewidth=2, zorder=4)
            drawn += 1
        if not drawn:
            plt.close(fig)
            print(f"skip: no {axis} curves")
            continue
        alpha = alphas.get(axis)
        if alpha is not None:
            ax.axhline(alpha, color=TEXT_2, linewidth=1, zorder=1)
            ax.text(0.01, alpha, f"target risk α = {alpha}", transform=ax.get_yaxis_transform(),
                    ha="left", va="bottom", color=TEXT_2, fontsize=9)
        ax.set_xlim(0, 1)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Human review rate (share of runs escalated)")
        ax.set_ylabel("Risk (bad runs accepted, per task)")
        title = "False-success risk" if axis == "outcome" else "Missed side-effect risk"
        ax.set_title(f"{title} vs. review rate ({split}); lower-left is better", loc="left")
        ax.legend(frameon=False, loc="upper right", labelcolor=TEXT)
        _save(fig, output / f"pareto_{axis}.png")
        plt.close(fig)


def ood(report, output, verifier="hybrid"):
    """Draw one OOD bar chart per axis for `verifier` into `output`."""
    plt = _plt()
    entries = report["verifiers"].get(verifier) or next(iter(report["verifiers"].values()), None)
    if not entries:
        print("skip: no OOD results")
        return
    for axis, result in entries.items():
        rows = [r for r in result["slices"] if r["kind"] == "benchmark"]
        rows += [{**r, "split": "leave-one-out", "slice": r["held_out"]}
                 for r in result["leave_one_benchmark_out"]]
        if not rows:
            continue
        labels = [f"{r['slice']}\n({r['split']})" for r in rows]
        fig, ax = plt.subplots(figsize=(max(7, 1.75 * len(rows)), 4.6))
        width = 0.3
        xs = range(len(rows))
        for offset, key, color, name in ((-width / 2 - 0.01, "base_risk", PAIR[1], "Risk if all accepted"),
                                         (width / 2 + 0.01, "risk", PAIR[0], "Risk at calibrated threshold")):
            values = [r[key] for r in rows]
            ax.bar([x + offset for x in xs], values, width=width, color=color, label=name, zorder=2)
            for x, value in zip(xs, values):
                ax.text(x + offset, value, f"{value:.2f}", ha="center", va="bottom", fontsize=9, color=TEXT)
        ax.axhline(result["alpha"], color=TEXT_2, linewidth=1, zorder=1)
        ax.text(len(rows) - 0.27, result["alpha"], f"α = {result['alpha']}", ha="right", va="bottom",
                color=TEXT_2, fontsize=9)
        ax.set_xticks(list(xs), labels)
        ax.set_xlim(-0.5, len(rows) - 0.25)
        ax.grid(axis="x", visible=False)
        ax.set_ylabel("Risk (bad runs accepted, per task)")
        title = "Outcome" if axis == "outcome" else "Side effect"
        ax.set_title(f"{title}: where the guarantee holds and breaks ({verifier})", loc="left", pad=28)
        ax.legend(frameon=False, labelcolor=TEXT, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2,
                  borderaxespad=0.2)
        _save(fig, output / f"ood_{axis}.png")
        plt.close(fig)


def ablation_typing(report, output):
    """Draw mean cost with and without uncertainty typing into `output`."""
    plt = _plt()
    variants = report["variants"]
    pairs = [(base, f"{base}-untyped") for base in ("hybrid", "checklist")
             if base in variants and f"{base}-untyped" in variants]
    if not pairs:
        print("skip: no typed/untyped variant pairs")
        return
    cost_index = len(report["costs"]) // 2
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=False)
    for ax, axis in zip(axes, ("outcome", "side_effect")):
        groups = [base for base, _ in pairs]
        xs = range(len(groups))
        width = 0.3
        for offset, suffix, color, name in ((-width / 2 - 0.01, "", PAIR[0], "With uncertainty typing"),
                                            (width / 2 + 0.01, "-untyped", PAIR[1], "Without typing")):
            values = []
            for base in groups:
                rows = variants[base + suffix][axis]["cost"]
                policy = rows[cost_index]["policies"]["cost_aware"] if rows else {}
                values.append((policy.get("id_test") or {}).get("mean_cost"))
            ax.bar([x + offset for x in xs], [v or 0 for v in values], width=width, color=color,
                   label=name, zorder=2)
            for x, value in zip(xs, values):
                ax.text(x + offset, value or 0, "n/a" if value is None else f"{value:.3f}",
                        ha="center", va="bottom", fontsize=9, color=TEXT)
        ax.set_xticks(list(xs), [LABELS.get(g, g) for g in groups])
        ax.set_xlim(-0.75, len(groups) - 0.25)
        ax.grid(axis="x", visible=False)
        ax.set_title(f"{axis.replace('_', ' ').capitalize()}: mean cost per task (id_test)", loc="left", pad=28)
        ax.set_ylabel("Mean cost per task (lower is better)")
        ax.legend(frameon=False, labelcolor=TEXT, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2,
                  borderaxespad=0.2)
    costs = report["costs"][cost_index]
    fig.text(0.01, -0.02, f"Cost-aware policy fit on calibration. Costs: false accept {costs[0]:g}, "
             f"false reject {costs[1]:g}, review {costs[2]:g}.", color=TEXT_2, fontsize=9)
    fig.tight_layout()
    _save(fig, output / "ablation_typing.png")
    plt.close(fig)


def main():
    """Command line: draw every figure whose analysis JSON exists in the results folder."""
    parser = argparse.ArgumentParser(description="Draw report figures from analysis JSON.")
    parser.add_argument("--results", type=Path, default=Path("results"))
    parser.add_argument("--output", type=Path, default=Path("results/figures"))
    args = parser.parse_args()
    from .ablations import ALPHAS
    alphas = {axis: values[len(values) // 2] for axis, values in ALPHAS.items()}
    if (report := _load(args.results / "baseline-comparison.json")):
        comparison(report, args.output)
    if (report := _load(args.results / "pareto.json")):
        pareto(report, args.output, alphas)
    if (report := _load(args.results / "ood.json")):
        ood(report, args.output)
    if (report := _load(args.results / "ablations.json")):
        ablation_typing(report, args.output)


if __name__ == "__main__":
    main()
