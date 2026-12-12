"""Print one processed record, optionally with its steps, for inspection.

Usage:
    python view_record.py NUMBER [--steps]
"""
import argparse
from itertools import islice
from pprint import pprint

from loaders.benchmarks import load_agentrewardbench

# Choose a one-based record number and optionally display its recorded actions.
parser = argparse.ArgumentParser(description="View an AgentRewardBench record.")
parser.add_argument("number", type=int, help="Record number, starting at 1")
parser.add_argument("--steps", action="store_true", help="Show recorded steps")
args = parser.parse_args()

# Reject invalid positions before reading any dataset files.
if args.number < 1:
    parser.error("Record number must be at least 1.")

# Read from the project's local copy of AgentRewardBench and its annotations.
records = load_agentrewardbench(
    "data/raw/agentrewardbench",
    "data/raw/agentrewardbench/annotations.csv",
)

# Skip to the requested record without building a list of the whole dataset.
# next returns None when the requested position is beyond the available records.
record = next(islice(records, args.number - 1, args.number), None)

if record is None:
    parser.error(f"Record {args.number} does not exist.")

# Keep the default display focused on the instruction, labels, and annotations.
pprint({
    "task_id": record["task_id"],
    "instruction": record["instruction"],
    "number_of_steps": len(record["steps"]),
    "labels": record["labels"],
    "annotations": record["annotations"],
})

# With --steps, show each action in order and handle steps without an action field.
if args.steps:
    import ast
    import re

    for number, step in enumerate(record["steps"], start=1):
        action = step.get("action")
        print(f"\nStep {number}: {action}")

        if not action:
            continue

        tree = step.get("axtree") or ""

        try:
            parsed = ast.parse(action)
        except SyntaxError:
            print("  Could not parse action.")
            continue

        for node in ast.walk(parsed):
            if not isinstance(node, ast.Call):
                continue

            name = getattr(node.func, "id", "")
            if name not in {"click", "fill", "hover", "press", "select_option"}:
                continue

            if not node.args or not isinstance(node.args[0], ast.Constant):
                continue

            target = str(node.args[0].value)
            pattern = rf"^\s*\[{re.escape(target)}\](?:\s|$)"
            matches = [
                line.strip()
                for line in tree.splitlines()
                if re.search(pattern, line)
            ]

            if matches:
                for match in matches:
                    print(f"  Target: {match}")
            else:
                print(f"  Target [{target}] not found in this step's tree.")

