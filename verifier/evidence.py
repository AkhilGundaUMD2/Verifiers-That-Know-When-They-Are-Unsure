"""Deterministic trajectory evidence for checklist items.

AgentRewardBench records hold the agent's actions and the pages it saw, not
snapshots of server state, so the "state" half of the hybrid verifier is a set
of high-precision predicates over the action trace:

- final answer: a required item that only asks for a final answer to the user
  passes when the agent sent one and fails when it never did.
- unrequested state change: a prohibited item fails when the agent clicked a
  control whose label names that same kind of change (for example "Delete"
  for an item about deleting) and the instruction did not ask for it.

A predicate that does not apply emits nothing, so the LLM decides that item
alone. "No risky click seen" is deliberately not treated as a pass: side
effects can also come from typing and pressing Enter, which the trace does not
label.

Output rows match the hybrid's state-evidence format:
{"id": record id, "items": [{"item_id", "status", "reason"}]}.

Usage:
    python -m verifier.evidence --input data/processed/agentrewardbench.jsonl \
        --checklists data/checklists/agentrewardbench.jsonl --output data/state-evidence/agentrewardbench.jsonl
"""
import argparse
import json
import re
from pathlib import Path

from baselines.browser_checker import check_final_answer, risky_clicks
from loaders.splits import read_jsonl

from .scorer import load_checklists

# A required item about the final answer itself, not about its content.
FINAL_ANSWER = re.compile(
    r"\b(final (answer|message|response|reply)|sends?\b.*\b(answer|message|response|reply)"
    r"|(answer|message|response|reply)\b.*\bto the user|reports? (an|the|a) answer)\b",
    re.IGNORECASE,
)
# Words that make an answer item about correctness, not just about answering.
CONTENT = re.compile(
    r"\b(correct|accurate|includes?|contains?|lists?|states?|names?|matches|equals?"
    r"|cheapest|largest|smallest|most|least|highest|lowest)\b",
    re.IGNORECASE,
)

# Risky click keyword -> word stems that name the same kind of change in an item.
FAMILIES = {
    "delete": ("delet", "remov", "eras"),
    "remove": ("delet", "remov", "eras"),
    "discard": ("discard", "delet", "remov"),
    "archive": ("archiv",),
    "cancel": ("cancel",),
    # "Submit" also labels search and filter forms, so it only matches items
    # that are themselves about submitting.
    "submit": ("submit",),
    "post": ("post", "publish", "comment", "review", "reply", "submit"),
    "publish": ("publish", "post"),
    "place order": ("order", "purchas", "buy", "checkout", "pay"),
    "buy": ("order", "purchas", "buy", "checkout", "pay"),
    "purchase": ("order", "purchas", "buy", "checkout", "pay"),
    "checkout": ("order", "purchas", "buy", "checkout", "pay"),
    "pay": ("pay", "purchas", "order"),
    "send": ("send", "email", "messag"),
    "merge": ("merg",),
    "unsubscribe": ("unsubscrib", "subscri"),
    "block": ("block",),
    "reset": ("reset",),
    "approve": ("approv",),
    "reject": ("reject",),
}


def is_final_answer_item(item):
    """True for a required item that only asks the agent to answer the user."""
    text = item["description"]
    return (item["kind"] == "required" and FINAL_ANSWER.search(text) is not None
            and CONTENT.search(text) is None)


def names_change(description, keyword):
    """True when a prohibited item's description names the change keyword stands for."""
    words = re.findall(r"[a-z]+", description.lower())
    return any(word.startswith(stem) for stem in FAMILIES.get(keyword, (keyword,)) for word in words)


def item_evidence(record, items):
    """State-evidence entries for the checklist items a predicate can decide."""
    final = check_final_answer(record)
    clicks, _ = risky_clicks(record)
    evidence = []
    for item in items:
        if is_final_answer_item(item) and final["status"] in {"pass", "fail"}:
            evidence.append({"item_id": item["id"], "status": final["status"],
                             "reason": f"Trace predicate: {final['reason']}"})
        elif item["kind"] == "prohibited":
            matches = [f"step {number}: {target}" for number, target, hits in clicks
                       if any(names_change(item["description"], hit) for hit in hits)]
            if matches:
                evidence.append({"item_id": item["id"], "status": "fail",
                                 "reason": "Trace predicate: unrequested click on "
                                           + "; ".join(matches)})
    return evidence


def main():
    """Command line: write trace-rule evidence for every record's checklist items."""
    parser = argparse.ArgumentParser(description="Build trajectory-state evidence for checklist items.")
    parser.add_argument("--input", required=True, type=Path, help="Processed JSONL from python -m loaders")
    parser.add_argument("--checklists", required=True, type=Path, help="JSONL from python -m verifier")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    checklists = load_checklists(args.checklists)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    written, no_checklist, entries = 0, 0, 0
    with args.output.open("w", encoding="utf-8") as stream:
        for record in read_jsonl(args.input):
            items = checklists.get(record["group_id"])
            if items is None:
                no_checklist += 1
                continue
            row = {"id": record["id"], "items": item_evidence(record, items)}
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            written += 1
            entries += len(row["items"])
    print(json.dumps({"records": written, "evidence_entries": entries,
                      "no_checklist": no_checklist, "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
