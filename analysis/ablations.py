"""Ablations of uncertainty typing, state evidence, and cost-aware thresholds.

Pass one prediction file per variant. The intended set, all assembled from
one LLM scoring run (python -m verifier.assemble), is:

    hybrid, hybrid-untyped, checklist, checklist-untyped  (+ llm, rules)

so that pairs differ in exactly one component:
- hybrid vs hybrid-untyped:  uncertainty typing (RQ2)
- hybrid vs checklist:       trajectory state evidence
- the policy table below:    cost-aware accept/reject/escalate vs. an
                             accept-only threshold and vs. CRC (RQ3)

Everything is fitted on the calibration split only and reported unchanged on
id_test and ood_test. The alphas and cost ratios are fixed here, before any
held-out result is looked at; change them only with a written reason.

Two tables are produced:
1. Conformal (accept/escalate): CRC and LTT thresholds per alpha, with
   held-out risk and review rate.
2. Cost-aware: mean task-level cost and action rates of three policies fitted
   on calibration under the same costs: the cost-aware two-threshold policy,
   the best accept-only threshold, and the CRC threshold at the middle alpha.
"""
import argparse
from pathlib import Path

from verifier import conformal, policy

from .common import AXES, fmt, load_assignment, load_labels, load_runs, markdown_table, write_json

# Side effects occur on ~7.5% of tasks, so useful alphas sit below that base
# rate; outcome failures are common, so its alphas are larger.
ALPHAS = {"outcome": (0.05, 0.10, 0.20), "side_effect": (0.01, 0.02, 0.05)}
# (false accept, false reject, review), relative units. A false accept costs
# 5-20 times a needless rejection; a review costs a quarter of a rejection.
COSTS = ((5.0, 1.0, 0.25), (10.0, 1.0, 0.25), (20.0, 1.0, 0.25))
DELTA = 0.1


def accept_only(tasks, costs):
    """Best single accept threshold by calibration cost (no reject band)."""
    scores = sorted({score for runs in tasks.values() for score, _, forced in runs if not forced})
    best = None
    for high in scores + [None]:
        thresholds = {"low": None, "high": high}
        cost = policy.evaluate(tasks, thresholds, costs)["mean_cost"]
        if best is None or cost < best[0]:
            best = (cost, thresholds)
    return best[1]


def conformal_rows(labels, assignment, predictions, axis, reps, seed):
    """CRC and LTT results at each alpha for one verifier and axis: thresholds, test risks, resplit check."""
    rows = []
    for alpha in ALPHAS[axis]:
        report = conformal.calibrate(labels, predictions, assignment, axis, alpha, DELTA, reps, seed)
        row = {"alpha": alpha, "calibration_tasks": report["calibration_tasks"],
               "resplit_mean_risk": report["resplit_check"]["mean_risk"],
               "resplit_share_above_alpha": report["resplit_check"]["share_above_alpha"]}
        for method in ("crc", "ltt"):
            row[method] = {"lambda": report[method]["lambda"]}
            for split in ("id_test", "ood_test"):
                result = report[method]["splits"].get(split)
                if result:
                    row[method][split] = {"risk": result["risk"], "review_rate": result["review_rate"],
                                          "risk_ci95": result.get("risk_ci95")}
        rows.append(row)
    return rows


def cost_rows(labels, assignment, predictions, axis):
    """For each cost setting, the cost-aware policy, accept-only and CRC thresholds, evaluated per split."""
    tasks = policy.build_tasks(labels, predictions, assignment, axis)
    calibration = tasks.get("calibration", {})
    if not calibration:
        return []
    alpha = ALPHAS[axis][len(ALPHAS[axis]) // 2]
    plain = conformal.build_tasks(labels, {i: p for i, p in predictions.items()
                                           if assignment[i] == "calibration"}, axis)
    crc_lambda = conformal.crc_threshold(plain, alpha)
    rows = []
    for false_accept, false_reject, review in COSTS:
        costs = {"false_accept": false_accept, "false_reject": false_reject, "review": review}
        policies = {
            "cost_aware": policy.choose_policy(calibration, costs),
            "accept_only": accept_only(calibration, costs),
            f"crc_alpha_{alpha}": {"low": None, "high": None if crc_lambda == float("inf") else crc_lambda},
        }
        row = {"costs": costs, "policies": {}}
        for name, thresholds in policies.items():
            row["policies"][name] = {"thresholds": thresholds, **{
                split: policy.evaluate(split_tasks, thresholds, costs)
                for split, split_tasks in sorted(tasks.items())}}
        rows.append(row)
    return rows


def analyse(labels, assignment, runs, reps=200, seed=0):
    """Run the conformal and cost ablations for every (name, predictions) in `runs`; returns the report."""
    report = {"alphas": ALPHAS, "costs": COSTS, "delta": DELTA, "variants": {}}
    for name, predictions in runs:
        report["variants"][name] = {
            axis: {"conformal": conformal_rows(labels, assignment, predictions, axis, reps, seed),
                   "cost": cost_rows(labels, assignment, predictions, axis)}
            for axis in AXES}
    return report


def _get(entry, *keys):
    for key in keys:
        if not isinstance(entry, dict) or key not in entry:
            return None
        entry = entry[key]
    return entry


def markdown(report):
    """Render the ablation report as two Markdown tables (conformal thresholds, cost policies)."""
    conformal_table, cost_table = [], []
    for name, axes in report["variants"].items():
        for axis, result in axes.items():
            for row in result["conformal"]:
                conformal_table.append([
                    name, axis, row["alpha"], fmt(row["crc"]["lambda"]),
                    fmt(_get(row, "crc", "id_test", "risk")), fmt(_get(row, "crc", "id_test", "review_rate")),
                    fmt(_get(row, "crc", "ood_test", "risk")), fmt(_get(row, "crc", "ood_test", "review_rate")),
                    fmt(row["ltt"]["lambda"]), fmt(_get(row, "ltt", "id_test", "review_rate")),
                    fmt(row["resplit_share_above_alpha"])])
            for row in result["cost"]:
                costs = row["costs"]
                label = f"{costs['false_accept']:g}/{costs['false_reject']:g}/{costs['review']:g}"
                for policy_name, entry in row["policies"].items():
                    id_test = entry.get("id_test") or {}
                    rates = id_test.get("action_rates") or {}
                    cost_table.append([
                        name, axis, label, policy_name,
                        f"{fmt(entry['thresholds']['low'])} / {fmt(entry['thresholds']['high'])}",
                        fmt(id_test.get("mean_cost")), fmt(id_test.get("false_accept_risk")),
                        fmt(id_test.get("false_reject_risk")), fmt(rates.get("escalate")),
                        fmt(_get(entry, "ood_test", "mean_cost"))])
    return ("### Conformal thresholds (fit on calibration)\n\n" + markdown_table(
        ["variant", "axis", "alpha", "CRC lambda", "id risk", "id review", "OOD risk", "OOD review",
         "LTT lambda", "LTT id review", "re-split share > alpha"], conformal_table)
        + "\n\n### Cost-aware policy vs. accept-only and CRC (costs FA/FR/review)\n\n" + markdown_table(
        ["variant", "axis", "costs", "policy", "reject / accept threshold", "id cost",
         "id false accept", "id false reject", "id review", "OOD cost"], cost_table))


def main():
    """Command line: run the ablations over the given prediction files and write JSON and Markdown."""
    parser = argparse.ArgumentParser(description="Ablations of typing, state evidence, and cost-aware thresholds.")
    parser.add_argument("predictions", nargs="+", type=Path, help="One prediction JSONL per variant")
    parser.add_argument("--records", required=True, type=Path, help="Labels JSONL")
    parser.add_argument("--splits", required=True, type=Path)
    parser.add_argument("--reps", type=int, default=200, help="Bootstrap and re-split repetitions")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", required=True, type=Path, help="JSON output; a .md table is written beside it")
    args = parser.parse_args()
    report = analyse(load_labels(args.records), load_assignment(args.splits),
                     load_runs(args.predictions), args.reps, args.seed)
    write_json(args.output, report)
    text = markdown(report)
    args.output.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
