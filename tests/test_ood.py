"""Unit tests for analysis.ood. No data, network or API key needed."""
import math
import unittest

from analysis.ood import analyse, markdown, parts, slice_result


def make(benchmark, agent, task, split, success, score):
    return (f"{benchmark}/{agent}/{benchmark}.{task}", split,
            {"success": success, "side_effect": False},
            {"outcome": "unknown", "side_effect": "pass", "scores": {"outcome": score}})


class OodTests(unittest.TestCase):
    def setUp(self):
        rows = []
        # In distribution: bad runs score low, so a threshold separates them.
        for benchmark in ("alpha", "beta"):
            for task in range(8):
                for split in ("calibration", "id_test"):
                    good = task % 2 == 0
                    rows.append(make(benchmark, "a1", f"{split}{task}", split, good, 0.9 if good else 0.1))
        # Shifted: bad runs score high, so the threshold lets them through.
        for task in range(8):
            rows.append(make("shifted", "a1", task, "ood_test", False, 0.9))
        self.labels = {r[0]: r[2] for r in rows}
        self.assignment = {r[0]: r[1] for r in rows}
        self.predictions = {r[0]: r[3] for r in rows}

    def test_parts(self):
        self.assertEqual(parts("webarena/agent/webarena.1"), ("webarena", "agent"))

    def test_guarantee_holds_in_distribution_and_breaks_under_shift(self):
        report = analyse(self.labels, self.assignment, [("v", self.predictions)],
                         alphas={"outcome": 0.1, "side_effect": 0.1})
        outcome = report["verifiers"]["v"]["outcome"]
        self.assertFalse(math.isinf(outcome["lambda"]))
        by_slice = {(r["split"], r["slice"]): r for r in outcome["slices"] if r["kind"] == "benchmark"}
        self.assertTrue(by_slice[("id_test", "alpha")]["holds"])
        self.assertFalse(by_slice[("ood_test", "shifted")]["holds"])
        self.assertEqual({r["held_out"] for r in outcome["leave_one_benchmark_out"]}, {"alpha", "beta"})
        self.assertIn("BREAKS", markdown(report))

    def test_trivially_safe_when_base_rate_below_alpha(self):
        subset = {k: v for k, v in self.predictions.items() if k.startswith("alpha/")}
        labels = {k: {"success": True, "side_effect": False} for k in subset}
        result = slice_result(labels, subset, "outcome", 0.5, 0.1)
        self.assertTrue(result["trivially_safe"])


if __name__ == "__main__":
    unittest.main()
