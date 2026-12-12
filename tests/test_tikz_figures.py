"""Unit tests for analysis.tikz_figures (curves and pgfplots text). No files or LaTeX needed."""
import unittest

from analysis.tikz_figures import (SERIES, budget_curve, budgets_figure, coords, reliability_figure,
                                   risk_coverage_curve)

# (record_id, group_id, score, good): two bad runs with the lowest scores.
ROWS = [("a", "g1", 0.1, False), ("b", "g2", 0.2, False), ("c", "g3", 0.8, True), ("d", "g4", 0.9, True)]


class CurveTests(unittest.TestCase):
    def test_curve_counts_bad_runs_in_lowest_scores(self):
        self.assertEqual(budget_curve(ROWS, steps=[0.0, 0.25, 0.5, 1.0]),
                         [(0.0, 0.0), (0.25, 0.5), (0.5, 1.0), (1.0, 1.0)])

    def test_curve_skips_budgets_without_bad_runs(self):
        good_only = [r[:3] + (True,) for r in ROWS]
        self.assertEqual(budget_curve(good_only, steps=[0.5]), [])

    def test_risk_coverage_accepts_top_scores(self):
        # Accepting the top half (c, d) gives risk 0; accepting all gives risk 0.5.
        self.assertEqual(risk_coverage_curve(ROWS, steps=[0.0, 0.5, 1.0]), [(0.5, 0.0), (1.0, 0.5)])

    def test_risk_panel_draws_base_rate_line(self):
        text = budgets_figure({"outcome": {"llm": [(0.5, 0.0)]}}, SERIES, {"outcome": "Task success"},
                              {"outcome": "risk"}, {"outcome": 0.75})
        self.assertIn("{75.0};", text)
        self.assertIn("Accepted runs that failed", text)

    def test_coords_are_percent(self):
        self.assertEqual(coords([(0.025, 0.5)]), "(2.5,50.0)")


class TextTests(unittest.TestCase):
    def test_budget_figure_has_series_legend_and_random_line(self):
        text = budgets_figure({"outcome": {"llm": [(0.0, 0.0), (0.5, 1.0)]}}, SERIES, {"outcome": "Failed runs"})
        self.assertIn("\\begin{groupplot}", text)
        self.assertIn("\\addlegendentry{LLM judge (ours)}", text)
        self.assertIn("\\addlegendentry{Random}", text)
        self.assertIn("(50.0,100.0)", text)
        self.assertNotIn("Checklist verifier", text)  # no curve, no legend entry

    def test_reliability_figure_plots_bins(self):
        text = reliability_figure({"llm": [[0.1, 0.05, 40], [0.9, 0.8, 40]]}, SERIES)
        self.assertIn("(10.0,5.0) (90.0,80.0)", text)
        self.assertIn("Perfect calibration", text)


if __name__ == "__main__":
    unittest.main()
