"""Unit tests for llm_budget. No data, network or API key needed."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import llm_budget

RESPONSE = SimpleNamespace(usage=SimpleNamespace(prompt_tokens=1_000_000, completion_tokens=0))


class BudgetTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        for patch in (mock.patch.object(llm_budget, "LEDGER", Path(directory.name) / "spend.json"),
                      mock.patch.object(llm_budget, "PRICE_IN", 1.0)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_spend_adds_up_and_stops_at_the_budget(self):
        with mock.patch.dict(os.environ, {"LLM_BUDGET_USD": "2"}):
            llm_budget.charge(RESPONSE)
            self.assertEqual(llm_budget.spent()["usd"], 1.0)
            with self.assertRaises(SystemExit):
                llm_budget.charge(RESPONSE)
        self.assertEqual(llm_budget.spent()["calls"], 2)

    def test_inactive_without_a_budget(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("LLM_BUDGET_USD", None)
            llm_budget.charge(RESPONSE)
        self.assertFalse(llm_budget.LEDGER.exists())


if __name__ == "__main__":
    unittest.main()
