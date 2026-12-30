# AGENTS.md — Guide for AI Coding Agents

1. Zero runtime dependencies (Python `>=3.10` stdlib only).
2. Never add PII storage, network telemetry, or SSN parsing here — this companion package is pure deterministic math.
3. Verify before PR: `PYTHONPATH=src python -m unittest discover -s tests -v`.
