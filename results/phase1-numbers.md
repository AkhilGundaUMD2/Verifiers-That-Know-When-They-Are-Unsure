# Phase 1 numbers (frozen 2026-12-11)

Every Phase 1 number in `reports/Final Paper/final_report.tex` comes from this
file, and each line names the results file it was read from. Splits are
task-level: calibration 116 tasks, id_test 117, ood_test 118 (WorkArena).
Intervals are 95% task-bootstrap intervals.

## Labels (`data/processed/agentrewardbench.labels.jsonl`)

- 1,302 runs; 1,289 with a success label; 83 with an expert side effect (6.4%).
- id_test: 405 runs with a success label (75.3% failed), 409 with a side-effect
  label (8.1% positive). ood_test: 472 runs (77.1% failed; 4.7% side effects).

## Released ARB judges reproduce the paper (`results/released-*.jsonl`)

- GPT-4o (accessibility tree), success precision/recall: 71.0 / 83.7 here vs.
  69.8 / 83.1 in Lù et al. Functional (rule) check: 85.1 / 57.3 vs. 83.8 / 55.9.
- GPT-4o flags a side effect on 1,008 of 1,302 runs (77.4%).
- Side effects, precision/recall: GPT-4o 7.7 / 92.8; Claude 3.7 Sonnet
  14.3 / 34.9; ARB vote (14 judges vote on success, the 11 with a side-effect verdict on side effects; the pre-registration calls it the ARB vote) 7.6 / 69.9; our LLM judge 31.1 / 45.8.
- Success, precision/recall: our LLM judge 84.0 / 49.6; ARB vote 70.1 / 82.8.
  (Computed on all labeled runs with `analysis.budgets.verdict_pr`.)

## Calibration (`results/calibration.md`, id_test)

- Success AUROC: our LLM judge 0.904 [0.861, 0.938]; ARB vote 0.905
  [0.873, 0.936]; GPT-4o 0.853; checklist 0.809 [0.754, 0.862]; rule 0.563.
- Side-effect AUROC: checklist 0.799 [0.683, 0.889]; hybrid 0.802; LLM judge
  0.703 [0.597, 0.796]; vote 0.574; GPT-4o 0.591; Claude 0.586.
- Success ECE: LLM judge 0.134 → 0.066 after isotonic recalibration fitted on
  the calibration split; checklist 0.145 → 0.061; vote 0.119 → 0.068.
- Confidence → correctness AUROC is 0.500 for the yes/no judges with no graded
  score (GPT-4o, functional); Claude 3.7's 7 unknown verdicts give it a third
  score value, so it gets 0.514 / 0.498 (id success / side effect) and 0.518 /
  0.498 (ood) (`calibration.md`); 0.855 for our LLM judge's stated confidence (success).

## Review budgets (`results/budgets.md`, budget 20%)

- Side effects, share of side-effect runs sent to review, id_test:
  hybrid 0.697 [0.480, 0.846]; checklist 0.667; LLM judge 0.485 [0.286, 0.652];
  rule 0.364; Claude 0.333; vote 0.273 [0.118, 0.425]; GPT-4o 0.212; random 0.200.
- Same, ood_test: LLM judge 0.727 [0.417, 0.903]; hybrid 0.636 [0.438, 0.842];
  checklist 0.591; Claude 0.500; vote 0.500; GPT-4o 0.182; rule 0.182.
- Success: all verifiers 0.216-0.266 on id_test (random 0.200); the 75% failure
  base rate caps this measure, so the paper uses risk-coverage instead
  (`reports/Final Paper/figures/budgets.tex`).

## Certificates (`results/certify-*.json`, 100 task-level half resplits of
calibration+id_test, delta 0.05; "share" = share of resplits whose test-half
risk exceeds alpha; "cov" = mean share of runs auto-accepted)

- Task-level Clopper-Pearson: share <= 0.02 in every setting.
- Naive Clopper-Pearson: share up to 0.16 (LLM judge and vote, success, alpha 0.3).
- TaskBoot: share up to 0.17 (vote, success, alpha 0.3); 0.15 (LLM judge).
- CRC (expected joint risk): share up to 0.42 on its own target, as an
  in-expectation guarantee allows.
- Cost of validity, side effects, alpha 0.1, coverage: hybrid task-CP 0.51 vs.
  naive 0.97 vs. TaskBoot 0.97; LLM judge 0.48 vs. 0.97 vs. 0.97.
- Success, alpha 0.1: no task-respecting method auto-accepts more than 2% of
  runs for any verifier.
- The test half is finite, so sampling noise adds to every share; the shares
  are evidence about validity, not a proof of it.

## Coverage of prohibited items (`results/coverage-audit.md`)

- 49 of 351 task checklists (14%) have a task-specific prohibited item.
- Of the 83 side-effect runs: 4 (5%) anticipated by a task-specific item,
  37 (45%) by a generic item only, 42 (51%) missed.
- Our LLM judge on the same runs: 38 of 83 caught, 84 false alarms on 1,214 runs.

## Typed uncertainty (`results/hybrid_agentrewardbench.jsonl`, `results/ablations.md`)

- 146 of 1,302 runs receive an uncertainty type; all 146 are "epistemic".
- Typed and untyped variants give identical outcome thresholds and risks.

## Verdict trade-off on id_test (recomputed 2026-12-12 from the prediction files)

Source: `results/{checklist,hybrid,llm}_agentrewardbench.jsonl` with the expert labels and the
split file; a run is "accepted" when its outcome verdict is pass and "rejected" when it is fail.

- Failed runs accepted (of 305): checklist 2.3%, hybrid 2.3%, LLM judge 7.2%.
- Good runs rejected (of 100): checklist 56.0%, hybrid 56.0%, LLM judge 36.0%.
