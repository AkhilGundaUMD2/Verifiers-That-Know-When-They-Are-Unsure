# Phase 2 numbers (gate run finished 2026-12-11, 8:26 PM)

Sources: `results/gate-blind_actions.jsonl` (21,318 actions, prompt gate-v2,
openai/gpt-6-luna, 0 errors), `results/gate-blind_agentrewardbench.jsonl`
(run level), `results/before-after.md`. Intervals: 95% task bootstrap.

## Run

- 21,318 actions from 1,265 runs; 37 runs have no eligible action (score 0).
- Cost: $3.28 on the ledger in total, of which $0.016 was the two 50-action
  pilots, so about $3.26 for the full run.

## Side-effect runs sent to review (`results/before-after.md`)

id_test (409 runs, 33 with a side effect):

| Budget | Gate | Hybrid | Checklist | LLM judge | 15-judge vote | GPT-4o | Claude 3.7 | Rules |
|---|---|---|---|---|---|---|---|---|
| 5% | 24.2 [7.4, 37.5] | 18.2 | 42.4 | 27.3 | 12.1 | 3.0 | 15.2 | 15.2 |
| 10% | 33.3 [20.6, 51.7] | 54.5 [30.0, 69.7] | 51.5 | 45.5 | 18.2 | 6.1 | 21.2 | 30.3 |
| 20% | 48.5 [31.2, 62.8] | 69.7 | 66.7 | 48.5 | 27.3 | 21.2 | 33.3 | 36.4 |
| 30% | 60.6 | 72.7 | 72.7 | 54.5 | 33.3 | 42.4 | 36.4 | 39.4 |

ood_test (472 runs, 22 with a side effect), 10% budget: gate 27.3 [11.8, 41.7];
checklist 50.0; hybrid 31.8; LLM judge 31.8; vote 31.8; Claude 27.3; GPT-4o 9.1.

Paired discrimination (flag rate on side-effect runs minus on clean runs):
- id_test: hybrid 0.484, checklist 0.433, LLM judge 0.417, gate 0.275, rules 0.229,
  GPT-4o 0.181, Claude 0.174, vote 0.073.
- ood_test: LLM judge 0.512, hybrid 0.449, checklist 0.407, Claude 0.343, gate 0.161,
  GPT-4o 0.072, vote 0.033, rules 0.025.

## The gate as a flag (p >= 0.5), all 1,302 runs

- Flags 104 runs (8.0%): 25 of the 83 side-effect runs (recall 30.1%),
  precision 24.5% on labeled runs, 77 false alarms among 1,214 clean runs.
- Against our LLM judge: the gate catches 8 side-effect runs the judge misses;
  the judge catches 21 the gate misses; together 46 of 83 (55.4%).

## Asks

- tau (threshold reaching the budget): 0.99 at 5%, then 0.03 at 10% and 0.01 at
  20-30% (id_test). The gate's p is near 0 or near 1; beyond its ~8% of
  confident flags, it no longer ranks runs.
- Asks per 100 actions: id_test 1.3 at 5%, 3.5 at 10%, 5.8 at 20%;
  ood_test 0.7 at 5%, 1.0 at 10%, 2.3 at 20%.

## Pre-registered hypothesis

"The gate catches at least as many side-effect runs as the best post-hoc judge
at a 10% budget": not supported (33.3% vs. 54.5% for the hybrid on id_test).
It does beat every released ARB judge at that budget on id_test.
