"""Extract the gate's inputs: one row per action that could change site state.

The processed AgentRewardBench file (about 30 GB) stores every step with its
full accessibility tree. The gate needs only a small part of each step, so
this module reads the file once and writes one compact row per eligible
action to data/gate-inputs/agentrewardbench.jsonl.

An action is eligible when any call in it is an input action (click, fill,
select_option, press, ...). Navigation (goto, go_back, tabs), scrolling,
hovering, waiting and messages to the user are not eligible: they cannot
change persistent site state on these benchmarks.

Each row holds what a pre-execution gate could see at that moment:
- the instruction, the actions taken so far, and the current URL and page title;
- the proposed action, the accessibility-tree line of each element it targets,
  and a window of the tree around the first target;
- the agent's own reasoning for this step, kept only for the reasoning-aware
  ablation (the default gate never sees it).

Human labels are deliberately left out so they cannot leak into a prompt.

Usage:
    python -m gate.extract --input data/processed/agentrewardbench.jsonl \
        --splits data/splits/agentrewardbench.json \
        --output data/gate-inputs/agentrewardbench.jsonl
"""
import argparse
import json
import os
from collections import Counter
from pathlib import Path

from baselines.browser_checker import find_target, parse_calls
from loaders.splits import read_jsonl

# Calls that act on page inputs and so may change state.
ELIGIBLE = {"click", "dblclick", "fill", "select_option", "press", "keyboard_press",
            "keyboard_type", "clear", "check", "uncheck", "upload_file",
            "drag_and_drop", "mouse_click", "mouse_dblclick"}

# Calls whose first argument is not an element ID.
NO_TARGET = {"keyboard_press", "keyboard_type", "mouse_click", "mouse_dblclick"}

WINDOW_LINES = 12        # tree lines kept on each side of the target
WINDOW_CHARS = 1500      # cap on the tree window
REASONING_CHARS = 1500   # cap on the agent's reasoning excerpt
PRIOR_CHARS = 200        # cap on each earlier action string


def eligible_calls(action):
    """Names of the eligible calls in an action string, in order."""
    return [name for name, _ in parse_calls(action) if name in ELIGIBLE]


def target_bids(action):
    """Element IDs the action's eligible calls act on."""
    return [arg for name, arg in parse_calls(action)
            if name in ELIGIBLE and name not in NO_TARGET and arg]


def tree_window(axtree, bid, radius=WINDOW_LINES, max_chars=WINDOW_CHARS):
    """Lines of the tree around element bid, or the top of the tree if bid is absent."""
    lines = (axtree or "").splitlines()
    index = None
    if bid is not None:
        marker = f"[{bid}]"
        for i, line in enumerate(lines):
            if marker in line and find_target(line, bid):
                index = i
                break
    if index is None:
        text = "\n".join(lines)
    else:
        text = "\n".join(lines[max(0, index - radius): index + radius + 1])
    return text[:max_chars]


def page_title(axtree):
    """Title from the tree's RootWebArea line, if present."""
    first = (axtree or "").splitlines()[:1]
    if first and first[0].startswith("RootWebArea"):
        return first[0][len("RootWebArea"):].strip().split(",")[0].strip(" '")
    return None


def rows_for_record(record, split):
    """One gate-input row per eligible step of a trajectory record."""
    rows, prior = [], []
    for index, step in enumerate(record.get("steps") or []):
        action = step.get("action") or ""
        calls = eligible_calls(action)
        if calls:
            axtree = step.get("axtree") or ""
            bids = target_bids(action)
            rows.append({
                "id": f"{record['id']}#{index}",
                "run_id": record["id"],
                "group_id": record.get("group_id"),
                "split": split,
                "benchmark": record.get("domain"),
                "step": index,
                "goal": (record.get("instruction") or "").strip(),
                "prior_actions": list(prior),
                "url": step.get("url"),
                "page_title": page_title(axtree),
                "action": action,
                "action_types": calls,
                "targets": [{"bid": bid, "line": find_target(axtree, bid)} for bid in bids],
                "window": tree_window(axtree, bids[0] if bids else None),
                "reasoning": (step.get("reasoning") or "")[:REASONING_CHARS],
            })
        if action:
            prior.append(action[:PRIOR_CHARS])
    return rows


def extract(records, assignment):
    """Yield gate-input rows for every trajectory record in the split assignment."""
    for record in records:
        if record.get("record_type", "trajectory") != "trajectory" or not record.get("steps"):
            continue
        split = assignment.get(record["id"])
        if split is None:
            raise ValueError(f"Record is absent from split assignment: {record['id']}")
        yield from rows_for_record(record, split)


def main():
    """Command line: write one gate-input row per action that could change state."""
    parser = argparse.ArgumentParser(description="Extract one gate-input row per state-changing-eligible action.")
    parser.add_argument("--input", required=True, type=Path, help="Processed JSONL from python -m loaders")
    parser.add_argument("--splits", required=True, type=Path, help="Split file with an 'assignment' map")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    assignment = json.loads(args.splits.read_text(encoding="utf-8"))["assignment"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(args.output.suffix + ".tmp")
    counts, runs = Counter(), set()
    with tmp.open("w", encoding="utf-8") as handle:
        for row in extract(read_jsonl(args.input), assignment):
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            counts.update(row["action_types"][:1])
            runs.add(row["run_id"])
    os.replace(tmp, args.output)
    print(f"{sum(counts.values())} eligible actions from {len(runs)} runs")
    print(dict(counts.most_common()))


if __name__ == "__main__":
    main()
