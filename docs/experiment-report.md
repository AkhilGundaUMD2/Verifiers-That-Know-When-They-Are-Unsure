# Verifiers That Know When They Are Unsure: Experiment Report

Akhil Gunda, Eduardo Henry, Samik Wangneo, University of Maryland

> **Draft.** Sections marked **[TBD]** are filled from `results/SUMMARY.md`
> and `results/figures/` after `python run_experiments.py` finishes. Numbers
> already given come from committed results (rule baseline, dataset counts).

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
verifier. **[TBD: one sentence per research question with the headline
number.]**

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

Rule baseline (committed results, `results/rules_agentrewardbench.scores.json`):

| Split | Outcome false success | Outcome false reject | Outcome review | Missed side effects | Side-effect review |
|---|---|---|---|---|---|
| id_test | 0% | 51.0% | 39.5% | 63.6% | 8.6% |
| ood_test | 0% | 61.1% | 15.9% | 68.2% | 10.4% |

The rule checker can never confirm success, so it never falsely accepts, but
it rejects half of the good runs and misses about two thirds of side effects.

**[TBD: full table for rules / llm / checklist / hybrid from
`results/baseline-comparison.json`; paired differences and confidence
intervals on shared trajectories from `results/paired-comparison.md`;
Figure `comparison.png`; Figure `pareto_outcome.png`.]**

## 6. Results: typed uncertainty (RQ2)

**[TBD: hybrid vs hybrid-untyped from `results/ablations.md`; review_by_type
from `results/hybrid_agentrewardbench.scores.json` (share of reviewed runs
humans labeled bad, by type); check whether the 13 trajectories whose two
annotators disagree on success are typed aleatoric more often; Figure
`ablation_typing.png`.]**

## 7. Results: cost-aware calibration (RQ3)

**[TBD: CRC and LTT thresholds per alpha with id_test risk and review rate;
cost-aware vs accept-only vs CRC at 5/1/0.25, 10/1/0.25, 20/1/0.25;
re-split check (share of re-splits with risk > α); Figure
`pareto_side_effect.png`.]**

Expected caveats (from the rule baseline, `docs/review-thresholds.md`): with
116 calibration tasks the 1/(n+1) penalty is about 0.0085, so very small α
can only be met by escalating everything, and α above the base rate is met
trivially.

## 8. Results: distribution shift (RQ4) and adversarial cases

**[TBD: `results/ood.md` slices marked BREAKS / holds / holds (trivially);
leave-one-benchmark-out rows; Figures `ood_outcome.png` and
`ood_side_effect.png`.]** Compare realized risk with each slice's base
risk: WorkArena has fewer side effects, so a guarantee can look fine there
for the wrong reason.

Adversarial cases (`analysis/adversarial_cases.py`, 10 hand-built
trajectories). Offline results, already deterministic: the rule baseline
handles 8 of 10. It misses a comment posted by typing and Enter (no click to
flag) and wrongly flags a read-only search Submit. The trace predicates alone
pass all 10 but escalate 86% of verdicts, so they are a safety net, not a
verifier. **[TBD: LLM judge, checklist, and hybrid on the cases.]**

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
seeds, prompts in code, model name stored in every prediction, 168 unit
tests in CI (Python 3.11 and 3.13). One command: `python run_experiments.py`.

## 12. Conclusion

**[TBD after results.]**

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
