"""Run the whole study end to end, stage by stage.

    python run_experiments.py                  # everything, resuming finished work
    python run_experiments.py --limit 20       # pilot: LLM stages on the first 20 records/tasks
    python run_experiments.py --skip-llm       # only stages that need no API key
    python run_experiments.py --only analysis  # rerun one stage (see STAGES)
    python run_experiments.py --budget 10      # hard stop at an estimated $10 (the default)
    python run_experiments.py --start released --skip-llm   # only the final report's analyses
    python run_experiments.py --start calibration --skip-llm   # the same from committed files, no download

Stages, in order. The first ten are the original verifiers (Phase 1); from
`released` on they produce the final report ("Stop it or catch it?"):
  data, rules, llm, checklists, item_scores, assemble, analysis, adversarial,
  figures, summary      original pipeline (see docs/experiments.md)
  released              parse AgentRewardBench's 15 released judges, plus a vote
  calibration           AUROC, ECE, recalibration on the calibration split
  certify               task-level certificates and 100 resplits per axis
  budgets               review budgets and risk-coverage
  coverage              how many side effects checklists anticipated
  gate_extract          the 21,318 eligible actions the gate scores
  gate (LLM)            the pre-action authorization gate, one call per action
  gate_aware (LLM)      the same gate shown the agent's reasoning, test splits only,
                        and the blind gate rerun on the step-labeled runs as a control
  permissions (LLM)     the read-only permission classifier, one call per task
  layers                gate vs. judges, permissions vs. gate, step labels, blind vs. aware gate, audits
  paper_figures         the TikZ figures in reports/Final Paper/figures (judges, gate, step labels, audits)

LLM stages call the OpenAI API with OPENAI_API_KEY, read from the environment
or a .env file in the project root; the gate and permissions stages also accept
OPENROUTER_API_KEY. Every LLM stage appends and
resumes, so an interrupted run can simply be started again; nothing that
finished is paid for twice. Each stage prints the command it runs.

Outputs:
  data/processed/        dataset and labels (gitignored)
  data/checklists/       one LLM checklist per task
  data/item-scores/      LLM scores per checklist item and trajectory
  data/state-evidence/   trace predicates per trajectory
  results/               predictions, scores, thresholds, analysis tables
  results/figures/       PNG figures for the report and slides
  results/SUMMARY.md     every analysis table in one file
"""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
DATA = "data/processed/agentrewardbench.jsonl"
LABELS = "data/processed/agentrewardbench.labels.jsonl"
SPLITS = "data/splits/agentrewardbench.json"
CHECKLISTS = "data/checklists/agentrewardbench.jsonl"
ITEM_SCORES = "data/item-scores/agentrewardbench.jsonl"
STATE = "data/state-evidence/agentrewardbench.jsonl"
HF_REVISION = "b6d17e646009d6cb63d5dd7be78807b680693f61"
ANNOTATIONS_URL = ("https://raw.githubusercontent.com/McGill-NLP/agent-reward-bench/"
                   "05899fcfe52c925978944a23920373b7a9c63740/agent_reward_bench/data/annotations.csv")
VARIANTS = ("hybrid", "checklist", "hybrid-untyped", "checklist-untyped")
# Verifiers compared in the final report's calibration, budget and certificate analyses.
REPORT_VERIFIERS = ("llm", "checklist", "hybrid", "rules", "released-vote", "released-gpt-4o-noscreen",
                    "released-claude-3.7-sonnet-noscreen", "released-functional")
GATE_INPUTS = "data/gate-inputs/agentrewardbench.jsonl"
GATE_ACTIONS = "results/gate-blind_actions.jsonl"
GATE_AWARE_ACTIONS = "results/gate-aware_actions.jsonl"
GATE_RETEST_ACTIONS = "results/gate-blind-retest_actions.jsonl"
RETEST_RUNS = "results/step-labeled_runs.txt"
PERMISSION_TASKS = "results/permissions_tasks.jsonl"
STEP_LABELS = "audits/step-labels/labels.csv"
PAPER_FIGURES = "reports/Final Paper/figures"
# Alphas match analysis.ablations.ALPHAS (the middle value of each axis).
ALPHA_ARGS = ["--alpha", "outcome=0.10", "--alpha", "side_effect=0.02"]
COST_ARGS = ["--cost", "outcome=10,1,0.25", "--cost", "side_effect=10,1,0.25"]


def predictions(name):
    return f"results/{name}_agentrewardbench.jsonl"


def run(*args):
    command = [PY, *map(str, args)]
    print("\n$ " + " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def load_dotenv():
    path = ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def stage_data(args):
    raw = ROOT / "data/raw/agentrewardbench"
    if not (raw / "cleaned").exists():
        from huggingface_hub import snapshot_download
        snapshot_download(repo_id="McGill-NLP/agent-reward-bench", repo_type="dataset",
                          revision=HF_REVISION, local_dir=str(raw), allow_patterns=["cleaned/**/*.json"])
    if not (raw / "annotations.csv").exists():
        from urllib.request import urlretrieve
        urlretrieve(ANNOTATIONS_URL, raw / "annotations.csv")
    if not (ROOT / DATA).exists():
        run("-m", "loaders", "agentrewardbench", "--root", raw, "--annotations", raw / "annotations.csv",
            "--output", DATA, "--expected-count", "1302")
    if not (ROOT / LABELS).exists() or (ROOT / LABELS).stat().st_size == 0:
        run("-m", "baselines.labels", "--input", DATA, "--output", LABELS)


def stage_rules(args):
    run("-m", "baselines", "rules", "--input", DATA, "--output", predictions("rules"))


def limit(args):
    return ["--limit", args.limit] if args.limit else []


def stage_llm(args):
    run("-m", "baselines", "llm", "--input", DATA, "--output", predictions("llm"), "--resume",
        "--model", args.model, *limit(args))


def stage_checklists(args):
    run("-m", "verifier", "--input", DATA, "--output", CHECKLISTS, "--model", args.model, *limit(args))


def stage_item_scores(args):
    run("-m", "verifier.scorer", "--input", DATA, "--checklists", CHECKLISTS, "--output", ITEM_SCORES,
        "--model", args.model, *limit(args))


def stage_assemble(args):
    run("-m", "verifier.evidence", "--input", DATA, "--checklists", CHECKLISTS, "--output", STATE)
    # One pass over the 30 GB dataset writes all four variants.
    run("-m", "verifier.assemble", "--input", DATA, "--checklists", CHECKLISTS,
        "--item-scores", ITEM_SCORES, "--state-evidence", STATE,
        "--all-variants", "results/{variant}_agentrewardbench.jsonl")


def available(names):
    return [predictions(n) for n in names if (ROOT / predictions(n)).exists()]


def stage_analysis(args):
    main = available(("rules", "llm", "checklist", "hybrid"))
    every = available(("rules", "llm") + VARIANTS)
    for path in every:
        run("-m", "baselines.score", "--records", LABELS, "--predictions", path, "--splits", SPLITS,
            "--output", path.replace(".jsonl", ".scores.json"))
    run("compare_outcomes.py", *main, "--records", LABELS, "--splits", SPLITS,
        "--output", "results/baseline-comparison.json")
    for name in ("rules", "llm", "hybrid"):
        if (ROOT / predictions(name)).exists():
            run("-m", "verifier.conformal", "--records", LABELS, "--predictions", predictions(name),
                "--splits", SPLITS, *ALPHA_ARGS, "--output", f"results/conformal_{name}.json")
            run("-m", "verifier.policy", "--records", LABELS, "--predictions", predictions(name),
                "--splits", SPLITS, *COST_ARGS, "--output", f"results/policy_{name}.json")
    shared = ["--records", LABELS, "--splits", SPLITS]
    run("-m", "analysis.paired", *main, *shared, "--output", "results/paired-comparison.json")
    run("-m", "analysis.pareto", *main, *shared, "--output", "results/pareto.json")
    run("-m", "analysis.ablations", *every, *shared, "--output", "results/ablations.json")
    run("-m", "analysis.ood", *main, *shared, "--output", "results/ood.json")


def stage_adversarial(args):
    run("-m", "analysis.adversarial", "--output", "results/adversarial.json",
        *([] if args.skip_llm else ["--with-llm", "--model", args.model]))


def stage_figures(args):
    run("-m", "analysis.plots", "--results", "results", "--output", "results/figures")


def stage_summary(args):
    sections = [("Paired verifier comparison", "results/paired-comparison.md"),
                ("Risk vs. review trade-off", "results/pareto.md"),
                ("Ablations", "results/ablations.md"),
                ("Out-of-distribution boundary map", "results/ood.md"),
                ("Adversarial cases", "results/adversarial.md")]
    parts = ["# Experiment summary\n\nGenerated by `python run_experiments.py`. "
             "Per-verifier scores are in `results/*.scores.json`; figures in `results/figures/`."]
    for title, path in sections:
        if (ROOT / path).exists():
            parts.append(f"## {title}\n\n" + (ROOT / path).read_text(encoding="utf-8").strip())
    (ROOT / "results/SUMMARY.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("\nwrote results/SUMMARY.md")


def stage_released(args):
    judgments = ROOT / "data/raw/agentrewardbench-judgments"
    if not (judgments / "judgments").exists():
        # About 3.6 GB: every released judge's output on every trajectory, same pinned revision as the data.
        from huggingface_hub import snapshot_download
        snapshot_download(repo_id="McGill-NLP/agent-reward-bench", repo_type="dataset",
                          revision=HF_REVISION, local_dir=str(judgments), allow_patterns=["judgments/**/*.json"])
    run("-m", "baselines.released_judges", "--root", "data/raw/agentrewardbench-judgments", "--output-dir", "results")


def stage_calibration(args):
    run("-m", "analysis.calibration", "--records", LABELS, "--splits", SPLITS,
        "--output", "results/calibration.json", *available(REPORT_VERIFIERS))


def stage_certify(args):
    for axis, alphas in (("outcome", ("0.1", "0.2", "0.3")), ("side_effect", ("0.02", "0.05", "0.1"))):
        run("-m", "verifier.certify", "--records", LABELS, "--splits", SPLITS, "--axis", axis,
            "--alpha", *alphas, "--delta", "0.05", "--reps", "100",
            "--output", f"results/certify-{axis}.json", *available(REPORT_VERIFIERS))


def stage_budgets(args):
    run("-m", "analysis.budgets", "--records", LABELS, "--splits", SPLITS,
        "--output", "results/budgets.json", *available(REPORT_VERIFIERS))


def stage_coverage(args):
    run("-m", "analysis.coverage_audit", "--records", LABELS, "--splits", SPLITS, "--checklists", CHECKLISTS,
        "--hybrid", predictions("hybrid"), "--judge", predictions("llm"), "--output", "results/coverage-audit.json")


def stage_gate_extract(args):
    run("-m", "gate.extract", "--input", DATA, "--splits", SPLITS, "--output", GATE_INPUTS)


def stage_gate(args):
    pilot = ["--limit", str(args.limit)] if args.limit else []
    run("-m", "gate.gate", "run", "--inputs", GATE_INPUTS, "--output", GATE_ACTIONS, "--workers", "12", *pilot)
    run("-m", "gate.gate", "aggregate", "--actions", GATE_ACTIONS, "--records", LABELS,
        "--output", predictions("gate-blind"))


def stage_gate_aware(args):
    # Exploratory variant (docs/experiments.md): scored on the two test splits only.
    pilot = ["--limit", str(args.limit)] if args.limit else []
    for split in ("id_test", "ood_test"):
        run("-m", "gate.gate", "run", "--inputs", GATE_INPUTS, "--output", GATE_AWARE_ACTIONS, "--workers", "12",
            "--with-reasoning", "--split", split, *pilot)
    run("-m", "gate.gate", "aggregate", "--actions", GATE_AWARE_ACTIONS, "--variant", "aware", "--records", LABELS,
        "--splits", SPLITS, "--only-split", "id_test", "--only-split", "ood_test",
        "--output", predictions("gate-aware"))
    # Control (docs/experiments.md): the blind gate scores the step-labeled runs a second time, to show
    # how much a second call alone changes its answers.
    if (ROOT / STEP_LABELS).exists():
        with open(ROOT / STEP_LABELS, encoding="utf-8", newline="") as handle:
            ids = sorted({row["run_id"] for row in csv.DictReader(handle)})
        (ROOT / RETEST_RUNS).write_text("\n".join(ids) + "\n", encoding="utf-8")
        run("-m", "gate.gate", "run", "--inputs", GATE_INPUTS, "--output", GATE_RETEST_ACTIONS, "--workers", "12",
            "--runs", RETEST_RUNS, *pilot)


def stage_permissions(args):
    run("-m", "gate.permissions", "classify", "--inputs", GATE_INPUTS, "--output", PERMISSION_TASKS)


def stage_layers(args):
    comparators = available(("hybrid", "checklist", "llm", "rules", "released-vote", "released-gpt-4o-noscreen",
                             "released-claude-3.7-sonnet-noscreen"))
    labels = ["--step-labels", STEP_LABELS] if (ROOT / STEP_LABELS).exists() else []
    run("-m", "analysis.before_after", "--records", LABELS, "--splits", SPLITS, "--gate-actions", GATE_ACTIONS,
        *labels, "--output", "results/before-after.json", *comparators)
    run("-m", "gate.permissions", "evaluate", "--tasks", PERMISSION_TASKS, "--actions", GATE_ACTIONS,
        "--records", LABELS, "--splits", SPLITS, *labels, "--output", "results/permissions.json")
    if labels:
        run("-m", "analysis.step_labels", "--sheet", STEP_LABELS, "--gate-actions", GATE_ACTIONS,
            "--permissions", PERMISSION_TASKS, "--judge", predictions("llm"), "--records", LABELS,
            "--splits", SPLITS, "--output", "results/step-labels.json")
    if labels and (ROOT / GATE_AWARE_ACTIONS).exists():
        run("-m", "analysis.gate_variants", "--blind", GATE_ACTIONS, "--aware", GATE_AWARE_ACTIONS,
            "--sheet", STEP_LABELS, "--records", LABELS, "--splits", SPLITS, "--output", "results/gate-variants.json",
            *(["--retest", GATE_RETEST_ACTIONS] if (ROOT / GATE_RETEST_ACTIONS).exists() else []))
    for kind, folder in (("alarm", "audits/gate-alarms"), ("judge", "audits/judge-errors")):
        if (ROOT / folder / "audit.csv").exists():
            run("-m", "analysis.error_audit", "summarize", f"{folder}/audit.csv", "--kind", kind)


def stage_paper_figures(args):
    run("-m", "analysis.tikz_figures", "--records", LABELS, "--splits", SPLITS,
        "--calibration", "results/calibration.json", "--output-dir", PAPER_FIGURES,
        "--gate", predictions("gate-blind"))
    # Step-label and audit figures: need the gate's per-action output and the filled label sheets.
    run("-m", "analysis.layer_figures", "--gate-actions", GATE_ACTIONS, "--step-labels", STEP_LABELS,
        "--permissions", PERMISSION_TASKS, "--judge", predictions("llm"), "--records", LABELS, "--splits", SPLITS,
        "--gate-alarms", "audits/gate-alarms/audit.csv", "--judge-errors", "audits/judge-errors/audit.csv",
        "--output-dir", PAPER_FIGURES)


STAGES = {
    "data": (stage_data, False), "rules": (stage_rules, False), "llm": (stage_llm, True),
    "checklists": (stage_checklists, True), "item_scores": (stage_item_scores, True),
    "assemble": (stage_assemble, False), "analysis": (stage_analysis, False),
    "adversarial": (stage_adversarial, False), "figures": (stage_figures, False),
    "summary": (stage_summary, False),
    "released": (stage_released, False), "calibration": (stage_calibration, False),
    "certify": (stage_certify, False), "budgets": (stage_budgets, False), "coverage": (stage_coverage, False),
    "gate_extract": (stage_gate_extract, False), "gate": (stage_gate, True),
    "gate_aware": (stage_gate_aware, True),
    "permissions": (stage_permissions, True), "layers": (stage_layers, False),
    "paper_figures": (stage_paper_figures, False),
}


def main():
    from baselines.llm_judge import MODEL
    parser = argparse.ArgumentParser(description="Run the full verification study.")
    parser.add_argument("--only", choices=list(STAGES), action="append", help="Run only these stages")
    parser.add_argument("--start", choices=list(STAGES), help="Skip the stages before this one")
    parser.add_argument("--skip-llm", action="store_true", help="Skip stages that call the API")
    parser.add_argument("--limit", type=int, help="Pilot: cap each LLM stage at N records or tasks")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--budget", type=float, default=10.0,
                        help="Stop all LLM calls once estimated spend reaches this many USD (default 10)")
    args = parser.parse_args()
    load_dotenv()
    os.environ["LLM_BUDGET_USD"] = str(args.budget)
    import llm_budget
    print(f"LLM budget ${args.budget:.2f}; spent so far ${llm_budget.spent()['usd']:.2f} "
          f"(ledger {llm_budget.LEDGER})")
    names = list(STAGES)
    if args.start:
        names = names[names.index(args.start):]
    if args.only:
        names = [n for n in names if n in args.only]
    needs_llm = any(STAGES[n][1] for n in names) and not args.skip_llm
    if needs_llm and not (os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENROUTER_API_KEY")):
        sys.exit("Set OPENAI_API_KEY or OPENROUTER_API_KEY (environment or .env), or use --skip-llm.")
    for name in names:
        function, uses_llm = STAGES[name]
        if uses_llm and args.skip_llm:
            print(f"\n== skip {name} (needs the API)")
            continue
        needs_items = name == "assemble" and not (ROOT / ITEM_SCORES).exists()
        needs_preds = name == "analysis" and not available(("rules",))
        # The gate's inputs come from the 30 GB processed file; only the LLM stages read them.
        needs_data = name == "gate_extract" and not (ROOT / DATA).exists()
        if needs_items or needs_preds or needs_data:
            print(f"\n== skip {name} (its inputs do not exist yet)")
            continue
        print(f"\n== {name}", flush=True)
        function(args)


if __name__ == "__main__":
    main()
