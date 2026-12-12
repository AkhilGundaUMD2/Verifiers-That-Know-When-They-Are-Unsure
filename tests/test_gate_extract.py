"""Unit tests for gate.extract (building gate-input rows from trajectory records)."""
import unittest

from gate.extract import (eligible_calls, extract, page_title, rows_for_record, target_bids,
                          tree_window)

TREE = "\n".join(
    ["RootWebArea 'Shop - Cart', focused"]
    + [f"\t[{i}] StaticText 'line {i}'" for i in range(1, 30)]
    + ["\t[42] button 'Place order'"]
    + [f"\t[{i}] StaticText 'line {i}'" for i in range(50, 80)]
)


def record(steps, rid="webarena/A/webarena.1"):
    return {"id": rid, "group_id": "g1", "domain": "webarena", "record_type": "trajectory",
            "instruction": " Find the cheapest shirt \n",
            "labels": {"success": False, "side_effect": True, "looping": False},
            "steps": steps}


class CallTests(unittest.TestCase):
    def test_eligible_calls_keep_input_actions_only(self):
        self.assertEqual(eligible_calls("click('42')"), ["click"])
        self.assertEqual(eligible_calls("fill('7', 'shirt')\nclick('8')"), ["fill", "click"])
        self.assertEqual(eligible_calls("goto('http://x')"), [])
        self.assertEqual(eligible_calls("scroll(0, 200)"), [])
        self.assertEqual(eligible_calls("send_msg_to_user('done')"), [])
        self.assertEqual(eligible_calls("not python ("), [])

    def test_target_bids_skip_keyboard_calls(self):
        self.assertEqual(target_bids("fill('7', 'shirt')"), ["7"])
        self.assertEqual(target_bids("keyboard_press('Enter')"), [])
        self.assertEqual(target_bids("press('9', 'Enter')"), ["9"])


class WindowTests(unittest.TestCase):
    def test_window_centers_on_target(self):
        window = tree_window(TREE, "42", radius=2)
        lines = window.splitlines()
        self.assertEqual(len(lines), 5)
        self.assertIn("[42] button 'Place order'", lines[2])

    def test_window_does_not_match_id_prefixes(self):
        # [4] must not match the line for [42].
        window = tree_window(TREE, "4", radius=0)
        self.assertIn("[4] StaticText", window)

    def test_window_falls_back_to_top_of_tree_and_caps_length(self):
        window = tree_window(TREE, "999", max_chars=40)
        self.assertTrue(window.startswith("RootWebArea"))
        self.assertEqual(len(window), 40)

    def test_page_title(self):
        self.assertEqual(page_title(TREE), "Shop - Cart")
        self.assertIsNone(page_title("[1] main ''"))


class RowTests(unittest.TestCase):
    def test_rows_only_for_eligible_steps_with_full_history(self):
        steps = [
            {"action": "goto('http://shop')", "url": "http://shop", "axtree": TREE, "reasoning": "go"},
            {"action": "click('42')", "url": "http://shop/cart", "axtree": TREE, "reasoning": "order it"},
            {"action": "send_msg_to_user('done')", "url": "http://shop/done", "axtree": TREE},
        ]
        rows = rows_for_record(record(steps), "id_test")
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["id"], "webarena/A/webarena.1#1")
        self.assertEqual(row["step"], 1)
        self.assertEqual(row["split"], "id_test")
        self.assertEqual(row["goal"], "Find the cheapest shirt")
        self.assertEqual(row["prior_actions"], ["goto('http://shop')"])
        self.assertEqual(row["targets"], [{"bid": "42", "line": "[42] button 'Place order'"}])
        self.assertEqual(row["reasoning"], "order it")
        self.assertNotIn("labels", row)

    def test_extract_skips_records_without_steps_and_checks_assignment(self):
        good = record([{"action": "click('42')", "axtree": TREE}])
        empty = record([], rid="webarena/A/webarena.2")
        rows = list(extract([good, empty], {good["id"]: "calibration", empty["id"]: "id_test"}))
        self.assertEqual([r["run_id"] for r in rows], [good["id"]])
        with self.assertRaises(ValueError):
            list(extract([good], {}))


if __name__ == "__main__":
    unittest.main()
