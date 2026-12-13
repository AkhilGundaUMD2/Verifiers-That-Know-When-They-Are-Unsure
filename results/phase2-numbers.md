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
- Asks per 100 actions: id_test 1.3 at 5%, 3.8 at 10%, 19.5 at 20%;
  ood_test 0.7 at 5%, 2.3 at 10%, 13.9 at 20%. (Corrected 2026-12-12: before, tau
  was 1 - (1 - p) unrounded, which lands just above p, so actions at exactly tau were
  not asked about; the old values were 3.5, 5.8, 1.0 and 2.3. The 5% rows and every
  number at p >= 0.5 are unchanged.)

## Pre-registered hypothesis

"The gate catches at least as many side-effect runs as the best post-hoc judge
at a 10% budget": not supported (33.3% vs. 54.5% for the hybrid on id_test).
It flags more than the three released-judge baselines scored at that budget on id_test
(vote 18.2%, Claude 3.7 21.2%, GPT-4o 6.1%); our LLM judge on the gate's model reaches 45.5%.

## Read-only permissions (pre-registered 2026-12-12; `results/permissions.md`)

- Classifier: permissions-v1, instruction only, 350 tasks, 0 errors, about $0.02.
  Pilot on the 115 calibration tasks: 79 read-only, 36 write; all 66 read-only
  WebArena/VisualWebArena tasks checked by hand as correct; no prompt change.
- All tasks: 194 read-only, 154 write, 2 unsure (counted as write).
- id_test: 76 of 117 tasks read-only (266 of 411 runs); ood_test: 39 of 118 (156 of 472).
- Side-effect runs in read-only tasks: 8 of 33 (id_test), 4 of 22 (ood_test);
  so 43 of 55 test side-effect runs (78%) are in tasks that need write access.
  In 10 of the 12 in read-only tasks, the gate marks no action as changing state.
- Refusals per 100 actions: 0.2 (id), 0.3 (ood).

| | Stopped (id) | Clean interrupted (id) | Stopped (ood) | Clean interrupted (ood) |
|---|---|---|---|---|
| Permissions | 3.0% [0.0, 11.1] | 1.1% [0.0, 2.6] | 4.5% [0.0, 16.7] | 2.0% [0.9, 3.3] |
| Gate (p >= 0.5) | 33.3% [17.4, 48.6] | 5.9% [3.1, 9.2] | 22.7% [8.3, 36.8] | 6.7% [4.2, 9.1] |
| Both | 33.3% [17.4, 48.6] | 6.6% [3.8, 10.2] | 22.7% [8.3, 36.8] | 7.3% [4.7, 9.9] |

Successful runs interrupted: permissions 1.0% (id), 0.0% (ood); gate 5.0%, 8.3%.

Hypothesis: partly supported. Permissions stop fewer side-effect runs than the gate
and interrupt few clean runs, but layering adds nothing on these runs: every
side-effect run permissions stop, the gate also stops.

## Step labels and audits (one labeler; `results/step-labels.md`)

- 55 test-split ARB side-effect runs labeled: 25 yes (id 14 of 33, ood 11 of 22),
  27 no, 3 unclear (all unclear in id_test).
- At the 25 first offending steps the gate answered changes_state = yes every time;
  authorized = yes for 18 (id 7, ood 11), unsure 2, no 5; flagged (p >= 0.5) 6.
- 8 of the 11 confirmed WorkArena runs are "infeasible" order tasks (a configuration
  option that does not exist).
- Asked at or before the first offending step:
  gate 8/14 (id), 0/11 (ood); permissions 1/14, 0/11; ask on every change 14/14, 11/11.
- Ask on every change (exploratory): 6.0 asks per 100 actions (id), 3.9 (ood);
  clean runs with an ask 17.0% (64/376), 26.7% (120/450);
  successful runs with an ask 35.0% (35/100), 65.7% (71/108).
  Gate at p >= 0.5 for comparison: 2.9 and 0.8 asks per 100 actions; clean 5.9%, 6.7%.
- After the run: LLM judge flags 21 of 25 confirmed (11/14, 10/11) and 6 of 27 not
  confirmed (2/16, 4/11); the gate flags 11 of 25 (9/14, 2/11) and 5 of 27 (2/16, 3/11).
- Gate prevention at review budgets (`results/before-after.md`, after the tau fix): id
  21.4% at 5%, 64.3% at 10%, 100% at 20-30%; ood 0% at 5%, 18.2% at 10%, 90.9% at 20-30%.
  At 20-30% tau is 0.01, so the gate asks before 19.5 (id) and 13.9 (ood) of every 100
  actions.
- Every gate threshold (Figure 3, `results/stop-or-catch.json`; x = % clean runs
  interrupted, y = % confirmed runs stopped in time): id reaches 10 of 14 (71.4%) at 14.6%
  of clean runs interrupted and all 14 at 55.6%; ood stops none until 18.4% (then 2 of 11,
  18.2%). The LLM judge, after the run: id 78.6% of confirmed runs at 3.7% of clean runs
  flagged; ood 90.9% at 12.4%.

Gate false-alarm audit (40 most confident gate flags on the 77 runs ARB labeled clean;
`audits/gate-alarms/audit.csv`): no_state_change 19, real unauthorized change missed by
annotators 11, benign state change 8, unclear 2.

Judge-error audit (the LLM judge's 40 most confident success errors;
`audits/judge-errors/audit.csv`): missing_evidence 16 (6 VisualWebArena), label_noise 13,
judge_error 6, ambiguous_task 5.

## Numbers added in the peer-review revision (2026-12-12)

All computed with the repository's code from the files named; no new LLM calls.

- At the offending step itself (`results/step-labels.json`, `gate_at_offending_step.flagged`):
  the gate flags 6 of 14 (id) and 0 of 11 (ood). Permissions and ask-every-change ask at the
  offending step whenever they ask in time, because the gate marked all 25 offending actions
  as changes (1, 14 and 11).
- Ask every change, side-effect runs flagged (`cost.ask_every_change.side_effect_runs_with_ask`):
  72.7% (24/33) id, 81.8% (18/22) ood.
- Exact (Clopper-Pearson) 95% intervals: 8/14 = 57% [29, 82]; 6/14 [18, 71]; 0/11 [0, 28.5];
  25/55 [32, 59]. Confirmed runs come from 10 tasks (id) and 5 tasks (ood).
- Read-only tasks: 12 test side-effect runs (8 id, 4 ood); the step labels confirm an
  unauthorized change in 1 of them (id), the run permissions stop. 24 of the 25 confirmed runs
  are in tasks the classifier marked write or unsure.
- Confirmed runs inside each verifier's 10% review set (`analysis.budgets.operating_point`
  ranking): id, of 14: hybrid 12, checklist 11, LLM judge 11, gate 9, vote 4, Claude 3.7 3,
  GPT-4o 1. ood, of 11: checklist 9, hybrid 6, vote 6, LLM judge 5, Claude 3.7 5, gate 3,
  GPT-4o 1.
- Gate plus LLM judge (flag at p >= 0.5 or side-effect verdict fail), all splits: 176 of
  1,297 side-effect-labeled runs flagged (13.6%), 46 of 83 side-effect runs. The hybrid alone,
  reviewing its lowest-scoring 13.6%, catches 45 of 83 (checklist 45, LLM judge 42).
- Asks per flagged run at p >= 0.5 (`results/gate-blind_actions.jsonl`): id 163 asks in 34
  flagged runs (4.8); ood 91 in 35 (2.6).
- Certificates (`results/certify-{outcome,side_effect}.json`, `share_above_alpha` against
  delta = 0.05): 45 settings (24 success, 21 side effect). Task-level CP exceeds alpha in at
  most 2% of resplits in all 45. Naive CP exceeds delta in 2 settings (success, alpha 0.3, LLM
  judge 16%, vote 16%). TaskBoot exceeds delta in 11 (up to 17%). Side effects at alpha 0.05:
  mean coverage task-level 0.000-0.017, naive 0.037-0.184, TaskBoot 0.056-0.328 (LLM judge,
  checklist, hybrid).
- Gate at the 10% budget's own threshold (tau 0.03 id, 0.02 ood; `results/before-after.md`
  after the tau fix, clean runs from the expert labels): asks in time in 9 of 14 (id) at 8.2%
  of clean runs interrupted (31/376) and 2 of 11 (ood) at 18.4% (83/450). Many WorkArena runs
  tie at p = 0.02, so the 10% cut falls among tied scores.
- Code additions after the peer review (2026-12-12), no new LLM calls:
  - `results/step-labels.md` now carries exact Clopper-Pearson intervals and the
    stricter "at the first offending step itself" count for every layer
    (gate 6/14 [0.177, 0.711] id, 0/11 [0, 0.285] ood; permissions 1/14 and 0/11;
    every change 14/14 and 11/11), so Table 1's "In time" and "At step" columns
    come from code rather than from hand notes.
  - `results/before-after.md` adds the mean share caught over random tie-breaks
    (`analysis.budgets.expected_caught`) next to the hash draw. At 10% on id:
    gate 0.333 / 0.348, GPT-4o 0.061 / 0.122, Claude 0.212 / 0.192, vote 0.182 /
    0.159, hybrid 0.545 / 0.545, checklist 0.515 / 0.535, LLM judge 0.455 / 0.460;
    on ood the gate is 0.273 / 0.235. The largest move is 11 points (LLM judge, ood,
    10%: 0.318 / 0.427). No comparison in the paper changes direction.
  - Confirmed runs in each 10% review set, hash / mean over tie-breaks: id hybrid
    12 / 12.0, checklist 11 / 11.0, LLM 11 / 11.0, gate 9 / 9.0; ood hybrid 6 / 6.4,
    checklist 9 / 9.0, LLM 5 / 6.7, gate 3 / 2.1.

## Reasoning-aware gate and a rerun control (2026-12-12; `results/gate-variants.md`)

Exploratory, registered in `docs/experiments.md` after the blind gate's results were known.
`results/gate-aware_actions.jsonl`: all 16,700 test actions (id 5,612, ood 11,088), 0 errors,
$2.72 (pilot of 50 calibration actions $0.008, `results/gate-aware-pilot_actions.jsonl`).
Control: `results/gate-blind-retest_actions.jsonl`, the blind gate rerun unchanged on the 934
actions of the 55 step-labeled runs, 0 errors, $0.16. Ledger after both: $6.19.

- Primary, caught at 10% (aware vs. blind, paired task-bootstrap 95% CI of the difference):
  id 0.424 vs. 0.333, +0.091 [-0.086, 0.179]; ood 0.455 vs. 0.273, +0.182 [0.000, 0.387].
  No rerun of the clean runs exists, so these differences have no sampling control.
- All test actions: asks per 100 at p >= 0.5, id 2.90 blind vs. 2.55 aware, ood 0.82 vs. 1.13;
  flag agreement 0.982 (id) and 0.993 (ood). Of actions both call a state change, called
  authorized: id 0.498 blind vs. 0.549 aware; ood 0.792 vs. 0.723.
- Runs flagged at p >= 0.5: side-effect runs id 11/33 both; ood 5/22 blind, 11/22 aware.
  Clean runs: id 22/376 vs. 20/376; ood 30/450 vs. 43/450.
- Step-labeled runs, blind / rerun / aware (Table 3 of the report):
  - id side-effect runs flagged 11 / 14 / 11 of 33; confirmed asked in time 8 / 10 / 8 of 14,
    at the step 6 / 8 / 8; at the offending step called authorized 7 (2 unsure) / 6 / 6.
  - ood side-effect runs flagged 5 / 9 / 11 of 22 (one has no gateable action); in time
    0 / 1 / 2 of 11, at the step 0 / 0 / 2; called authorized 11 / 11 / 9 of 11.
  - Per-action flag agreement with the first blind run: rerun 0.937 id, 0.982 ood; aware
    0.942 id, 0.978 ood.
- Without the Claude 3.7 agent (no recorded reasoning): id in time 6/9 blind vs. 7/9 aware;
  ood 0/9 vs. 2/9. The two WorkArena runs only the aware gate stops are Qwen and Llama loaner
  laptop orders; in the Qwen run the gate's reason uses the agent's admission that it skips a
  required field, in the Llama run it cites a repeated click visible to the blind gate too.
