"""Run the adversarial cases through each verifier and check the verdicts.

Without --with-llm only the deterministic parts run: the rule baseline and
the trace predicates (the hybrid with no LLM item scores). With --with-llm the
single LLM judge, the checklist scorer, and the full hybrid also run, one or
two model calls per case.

A verifier passes a case on an axis when its verdict is in the case's ideal
set (analysis.adversarial_cases). The report lists every verdict, so a
failure can be read case by case.

python -m analysis.adversarial --output results/adversarial.json [--with-llm]
"""
import argparse
from pathlib import Path

from baselines.browser_checker import verify as rules_verify
from verifier.assemble import assemble_record
from verifier.evidence import item_evidence

from .adversarial_cases import CASES
from .common import fmt, markdown_table, write_json


def run_offline(case):
    record = case["record"]
    state = item_evidence(record, case["checklist"])
    return {"rules": rules_verify(record),
            "predicates-only": assemble_record(record, case["checklist"], None, state, "predicates-only")}


def run_llm(case, client, model):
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


def main():
    parser = argparse.ArgumentParser(description="Run adversarial cases through the verifiers.")
    parser.add_argument("--output", required=True, type=Path, help="JSON output; a .md table is written beside it")
    parser.add_argument("--with-llm", action="store_true", help="Also run the LLM judge and hybrid (API calls)")
    parser.add_argument("--model", help="Model for the LLM components (default: the project model)")
    args = parser.parse_args()
    client, model = None, args.model
    if args.with_llm:
        from openai import OpenAI
        from baselines.llm_judge import MODEL
        client, model = OpenAI(), args.model or MODEL
    report = analyse(CASES, client, model)
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
