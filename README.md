# Verifiers That Know When They Are Unsure

ML capstone project investigating two-axis verification of computer
agents: task success and harmful side effects.

The verifier uses checklist-based checks, trajectory evidence, typed
uncertainty, and cost-aware calibration to accept, reject, or escalate a
result for human review.

## Quick start

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests          # no data or API key needed
echo OPENAI_API_KEY=sk-... > .env             # gitignored
python run_experiments.py --limit 20          # pilot run
python run_experiments.py                     # full study; resumes the pilot
```

`run_experiments.py` downloads the data, runs every verifier, and writes all
tables to `results/SUMMARY.md` and figures to `results/figures/`. See
[docs/experiments.md](docs/experiments.md) for stages, cost, and what is
fixed in advance.

## Results

In-distribution test set, against human labels:

| Verifier | Failed runs accepted | Good runs rejected | Side effects missed | Side-effect false alarms |
|---|---|---|---|---|
| Rules | 0% | 51% | 64% | 7% |
| LLM judge | 7.2% | 36% | 55% | 4% |
| Checklist | 2.3% | 56% | 52% | 2% |
| Hybrid | 2.3% | 56% | 42% | 6% |

See the [experiment report](docs/experiment-report.md) for the findings and
limitations.

## Pipeline

```
trajectory ──► checklist (LLM, per task: required / prohibited / incidental)
          │
          ├──► item scores (LLM: pass/fail/unknown + cause + confidence)
          └──► trace predicates (answered? unrequested state-changing click?)
                     │
                     ▼
     two-axis aggregation ──► outcome + side-effect labels
                     │
     uncertainty typing (epistemic / aleatoric / out of scope) + graded score
                     │
     calibration (CRC / LTT) + cost-aware policy ──► accept / reject / escalate
```

| Code | What it does |
|---|---|
| `loaders/` | AgentRewardBench and OSWorld loaders, fixed splits |
| `baselines/` | rule-based checker, single LLM judge, scoring vs. human labels |
| `verifier/checklist.py`, `verifier/scorer.py` | checklist generation and item scoring |
| `verifier/evidence.py` | trace predicates used as state evidence |
| `verifier/hybrid.py`, `verifier/uncertainty.py`, `verifier/graded.py` | aggregation, uncertainty types, graded scores |
| `verifier/assemble.py` | builds hybrid, checklist-only, and untyped variants offline |
| `verifier/conformal.py`, `verifier/policy.py` | CRC/LTT thresholds and cost-aware policy |
| `analysis/` | comparison curves, ablations, OOD map, adversarial cases, figures |

## Docs

- [Data loading and splits](docs/data-loading.md)
- [Hybrid verifier](docs/hybrid-verifier.md)
- [Review thresholds (conformal)](docs/review-thresholds.md)
- [Cost-aware policy](docs/cost-aware-policy.md)
- [Running the experiments](docs/experiments.md)
- [Experiment report](docs/experiment-report.md)
- [Literature matrix](docs/literature_matrix.md)

## D1 — Minimum (Setup)

- [x] Create public shared repository and add all teammates
- [x] Set up GitHub Actions for tests and reproducibility checks
- [x] Complete literature matrix
- [x] Build AgentRewardBench and OSWorld data loaders
- [x] Document calibration, in-distribution test, and OOD test splits

## D2 — Baseline

- [x] Build rule-based browser verifier
- [x] Build single-LLM judge (GPT-6 Luna)
- [x] Score verifiers against human labels
- [x] Add unit tests for the baselines
- [x] Run baselines on the full AgentRewardBench data

## D3 — Core Study

- [X] Generate task checklists (required items, prohibited side effects, incidental changes)
- [X] Score checklist items with an LLM
- [X] Aggregate evidence into outcome and side-effect labels
- [X] Build hybrid state-plus-LLM verifier
- [x] Build trace-predicate state evidence and graded scores

## D4 — Research Extension

- [x] Classify uncertainty as epistemic, aleatoric, or out-of-scope
- [x] Choose review thresholds with conformal risk control on the calibration split
- [x] Add cost-aware accept / reject / escalate policy

## D5 — Full Result

- [x] Add a single-judge and rule-based baseline comparison report
- [x] Build ablations on uncertainty typing, state evidence, and cost-aware thresholds
- [x] Build the map of where guarantees break on the OOD split
- [x] Build adversarial test cases
- [x] Write experiment report
- [x] Run the full study and fill the report's results

## Comparing verifiers

```bash
python compare_outcomes.py \
  results/rules_agentrewardbench.jsonl \
  results/llm_agentrewardbench.jsonl \
  results/hybrid_agentrewardbench.jsonl \
  --splits data/splits/agentrewardbench.json \
  --output results/baseline-comparison.json
```

The comparison covers every record. Pass `--limit N` to compare only the
first N records while iterating on a small sample.
