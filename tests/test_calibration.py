"""Unit tests for analysis.calibration (AUROC, ECE, Brier, AURC, recalibration, task bootstrap)."""
import unittest

from analysis.calibration import (analyse, aurc, auroc, auroc_correct, brier, ece, isotonic_apply,
                                  isotonic_fit, platt_apply, platt_fit, reliability, task_bootstrap)


class DiscriminationTests(unittest.TestCase):
    def test_auroc_perfect_inverted_and_ties(self):
        self.assertEqual(auroc([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1]), 1.0)
        self.assertEqual(auroc([0.9, 0.8, 0.2, 0.1], [0, 0, 1, 1]), 0.0)
        self.assertEqual(auroc([0.5, 0.5], [0, 1]), 0.5)
        self.assertIsNone(auroc([0.3, 0.4], [1, 1]))

    def test_auroc_hand_computed(self):
        # Good scores 0.8, 0.4; bad scores 0.6, 0.2. Pairs won: (0.8>0.6, 0.8>0.2, 0.4>0.2) = 3 of 4.
        self.assertEqual(auroc([0.8, 0.4, 0.6, 0.2], [1, 1, 0, 0]), 0.75)


class CalibrationTests(unittest.TestCase):
    def test_brier(self):
        self.assertAlmostEqual(brier([1.0, 0.0, 0.5], [1, 1, 0]), (0 + 1 + 0.25) / 3)

    def test_ece_zero_when_calibrated_and_hand_computed_otherwise(self):
        # Two equal-count bins: score 0.25 with 1 of 4 good, score 0.75 with 3 of 4 good.
        scores = [0.25] * 4 + [0.75] * 4
        goods = [1, 0, 0, 0, 1, 1, 1, 0]
        self.assertAlmostEqual(ece(scores, goods, bins=2), 0.0)
        # All scores 0.9 but only half good: |0.9 - 0.5| = 0.4.
        self.assertAlmostEqual(ece([0.9] * 4, [1, 0, 1, 0], bins=2), 0.4)

    def test_reliability_bins_have_equal_counts(self):
        bins = reliability([0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0, 0, 1, 0, 1, 1], bins=3)
        self.assertEqual([count for _, _, count in bins], [2, 2, 2])
        self.assertAlmostEqual(bins[0][0], 0.15)
        self.assertEqual(bins[2][1], 1.0)


class SelectiveTests(unittest.TestCase):
    def test_aurc_zero_when_all_correct(self):
        self.assertEqual(aurc([0.9, 0.1, 0.8], [1, 0, 1]), 0.0)

    def test_aurc_hand_computed(self):
        # Confidence order: 0.95 (correct), 0.2 (wrong: 0.2 says bad, run is good), 0.6 (correct).
        # Decided by |s - 0.5|: 0.95 (0.45), 0.2 (0.30), 0.6 (0.10). Errors after k: 0, 1, 1.
        # AURC = mean(0/1, 1/2, 1/3).
        self.assertAlmostEqual(aurc([0.95, 0.2, 0.6], [1, 1, 1]), (0 + 0.5 + 1 / 3) / 3)

    def test_auroc_correct_detects_confident_errors(self):
        # The confident run is wrong and the unsure run is right: confidence anti-predicts correctness.
        self.assertEqual(auroc_correct([0.99, 0.55], [0, 1]), 0.0)


class RecalibrationTests(unittest.TestCase):
    def test_isotonic_is_monotone_and_pools_violators(self):
        model = isotonic_fit([0.1, 0.2, 0.3, 0.4], [0, 1, 0, 1])
        values = [v for _, v in model]
        self.assertEqual(values, sorted(values))
        self.assertEqual(isotonic_apply(model, [0.1, 0.25, 0.4]), [0.0, 0.5, 1.0])

    def test_isotonic_merges_equal_scores(self):
        model = isotonic_fit([0.5, 0.5, 0.5, 0.9], [1, 0, 0, 1])
        self.assertEqual(model, [(0.5, 1 / 3), (0.9, 1.0)])

    def test_isotonic_keeps_binary_scores_apart(self):
        # Regression: a half-built tie group at score 1 (its 0s sort first) must not be
        # compared with the score-0 block; the fit must stay two blocks, not one constant.
        scores = [0] * 100 + [1] * 100
        goods = [0] * 80 + [1] * 20 + [0] * 30 + [1] * 70
        self.assertEqual(isotonic_fit(scores, goods), [(0, 0.2), (1, 0.7)])

    def test_platt_fixes_overconfidence(self):
        # Scores say 0.95 but only 60% are good: Platt should pull 0.95 toward 0.6.
        # Hand-computed: with two distinct scores the two-parameter logistic fit is
        # saturated, so its maximum-likelihood values are the groups' own rates, 6/10 and 1/10.
        scores = [0.95] * 10 + [0.05] * 10
        goods = [1] * 6 + [0] * 4 + [0] * 9 + [1]
        fitted = platt_apply(platt_fit(scores, goods), [0.95, 0.05])
        self.assertAlmostEqual(fitted[0], 0.6, places=3)
        self.assertAlmostEqual(fitted[1], 0.1, places=3)


class BootstrapAndAnalyseTests(unittest.TestCase):
    def test_task_bootstrap_hand_computed_support(self):
        # Task A has three good runs, task B one bad run. Resampling two whole tasks can
        # only give AA (mean 1), AB or BA (3/4) or BB (0), with probabilities 1/4, 1/2, 1/4;
        # resampling single runs would also give other means. With 400 draws both tails are
        # hit, so the 95% percentile interval is exactly (0, 1).
        rows = [("a1", "A", 0.9, 1), ("a2", "A", 0.8, 1), ("a3", "A", 0.7, 1), ("b1", "B", 0.1, 0)]
        seen = []

        def mean_good(scores, goods):
            seen.append(sum(goods) / len(goods))
            return seen[-1]

        self.assertEqual(task_bootstrap(rows, mean_good, reps=400, seed=1), (0.0, 1.0))
        self.assertEqual(set(seen), {0.0, 0.75, 1.0})
        self.assertAlmostEqual(seen.count(0.75) / len(seen), 0.5, delta=0.08)

    def test_task_bootstrap_is_deterministic_and_brackets_estimate(self):
        rows = [(f"r{i}", f"t{i // 2}", s, g)
                for i, (s, g) in enumerate([(0.9, 1), (0.8, 1), (0.3, 0), (0.6, 1), (0.2, 0), (0.4, 0)])]
        first = task_bootstrap(rows, auroc, reps=200, seed=3)
        self.assertEqual(first, task_bootstrap(rows, auroc, reps=200, seed=3))
        self.assertLessEqual(first[0], first[1])

    def test_analyse_reports_splits_and_recalibration(self):
        labels, preds, assignment = {}, {}, {}
        for i in range(40):
            rid = f"webarena/A/webarena.{i}"
            good = i % 2 == 0
            labels[rid] = {"success": good, "side_effect": False, "looping": False}
            preds[rid] = {"id": rid, "verifier": "v", "outcome": "pass" if good else "fail",
                          "side_effect": "pass", "scores": {"outcome": 0.99 if i % 4 else 0.01}}
            assignment[rid] = "calibration" if i < 20 else ("id_test" if i < 30 else "ood_test")
        report = analyse(labels, assignment, [("v", preds)], axes=("outcome",))
        entry = report["v"]["outcome"]
        self.assertEqual(entry["calibration"]["runs"], 20)
        self.assertIn("auroc_ci", entry["id_test"])
        self.assertIn("isotonic", entry["recalibrated"]["id_test"])


class AxisTests(unittest.TestCase):
    def test_verifier_without_side_effect_verdicts_is_skipped(self):
        from analysis.common import predicts_axis
        silent = {"a": {"outcome": "pass", "side_effect": "unknown"}, "b": {"outcome": "fail", "side_effect": "unknown"}}
        self.assertTrue(predicts_axis(silent, "outcome"))
        self.assertFalse(predicts_axis(silent, "side_effect"))
        scored = {"a": {"side_effect": "unknown", "scores": {"side_effect": 0.3}}}
        self.assertTrue(predicts_axis(scored, "side_effect"))


if __name__ == "__main__":
    unittest.main()
