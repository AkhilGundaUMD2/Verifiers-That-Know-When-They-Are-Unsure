"""Unit tests for analysis.ablations. No data, network or API key needed."""
import random
import unittest

from analysis.ablations import ALPHAS, COSTS, accept_only, analyse, markdown


def synthetic(tasks=60, seed=0):
    """Labels, split assignment, and graded predictions for a toy benchmark."""
    rng = random.Random(seed)
    labels, assignment, predictions = {}, {}, {}
    for task in range(tasks):
        split = ("calibration", "id_test", "ood_test")[task % 3]
        for agent in range(2):
            record_id = f"bench/agent{agent}/task.{task}"
            success = rng.random() < 0.4
            side_effect = rng.random() < 0.1
            labels[record_id] = {"success": success, "side_effect": side_effect}
            assignment[record_id] = split
            # Informative but noisy scores.
            outcome_score = min(1, max(0, (0.7 if success else 0.3) + rng.gauss(0, 0.2)))
            side_score = min(1, max(0, (0.2 if side_effect else 0.8) + rng.gauss(0, 0.2)))
            predictions[record_id] = {
                "outcome": "unknown", "side_effect": "unknown",
                "scores": {"outcome": outcome_score, "side_effect": side_score},
                "uncertainty": {"outcome": "out_of_scope" if task == 0 else None, "side_effect": None},
            }
    return labels, assignment, predictions


class AblationTests(unittest.TestCase):
    def test_report_covers_every_alpha_and_cost(self):
        labels, assignment, predictions = synthetic()
        report = analyse(labels, assignment, [("toy", predictions)], reps=20)
        outcome = report["variants"]["toy"]["outcome"]
        self.assertEqual([row["alpha"] for row in outcome["conformal"]], list(ALPHAS["outcome"]))
        self.assertEqual(len(outcome["cost"]), len(COSTS))
        policies = outcome["cost"][0]["policies"]
        self.assertIn("cost_aware", policies)
        self.assertIn("accept_only", policies)
        self.assertIn("id_test", policies["cost_aware"])
        self.assertIn("| toy | outcome |", markdown(report))

    def test_cost_aware_never_costs_more_than_accept_only_on_calibration(self):
        labels, assignment, predictions = synthetic(seed=3)
        report = analyse(labels, assignment, [("toy", predictions)], reps=10)
        for axis in ("outcome", "side_effect"):
            for row in report["variants"]["toy"][axis]["cost"]:
                policies = row["policies"]
                # The two-threshold search includes every accept-only policy.
                self.assertLessEqual(policies["cost_aware"]["calibration"]["mean_cost"],
                                     policies["accept_only"]["calibration"]["mean_cost"] + 1e-12)
                self.assertIn("ood_test", policies["cost_aware"])

    def test_accept_only_never_rejects(self):
        tasks = {"a": [(0.9, False, False)], "b": [(0.1, True, False)]}
        thresholds = accept_only(tasks, {"false_accept": 10, "false_reject": 1, "review": 0.2})
        self.assertIsNone(thresholds["low"])
        self.assertEqual(thresholds["high"], 0.9)


if __name__ == "__main__":
    unittest.main()
