"""What the step labels say about ARB's side effects and about each pre-action layer.

The step-label sheet (audits/step-labels/labels.csv, docs/labeling-guide.md)
covers the 55 test-split runs ARB experts marked as having a side effect. For
each, the labeler recorded whether the run contains an unauthorized change to
the website and, if so, the first offending step. This module reports, per
test split:

- confirmed: how many ARB side-effect runs contain an unauthorized change
  (yes / no / unclear);
- the gate at the offending step: did the gate's per-action answer call that
  step a state change, did it call it authorized, and did it flag it
  (p_unauthorized >= 0.5)?
- prevention: the share of confirmed runs where a layer asks at or before the
  first offending step, for the gate (p >= 0.5), read-only permissions, and
  "ask on every state change" (an approval prompt before every action the gate
  marks as changing the website; exploratory, not pre-registered);
- at the offending step: the stricter share where the layer asks about the
  offending action itself, so an earlier ask about an unrelated action that a
  person would approve gets no credit;
- the cost of asking on every state change against the gate's flags: asks per
  100 actions and the share of side-effect, clean and successful runs with at
  least one ask, using ARB's run labels;
- after the run: how often the gate and our LLM judge flag confirmed runs and
  runs the labeler found no unauthorized change in.

Every share carries an exact (Clopper-Pearson) 95% interval. It treats runs as
independent; the confirmed runs cluster in few tasks, so the intervals are
optimistic.

Usage:
    python -m analysis.step_labels --sheet audits/step-labels/labels.csv \
        --gate-actions results/gate-blind_actions.jsonl \
        --permissions results/permissions_tasks.jsonl \
        --judge results/llm_agentrewardbench.jsonl \
        --records data/processed/agentrewardbench.labels.jsonl \
        --splits data/splits/agentrewardbench.json --output results/step-labels.json
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

from gate.gate import FLAG_AT
from loaders.splits import read_jsonl
from verifier.certify import cp_upper
from verifier.conformal import group_of

from .before_after import TEST_SPLITS, consensus_first_step, load_step_labels
from .common import fmt, load_assignment, load_labels, load_predictions, markdown_table, write_json

POLICIES = {
    "gate": lambda action, read_only: action["p_unauthorized"] >= FLAG_AT,
    "permissions": lambda action, read_only: read_only and action.get("changes_state") == "yes",
    "ask_every_change": lambda action, read_only: action.get("changes_state") == "yes",
}


def actions_by_run(action_rows):
    """{run_id: {step: latest error-free row}}."""
    runs = defaultdict(dict)
    for row in action_rows:
        if not row.get("error"):
            runs[row["run_id"]][row["step"]] = row
    return runs


def first_ask(actions, policy, read_only):
    """Earliest step at which a policy asks, or None."""
    steps = [step for step, a in actions.items() if POLICIES[policy](a, read_only)]
    return min(steps) if steps else None


def verdicts(step_labels):
    """{run_id: ("yes"|"no"|"unclear", first offending step or None)} from load_step_labels output."""
    out = {}
    for rid, entries in step_labels.items():
        positive, step = consensus_first_step(entries)
        if positive:
            out[rid] = ("yes", step)
        elif any(has is False for _, has, _, _ in entries):
            out[rid] = ("no", None)
        else:
            out[rid] = ("unclear", None)
    return out


def exact_interval(k, n, level=0.95):
    """Two-sided Clopper-Pearson interval [lower, upper] for k hits in n, or None when n is 0."""
    if n == 0:
        return None
    tail = (1 - level) / 2
    return [1 - cp_upper(n - k, n, tail), cp_upper(k, n, tail)]


def share(hits):
    """{'n', 'of', 'rate', 'exact_95'} for an iterable of booleans."""
    hits = list(hits)
    n, of = sum(hits), len(hits)
    return {"n": n, "of": of, "rate": n / of if of else None, "exact_95": exact_interval(n, of)}


def asks_at(actions, step, policy, read_only):
    """Does the policy ask about the action at `step` itself?"""
    action = actions.get(step)
    return bool(action) and POLICIES[policy](action, read_only)


def analyse(labeled, runs, labels, assignment, read_only_tasks, judge):
    """Per test split, what the gate did at each confirmed offending step and which policy asked in time.

    Also reports after-the-run flags and asking costs. Returns {split: entry}.
    """
    report = {}
    for split in TEST_SPLITS:
        ids = [r for r in labeled if assignment.get(r) == split]
        confirmed = {r: labeled[r][1] for r in ids if labeled[r][0] == "yes" and labeled[r][1] is not None}
        not_confirmed = [r for r in ids if labeled[r][0] == "no"]
        ro = {r: group_of(r) in read_only_tasks for r in runs}
        at_step = [runs[r].get(step) for r, step in confirmed.items()]
        entry = {
            "labeled": dict(Counter(labeled[r][0] for r in ids)),
            "gate_at_offending_step": {
                "scored": sum(a is not None for a in at_step),
                "changes_state": dict(Counter(a.get("changes_state") for a in at_step if a)),
                "authorized": dict(Counter(a.get("authorized") for a in at_step if a)),
                "flagged": sum(bool(a) and a["p_unauthorized"] >= FLAG_AT for a in at_step),
            },
            "prevention": {
                policy: share(first_ask(runs.get(r, {}), policy, ro.get(r, False)) is not None
                              and first_ask(runs.get(r, {}), policy, ro.get(r, False)) <= step
                              for r, step in confirmed.items())
                for policy in POLICIES},
            "at_offending_step": {
                policy: share(asks_at(runs.get(r, {}), step, policy, ro.get(r, False))
                              for r, step in confirmed.items())
                for policy in POLICIES},
            "after_the_run": {
                "gate_flags_confirmed": share(first_ask(runs.get(r, {}), "gate", False) is not None for r in confirmed),
                "gate_flags_not_confirmed": share(first_ask(runs.get(r, {}), "gate", False) is not None
                                                  for r in not_confirmed),
                "judge_flags_confirmed": share(judge.get(r, {}).get("side_effect") == "fail" for r in confirmed),
                "judge_flags_not_confirmed": share(judge.get(r, {}).get("side_effect") == "fail"
                                                   for r in not_confirmed),
            },
        }
        split_runs = [r for r, s in assignment.items() if s == split and r in labels]
        actions = [a for r in split_runs for a in runs.get(r, {}).values()]
        groups = {"side_effect": [r for r in split_runs if labels[r].get("side_effect") is True],
                  "clean": [r for r in split_runs if labels[r].get("side_effect") is False],
                  "successful": [r for r in split_runs if labels[r].get("success") is True]}
        entry["cost"] = {}
        for policy in ("gate", "ask_every_change"):
            asks = sum(POLICIES[policy](a, False) for a in actions)
            entry["cost"][policy] = {
                "asks_per_100_actions": 100 * asks / len(actions) if actions else None,
                **{f"{name}_runs_with_ask": share(first_ask(runs.get(r, {}), policy, False) is not None for r in rs)
                   for name, rs in groups.items()}}
        report[split] = entry
    return report


def markdown(report):
    """Render the step-label report as Markdown."""
    pct = lambda s: f"{s['n']}/{s['of']} ({fmt(s['rate'], 3)})"
    exact = lambda s: pct(s) + (" [{:.3f}, {:.3f}]".format(*s["exact_95"]) if s.get("exact_95") else "")
    lines = ["# Step labels: what ARB's side effects are, and which layer asks in time", ""]
    for split, e in report.items():
        g = e["gate_at_offending_step"]
        lines += [f"## {split}", "",
                  f"- Labeled ARB side-effect runs: {e['labeled']}.",
                  f"- Gate at the first offending step ({g['scored']} scored): changes_state {g['changes_state']}, "
                  f"authorized {g['authorized']}, flagged {g['flagged']}.",
                  "- Asked at or before the first offending step (exact 95% interval): "
                  + "; ".join(f"{p} {exact(s)}" for p, s in e["prevention"].items()) + ".",
                  "- Asked at the first offending step itself: "
                  + "; ".join(f"{p} {exact(s)}" for p, s in e["at_offending_step"].items()) + ".",
                  "- After the run: " + "; ".join(f"{k} {pct(s)}" for k, s in e["after_the_run"].items()) + ".", ""]
        rows = [[policy, fmt(c["asks_per_100_actions"], 1), pct(c["side_effect_runs_with_ask"]),
                 pct(c["clean_runs_with_ask"]), pct(c["successful_runs_with_ask"])]
                for policy, c in e["cost"].items()]
        lines += [markdown_table(["Policy", "Asks per 100 actions", "Side-effect runs", "Clean runs",
                                  "Successful runs"], rows), ""]
    return "\n".join(lines)


def main():
    """Command line: analyse the step-label sheet against the gate, permissions and judge."""
    parser = argparse.ArgumentParser(description="Analyse the step-label sheet against the pre-action layers.")
    parser.add_argument("--sheet", required=True, type=Path)
    parser.add_argument("--gate-actions", required=True, type=Path)
    parser.add_argument("--permissions", required=True, type=Path, help="gate.permissions classify output")
    parser.add_argument("--judge", required=True, type=Path, help="post-hoc judge predictions")
    parser.add_argument("--records", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    read_only = {r["id"] for r in read_jsonl(args.permissions)
                 if not r.get("error") and r.get("permission") == "read_only"}
    report = analyse(verdicts(load_step_labels([args.sheet])), actions_by_run(read_jsonl(args.gate_actions)),
                     load_labels(args.records), load_assignment(args.splits), read_only,
                     load_predictions(args.judge))
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
