# Technical Specification — `apoptosis` (`v1.0.1`)

## 1. Purpose & Scope
`apoptosis` (formerly `codeorphan-deadcode-apoptosis`) is a zero-dependency Python static-analysis and repository-hygiene toolkit. It detects cross-module dead AST symbols, zombie CLI flags, unreferenced environment variables, Shannon architectural entropy drift, repository dormancy (thermal death), and expired `APOPTOSIS_TTL` deprecation markers.

## 2. Package Layout
- `src/apoptosis/__init__.py` — Public API exports (`__version__ = "1.0.1"`).
- `src/apoptosis/engine.py` — Core engines:
  - `scan_code_orphans(root, ignore_tests=True)`
  - `measure_entropy_delta(root, baseline_entropy=None, warn_delta=0.35, critical_delta=0.75)`
  - `evaluate_thermal_death(root, half_life_days=90.0, now_ts=None, write_tombstone=False)`
  - `evaluate_apoptosis_gate(root, now_date=None, warning_window_days=14)`
  - `run_full_audit(root, baseline_entropy=None, half_life_days=90.0, now_date=None, now_ts=None)`
- `src/apoptosis/models.py` — Typed result models.
- `src/apoptosis/cli.py` — CLI entrypoint (`apoptosis`) with subcommands: `orphans`, `entropy`, `thermal-death`, `apoptosis`, `audit`, `verify-license`.
- `src/apoptosis/mcp_server.py` — Stdio JSON-RPC 2.0 MCP server (`apoptosis-mcp`, `protocolVersion: "2026-07-28"`).
- `src/apoptosis/license_guard.py` — Offline Community Seed / commercial token verification.

## 3. Verification Contract
- Unit, integration, property, fuzz, and mutation tests in `tests/` (`pytest -q`).
- Runnable end-to-end verification in `examples/quickstart.py`.
