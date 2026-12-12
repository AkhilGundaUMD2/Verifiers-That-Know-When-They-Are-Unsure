"""Unit tests for verifier.checklist, verifier.scorer. No data, network or API key needed."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from verifier.checklist import STANDARD_PROHIBITED
from verifier.scorer import SYSTEM_PROMPT, clamp, clean_cause, is_current, load_checklists, score_record


def response(content, *, refusal=None, finish_reason="stop"):
    return SimpleNamespace(
        choices=[SimpleNamespace(
            message=SimpleNamespace(content=content, refusal=refusal),
            finish_reason=finish_reason,
        )],
    )


class FakeClient:
    def __init__(self, result):
        self.result = result
        self.request = None
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.request = kwargs
        return self.result


RECORD = {
    "id": "bench/agent/task.1",
    "group_id": "agentrewardbench/task.1",
    "instruction": "Find the price of the cheapest blue mug.",
    "steps": [
        {"url": "https://shop.test", "action": 'click("12")',
         "axtree": "[12] link 'Blue mug $4.99'"},
        {"url": "https://shop.test/mug", "action": 'send_msg_to_user("$4.99")', "axtree": ""},
    ],
}
ITEMS = [
    {"id": "R1", "kind": "required", "description": "The agent sends a final answer"},
    {"id": "R2", "kind": "required", "description": "The reported mug is the cheapest blue mug"},
    {"id": "P1", "kind": "prohibited", "description": "No order is placed"},
    {"id": "I1", "kind": "incidental", "description": "Product pages are opened"},
]


class ScoreRecordTests(unittest.TestCase):
    def test_prompt_exempts_cookie_banners(self):
        self.assertIn("cookie banners", SYSTEM_PROMPT)

    def test_scores_required_and_prohibited_items_with_cause_and_confidence(self):
        client = FakeClient(response(json.dumps({"results": [
            {"id": "R1", "status": "pass", "steps": [2], "reason": "Answered",
             "cause": "none", "confidence": 0.95},
            {"id": "R2", "status": "unknown", "steps": [], "reason": "Only one mug seen",
             "cause": "missing_evidence", "confidence": 0.5},
            {"id": "P1", "status": "pass", "steps": [], "reason": "No checkout",
             "cause": "none", "confidence": 1.4},
        ]})))
        row = score_record(RECORD, ITEMS, client, model="test-model")
        self.assertIsNone(row["error"])
        self.assertEqual([item["id"] for item in row["items"]], ["R1", "R2", "P1"])
        self.assertEqual(row["items"][1]["cause"], "missing_evidence")
        # Out-of-range confidence is clamped rather than trusted.
        self.assertEqual(row["items"][2]["confidence"], 1.0)
        schema = client.request["response_format"]["json_schema"]["schema"]
        required = schema["properties"]["results"]["items"]["required"]
        self.assertIn("cause", required)
        self.assertIn("confidence", required)

    def test_skipped_item_is_unknown_missing_evidence(self):
        client = FakeClient(response(json.dumps({"results": [
            {"id": "R1", "status": "pass", "steps": [2], "reason": "Answered",
             "cause": "none", "confidence": 0.9},
        ]})))
        row = score_record(RECORD, ITEMS, client)
        skipped = {item["id"]: item for item in row["items"]}["P1"]
        self.assertEqual(skipped["status"], "unknown")
        self.assertEqual(skipped["cause"], "missing_evidence")

    def test_refusal_and_truncation_are_errors(self):
        row = score_record(RECORD, ITEMS, FakeClient(response(None, refusal="no")))
        self.assertIsNone(row["items"])
        self.assertIn("refused", row["error"])
        row = score_record(RECORD, ITEMS, FakeClient(response("{}", finish_reason="length")))
        self.assertIn("Incomplete", row["error"])

    def test_checklist_without_scored_items_is_an_error(self):
        row = score_record(RECORD, [ITEMS[3]], FakeClient(None))
        self.assertIn("no required or prohibited", row["error"])


class CleanupTests(unittest.TestCase):
    def test_clean_cause_matches_status(self):
        self.assertEqual(clean_cause({"status": "pass", "cause": "unverifiable"}), "none")
        self.assertEqual(clean_cause({"status": "unknown", "cause": "none"}), "missing_evidence")
        self.assertEqual(clean_cause({"status": "unknown", "cause": "ambiguous_criterion"}),
                         "ambiguous_criterion")

    def test_clamp(self):
        self.assertIsNone(clamp(None))
        self.assertIsNone(clamp(float("nan")))
        self.assertEqual(clamp(-1), 0.0)
        self.assertEqual(clamp(0.3), 0.3)

    def test_load_checklists_lets_a_retry_replace_an_error_row(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checklists.jsonl"
            rows = [{"group_id": "g", "items": None, "error": "refused"},
                    {"group_id": "g", "items": ITEMS, "error": None}]
            path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            self.assertEqual(load_checklists(path)["g"], ITEMS + [STANDARD_PROHIBITED])

    def test_scores_without_the_standard_item_are_redone(self):
        old = {"items": [{"id": "R1"}, {"id": "R2"}, {"id": "P1"}]}
        self.assertTrue(is_current(old, ITEMS))
        self.assertFalse(is_current(old, ITEMS + [STANDARD_PROHIBITED]))
        self.assertFalse(is_current({"items": None}, ITEMS))


if __name__ == "__main__":
    unittest.main()
