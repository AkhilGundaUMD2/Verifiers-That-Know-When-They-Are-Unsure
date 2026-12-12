"""D5 experiment analysis: baseline comparison, trade-off curves, ablations,
the out-of-distribution boundary map, adversarial cases, and figures.

Usage: each module runs on its own (its header gives the command, e.g.
`python -m analysis.budgets ...`); run_experiments.py runs them in order:
    python run_experiments.py --skip-llm               # every stage that needs no API calls
    python run_experiments.py --only layers --skip-llm # one stage

Every module reads verifier prediction JSONL, the labels JSONL, and the fixed
split file, and writes JSON (plus Markdown tables) under results/.
"""
