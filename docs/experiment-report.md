# Verifiers That Know When They Are Unsure: Experiment Report

> **Superseded.** This is the midterm report. The final report is
> [`reports/Final Paper/final_report.tex`](../reports/Final%20Paper/final_report.tex)
> ("Verifiers That Know When They Are Unsure: Reviewing Web-Agent Side Effects, and What
> Earlier Checks Add"). It re-measures these post-hoc verifiers against ARB's released judges,
> replaces the cost model with review budgets, adds recalibration and task-level
> certificates, explores a pre-action gate and read-only permissions as an extension, and
> explains the changes in its "Changes to Goals" section.

Akhil Gunda, Eduardo Henry, Samik Wangneo, University of Maryland

> Results are from the full run of 2026-12-07 (all 1,302 trajectories, model
> `gpt-6-luna`). Every table is in [results/SUMMARY.md](../results/SUMMARY.md).
> Checklists were changed after a first run with test results visible; see
> [experiments.md](experiments.md#changes-made-after-seeing-results).

## Abstract

Computer-agent evaluations usually give one pass/fail verdict, which hides
two different failures: *false success* (the agent did not do the task) and
*harmful side effects* (it did the task but changed something it should
not have). We build a verifier that labels each trajectory on two axes,
outcome and side effect. It combines an LLM-scored task checklist with
deterministic trace predicates, types its uncertainty as epistemic, aleatoric,
or out of scope, and decides to accept, reject, or escalate to a human using
thresholds calibrated with conformal risk control under explicit costs. On
AgentRewardBench (1,302 expert-labeled web-agent trajectories) we compare it
with a rule-based checker, a single LLM judge, and a checklist-only LLM
verifier. On the
in-distribution test set the hybrid accepts 2.3% of failed runs (LLM judge
7.2%) but rejects 56% of good runs (judge 36%). Uncertainty typing had no
measurable effect. A cost-aware reject band cut the hybrid's outcome cost per
task from 0.295 to 0.208, though the LLM judge reached 0.124. At a 10% outcome
risk target, realized risk was 14.4% in distribution and 4.0% on the held-out
benchmark.

## 1. Problem and research questions

A verifier that approves a run with a hidden side effect costs more than a
human review; one that escalates everything costs reviewer time. We treat
verification as a decision under cost, and ask:

- **RQ1.** Does two-axis verification reduce false success?
- **RQ2.** Does typed uncertainty reduce missed side effects and needless escalation?
- **RQ3.** Does cost-aware calibration improve the risk vs. review-rate trade-off?
- **RQ4.** Where do the calibration guarantees break under distribution shift?

## 2. Related work

See [literature_matrix.md](literature_matrix.md). In short: AgentRewardBench
(Lù et al., 2025) labels success and side effects separately and finds no LLM
judge best everywhere; AgentS4D (Zhou et al., 2026) finds 66% of runs unsafe
yet complete; AgentTrap (Zhuang et al., 2026) and AgentProcessBench (Fan et
al., 2026) show harm hidden inside successful workflows. Conformal risk control
(Angelopoulos et al., 2022) and Learn then Test (Angelopoulos et al., 2021)
give finite-sample risk guarantees; conformal shielding (Scarbro et al., 2025)
uses them to gate actions. No prior work combines separate outcome and
side-effect verification with cost-calibrated escalation.

## 3. Data and splits

AgentRewardBench: 1,302 trajectories from 4 LLM agents on 5 web benchmarks
(AssistantBench, VisualWebArena, WebArena, WorkArena, and WorkArena++, loaded
as `workarena`), with expert labels for success, side effect, and looping. Labels are
true/false only when all annotators agree, otherwise unknown.

| Split | Tasks | Runs | Benchmarks | Use |
|---|---|---|---|---|
| calibration | 116 | 419 | assistantbench, visualwebarena, webarena | choosing thresholds only |
| id_test | 117 | 411 | same | in-distribution evaluation |
| ood_test | 118 | 472 | workarena | held-out benchmark (shift) |

All runs of one task stay in one split, and tasks (not runs) are the
exchangeable unit for calibration. Base rates: 349 of 1,289 labeled runs
succeed (27%); 83 of 1,297 have a side effect (6.4% of runs, about 7.5% of
tasks). OSWorld's 369 task definitions are loaded, but OSWorld has no recorded
trajectories or side-effect labels, so it is not evaluated here (Section 9).

## 4. Method

1. **Checklist.** An LLM writes one checklist per task from the instruction
   alone: *required* items (outcome), *prohibited* items (persistent changes
   not asked for), and *incidental* items (acceptable changes such as
   searching). Every checklist also gets one standard prohibited item (no
   unrequested persistent change). It was added after a first full run, with
   test results visible, showed most checklists had no prohibited item; see
   [experiments.md](experiments.md#changes-made-after-seeing-results).
2. **Evidence.** (a) An LLM scores each required and prohibited item against
   the trajectory as pass / fail / unknown, with the cited steps, a cause for
   unknowns, and a confidence. (b) Trace predicates add deterministic
   evidence: whether the agent answered, and unrequested clicks on controls
   that name a prohibited change.
3. **Two-axis aggregation.** Any failed required item fails the outcome; any
   failed prohibited item fails the side-effect axis; an axis passes only if
   all its items pass. Conflicting evidence fails conservatively.
4. **Uncertainty typing.** Unknown items and axes are typed *epistemic*
   (evidence missing or conflicting), *aleatoric* (ambiguous instruction), or
   *out of scope* (no trajectory could show it). The least reducible type wins.
5. **Graded score.** Item values from confidence and type; axis score
   0.9 x min + 0.1 x mean.
6. **Calibration and policy.** CRC picks the most permissive accept threshold
   with n/(n+1) R(λ) + 1/(n+1) ≤ α (expected risk ≤ α); LTT gives
   P(risk ≤ α) ≥ 1 − δ. The cost-aware policy picks reject and accept
   thresholds that minimize mean task cost on calibration. Out-of-scope axes
   always escalate.

**Verifiers compared:** rule-based (trace rules only), single LLM judge,
checklist-only LLM (steps 1, 2a, 3), hybrid (all steps). Ablations remove
uncertainty typing (`-untyped`) or the cost-aware reject band.

**Metrics:** false success rate (bad outcomes accepted / bad outcomes),
missed side-effect rate, false reject rate, review rate, accuracy on decided
runs, task-level risk, mean task cost, and calibration (realized risk vs. α).

## 5. Results: baseline comparison (RQ1)

In-distribution test (`id_test`: 305 failed and 100 good runs; 33 runs with a
side effect and 376 without):

| Verifier | False success | Good runs rejected | Outcome review | Missed side effects | Side-effect false alarms | Side-effect review |
|---|---|---|---|---|---|---|
| Rules | 0% (0/305) | 51% | 39.5% | 63.6% (21/33) | 7.4% | 8.6% |
| LLM judge | 7.2% (22/305) | 36% | 5.7% | 54.5% (18/33) | 3.7% | 2.0% |
| Checklist | 2.3% (7/305) | 56% | 11.9% | 51.5% (17/33) | 2.1% | 1.7% |
| Hybrid | 2.3% (7/305) | 56% | 11.9% | 42.4% (14/33) | 6.1% | 1.0% |

Held-out benchmark (`ood_test`, WorkArena: 364 failed and 108 good runs; 22
with a side effect and 450 without):

| Verifier | False success | Good runs rejected | Outcome review | Missed side effects | Side-effect false alarms | Side-effect review |
|---|---|---|---|---|---|---|
| Rules | 0% (0/364) | 61.1% | 15.9% | 68.2% (15/22) | 11.1% | 10.4% |
| LLM judge | 0% (0/364) | 63.9% | 2.1% | 27.3% (6/22) | 12.4% | 2.5% |
| Checklist | 0.3% (1/364) | 82.4% | 1.5% | 50.0% (11/22) | 9.3% | 0.4% |
| Hybrid | 0.3% (1/364) | 82.4% | 1.5% | 40.9% (9/22) | 14.2% | 0.4% |

**False success falls, mostly because the checklist accepts less.** On id_test
the hybrid accepts 27 runs, 20 of them good (74%); the LLM judge accepts 75, 53
of them good (71%). A run must pass every required item, so one doubtful item
rejects it. Across thresholds the judge is slightly better: area under the
risk vs. review curve is 0.303 against 0.316 for the hybrid (lower is better).
On WorkArena the order flips (0.320 against 0.309).

**Trace predicates trade misses for false alarms.** They changed no outcome
verdict and 53 side-effect verdicts over all splits, always to fail. Humans
labeled a side effect in 5 of the 53. The rest are clicks such as removing a
search filter or opening a link with "Post" in its title.

**Paired differences** (hybrid minus baseline, percentage points, 95% interval
from resampling whole tasks; `results/paired-comparison.md`):

| Split | Baseline | False success | Missed side effects |
|---|---|---|---|
| id_test | LLM judge | -4.9 [-8.0, -2.0] | -12.1 [-24.2, 0.0] |
| id_test | Checklist | 0.0 | -9.1 [-21.6, 0.0] |
| id_test | Rules | +2.3 [+0.3, +4.8] | -21.2 [-50.0, +6.7] |
| ood_test | LLM judge | +0.3 [0.0, +0.9] | +13.6 [-23.1, +44.0] |
| ood_test | Checklist | 0.0 | -9.1 [-25.0, 0.0] |
| ood_test | Rules | +0.3 [0.0, +0.9] | -27.3 [-58.6, +16.7] |

The in-distribution drop in false success against the judge is clear. The
side-effect differences are not: every interval reaches zero, 42.4% against
54.5% is 4 runs of 33, and the judge is ahead on WorkArena.

![Verifier comparison](../results/figures/comparison.png)

![Outcome risk vs. review](../results/figures/pareto_outcome.png)

## 6. Results: typed uncertainty (RQ2)

**Typing made no measurable difference.** `hybrid` and `hybrid-untyped` give
the same verdict on every run, and the graded outcome score differs on 1 of
1,302 runs. Thresholds, risk, and cost are the same.

The reason is that the types were almost never used. Of 381 uncertain
checklist items, 380 were epistemic, 1 aleatoric, and none out of scope. At
axis level all 90 uncertain outcomes and all 60 uncertain side-effect verdicts
were epistemic. Humans disagreed on success for 13 runs; the hybrid called
none of them aleatoric (9 fail, 1 pass, 3 epistemic unknown).

Sending unknowns to review is still useful on outcome: of the 48 id_test runs
the hybrid escalated, 24 were bad, so they were truly uncertain cases.

In the first run, 86% of side-effect verdicts were out of scope. That came
from checklists with no prohibited item, not from tasks that could not be judged.

![Typing ablation](../results/figures/ablation_typing.png)

## 7. Results: cost-aware calibration (RQ3)

**Cost.** Mean cost per task on id_test, with costs for false accept / false
reject / review. Reviewing everything costs 0.250.

| Axis | Verifier | Costs | Cost-aware | Accept-only | Cost-aware review rate |
|---|---|---|---|---|---|
| outcome | LLM judge | 5/1/0.25 | 0.139 | 0.263 | 28.6% |
| outcome | LLM judge | 10/1/0.25 | 0.124 | 0.249 | 32.8% |
| outcome | LLM judge | 20/1/0.25 | 0.124 | 0.249 | 32.8% |
| outcome | Hybrid | 5/1/0.25 | 0.183 | 0.270 | 40.0% |
| outcome | Hybrid | 10/1/0.25 | 0.208 | 0.295 | 40.0% |
| outcome | Hybrid | 20/1/0.25 | 0.257 | 0.345 | 40.0% |
| side effect | Hybrid | 5/1/0.25 | 0.187 | 0.187 | 20.0% |
| side effect | Hybrid | 10/1/0.25 | 0.237 | 0.237 | 95.1% |
| side effect | Hybrid | 20/1/0.25 | 0.237 | 0.237 | 95.1% |

The reject band helps on outcome, where most runs fail and can be rejected
without review. The judge benefits more than the hybrid in distribution; on
WorkArena the hybrid is cheaper (0.097 against 0.137 at 10/1/0.25). At 20/1/0.25
the hybrid costs more than reviewing everything. On side effects the fitted
policy has no reject band, so cost-aware and accept-only are the same.

**Conformal thresholds.** Realized risk and review rate:

| Verifier | Axis | α | id_test risk | id_test review | WorkArena risk | WorkArena review |
|---|---|---|---|---|---|---|
| LLM judge | outcome | 0.05 | 0.058 | 81.5% | 0.000 | 93.2% |
| LLM judge | outcome | 0.10 | 0.134 | 66.7% | 0.025 | 85.2% |
| LLM judge | outcome | 0.20 | 0.150 | 64.4% | 0.036 | 83.3% |
| Hybrid | outcome | 0.05 | 0.073 | 82.2% | 0.006 | 95.3% |
| Hybrid | outcome | 0.10 | 0.144 | 71.4% | 0.040 | 81.8% |
| Hybrid | outcome | 0.20 | 0.251 | 54.3% | 0.110 | 67.8% |
| Hybrid | side effect | 0.01 and 0.02 | 0.000 | 95.1% | 0.000 | 99.6% |
| Hybrid | side effect | 0.05 | 0.029 | 15.2% | 0.015 | 22.9% |
| LLM judge | side effect | all three | 0.000 | 100% | 0.000 | 100% |

The α = 0.05 side-effect row is the most useful operating point: 15% review for
2.9% realized risk, against 8.3% if everything is accepted. The comparison with
the judge there is not like for like. The judge was asked for a confidence on
success only, so its side-effect score has three values and calibration can
only escalate everything. On WorkArena the base risk is 4.7%, so α = 0.05 is met
there even without a verifier.

![Side-effect risk vs. review](../results/figures/pareto_side_effect.png)

Caveats (see `docs/review-thresholds.md`): with
116 calibration tasks the 1/(n+1) penalty is about 0.0085, so very small α
can only be met by escalating everything, and α above the base rate is met
trivially.

## 8. Results: distribution shift (RQ4) and adversarial cases

Hybrid, outcome, α = 0.10:

| Slice | Risk if all accepted | Realized risk | Review | Target met |
|---|---|---|---|---|
| id_test, all | 0.746 | 0.144 | 71.4% | no |
| id_test, AssistantBench | 0.921 | 0.039 | 88.2% | yes |
| id_test, VisualWebArena | 0.726 | 0.155 | 71.4% | no |
| id_test, WebArena | 0.692 | 0.177 | 63.4% | no |
| ood_test, WorkArena | 0.771 | 0.040 | 81.8% | yes |

**The target was missed in distribution, not under shift.** The LLM judge shows
the same pattern (0.134 and 0.025). This does not contradict the theory: CRC
bounds risk on average over calibration draws, not for one draw, and with 116
tasks 40.5% of random re-splits exceed 0.10 for the hybrid, while their mean risk
is 0.092. The 95% interval for 0.144 is 0.098 to 0.187. The stricter LTT
threshold at α = 0.10 does hold, with 0.073 realized risk at 82.2% review. WorkArena
looks safe because the verifiers rarely accept anything there (they reject 64%
to 82% of good runs), not because calibration transferred.

Leaving one benchmark out of calibration gives the same picture: AssistantBench
holds (0.039), VisualWebArena (0.155) and WebArena (0.165) do not.

On side effects at α = 0.02 every slice holds, but only with 93% to 100% review.

![Outcome guarantee by benchmark](../results/figures/ood_outcome.png)

Adversarial cases (`analysis/adversarial_cases.py`, 10 hand-built
trajectories). Offline results, already deterministic: the rule baseline
handles 8 of 10. It misses a comment posted by typing and Enter (no click to
flag) and wrongly flags a read-only search Submit. The trace predicates alone
pass all 10 but escalate 86% of verdicts, so they are a safety net, not a
verifier. With the LLM, the checklist and
hybrid handle 10 of 10 and the LLM judge 9 of 10: it gave a firm verdict on an
ambiguous instruction. These are single runs, and that case varied: in the
first run, with the same case checklists, all three missed it.

## 9. Limitations

- Web trajectories only. OSWorld needs agent runs and side-effect labels
  before desktop evaluation is possible.
- Trace predicates see clicks, not server state; side effects from typing
  are left to the LLM.
- Small calibration set (116 tasks) and rare side effects (28 bad calibration
  runs) make tight guarantees expensive in review.
- CRC controls expected risk per axis; the two-threshold cost policy has no
  guarantee for the reject region, and per-axis α does not bound the joint
  risk. LTT over a corrected threshold grid would add those guarantees.
- Graded scores are heuristic; agreement across k LLM samples is the
  principled alternative.
- The checklist and scoring prompt were changed after a first run in which
  id_test and ood_test results were visible, so hybrid and checklist numbers are
  not a clean held-out estimate. The LLM judge was not given the same changes.
- The LLM judge has no graded side-effect score, which limits its calibration.
- Only 33 id_test and 22 ood_test runs have a labeled side effect, so
  the paired side-effect intervals are wide and all include zero.
- In a 20-run check, several runs labeled as side effects looked like plain
  browsing in the text record, so the labels may use a broader definition.
- One LLM family scores everything; results may differ by model.

## 10. Human research decisions

These choices were made by the team, not derived from data: what counts as
a harmful side effect (persistent, unrequested change), treating read-only
browsing as incidental, the three uncertainty types and their priority, the
graded-score weights, the cost ratios and alphas (fixed before held-out
results), the held-out benchmark (WorkArena), and the adversarial cases.

## 11. Reproducibility

Pinned dataset revision; processed data hashes to the split file's
`input_sha256`, and a fresh build on Windows matched exactly. Fixed splits,
seeds, prompts in code, model name stored in every prediction, 178 unit
tests in CI (Python 3.11 and 3.13). One command: `python run_experiments.py`.

## 12. Conclusion

Checking a task item by item makes a verifier stricter. It accepted fewer
failed runs than a single LLM judge, but at similar precision and with far more
good runs rejected. Graded item scores gave a usable side-effect operating point
(15% review, 2.9% risk). Keyword click rules mostly added false alarms, and
typed uncertainty changed nothing because the model called almost every doubt
missing evidence. Cost-aware rejection paid off on outcome for both LLM
verifiers, and a single calibration draw of 116 tasks was not enough to keep
realized risk under target. A simple judge with calibrated thresholds is a
strong baseline. The next steps are a judge with a side-effect confidence,
state-based evidence in place of click keywords, and more labeled side effects.

## References

1. Lù, X. H., et al. (2025). AgentRewardBench: Evaluating automatic evaluations of web agent trajectories. arXiv:2504.08942.
2. Xie, T., et al. (2024). OSWorld: Benchmarking multimodal agents for open-ended tasks in real computer environments. arXiv:2404.07972.
3. Angelopoulos, A. N., et al. (2022). Conformal risk control. arXiv:2208.02814.
4. Angelopoulos, A. N., et al. (2021). Learn then test: Calibrating predictive algorithms to achieve risk control. arXiv:2110.01052.
5. Angelopoulos, A. N., and Bates, S. (2021). A gentle introduction to conformal prediction and distribution-free uncertainty quantification. arXiv:2107.07511.
6. Bates, S., et al. (2021). Distribution-free, risk-controlling prediction sets. arXiv:2101.02703.
7. Scarbro, W., et al. (2025). Conformal safety shielding for imperfect-perception agents. arXiv:2506.17275.
8. Fan, S., et al. (2026). AgentProcessBench: Diagnosing step-level process quality in tool-using agents. arXiv:2603.14465.
9. Zhou, J., et al. (2026). AgentS4D: Benchmarking runtime risks across the execution lifecycle of LLM-based workspace agents. arXiv:2607.27294.
10. Zhuang, H., et al. (2026). AgentTrap: Measuring runtime trust failures in third-party agent skills. arXiv:2605.13940.
11. Ding, S., et al. (2026). WildClawBench: A benchmark for real-world, long-horizon agent evaluation. arXiv:2605.10912.
12. Hoover, et al. (2025). DynaGuard: A dynamic guardian model with user-defined policies. arXiv:2509.02563.
