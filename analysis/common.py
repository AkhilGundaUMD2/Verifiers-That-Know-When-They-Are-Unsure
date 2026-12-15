"""Shared loading and formatting for the analysis scripts.

Loading: load_labels (run id -> expert labels), load_assignment (run id ->
split), load_predictions (one verifier's JSONL, rejecting duplicate runs and
mixed verifiers), load_runs (several verifiers, uniquely named), by_split and
predicts_axis (does a verifier answer success / side effects at all).
Output: json_safe and write_json (infinity as "inf"), fmt and markdown_table
for the results/*.md tables.

Usage: Library, imported by every analysis script and by verifier.certify and
gate.permissions:
    from analysis.common import load_labels, load_predictions, load_assignment, load_runs
"""
import json
import math
from pathlib import Path

from loaders.splits import read_jsonl

SPLITS = ("calibration", "id_test", "ood_test")
AXES = ("outcome", "side_effect")


def load_labels(path):
    """Read a labels JSONL into {record_id: labels}."""
    return {row["id"]: row["labels"] for row in read_jsonl(path)}


def predicts_axis(predictions, axis):
    """False when a verifier never gives a verdict or score on this axis (e.g. a rule-based
    success check says nothing about side effects). Such a verifier is left out of that axis
    instead of being scored as if it had abstained on every run."""
    return any(p.get(axis) not in (None, "unknown") or axis in (p.get("scores") or {})
               for p in predictions.values())


def load_assignment(path):
    """Read a split file and return its {record_id: split} assignment."""
    return json.loads(Path(path).read_text(encoding="utf-8"))["assignment"]


def load_predictions(path):
    """id -> prediction, rejecting duplicates and mixed verifiers."""
    predictions = {}
    for row in read_jsonl(path):
        if row["id"] in predictions:
            raise ValueError(f"Duplicate prediction {row['id']} in {path}")
        predictions[row["id"]] = row
    if not predictions:
        raise ValueError(f"No predictions in {path}")
    names = {row.get("verifier") for row in predictions.values()}
    if len(names) != 1:
        raise ValueError(f"{path} mixes verifiers: {sorted(map(str, names))}")
    return predictions


def verifier_name(predictions, path):
    """The verifier name recorded in `predictions`, else the stem of the file at `path`."""
    name = next(iter(predictions.values())).get("verifier")
    return name or Path(path).stem


def load_runs(paths):
    """[(name, predictions)] with names made unique by file stem when needed."""
    runs, seen = [], set()
    for path in paths:
        predictions = load_predictions(path)
        name = verifier_name(predictions, path)
        if name in seen:
            name = Path(path).stem
        if name in seen:
            raise ValueError(f"Two prediction files share the name {name!r}")
        seen.add(name)
        runs.append((name, predictions))
    return runs


def by_split(predictions, assignment):
    """Group {record_id: prediction} by split; raises ValueError for a record with no split."""
    subsets = {split: {} for split in SPLITS}
    for record_id, prediction in predictions.items():
        if record_id not in assignment:
            raise ValueError(f"Record is absent from split assignment: {record_id}")
        subsets[assignment[record_id]][record_id] = prediction
    return subsets


def json_safe(value):
    """Infinity as the string "inf", recursively, since JSON has no infinity."""
    if isinstance(value, float) and math.isinf(value):
        return "inf"
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    return value


def write_json(path, value):
    """Write `value` to `path` as sorted, indented JSON, creating parent folders."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(json_safe(value), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def fmt(value, digits=3):
    """Table cell for a rate or threshold: "-" when missing, "inf" for infinity."""
    if value is None:
        return "-"
    if isinstance(value, str):
        return value
    if isinstance(value, float) and math.isinf(value):
        return "inf"
    return f"{value:.{digits}f}"


def markdown_table(header, rows):
    """A Markdown table with the given header and rows, as one string."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)
