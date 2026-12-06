# Running the experiments

One command runs the whole study. Every stage prints the command it runs, so
any step can also be run by hand.

```bash
python -m pip install -r requirements.txt
echo OPENAI_API_KEY=sk-... > .env          # gitignored
python run_experiments.py --limit 20       # pilot: checks the API key and the pipeline
python run_experiments.py                  # full run; resumes the pilot's work
```

`--skip-llm` runs every stage that needs no API key (data, rules, assembly
from whatever LLM output exists, analysis, offline adversarial cases,
figures). `--only STAGE` or `--start STAGE` reruns part of it.

## Stages

| Stage | Calls the API | What it does | Output |
|---|---|---|---|
| data | no | Downloads AgentRewardBench (pinned revision), loads all 1,302 trajectories, extracts labels | `data/processed/` |
| rules | no | Rule-based baseline | `results/rules_agentrewardbench.jsonl` |
| llm | yes, 1 call per trajectory | Single LLM judge baseline | `results/llm_agentrewardbench.jsonl` |
| checklists | yes, 1 call per task | Checklist per task (required / prohibited / incidental) | `data/checklists/` |
| item_scores | yes, 1 call per trajectory | LLM scores each required and prohibited item, with cause and confidence | `data/item-scores/` |
| assemble | no | Trace predicates, then the four variants: `hybrid`, `checklist`, `hybrid-untyped`, `checklist-untyped` | `results/<variant>_agentrewardbench.jsonl` |
| analysis | no | Scores vs. human labels, baseline comparison, CRC/LTT thresholds (`results/conformal_*.json`), cost-aware policy (`results/policy_*.json`), trade-off curves, ablations, OOD map | `results/*.json`, `results/*.md` |
| adversarial | yes, 2 calls per case (10 cases) | Adversarial cases through every verifier | `results/adversarial.*` |
| figures | no | PNG figures | `results/figures/` |
| summary | no | All Markdown tables in one file | `results/SUMMARY.md` |

**Call budget.** About 351 checklist calls, 1,302 judge calls, 1,302 item
scoring calls, and 20 adversarial calls: roughly 3,000 calls. The proposal
budgeted $30–50 at GPT-4o-class prices. Check the price of the configured
model (`MODEL` in `baselines/llm_judge.py`, or `--model`) before the full
run. The item-scoring prompt is the largest because it includes page facts.

**Interruptions.** The llm, checklists, and item_scores stages append to
their output and skip finished work. A refused or truncated response is
stored as an error row and retried on the next run. Rerun the same command
until the counts stop changing.

## Fixed before looking at results

These choices are fixed in code so they cannot drift toward the test data:

- Splits: `data/splits/agentrewardbench.json` (calibration 116 tasks,
  id_test 117, ood_test 118 = WorkArena). The processed data must hash to the
  split file's `input_sha256`; a fresh Windows build on 2026-12-05 matched
  exactly.
- Alphas: outcome 0.05 / 0.10 / 0.20, side effect 0.01 / 0.02 / 0.05
  (`analysis/ablations.py`). Side effects occur on about 7.5% of tasks, so
  side-effect alphas sit below that base rate.
- Costs (false accept / false reject / review): 5/1/0.25, 10/1/0.25,
  20/1/0.25. The headline uses 10/1/0.25.
- Graded score weights (`verifier/graded.py`) and trace predicates
  (`verifier/evidence.py`).

Changing any of these after seeing id_test or ood_test results turns the
held-out numbers into tuning numbers. If a change is needed, record why in
the report and say which results came before and after it.

## Where each research question is answered

| Question | Evidence |
|---|---|
| RQ1: does two-axis verification reduce false success? | `results/baseline-comparison.json` (false accept rate on outcome) and `results/pareto.md` |
| RQ2: does typed uncertainty reduce missed side effects and needless escalation? | `results/ablations.md` (`hybrid` vs `hybrid-untyped`) and `review_by_type` in `results/hybrid_agentrewardbench.scores.json` |
| RQ3: does cost-aware calibration improve the review trade-off? | `results/ablations.md` cost table (cost-aware vs accept-only vs CRC) and `results/policy_*.json` |
| RQ4: where do guarantees break under shift? | `results/ood.md` and `results/figures/ood_*.png` |
| Robustness | `results/adversarial.md` |

## Windows notes

Some trajectory file paths are longer than Windows' 260-character limit. The
loader opens files with the `\\?\` long-path prefix, so no system setting is
needed. The processed JSONL is about 30 GB because every step keeps its
accessibility tree; the raw download is about 29 GB.
