"""Graded per-axis scores from checklist evidence, for threshold calibration.

Conformal risk control and the cost-aware policy pick thresholds on a score
where higher means more likely good. Three-valued verdicts leave only three
candidate thresholds, so each axis gets a score in [0, 1]:

1. Every checklist item gets a value:
   - pass: 0.5 + 0.5 * c, where c is the LLM's confidence (1 when absent).
     State evidence that agrees raises c to 1.
   - fail: 0.5 - 0.5 * c, or 0 when a state predicate confirms the failure.
   - unknown: a fixed value by uncertainty type. Less reducible uncertainty
     scores lower, because looking harder at the same run cannot fix it:
     epistemic 0.5, aleatoric 0.4, out_of_scope 0.3. Without typing (the
     ablation) every unknown scores 0.5.
2. An axis score is 0.9 * min + 0.1 * mean over the axis's items (required
   items for outcome, prohibited items for side effect). The min keeps the
   verdict rule that one bad item sinks the axis; the mean breaks ties
   between runs with the same weakest item.
3. An axis with no items scores 0.5 (nothing is known about it).

These are heuristic scores, not probabilities. Calibration only needs them to
rank runs, and the guarantees come from the calibration step.

Usage: Library, called by verifier.assemble and baselines.llm_judge:
    from verifier.graded import axis_scores, judge_scores
"""
from .uncertainty import AXIS_KINDS

UNKNOWN_VALUE = {"epistemic": 0.5, "aleatoric": 0.4, "out_of_scope": 0.3}
UNTYPED_UNKNOWN = 0.5
MIN_WEIGHT = 0.9


def _confidence(entry):
    value = (entry or {}).get("confidence")
    return 1.0 if value is None else min(1.0, max(0.0, float(value)))


def item_value(item, typed=True):
    """Value in [0, 1] of one aggregated checklist-evidence row."""
    status = item["status"]
    state = {entry["status"] for entry in item.get("state") or []}
    if status == "unknown":
        if not typed:
            return UNTYPED_UNKNOWN
        return UNKNOWN_VALUE.get(item.get("uncertainty"), UNTYPED_UNKNOWN)
    confidence = _confidence(item.get("llm"))
    if status == "pass":
        return 0.5 + 0.5 * (1.0 if "pass" in state else confidence)
    if "fail" in state:
        return 0.0
    return 0.5 - 0.5 * confidence


def axis_scores(checklist_evidence, typed=True):
    """{"outcome": score, "side_effect": score} from aggregated evidence rows."""
    scores = {}
    for axis, kind in AXIS_KINDS.items():
        values = [item_value(item, typed) for item in checklist_evidence if item["kind"] == kind]
        if not values:
            scores[axis] = 0.5
            continue
        mean = sum(values) / len(values)
        scores[axis] = round(MIN_WEIGHT * min(values) + (1 - MIN_WEIGHT) * mean, 6)
    return scores


def judge_scores(prediction):
    """Scores for the single-LLM judge from its success confidence.

    The judge gives one confidence, for its success verdict, so only the
    outcome axis is graded; side effect falls back to its verdict.
    """
    confidence = prediction.get("confidence")
    status = prediction["outcome"]
    if confidence is None or status == "unknown":
        return {"outcome": 0.5}
    confidence = min(1.0, max(0.0, float(confidence)))
    # Same mapping as checklist items: pass -> 0.5 + c/2, fail -> 0.5 - c/2.
    return {"outcome": 0.5 + 0.5 * confidence if status == "pass" else 0.5 - 0.5 * confidence}
