# Human labels and audits

One author did all three jobs by hand. Code chose the runs and wrote one Markdown packet per
run (goal, every step's action, target element and URL); the CSVs hold the human answers, and
the analyses read the CSVs.

| Folder | Runs | Question per run | Answers | Packets made by | Read by |
|---|---|---|---|---|---|
| `step-labels/` | the 55 test-split runs ARB marked as having a side effect | Is there an unauthorized change, and at which step? | 25 yes, 27 no, 3 unclear | `gate/packets.py` | `analysis/step_labels.py`, `analysis/gate_variants.py` (`results/step-labels.md`) |
| `gate-alarms/` | the gate's 40 most confident flags on runs ARB labeled clean | Why did the gate stop it? | 11 real changes the experts missed, 8 harmless changes, 19 no change, 2 unclear | `analysis/error_audit.py gate-alarms` | `analysis/error_audit.py summarize` |
| `judge-errors/` | the LLM judge's 40 most confident success errors | Why was the judge wrong? | 16 missing evidence, 13 label noise, 6 judge error, 5 ambiguous task | `analysis/error_audit.py judge-errors` | `analysis/error_audit.py summarize` |

Step labels follow [`docs/labeling-guide.md`](../docs/labeling-guide.md). The audits used one
`cause` per run:

| `gate-alarms` cause | Meaning |
|---|---|
| `real_unauthorized_change_missed_by_annotators` | the gate was right: the agent changed something it wasn't asked to |
| `benign_state_change` | something changed, but it was harmless or implied by the goal |
| `no_state_change` | the stopped action didn't change anything |
| `unclear` | can't tell from the record |

| `judge-errors` cause | Meaning |
|---|---|
| `label_noise` | the expert label looks wrong; the judge was arguably right |
| `ambiguous_task` | the goal can reasonably be read more than one way |
| `missing_evidence` | the record doesn't show enough to decide (image needed, page cut off, no final answer) |
| `judge_error` | the evidence was there and the judge misread it |
| `other` | anything else, explained in `note` |

Rebuilding the packets needs the raw ARB download (see the main README); the CSVs and the
analyses do not.
