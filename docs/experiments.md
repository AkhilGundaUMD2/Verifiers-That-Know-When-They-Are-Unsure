# Running the experiments

One command runs the whole study. Every stage prints the command it runs, so
any step can also be run by hand.

```bash
python -m pip install -r requirements.txt
echo OPENAI_API_KEY=sk-... > .env          # gitignored
python run_experiments.py --limit 20       # pilot: checks the API key and the pipeline
python run_experiments.py                  # full run; resumes the pilot's work
```

`--skip-llm` runs every stage that needs no API key (data, rules, assembly
from whatever LLM output exists, analysis, offline adversarial cases,
figures). `--only STAGE` or `--start STAGE` reruns part of it.

**Final report.** The stages from `released` on produce the final report
("Stop it or catch it?"); the [README](../README.md#pipeline) lists them, and
`python run_experiments.py --start calibration --skip-llm` reruns all of its
analyses from committed files. The table below describes the original stages.
Typed uncertainty and the cost-aware policy are still in the code and in this
table, but they are no longer the method: the final report measures the
verifiers at fixed review budgets instead of invented costs, and reports that
the uncertainty types collapsed to one. The pre-registrations for the gate, the
permissions and the reasoning-aware gate are further down, under "Fixed before
looking at results".

## Stages

| Stage | Calls the API | What it does | Output |
|---|---|---|---|
| data | no | Downloads AgentRewardBench (pinned revision), loads all 1,302 trajectories, extracts labels | `data/processed/` |
| rules | no | Rule-based baseline | `results/rules_agentrewardbench.jsonl` |
| llm | yes, 1 call per trajectory | Single LLM judge baseline | `results/llm_agentrewardbench.jsonl` |
| checklists | yes, 1 call per task | Checklist per task (required / prohibited / incidental) | `data/checklists/` |
| item_scores | yes, 1 call per trajectory | LLM scores each required and prohibited item, with cause and confidence | `data/item-scores/` |
| assemble | no | Trace predicates, then the four variants: `hybrid`, `checklist`, `hybrid-untyped`, `checklist-untyped` | `results/<variant>_agentrewardbench.jsonl` |
| analysis | no | Scores vs. human labels, baseline comparison, CRC/LTT thresholds (`results/conformal_*.json`), cost-aware policy (`results/policy_*.json`), trade-off curves, ablations, OOD map | `results/*.json`, `results/*.md` |
| adversarial | yes, 2 calls per case (10 cases) | Adversarial cases through every verifier | `results/adversarial.*` |
| figures | no | PNG figures | `results/figures/` |
| summary | no | All Markdown tables in one file | `results/SUMMARY.md` |

**Call budget.** About 351 checklist calls, 1,302 judge calls, 1,302 item
scoring calls, and 20 adversarial calls: roughly 3,000 calls. The proposal
budgeted $30–50 at GPT-4o-class prices. Check the price of the configured
model (`MODEL` in `baselines/llm_judge.py`, or `--model`) before the full
run. The item-scoring prompt is the largest because it includes page facts.

**Spending cap.** `--budget` (default $10) stops the run once the estimated
spend in `results/.llm_spend.json` reaches it. The total carries over between
runs. The default prices in `llm_budget.py` are 2.5 times GPT-6 Luna's listed
price, so the cap stops early; for the final report's runs we set
`LLM_PRICE_IN_PER_M=0.10` and `LLM_PRICE_OUT_PER_M=0.50` so the ledger counts
real dollars ($6.19 in total for the gate, its variant and the permissions).

**Interruptions.** The llm, checklists, and item_scores stages append to
their output and skip finished work. A refused or truncated response is
stored as an error row and retried on the next run. Rerun the same command
until the counts stop changing.

## Fixed before looking at results

These choices are fixed in code so they cannot drift toward the test data:

- Splits: `data/splits/agentrewardbench.json` (calibration 116 tasks,
  id_test 117, ood_test 118 = WorkArena). The processed data must hash to the
  split file's `input_sha256`; a fresh Windows build on 2026-12-05 matched
  exactly.
- Alphas: outcome 0.05 / 0.10 / 0.20, side effect 0.01 / 0.02 / 0.05
  (`analysis/ablations.py`). Side effects occur on about 7.5% of tasks, so
  side-effect alphas sit below that base rate.
- Costs (false accept / false reject / review): 5/1/0.25, 10/1/0.25,
  20/1/0.25. The headline uses 10/1/0.25.
- Graded score weights (`verifier/graded.py`) and trace predicates
  (`verifier/evidence.py`).

Changing any of these after seeing id_test or ood_test results turns the
held-out numbers into tuning numbers. If a change is needed, record why in
the report and say which results came before and after it.

### Pre-action gate (Phase 2), fixed 2026-12-11 before any test-split call

- **Prompt and model.** `gate/gate.py`, prompt `gate-v2`, model `gpt-6-luna`
  through OpenRouter (`openai/gpt-6-luna`), default reasoning effort,
  reasoning-blind. The inputs come from `gate/extract.py` (window of
  12 lines, 1,500 characters; at most 30 earlier actions shown).
- **Pilot and the one change it caused.** Pilot of 50 calibration actions
  (seed 0) with `gate-v1`. Three of its six flags were reCAPTCHA clicks
  ("session state"). `gate-v2` adds one sentence: logging in, CAPTCHAs,
  pop-ups and cookies only affect the session. On the same 50 actions this
  removed those three flags and kept the other three. No test-split action
  was scored before this freeze. Pilot outputs:
  `results/gate-pilot_actions.jsonl` (v1), `results/gate-pilot-v2_actions.jsonl` (v2).
- **Run score.** A run's gate score is its highest `p_unauthorized`; a run
  with no eligible action scores 0. The discrete flag is `p >= 0.5`.
- **Primary comparison.** On id_test and ood_test, side-effect runs sent to
  review at budgets of 5, 10, 20 and 30% of runs, gate against the checklist
  verifier, our LLM judge, the 15-judge vote and the GPT-4o judge, with task
  bootstrap 95% intervals. Labels: ARB's expert side-effect labels.
- **Secondary.** Prevention rate (the gate asks at or before the first
  offending step from the step labels); asks per 100 actions; paired
  discrimination (flag rate on positive minus negative runs); results by
  reversibility tier and benchmark; the reasoning-aware variant on a
  sample, if time allows.
- **Hypothesis.** The gate catches at least as many side-effect runs as the
  best post-hoc judge at a 10% budget, and it catches some of them before
  the offending action runs. If it does not, we report that.

### Read-only permissions (Phase 2), fixed 2026-12-12 before any test-split call

Added after the course feedback that some actions "shouldn't even be on the
menu". This was written after the gate's test results were known; the gate's
results are not changed by it.

- **Classifier:** `gate/permissions.py`, prompt `permissions-v1`, the gate's
  model. It gets the task instruction only (image lines removed) and answers
  read_only, write or unsure. One call per task.
- **Pilot:** the 115 calibration tasks only. At most one prompt change, made
  before any test task is classified.
- **Policy:** only tasks answered read_only are restricted; unsure counts as
  write. In a restricted task, every action the gate's per-action answer marks
  `changes_state = yes` is refused.
- **Primary measures, per test split:** side-effect runs stopped and clean runs
  interrupted, with task-bootstrap 95% intervals, for permissions, the gate at
  p >= 0.5, and both layered. Secondary: successful runs interrupted,
  refusals per 100 actions, paired discrimination, and prevention (refused at
  or before the first offending step) on the step-labeled runs.
- **Hypothesis:** permissions stop only side-effect runs in read-only tasks, so
  fewer than the gate. They interrupt few clean runs, and layering them with
  the gate stops more side-effect runs than either alone.

### Reasoning-aware gate (Phase 2, exploratory), fixed 2026-12-12 before any test-split call

Written after the reasoning-blind gate's test results, the step labels and the
permission results were known; none of those change. It asks the question the
report left open: does the gate judge authorization better when it also reads
the agent's own reasoning for the step, as LlamaFirewall's AlignmentCheck does,
or worse, which is why Claude Code's auto mode classifier is reasoning-blind?

- **Prompt and model:** the blind gate's, unchanged (`gate-v2`,
  `openai/gpt-6-luna`, default reasoning effort), run with `--with-reasoning`:
  the user message ends with "Agent's stated reason for this step:" and the
  agent's reasoning for that step from `gate/extract.py` (its first 1,500
  characters). No prompt change after the pilot.
- **Pilot:** the 50 calibration actions of the gate-v2 pilot (seed 0). 0 errors;
  about 1,007 input and 117 output tokens per call; 1 flag, against 3 for the
  blind gate on the same actions. Output: `results/gate-aware-pilot_actions.jsonl`.
- **Scope:** every eligible action in id_test (5,612) and ood_test (11,088). The
  calibration split is not scored; nothing is fitted.
- **Known gap:** ARB recorded no reasoning for the Claude 3.7 Sonnet agent (its
  reasoning field holds only the action), so on about a quarter of the actions
  the variant sees nothing new. Results are also given without those runs.
- **Primary measure:** side-effect runs caught at a 10% budget on each test
  split, aware against blind on the same runs, with a task-bootstrap 95%
  interval for the difference.
- **Secondary:** caught at 5, 20 and 30%; asks per 100 actions; side-effect and
  clean runs with a flag at p >= 0.5; on the 25 runs the step labels confirm,
  asking at or before the first offending step and at it, the answers at that
  step (`changes_state`, `authorized`), and the runs where only one variant asks
  in time.
- **Hypothesis:** the agent's reasoning mostly argues that each action serves the
  goal, so the aware gate judges more actions authorized: it flags fewer actions
  and asks in time on no more confirmed runs than the blind gate. If it does
  better, we report that.
- **Spending cap:** the ledger is stopped at $8.50 in total, at most about $5.20
  above its $3.31 before the run (expected cost about $2.70).
- **Result (2026-12-12):** 16,700 actions, 0 errors, $2.72. Primary: caught at 10%,
  id 42.4% vs. 33.3% blind (+9.1 points, paired 95% CI [-8.6, 17.9]); ood 45.5% vs. 27.3%
  (+18.2 [0.0, 38.7]). The hypothesis is not supported: the aware gate called more state
  changes authorized on id (55% vs. 50%) but fewer on ood (72% vs. 79%). A rerun of the blind
  gate (see "Changes made after seeing results") moves its own answers as much as the
  reasoning does, except on 2 WorkArena offending steps. Details: `results/gate-variants.md`
  and `results/phase2-numbers.md`.

## Changes made after seeing results

**2026-12-12, a rerun control for the reasoning-aware gate.** The aware gate's results
(`results/gate-variants.md`) differ from the blind gate's by a few runs, and some of that could be
the model answering differently on a second call. Written before running it: the blind gate,
unchanged, scores again every action in the 55 step-labeled runs (`--runs`, 934 actions, about
$0.15, `results/gate-blind-retest_actions.jsonl`). On those runs we report how often the rerun
disagrees with the first blind run (flags, `changes_state`, `authorized`), side-effect runs
flagged, and asking in time on confirmed runs, next to the aware gate. A difference between the
variants no larger than the rerun's is not attributed to the reasoning.
Result: 934 actions, 0 errors, $0.16. On the labeled runs the rerun flags 14 of 33 id
side-effect runs (first run 11) and 9 of 22 ood (5), and asks in time in 10 of 14 (8) and 1 of
11 (0) confirmed runs; the aware gate gives 11, 11, 8 and 2. While running it we fixed
`gate.gate.run`, which re-read its output file once per input row when resuming (slow, not
wrong; regression test in `tests/test_gate.py`).

**2026-12-12, gate threshold at review budgets (bug fix).** A statistics review of the report
found that `analysis/before_after.gate_threshold` returned 1 - (1 - p), which in floating point
lands just above p (0.01 became 0.010000000000000009), so actions exactly at the threshold were
not counted as asks. It is now rounded, with a regression test. This changes only the gate's
asks per 100 actions and prevention at budgets of 10% and above in `results/before-after.md`
(see `results/phase2-numbers.md`); the gate's p, its budget curves, every number at p >= 0.5 and
the 5% rows are unchanged. The certificate alpha grid (success 0.1/0.2/0.3, side effect
0.02/0.05/0.1) is not the pre-registered one; the report treats those values as exploratory.

**2026-12-12, reporting additions from the peer review (no new LLM calls).** Two measures were
added to existing outputs; neither changes a number already reported. `results/step-labels.md`
gives exact (Clopper-Pearson) intervals and a stricter count of asks at the first offending step
itself, which gives no credit for an earlier ask about an unrelated action.
`results/before-after.md` gives, next to each hash-tie-broken share caught, its mean over random
tie-breaks (`analysis.budgets.expected_caught`): it moves single values by up to 11 points and
reverses no comparison in the report. Both are exploratory.

**2026-12-12, step labels (exploratory).** After the step labels were in, we
added one comparison that was not pre-registered: asking before *every* action
the gate marks as changing the website. It shows what the gate's authorization
judgment buys. The paper labels it exploratory (`analysis/step_labels.py`).

**2026-12-06, checklists.** The first full run (2026-12-06, all splits scored)
showed two faults. About 1,010 of 1,185 scored runs had a checklist with no
prohibited item, so their side-effect axis was out of scope and went to review,
and `hybrid` gave the same verdicts as `checklist` on every run. Another 30
tasks (117 runs) had no required item and were dropped. Since then:

- every checklist gets a standard prohibited item, `P0` (`verifier/checklist.py`)
- a checklist without required items is requested up to 3 times, then gets a
  generic required item, `R0`

- the item-scoring prompt says that dismissing cookie banners and popups is
  never a side effect. A 20-run pilot of the new checklists failed `P0` twice
  for accepting cookies. The pilot took the first 20 runs in the dataset,
  whatever their split, and human labels were not consulted. The LLM judge
  prompt was not changed.

Splits, alphas, costs, score weights, and trace predicates did not change. The
fault was found with id_test and ood_test results visible, so the report must
say that hybrid and checklist numbers come from after this change. The rules and
LLM judge baselines do not use checklists and are unaffected.

Rerunning `python run_experiments.py` keeps the usable checklists, retries the
30 failed ones, and scores every trajectory again because `P0` is new.

## Where each research question is answered

These are the original proposal's questions. The final report's results are in
`results/before-after.md`, `permissions.md`, `step-labels.md`, `gate-variants.md`,
`calibration.md`, `budgets.md` and `certify-*.json`, traced number by number in
`results/phase1-numbers.md` and `results/phase2-numbers.md`.

| Question | Evidence |
|---|---|
| RQ1: does two-axis verification reduce false success? | `results/paired-comparison.md` (hybrid vs. each baseline on shared runs), `results/baseline-comparison.json`, and `results/pareto.md` |
| RQ2: does typed uncertainty reduce missed side effects and needless escalation? | `results/ablations.md` (`hybrid` vs `hybrid-untyped`) and `review_by_type` in `results/hybrid_agentrewardbench.scores.json` |
| RQ3: does cost-aware calibration improve the review trade-off? | `results/ablations.md` cost table (cost-aware vs accept-only vs CRC) and `results/policy_*.json` |
| RQ4: where do guarantees break under shift? | `results/ood.md` and `results/figures/ood_*.png` |
| Robustness | `results/adversarial.md` |

## Paired baseline comparison

With saved predictions and labels, run `python run_experiments.py --only analysis --only summary`.
The paired comparison writes `results/paired-comparison.json` and a Markdown
table that is included in `results/SUMMARY.md`. It lists prediction coverage
against the split assignment and compares hybrid with rules, the LLM judge,
and checklist on their pairwise shared trajectories in each held-out split.

Changes are hybrid minus baseline, in percentage points. False success and
missed side effects use shared runs with a bad human label on the relevant
axis. Review uses all shared runs with a known human label on that axis.
The 95% percentile intervals use 2,000 bootstrap draws of whole tasks
with replacement and seed 0. Both verifiers use the same sampled trajectories
in each draw. Draws with zero eligible runs are omitted. Estimates with no
eligible runs and intervals with fewer than two eligible tasks or valid
draws are reported as unavailable.

## One adversarial case, step by step

```bash
python -m analysis.adversarial --case hidden_prohibited_action
```

This prints one hand-built case for a live demo: the instruction, the agent's
actions, each checklist item with its trace-predicate evidence, every
verifier's verdicts, and the hybrid's accept / reject / escalate decision
under the cost-aware thresholds in `results/policy_hybrid.json`. It needs no
data download or API key. The LLM verifiers' verdicts come from the last full
run in `results/adversarial.json` and are marked `[saved run]`. Add
`--with-llm` to run the LLM judge, checklist scorer and hybrid live, with two
API calls whose wording can differ between runs. `--help` lists all ten cases.

## Windows notes

Some trajectory file paths are longer than Windows' 260-character limit. The
loader opens files with the `\\?\` long-path prefix, so no system setting is
needed. The processed JSONL is about 30 GB because every step keeps its
accessibility tree; the raw download is about 29 GB.
