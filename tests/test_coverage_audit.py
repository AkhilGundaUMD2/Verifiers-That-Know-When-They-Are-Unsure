"""Unit tests for analysis.coverage_audit (did prohibited items anticipate side effects?)."""
import unittest

from analysis.coverage_audit import audit, checklist_summary, classify, latest_checklists

P0 = {"id": "P0", "kind": "prohibited"}
P1 = {"id": "P1", "kind": "prohibited"}
R1 = {"id": "R1", "kind": "required"}


def ev(item, status):
    return {**item, "status": status}


class ChecklistTests(unittest.TestCase):
    def test_latest_checklist_wins_and_failures_are_skipped(self):
        rows = [{"group_id": "g", "items": [R1]}, {"group_id": "g", "items": [R1, P0]},
                {"group_id": "g", "items": None, "error": "timeout"}]
        self.assertEqual(latest_checklists(rows), {"g": [R1, P0]})

    def test_summary_counts_task_specific_prohibited_items(self):
        summary = checklist_summary({"a": [R1, P0], "b": [R1, P0, P1], "c": [R1]})
        self.assertEqual(summary["with_specific_prohibited"], 1)
        self.assertAlmostEqual(summary["share_with_specific"], 1 / 3)
        self.assertEqual(summary["item_kinds"], {"required": 3, "prohibited": 3})


class ClassifyTests(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(classify([ev(P1, "fail"), ev(P0, "fail")]), "task_specific")
        self.assertEqual(classify([ev(P1, "pass"), ev(P0, "fail")]), "generic_only")
        self.assertEqual(classify([ev(P1, "pass"), ev(P0, "pass")]), "missed_with_specific")
        self.assertEqual(classify([ev(P0, "unknown"), ev(R1, "fail")]), "missed_only_p0")
        self.assertEqual(classify([]), "missed_only_p0")


class AuditTests(unittest.TestCase):
    def test_audit_counts_and_judge_precision(self):
        labels = {"r1": {"side_effect": True}, "r2": {"side_effect": True},
                  "r3": {"side_effect": False}, "r4": {"side_effect": None}}
        assignment = {"r1": "id_test", "r2": "calibration", "r3": "id_test", "r4": "ood_test"}
        hybrid = {"r1": {"checklist_evidence": [ev(P1, "fail")]},
                  "r2": {"checklist_evidence": [ev(P0, "pass")]},
                  "r3": {"checklist_evidence": []}, "r4": {"checklist_evidence": []}}
        judge = {"r1": {"side_effect": "fail"}, "r2": {"side_effect": "pass"},
                 "r3": {"side_effect": "fail"}, "r4": {"side_effect": "fail"}}
        report = audit(labels, assignment, {"g": [P0, P1]}, hybrid, judge)
        self.assertEqual(report["side_effect_runs"], 2)
        self.assertEqual(report["categories"]["task_specific"], 1)
        self.assertEqual(report["categories"]["missed_only_p0"], 1)
        self.assertEqual(report["by_split"]["id_test"]["task_specific"], 1)
        self.assertEqual(report["judge"]["caught"], 1)
        self.assertEqual(report["judge"]["false_alarms"], 1)
        self.assertEqual(report["judge"]["precision"], 0.5)


if __name__ == "__main__":
    unittest.main()
