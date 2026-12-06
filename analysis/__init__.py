"""D5 experiment analysis: baseline comparison, trade-off curves, ablations,
the out-of-distribution boundary map, adversarial cases, and figures.

Every module reads verifier prediction JSONL, the labels JSONL, and the fixed
split file, and writes JSON (plus Markdown tables) under results/.
"""
