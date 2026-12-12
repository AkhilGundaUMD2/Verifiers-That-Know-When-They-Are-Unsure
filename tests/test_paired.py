"""Unit tests for analysis.paired. No data, network or API key needed."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run_experiments
from analysis.paired import analyse, compare_pair


def verdict(outcome, side_effect="pass"):
    return {"outcome": outcome, "side_effect": side_effect}


class PairedComparisonTests(unittest.TestCase):
    def setUp(self):
        self.first = "arena/a/arena.1"
        self.second = "arena/a/arena.2"
        self.rules_only = "arena/a/arena.3"
        self.ood = "work/a/work.1"
        self.labels = {
            self.first: {"success": False, "side_effect": True},
            self.second: {"success": None, "side_effect": False},
            self.rules_only: {"success": False, "side_effect": True},
            self.ood: {"success": True, "side_effect": False},
        }
        self.assignment = {record_id: "id_test" for record_id in self.labels}
        self.assignment[self.ood] = "ood_test"
        self.rules = {record_id: verdict("pass") for record_id in self.labels}
        self.hybrid = {
            self.first: verdict("unknown", "fail"),
            self.second: verdict("unknown", "unknown"),
            self.ood: verdict("pass"),
        }

    def test_each_baseline_uses_its_own_intersection_and_reports_coverage(self):
        runs = [("rules", self.rules), ("llm", {self.second: verdict("pass")}),
                ("hybrid", self.hybrid)]
        report = analyse(self.labels, self.assignment, runs, reps=50)["splits"]
        held_out = report["id_test"]
        self.assertEqual(held_out["expected_runs"], 3)
        self.assertEqual(held_out["coverage"], {"rules": 3, "llm": 1, "hybrid": 2})
        rules = held_out["comparisons"]["rules"]
        self.assertEqual(rules["shared_runs"], 2)
        self.assertEqual(held_out["comparisons"]["llm"]["shared_runs"], 1)
        outcome = rules["axes"]["outcome"]
        self.assertEqual(outcome["false_accept_rate"]["eligible_runs"], 1)
        self.assertEqual(outcome["false_accept_rate"]["delta_pp"], -100)
        self.assertIsNone(outcome["false_accept_rate"]["ci95_pp"])
        self.assertEqual(outcome["review_rate"]["eligible_runs"], 1)
        self.assertEqual(outcome["review_rate"]["delta_pp"], 100)
        side_effect = rules["axes"]["side_effect"]
        self.assertEqual(side_effect["false_accept_rate"]["delta_pp"], -100)
        self.assertEqual(side_effect["review_rate"]["delta_pp"], 50)
        ood_rules = report["ood_test"]["comparisons"]["rules"]
        missed = ood_rules["axes"]["side_effect"]["false_accept_rate"]
        self.assertEqual(missed["eligible_runs"], 0)
        self.assertIsNone(missed["baseline_rate"])
        self.assertIsNone(missed["delta_pp"])
        self.assertIsNone(missed["ci95_pp"])
        self.assertEqual(report["ood_test"]["comparisons"]["llm"]["shared_runs"], 0)

    def test_bootstrap_resamples_tasks_with_all_agent_runs(self):
        labels, rules, hybrid = {}, {}, {}
        for task in (1, 2):
            for agent in range(15):
                # Agent variants of a task must stay in its bootstrap cluster.
                suffix = ".improved" if agent % 2 else ""
                record_id = f"arena/{agent}/arena.{task}{suffix}"
                labels[record_id] = {"success": False, "side_effect": None}
                rules[record_id] = verdict("pass" if task == 1 else "fail")
                hybrid[record_id] = verdict("fail" if task == 1 else "pass")
        result = compare_pair(labels, rules, hybrid, reps=500, seed=0)
        self.assertEqual(result["shared_tasks"], 2)
        self.assertEqual(result["shared_runs"], 30)
        metric = result["axes"]["outcome"]["false_accept_rate"]
        self.assertEqual(metric["delta_pp"], 0)
        self.assertEqual(metric["ci95_pp"], [-100, 100])
        self.assertEqual(metric["valid_bootstrap_reps"], 500)
        reverse_order = dict(reversed(list(hybrid.items())))
        self.assertEqual(result, compare_pair(labels, rules, reverse_order, reps=500, seed=0))

    def test_cli_writes_report_and_summary_includes_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = root / "labels.jsonl"
            records.write_text("".join(json.dumps({"id": i, "labels": labels}) + "\n"
                                       for i, labels in self.labels.items()), encoding="utf-8")
            splits = root / "splits.json"
            splits.write_text(json.dumps({"assignment": self.assignment}), encoding="utf-8")
            paths = []
            for name, predictions in (("rules", self.rules), ("hybrid", self.hybrid)):
                path = root / f"{name}.jsonl"
                path.write_text("".join(json.dumps({"id": i, "verifier": name, **row}) + "\n"
                                        for i, row in predictions.items()), encoding="utf-8")
                paths.append(path)
            output = root / "results/paired-comparison.json"
            completed = subprocess.run(
                [sys.executable, "-m", "analysis.paired", *paths, "--records", records,
                 "--splits", splits, "--output", output, "--reps", "10"],
                cwd=run_experiments.ROOT, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["splits"]["id_test"]["comparisons"]["rules"]["shared_runs"], 2)
            with patch.object(run_experiments, "ROOT", root):
                run_experiments.stage_summary(None)
            summary = (root / "results/SUMMARY.md").read_text(encoding="utf-8")
            self.assertIn("## Paired verifier comparison", summary)
            self.assertIn(output.with_suffix(".md").read_text(encoding="utf-8").strip(), summary)

    def test_analysis_stage_runs_paired_comparison_with_available_predictions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "results").mkdir()
            (root / run_experiments.predictions("rules")).touch()
            with patch.object(run_experiments, "ROOT", root), patch.object(run_experiments, "run") as run:
                run_experiments.stage_analysis(None)
            run.assert_any_call(
                "-m", "analysis.paired", run_experiments.predictions("rules"),
                "--records", run_experiments.LABELS, "--splits", run_experiments.SPLITS,
                "--output", "results/paired-comparison.json",
            )
