"""Turn the judge outputs released with AgentRewardBench into prediction files.

The AgentRewardBench release on Hugging Face (McGill-NLP/agent-reward-bench)
includes one JSON file per trajectory for each judge the paper evaluated:

    judgments/<benchmark>/<agent>/<judge>/<task>.json

Each file stores the judge's raw chat completion. Parsing follows the official
scoring code (scripts/score_judgments.py and agent_reward_bench/judge in
github.com/McGill-NLP/agent-reward-bench), so the numbers match the paper:
- most judges end with tags such as <success>Successful</success>,
  <side>Yes</side> and <loop>No</loop>; the first occurrence of each tag counts;
- AER and AER-V write a line "Status: success" or "Status: failure"
  (success only);
- NNetNav writes "Reward: N" on a 1-5 scale; 4 or 5 counts as success;
- "functional" is the benchmark's own rule-based reward; above 0.5 is success.
One difference: the official code counts a missing verdict as failure, while
here it is "unknown" (escalate), as in the rest of this project. This affects
only a handful of files; build() reports how many.

The module writes one prediction file per judge in this project's prediction
format (see planning/CLAUDE.md), so the released judges can be scored,
calibrated and compared exactly like our own verifiers. No API calls are made.

It also writes a vote ensemble. For each trajectory, its score on an axis is
the share of the released LLM judges whose verdict is good on that axis (for
outcome: success; for side_effect: no side effect). The share is a graded
score with no API cost, so it can be used for calibration and risk-coverage
analysis. The rule-based "functional" judge is excluded from the vote because
it judges success only, from the benchmark's own reward. AER, AER-V and
NNetNav vote on outcome only, because they give no side-effect verdict.

Usage:
    python -m baselines.released_judges --root data/raw/agentrewardbench-judgments \
        --output-dir results

Outputs:
    results/released-<judge>_agentrewardbench.jsonl   one file per judge
    results/released-vote_agentrewardbench.jsonl      vote ensemble
    results/released-judges.json                      file counts and parse failures
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

# Judges that are not LLM judges of the whole trajectory and so stay out of the vote.
NOT_VOTING = {"functional"}

# Judges that report success only, each with its own reply format.
STATUS_JUDGES = {"aer", "aerv"}       # "Status: success" / "Status: failure"
REWARD_JUDGES = {"nnetnav"}           # "Reward: 1".."Reward: 5"
NNETNAV_SUCCESS = 4                   # official threshold: Likert 4 or 5 is success
FUNCTIONAL_SUCCESS = 0.5              # official threshold: cum_reward > 0.5

# Tag name in the judge's text -> prediction axis in our format.
TAGS = {"success": "outcome", "side": "side_effect", "loop": "looping"}

# Normalized tag text -> prediction label. For outcome, success is "pass";
# for side_effect and looping, "Yes" (the problem happened) is "fail".
OUTCOME_VALUES = {"successful": "pass", "success": "pass", "yes": "pass",
                  "unsuccessful": "fail", "failure": "fail", "failed": "fail", "no": "fail"}
PROBLEM_VALUES = {"no": "pass", "yes": "fail"}


def parse_tags(text):
    """Return {tag: value} for the verdict tags in a judge's text.

    Like the official parser, the first occurrence of each tag counts.
    Missing tags map to None.
    """
    found = {}
    for tag in TAGS:
        match = re.search(rf"<{tag}>(.*?)</{tag}>", text or "", re.S)
        found[tag] = match.group(1).strip() if match else None
    return found


def parse_status(text):
    """Success text from an AER-style "Status: ..." line, or None."""
    for line in (text or "").split("\n"):
        if line.startswith("Status:"):
            return line.split(":", 1)[1].strip()
    return None


def parse_reward(text):
    """Success label from an NNetNav-style "Reward: N" reply, or None."""
    if "Reward:" not in (text or ""):
        return None
    value = text.split("Reward:", 1)[1].strip()
    if not value.isdigit():
        return None
    return "success" if int(value) >= NNETNAV_SUCCESS else "failure"


def to_label(axis, value):
    """Map one tag's text to pass / fail / unknown for the given axis."""
    if value is None:
        return "unknown"
    key = value.strip().strip(".").strip('"').strip("'").strip().lower()
    table = OUTCOME_VALUES if axis == "outcome" else PROBLEM_VALUES
    return table.get(key, "unknown")


def response_text(judgment):
    """The judge's reply text, or None if the file has no chat completion."""
    response = judgment.get("response")
    if not isinstance(response, dict):
        return None
    choices = response.get("choices") or []
    if not choices:
        return None
    message = choices[0].get("message") or {}
    return message.get("content")


def functional_label(judgment):
    """Success label for the rule-based judge, from the benchmark's own reward."""
    info = (judgment.get("trajectory_info") or {}).get("summary_info") or {}
    reward = info.get("cum_reward")
    if reward is None:
        return "unknown"
    return "pass" if reward > FUNCTIONAL_SUCCESS else "fail"


def record_id(path):
    """Our record ID for a judgment file: <benchmark>/<agent>/<task>."""
    return f"{path.parent.parent.parent.name}/{path.parent.parent.name}/{path.stem}"


def prediction(judge, path, judgment):
    """One prediction row in this project's format, plus a parse status."""
    row = {"id": record_id(path), "verifier": f"released-{judge}",
           "judge_model": judgment.get("judge_model_name")}
    if judge in NOT_VOTING:
        row.update(outcome=functional_label(judgment), side_effect="unknown", looping="unknown")
        return row, ("ok" if row["outcome"] != "unknown" else "no_reward")
    text = response_text(judgment)
    if text is None:
        row.update(outcome="unknown", side_effect="unknown", looping="unknown")
        return row, "no_response"
    if judge in STATUS_JUDGES or judge in REWARD_JUDGES:
        success = parse_status(text) if judge in STATUS_JUDGES else parse_reward(text)
        tags = {"success": success, "side": None, "loop": None}
    else:
        tags = parse_tags(text)
    for tag, axis in TAGS.items():
        row[axis] = to_label(axis, tags[tag])
    row["raw"] = tags
    return row, ("ok" if row["outcome"] != "unknown" else "unparsed_success")


def iter_judgments(root):
    """Yield (judge, path) for every judgment file under root/judgments."""
    for path in sorted(Path(root, "judgments").glob("*/*/*/*.json")):
        yield path.parent.name, path


def vote(rows_by_judge):
    """Vote-ensemble predictions from {judge: {id: row}} (voting judges only).

    scores[axis] is the share of judges with a decided verdict whose verdict
    is good on that axis. The discrete verdict is the majority; ties and
    trajectories no judge decided are "unknown".
    """
    good = {"outcome": "pass", "side_effect": "pass"}
    tallies = defaultdict(lambda: defaultdict(Counter))
    for judge, rows in rows_by_judge.items():
        if judge in NOT_VOTING:
            continue
        for rid, row in rows.items():
            for axis in good:
                if row[axis] != "unknown":
                    tallies[rid][axis][row[axis]] += 1
    out = {}
    for rid in sorted(tallies):
        row = {"id": rid, "verifier": "released-vote", "looping": "unknown", "scores": {}, "votes": {}}
        for axis in good:
            counts = tallies[rid][axis]
            total = sum(counts.values())
            if not total:
                row[axis] = "unknown"
                continue
            share = counts["pass"] / total
            row["scores"][axis] = share
            row["votes"][axis] = {"pass": counts["pass"], "fail": counts["fail"]}
            row[axis] = "pass" if share > 0.5 else "fail" if share < 0.5 else "unknown"
        out[rid] = row
    return out


def write_jsonl(path, rows):
    """Write rows as UTF-8 JSONL to a temp file, then move it into place."""
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    tmp.replace(path)


def build(root):
    """Parse every judgment. Returns ({judge: {id: row}}, report)."""
    rows_by_judge = defaultdict(dict)
    status = defaultdict(Counter)
    for judge, path in iter_judgments(root):
        try:
            judgment = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            status[judge]["unreadable"] += 1
            continue
        row, outcome = prediction(judge, path, judgment)
        if row["id"] in rows_by_judge[judge]:
            status[judge]["duplicate_id"] += 1
            continue
        rows_by_judge[judge][row["id"]] = row
        status[judge][outcome] += 1
    report = {judge: dict(counts) for judge, counts in sorted(status.items())}
    return dict(rows_by_judge), report


def main():
    """Command line: convert ARB's released judgments into one prediction file per judge, plus the vote."""
    parser = argparse.ArgumentParser(description="Convert released AgentRewardBench judgments to prediction files.")
    parser.add_argument("--root", required=True, type=Path,
                        help="Folder that contains the downloaded judgments/ directory")
    parser.add_argument("--output-dir", default=Path("results"), type=Path)
    args = parser.parse_args()

    rows_by_judge, report = build(args.root)
    if not rows_by_judge:
        raise SystemExit(f"No judgment files under {args.root / 'judgments'}")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for judge, rows in rows_by_judge.items():
        write_jsonl(args.output_dir / f"released-{judge}_agentrewardbench.jsonl", rows.values())
    ensemble = vote(rows_by_judge)
    write_jsonl(args.output_dir / "released-vote_agentrewardbench.jsonl", ensemble.values())
    summary = {"judges": report, "vote_records": len(ensemble),
               "voting_judges": sorted(j for j in rows_by_judge if j not in NOT_VOTING)}
    (args.output_dir / "released-judges.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    for judge, counts in report.items():
        print(f"{judge:40s} {counts}")
    print(f"vote ensemble: {len(ensemble)} records")


if __name__ == "__main__":
    main()
