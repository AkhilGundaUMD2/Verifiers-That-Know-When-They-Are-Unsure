"""Checklist-based verifier for the core study, with calibration and certificates.

Usage (each module's header gives its full command):
    python -m verifier --input data/processed/agentrewardbench.jsonl ...   # checklists
    python -m verifier.scorer ...                                          # item scores
    python -m verifier.certify --records LABELS --splits SPLITS ...        # certificates
"""
