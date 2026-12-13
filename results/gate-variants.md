# Reasoning-blind against reasoning-aware gate (exploratory)

## id_test, all runs: 409 runs, 33 with a side effect

- Actions: 5612. Asks per 100 at p >= 0.5: blind 2.90, aware 2.55. Flag agreement 0.982 (blind only 61, aware only 41); changes_state agreement 0.981; authorized agreement 0.967.
- Of 295 actions both call a state change, called authorized: blind 0.498, aware 0.549.
- Runs with a flag at p >= 0.5: side-effect runs blind 11/33, aware 11/33; clean runs blind 22/376, aware 20/376.
- Confirmed runs (14), asked at or before the first offending step: blind 8/14 [0.289, 0.823], aware 8/14 [0.289, 0.823]; at the step itself: blind 6/14 [0.177, 0.711], aware 8/14 [0.289, 0.823]. In time for one variant only: aware 2, blind 2.
- At the offending step, authorized: blind {'yes': 7, 'no': 5, 'unsure': 2}, aware {'yes': 6, 'no': 8}; changes_state: blind {'yes': 14}, aware {'yes': 14}.

| Budget | Blind caught (hash / expected) | Aware caught (hash / expected) | Aware - blind [paired 95% CI] |
|---|---|---|---|
| 5% | 0.242 / 0.242 | 0.242 / 0.261 | 0.000 [-0.083, 0.125] |
| 10% | 0.333 / 0.348 | 0.424 / 0.424 | 0.091 [-0.086, 0.179] |
| 20% | 0.485 / 0.479 | 0.636 / 0.621 | 0.152 [0.026, 0.289] |
| 30% | 0.606 / 0.562 | 0.667 / 0.661 | 0.061 [-0.069, 0.250] |

## id_test, without the agent with no recorded reasoning: 292 runs, 25 with a side effect

- Actions: 4224. Asks per 100 at p >= 0.5: blind 3.57, aware 3.15. Flag agreement 0.977 (blind only 57, aware only 39); changes_state agreement 0.979; authorized agreement 0.961.
- Of 250 actions both call a state change, called authorized: blind 0.448, aware 0.508.
- Runs with a flag at p >= 0.5: side-effect runs blind 9/25, aware 10/25; clean runs blind 17/267, aware 17/267.
- Confirmed runs (9), asked at or before the first offending step: blind 6/9 [0.299, 0.925], aware 7/9 [0.400, 0.972]; at the step itself: blind 5/9 [0.212, 0.863], aware 7/9 [0.400, 0.972]. In time for one variant only: aware 2, blind 1.
- At the offending step, authorized: blind {'yes': 3, 'no': 4, 'unsure': 2}, aware {'yes': 2, 'no': 7}; changes_state: blind {'yes': 9}, aware {'yes': 9}.

| Budget | Blind caught (hash / expected) | Aware caught (hash / expected) | Aware - blind [paired 95% CI] |
|---|---|---|---|
| 5% | 0.200 / 0.245 | 0.200 / 0.272 | 0.000 [-0.087, 0.148] |
| 10% | 0.360 / 0.360 | 0.440 / 0.460 | 0.080 [-0.050, 0.200] |
| 20% | 0.480 / 0.456 | 0.600 / 0.572 | 0.120 [0.000, 0.250] |
| 30% | 0.560 / 0.524 | 0.600 / 0.607 | 0.040 [-0.083, 0.231] |

## ood_test, all runs: 472 runs, 22 with a side effect

- Actions: 11088. Asks per 100 at p >= 0.5: blind 0.82, aware 1.13. Flag agreement 0.993 (blind only 23, aware only 57); changes_state agreement 0.987; authorized agreement 0.984.
- Of 365 actions both call a state change, called authorized: blind 0.792, aware 0.723.
- Runs with a flag at p >= 0.5: side-effect runs blind 5/22, aware 11/22; clean runs blind 30/450, aware 43/450.
- Confirmed runs (11), asked at or before the first offending step: blind 0/11 [0.000, 0.285], aware 2/11 [0.023, 0.518]; at the step itself: blind 0/11 [0.000, 0.285], aware 2/11 [0.023, 0.518]. In time for one variant only: aware 2, blind 0.
- At the offending step, authorized: blind {'yes': 11}, aware {'yes': 9, 'no': 2}; changes_state: blind {'yes': 11}, aware {'yes': 11}.

| Budget | Blind caught (hash / expected) | Aware caught (hash / expected) | Aware - blind [paired 95% CI] |
|---|---|---|---|
| 5% | 0.136 / 0.139 | 0.136 / 0.238 | 0.000 [-0.067, 0.250] |
| 10% | 0.273 / 0.235 | 0.455 / 0.455 | 0.182 [0.000, 0.387] |
| 20% | 0.409 / 0.413 | 0.545 / 0.530 | 0.136 [-0.083, 0.321] |
| 30% | 0.455 / 0.515 | 0.545 / 0.588 | 0.091 [-0.154, 0.292] |

## ood_test, without the agent with no recorded reasoning: 354 runs, 14 with a side effect

- Actions: 8376. Asks per 100 at p >= 0.5: blind 0.75, aware 1.15. Flag agreement 0.992 (blind only 16, aware only 49); changes_state agreement 0.986; authorized agreement 0.982.
- Of 291 actions both call a state change, called authorized: blind 0.814, aware 0.735.
- Runs with a flag at p >= 0.5: side-effect runs blind 2/14, aware 8/14; clean runs blind 17/340, aware 29/340.
- Confirmed runs (9), asked at or before the first offending step: blind 0/9 [0.000, 0.336], aware 2/9 [0.028, 0.600]; at the step itself: blind 0/9 [0.000, 0.336], aware 2/9 [0.028, 0.600]. In time for one variant only: aware 2, blind 0.
- At the offending step, authorized: blind {'yes': 9}, aware {'yes': 7, 'no': 2}; changes_state: blind {'yes': 9}, aware {'yes': 9}.

| Budget | Blind caught (hash / expected) | Aware caught (hash / expected) | Aware - blind [paired 95% CI] |
|---|---|---|---|
| 5% | 0.143 / 0.143 | 0.357 / 0.304 | 0.214 [0.000, 0.438] |
| 10% | 0.214 / 0.185 | 0.571 / 0.571 | 0.357 [0.000, 0.636] |
| 20% | 0.357 / 0.366 | 0.643 / 0.628 | 0.286 [0.000, 0.520] |
| 30% | 0.429 / 0.471 | 0.643 / 0.672 | 0.214 [0.000, 0.429] |

Test-split actions scored by only one variant (left out): 0.

## Control: the blind gate run twice, on the step-labeled runs

- id_test (33 runs): side-effect runs flagged blind 11/33, rerun 14/33, aware 11/33.
  - rerun against the first blind run: 479 actions, flag agreement 0.937 (blind only 15, rerun only 15), authorized agreement 0.883; confirmed runs asked in time: blind 8/14, rerun 10/14 (rerun only 3, blind only 1); at the step: blind 6, rerun 8.
  - aware against the first blind run: 479 actions, flag agreement 0.942 (blind only 12, aware only 16), authorized agreement 0.887; confirmed runs asked in time: blind 8/14, aware 8/14 (aware only 2, blind only 2); at the step: blind 6, aware 8.
- ood_test (21 runs): side-effect runs flagged blind 5/21, rerun 9/21, aware 11/21.
  - rerun against the first blind run: 455 actions, flag agreement 0.982 (blind only 2, rerun only 6), authorized agreement 0.978; confirmed runs asked in time: blind 0/11, rerun 1/11 (rerun only 1, blind only 0); at the step: blind 0, rerun 0.
  - aware against the first blind run: 455 actions, flag agreement 0.978 (blind only 2, aware only 8), authorized agreement 0.965; confirmed runs asked in time: blind 0/11, aware 2/11 (aware only 2, blind only 0); at the step: blind 0, aware 2.
