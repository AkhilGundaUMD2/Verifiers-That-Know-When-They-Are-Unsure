"""Hard spending cap for LLM calls, shared across processes through a ledger file.

Active only when LLM_BUDGET_USD is set (run_experiments.py sets it). Every
call site passes its response to charge(); the cost of its token usage is
added to the ledger, and once the total reaches the budget the process exits
with an error, so a long unattended run cannot overspend. Prices are per
million tokens and deliberately above the published GPT-6 Luna price
($0.10 in / $0.50 out), so the real bill stays below the budget.

Usage:
    python run_experiments.py --budget 10    # sets LLM_BUDGET_USD for every stage
    # at each call site, after an API response:
    import llm_budget
    llm_budget.charge(response)              # adds its tokens to the ledger; exits past the budget
    llm_budget.spent()                       # {"usd", "input_tokens", "output_tokens", "calls"}
"""
import json
import os
import sys
from pathlib import Path

LEDGER = Path(os.environ.get("LLM_SPEND_LEDGER", Path(__file__).resolve().parent / "results" / ".llm_spend.json"))
PRICE_IN = float(os.environ.get("LLM_PRICE_IN_PER_M", "0.25"))
PRICE_OUT = float(os.environ.get("LLM_PRICE_OUT_PER_M", "1.25"))


def spent():
    if not LEDGER.exists():
        return {"usd": 0.0, "input_tokens": 0, "output_tokens": 0, "calls": 0}
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def charge(response):
    budget = os.environ.get("LLM_BUDGET_USD")
    usage = getattr(response, "usage", None)
    if not budget or usage is None:
        return
    tokens_in = getattr(usage, "prompt_tokens", 0) or 0
    tokens_out = getattr(usage, "completion_tokens", 0) or 0
    total = spent()
    total["input_tokens"] += tokens_in
    total["output_tokens"] += tokens_out
    total["calls"] += 1
    total["usd"] = round(total["input_tokens"] / 1e6 * PRICE_IN + total["output_tokens"] / 1e6 * PRICE_OUT, 4)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(total, indent=2), encoding="utf-8")
    if total["usd"] >= float(budget):
        sys.exit(f"LLM budget reached: estimated ${total['usd']:.2f} of ${float(budget):.2f}. "
                 f"Raise --budget to continue; finished work is kept and resumes.")
