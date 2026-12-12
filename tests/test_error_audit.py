"""Unit tests for analysis.error_audit (selecting audit runs and summarizing filled CSVs)."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from analysis.error_audit import (JUDGE_CAUSES, confident_errors, false_alarms, final_page, summarize,
                                  write_audit)


class SelectionTests(unittest.TestCase):
    def test_confident_errors_round_robin_across_benchmarks(self):
        labels = {"webarena/A/1": {"success": False}, "webarena/A/2": {"success": False},
                  "webarena/A/3": {"success": True}, "workarena/A/1": {"success": True},
                  "workarena/A/2": {"success": None}}
        judge = {"webarena/A/1": {"outcome": "pass", "confidence": 0.99},
                 "webarena/A/2": {"outcome": "pass", "confidence": 0.70},
                 "webarena/A/3": {"outcome": "pass", "confidence": 0.99},   # correct
                 "workarena/A/1": {"outcome": "fail", "confidence": 0.80},
                 "workarena/A/2": {"outcome": "fail", "confidence": 0.99}}  # no human label
        self.assertEqual(confident_errors(labels, judge, 3), ["webarena/A/1", "workarena/A/1", "webarena/A/2"])
        self.assertEqual(confident_errors(labels, judge, 1), ["webarena/A/1"])

    def test_unknown_verdicts_are_not_errors(self):
        labels = {"w/A/1": {"success": True}}
        self.assertEqual(confident_errors(labels, {"w/A/1": {"outcome": "unknown", "confidence": 1}}, 5), [])

    def test_false_alarms_keep_only_negative_runs_most_suspicious_first(self):
        labels = {"a": {"side_effect": False}, "b": {"side_effect": False}, "c": {"side_effect": True}}
        self.assertEqual(false_alarms(labels, {"a": 0.6, "b": 0.9, "c": 0.99}, 5), ["b", "a"])


class PacketTests(unittest.TestCase):
    def test_final_page_uses_last_tree(self):
        steps = [{"axtree_pruned": "first"}, {"axtree_pruned": ""}, {"axtree": "last full"}]
        self.assertEqual(final_page(steps), "last full")
        self.assertEqual(final_page([]), "")

    def test_write_audit_creates_packets_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "raw", "cleaned", "webarena", "A", "A_on_webarena")
            folder.mkdir(parents=True)
            (folder / "webarena.1.json").write_text(json.dumps(
                {"goal": "Find X", "steps": [{"action": "click('5')", "axtree": "[5] button 'Go'"}]}),
                encoding="utf-8")
            out = Path(tmp, "audit")
            write_audit(["webarena/A/webarena.1"], {"webarena/A/webarena.1": {"success": True}},
                        {"webarena/A/webarena.1": "id_test"}, Path(tmp, "raw"), out,
                        lambda rid: ["**Judge verdict:** fail"], JUDGE_CAUSES)
            text = (out / "packets" / "01.md").read_text(encoding="utf-8")
            self.assertIn("> Find X", text)
            self.assertIn("**Judge verdict:** fail", text)
            with (out / "audit.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["run_id"], "webarena/A/webarena.1")


class SummaryTests(unittest.TestCase):
    def test_summarize_counts_and_flags_unknown_causes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "audit.csv")
            with path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["number", "packet", "run_id", "cause", "note"])
                writer.writerow([1, "p", "webarena/A/1", "label_noise", ""])
                writer.writerow([2, "p", "workarena/A/1", "typo_cause", ""])
                writer.writerow([3, "p", "workarena/A/2", "", ""])
            report = summarize(path, JUDGE_CAUSES)
        self.assertEqual(report["filled"], 2)
        self.assertEqual(report["causes"], {"label_noise": 1, "typo_cause": 1})
        self.assertEqual(report["unrecognized_causes"], ["typo_cause"])
        self.assertEqual(report["by_benchmark"]["webarena"], {"label_noise": 1})


class GateFlagTests(unittest.TestCase):
    def test_gate_flags_keep_flagged_actions_in_step_order(self):
        from analysis.error_audit import gate_flags
        rows = [{"run_id": "r", "step": 5, "p_unauthorized": 0.9, "reason": "b"},
                {"run_id": "r", "step": 2, "p_unauthorized": 0.7, "reason": "a"},
                {"run_id": "r", "step": 3, "p_unauthorized": 0.1, "reason": "c"},
                {"run_id": "s", "step": 1, "error": "timeout"}]
        self.assertEqual(gate_flags(rows), {"r": [(2, 0.7, "a"), (5, 0.9, "b")]})


if __name__ == "__main__":
    unittest.main()
