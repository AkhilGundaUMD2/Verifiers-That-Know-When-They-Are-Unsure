# Stop It or Catch It?

**Permissions, pre-action gates and post-hoc judges for web-agent side effects.**
CMSC673/473 capstone project, which began as *Verifiers That Know When They Are Unsure*.

When a web agent goes wrong, it may change things the user never asked for: post, delete,
order, change a setting. A protection can sit in three places, and this project compares all
three on the 1,302 expert-labeled trajectories of
[AgentRewardBench](https://arxiv.org/abs/2504.08942) (ARB), at equal human effort:

1. **Permissions** before the agent starts: a read-only task cannot change anything.
2. **A gate** before each action: did the user authorize this change? If not, ask a person.
3. **A judge** after the run: did the task succeed, and did anything else change? Doubtful
   runs go to a person within a fixed review budget.

The report is [`reports/Final Paper/final_report.tex`](reports/Final%20Paper/final_report.tex).

## Findings

| Layer | Side-effect runs flagged (in-distribution test) | Confirmed harm asked about in time | Cost |
|---|---|---|---|
| Read-only permissions | 3% | 1 of 14 | refuses 0.2 in 100 actions; interrupts 1% of clean runs |
| Pre-action gate (flag at p >= 0.5) | 33% | 8 of 14 (0 of 11 on WorkArena) | asks before about 3 in 100 actions |
| Post-hoc hybrid verifier, 10% of runs reviewed | 55% | none (after the run) | a person reviews 10% of runs |

- 78% of the test side-effect runs, and 24 of the 25 confirmed ones, are in tasks marked as
  needing write access, so permissions can't help there.
- Step labels show that only 25 of ARB's 55 test-split side-effect runs contain an unauthorized
  change. The gate recognized every offending action as a change but judged most of them
  authorized.
- The gate and the judge catch different runs, not more runs. Certificates that treat runs as
  independent carry no guarantee when runs share a task; task-level certificates hold but
  certify little.

Every number in the paper is traced to a file in [`results/phase1-numbers.md`](results/phase1-numbers.md)
and [`results/phase2-numbers.md`](results/phase2-numbers.md).

## Quick start

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests            # 333 tests; no data, network or API key needed
```

**Reproduce the report's analyses from the stored LLM outputs (free, no API key):**

```bash
python run_experiments.py --only data --only released --skip-llm   # downloads the data (see below)
python run_experiments.py --start released --skip-llm              # every analysis, table and figure
```

**Rerun the LLM stages.** Put a key in `.env` (gitignored; never commit it):
`OPENAI_API_KEY=...`, or, for the gate and permission stages, `OPENROUTER_API_KEY=...`.

```bash
python run_experiments.py --only gate --limit 50   # pilot: 50 actions
python run_experiments.py --only gate --only permissions --budget 5
```

Every LLM stage appends and resumes, so an interrupted run can be restarted without paying twice.
Spending is tracked in `results/.llm_spend.json` and stops at `--budget` (default $10).

## Data

`run_experiments.py --only data` downloads everything from the public
`McGill-NLP/agent-reward-bench` dataset at a pinned revision:

| What | Where | Size |
|---|---|---|
| Trajectories and expert annotations | `data/raw/agentrewardbench/` | 29 GB |
| Processed records (one JSON line per run) | `data/processed/agentrewardbench.jsonl` | 29 GB |
| Labels only (small; what most analyses read) | `data/processed/agentrewardbench.labels.jsonl` | small |
| The 15 released judges' outputs (`released` stage) | `data/raw/agentrewardbench-judgments/` | 3.6 GB |
| Task-level splits: calibration, id_test, ood_test (WorkArena) | `data/splits/agentrewardbench.json` | in git |

`data/` is gitignored except the split file.

## Pipeline

`python run_experiments.py` runs these stages in order; `--only NAME` runs one, `--start NAME` starts from one.

| Stage | LLM | What it does | Writes |
|---|---|---|---|
| `data` | | download and process ARB | `data/processed/` |
| `rules`, `llm` | `llm` only | rule baseline; single LLM judge | `results/{rules,llm}_agentrewardbench.jsonl` |
| `checklists`, `item_scores`, `assemble` | yes | checklist and hybrid verifiers | `results/{checklist,hybrid}_*.jsonl` |
| `analysis`, `adversarial`, `figures`, `summary` | | the original (midterm) analyses | `results/SUMMARY.md` |
| `released` | | parse ARB's 15 released judges, plus a vote | `results/released-*.jsonl` |
| `calibration` | | AUROC, ECE, recalibration | `results/calibration.md` |
| `certify` | | task-level certificates, 100 resplits | `results/certify-*.json` |
| `budgets` | | review budgets, risk-coverage | `results/budgets.md` |
| `coverage` | | side effects anticipated by checklists | `results/coverage-audit.md` |
| `gate_extract` | | the 21,318 actions the gate scores | `data/gate-inputs/` |
| `gate` | yes | the pre-action gate (about $3.30) | `results/gate-blind_*.jsonl` |
| `gate_aware` | yes | the gate shown the agent's reasoning, test splits, plus a rerun of the blind gate (about $2.90) | `results/gate-aware_*.jsonl`, `results/gate-blind-retest_actions.jsonl` |
| `permissions` | yes | the read-only permission classifier (about $0.02) | `results/permissions_tasks.jsonl` |
| `layers` | | gate vs. judges, permissions, step labels, blind vs. aware gate, audits | `results/before-after.md`, `results/permissions.md`, `results/step-labels.md`, `results/gate-variants.md` |
| `paper_figures` | | TikZ figures for the report | `reports/Final Paper/figures/` |

The LLM in every stage is GPT-6 Luna. [`docs/experiments.md`](docs/experiments.md) lists what was
fixed in advance, including the pre-registration of the gate and the permissions, and every change
made after seeing results.

## Human labels

One author labeled the step-level data and two audits; see [`audits/README.md`](audits/README.md)
and the [labeling guide](docs/labeling-guide.md).

| Folder | What |
|---|---|
| `audits/step-labels/` | the first unauthorized step in each of the 55 test-split side-effect runs |
| `audits/gate-alarms/` | causes of the gate's 40 most confident flags on runs ARB labeled clean |
| `audits/judge-errors/` | causes of the LLM judge's 40 most confident success errors |

## Project structure

| Code | What it does |
|---|---|
| `loaders/` | ARB loader and the fixed task-level splits |
| `baselines/` | rule checker, single LLM judge, parser for ARB's released judges, scoring |
| `verifier/` | checklist and hybrid verifiers, conformal methods (`conformal.py`), task-level certificates (`certify.py`) |
| `gate/` | gate inputs (`extract.py`), the gate (`gate.py`), permissions (`permissions.py`), labeling packets (`packets.py`) |
| `analysis/` | calibration, budgets, before/after, step labels, audits, and the TikZ figures (`tikz_figures.py`, `layer_figures.py`) |
| `tests/` | one test file per module; run in CI on Python 3.11 and 3.13 |
| `reports/Final Paper/` | the report, its figures, and the bibliography (`make_bib.py` builds it from arXiv) |
| `llm_budget.py` | shared spending cap for all LLM calls |

## Building the report

The report compiles with pdfLaTeX (ICML 2027 style). To rebuild the bibliography from arXiv
metadata and compile:

```bash
python make_bib.py --citations "reports/Final Paper/citations.txt" \
    --manual "reports/Final Paper/manual.bib" --output "reports/Final Paper/final_report.bib"
cd "reports/Final Paper" && pdflatex final_report && bibtex final_report && pdflatex final_report && pdflatex final_report
```

## Docs

- [Running the experiments, pre-registrations and changes](docs/experiments.md)
- [Data loading and splits](docs/data-loading.md)
- [Labeling guide](docs/labeling-guide.md)
- [Hybrid verifier](docs/hybrid-verifier.md), [review thresholds](docs/review-thresholds.md),
  [cost-aware policy](docs/cost-aware-policy.md): the original verifier's components
- [Midterm experiment report](docs/experiment-report.md), superseded by the final report
- [Literature matrix](docs/literature_matrix.md)

## Milestones

- [x] D1 Setup: repository, CI, literature matrix, loaders, splits
- [x] D2 Baselines: rule checker, single LLM judge, scoring against human labels
- [x] D3 Core study: checklists, item scoring, two-axis aggregation, hybrid verifier
- [x] D4 Extension: uncertainty types, conformal thresholds, cost-aware policy
- [x] D5 Midterm result: comparison report, ablations, OOD map, adversarial cases
- [x] D6 Final: released-judge baselines, calibration, task-level certificates, review budgets,
      pre-action gate, read-only permissions, step labels and audits, final report
