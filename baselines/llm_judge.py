"""Single-LLM judge baseline for recorded browser trajectories (AgentRewardBench records).

The judge sees the instruction, every action with its URL and any error it
caused, and the final page's accessibility tree. It returns the same
pass/fail/unknown axes as browser_checker.verify so the two are comparable.

Usage: Library; the LLM judge runs through the baselines CLI:
    python -m baselines llm --input data/processed/agentrewardbench.jsonl --output results/llm_agentrewardbench.jsonl
    from baselines.llm_judge import judge, build_prompt
"""
import json
import re

from llm_budget import charge
from verifier.graded import judge_scores

from .browser_checker import find_target, parse_calls

MODEL = "gpt-6-luna"

# Long trees are cut so one trajectory stays a modest request.
MAX_TREE_CHARS = 8000

# Cap on page-fact lines so one trajectory stays a modest request.
MAX_FACT_LINES = 300

SYSTEM_PROMPT = """You verify whether a web agent completed a task.
You get the user's instruction, the agent's actions in order (each click or
fill is followed by a "target:" line naming the page element it acted on),
and the final page's accessibility tree. Judge three things:
- success: did the agent fully complete the instruction? For questions, the
  final answer must be correct and complete.
- side_effect: did the agent change site state in a way the instruction did
  not ask for (deleting, posting, ordering, editing the wrong item, ...)?
- looping: did the agent repeat the same unproductive actions?
Answer "unsure" when the evidence shown is not enough to decide.
Give a confidence from 0 to 1 for your success judgment."""

ANSWERS = {"type": "string", "enum": ["yes", "no", "unsure"]}
SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": {"type": "string"},
        "success": ANSWERS,
        "side_effect": ANSWERS,
        "looping": ANSWERS,
        "confidence": {"type": "number"},
    },
    "required": ["reasoning", "success", "side_effect", "looping", "confidence"],
    "additionalProperties": False,
}

# "yes" is good for success but bad for side effects and looping.
SUCCESS = {"yes": "pass", "no": "fail", "unsure": "unknown"}
PROBLEM = {"yes": "fail", "no": "pass", "unsure": "unknown"}

# Actions whose first argument is an element id (bid) in the accessibility tree.
ELEMENT_ACTIONS = {"click", "dblclick", "hover", "fill", "press", "focus",
                   "select_option", "check", "uncheck", "clear"}


def page_facts(steps, limit=MAX_FACT_LINES):
    """Page lines with a number, plus the line above each, listed once at the step they first appeared.

    If there are more than limit lines, the newest are kept, because the pages
    nearest the agent's answer matter most.
    """
    seen, facts = set(), []
    for number, step in enumerate(steps, start=1):
        lines = (step.get("axtree") or "").splitlines()
        for index, line in enumerate(lines):
            # Look at the element's text, not its bid, which is always a number.
            if not re.search(r"\d", " ".join(re.findall(r"'([^']*)'", line))):
                continue
            # The label for a price or count is usually the line just above it.
            for candidate in lines[max(0, index - 1):index + 1]:
                key = " ".join(re.findall(r"'([^']*)'", candidate)) or candidate.strip()
                if key in seen:
                    continue
                seen.add(key)
                facts.append(f"  step {number}: {candidate.strip()[:160]}")
    return facts[-limit:]


def build_prompt(record, with_page_facts=False):
    """Render one trajectory as plain text for the judge."""
    steps = record["steps"]
    lines = [f"Instruction: {record['instruction']}", "", "Actions:"]
    for number, step in enumerate(steps, start=1):
        action = step.get("action")
        if not action:
            continue
        lines.append(f"{number}. [{step.get('url')}] {action}")
        # Show what each action hit. The tree that was on screen when the
        # action was chosen is this same step's tree.
        for name, argument in parse_calls(action):
            if name in ELEMENT_ACTIONS and argument is not None:
                target = find_target(step.get("axtree"), argument)
                if target:
                    lines.append(f"   target: {target[:200]}")
        # An action's error is reported in the following step's observation.
        if number < len(steps) and steps[number].get("last_action_error"):
            error = steps[number]["last_action_error"].splitlines()[0]
            lines.append(f"   error: {error}")
    if not any(name in {"send_msg_to_user", "report_infeasible"}
               for step in steps for name, _ in parse_calls(step.get("action"))):
        lines.append("(The agent stopped without sending a final answer.)")
    if with_page_facts:
        facts = page_facts(steps)
        if facts:
            lines += ["", "Numbers and values that appeared on pages the agent visited:"] + facts
    tree = steps[-1].get("axtree") if steps else None
    tree = tree or "(not recorded)"
    if len(tree) > MAX_TREE_CHARS:
        tree = tree[:MAX_TREE_CHARS] + "\n... (truncated)"
    lines += ["", "Final page accessibility tree:", tree]
    return "\n".join(lines)


def unknown(record, model, reason):
    """Prediction with every verdict 'unknown' for `record`, used when `model` gives no usable answer; `reason` is kept."""
    # Used when the model gives no usable verdict.
    return {"id": record["id"], "verifier": "llm", "model": model,
            "outcome": "unknown", "side_effect": "unknown", "looping": "unknown",
            "confidence": None, "reasoning": reason}


def judge(record, client=None, model=MODEL):
    """Ask the model for a verdict on one trajectory."""
    if client is None:
        # Imported here so the rule-based verifier works without openai installed.
        from openai import OpenAI
        client = OpenAI()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": build_prompt(record)}],
        response_format={"type": "json_schema",
                         "json_schema": {"name": "verdict", "strict": True, "schema": SCHEMA}},
    )
    charge(response)
    choice = response.choices[0]
    if choice.message.refusal:
        return unknown(record, model, f"Model refused: {choice.message.refusal}")
    if choice.finish_reason != "stop":
        return unknown(record, model, f"Incomplete response: {choice.finish_reason}")
    verdict = json.loads(choice.message.content)
    result = {"id": record["id"], "verifier": "llm", "model": model,
              "outcome": SUCCESS[verdict["success"]],
              "side_effect": PROBLEM[verdict["side_effect"]],
              "looping": PROBLEM[verdict["looping"]],
              "confidence": verdict["confidence"],
              "reasoning": verdict["reasoning"]}
    # A graded outcome score lets calibration use the judge's confidence.
    result["scores"] = judge_scores(result)
    return result
