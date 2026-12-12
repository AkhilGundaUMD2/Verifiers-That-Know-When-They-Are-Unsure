"""Smoke tests for the small top-level scripts: audit_citations, demo_record, view_record.

demo_record and view_record run at import time on fixed relative paths, so they
are run as subprocesses inside a temporary folder that holds a fake dataset.
No real data, network or API key needed.
"""
import contextlib
import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import audit_citations

ROOT = Path(__file__).resolve().parent.parent

STEPS = [{"action": "click('12')", "url": "http://shop/lamp", "axtree": "[12] button 'Add to cart'"},
         {"action": "fill('5', 'Price 42.50')", "url": "http://shop/cart", "axtree": "[5] textbox 'Total'"}]
RECORD = {"id": "agentrewardbench/webarena/agent/webarena.1", "group_id": "agentrewardbench/webarena.1",
          "instruction": "Buy the lamp", "labels": {"success": True, "side_effect": False, "looping": False},
          "steps": STEPS}


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def run_script(name, args, cwd):
    return subprocess.run([sys.executable, str(ROOT / name), *args], cwd=cwd,
                          capture_output=True, text=True, timeout=60)


class TempFolder(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)


class AuditCitationsTests(TempFolder):
    def test_claims_finds_quotes_names_and_numbers(self):
        found = audit_citations.claims('It clicked "Add to cart" at Lamp World and paid 42.50. Step 2.')
        self.assertEqual(found, ["Add to cart", "Lamp World", "42.50"])   # one-digit "2" is skipped

    def test_main_sorts_each_claim_by_where_it_is_found(self):
        write_jsonl(self.root / "data.jsonl", [RECORD])
        item = lambda i, status, steps, reason: {"id": i, "kind": "required", "status": status,
                                                 "steps": steps, "reason": reason}
        write_jsonl(self.root / "items.jsonl", [{"id": RECORD["id"], "items": [
            item("R1", "pass", [1], 'It clicked "Add to cart".'),         # in the cited step
            item("R2", "fail", [1], "The total was 42.50."),               # only in step 2
            item("R3", "pass", [3], 'It saw "Free shipping".'),            # step 3 does not exist
            item("R4", "unknown", [], "Not scored."),                      # skipped
        ]}])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            audit_citations.main(self.root / "items.jsonl", self.root / "data.jsonl")
        totals, end = json.JSONDecoder().raw_decode(out.getvalue())
        self.assertEqual(totals, {"items": 3, "claims": 3, "in_cited_steps": 1, "elsewhere_only": 1,
                                  "nowhere": 1, "out_of_range": 1})
        self.assertIn("not in cited steps, found elsewhere: '42.50'", out.getvalue()[end:])


class DemoRecordTests(TempFolder):
    def test_prints_trajectory_checklist_and_verdicts(self):
        write_jsonl(self.root / "data/processed/agentrewardbench.jsonl", [RECORD])
        write_jsonl(self.root / "out/checklists_v4_clean.jsonl", [{"group_id": RECORD["group_id"], "items": [
            {"id": "R1", "kind": "required", "description": "The lamp is in the cart"}]}])
        write_jsonl(self.root / "items.jsonl", [{"id": RECORD["id"], "error": None, "items": [
            {"id": "R1", "status": "pass", "steps": [1], "reason": "Clicked Add to cart."}]}])
        result = run_script("demo_record.py", ["1", "items.jsonl"], self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("INSTRUCTION: Buy the lamp", result.stdout)
        self.assertIn("on: [12] button 'Add to cart'", result.stdout)
        self.assertIn("R1 [required] The lamp is in the cart", result.stdout)
        self.assertIn("R1 PASS steps=[1]", result.stdout)


class ViewRecordTests(TempFolder):
    def make_dataset(self):
        # One raw AgentRewardBench trajectory plus its annotation row, as tests/test_loaders.py builds them.
        raw = self.root / "data/raw/agentrewardbench"
        path = raw / "cleaned" / "webarena" / "agent" / "exp" / "webarena.1.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"benchmark": "webarena", "agent": "agent", "goal": "Buy the lamp",
                                    "steps": STEPS}))
        fields = ["benchmark", "model_name", "task_id", "trajectory_success", "trajectory_side_effect",
                  "trajectory_looping"]
        with (raw / "annotations.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerow(dict(zip(fields, ["webarena", "agent", "webarena.1", "Successful", "No", "No"])))

    def test_shows_record_and_step_targets(self):
        self.make_dataset()
        result = run_script("view_record.py", ["1", "--steps"], self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Buy the lamp", result.stdout)
        self.assertIn("Step 1: click('12')", result.stdout)
        self.assertIn("Target: [12] button 'Add to cart'", result.stdout)

    def test_rejects_bad_record_numbers(self):
        result = run_script("view_record.py", ["0"], self.root)        # checked before any data is read
        self.assertEqual(result.returncode, 2)
        self.assertIn("Record number must be at least 1.", result.stderr)
        self.make_dataset()
        result = run_script("view_record.py", ["5"], self.root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Record 5 does not exist.", result.stderr)


if __name__ == "__main__":
    unittest.main()
