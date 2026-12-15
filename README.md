# Verifiers That Know When They Are Unsure

CMSC673/473 capstone project. We build and evaluate **post-hoc verifiers** for web agents: a
verifier reviews each finished run, judges whether the task succeeded and whether the agent
caused side effects the user never asked for, and sends the runs it trusts least to a person.

We work on the 1,302 expert-labeled trajectories of
[AgentRewardBench](https://arxiv.org/abs/2504.08942) (ARB). ARB's runs are already recorded, so
we can't change what the agent does, only how well each run is judged. The goal is therefore the
most accurate verifier, not the safest agent. We compare our checklist, hybrid and single
LLM-judge verifiers with the 15 evaluators ARB released, at fixed review budgets (the share of
runs a person can check), and ask how far their confidence can be trusted. All statistics
resample whole tasks, since several agents attempt each task.

Read-only permissions and a pre-action gate are an **exploratory extension**, replayed on the
same recorded runs, to see how much of post-hoc review an earlier check could take over.

The report is [`reports/Final Paper/final_report.tex`](reports/Final%20Paper/final_report.tex).

## Findings

### Post-hoc verifiers

| Verifier | Success AUROC (ID test) | Side-effect AUROC (ID test) | Side-effect runs caught at 20% budget, ID test | Same, WorkArena |
|---|---|---|---|---|
| LLM judge (ours) | 0.904 | 0.703 | 48.5% | 72.7% |
| Checklist (ours) | 0.809 | 0.799 | 66.7% | 59.1% |
| Hybrid (ours) | 0.808 | 0.802 | 69.7% | 63.6% |
| Rules (ours) | 0.563 | 0.612 | 36.4% | 18.2% |
| ARB vote | 0.905 | 0.574 | 27.3% | 50.0% |
| GPT-4o judge (ARB) | 0.853 | 0.591 | 21.2% | 18.2% |
| Claude 3.7 judge (ARB) | 0.836 | 0.586 | 33.3% | 50.0% |

Random review catches 20% at a 20% budget.

- **Success:** a single LLM judge ranks runs as well as a vote over ARB's released evaluators
  (AUROC 0.904 vs. 0.905), and better than our checklist verifier (0.809 [0.754, 0.862]).
  The checklist moves where the verdict falls rather than raising the ceiling: on ID test it
  accepts fewer failed runs than the judge (2.3% vs. 7.2%) but rejects more good ones (56% vs. 36%).
- **Side effects:** at a 20% review budget the hybrid catches 69.7% [48.0, 84.6] of
  in-distribution side-effect runs, against 27.3% [11.8, 42.5] for the ARB vote and 21.2% for
  ARB's GPT-4o judge, no better than random. Against our own LLM judge the hybrid is ahead on
  ID test (69.7% vs. 48.5%) and behind on WorkArena (63.6% vs. 72.7%), with overlapping
  intervals, so we do not claim that checklists help.
- **Confidence:** the LLM judge's stated confidence predicts whether its success verdict is
  right with AUROC 0.855, and isotonic recalibration fitted on the calibration split halves its
  expected calibration error (0.134 to 0.066).
- **Certificates:** over 100 task-level resplits, only the task-level Clopper-Pearson bound
  stayed valid in all 45 settings (held-out risk above alpha in at most 2% of resplits). The
  naive bound exceeded delta = 5% in 2 settings (up to 16%) and TaskBoot in 11 (up to 17%). Valid
  certificates certify little: for side effects at alpha = 0.05 the task-level bound auto-accepts
  at most 2% of runs, and for success at alpha = 0.1 no task-respecting method auto-accepts more
  than 2%.
- Only 49 of 351 task checklists (14%) contain a task-specific prohibited item, and such an
  item fails in only 4 of the 83 side-effect runs (5%): unwanted actions mostly cannot be listed
  in advance.

### Exploratory extension: earlier checks

| Check | Side-effect runs flagged (ID test) | Confirmed harm asked about in time | Cost |
|---|---|---|---|
| Read-only permissions | 3% | 1 of 14 | refuses 0.2 in 100 actions; interrupts 1% of clean runs |
| Pre-action gate (flag at p >= 0.5) | 33% | 8 of 14 (0 of 11 on WorkArena) | asks before about 3 in 100 actions |
| Post-hoc hybrid verifier, 10% of runs reviewed | 55% | none (after the run) | a person reviews 10% of runs |

- 78% of the test side-effect runs, and 24 of the 25 confirmed ones, are in tasks marked as
  needing write access, so permissions can't help there.
- Step labels show that only 25 of ARB's 55 test-split side-effect runs contain an unauthorized
  change. The gate recognized every offending action as a change but judged most of them
  authorized.
- The pre-registered hypothesis that the gate would match the best post-hoc verifier at a 10%
  budget failed. Earlier checks add to post-hoc review; they do not replace it.
- The gate's counts are one sample: run again, it asks in time in 10 of 14 and 1 of 11.
  Showing it the agent's reasoning changed its answers no more than that
  ([`results/gate-variants.md`](results/gate-variants.md)).

Every number in the paper is traced to a file in [`results/phase1-numbers.md`](results/phase1-numbers.md)
and [`results/phase2-numbers.md`](results/phase2-numbers.md).

## Quick start

Python 3.11 or newer (CI tests 3.11 and 3.13).

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests                # 333 tests; no data, network or API key needed
```

**Reproduce every table and figure in the report** from the committed labels and LLM outputs
(no download, no API key, about 15 minutes, mostly the certificate resplits):

```bash
python run_experiments.py --start calibration --skip-llm
git status   # nothing under results/ or reports/ should change
```

To also re-parse ARB's released judges, run `python run_experiments.py --start released --skip-llm`
instead; it first downloads their outputs (3.6 GB).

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
| Processed records (one JSON line per run) | `data/processed/agentrewardbench.jsonl` | 30 GB |
| Labels only (what the analyses read) | `data/processed/agentrewardbench.labels.jsonl` | 222 KB, in git |
| The 15 released judges' outputs (`released` stage) | `data/raw/agentrewardbench-judgments/` | 3.6 GB |
| Task-level splits: calibration, id_test, ood_test (WorkArena) | `data/splits/agentrewardbench.json` | in git |
| Checklists, item scores and trace evidence (LLM outputs) | `data/checklists/`, `data/item-scores/`, `data/state-evidence/` | in git |

The downloads and the 30 GB processed file are gitignored. On Windows no long-path setting is
needed; the loader handles WorkArena's long file names.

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
| `run_experiments.py` | the pipeline: every stage above |
| `llm_budget.py` | shared spending cap for all LLM calls |
| `view_record.py`, `demo_record.py`, `compare_outcomes.py`, `audit_citations.py` | inspection scripts for one run, a demo walk-through, verdict comparison and citation checks; not part of the pipeline |
| `make_bib.py` | builds the report's bibliography from arXiv |

| Folder | What it holds |
|---|---|
| `results/` | every verifier's predictions and every analysis table; `phase1-numbers.md` and `phase2-numbers.md` trace the paper's numbers |
| `audits/` | the human labels and audits, with one packet per labeled run |
| `docs/` | how to run things, pre-registrations, and the original verifier's design notes |
| `reports/` | the final report ([build instructions](reports/Final%20Paper/README.md)), the proposal, its feedback, the presentation and the literature review |
| `research_notes/` | source notes behind the literature review |

## Building the report

The report compiles with pdfLaTeX in the ICML 2027 style; see
[`reports/Final Paper/README.md`](reports/Final%20Paper/README.md). To rebuild the bibliography
from arXiv metadata first:

```bash
python make_bib.py --citations "reports/Final Paper/citations.txt" \
    --manual "reports/Final Paper/manual.bib" --output "reports/Final Paper/final_report.bib"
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
