"""Unit tests for analysis.budgets (operating points at fixed review budgets)."""
import itertools
import unittest

from analysis.budgets import (analyse, expected_caught, operating_point, precision_at_recall, random_point,
                              tie_key, verdict_pr)


def rows(pairs):
    """[(record_id, group_id, score, good)] from (score, good) pairs, one task per run."""
    return [(f"r{i}", f"t{i}", s, g) for i, (s, g) in enumerate(pairs)]


class OperatingPointTests(unittest.TestCase):
    def test_perfect_ranking_catches_all_bad_within_budget(self):
        data = rows([(0.1, False), (0.2, False), (0.8, True), (0.9, True), (0.95, True),
                     (0.6, True), (0.7, True), (0.75, True), (0.85, True), (0.99, True)])
        point = operating_point(data, 0.2)
        self.assertEqual(point["review_rate"], 0.2)
        self.assertEqual(point["bad_caught"], 1.0)
        self.assertEqual(point["review_precision"], 1.0)
        self.assertEqual(point["risk_accepted"], 0.0)

    def test_hand_computed_partial_ranking(self):
        # Lowest two scores: one bad, one good. Accepted: two runs, one bad.
        data = rows([(0.1, False), (0.2, True), (0.3, False), (0.9, True)])
        point = operating_point(data, 0.5)
        self.assertEqual(point["bad_caught"], 0.5)
        self.assertEqual(point["review_precision"], 0.5)
        self.assertEqual(point["risk_accepted"], 0.5)

    def test_ties_are_broken_deterministically(self):
        data = rows([(0.5, False), (0.5, True), (0.5, True), (0.5, False)])
        self.assertEqual(operating_point(data, 0.5), operating_point(list(reversed(data)), 0.5))
        self.assertNotEqual(tie_key("r0"), tie_key("r1"))

    def test_random_baseline(self):
        data = rows([(0.1, False), (0.2, True), (0.3, True), (0.9, True)])
        self.assertEqual(random_point(data, 0.2),
                         {"review_rate": 0.2, "risk_accepted": 0.25, "bad_caught": 0.2, "review_precision": 0.25})


class ExpectedCaughtTests(unittest.TestCase):
    # Ten runs: two at 0.0 (one bad), four at 0.5 (two bad), four at 1.0 (one bad); four bad in all.
    TIED = rows([(0.0, False), (0.0, True), (0.5, False), (0.5, False), (0.5, True), (0.5, True),
                 (1.0, False), (1.0, True), (1.0, True), (1.0, True)])

    def test_hand_computed(self):
        # Budget 40%: 4 slots. Both 0.0 runs are reviewed (1 bad); 2 of the 4 runs tied at 0.5
        # are picked at random, so each of their 2 bad runs is reviewed with probability 1/2.
        self.assertAlmostEqual(expected_caught(self.TIED, 0.4), (1 + 2 * 2 / 4) / 4)

    def test_equals_the_mean_over_every_tie_break(self):
        tied_ids = [r[0] for r in self.TIED if r[2] == 0.5]
        bad = {r[0] for r in self.TIED if not r[3]}
        draws = [(1 + len(bad & set(pick))) / 4 for pick in itertools.combinations(tied_ids, 2)]
        self.assertAlmostEqual(expected_caught(self.TIED, 0.4), sum(draws) / len(draws))
        # The hash tie-break gives one of those draws.
        self.assertIn(operating_point(self.TIED, 0.4)["bad_caught"], draws)

    def test_matches_operating_point_without_ties(self):
        data = rows([(0.1, False), (0.2, True), (0.3, False), (0.9, True)])
        self.assertEqual(expected_caught(data, 0.5), operating_point(data, 0.5)["bad_caught"])

    def test_edge_cases(self):
        self.assertIsNone(expected_caught(rows([(0.1, True), (0.2, True)]), 0.5))   # no bad runs
        self.assertEqual(expected_caught(rows([(0.1, False), (0.2, True)]), 0.1), 0.0)  # zero slots


class PrecisionRecallTests(unittest.TestCase):
    def test_precision_at_recall(self):
        # Ranked by score: good, bad, good, bad. Recall 0.5 after 1 run (precision 1); recall 1 after 3 (2/3).
        data = rows([(0.9, True), (0.8, False), (0.7, True), (0.1, False)])
        self.assertEqual(precision_at_recall(data, 0.5), 1.0)
        self.assertAlmostEqual(precision_at_recall(data, 1.0), 2 / 3)

    def test_verdict_pr_counts_unknown_as_not_success(self):
        result = verdict_pr([(True, "pass"), (True, "unknown"), (False, "pass"), (False, "fail")])
        self.assertEqual(result["precision"], 0.5)
        self.assertEqual(result["recall"], 0.5)
        self.assertEqual(result["f1"], 0.5)


class AnalyseTests(unittest.TestCase):
    def test_analyse_reports_budgets_benchmarks_and_intervals(self):
        labels, preds, assignment = {}, {}, {}
        for i in range(30):
            rid = f"webarena/A/webarena.{i}"
            good = i % 3 != 0
            labels[rid] = {"success": good, "side_effect": False, "looping": False}
            preds[rid] = {"id": rid, "verifier": "v", "outcome": "pass" if good else "fail",
                          "side_effect": "pass"}
            assignment[rid] = "id_test" if i < 15 else "calibration"
        report = analyse(labels, assignment, [("v", preds)], axes=("outcome",), reps=20)
        entry = report["v"]["outcome"]["id_test"]
        self.assertEqual(entry["runs"], 15)
        self.assertIn("bad_caught_ci", entry["budgets"]["0.2"]["verifier"])
        self.assertEqual(entry["verdict_pr"]["precision"], 1.0)
        self.assertIn("webarena", entry["verdict_pr_by_benchmark"])


if __name__ == "__main__":
    unittest.main()
