"""Unit tests for erisa-rules-mcp."""

from __future__ import annotations

import json
import unittest

from erisa_rules_mcp import audit_roth_catchup_2026, calculate_form_8881_credits, evaluate_state_auto_ira
from erisa_rules_mcp.cli import handle_rpc


class TestErisaRulesMcp(unittest.TestCase):
    def test_form_8881_eligible(self) -> None:
        r = calculate_form_8881_credits(25, 18, 5000.0, 1000.0, 2026, 2026, True)
        self.assertTrue(r["eligible"])
        self.assertEqual(r["startup_rate_pct"], 100)
        self.assertGreater(r["total_multi_year_value"], 50000.0)

    def test_roth_catchup_2026_violation(self) -> None:
        r = audit_roth_catchup_2026(56, 162000.0, 5000.0, 2026)
        self.assertTrue(r["violation"])
        self.assertEqual(r["recharacterization_amount"], 5000.0)

    def test_state_auto_ira_illinois(self) -> None:
        r = evaluate_state_auto_ira("IL", 12, False)
        self.assertTrue(r["covered"])
        self.assertEqual(r["year1_penalty_exposure"], 3000.0)
        self.assertEqual(r["year2_penalty_exposure"], 6000.0)

    def test_mcp_rpc_list_and_call(self) -> None:
        lst = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(len(lst["result"]["tools"]), 3)
        call = handle_rpc(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "erisa_evaluate_state_auto_ira", "arguments": {"state_code": "IL", "employee_count": 12}},
            }
        )
        parsed = json.loads(call["result"]["content"][0]["text"])
        self.assertEqual(parsed["year2_penalty_exposure"], 6000.0)


if __name__ == "__main__":
    unittest.main()
