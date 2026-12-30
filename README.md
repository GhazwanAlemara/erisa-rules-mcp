# erisa-rules-mcp — Open-Source Deterministic ERISA & SECURE 2.0 Rules Engine

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Zero Runtime Dependencies](https://img.shields.io/badge/runtime_deps-0-green.svg)](pyproject.toml)

**Zero-PII, zero-dependency Python CLI and local stdio MCP server encoding IRS Notice 2025-67 limits, Form 8881 tax credit schedules, 2026 SECURE 2.0 Sec. 603 Roth Catch-Up rules, and the 15-State Auto-IRA penalty matrix.**

---

## Quickstart

```bash
pip install https://github.com/GhazwanAlemara/erisa-rules-mcp/releases/download/v1.0.0/erisa_rules_mcp-1.0.0-py3-none-any.whl
erisa-rules-mcp demo
erisa-rules-mcp form8881 --employees 25 --nhce 18 --startup-costs 5000 --contrib 1000
erisa-rules-mcp state-ira --state IL --employees 12
erisa-rules-mcp roth-catchup --age 56 --prior-fica 162000 --pretax-catchup 5000
# Or run from source:
PYTHONPATH=src python -m unittest discover -s tests -v
```

### Wire into Claude Desktop / Cursor (`mcp.json`)

```json
{
  "mcpServers": {
    "erisa-rules": {
      "command": "python",
      "args": ["-m", "erisa_rules_mcp.cli", "mcp-stdio"]
    }
  }
}
```

---

## Need Zero-Upload Census Scrubbing & White-Label CPA PDF Workpapers?

This repository intentionally ships **only deterministic statutory math** — zero PII storage, zero client workspaces, zero PDF generators.

For full CPA & TPA production workflows, use the hosted platform at [https://erisaledger.com](https://erisaledger.com):

| Plan | Price | Scope |
| :--- | :--- | :--- |
| **Free Benchmark** | **$0** | 3 client CSV files processed locally in browser |
| **Pay-Per-Audit** | **$79 / file** | White-label PDF workpaper & Form 8881 schedule |
| **Firm Pro** | **$299 / mo** | Up to 50 client audits/month, firm branding |
| **TPA Scale** | **$799 / mo** | Unlimited clients + authenticated Remote MCP API |
| **TPA Volume** | **$2,500 / mo** | High-volume multi-plan batch auditing + dedicated SLA |

---

## License

Apache License 2.0 (`LICENSE`). Copyright 2026 Data Genius LLC.
