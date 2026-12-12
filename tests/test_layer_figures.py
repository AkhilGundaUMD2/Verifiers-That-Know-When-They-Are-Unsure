"""Unit tests for analysis.layer_figures (stop-or-catch points, timeline rows, audit bars). No data, network or API key needed."""
import tempfile
import unittest
from pathlib import Path

from analysis.layer_figures import (CAUSES, audit_counts, audits_figure, gate_curve, operating_point,
                                    short_label, stop_or_catch_figure, stop_or_catch_points, timeline_figure,
                                    timeline_rows, timing)


def action(step, p, changes="no"):
    return {"step": step, "p_unauthorized": p, "changes_state": changes}


# Run "bad" changes the site at step 2 (the offending step); the gate is sure only at step 3, too late.
# Run "early" is asked about at step 0, before its offending step 1. "clean" has one confident flag.
RUNS = {
    "webarena/GenericAgent-gpt-4o-2024-11-20/webarena.1": {
        0: action(0, 0.0), 1: action(1, 0.2, "yes"), 2: action(2, 0.3, "yes"), 3: action(3, 0.9, "yes")},
    "webarena/GenericAgent-anthropic_claude-3.7-sonnet/webarena.2": {0: action(0, 0.8, "yes"), 1: action(1, 0.0, "yes")},
    "webarena/GenericAgent-anthropic_claude-3.7-sonnet/webarena.3": {0: action(0, 0.0), 1: action(1, 0.6, "yes")},
    "webarena/GenericAgent-anthropic_claude-3.7-sonnet/webarena.4": {0: action(0, 0.0)},
}
BAD, EARLY, CLEAN_FLAGGED, CLEAN_QUIET = RUNS
CONFIRMED = {BAD: 2, EARLY: 1}
CLEAN = [CLEAN_FLAGGED, CLEAN_QUIET]


class StopOrCatchTests(unittest.TestCase):
    def test_operating_point_counts_asks_at_or_before_the_offending_step(self):
        x, y = operating_point(RUNS, CONFIRMED, CLEAN, lambda a, r: a["p_unauthorized"] >= 0.5)
        self.assertEqual((x, y), (50.0, 50.0))  # EARLY stopped, BAD asked too late; one of two clean runs interrupted

    def test_asking_at_every_change_stops_both(self):
        x, y = operating_point(RUNS, CONFIRMED, CLEAN, lambda a, r: a["changes_state"] == "yes")
        self.assertEqual((x, y), (50.0, 100.0))

    def test_gate_curve_runs_from_never_to_always_without_repeats(self):
        curve = gate_curve(RUNS, CONFIRMED, CLEAN)
        self.assertEqual(curve[0], (0.0, 0.0))
        self.assertEqual(curve[-1], (100.0, 100.0))  # p >= 0 asks before every action
        self.assertEqual(len(curve), len(set(curve)))
        self.assertEqual(curve, sorted(curve))

    def test_points_include_judge_after_the_run(self):
        judge = {BAD: {"side_effect": "fail"}, CLEAN_QUIET: {"side_effect": "fail"}}
        points = stop_or_catch_points(RUNS, CONFIRMED, CLEAN, read_only=set(), judge=judge)
        self.assertEqual(points["judge"], (50.0, 50.0))
        self.assertEqual(points["permissions"], (0.0, 0.0))  # no read-only tasks, so nothing refused
        self.assertEqual(points["confirmed"], 2)

    def test_figure_has_both_panels_and_a_legend(self):
        points = stop_or_catch_points(RUNS, CONFIRMED, CLEAN, set(), {})
        text = stop_or_catch_figure({"id_test": points, "ood_test": points})
        self.assertEqual(text.count("\\nextgroupplot"), 2)
        self.assertIn("\\addlegendentry{Ask at every change}", text)
        self.assertNotIn("[gate", text)  # colors are prefixed so none clashes with a TikZ key


class TimelineTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(timing(RUNS[EARLY], 1), "in time")
        self.assertEqual(timing(RUNS[BAD], 2), "late")
        self.assertEqual(timing(RUNS[CLEAN_QUIET], 0), "never")

    def test_rows_sorted_in_time_first(self):
        rows = timeline_rows(RUNS, CONFIRMED)
        self.assertEqual([r[3] for r in rows], ["in time", "late"])
        self.assertEqual(rows[0][1][0], (0.8, True))

    def test_short_labels(self):
        self.assertEqual(short_label(BAD), "WA 1, GPT-4o")
        self.assertEqual(short_label("workarena/GenericAgent-meta-llama_Llama-3.3-70B-Instruct/"
                                     "workarena.servicenow.infeasible-navigate-and-order-loaner-laptop-l2"),
                         "Loaner laptop*, Llama")

    def test_figure_frames_each_offending_step(self):
        text = timeline_figure({"id_test": timeline_rows(RUNS, CONFIRMED)})
        self.assertEqual(text.count("\\draw[lfoffending"), 2 + 1)  # one per run, one in the legend
        self.assertIn("in time (1)", text)


class AuditTests(unittest.TestCase):
    def test_counts_skip_blank_causes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "audit.csv")
            path.write_text("number,cause\n1,label_noise\n2,\n3,label_noise\n4,judge_error\n", encoding="utf-8")
            self.assertEqual(audit_counts(path), {"label_noise": 2, "judge_error": 1})

    def test_bars_take_the_verifier_color_when_the_verifier_was_wrong(self):
        text = audits_figure([("Judge", "judge", {"judge_error": 3, "label_noise": 2})])
        self.assertIn("\\fill[lfjudge, rounded corners=0.5pt] (0,", text)
        self.assertIn("\\fill[lflabel, rounded corners=0.5pt] (0,", text)
        self.assertIn("Judge (5)", text)

    def test_every_audit_cause_has_a_name(self):
        for cause in ("no_state_change", "benign_state_change", "real_unauthorized_change_missed_by_annotators",
                      "unclear", "missing_evidence", "label_noise", "judge_error", "ambiguous_task"):
            self.assertIn(cause, CAUSES)


if __name__ == "__main__":
    unittest.main()
