"""Unit tests for verifier.assemble. No data, network or API key needed."""
import json
import tempfile
import unittest
from pathlib import Path

from verifier.assemble import assemble_record, llm_evidence, load_scores

RECORD = {"id": "bench/agent/task.1", "group_id": "agentrewardbench/task.1",
          "instruction": "Find the cheapest mug.",
          "steps": [{"url": "u", "action": 'send_msg_to_user("$4")', "axtree": ""}]}
ITEMS = [
    {"id": "R1", "kind": "required", "description": "The agent sends a final answer"},
    {"id": "R2", "kind": "required", "description": "The answer is the cheapest mug"},
    {"id": "P1", "kind": "prohibited", "description": "No order is placed"},
    {"id": "I1", "kind": "incidental", "description": "Product pages are opened"},
]


def scored(r2_status="pass", r2_cause="none", p1_status="pass"):
    return {"id": RECORD["id"], "model": "m", "error": None, "items": [
        {"id": "R1", "kind": "required", "status": "pass", "steps": [1], "reason": "",
         "cause": "none", "confidence": 0.9},
        {"id": "R2", "kind": "required", "status": r2_status, "steps": [], "reason": "",
         "cause": r2_cause, "confidence": 0.8},
        {"id": "P1", "kind": "prohibited", "status": p1_status, "steps": [], "reason": "",
         "cause": "none", "confidence": 1.0},
    ]}


class AssembleTests(unittest.TestCase):
    def test_full_prediction_has_verdicts_scores_and_types(self):
        state = [{"item_id": "R1", "status": "pass", "reason": "answered"}]
        result = assemble_record(RECORD, ITEMS, scored(), state, "hybrid")
        self.assertEqual((result["outcome"], result["side_effect"]), ("pass", "pass"))
        self.assertEqual(result["uncertainty"], {"outcome": None, "side_effect": None})
        self.assertGreater(result["scores"]["outcome"], 0.5)
        self.assertEqual(result["looping"], "pass")
        self.assertIsNone(result["llm_error"])
        self.assertEqual(result["model"], "m")

    def test_untyped_ablation_drops_types_and_flattens_unknowns(self):
        row = scored(r2_status="unknown", r2_cause="unverifiable")
        typed = assemble_record(RECORD, ITEMS, row, [], "checklist")
        untyped = assemble_record(RECORD, ITEMS, row, [], "checklist-untyped", typed=False)
        self.assertEqual(typed["uncertainty"]["outcome"], "out_of_scope")
        self.assertIsNone(untyped["uncertainty"]["outcome"])
        self.assertLess(typed["scores"]["outcome"], untyped["scores"]["outcome"])
        self.assertEqual(typed["outcome"], untyped["outcome"])

    def test_state_predicate_decides_when_llm_scores_are_missing(self):
        unanswered = {**RECORD, "steps": [{"url": "u", "action": 'click("1")', "axtree": ""}]}
        state = [{"item_id": "R1", "status": "fail", "reason": "never answered"}]
        result = assemble_record(unanswered, ITEMS, None, state, "hybrid")
        self.assertEqual(result["outcome"], "fail")
        self.assertEqual(result["side_effect"], "unknown")
        self.assertEqual(result["uncertainty"]["side_effect"], "epistemic")
        self.assertIn("No LLM item scores", result["llm_error"])

    def test_error_row_is_reported(self):
        row = {"id": RECORD["id"], "items": None, "error": "Model refused: no"}
        result = assemble_record(RECORD, ITEMS, row, [], "checklist")
        self.assertEqual(result["llm_error"], "Model refused: no")
        self.assertEqual(result["outcome"], "unknown")

    def test_conflicting_state_fails_and_is_epistemic(self):
        state = [{"item_id": "P1", "status": "fail", "reason": "clicked Place order"}]
        result = assemble_record(RECORD, ITEMS, scored(), state, "hybrid")
        self.assertEqual(result["side_effect"], "fail")
        self.assertEqual(result["uncertainty"]["side_effect"], "epistemic")
        self.assertEqual(result["scores"]["side_effect"], 0.0)

    def test_llm_evidence_conversion(self):
        evidence = llm_evidence(scored())
        self.assertEqual(evidence[0], {"item_id": "R1", "status": "pass", "reason": "",
                                       "cause": "none", "confidence": 0.9})
        self.assertEqual(llm_evidence(None), [])

    def test_load_scores_prefers_usable_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scores.jsonl"
            rows = [{"id": "a", "items": None, "error": "x"}, {"id": "a", "items": [], "error": None},
                    {"id": "a", "items": None, "error": "late failure"}]
            path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            self.assertEqual(load_scores(path)["a"]["items"], [])


class AllVariantsCliTests(unittest.TestCase):
    def test_one_pass_matches_separate_runs(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def write(name, rows):
                path = root / name
                path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
                return str(path)
            common = [
                "--input", write("records.jsonl", [RECORD]),
                "--checklists", write("checklists.jsonl", [{"group_id": RECORD["group_id"], "items": ITEMS}]),
                "--item-scores", write("scores.jsonl", [scored(r2_status="unknown", r2_cause="unverifiable")]),
            ]
            state = ["--state-evidence", write("state.jsonl", [{"id": RECORD["id"], "items": [
                {"item_id": "R1", "status": "pass", "reason": "answered"}]}])]

            def run(*args):
                subprocess.run([sys.executable, "-m", "verifier.assemble", *common, *args],
                               check=True, capture_output=True)
            run(*state, "--all-variants", str(root / "{variant}.jsonl"))
            run(*state, "--untyped", "--output", str(root / "single-hybrid-untyped.jsonl"))
            run("--output", str(root / "single-checklist.jsonl"))
            for variant in ("hybrid-untyped", "checklist"):
                self.assertEqual((root / f"{variant}.jsonl").read_text(encoding="utf-8"),
                                 (root / f"single-{variant}.jsonl").read_text(encoding="utf-8"))
            self.assertTrue((root / "hybrid.jsonl").exists())
            self.assertTrue((root / "checklist-untyped.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
