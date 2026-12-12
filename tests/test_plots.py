"""Unit tests for analysis.plots (the original PNG figures, built from ablations, ood and pareto outputs). No data, network or API key needed."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

from analysis import ablations, ood, pareto
from tests.test_ablations import synthetic

HAS_MATPLOTLIB = importlib.util.find_spec("matplotlib") is not None


@unittest.skipUnless(HAS_MATPLOTLIB, "matplotlib is not installed")
class PlotSmokeTests(unittest.TestCase):
    def test_every_figure_renders_from_analysis_output(self):
        from analysis import plots
        labels, assignment, predictions = synthetic()
        runs = [("hybrid", predictions)]
        untyped = {i: {**p, "uncertainty": {"outcome": None, "side_effect": None}}
                   for i, p in predictions.items()}
        comparison = {"comparisons": {"hybrid": {"splits": {"id_test": {
            "outcome": {"false_accept_rate": 0.1, "review_rate": 0.4},
            "side_effect": {"false_accept_rate": None, "review_rate": 0.2}}}}}}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            plots.comparison(comparison, output)
            plots.pareto(pareto.analyse(labels, assignment, runs), output, {"outcome": 0.1})
            plots.ood(ood.analyse(labels, assignment, runs), output)
            plots.ablation_typing(ablations.analyse(
                labels, assignment, runs + [("hybrid-untyped", untyped)], reps=5), output)
            names = {path.name for path in output.glob("*.png")}
        self.assertEqual(names, {"comparison.png", "pareto_outcome.png", "pareto_side_effect.png",
                                 "ood_outcome.png", "ood_side_effect.png", "ablation_typing.png"})


if __name__ == "__main__":
    unittest.main()
