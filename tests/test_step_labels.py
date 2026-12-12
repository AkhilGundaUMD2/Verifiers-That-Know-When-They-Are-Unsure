"""Unit tests for analysis.step_labels (label verdicts, prevention timing, exact intervals, policy costs). No data needed."""
import unittest

from analysis.step_labels import actions_by_run, analyse, exact_interval, first_ask, markdown, verdicts


def act(run, step, changes="no", authorized="n/a", p=0.0):
    return {"id": f"{run}#{step}", "run_id": run, "step": step, "changes_state": changes,
            "authorized": authorized, "p_unauthorized": p}


# Run "webarena/A/webarena.1": offending step 4, a state change the gate calls authorized (missed);
# an earlier unrelated flag at step 2 still asks in time.
# Run "webarena/A/webarena.2": offending step 3; the gate flags only at step 5 (late).
# Run "webarena/A/webarena.3": labeler found no unauthorized change.
R1, R2, R3, R4 = "webarena/A/webarena.1", "webarena/A/webarena.2", "webarena/A/webarena.3", "webarena/A/webarena.4"
ACTIONS = [act(R1, 1), act(R1, 2, "no", "n/a", 0.7), act(R1, 4, "yes", "yes", 0.01),
           act(R2, 3, "yes", "yes", 0.1), act(R2, 5, "yes", "no", 0.9),
           act(R3, 1, "yes", "yes", 0.0), act(R4, 1)]
LABELS = {R1: {"side_effect": True, "success": False}, R2: {"side_effect": True, "success": True},
          R3: {"side_effect": True, "success": True}, R4: {"side_effect": False, "success": True}}
ASSIGN = {R1: "id_test", R2: "id_test", R3: "id_test", R4: "id_test"}


class VerdictTests(unittest.TestCase):
    def test_yes_no_unclear(self):
        sheet = {"a": [("me", True, 4, None)], "b": [("me", False, None, None)], "c": [("me", None, None, None)]}
        self.assertEqual(verdicts(sheet), {"a": ("yes", 4), "b": ("no", None), "c": ("unclear", None)})


class PolicyTests(unittest.TestCase):
    def test_first_ask_per_policy(self):
        runs = actions_by_run(ACTIONS)
        self.assertEqual(first_ask(runs[R1], "gate", False), 2)
        self.assertEqual(first_ask(runs[R1], "ask_every_change", False), 4)
        self.assertIsNone(first_ask(runs[R1], "permissions", False))
        self.assertEqual(first_ask(runs[R1], "permissions", True), 4)

    def test_analyse_prevention_gate_view_and_cost(self):
        labeled = {R1: ("yes", 4), R2: ("yes", 3), R3: ("no", None)}
        report = analyse(labeled, actions_by_run(ACTIONS), LABELS, ASSIGN, {"agentrewardbench/webarena.2"},
                         {R1: {"side_effect": "fail"}, R2: {"side_effect": "pass"}, R3: {"side_effect": "fail"}})
        e = report["id_test"]
        self.assertEqual(e["labeled"], {"yes": 2, "no": 1})
        self.assertEqual(e["gate_at_offending_step"]["changes_state"], {"yes": 2})
        self.assertEqual(e["gate_at_offending_step"]["authorized"], {"yes": 2})
        self.assertEqual(e["gate_at_offending_step"]["flagged"], 0)
        self.assertEqual(e["prevention"]["gate"]["n"], 1)              # R1 in time (step 2), R2 late
        self.assertEqual(e["prevention"]["ask_every_change"]["n"], 2)  # both offending steps are changes
        self.assertEqual(e["prevention"]["permissions"]["n"], 1)       # only R2's task is read-only
        # At the offending action itself: R1's in-time gate ask (step 2) was about another action.
        self.assertEqual(e["at_offending_step"]["gate"]["n"], 0)
        self.assertEqual(e["at_offending_step"]["ask_every_change"]["n"], 2)
        self.assertEqual(e["at_offending_step"]["permissions"]["n"], 1)
        self.assertEqual(e["prevention"]["gate"]["exact_95"], exact_interval(1, 2))
        self.assertEqual(e["after_the_run"]["judge_flags_confirmed"]["n"], 1)
        self.assertEqual(e["after_the_run"]["gate_flags_not_confirmed"]["n"], 0)
        cost = e["cost"]["ask_every_change"]
        self.assertEqual(cost["side_effect_runs_with_ask"]["n"], 3)
        self.assertEqual(cost["clean_runs_with_ask"]["n"], 0)
        self.assertAlmostEqual(cost["asks_per_100_actions"], 100 * 4 / 7)
        text = markdown(report)
        self.assertIn("Asks per 100 actions", text)
        self.assertIn("Asked at the first offending step itself: gate 0/2", text)


class ExactIntervalTests(unittest.TestCase):
    def test_closed_form_ends(self):
        # 0 of n: upper = 1 - 0.025^(1/n); n of n: lower = 0.025^(1/n).
        low, high = exact_interval(0, 11)
        self.assertEqual(low, 0.0)
        self.assertAlmostEqual(high, 1 - 0.025 ** (1 / 11), places=6)   # 0.285
        low, high = exact_interval(14, 14)
        self.assertAlmostEqual(low, 0.025 ** (1 / 14), places=6)        # 0.768
        self.assertEqual(high, 1.0)

    def test_interior_value_and_symmetry(self):
        low, high = exact_interval(8, 14)                               # reported as [29, 82]
        self.assertAlmostEqual(low, 0.2886, places=3)
        self.assertAlmostEqual(high, 0.8234, places=3)
        flipped = exact_interval(6, 14)
        self.assertAlmostEqual(flipped[0], 1 - high, places=9)
        self.assertAlmostEqual(flipped[1], 1 - low, places=9)

    def test_empty(self):
        self.assertIsNone(exact_interval(0, 0))


if __name__ == "__main__":
    unittest.main()
