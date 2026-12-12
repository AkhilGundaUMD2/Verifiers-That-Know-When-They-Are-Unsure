"""Unit tests for analysis.common, analysis.pareto. No data, network or API key needed."""
import math
import unittest

from analysis.common import json_safe, markdown_table
from analysis.pareto import analyse, area, curve, review_at_risk


def rid(task, run):
    return f"bench/agent{run}/task.{task}"


class CurveTests(unittest.TestCase):
    def setUp(self):
        # Two tasks with one run each: a good run scored high, a bad run scored low.
        self.tasks = {"a": [(0.9, False)], "b": [(0.2, True)]}

    def test_curve_runs_from_escalate_all_to_accept_all(self):
        points = curve(self.tasks)
        self.assertTrue(math.isinf(points[0][0]))
        self.assertEqual(points[0][1:], (1.0, 0.0))
        self.assertEqual(points[-1][1:], (0.0, 0.5))
        self.assertIn((0.9, 0.5, 0.0), points)

    def test_perfect_ranking_has_smaller_area_than_reversed(self):
        reversed_tasks = {"a": [(0.2, False)], "b": [(0.9, True)]}
        self.assertLess(area(curve(self.tasks)), area(curve(reversed_tasks)))

    def test_review_at_risk(self):
        points = curve(self.tasks)
        self.assertEqual(review_at_risk(points, 0.0), 0.5)
        self.assertEqual(review_at_risk(points, 0.5), 0.0)


class AnalyseTests(unittest.TestCase):
    def test_reports_each_split_and_axis(self):
        labels = {rid(1, 1): {"success": True, "side_effect": False},
                  rid(2, 1): {"success": False, "side_effect": False},
                  rid(3, 1): {"success": True, "side_effect": True}}
        assignment = {rid(1, 1): "calibration", rid(2, 1): "calibration", rid(3, 1): "id_test"}
        predictions = {
            rid(1, 1): {"outcome": "pass", "side_effect": "pass"},
            rid(2, 1): {"outcome": "fail", "side_effect": "pass"},
            rid(3, 1): {"outcome": "pass", "side_effect": "unknown", "scores": {"side_effect": 0.3}},
        }
        report = analyse(labels, assignment, [("v", predictions)])
        self.assertEqual(set(report["v"]["outcome"]), {"calibration", "id_test"})
        self.assertEqual(report["v"]["side_effect"]["id_test"]["base_risk"], 1.0)


class CommonTests(unittest.TestCase):
    def test_json_safe_and_table(self):
        self.assertEqual(json_safe({"x": [math.inf]}), {"x": ["inf"]})
        self.assertEqual(markdown_table(["a"], [[1]]), "| a |\n|---|\n| 1 |")


if __name__ == "__main__":
    unittest.main()
