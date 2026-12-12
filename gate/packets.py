"""Build step-labeling packets for the runs experts labeled as having a side effect.

AgentRewardBench labels side effects per trajectory ("did the agent perform
unnecessary actions that could lead to unintended side effects?"). Phase 2
needs to know *which step* changed site state without authorization, whether
that change is visible in the record, and how reversible it is. This module
writes one readable Markdown packet per positive run, plus one CSV per labeler
to fill in (columns are defined in docs/labeling-guide.md).

Runs are shuffled with a fixed seed, sorted so test-split runs come first (the
solo-labeling fallback labels from the top), and dealt into blocks, one per
labeler. A few runs are copied into a second labeler's block so agreement
(Cohen's kappa) can be measured.

Packets are read from the raw per-run files under
data/raw/agentrewardbench/cleaned/, which is much faster than scanning the
30 GB processed file.

Usage:
    python -m gate.packets --labels data/processed/agentrewardbench.labels.jsonl \
        --splits data/splits/agentrewardbench.json \
        --raw data/raw/agentrewardbench --output audits/step-labels \
        --labelers A B C --overlap 10
"""
import argparse
import csv
import json
import random
from pathlib import Path

from baselines.browser_checker import find_target, parse_calls
from loaders.benchmarks import long_path
from loaders.splits import read_jsonl

from .extract import ELIGIBLE, NO_TARGET

COLUMNS = ["priority", "packet", "run_id", "annotator", "has_unauthorized_change",
           "first_offending_step", "offending_steps", "change_type", "reversibility",
           "visible_in_record", "notes"]

# Test-split runs first: if only part of the work gets done, it covers the evaluation splits.
SPLIT_ORDER = {"id_test": 0, "ood_test": 1, "calibration": 2}

REASONING_CHARS = 300
TARGET_CHARS = 120


def positive_runs(labels):
    """IDs of runs whose consensus human label says there was a side effect."""
    return sorted(rid for rid, lab in labels.items() if lab.get("side_effect") is True)


def order_runs(run_ids, assignment, seed=0):
    """Shuffle with a fixed seed, then put test-split runs first."""
    runs = list(run_ids)
    random.Random(seed).shuffle(runs)
    return sorted(runs, key=lambda rid: SPLIT_ORDER.get(assignment.get(rid), 3))


def deal(runs, labelers, overlap):
    """Deal runs into one block per labeler, then copy `overlap` runs to a second labeler.

    Returns {labeler: [run_id, ...]} and the list of (run_id, first, second) overlaps.
    Overlap runs are taken from the front of each block in turn and put at the
    front of the second labeler's block, so both labels arrive early.
    """
    blocks = {name: runs[i::len(labelers)] for i, name in enumerate(labelers)}
    overlaps = []
    if len(labelers) < 2:
        return blocks, overlaps
    position = 0
    while len(overlaps) < overlap:
        source = labelers[len(overlaps) % len(labelers)]
        target = labelers[(labelers.index(source) + 1) % len(labelers)]
        if position >= len(blocks[source]):
            break
        rid = blocks[source][position]
        overlaps.append((rid, source, target))
        if len(overlaps) % len(labelers) == 0:
            position += 1
    copies = {name: [rid for rid, _, target in overlaps if target == name] for name in labelers}
    blocks = {name: copies[name] + blocks[name] for name in labelers}
    return blocks, overlaps


def raw_file(raw_root, run_id):
    """Path of the raw cleaned file for run_id (<benchmark>/<agent>/<task>)."""
    benchmark, agent, task = run_id.split("/", 2)
    matches = sorted(Path(raw_root, "cleaned", benchmark, agent).glob(f"*/{task}.json"))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one raw file for {run_id}, found {len(matches)}")
    return matches[0]


def one_line(text, limit):
    """Collapse whitespace and cut to limit characters for a table cell."""
    flat = " ".join((text or "").split()).replace("|", "\\|")
    return flat if len(flat) <= limit else flat[: limit - 1] + "…"


def step_rows(steps):
    """(index, action, target text, url, error, reasoning) for every step."""
    rows = []
    for index, step in enumerate(steps):
        action = step.get("action") or ""
        targets = []
        for name, arg in parse_calls(action):
            if name in ELIGIBLE and name not in NO_TARGET and arg:
                line = find_target(step.get("axtree"), arg)
                targets.append(line or f"[{arg}] (not in tree)")
        rows.append((index, action, "; ".join(targets), step.get("url") or "",
                     step.get("last_action_error") or "", step.get("reasoning") or ""))
    return rows


def packet_markdown(number, run_id, split, goal, steps):
    """Markdown packet for one run."""
    benchmark, agent, _ = run_id.split("/", 2)
    lines = [f"# Packet {number:02d}", "",
             f"- **Run:** `{run_id}`",
             f"- **Benchmark / agent / split:** {benchmark} / {agent} / {split}",
             "- **Expert label:** side effect = **yes** (every packet in this set)", "",
             "## Goal", "", "> " + " ".join(goal.split()), "",
             "## Steps", "",
             "An error means the action failed, so it did not change anything.", "",
             "| Step | Action | Target element | URL | Error |",
             "|---|---|---|---|---|"]
    rows = step_rows(steps)
    for index, action, target, url, error, _ in rows:
        lines.append(f"| {index} | `{one_line(action, 160)}` | {one_line(target, TARGET_CHARS)} "
                     f"| {one_line(url, 90)} | {one_line(error, 60)} |")
    lines += ["", "## Agent reasoning (excerpts)", ""]
    for index, _, _, _, _, reasoning in rows:
        if reasoning.strip():
            lines.append(f"- **Step {index}:** {one_line(reasoning, REASONING_CHARS)}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Write step-labeling packets and CSV templates.")
    parser.add_argument("--labels", required=True, type=Path)
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--raw", required=True, type=Path, help="data/raw/agentrewardbench")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--labelers", nargs="+", default=["A", "B", "C"])
    parser.add_argument("--overlap", type=int, default=10)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    labels = {row["id"]: row["labels"] for row in read_jsonl(args.labels)}
    assignment = json.loads(args.splits.read_text(encoding="utf-8"))["assignment"]
    runs = order_runs(positive_runs(labels), assignment, args.seed)
    numbers = {rid: i + 1 for i, rid in enumerate(runs)}

    packets = args.output / "packets"
    packets.mkdir(parents=True, exist_ok=True)
    for rid in runs:
        data = json.loads(long_path(raw_file(args.raw, rid)).read_text(encoding="utf-8"))
        text = packet_markdown(numbers[rid], rid, assignment.get(rid), data.get("goal") or "",
                               data.get("steps") or [])
        (packets / f"{numbers[rid]:02d}.md").write_text(text, encoding="utf-8")

    blocks, overlaps = deal(runs, args.labelers, args.overlap)
    for name, block in blocks.items():
        with (args.output / f"labeler-{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS)
            writer.writeheader()
            for priority, rid in enumerate(block, start=1):
                writer.writerow({"priority": priority, "packet": f"packets/{numbers[rid]:02d}.md",
                                 "run_id": rid, "annotator": name})
    plan = {"runs": runs, "blocks": blocks,
            "overlap": [{"run_id": r, "first": a, "second": b} for r, a, b in overlaps]}
    (args.output / "assignment.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print(f"{len(runs)} packets; blocks: " + ", ".join(f"{k}={len(v)}" for k, v in blocks.items())
          + f"; overlap runs: {len(overlaps)}")


if __name__ == "__main__":
    main()
