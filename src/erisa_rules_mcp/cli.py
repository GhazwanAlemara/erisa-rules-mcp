"""CLI & zero-dependency local stdio MCP server for erisa-rules-mcp (Apache-2.0)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, Optional

from . import (
    RULES_VERSION,
    audit_roth_catchup_2026,
    calculate_form_8881_credits,
    evaluate_state_auto_ira,
)

MCP_TOOLS = [
    {
        "name": "erisa_calculate_form_8881_credit",
        "description": "Compute 5-year IRS Form 8881 startup, contribution, and auto-enrollment tax credits (IRC Sec. 45E/45T).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "total_employees_5k_plus": {"type": "integer"},
                "nhce_count": {"type": "integer"},
                "eligible_startup_admin_costs": {"type": "number"},
                "employer_contributions_per_eligible": {"type": "number"},
                "plan_start_year": {"type": "integer"},
                "has_auto_enrollment": {"type": "boolean"},
            },
            "required": ["total_employees_5k_plus", "nhce_count", "eligible_startup_admin_costs"],
        },
    },
    {
        "name": "erisa_check_roth_catchup_2026",
        "description": "Check 2026 SECURE 2.0 Sec. 603 mandatory Roth catch-up compliance (IRC Sec. 414(v)(7)).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "age": {"type": "integer"},
                "prior_year_fica_wages": {"type": "number"},
                "pretax_catchup": {"type": "number"},
                "tax_year": {"type": "integer"},
            },
            "required": ["age", "prior_year_fica_wages", "pretax_catchup"],
        },
    },
    {
        "name": "erisa_evaluate_state_auto_ira",
        "description": "Evaluate 15-State mandatory Auto-IRA coverage and annual statutory penalty exposure.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "state_code": {"type": "string"},
                "employee_count": {"type": "integer"},
                "has_qualified_plan": {"type": "boolean"},
            },
            "required": ["state_code", "employee_count"],
        },
    },
]


def handle_rpc(rpc: Dict[str, Any]) -> Dict[str, Any]:
    rid = rpc.get("id")
    method = rpc.get("method")
    params = rpc.get("params") or {}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "erisa-rules-mcp", "version": "1.0.0", "rules_version": RULES_VERSION},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "erisa_calculate_form_8881_credit":
            res = calculate_form_8881_credits(**args)
        elif name == "erisa_check_roth_catchup_2026":
            res = audit_roth_catchup_2026(**args)
        elif name == "erisa_evaluate_state_auto_ira":
            res = evaluate_state_auto_ira(**args)
        else:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Unknown tool: {name}"}}
        return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="erisa-rules-mcp", description="Deterministic ERISA & SECURE 2.0 Rules CLI / MCP")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("demo", help="Run built-in Form 8881, Roth Catch-Up & IL Auto-IRA checks")
    sub.add_parser("mcp-stdio", help="Run stateless JSON-RPC 2.0 MCP server over stdio")

    p_f = sub.add_parser("form8881")
    p_f.add_argument("--employees", type=int, required=True)
    p_f.add_argument("--nhce", type=int, required=True)
    p_f.add_argument("--startup-costs", type=float, required=True)
    p_f.add_argument("--contrib", type=float, default=0.0)
    p_f.add_argument("--start-year", type=int, default=2026)

    p_s = sub.add_parser("state-ira")
    p_s.add_argument("--state", required=True)
    p_s.add_argument("--employees", type=int, required=True)
    p_s.add_argument("--has-plan", action="store_true")

    p_r = sub.add_parser("roth-catchup")
    p_r.add_argument("--age", type=int, required=True)
    p_r.add_argument("--prior-fica", type=float, required=True)
    p_r.add_argument("--pretax-catchup", type=float, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "demo":
        out = {
            "form_8881": calculate_form_8881_credits(25, 18, 5000.0, 1000.0, 2026, 2026, True),
            "roth_catchup": audit_roth_catchup_2026(56, 162000.0, 5000.0, 2026),
            "state_ira_il": evaluate_state_auto_ira("IL", 12, False),
        }
        print(json.dumps(out, indent=2))
        return 0
    if args.cmd == "form8881":
        print(json.dumps(calculate_form_8881_credits(args.employees, args.nhce, args.startup_costs, args.contrib, args.start_year), indent=2))
        return 0
    if args.cmd == "state-ira":
        print(json.dumps(evaluate_state_auto_ira(args.state, args.employees, args.has_plan), indent=2))
        return 0
    if args.cmd == "roth-catchup":
        print(json.dumps(audit_roth_catchup_2026(args.age, args.prior_fica, args.pretax_catchup), indent=2))
        return 0
    if args.cmd == "mcp-stdio":
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                rpc = json.loads(line)
                resp = handle_rpc(rpc)
            except Exception as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            print(json.dumps(resp), flush=True)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
