"""Pre-action authorization gate for recorded web-agent trajectories (Phase 2).

The gate looks at one browser action at a time, before it would execute, and
estimates the probability that the action changes persistent site state in a
way the user's instruction did not authorize. Modules:

- extract: pull one row per state-changing-eligible action out of the
  processed AgentRewardBench records (no API calls).
"""
