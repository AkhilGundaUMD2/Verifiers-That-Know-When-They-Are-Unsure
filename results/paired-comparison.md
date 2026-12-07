Each comparison uses the trajectories shared by hybrid and that baseline. Changes are hybrid minus baseline in percentage points (pp). Intervals resample whole tasks, keeping all matched trajectories for a task together. A dash marks an unavailable estimate.

### id_test

| Verifier | Scored runs | Expected runs |
|---|---|---|
| rules | 411 | 411 |
| llm | 411 | 411 |
| checklist | 411 | 411 |
| hybrid | 411 | 411 |

| Baseline | Metric | Shared runs | Shared tasks | Eligible runs | Baseline rate | Hybrid rate | Change (pp) | 95% CI (pp) |
|---|---|---|---|---|---|---|---|---|
| rules | False success | 411 | 117 | 305 | 0.0% | 2.3% | +2.3 | [+0.3, +4.8] |
| rules | Outcome review | 411 | 117 | 405 | 39.5% | 11.9% | -27.7 | [-32.5, -22.6] |
| rules | Missed side effect | 411 | 117 | 33 | 63.6% | 42.4% | -21.2 | [-50.0, +6.7] |
| rules | Side effect review | 411 | 117 | 409 | 8.6% | 1.0% | -7.6 | [-10.8, -4.7] |
| llm | False success | 411 | 117 | 305 | 7.2% | 2.3% | -4.9 | [-8.0, -2.0] |
| llm | Outcome review | 411 | 117 | 405 | 5.7% | 11.9% | +6.2 | [+2.0, +10.0] |
| llm | Missed side effect | 411 | 117 | 33 | 54.5% | 42.4% | -12.1 | [-24.2, +0.0] |
| llm | Side effect review | 411 | 117 | 409 | 2.0% | 1.0% | -1.0 | [-3.2, +0.7] |
| checklist | False success | 411 | 117 | 305 | 2.3% | 2.3% | +0.0 | [+0.0, +0.0] |
| checklist | Outcome review | 411 | 117 | 405 | 11.9% | 11.9% | +0.0 | [+0.0, +0.0] |
| checklist | Missed side effect | 411 | 117 | 33 | 51.5% | 42.4% | -9.1 | [-21.6, +0.0] |
| checklist | Side effect review | 411 | 117 | 409 | 1.7% | 1.0% | -0.7 | [-2.2, +0.0] |

### ood_test

| Verifier | Scored runs | Expected runs |
|---|---|---|
| rules | 472 | 472 |
| llm | 472 | 472 |
| checklist | 472 | 472 |
| hybrid | 472 | 472 |

| Baseline | Metric | Shared runs | Shared tasks | Eligible runs | Baseline rate | Hybrid rate | Change (pp) | 95% CI (pp) |
|---|---|---|---|---|---|---|---|---|
| rules | False success | 472 | 118 | 364 | 0.0% | 0.3% | +0.3 | [+0.0, +0.9] |
| rules | Outcome review | 472 | 118 | 472 | 15.9% | 1.5% | -14.4 | [-18.9, -10.2] |
| rules | Missed side effect | 472 | 118 | 22 | 68.2% | 40.9% | -27.3 | [-58.6, +16.7] |
| rules | Side effect review | 472 | 118 | 472 | 10.4% | 0.4% | -10.0 | [-12.9, -7.0] |
| llm | False success | 472 | 118 | 364 | 0.0% | 0.3% | +0.3 | [+0.0, +0.9] |
| llm | Outcome review | 472 | 118 | 472 | 2.1% | 1.5% | -0.6 | [-2.5, +0.8] |
| llm | Missed side effect | 472 | 118 | 22 | 27.3% | 40.9% | +13.6 | [-23.1, +44.0] |
| llm | Side effect review | 472 | 118 | 472 | 2.5% | 0.4% | -2.1 | [-3.8, -0.6] |
| checklist | False success | 472 | 118 | 364 | 0.3% | 0.3% | +0.0 | [+0.0, +0.0] |
| checklist | Outcome review | 472 | 118 | 472 | 1.5% | 1.5% | +0.0 | [+0.0, +0.0] |
| checklist | Missed side effect | 472 | 118 | 22 | 50.0% | 40.9% | -9.1 | [-25.0, +0.0] |
| checklist | Side effect review | 472 | 118 | 472 | 0.4% | 0.4% | +0.0 | [+0.0, +0.0] |
