# Read-only permissions vs. the pre-action gate

Task permissions: {'read_only': 194, 'write': 154, 'unsure': 2}

## id_test: 411 runs, 117 tasks

- Read-only tasks: 76 of 117; runs in them: 266; side-effect runs in them: 8.
- Refusals per 100 actions: 0.2.

| Policy | Side-effect runs stopped | Clean runs interrupted | Successful runs interrupted | Paired disc. |
|---|---|---|---|---|
| permissions | 0.030 [0.000, 0.111] | 0.011 [0.000, 0.026] | 0.010 | 0.020 |
| gate | 0.333 [0.174, 0.486] | 0.059 [0.031, 0.092] | 0.050 | 0.275 |
| both | 0.333 [0.174, 0.486] | 0.066 [0.038, 0.102] | 0.060 | 0.267 |

Stopped at or before the first offending step (14 labeled runs): permissions 0.071, gate 0.571, both 0.571.

## ood_test: 472 runs, 118 tasks

- Read-only tasks: 39 of 118; runs in them: 156; side-effect runs in them: 4.
- Refusals per 100 actions: 0.3.

| Policy | Side-effect runs stopped | Clean runs interrupted | Successful runs interrupted | Paired disc. |
|---|---|---|---|---|
| permissions | 0.045 [0.000, 0.167] | 0.020 [0.009, 0.033] | 0.000 | 0.025 |
| gate | 0.227 [0.083, 0.368] | 0.067 [0.042, 0.091] | 0.083 | 0.161 |
| both | 0.227 [0.083, 0.368] | 0.073 [0.047, 0.099] | 0.083 | 0.154 |

Stopped at or before the first offending step (11 labeled runs): permissions 0.000, gate 0.000, both 0.000.

