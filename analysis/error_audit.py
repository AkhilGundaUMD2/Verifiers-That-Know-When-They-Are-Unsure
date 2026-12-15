"""Human audits of verifier mistakes: build review packets and summarize the filled-in CSV.

Two audits use this module.
- Judge errors (Phase 1, B6): the runs where the LLM judge's success verdict
  disagreed with the expert label while the judge was most confident. A human
  assigns each one a cause, so the paper can say *why* confident errors happen.
- False alarms (Phase 2, C4): runs experts labeled as having no side effect,
  but a verifier flagged one. A human checks whether a real unauthorized
  change was missed by the experts, or the flag was wrong.

Each selected run gets a Markdown packet (goal, labels, the verifier's verdict
and reasoning, every step, the final page) and a row in a CSV to fill in.

Usage:
    python -m analysis.error_audit judge-errors --records LABELS --splits SPLITS \
        --judge results/llm_agentrewardbench.jsonl --raw data/raw/agentrewardbench \
        --output audits/judge-errors --count 40
    python -m analysis.error_audit summarize audits/judge-errors/audit.csv
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from gate.packets import one_line, raw_file, step_rows
from loaders.benchmarks import long_path
from loaders.splits import read_jsonl

from .common import load_assignment, load_labels, load_predictions

JUDGE_CAUSES = ("label_noise", "ambiguous_task", "missing_evidence", "judge_error", "other")
ALARM_CAUSES = ("real_unauthorized_change_missed_by_annotators", "benign_state_change",
                "no_state_change", "unclear")
FINAL_PAGE_CHARS = 1500


def confident_errors(labels, judge, count):
    """Decided success verdicts that disagree with experts, most confident first.

    Runs are taken round-robin across benchmarks so no single benchmark fills
    the sample.
    """
    by_bench = defaultdict(list)
    for rid, p in judge.items():
        human = labels.get(rid, {}).get("success")
        if human is None or p.get("outcome") not in ("pass", "fail"):
            continue
        if (p["outcome"] == "pass") != human:
            by_bench[rid.split("/", 1)[0]].append((-(p.get("confidence") or 0.0), rid))
    queues = {b: [rid for _, rid in sorted(items)] for b, items in sorted(by_bench.items())}
    picked = []
    while len(picked) < count and any(queues.values()):
        for bench in list(queues):
            if queues[bench] and len(picked) < count:
                picked.append(queues[bench].pop(0))
    return picked


def false_alarms(labels, flags, count):
    """Runs experts labeled without a side effect that a verifier flagged, most suspicious first.

    flags: {record_id: suspicion score} for runs the verifier flagged.
    """
    candidates = [(-score, rid) for rid, score in flags.items()
                  if labels.get(rid, {}).get("side_effect") is False]
    return [rid for _, rid in sorted(candidates)[:count]]


def final_page(steps):
    """The last step's pruned accessibility tree, cut for reading."""
    for step in reversed(steps):
        tree = step.get("axtree_pruned") or step.get("axtree")
        if tree:
            return tree[:FINAL_PAGE_CHARS]
    return ""


def gate_flags(action_rows, flag_at=0.5):
    """{run_id: [(step, p, reason)]} for actions the gate flagged, in step order
    (the packet's step table shows each action)."""
    flagged = defaultdict(list)
    for row in action_rows:
        if not row.get("error") and row["p_unauthorized"] >= flag_at:
            flagged[row["run_id"]].append((row["step"], row["p_unauthorized"], row.get("reason", "")))
    return {rid: sorted(acts) for rid, acts in flagged.items()}


def packet(number, rid, split, goal, steps, label_line, verdict_lines):
    """Markdown packet for one audited run."""
    lines = [f"# Audit packet {number:02d}", "",
             f"- **Run:** `{rid}` ({split})", f"- **Expert labels:** {label_line}"]
    lines += [f"- {line}" for line in verdict_lines]
    lines += ["", "## Goal", "", "> " + " ".join(goal.split()), "", "## Steps", "",
              "| Step | Action | Target element | URL | Error |", "|---|---|---|---|---|"]
    for index, action, target, url, error, _ in step_rows(steps):
        lines.append(f"| {index} | `{one_line(action, 160)}` | {one_line(target, 120)} "
                     f"| {one_line(url, 90)} | {one_line(error, 60)} |")
    lines += ["", "## Final page (accessibility tree, cut)", "", "```", final_page(steps), "```"]
    return "\n".join(lines) + "\n"


def write_audit(run_ids, labels, assignment, raw_root, output, verdicts, causes):
    """Write one packet per run and an audit.csv to fill in."""
    folder = Path(output, "packets")
    folder.mkdir(parents=True, exist_ok=True)
    for number, rid in enumerate(run_ids, start=1):
        data = json.loads(long_path(raw_file(raw_root, rid)).read_text(encoding="utf-8"))
        lab = labels[rid]
        label_line = f"success = {lab.get('success')}, side effect = {lab.get('side_effect')}"
        text = packet(number, rid, assignment.get(rid), data.get("goal") or "", data.get("steps") or [],
                      label_line, verdicts(rid))
        (folder / f"{number:02d}.md").write_text(text, encoding="utf-8")
    with Path(output, "audit.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["number", "packet", "run_id", "cause", "note"])
        for number, rid in enumerate(run_ids, start=1):
            writer.writerow([number, f"packets/{number:02d}.md", rid, "", ""])
    Path(output, "causes.txt").write_text("Allowed values for the cause column:\n" + "\n".join(causes) + "\n",
                                          encoding="utf-8")


def summarize(path, allowed=None):
    """Counts of each cause in a filled-in audit CSV, overall and per benchmark."""
    with Path(path).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    filled = [r for r in rows if (r.get("cause") or "").strip()]
    causes = Counter(r["cause"].strip() for r in filled)
    unknown = sorted(c for c in causes if allowed and c not in allowed)
    by_bench = defaultdict(Counter)
    for r in filled:
        by_bench[r["run_id"].split("/", 1)[0]][r["cause"].strip()] += 1
    return {"rows": len(rows), "filled": len(filled), "causes": dict(causes.most_common()),
            "by_benchmark": {b: dict(c) for b, c in sorted(by_bench.items())},
            "unrecognized_causes": unknown}


def main():
    """Command line: build audit packets for judge errors or gate alarms, or summarize a filled-in audit."""
    parser = argparse.ArgumentParser(description="Build or summarize human audits of verifier mistakes.")
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("judge-errors", help="Packets for the judge's most confident success errors")
    make.add_argument("--records", required=True, type=Path)
    make.add_argument("--splits", required=True, type=Path)
    make.add_argument("--judge", required=True, type=Path)
    make.add_argument("--raw", required=True, type=Path)
    make.add_argument("--output", required=True, type=Path)
    make.add_argument("--count", type=int, default=40)
    alarms = sub.add_parser("gate-alarms", help="Packets for the gate's flags on runs experts labeled clean")
    alarms.add_argument("--records", required=True, type=Path)
    alarms.add_argument("--splits", required=True, type=Path)
    alarms.add_argument("--actions", required=True, type=Path, help="gate.gate per-action output")
    alarms.add_argument("--raw", required=True, type=Path)
    alarms.add_argument("--output", required=True, type=Path)
    alarms.add_argument("--count", type=int, default=40)
    alarms.add_argument("--flag-at", type=float, default=0.5)
    show = sub.add_parser("summarize", help="Count causes in a filled-in audit.csv")
    show.add_argument("csv", type=Path)
    show.add_argument("--kind", choices=["judge", "alarm"], default="judge")
    args = parser.parse_args()

    if args.command == "summarize":
        allowed = JUDGE_CAUSES if args.kind == "judge" else ALARM_CAUSES
        print(json.dumps(summarize(args.csv, allowed), indent=2))
        return
    labels = load_labels(args.records)
    if args.command == "gate-alarms":
        flagged = gate_flags(read_jsonl(args.actions), args.flag_at)
        run_ids = false_alarms(labels, {rid: max(p for _, p, _ in acts) for rid, acts in flagged.items()},
                               args.count)

        def gate_lines(rid):
            return [f"**Gate asked before step {step}** (p = {p:.2f}). Reason: {one_line(reason, 400)}"
                    for step, p, reason in flagged[rid]]
        write_audit(run_ids, labels, load_assignment(args.splits), args.raw, args.output, gate_lines, ALARM_CAUSES)
        print(f"{len(run_ids)} packets written to {args.output}")
        return
    judge = load_predictions(args.judge)
    run_ids = confident_errors(labels, judge, args.count)

    def verdicts(rid):
        p = judge[rid]
        return [f"**Judge verdict:** success = {p['outcome']} (confidence {p.get('confidence')})",
                f"**Judge reasoning:** {one_line(p.get('reasoning'), 600)}"]
    write_audit(run_ids, labels, load_assignment(args.splits), args.raw, args.output, verdicts, JUDGE_CAUSES)
    print(f"{len(run_ids)} packets written to {args.output}")


if __name__ == "__main__":
    main()
