---
name: codeorphan-deadcode-apoptosis
description: Zero-dependency dead AST symbol, zombie CLI flag, unreferenced env-var hunter, Shannon structural entropy delta, thermal-death repo tombstoner, and programmed TTL apoptosis gate.
---

# codeorphan-deadcode-apoptosis

Use this skill when auditing Python repositories for dead code, architectural entropy drift, dormant repository thermal death, or expired TTL deprecation markers.

## Capabilities

1. **CodeOrphan (`orphans`)**: Cross-module AST symbol reachability, zombie `argparse`/`click` CLI flags, and unreferenced `.env` variables.
2. **Entropy.dev (`entropy`)**: Shannon structural entropy ($H = -\sum p_i \log_2 p_i$) and baseline-vs-current architectural drift delta.
3. **Thermal Death (`thermal-death`)**: Exponential cooling heat score and archival tombstone manifest for dormant repositories.
4. **Apoptoza (`apoptosis`)**: Programmed TTL deprecation marker (`# APOPTOSIS: ttl=YYYY-MM-DD`) enforcement gate.

## CLI Usage

```bash
codeorphan-deadcode-apoptosis orphans --root /path/to/repo
codeorphan-deadcode-apoptosis entropy --root /path/to/repo --baseline-entropy 1.5
codeorphan-deadcode-apoptosis thermal-death --root /path/to/repo --half-life-days 90
codeorphan-deadcode-apoptosis apoptosis --root /path/to/repo --now-date 2026-12-07
codeorphan-deadcode-apoptosis audit --root /path/to/repo
```

## MCP Server

Run `codeorphan-deadcode-apoptosis-mcp` over stdio (JSON-RPC 2.0, MCP `2026-07-28`, 4 MiB guard).
Exposed tools: `cda_scan_orphans`, `cda_entropy_delta`, `cda_thermal_death`, `cda_apoptosis_gate`, `cda_full_audit`, `cda_verify_license`.
