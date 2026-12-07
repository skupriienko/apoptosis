# codeorphan-deadcode-apoptosis

[![CI](https://github.com/skupriienko/codeorphan-deadcode-apoptosis/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/codeorphan-deadcode-apoptosis/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency cross-module dead AST symbol, zombie CLI flag, and unreferenced env-var hunter; Shannon structural entropy drift detector; thermal-death tombstoner; and TTL apoptosis gate.

## Why It Exists

Dead symbols, forgotten CLI flags, orphaned `.env` variables, and expired deprecation markers silently bloat codebases and confuse AI agents. `codeorphan-deadcode-apoptosis` combines AST reachability analysis, Shannon entropy drift tracking, repository thermal-death scoring, and programmed TTL apoptosis gates.

## First-Principles Architecture

- **`engine.py` & `models.py`**:
  - `scan_code_orphans` — Cross-module dead AST symbol hunter, zombie CLI flag detector, and unreferenced `.env` variable scanner.
  - `measure_entropy_delta` — Shannon structural architecture drift delta (`H = -sum(p_i * log2(p_i))`) across symbol and import distributions.
  - `evaluate_thermal_death` — Dormant repository cooling scorer (`e^(-lambda * t)`) and SHA-256 archival tombstone manifest generator.
  - `evaluate_apoptosis_gate` — Programmed TTL deprecation gate (`# APOPTOSIS: ttl=YYYY-MM-DD owner=... reason="..."`).
  - `run_full_audit` — Unified codebase lifecycle-hygiene report.
- **`cli.py` & `mcp_server.py`**: 6 CLI subcommands (`orphans`, `entropy`, `thermal-death`, `apoptosis`, `audit`, `verify-license`) and 6 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/codeorphan-deadcode-apoptosis.git"
```

## CLI Quickstart

```bash
codeorphan-deadcode-apoptosis orphans --root .
codeorphan-deadcode-apoptosis apoptosis --root . --today 2026-12-01
codeorphan-deadcode-apoptosis audit --root .
```

## Python API Quickstart

```python
from codeorphan_deadcode_apoptosis import evaluate_apoptosis_gate, run_full_audit

audit = run_full_audit(".")
gate = evaluate_apoptosis_gate(".", today="2026-12-01")
```

## MCP Server Configuration

Add `codeorphan-deadcode-apoptosis-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "codeorphan-deadcode-apoptosis": {
      "command": "codeorphan-deadcode-apoptosis-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
