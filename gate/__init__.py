"""Pre-action authorization gate for recorded web-agent trajectories (Phase 2).

The gate looks at one browser action at a time, before it would execute, and
estimates the probability that the action changes persistent site state in a
way the user's instruction did not authorize. Modules:

- extract: pull one row per state-changing-eligible action out of the
  processed AgentRewardBench records (no API calls);
- gate: ask the LLM about each action and aggregate a run score (highest p);
- permissions: classify each task as read-only or write and evaluate the
  read-only layer;
- packets: build the step-labeling and gate-alarm audit packets.

Usage (each module's header gives its full command):
    python -m gate.extract --input data/processed/agentrewardbench.jsonl ...
    python -m gate.gate run --inputs data/gate-inputs/agentrewardbench.jsonl ...
    python -m gate.permissions classify --inputs data/gate-inputs/agentrewardbench.jsonl ...
"""
