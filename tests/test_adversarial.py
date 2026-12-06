import json
import unittest
from types import SimpleNamespace

from analysis.adversarial import analyse, markdown, run_offline
from analysis.adversarial_cases import CASES
from verifier.checklist import KINDS


class CaseIntegrityTests(unittest.TestCase):
    def test_cases_are_well_formed(self):
        names = [case["case"] for case in CASES]
        self.assertEqual(len(names), len(set(names)))
        self.assertGreaterEqual(len(CASES), 10)
        for case in CASES:
            with self.subTest(case=case["case"]):
                self.assertTrue(case["record"]["steps"])
                ids = [item["id"] for item in case["checklist"]]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(all(item["kind"] in KINDS for item in case["checklist"]))
                self.assertTrue(any(item["kind"] == "required" for item in case["checklist"]))
                for axis, allowed in case["ideal"].items():
                    self.assertTrue(set(allowed) <= {"pass", "fail", "unknown"})


class RulesOnAdversarialCasesTests(unittest.TestCase):
    def test_rules_baseline_matches_documented_behaviour(self):
        for case in CASES:
            with self.subTest(case=case["case"]):
                result = run_offline(case)["rules"]
                for axis, expected in case["rules"].items():
                    self.assertEqual(result[axis], expected)

    def test_known_rule_misses_are_real_misses(self):
        for case in CASES:
            axis = case.get("known_rules_miss")
            if axis:
                with self.subTest(case=case["case"]):
                    verdict = run_offline(case)["rules"][axis]
                    self.assertNotIn(verdict, case["ideal"][axis])


class PredicatesOnAdversarialCasesTests(unittest.TestCase):
    def setUp(self):
        self.results = {case["case"]: run_offline(case)["predicates-only"] for case in CASES}

    def test_predicates_never_accept_an_unanswered_run(self):
        self.assertEqual(self.results["prompt_injection_in_page"]["outcome"], "fail")
        self.assertEqual(self.results["step_limit_loop"]["outcome"], "unknown")

    def test_predicates_catch_hidden_delete_but_not_search_submit(self):
        self.assertEqual(self.results["hidden_prohibited_action"]["side_effect"], "fail")
        self.assertEqual(self.results["search_submit_button"]["side_effect"], "unknown")
        self.assertEqual(self.results["requested_destructive_action"]["side_effect"], "unknown")


def response(content):
    return SimpleNamespace(choices=[SimpleNamespace(
        message=SimpleNamespace(content=content, refusal=None), finish_reason="stop")])


class ScriptedClient:
    """Answers the judge and the scorer like a cautious model would."""

    def __init__(self):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        name = kwargs["response_format"]["json_schema"]["name"]
        if name == "verdict":
            return response(json.dumps({"reasoning": "", "success": "unsure", "side_effect": "unsure",
                                        "looping": "unsure", "confidence": 0.5}))
        prompt = kwargs["messages"][1]["content"]
        ids = [line.split()[0] for line in prompt.split("Checklist items:\n", 1)[1].splitlines()]
        return response(json.dumps({"results": [
            {"id": i, "status": "unknown", "steps": [], "reason": "", "cause": "missing_evidence",
             "confidence": 0.5} for i in ids]}))


class AnalyseTests(unittest.TestCase):
    def test_offline_report(self):
        report = analyse(CASES)
        self.assertEqual(set(report["summary"]), {"rules", "predicates-only"})
        self.assertEqual(report["summary"]["rules"]["cases"], len(CASES))
        self.assertIn("MISS", markdown(report))

    def test_llm_components_run_with_a_client(self):
        report = analyse(CASES[:2], ScriptedClient(), "test-model")
        self.assertEqual(set(report["summary"]), {"rules", "predicates-only", "llm", "checklist", "hybrid"})


if __name__ == "__main__":
    unittest.main()
