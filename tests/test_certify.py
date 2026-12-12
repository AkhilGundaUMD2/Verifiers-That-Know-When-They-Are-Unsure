"""Unit tests for verifier.certify (Clopper-Pearson bounds, fixed-sequence testing, TaskBoot)."""
import unittest

from verifier.certify import (INF, binom_cdf, conditional_risk, counts, coverage, cp_upper,
                              fixed_sequence, grid, min_accepted, naive_cp, resplit, start_at,
                              task_cp, taskboot)


class BinomialTests(unittest.TestCase):
    def test_binom_cdf_small_cases(self):
        self.assertAlmostEqual(binom_cdf(0, 2, 0.5), 0.25)
        self.assertAlmostEqual(binom_cdf(1, 2, 0.5), 0.75)
        self.assertEqual(binom_cdf(2, 2, 0.3), 1.0)
        self.assertEqual(binom_cdf(-1, 5, 0.3), 0.0)

    def test_cp_upper_known_values(self):
        # Zero errors: the bound solves (1 - p)^n = delta.
        self.assertAlmostEqual(cp_upper(0, 30, 0.05), 1 - 0.05 ** (1 / 30), places=6)
        self.assertAlmostEqual(cp_upper(0, 30, 0.05), 0.0950, places=4)
        self.assertAlmostEqual(cp_upper(0, 100, 0.05), 0.0295, places=4)
        # One error in 20: the standard table value is about 0.2161.
        self.assertAlmostEqual(cp_upper(1, 20, 0.05), 0.2161, places=3)

    def test_cp_upper_degenerate(self):
        self.assertEqual(cp_upper(0, 0, 0.05), 1.0)
        self.assertEqual(cp_upper(5, 5, 0.05), 1.0)


class SequenceTests(unittest.TestCase):
    def test_fixed_sequence_stops_at_first_failure(self):
        bounds = {0.9: 0.01, 0.8: 0.05, 0.7: 0.20, 0.6: 0.02}
        self.assertEqual(fixed_sequence([0.9, 0.8, 0.7, 0.6], bounds.get, 0.1), 0.8)
        self.assertEqual(fixed_sequence([0.9], lambda lam: 0.5, 0.1), INF)

    def test_grid_is_strictest_first_and_capped(self):
        tasks = {f"t{i}": [(i / 1000, False)] for i in range(1000)}
        thresholds = grid(tasks, size=10)
        self.assertLessEqual(len(thresholds), 10)
        self.assertEqual(thresholds, sorted(thresholds, reverse=True))
        self.assertEqual(thresholds[0], 0.999)


class RiskTests(unittest.TestCase):
    TASKS = {"a": [(0.9, False), (0.8, True)], "b": [(0.7, False), (0.2, True)]}

    def test_counts_risk_and_coverage(self):
        self.assertEqual(counts(self.TASKS["a"], 0.75), (2, 1))
        self.assertAlmostEqual(conditional_risk(self.TASKS, 0.5), 1 / 3)
        self.assertAlmostEqual(coverage(self.TASKS, 0.5), 0.75)
        self.assertEqual(conditional_risk(self.TASKS, 0.95), 0.0)


def clean_tasks(n_tasks, runs_per_task=4):
    """High scores are always good, low scores always bad."""
    return {f"t{i}": [(0.9, False)] * (runs_per_task // 2) + [(0.1, True)] * (runs_per_task // 2)
            for i in range(n_tasks)}


class CertificateTests(unittest.TestCase):
    def test_all_methods_accept_clean_high_scores(self):
        tasks = clean_tasks(100)
        self.assertEqual(naive_cp(tasks, 0.1, 0.05), 0.9)
        self.assertEqual(task_cp(tasks, 0.1, 0.05), 0.9)
        self.assertEqual(taskboot(tasks, 0.1, 0.05, reps=50), 0.9)

    def test_min_accepted_matches_zero_error_bound(self):
        n = min_accepted(0.1, 0.05)
        self.assertEqual(n, 29)
        self.assertLessEqual(cp_upper(0, n, 0.05), 0.1)
        self.assertGreater(cp_upper(0, n - 1, 0.05), 0.1)

    def test_tiny_strictest_threshold_does_not_end_the_walk(self):
        # Regression: 3 clean runs at score 0.99 used to fail first (cp_upper(0, 3) > 0.1)
        # and certify nothing, although 100 clean tasks sit at 0.9.
        tasks = clean_tasks(100)
        tasks["top"] = [(0.99, False)] * 3
        self.assertEqual(start_at([0.99, 0.9], [r for t in tasks.values() for r in t], 29), [0.9])
        self.assertEqual(naive_cp(tasks, 0.1, 0.05), 0.9)
        self.assertEqual(task_cp(tasks, 0.1, 0.05), 0.9)

    def test_too_few_tasks_certify_nothing(self):
        # Ten clean tasks: one run per task gives n <= 10, and cp_upper(0, 10) > 0.1.
        tasks = clean_tasks(10)
        self.assertEqual(task_cp(tasks, 0.1, 0.05), INF)

    def test_naive_is_more_permissive_than_task_cp_under_clustering(self):
        # 200 tasks; 40 runs each; a fifth of tasks are entirely bad at score 0.8.
        tasks = {}
        for i in range(200):
            bad = i % 5 == 0
            tasks[f"t{i}"] = [(0.8, bad)] * 40
        # Naive counts 8,000 runs and is confident; one run per task sees about 40 bad of 200.
        self.assertEqual(naive_cp(tasks, 0.25, 0.05), 0.8)
        self.assertEqual(task_cp(tasks, 0.15, 0.05), INF)

    def test_resplit_reports_every_method(self):
        report = resplit(clean_tasks(40), alpha=0.2, delta=0.05, reps=3)
        self.assertEqual(set(report["methods"]), {"naive_cp", "task_cp", "taskboot", "crc", "ltt"})
        for entry in report["methods"].values():
            self.assertGreaterEqual(entry["mean_coverage"], 0.0)
            self.assertEqual(entry["share_above_alpha"], 0.0)


if __name__ == "__main__":
    unittest.main()
