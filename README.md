# apoptosis

[![CI](https://github.com/skupriienko/apoptosis/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/apoptosis/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-1.0.1-blue.svg)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)

> Stop shipping dead code, zombie CLI flags, and expired deprecation shims: cross-module AST orphan hunter, Shannon entropy drift detector, dormancy tombstoner, and TTL apoptosis gate.

## The Problem

Dead symbols, zombie CLI flags, unreferenced environment variables, and forgotten deprecation shims accumulate silently in Python repositories until CI slows down, refactors break, and AI agents waste context windows on dead code.

Dead symbols, zombie CLI flags, unreferenced environment variables, and forgotten deprecation shims accumulate silently in Python repositories until CI slows down and refactors break. `apoptosis` catches orphaned definitions across modules, measures Shannon architectural entropy drift, flags dormant repositories, and enforces `APOPTOSIS_TTL` removal deadlines before legacy code calcifies.

## Installation

```bash
pip install -e . --no-build-isolation --no-deps
```

## Quickstart

Run the verified end-to-end example:

```bash
python examples/quickstart.py
```

```python
from apoptosis import scan_code_orphans, measure_entropy_delta, evaluate_apoptosis_gate

orphans = scan_code_orphans(".")
entropy = measure_entropy_delta(".", baseline_entropy=1.0)
ttl = evaluate_apoptosis_gate(".", now_date="2026-12-08")
```

## CLI & MCP Usage

```bash
apoptosis orphans .
apoptosis entropy . --baseline 1.0
apoptosis apoptosis . --now-date 2026-12-08
apoptosis audit .
```

Stdio MCP server (`protocolVersion: 2026-07-28`):

```json
{
  "mcpServers": {
    "apoptosis": {
      "command": "apoptosis-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`engine.py` & `models.py`**:
  - `scan_code_orphans` — Cross-module AST reachability pass for unused functions/classes, zombie `argparse` flags, and unreferenced `os.getenv` keys.
  - `measure_entropy_delta` — Computes normalized Shannon entropy across module symbol distributions against a baseline.
  - `evaluate_thermal_death` — Scores repository dormancy with exponential half-life decay and optional tombstone generation.
  - `evaluate_apoptosis_gate` & `run_full_audit` — Enforces `APOPTOSIS_TTL: YYYY-MM-DD` markers and aggregates all four gates.
- **`cli.py` & `mcp_server.py`**: 6 CLI subcommands (`orphans`, `entropy`, `thermal-death`, `apoptosis`, `audit`, `verify-license`) and stdio MCP server (`protocolVersion: 2026-07-28`).

See [`docs/spec.md`](docs/spec.md) for the full module and verification contract.

## Competitive Comparison Matrix

| Capability | `apoptosis` | `Uber Piranha` | `LaunchDarkly` MCP | `vulture` |
| :--- | :--- | :--- | :--- | :--- |
| Cross-module AST orphan + CLI/env flags | Built-in | Feature flags only | Flag cleanup only | Unused code only |
| Shannon entropy drift + dormancy score | Built-in | None | None | None |
| `APOPTOSIS_TTL: YYYY-MM-DD` gate | Built-in | Flag expiry | Provider lifecycle | None |
| Zero runtime deps + stdio MCP | Yes (`apoptosis-mcp`) | Multi-lang CLI | SaaS + MCP | Python CLI |

## When NOT to Use

Do not use `apoptosis` as a replacement for runtime coverage profiling on dynamically dispatched plugin frameworks where entrypoints are loaded exclusively via string reflection at runtime without static registration.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use. See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md).
