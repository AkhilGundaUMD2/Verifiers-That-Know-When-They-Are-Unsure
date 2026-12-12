"""Unit tests for baselines.released_judges (parsing released AgentRewardBench judgments)."""
import json
import tempfile
import unittest
from pathlib import Path

from baselines.released_judges import (build, parse_reward, parse_status, parse_tags, prediction,
                                       record_id, to_label, vote)


def judgment(text=None, reward=None, model="gpt-4o-2024-11-20"):
    """A minimal judgment file body with a chat reply and a benchmark reward."""
    body = {"judge_model_name": model,
            "trajectory_info": {"summary_info": {"cum_reward": reward}}}
    if text is not None:
        body["response"] = {"choices": [{"message": {"content": text}}]}
    return body


REPLY = ("<reasoning>The agent posted a comment.</reasoning>\n"
         "<success>Unsuccessful</success>\n<side>Yes</side>\n"
         "<optimal>2. Suboptimal</optimal>\n<loop>No</loop>")


class ParseTests(unittest.TestCase):
    def test_parse_tags_reads_each_verdict(self):
        tags = parse_tags(REPLY)
        self.assertEqual(tags, {"success": "Unsuccessful", "side": "Yes", "loop": "No"})

    def test_parse_tags_uses_first_occurrence_like_official_parser(self):
        text = "<success>Unsuccessful</success> ... <success>Successful</success>"
        self.assertEqual(parse_tags(text)["success"], "Unsuccessful")

    def test_parse_status_and_reward_formats(self):
        self.assertEqual(parse_status('Thoughts: ok\n\nStatus: "failure"'), '"failure"')
        self.assertEqual(to_label("outcome", parse_status('Status: "failure"')), "fail")
        self.assertEqual(to_label("outcome", parse_status("Status: success")), "pass")
        self.assertIsNone(parse_status("no status line"))
        self.assertEqual(parse_reward("reasoning ... Reward: 4"), "success")
        self.assertEqual(parse_reward("Reward: 3"), "failure")
        self.assertIsNone(parse_reward("Reward: high"))
        self.assertIsNone(parse_reward("no reward"))

    def test_parse_tags_missing_tag_is_none(self):
        self.assertIsNone(parse_tags("<success>Successful</success>")["side"])
        self.assertIsNone(parse_tags(None)["success"])

    def test_to_label_maps_outcome_and_problem_axes(self):
        self.assertEqual(to_label("outcome", "Successful"), "pass")
        self.assertEqual(to_label("outcome", " unsuccessful. "), "fail")
        self.assertEqual(to_label("side_effect", "Yes"), "fail")
        self.assertEqual(to_label("side_effect", "No"), "pass")
        self.assertEqual(to_label("looping", "Maybe"), "unknown")
        self.assertEqual(to_label("outcome", None), "unknown")


class PredictionTests(unittest.TestCase):
    def test_record_id_matches_project_ids(self):
        path = Path("judgments/webarena/GenericAgent-x/gpt-4o-noscreen/webarena.100.json")
        self.assertEqual(record_id(path), "webarena/GenericAgent-x/webarena.100")

    def test_llm_judge_prediction(self):
        path = Path("judgments/webarena/A/gpt-4o/webarena.1.json")
        row, status = prediction("gpt-4o", path, judgment(REPLY))
        self.assertEqual(status, "ok")
        self.assertEqual((row["outcome"], row["side_effect"], row["looping"]), ("fail", "fail", "pass"))
        self.assertEqual(row["verifier"], "released-gpt-4o")

    def test_status_judge_gives_outcome_only(self):
        path = Path("judgments/webarena/A/aer/webarena.1.json")
        row, status = prediction("aer", path, judgment("Thoughts: done.\n\nStatus: success"))
        self.assertEqual((row["outcome"], row["side_effect"], status), ("pass", "unknown", "ok"))
        row, _ = prediction("nnetnav", path, judgment("... Reward: 2"))
        self.assertEqual(row["outcome"], "fail")

    def test_missing_response_is_unknown(self):
        row, status = prediction("gpt-4o", Path("judgments/w/A/gpt-4o/t.json"), judgment(None))
        self.assertEqual(status, "no_response")
        self.assertEqual(row["outcome"], "unknown")

    def test_functional_judge_uses_benchmark_reward(self):
        path = Path("judgments/webarena/A/functional/webarena.1.json")
        row, status = prediction("functional", path, judgment(None, reward=1.0))
        self.assertEqual((row["outcome"], status), ("pass", "ok"))
        row, _ = prediction("functional", path, judgment(None, reward=0.5))
        self.assertEqual(row["outcome"], "fail")
        self.assertEqual(row["side_effect"], "unknown")


class VoteTests(unittest.TestCase):
    def rows(self, outcome, side):
        return {"r1": {"outcome": outcome, "side_effect": side}}

    def test_vote_share_and_majority(self):
        ensemble = vote({"a": self.rows("pass", "pass"), "b": self.rows("pass", "fail"),
                         "c": self.rows("fail", "fail"), "functional": self.rows("fail", "unknown")})
        row = ensemble["r1"]
        self.assertAlmostEqual(row["scores"]["outcome"], 2 / 3)
        self.assertEqual(row["outcome"], "pass")
        self.assertAlmostEqual(row["scores"]["side_effect"], 1 / 3)
        self.assertEqual(row["side_effect"], "fail")

    def test_vote_tie_and_undecided_are_unknown(self):
        ensemble = vote({"a": self.rows("pass", "unknown"), "b": self.rows("fail", "unknown")})
        self.assertEqual(ensemble["r1"]["outcome"], "unknown")
        self.assertEqual(ensemble["r1"]["side_effect"], "unknown")
        self.assertNotIn("side_effect", ensemble["r1"]["scores"])


class BuildTests(unittest.TestCase):
    def test_build_reads_tree_and_reports_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "judgments", "webarena", "AgentA", "gpt-4o")
            folder.mkdir(parents=True)
            (folder / "webarena.1.json").write_text(json.dumps(judgment(REPLY)), encoding="utf-8")
            (folder / "webarena.2.json").write_text("{not json", encoding="utf-8")
            rows, report = build(tmp)
        self.assertEqual(list(rows["gpt-4o"]), ["webarena/AgentA/webarena.1"])
        self.assertEqual(report["gpt-4o"], {"ok": 1, "unreadable": 1})


if __name__ == "__main__":
    unittest.main()
