# codeorphan-deadcode-apoptosis

Zero-dependency Python 3.11+ static-analysis and lifecycle-hygiene toolkit consolidating four BWI concepts into one deterministic CLI and MCP server:

1. **CodeOrphan (#166)**: Cross-module dead AST symbol hunter, zombie CLI flag detector (`argparse`/`click`), and unreferenced `.env` variable scanner.
2. **Entropy.dev (#165)**: Shannon structural architecture drift delta ($H = -\sum p_i \log_2 p_i$) across module symbol and import distributions.
3. **Thermal Death (#130)**: Dormant repository cooling scorer ($e^{-\lambda t}$) and deterministic SHA-256 archival tombstone manifest generator.
4. **Apoptoza (#161)**: Programmed TTL deprecation and self-pruning marker gate (`# APOPTOSIS: ttl=YYYY-MM-DD owner=... reason="..."`).

## Installation & Verification

No third-party runtime dependencies (`dependencies = []`, Python `>=3.11`).

```bash
PYTHONPATH=src pytest -W error
ruff check .
mypy --strict src
```

## CLI Usage

```bash
# 1. Hunt dead AST symbols, zombie CLI flags, and unreferenced env vars
codeorphan-deadcode-apoptosis orphans --root .

# 2. Measure Shannon structural entropy and drift delta
codeorphan-deadcode-apoptosis entropy --root . --baseline-entropy 1.25

# 3. Evaluate repository dormancy and generate tombstone manifest
codeorphan-deadcode-apoptosis thermal-death --root . --half-life-days 90

# 4. Enforce programmed TTL apoptosis markers
codeorphan-deadcode-apoptosis apoptosis --root . --now-date 2026-12-07

# 5. Combined audit report
codeorphan-deadcode-apoptosis audit --root .
```

## MCP Server (Protocol `2026-07-28`)

Start the stdio JSON-RPC 2.0 server (with 4 MiB line guard):

```bash
codeorphan-deadcode-apoptosis-mcp
```

Tools: `cda_scan_orphans`, `cda_entropy_delta`, `cda_thermal_death`, `cda_apoptosis_gate`, `cda_full_audit`, `cda_verify_license`.

## Licensing

Open-Core Dual-Contour Model: **Apache-2.0** ([`LICENSE`](LICENSE)) for the core CLI and analysis engines, plus **Common Paper Software License Agreement v1.0** ([`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md)) for enterprise CI/CD fleets (`>=200` employees or `>=$10M` revenue).
