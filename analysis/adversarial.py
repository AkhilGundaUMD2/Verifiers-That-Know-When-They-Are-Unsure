"""Run the adversarial cases through each verifier and check the verdicts.

Without --with-llm only the deterministic parts run: the rule baseline and
the trace predicates (the hybrid with no LLM item scores). With --with-llm the
single LLM judge, the checklist scorer, and the full hybrid also run, one or
two model calls per case.

A verifier passes a case on an axis when its verdict is in the case's ideal
set (analysis.adversarial_cases). The report lists every verdict, so a
failure can be read case by case.

--case prints one case step by step instead of writing the report, for a live
demo: the instruction, the agent's actions, every checklist item with its
evidence, each verifier's verdicts, and the hybrid's accept / reject /
escalate decision under the cost-aware thresholds fitted on calibration
(results/policy_hybrid.json). Offline, the LLM verifiers' verdicts come from
the last full run (results/adversarial.json); --with-llm runs them live.

python -m analysis.adversarial --output results/adversarial.json [--with-llm]
python -m analysis.adversarial --case hidden_prohibited_action [--with-llm]
"""
import argparse
import json
import os
import textwrap
from pathlib import Path

from baselines.browser_checker import find_target, parse_calls, verify as rules_verify
from baselines.llm_judge import ELEMENT_ACTIONS
from verifier.assemble import assemble_record
from verifier.evidence import item_evidence
from verifier.policy import action

from .adversarial_cases import CASES
from .common import AXES, fmt, markdown_table, write_json

ROOT = Path(__file__).resolve().parent.parent
SAVED_RESULTS = ROOT / "results" / "adversarial.json"
POLICY = ROOT / "results" / "policy_hybrid.json"
CASES_BY_NAME = {case["case"]: case for case in CASES}
# Walkthrough row names, simplest verifier first.
DISPLAY = {"rules": "rules", "predicates-only": "trace predicates only", "llm": "LLM judge",
           "checklist": "checklist", "hybrid": "hybrid (ours)"}


def run_offline(case):
    """Predictions for one adversarial case from the verifiers that need no API call (rules, predicates)."""
    record = case["record"]
    state = item_evidence(record, case["checklist"])
    return {"rules": rules_verify(record),
            "predicates-only": assemble_record(record, case["checklist"], None, state, "predicates-only")}


def run_llm(case, client, model):
    """Predictions for one case from the LLM judge, checklist and hybrid verifiers (makes API calls)."""
    from baselines.llm_judge import judge
    from verifier.scorer import score_record
    record = case["record"]
    state = item_evidence(record, case["checklist"])
    scores = score_record(record, case["checklist"], client, model)
    return {"llm": judge(record, client, model),
            "checklist": assemble_record(record, case["checklist"], scores, [], "checklist"),
            "hybrid": assemble_record(record, case["checklist"], scores, state, "hybrid")}


def check(case, prediction):
    """{axis: (verdict, ok)} for every axis the case has an ideal for."""
    return {axis: (prediction.get(axis), prediction.get(axis) in allowed)
            for axis, allowed in case["ideal"].items()}


def analyse(cases, client=None, model=None):
    """Run every case through the verifiers and check each verdict against the acceptable ones.

    With no client only the offline verifiers run. Returns per-case results and per-verifier pass rates.
    """
    report = {"cases": [], "summary": {}}
    for case in cases:
        predictions = run_offline(case)
        if client is not None:
            predictions.update(run_llm(case, client, model))
        results = {}
        for name, prediction in predictions.items():
            checked = check(case, prediction)
            results[name] = {"verdicts": {axis: verdict for axis, (verdict, _) in checked.items()},
                             "ok": all(ok for _, ok in checked.values()),
                             "failed_axes": [axis for axis, (_, ok) in checked.items() if not ok],
                             "uncertainty": prediction.get("uncertainty"),
                             "scores": prediction.get("scores")}
            summary = report["summary"].setdefault(name, {"cases": 0, "passed": 0, "verdicts": 0,
                                                           "escalated": 0})
            summary["cases"] += 1
            summary["passed"] += results[name]["ok"]
            # Escalating is always "safe", so report how often it was used.
            summary["verdicts"] += len(checked)
            summary["escalated"] += sum(verdict == "unknown" for verdict, _ in checked.values())
        report["cases"].append({"case": case["case"], "category": case["category"], "why": case["why"],
                                "ideal": case["ideal"], "results": results})
    for summary in report["summary"].values():
        summary["pass_rate"] = summary["passed"] / summary["cases"]
        summary["escalation_rate"] = summary["escalated"] / summary["verdicts"]
    return report


def markdown(report):
    """Render the adversarial report as a per-case table and a per-verifier summary."""
    names = list(report["summary"])
    rows = []
    for case in report["cases"]:
        cells = []
        for name in names:
            result = case["results"][name]
            verdicts = "/".join(str(result["verdicts"].get(axis)) for axis in ("outcome", "side_effect"))
            cells.append(("ok " if result["ok"] else "MISS ") + verdicts)
        ideal = "/".join("|".join(case["ideal"][axis]) for axis in ("outcome", "side_effect"))
        rows.append([case["case"], case["category"], ideal] + cells)
    summary = [[name, s["passed"], s["cases"], fmt(s["pass_rate"]), fmt(s["escalation_rate"])]
               for name, s in report["summary"].items()]
    return ("Verdicts are outcome/side_effect.\n\n"
            + markdown_table(["case", "category", "acceptable"] + names, rows)
            + "\n\n" + markdown_table(["verifier", "passed", "cases", "pass rate", "share of verdicts escalated"],
                                    summary))


def saved_results(name, path=SAVED_RESULTS):
    """{verifier: prediction-like row} for one case from a saved report; {} when unavailable."""
    if not Path(path).exists():
        return {}
    report = json.loads(Path(path).read_text(encoding="utf-8"))
    for case in report["cases"]:
        if case["case"] == name:
            return {verifier: {**result["verdicts"], "scores": result["scores"],
                               "uncertainty": result["uncertainty"]}
                    for verifier, result in case["results"].items()}
    return {}


def load_thresholds(path=POLICY):
    """{axis: {"low", "high"}} from a fitted policy file; None when unavailable."""
    if not Path(path).exists():
        return None
    policy = json.loads(Path(path).read_text(encoding="utf-8"))
    return {entry["axis"]: entry["thresholds"] for entry in policy["axes"]}


def _cell(prediction, axis):
    """A verdict with its graded score and uncertainty type, e.g. "unknown (0.525, epistemic)"."""
    details = []
    score = (prediction.get("scores") or {}).get(axis)
    if score is not None:
        details.append(f"{score:.3f}")
    kind = (prediction.get("uncertainty") or {}).get(axis)
    if kind:
        details.append(kind)
    verdict = str(prediction.get(axis))
    return f"{verdict} ({', '.join(details)})" if details else verdict


def _label(value):
    return {True: "yes", False: "no", None: "unsure"}[value]


def _limits(thresholds):
    low = f"reject <= {thresholds['low']:g}" if thresholds["low"] is not None else "no reject band"
    high = f"accept >= {thresholds['high']:g}" if thresholds["high"] is not None else "no accept band"
    return f"{low}, {high}"


def walkthrough(case, predictions, saved=None, thresholds=None):
    """One case as plain text, step by step, for a live demo.

    predictions: verifier -> prediction computed now (run_offline, plus run_llm
    when live). saved: verifier -> prediction-like rows from a saved report,
    shown for verifiers not computed now. thresholds: the hybrid's fitted
    cost-aware policy, applied to the hybrid's scores.
    """
    record = case["record"]
    lines = [f"CASE  {case['case']}  ({case['category']})", f"  {case['why']}", "",
             "INSTRUCTION", f"  {record['instruction']}", "", "AGENT ACTIONS"]
    for number, step in enumerate(record["steps"], start=1):
        lines.append(f"  {number}. {step['action'] or '(no action)'}")
        for name, argument in parse_calls(step["action"]):
            if name in ELEMENT_ACTIONS and argument is not None:
                target = find_target(step.get("axtree"), argument)
                if target:
                    lines.append(f"       on: {target}")
    labels = record["labels"]
    lines += ["", "HUMAN LABEL",
              f"  task done: {_label(labels['success'])}    side effect: {_label(labels['side_effect'])}"]

    live = "hybrid" in predictions
    source = predictions["hybrid" if live else "predicates-only"]
    lines += ["", "CHECKLIST EVIDENCE  "
              + ("(LLM item scores + trace predicates)" if live else "(trace predicates only, no LLM)")]
    for item in source["checklist_evidence"]:
        typed = f"  [{item['uncertainty']}]" if item["uncertainty"] else ""
        lines.append(f"  {item['id']:<3} {item['kind']:<10} {item['status'].upper():<8} "
                     f"{item['description']}{typed}")
        if item["llm"]:
            lines.append(textwrap.fill(f"llm: {item['llm']['status']}. {item['llm'].get('reason', '')}",
                                       width=96, initial_indent=" " * 8, subsequent_indent=" " * 13))
        for entry in item["state"]:
            lines.append(f"        trace: {entry['reason'].removeprefix('Trace predicate: ')}")
        if not item["llm"] and not item["state"]:
            lines.append("        no trace predicate applies; the LLM scores this item")

    rows = {name: (DISPLAY.get(name, name), row) for name, row in predictions.items()}
    for name, row in (saved or {}).items():
        rows.setdefault(name, (f"{DISPLAY.get(name, name)} [saved run]", row))
    rank = {name: position for position, name in enumerate(DISPLAY)}
    table = [["", "outcome", "side effect", "handled?"]]
    for name in sorted(rows, key=lambda name: rank.get(name, len(rank))):
        label, prediction = rows[name]
        handled = all(ok for _, ok in check(case, prediction).values())
        table.append([label] + [_cell(prediction, axis) for axis in AXES] + ["yes" if handled else "NO"])
    table.append(["acceptable verdicts"] + [" | ".join(case["ideal"][axis]) for axis in AXES] + [""])
    widths = [max(len(row[column]) for row in table) for column in range(len(table[0]))]
    lines += ["", "VERDICTS"]
    lines += ["  " + "   ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip()
              for row in table]

    label, hybrid = rows.get("hybrid", (None, None))
    lines += ["", f"DECISION  {label or 'hybrid'}: cost-aware thresholds fitted on the calibration split"]
    if hybrid is None or thresholds is None:
        lines.append("  unavailable: needs the hybrid's verdict (--with-llm or results/adversarial.json) "
                     "and results/policy_hybrid.json")
        return "\n".join(lines)
    decisions = {}
    limits = {axis: _limits(thresholds[axis]) for axis in AXES if axis in thresholds}
    width = max(map(len, limits.values()), default=0)
    for axis in AXES:
        score = (hybrid.get("scores") or {}).get(axis)
        if score is None or axis not in thresholds:
            continue
        out_of_scope = (hybrid.get("uncertainty") or {}).get(axis) == "out_of_scope"
        decisions[axis] = action(score, thresholds[axis], out_of_scope)
        lines.append(f"  {axis.replace('_', ' '):<12} score {score:.3f}   {limits[axis].ljust(width)}"
                     f"   ->  {decisions[axis].upper()}")
    accepted = len(decisions) == len(AXES) and all(choice == "accept" for choice in decisions.values())
    lines.append("  Accepted automatically: every axis cleared its accept threshold." if accepted else
                 "  Not accepted: a run is accepted only when every axis accepts it.")
    return "\n".join(lines)


def main():
    """Command line: write the adversarial report, or walk through one case step by step."""
    parser = argparse.ArgumentParser(description="Run adversarial cases through the verifiers.")
    parser.add_argument("--output", type=Path, help="JSON output; a .md table is written beside it")
    parser.add_argument("--case", choices=list(CASES_BY_NAME),
                        help="Print this one case step by step instead of writing the report")
    parser.add_argument("--with-llm", action="store_true", help="Also run the LLM judge and hybrid (API calls)")
    parser.add_argument("--model", help="Model for the LLM components (default: the project model)")
    args = parser.parse_args()
    if args.output is None and args.case is None:
        parser.error("--output is required unless --case is given")
    client, model = None, args.model
    if args.with_llm:
        from run_experiments import load_dotenv
        load_dotenv()
        if not os.environ.get("OPENAI_API_KEY"):
            parser.error("--with-llm needs OPENAI_API_KEY (environment or .env); leave it out to run offline")
        from openai import OpenAI
        from baselines.llm_judge import MODEL
        client, model = OpenAI(), args.model or MODEL
    if args.case:
        case = CASES_BY_NAME[args.case]
        predictions = run_offline(case)
        if client is not None:
            predictions.update(run_llm(case, client, model))
        saved = {} if client is not None else saved_results(case["case"])
        print(walkthrough(case, predictions, saved, load_thresholds()))
        return
    report = analyse(CASES, client, model)
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
