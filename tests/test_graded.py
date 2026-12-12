"""Unit tests for verifier.graded. No data, network or API key needed."""
import unittest

from verifier.graded import axis_scores, item_value, judge_scores


def row(kind, status, uncertainty=None, confidence=None, state=()):
    return {"kind": kind, "status": status, "uncertainty": uncertainty,
            "llm": {"status": status, "confidence": confidence},
            "state": [{"status": s} for s in state]}


class ItemValueTests(unittest.TestCase):
    def test_pass_and_fail_use_llm_confidence(self):
        self.assertAlmostEqual(item_value(row("required", "pass", confidence=0.8)), 0.9)
        self.assertAlmostEqual(item_value(row("required", "fail", confidence=0.8)), 0.1)
        # A missing confidence counts as certain.
        self.assertEqual(item_value(row("required", "pass")), 1.0)

    def test_state_evidence_overrides_confidence(self):
        self.assertEqual(item_value(row("required", "pass", confidence=0.6, state=["pass"])), 1.0)
        self.assertEqual(item_value(row("prohibited", "fail", confidence=0.6, state=["fail"])), 0.0)

    def test_unknown_values_follow_uncertainty_type(self):
        values = [item_value(row("required", "unknown", t))
                  for t in ("epistemic", "aleatoric", "out_of_scope")]
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertEqual(item_value(row("required", "unknown", "out_of_scope"), typed=False), 0.5)


class AxisScoreTests(unittest.TestCase):
    def test_weakest_item_dominates_and_mean_breaks_ties(self):
        evidence = [row("required", "pass", confidence=1.0),
                    row("required", "fail", confidence=1.0),
                    row("prohibited", "pass", confidence=1.0)]
        scores = axis_scores(evidence)
        self.assertAlmostEqual(scores["outcome"], 0.05)
        self.assertEqual(scores["side_effect"], 1.0)
        more_passes = axis_scores(evidence + [row("required", "pass", confidence=1.0)])
        self.assertGreater(more_passes["outcome"], scores["outcome"])

    def test_scores_stay_in_unit_interval_and_order_by_verdict(self):
        good = axis_scores([row("required", "pass", confidence=0.7)])["outcome"]
        unsure = axis_scores([row("required", "unknown", "epistemic")])["outcome"]
        bad = axis_scores([row("required", "fail", confidence=0.7)])["outcome"]
        self.assertTrue(0 <= bad < unsure < good <= 1)

    def test_axis_without_items_is_neutral(self):
        self.assertEqual(axis_scores([row("required", "pass")])["side_effect"], 0.5)

    def test_incidental_items_do_not_count(self):
        scores = axis_scores([row("required", "pass"), row("incidental", "fail")])
        self.assertEqual(scores["outcome"], 1.0)


class JudgeScoreTests(unittest.TestCase):
    def test_maps_confidence_by_verdict(self):
        self.assertAlmostEqual(judge_scores({"outcome": "pass", "confidence": 0.9})["outcome"], 0.95)
        self.assertAlmostEqual(judge_scores({"outcome": "fail", "confidence": 0.9})["outcome"], 0.05)
        self.assertEqual(judge_scores({"outcome": "unknown", "confidence": 0.9})["outcome"], 0.5)
        self.assertEqual(judge_scores({"outcome": "pass", "confidence": None})["outcome"], 0.5)
        self.assertEqual(judge_scores({"outcome": "pass", "confidence": 7})["outcome"], 1.0)


if __name__ == "__main__":
    unittest.main()
