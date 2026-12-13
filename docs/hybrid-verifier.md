# Hybrid checklist verifier

> Part of the original verifier. The final report uses it as the post-hoc layer and measures it
> at fixed review budgets (`analysis/budgets.py`); see [experiments.md](experiments.md).

The hybrid verifier scores a task checklist with an LLM, combines those scores
with explicit state-predicate evidence, and reports task outcome and side-effect
labels separately. It also reports the existing trajectory looping check.

## Evidence format

Generate one checklist per task using `python -m verifier`. Each checklist item
contains:

- `id`: stable checklist item ID
- `kind`: `required`, `prohibited`, or `incidental`
- `description`: the condition to assess

Prepare a state-evidence JSONL row per trajectory. Each row has an `id`
matching the trajectory ID and an `items` list containing `item_id`, `status`
(`pass`, `fail`, or `unknown`), and an optional `reason`. The state status
describes whether that checklist condition is satisfied. For example, a
prohibited side effect is `pass` when a state predicate confirms it was
avoided. For desktop tasks with file snapshots, use the predicates in
`baselines.state_checker`.

AgentRewardBench has no environment snapshots, so `python -m verifier.evidence`
builds state evidence from the action trace with two high-precision
predicates:

| Predicate | Applies to | Evidence |
|---|---|---|
| Final answer | a required item that only asks the agent to answer the user (not about the answer's content) | `pass` if the agent sent a message, `fail` if it never answered; nothing if it reported the task infeasible |
| Unrequested change | a prohibited item | `fail` when the agent clicked a control whose label names the same kind of change (e.g. "Delete" for an item about deleting) and the instruction did not ask for it |

A predicate that does not apply emits nothing, so the LLM decides that item
alone. Seeing no risky click is never a `pass`: side effects can also come from
typing and pressing Enter. "Submit" only matches items about submitting,
because search forms use it too.

Include a row with `"items": []` when no state predicate applies. Item IDs must
match the task checklist. Missing or unknown evidence remains unknown.
Conflicting pass/fail evidence is treated conservatively as fail. Any failed
required item fails the outcome axis; any failed prohibited item fails the
side-effect axis. Incidental items are included in evidence but do not change
either label.

## Uncertainty types

`verifier/uncertainty.py` gives every checklist item and every axis label
(`outcome`, `side_effect`) an uncertainty type, or `null` when the result is
confident. The hybrid output carries the axis types in `uncertainty` and the
item types in each `checklist_evidence` row.

| Type | Meaning | Signals |
|---|---|---|
| `epistemic` | Reducible: better observation of the same run would settle it | LLM cause `missing_evidence`; LLM refusal or truncation; a state predicate returned `unknown`; LLM and state evidence disagree |
| `aleatoric` | The task itself is ambiguous; reviewers with full evidence could disagree | LLM cause `ambiguous_criterion` |
| `out_of_scope` | No browser trajectory could settle it | LLM cause `unverifiable`; the checklist has no item for the axis |

The LLM scorer returns a `cause` for every item (`none` when it passes or
fails). An unknown item with no cause defaults to `epistemic`. When several
types apply, the least reducible wins: `out_of_scope`, then `aleatoric`, then
`epistemic`.

An axis that passes is confident. An axis that fails is confident if at least
one failing item is confident; if every failing item rests on conflicting
evidence, the axis is typed `epistemic`. An unknown axis takes the strongest
type among its unknown items.

The scorer reports `review_by_type` for each typed axis: how many reviewed
(unknown) trajectories fall under each type, and how many of them humans
labeled bad.

One way to check the aleatoric signal: 106 AgentRewardBench trajectories have
two annotators, who disagree on success for 13 of them. Those 13 should be
typed `aleatoric` more often than the rest.

## Graded scores

Calibration needs a score, not just three verdicts. `verifier/graded.py` gives
each item a value: pass is 0.5 + 0.5 x the LLM's confidence, fail is
0.5 - 0.5 x confidence (0 when a state predicate confirms it), and an unknown
item scores by type: epistemic 0.5, aleatoric 0.4, out_of_scope 0.3. Less
reducible uncertainty scores lower, because looking harder at the same run
cannot fix it. An axis scores 0.9 x min + 0.1 x mean over its items, so one
bad item still sinks the axis and the mean breaks ties. The single LLM judge
is graded on outcome from its own confidence the same way.

## Run

The LLM work runs once and is stored; every verifier variant is then
assembled offline from the same outputs.

```bash
# 1. One checklist per task (LLM, resumable)
python -m verifier --input data/processed/agentrewardbench.jsonl --output data/checklists/agentrewardbench.jsonl
# 2. Score required and prohibited items per trajectory (LLM, resumable)
python -m verifier.scorer --input data/processed/agentrewardbench.jsonl   --checklists data/checklists/agentrewardbench.jsonl --output data/item-scores/agentrewardbench.jsonl
# 3. Trace predicates (no API)
python -m verifier.evidence --input data/processed/agentrewardbench.jsonl   --checklists data/checklists/agentrewardbench.jsonl --output data/state-evidence/agentrewardbench.jsonl
# 4. Assemble predictions (no API)
python -m verifier.assemble --input data/processed/agentrewardbench.jsonl   --checklists data/checklists/agentrewardbench.jsonl --item-scores data/item-scores/agentrewardbench.jsonl   --state-evidence data/state-evidence/agentrewardbench.jsonl --output results/hybrid_agentrewardbench.jsonl
```

Step 4 variants: drop `--state-evidence` for the checklist-only baseline
(`checklist`), and add `--untyped` for the uncertainty-typing ablation
(`hybrid-untyped`, `checklist-untyped`). `--all-variants results/{variant}_agentrewardbench.jsonl`
writes all four in one pass. `python run_experiments.py` runs all
of this; see [experiments.md](experiments.md).

`python -m baselines hybrid` still runs the original one-pass hybrid, which
scores items and aggregates in one call per trajectory.
