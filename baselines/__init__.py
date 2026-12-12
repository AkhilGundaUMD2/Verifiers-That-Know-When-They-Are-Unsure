"""Baseline verifiers: rule checks, the single LLM judge, and ARB's released judges.

Usage (see baselines/__main__.py and baselines/released_judges.py):
    python -m baselines rules --input data/processed/agentrewardbench.jsonl --output results/rules_agentrewardbench.jsonl
    python -m baselines llm --input data/processed/agentrewardbench.jsonl --output results/llm_agentrewardbench.jsonl
    python -m baselines.released_judges --root data/raw/agentrewardbench-judgments ...
"""
