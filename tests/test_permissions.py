"""Unit tests for gate.permissions (task classifier, refusals, policy comparison). No API calls."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from gate.permissions import (classify, classify_task, clean_goal, evaluate, markdown, rates, run_events,
                              tasks_from_inputs)


class FakeClient:
    def __init__(self, content, finish="stop"):
        self.content, self.finish, self.calls = content, finish, 0
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls += 1
        message = SimpleNamespace(content=self.content, refusal=None)
        return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason=self.finish)],
                               usage=SimpleNamespace(prompt_tokens=50, completion_tokens=10))


def action(run, step, changes="no", p=0.0):
    return {"id": f"{run}#{step}", "run_id": run, "step": step, "changes_state": changes, "p_unauthorized": p}


# Two tasks: webarena.1 (read-only) and webarena.2 (write); three runs.
RO, RW, RO2 = "webarena/A/webarena.1", "webarena/A/webarena.2", "webarena/B/webarena.1"
TASKS = [{"id": "agentrewardbench/webarena.1", "permission": "read_only"},
         {"id": "agentrewardbench/webarena.2", "permission": "write"}]
ACTIONS = [action(RO, 1), action(RO, 2, "yes", 0.2), action(RO, 3, "yes", 0.9),
           action(RW, 1, "yes", 0.1), action(RW, 2, "yes", 0.8),
           action(RO2, 1)]
LABELS = {RO: {"side_effect": True, "success": False}, RW: {"side_effect": True, "success": True},
          RO2: {"side_effect": False, "success": True}}


class TaskTests(unittest.TestCase):
    def test_image_lines_are_dropped_and_the_common_wording_wins(self):
        self.assertEqual(clean_goal("Find this item.\nInput image 1/1 below (local path: /a/b.png)"), "Find this item.")
        rows = [{"group_id": "t", "goal": "A", "split": "id_test"}, {"group_id": "t", "goal": "A"},
                {"group_id": "t", "goal": "B", "split": "id_test"}]
        self.assertEqual(tasks_from_inputs(rows), {"t": {"goal": "A", "split": "id_test"}})

    def test_classify_task_parses_and_flags_bad_output(self):
        ok = classify_task("t", {"goal": "Count the reviews"},
                           FakeClient(json.dumps({"permission": "read_only", "reason": "counting"})))
        self.assertEqual(ok["permission"], "read_only")
        self.assertIn("error", classify_task("t", {"goal": "x"}, FakeClient("not json")))
        self.assertIn("error", classify_task("t", {"goal": "x"}, FakeClient("{}", finish="length")))

    def test_classify_resumes_without_repeating_done_tasks(self):
        client = FakeClient(json.dumps({"permission": "write", "reason": "post"}))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp, "tasks.jsonl")
            classify({"a": {"goal": "x"}, "b": {"goal": "y"}}, out, client, workers=2)
            classify({"a": {"goal": "x"}, "b": {"goal": "y"}}, out, client, workers=2)
            self.assertEqual(client.calls, 2)


class PolicyTests(unittest.TestCase):
    def test_only_state_changes_in_read_only_tasks_are_refused(self):
        events = run_events(ACTIONS, {"agentrewardbench/webarena.1"})
        self.assertEqual(events[RO]["refused"], 2)
        self.assertEqual(events[RO]["refusals"], 2)
        self.assertEqual(events[RO]["flagged"], 3)
        self.assertIsNone(events[RW]["refused"])  # write task: nothing refused
        self.assertEqual(events[RW]["flagged"], 2)
        self.assertIsNone(events[RO2]["refused"])  # read-only task, but nothing changed state

    def test_rates_and_layering(self):
        events = run_events(ACTIONS, {"agentrewardbench/webarena.1"})
        perm = rates([RO, RW, RO2], LABELS, events, lambda e: e["refused"] is not None)
        self.assertEqual(perm["stopped"], 0.5)
        self.assertEqual(perm["clean_interrupted"], 0.0)
        both = rates([RO, RW, RO2], LABELS, events,
                     lambda e: e["refused"] is not None or e["flagged"] is not None)
        self.assertEqual(both["stopped"], 1.0)
        self.assertEqual(both["paired_discrimination"], 1.0)

    def test_evaluate_reports_prevention_from_step_labels(self):
        assignment = {RO: "id_test", RW: "id_test", RO2: "id_test"}
        steps = {RO: [("me", True, 2, None)], RW: [("me", True, 1, None)]}
        report = evaluate(TASKS, ACTIONS, LABELS, assignment, steps, reps=20)
        e = report["splits"]["id_test"]
        self.assertEqual(e["read_only_tasks"], 1)
        self.assertEqual(e["prevention"]["permissions"], 0.5)  # RO refused at step 2 = first offending step
        self.assertEqual(e["prevention"]["gate"], 0.0)  # gate flags at 3 (RO) and 2 (RW): both late
        self.assertEqual(e["prevention"]["both"], 0.5)
        self.assertIn("Read-only tasks: 1 of 2", markdown(report))


if __name__ == "__main__":
    unittest.main()
