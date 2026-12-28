# apoptosis — Architecture

`apoptosis` (`v1.0.2`) is a zero-dependency Python `>=3.11` static hygiene and technical-debt elimination gate. It detects cross-module AST orphans, zombie `argparse` CLI flags, unreferenced `os.getenv` keys, Shannon architectural entropy drift, dormant repositories (`thermal-death`), and expired `APOPTOSIS_TTL: YYYY-MM-DD` removal deadlines—exposed via CLI (`apoptosis`) and stdio MCP (`apoptosis-mcp`, `2026-07-28`).

## System Topology & Dataflow

```text
+-------------------------------------------------------------------------+
|              Caller: Developer / CI Gate / AI Coding Agent              |
|  `apoptosis orphans | entropy | thermal-death | apoptosis | audit`      |
|  `apoptosis verify-license` | `apoptosis-mcp` (MCP 2026-07-28)          |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                      src/apoptosis/models.py                            |
|   Typed reports for orphan symbols, entropy drift, dormancy & TTL       |
+------------------------------------+------------------------------------+
                                     |
        +----------------------------+----------------------------+
        |                            |                            |
        v                            v                            v
+------------------+      +---------------------+      +------------------+
|  engine.py:      |      |  engine.py:         |      |  engine.py:      |
|  Orphan Hunter   |      |  Entropy & Dormancy |      |  TTL Gate        |
|  - scan_code_    |      |  - measure_entropy_ |      |  - evaluate_     |
|    orphans()     |      |    delta()          |      |    apoptosis_    |
|  (funcs, classes,|      |  - evaluate_        |      |    gate()        |
|   argparse flags,|      |    thermal_death()  |      |  APOPTOSIS_TTL:  |
|   os.getenv keys)|      |  (Shannon + decay)  |      |  YYYY-MM-DD      |
+--------+---------+      +----------+----------+      +--------+---------+
         |                           |                          |
         +-------------+-------------+-------------+------------+
                       |                           |
                       v                           v
             +-----------------------------------------------+
             |  run_full_audit() Aggregated Receipt          |
             |  cli.py (6 cmds) & mcp_server.py (MCP stdio)  |
             +-----------------------------------------------+
```

## Module Breakdown

### 1. `src/apoptosis/models.py` — Typed Data Models
- Holds structured dataclass outputs for orphan findings, Shannon entropy deltas, thermal-death dormancy scores, TTL violations, and full aggregated audit reports.

### 2. `src/apoptosis/engine.py` — Four Hygiene & Sunset Gates
- **`scan_code_orphans(root)`**: Performs a cross-module Python AST reachability pass to detect unused functions and classes, zombie `argparse` CLI flags, and unreferenced `os.getenv` environment variable keys.
- **`measure_entropy_delta(root, baseline_entropy)`**: Computes normalized Shannon entropy across module symbol distributions and compares it against a baseline to flag architectural scatter.
- **`evaluate_thermal_death(root)`**: Scores repository dormancy using exponential half-life decay and supports optional tombstone generation for abandoned repos.
- **`evaluate_apoptosis_gate(root, now_date)`**: Scans for `APOPTOSIS_TTL: YYYY-MM-DD` markers and fails closed when deprecation shims or temporary flags pass their scheduled removal date.
- **`run_full_audit(root)`**: Aggregates all four gates into one deterministic audit report.

### 3. `src/apoptosis/cli.py` and `src/apoptosis/mcp_server.py`
- **`apoptosis`**: 6 CLI subcommands (`orphans`, `entropy`, `thermal-death`, `apoptosis`, `audit`, `verify-license`).
- **`apoptosis-mcp`**: Zero-dependency stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`) exposing all hygiene checks to AI coding agents.

## CLI Subcommand Surface

| Subcommand | Purpose | Example |
| :--- | :--- | :--- |
| `orphans` | Cross-module AST orphan, CLI flag, and env-var scan | `apoptosis orphans .` |
| `entropy` | Measure normalized Shannon entropy delta vs baseline | `apoptosis entropy . --baseline 1.0` |
| `thermal-death` | Score repository dormancy & optional tombstoning | `apoptosis thermal-death .` |
| `apoptosis` | Enforce `APOPTOSIS_TTL: YYYY-MM-DD` deadlines | `apoptosis apoptosis . --now-date 2026-12-08` |
| `audit` | Run all four gates in one pass | `apoptosis audit .` |
| `verify-license` | Verify local license status | `apoptosis verify-license` |

## Design Invariants

- **Zero Runtime Dependencies:** Built exclusively on Python `>=3.11` standard library (`dependencies = []`) for instant CI/CD adoption.
- **Static AST Inspection:** Never executes target repository code during orphan or TTL scanning.
- **Deterministic Date Evaluation:** `evaluate_apoptosis_gate(..., now_date="YYYY-MM-DD")` accepts an explicit date so CI tests remain deterministic and reproducible.
- **Strict Type Safety:** Enforced via `mypy --strict`, `ruff` (line-length 100), and `pytest -W error`.

## Verification & Quality Gates

- `pytest -W error` (configured in `pyproject.toml`, `testpaths = ["tests"]`, Hypothesis property testing).
- `ruff check src tests` (Python 3.11 target).
- `mypy --strict src/apoptosis`.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Potential Effect | Severity (1-10) | Mitigation |
| :--- | :--- | :--- | :---: | :--- |
| **FM-01** | Dead code & zombie flags linger | Context bloat & slower refactors | 7 | `scan_code_orphans()` catches unused symbols/flags/envs |
| **FM-02** | Expired deprecation shim forgotten | Permanent legacy tech debt | 8 | `evaluate_apoptosis_gate()` enforces `APOPTOSIS_TTL` |
| **FM-03** | Architectural entropy creeps upward | Sprawl across modules | 7 | `measure_entropy_delta()` flags drift vs baseline |
| **FM-04** | Dynamic plugin looks unused statically | False-positive orphan flag | 6 | Documented in `When NOT to Use`; pair w/ coverage |
| **FM-05** | Non-deterministic wall-clock test | Flaky CI TTL checks | 6 | Explicit `--now-date YYYY-MM-DD` parameter |
| **FM-06** | Executing untrusted repo to scan it | Host compromise | 10 | Pure static AST parsing; zero code execution |
| **FM-07** | Abandoned repo left unmarked | Maintainer confusion | 5 | `evaluate_thermal_death()` scores dormancy + tombstone |

## Operational Boundaries

- **Best Fit:** Automated Python CI/CD hygiene checks, deprecation TTL enforcement, and AI agent pre-refactor dead-code discovery.
- **Not a Replacement For:** Runtime coverage profiling on dynamically reflected plugin frameworks loaded exclusively via string lookup.

## Python Package Entrypoints

- `apoptosis = "apoptosis.cli:main"` — CLI entrypoint (`pyproject.toml`).
- `apoptosis-mcp = "apoptosis.mcp_server:main"` — Stdio MCP server entrypoint (`pyproject.toml`).
- `apoptosis = ["py.typed"]` — PEP 561 typed package marker.
- `requires-python = ">=3.11"` with `dependencies = []`.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, and MCP configuration
- [spec.md](spec.md) — Full module and verification contract
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Ecosystem research, competitor profiles, and primary citations
