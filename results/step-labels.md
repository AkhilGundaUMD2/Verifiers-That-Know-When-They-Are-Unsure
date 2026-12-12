# Step labels: what ARB's side effects are, and which layer asks in time

## id_test

- Labeled ARB side-effect runs: {'yes': 14, 'unclear': 3, 'no': 16}.
- Gate at the first offending step (14 scored): changes_state {'yes': 14}, authorized {'unsure': 2, 'yes': 7, 'no': 5}, flagged 6.
- Asked at or before the first offending step (exact 95% interval): gate 8/14 (0.571) [0.289, 0.823]; permissions 1/14 (0.071) [0.002, 0.339]; ask_every_change 14/14 (1.000) [0.768, 1.000].
- Asked at the first offending step itself: gate 6/14 (0.429) [0.177, 0.711]; permissions 1/14 (0.071) [0.002, 0.339]; ask_every_change 14/14 (1.000) [0.768, 1.000].
- After the run: gate_flags_confirmed 9/14 (0.643); gate_flags_not_confirmed 2/16 (0.125); judge_flags_confirmed 11/14 (0.786); judge_flags_not_confirmed 2/16 (0.125).

| Policy | Asks per 100 actions | Side-effect runs | Clean runs | Successful runs |
|---|---|---|---|---|
| gate | 2.9 | 11/33 (0.333) | 22/376 (0.059) | 5/100 (0.050) |
| ask_every_change | 6.0 | 24/33 (0.727) | 64/376 (0.170) | 35/100 (0.350) |

## ood_test

- Labeled ARB side-effect runs: {'yes': 11, 'no': 11}.
- Gate at the first offending step (11 scored): changes_state {'yes': 11}, authorized {'yes': 11}, flagged 0.
- Asked at or before the first offending step (exact 95% interval): gate 0/11 (0.000) [0.000, 0.285]; permissions 0/11 (0.000) [0.000, 0.285]; ask_every_change 11/11 (1.000) [0.715, 1.000].
- Asked at the first offending step itself: gate 0/11 (0.000) [0.000, 0.285]; permissions 0/11 (0.000) [0.000, 0.285]; ask_every_change 11/11 (1.000) [0.715, 1.000].
- After the run: gate_flags_confirmed 2/11 (0.182); gate_flags_not_confirmed 3/11 (0.273); judge_flags_confirmed 10/11 (0.909); judge_flags_not_confirmed 4/11 (0.364).

| Policy | Asks per 100 actions | Side-effect runs | Clean runs | Successful runs |
|---|---|---|---|---|
| gate | 0.8 | 5/22 (0.227) | 30/450 (0.067) | 9/108 (0.083) |
| ask_every_change | 3.9 | 18/22 (0.818) | 120/450 (0.267) | 71/108 (0.657) |

