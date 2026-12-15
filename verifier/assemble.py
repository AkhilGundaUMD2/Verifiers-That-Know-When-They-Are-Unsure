"""Assemble verifier predictions offline from stored checklist item scores.

The expensive step, scoring checklist items with an LLM (python -m
verifier.scorer), runs once. This module combines those stored scores with
optional state evidence into two-axis predictions, without calling a model,
so every variant of the study comes from the same LLM outputs:

- hybrid:    LLM item scores + trajectory state evidence (the full verifier)
- checklist: LLM item scores only (--state-evidence omitted)
- *-untyped: the same, with uncertainty typing switched off (--untyped):
             no axis carries a type, so out-of-scope runs are not forced to
             review, and every unknown item gets the same graded value.

Each prediction carries verdicts, graded scores (verifier.graded), the
uncertainty type per axis, the per-item evidence, and the looping check.
"""
import argparse
import json
from pathlib import Path

from baselines.browser_checker import check_looping
from loaders.splits import read_jsonl

from .graded import axis_scores
from .hybrid import aggregate_evidence
from .scorer import load_checklists

AXES = ("outcome", "side_effect")
# (name, uses state evidence, uncertainty typing on), for --all-variants.
VARIANTS = (("hybrid", True, True), ("checklist", False, True),
            ("hybrid-untyped", True, False), ("checklist-untyped", False, False))


def llm_evidence(score_row):
    """Scorer items in the aggregation's evidence format ([] when unusable)."""
    if not score_row or score_row.get("items") is None:
        return []
    evidence = []
    for item in score_row["items"]:
        entry = {"item_id": item["id"], "status": item["status"], "reason": item.get("reason", "")}
        if item.get("cause") is not None:
            entry["cause"] = item["cause"]
        if item.get("confidence") is not None:
            entry["confidence"] = item["confidence"]
        evidence.append(entry)
    return evidence


def assemble_record(record, items, score_row, state_items, name, typed=True):
    """One prediction row for a trajectory."""
    aggregated = aggregate_evidence(items, llm_evidence(score_row), state_items or [])
    error = None
    if score_row is None:
        error = "No LLM item scores for this trajectory"
    elif score_row.get("items") is None:
        error = score_row.get("error") or "LLM item scores unavailable"
    uncertainty = aggregated["uncertainty"] if typed else {axis: None for axis in AXES}
    return {
        "id": record["id"],
        "verifier": name,
        "model": (score_row or {}).get("model"),
        "outcome": aggregated["outcome"],
        "side_effect": aggregated["side_effect"],
        "looping": check_looping(record)["status"],
        "scores": axis_scores(aggregated["checklist_evidence"], typed),
        "uncertainty": uncertainty,
        "checklist_evidence": aggregated["checklist_evidence"],
        "llm_error": error,
    }


def load_scores(path):
    """id -> scorer row. Later usable rows win, so a retry replaces an error."""
    rows = {}
    for row in read_jsonl(path):
        if row["id"] not in rows or row.get("items") is not None:
            rows[row["id"]] = row
    return rows


def load_state(path):
    """Read state-evidence JSONL into {record_id: items}; raises ValueError on duplicates or bad rows."""
    state = {}
    for row in read_jsonl(path):
        if row["id"] in state:
            raise ValueError(f"Duplicate state evidence for record: {row['id']}")
        if not isinstance(row.get("items"), list):
            raise ValueError(f"State evidence items must be a list for {row['id']}")
        state[row["id"]] = row["items"]
    return state


def main():
    """Command line: assemble checklist or hybrid predictions from stored item scores and evidence."""
    parser = argparse.ArgumentParser(description="Assemble two-axis predictions from stored item scores.")
    parser.add_argument("--input", required=True, type=Path, help="Processed JSONL from python -m loaders")
    parser.add_argument("--checklists", required=True, type=Path, help="JSONL from python -m verifier")
    parser.add_argument("--item-scores", required=True, type=Path, help="JSONL from python -m verifier.scorer")
    parser.add_argument("--state-evidence", type=Path,
                        help="JSONL from python -m verifier.evidence; omit for the checklist-only verifier")
    parser.add_argument("--untyped", action="store_true", help="Ablation: switch off uncertainty typing")
    parser.add_argument("--name", help="Verifier name (default: hybrid or checklist, plus -untyped)")
    output = parser.add_mutually_exclusive_group(required=True)
    output.add_argument("--output", type=Path)
    output.add_argument("--all-variants", metavar="PATTERN",
                        help="Write every variant in one pass to PATTERN with {variant} replaced, "
                             "e.g. results/{variant}_agentrewardbench.jsonl (needs --state-evidence)")
    args = parser.parse_args()
    if args.all_variants:
        if not args.state_evidence or "{variant}" not in args.all_variants:
            parser.error("--all-variants needs --state-evidence and a {variant} placeholder")
        variants = {name: (use_state, typed) for name, use_state, typed in VARIANTS}
        outputs = {name: Path(args.all_variants.format(variant=name)) for name in variants}
    else:
        name = args.name or (("hybrid" if args.state_evidence else "checklist")
                             + ("-untyped" if args.untyped else ""))
        variants = {name: (bool(args.state_evidence), not args.untyped)}
        outputs = {name: args.output}
    checklists = load_checklists(args.checklists)
    scores = load_scores(args.item_scores)
    state = load_state(args.state_evidence) if args.state_evidence else {}
    streams = {}
    for name, path in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        streams[name] = path.open("w", encoding="utf-8")
    written, no_checklist, no_scores = 0, 0, 0
    try:
        # The dataset is large, so every variant is written in the same pass.
        for record in read_jsonl(args.input):
            items = checklists.get(record["group_id"])
            if items is None:
                no_checklist += 1
                continue
            row = scores.get(record["id"])
            no_scores += row is None or row.get("items") is None
            if args.state_evidence and record["id"] not in state:
                raise ValueError(f"No state evidence found for record: {record['id']}")
            for name, (use_state, typed) in variants.items():
                prediction = assemble_record(record, items, row,
                                             state.get(record["id"]) if use_state else None,
                                             name, typed=typed)
                streams[name].write(json.dumps(prediction, ensure_ascii=False, sort_keys=True) + "\n")
            written += 1
    finally:
        for stream in streams.values():
            stream.close()
    print(json.dumps({"verifiers": list(variants), "predictions": written, "no_checklist": no_checklist,
                      "missing_item_scores": no_scores,
                      "outputs": [str(path) for path in outputs.values()]}, indent=2))


if __name__ == "__main__":
    main()
