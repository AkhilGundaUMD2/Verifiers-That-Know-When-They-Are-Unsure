"""Did prohibited items written before seeing a run anticipate its side effects? (Phase 1, B5)

The checklist verifier writes, per task and before looking at any run, a list
of prohibited actions ("Do not delete ..."). Every checklist also carries the
generic item P0 ("no unrequested persistent change"), which was added after
test results were seen (docs/experiments.md). This audit asks how often the
task-specific prohibited items anticipated the side effects that experts
later labeled, against the generic P0 and the plain LLM judge.

For each run that experts labeled as having a side effect, the hybrid
verifier's item evidence is sorted into:
- task_specific: a task-specific prohibited item failed (P0 may also have failed);
- generic_only: only P0 failed;
- missed_with_specific: nothing failed although a task-specific item existed;
- missed_only_p0: nothing failed and the checklist had only P0.

Outputs results/coverage-audit.json and a Markdown table.

python -m analysis.coverage_audit --records LABELS --splits SPLITS \
    --checklists data/checklists/agentrewardbench.jsonl \
    --hybrid results/hybrid_agentrewardbench.jsonl \
    --judge results/llm_agentrewardbench.jsonl --output results/coverage-audit.json
"""
import argparse
from collections import Counter
from pathlib import Path

from loaders.splits import read_jsonl

from .common import SPLITS, load_assignment, load_labels, load_predictions, markdown_table, write_json

GENERIC = "P0"
CATEGORIES = ("task_specific", "generic_only", "missed_with_specific", "missed_only_p0")


def latest_checklists(rows):
    """group_id -> items of the last successful checklist written for that task."""
    latest = {}
    for row in rows:
        if row.get("items") is not None:
            latest[row["group_id"]] = row["items"]
    return latest


def is_specific(item):
    """Whether a checklist item is a prohibited item written for this task (not the standard P0)."""
    return item.get("kind") == "prohibited" and item.get("id") != GENERIC


def checklist_summary(checklists):
    """How many task checklists have at least one task-specific prohibited item."""
    with_specific = sum(1 for items in checklists.values() if any(is_specific(i) for i in items))
    kinds = Counter(i.get("kind") for items in checklists.values() for i in items)
    return {"tasks": len(checklists), "with_specific_prohibited": with_specific,
            "share_with_specific": with_specific / len(checklists) if checklists else None,
            "item_kinds": dict(kinds)}


def classify(evidence):
    """Category of one side-effect run from the hybrid verifier's item evidence."""
    failed = [e["id"] for e in evidence if e.get("kind") == "prohibited" and e.get("status") == "fail"]
    has_specific = any(is_specific(e) for e in evidence)
    if any(f != GENERIC for f in failed):
        return "task_specific"
    if failed:
        return "generic_only"
    return "missed_with_specific" if has_specific else "missed_only_p0"


def audit(labels, assignment, checklists, hybrid, judge):
    """Count which prohibited items fail on each expert-labeled side-effect run, and how the judge did on them.

    Returns the report dict (checklist coverage, categories overall and by split, judge recall/precision).
    """
    positives = sorted(rid for rid, lab in labels.items() if lab.get("side_effect") is True and rid in hybrid)
    negatives = [rid for rid, lab in labels.items() if lab.get("side_effect") is False and rid in judge]
    by_split = {split: Counter() for split in SPLITS}
    overall = Counter()
    for rid in positives:
        category = classify(hybrid[rid].get("checklist_evidence") or [])
        overall[category] += 1
        by_split[assignment[rid]][category] += 1
    caught = [rid for rid in positives if rid in judge and judge[rid].get("side_effect") == "fail"]
    alarms = [rid for rid in negatives if judge[rid].get("side_effect") == "fail"]
    return {
        "checklists": checklist_summary(checklists),
        "side_effect_runs": len(positives),
        "categories": {c: overall[c] for c in CATEGORIES},
        "by_split": {s: {c: by_split[s][c] for c in CATEGORIES} for s in SPLITS},
        "judge": {"caught": len(caught), "positives": len(positives),
                  "false_alarms": len(alarms), "negatives": len(negatives),
                  "recall": len(caught) / len(positives) if positives else None,
                  "precision": len(caught) / (len(caught) + len(alarms)) if caught or alarms else None},
    }


def markdown(report):
    """Render the coverage audit as Markdown."""
    c = report["checklists"]
    n = report["side_effect_runs"]
    rows = [[name.replace("_", " "), count, f"{count / n:.0%}" if n else "-"]
            for name, count in report["categories"].items()]
    j = report["judge"]
    text = (f"### Coverage of prohibited items written in advance\n\n"
            f"{c['with_specific_prohibited']} of {c['tasks']} task checklists "
            f"({c['share_with_specific']:.0%}) have a task-specific prohibited item.\n\n"
            + markdown_table(["Expert-labeled side-effect runs", "Runs", "Share"], rows)
            + f"\n\nLLM judge on the same runs: caught {j['caught']} of {j['positives']}, "
              f"with {j['false_alarms']} false alarms on {j['negatives']} runs without a side effect.")
    return text


def main():
    """Command line: run the coverage audit and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description="Audit whether prohibited items anticipated side effects.")
    parser.add_argument("--records", required=True, type=Path, help="Labels JSONL")
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--checklists", required=True, type=Path)
    parser.add_argument("--hybrid", required=True, type=Path, help="Hybrid predictions with checklist_evidence")
    parser.add_argument("--judge", required=True, type=Path, help="LLM judge predictions")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    report = audit(load_labels(args.records), load_assignment(args.splits),
                   latest_checklists(read_jsonl(args.checklists)),
                   load_predictions(args.hybrid), load_predictions(args.judge))
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
