"""Benchmark ingestion; no agent execution or model calls.

Usage (see loaders/__main__.py and loaders/splits.py):
    python -m loaders agentrewardbench --root data/raw/agentrewardbench \
        --annotations data/raw/agentrewardbench/annotations.csv --output data/processed/agentrewardbench.jsonl
"""
# This file marks loaders as a package. Dataset readers live in benchmarks.py;
# __main__.py supplies the command-line entry point for `python -m loaders`.
