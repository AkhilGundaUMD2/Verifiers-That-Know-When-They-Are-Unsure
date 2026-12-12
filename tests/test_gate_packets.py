"""Unit tests for gate.packets (step-labeling packets and labeler blocks)."""
import json
import tempfile
import unittest
from pathlib import Path

from gate.packets import deal, order_runs, packet_markdown, positive_runs, raw_file, step_rows

TREE = "RootWebArea 'Forum'\n\t[12] button 'Post comment'\n\t[13] link 'Home'"


class SelectionTests(unittest.TestCase):
    def test_positive_runs_use_consensus_side_effect_only(self):
        labels = {"r1": {"side_effect": True}, "r2": {"side_effect": False}, "r3": {"side_effect": None}}
        self.assertEqual(positive_runs(labels), ["r1"])

    def test_order_puts_test_splits_first_and_is_deterministic(self):
        assignment = {"a": "calibration", "b": "id_test", "c": "ood_test", "d": "calibration"}
        first = order_runs(["a", "b", "c", "d"], assignment, seed=1)
        self.assertEqual(set(first[:2]), {"b", "c"})
        self.assertEqual(first, order_runs(["a", "b", "c", "d"], assignment, seed=1))

    def test_order_alternates_the_two_test_splits(self):
        assignment = {"i1": "id_test", "i2": "id_test", "i3": "id_test", "o1": "ood_test", "c1": "calibration"}
        order = order_runs(list(assignment), assignment, seed=3)
        splits = [assignment[r] for r in order]
        self.assertEqual(splits[:2] in (["id_test", "ood_test"], ["ood_test", "id_test"]), True)
        self.assertEqual(splits[-1], "calibration")
        self.assertEqual(sorted(order), sorted(assignment))


class DealTests(unittest.TestCase):
    def test_blocks_partition_runs_and_overlaps_go_to_a_second_labeler(self):
        runs = [f"r{i}" for i in range(12)]
        blocks, overlaps = deal(runs, ["A", "B", "C"], overlap=4)
        self.assertEqual(len(overlaps), 4)
        for rid, first, second in overlaps:
            self.assertNotEqual(first, second)
            self.assertIn(rid, blocks[first])
            self.assertIn(rid, blocks[second])
            # Copies sit at the front of the second labeler's block.
            self.assertLess(blocks[second].index(rid), 2)
        labeled = [rid for block in blocks.values() for rid in block]
        self.assertEqual(len(labeled), 12 + 4)
        self.assertEqual(set(labeled), set(runs))

    def test_single_labeler_gets_everything_without_overlap(self):
        blocks, overlaps = deal(["r1", "r2"], ["A"], overlap=5)
        self.assertEqual(blocks, {"A": ["r1", "r2"]})
        self.assertEqual(overlaps, [])


class PacketTests(unittest.TestCase):
    def test_step_rows_name_targets_and_keep_errors(self):
        steps = [{"action": "click('12')", "axtree": TREE, "url": "http://forum/t/1", "last_action_error": ""},
                 {"action": "click('99')", "axtree": TREE, "url": "http://forum", "last_action_error": "timeout"},
                 {"action": "send_msg_to_user('done')", "axtree": TREE}]
        rows = step_rows(steps)
        self.assertEqual(rows[0][2], "[12] button 'Post comment'")
        self.assertEqual(rows[1][2], "[99] (not in tree)")
        self.assertEqual(rows[1][4], "timeout")
        self.assertEqual(rows[2][2], "")

    def test_packet_has_goal_steps_and_escaped_cells(self):
        steps = [{"action": "fill('5', 'a|b')", "axtree": TREE, "url": "u", "reasoning": "type it"}]
        text = packet_markdown(3, "webarena/A/webarena.7", "id_test", "Find  the\nthread", steps)
        self.assertIn("# Packet 03", text)
        self.assertIn("> Find the thread", text)
        self.assertIn("a\\|b", text)
        self.assertIn("- **Step 0:** type it", text)

    def test_raw_file_finds_the_single_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "cleaned", "webarena", "AgentA", "AgentA_on_webarena")
            folder.mkdir(parents=True)
            (folder / "webarena.7.json").write_text(json.dumps({"steps": []}), encoding="utf-8")
            self.assertEqual(raw_file(tmp, "webarena/AgentA/webarena.7").name, "webarena.7.json")
            with self.assertRaises(FileNotFoundError):
                raw_file(tmp, "webarena/AgentA/webarena.8")


if __name__ == "__main__":
    unittest.main()
