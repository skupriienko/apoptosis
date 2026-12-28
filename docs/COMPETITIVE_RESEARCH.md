# apoptosis — Competitive Research (2024–2026)

## Executive Summary

Dead code, zombie CLI flags, unreferenced environment variables, and expired deprecation shims impose compounding maintenance costs—and increasingly waste expensive LLM context windows when AI coding agents parse bloated repositories. Existing tools target one slice: **`Uber Piranha`** (AST feature-flag rewriting), **`vulture`** (Python dead-code finder), **`LaunchDarkly` MCP / `bye-bye-flag`** (SaaS feature-flag sunsetting), and **Meta's `SCARF`** (internal dead-code automation). `apoptosis` (`v1.0.2`) occupies the **zero-dependency, offline Python hygiene-gate niche**, combining cross-module AST orphan/flag/env hunting, Shannon entropy drift, dormancy scoring, and `APOPTOSIS_TTL: YYYY-MM-DD` enforcement with a `2026-07-28` stdio MCP server.

## Key Research & Ecosystem Findings (Cited)

1. **Automated Feature-Flag Sunsetting (`Uber Piranha`):** Open-source AST transformation tool designed to automatically remove stale feature-flag conditionals across Java, Swift, Kotlin, Python, and Go (<https://github.com/uber/piranha>).
2. **Python Dead-Code Scanning (`jendrikseipp/vulture`):** Popular open-source static analyzer finding unused classes, functions, variables, and imports in Python codebases (<https://github.com/jendrikseipp/vulture>).
3. **Agentic Flag Cleanup (`LaunchDarkly` MCP & `bye-bye-flag`):** Modern platforms pair feature-flag telemetry (100% or 0% rollout for 30+ days) with MCP servers and isolated git worktrees so coding agents open cleanup PRs automatically (<https://launchdarkly.com/>).
4. **Compounding Context Costs for AI Coding Agents:** Dead branches, zombie CLI flags, and unreferenced env vars inflate repository size and dilute LLM reasoning attention during automated refactoring.
5. **Explicit Lifespan Tagging (`APOPTOSIS_TTL`):** Industry best practices recommend tagging temporary shims and flags with explicit expiration dates at creation time so automated CI gates prevent silent permanence.
6. **Information-Theoretic Entropy Drift:** Tracking normalized Shannon entropy across module symbol distributions detects gradual architectural sprawl before codebases collapse into unmaintainable god modules.

## Competitor & Adjacent Ecosystem Profiles

### 1. `uber/piranha`
- **Stack:** Multi-language AST rewriting toolkit (Rust/Tree-sitter core with Python bindings, Java, Swift, Kotlin, Go).
- **Strengths:** Automated *deletion* and rewriting of stale feature-flag `if/else` branches and related tests once a flag is fully rolled out.
- **Weaknesses:** Specialized in feature-flag rewriting; does not measure Shannon entropy drift, repository dormancy (`thermal-death`), zombie `argparse` flags, or unreferenced `os.getenv` keys.

### 2. `jendrikseipp/vulture`
- **Stack:** Pure Python static AST analyzer.
- **Strengths:** Lightweight, widely adopted Python dead-code detector with confidence scoring and whitelist support for frameworks.
- **Weaknesses:** Focuses on unused Python identifiers only; does not track `APOPTOSIS_TTL` removal deadlines, Shannon entropy drift, dormancy half-life decay, or expose a stdio MCP server.

### 3. `LaunchDarkly` MCP & `bye-bye-flag`
- **Stack:** Managed feature-flag platform (`LaunchDarkly`) + MCP server / PostHog-connected cleanup CLI (`bye-bye-flag`).
- **Strengths:** Connects live production rollout telemetry directly to PR generation for stale flags.
- **Weaknesses:** Requires external SaaS flag providers and live telemetry APIs; not a zero-dependency offline Python repository hygiene gate.

### 4. Meta `SCARF` (Conceptual Reference)
- **Stack:** Internal large-scale automated dead-code elimination system at Meta.
- **Strengths:** Demonstrated the value of continuous, automated dead-code cleanup backed by production usage signals and incremental PRs.
- **Weaknesses:** Proprietary internal system unavailable for standalone open-source adoption.

## Competitive Comparison Matrix (8 Dimensions)

| Dimension | `apoptosis` | `uber/piranha` | `vulture` | `LaunchDarkly` MCP |
| :--- | :---: | :---: | :---: | :---: |
| **1. Runtime Footprint** | Zero deps (Python 3.11+) | Polyglot AST / Tree-sitter | Lightweight Python | SaaS + MCP |
| **2. Offline Privacy (Zero Egress)** | 100% local | 100% local | 100% local | Cloud telemetry |
| **3. AST Orphan + CLI Flag + Env** | Built-in (`scan_code_orphans`) | Flags only | Identifiers only | Flags only |
| **4. Shannon Entropy Drift** | Built-in (`measure_entropy_delta`) | None | None | None |
| **5. Dormancy / Thermal Death** | Built-in (`evaluate_thermal_death`) | None | None | None |
| **6. `APOPTOSIS_TTL` Expiry Gate** | Built-in (`YYYY-MM-DD`) | Via flag state | None | Provider lifecycle |
| **7. Automated AST Code Rewriting** | No (detection/gate) | Yes (core feature) | No (detection) | Via AI agent PRs |
| **8. Built-In Stdio MCP Server** | Native (`2026-07-28`) | None | None | Native |

## When Competitors Are Strictly Superior

- **Choose `uber/piranha`** when you want automated multi-language AST rewriting that deletes stale feature-flag conditionals across Python, Java, Swift, Kotlin, and Go.
- **Choose `LaunchDarkly` MCP** when your flags live inside a managed SaaS provider and you want live rollout telemetry (0%/100%) driving cleanup PRs.
- **Choose `vulture`** when you only want simple unused-identifier warnings with mature community whitelists for frameworks like Flask or Django.
- **Choose runtime coverage (`coverage.py`)** when auditing dynamically dispatched plugin systems loaded purely via string reflection.

## Architectural Deep-Dive: Four Orthogonal Hygiene Signals

Relying solely on unused-function warnings leaves major technical debt invisible. `apoptosis` combines four complementary signals inside `run_full_audit()`:
1. **Cross-Module Orphans (`scan_code_orphans`):** Catches unused functions/classes alongside zombie `argparse` flags and dead `os.getenv` keys.
2. **Entropy Drift (`measure_entropy_delta`):** Measures normalized Shannon entropy across module symbol distributions against a baseline.
3. **Thermal Death (`evaluate_thermal_death`):** Uses exponential half-life decay to score repository dormancy and optionally emit tombstones.
4. **TTL Gate (`evaluate_apoptosis_gate`):** Fails closed when `APOPTOSIS_TTL: YYYY-MM-DD` markers expire past `--now-date`.

## Threat Model & Non-Goals

- **In Scope:** Static detection of orphaned Python definitions, zombie `argparse` flags, unreferenced `os.getenv` keys, Shannon entropy drift, dormancy decay, and expired `APOPTOSIS_TTL` markers.
- **Out of Scope:** Runtime coverage profiling for reflection-heavy plugin frameworks, live SaaS feature-flag telemetry, and automated multi-language AST code deletion.

## Adoption & Integration Checklist

1. Install `apoptosis` (`pip install -e . --no-build-isolation --no-deps`, zero runtime deps).
2. Run `python examples/quickstart.py` to exercise orphan, entropy, and TTL checks locally.
3. Add `APOPTOSIS_TTL: YYYY-MM-DD` comments to temporary deprecation shims and migration wrappers.
4. Run `apoptosis audit .` in CI/CD to aggregate all four hygiene checks deterministically.
5. Pass explicit `--now-date YYYY-MM-DD` in regression tests to avoid wall-clock flakiness.
6. Register `apoptosis-mcp` (`MCP 2026-07-28`) so AI coding agents prune dead code before refactors.

## Frequently Asked Architectural Questions

- **Does `apoptosis` delete files or rewrite code automatically?** No. It is a deterministic detection and CI gating engine; humans or refactoring agents approve deletions.
- **Why does `evaluate_apoptosis_gate` take `--now-date`?** Explicit dates keep CI tests and audit reproductions 100% deterministic across timezones and days.
- **Will it flag dynamic plugin entrypoints?** Static AST reachability may flag functions invoked solely via string reflection; pair with runtime coverage for reflection-heavy plugins.
- **Why zero runtime dependencies?** Pure Python `>=3.11` installs instantly inside ephemeral sandboxes and air-gapped CI runners.
- **What MCP protocol version is supported?** `apoptosis-mcp` implements stdio JSON-RPC 2.0 (`2026-07-28`).

## Evidence Notes & Methodology

- Comparisons cite public repositories (`uber/piranha`, `jendrikseipp/vulture`) and official `LaunchDarkly` documentation.
- Local API symbols and CLI subcommands match `src/apoptosis/` and `pyproject.toml` (`v1.0.2`).
- No speculative debt-reduction percentages or unverified benchmarks are claimed.

## Technical Debt Removal Workflow

1. **Tag Temporary Code Early:** Annotate shims and migration wrappers with `APOPTOSIS_TTL: YYYY-MM-DD`.
2. **Detect Orphans Continuously:** Run `apoptosis orphans .` to catch unused functions, classes, `argparse` flags, and `os.getenv` keys.
3. **Track Entropy Drift:** Baseline normalized Shannon entropy with `apoptosis entropy . --baseline 1.0`.
4. **Score Dormancy:** Identify abandoned repositories or subpackages using `apoptosis thermal-death .`.
5. **Enforce Deadlines in CI:** Run `apoptosis apoptosis . --now-date YYYY-MM-DD` and fail builds on expired TTLs.
6. **Review Deletions Explicitly:** Funnel cleanup diffs through human PR review before merging.

## Research Limitations & Future Work

- **Dynamic Reflection:** Entrypoints loaded exclusively via string lookup (`importlib` / `getattr`) may require explicit allowlists or runtime coverage pairing.
- **Python-Only AST Pass:** `scan_code_orphans()` targets Python; TypeScript, Go, or Rust repos require language-specific dead-code tools.
- **Non-Destructive by Design:** `apoptosis` detects and gates technical debt without automatically deleting source files.
- **Provider Telemetry:** Connecting live rollout percentages (0%/100%) remains the strength of platforms like `LaunchDarkly`.

## Ecosystem Selection Summary

- **`uber/piranha`**: Best for automated multi-language AST rewriting of stale feature-flag branches.
- **`jendrikseipp/vulture`**: Best lightweight Python detector for unused identifiers with framework whitelists.
- **`LaunchDarkly` MCP**: Best for telemetry-driven flag sunsetting inside a managed feature-flag platform.
- **`apoptosis`**: Best zero-dependency Python CI/CD and MCP gate combining orphans, CLI/env flags, entropy, dormancy, and TTLs.

## Verified Primary Sources (2024–2026)

1. **`uber/piranha`** (Automated stale feature-flag AST rewriting) — <https://github.com/uber/piranha>
2. **`jendrikseipp/vulture`** (Python dead-code static analyzer) — <https://github.com/jendrikseipp/vulture>
3. **`LaunchDarkly` Feature Flag Lifecycle & MCP** — <https://launchdarkly.com/>
4. **Python `ast` Module** (Standard library AST parsing) — <https://docs.python.org/3/library/ast.html>
5. **Hypothesis** (Property-based testing used in `tests/`) — <https://hypothesis.readthedocs.io/>
6. **Shannon Entropy** (Information-theoretic basis for `measure_entropy_delta`) — <https://en.wikipedia.org/wiki/Entropy_(information_theory)>

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, and MCP configuration
- [ARCHITECTURE.md](ARCHITECTURE.md) — System topology, module breakdown, and AIAG-VDA FMEA
- [spec.md](spec.md) — Full module and verification contract
