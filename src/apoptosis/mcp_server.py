"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28)."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    evaluate_apoptosis_gate,
    evaluate_thermal_death,
    measure_entropy_delta,
    run_full_audit,
    scan_code_orphans,
)
from .license_guard import verify_license_token

SERVER_NAME = "apoptosis-mcp"
SERVER_VERSION = "1.0.2"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "cda_scan_orphans",
        "description": "Hunt cross-module dead AST symbols, zombie CLI flags, and unreferenced .env variables.",
        "inputSchema": {
            "type": "object",
            "required": ["root"],
            "properties": {
                "root": {"type": "string"},
                "ignore_tests": {"type": "boolean"},
            },
        },
    },
    {
        "name": "cda_entropy_delta",
        "description": "Compute Shannon structural architecture entropy H = -sum(p_i * log2(p_i)) and drift delta.",
        "inputSchema": {
            "type": "object",
            "required": ["root"],
            "properties": {
                "root": {"type": "string"},
                "baseline_entropy": {"type": "number"},
                "warn_delta": {"type": "number"},
                "critical_delta": {"type": "number"},
            },
        },
    },
    {
        "name": "cda_thermal_death",
        "description": "Evaluate repository dormancy cooling score and generate SHA-256 archival tombstone manifest.",
        "inputSchema": {
            "type": "object",
            "required": ["root"],
            "properties": {
                "root": {"type": "string"},
                "half_life_days": {"type": "number"},
                "now_ts": {"type": "number"},
                "write_tombstone": {"type": "boolean"},
            },
        },
    },
    {
        "name": "cda_apoptosis_gate",
        "description": "Scan Python files for programmed TTL deprecation/self-pruning markers and enforce gate.",
        "inputSchema": {
            "type": "object",
            "required": ["root"],
            "properties": {
                "root": {"type": "string"},
                "now_date": {"type": "string"},
                "warning_window_days": {"type": "integer"},
            },
        },
    },
    {
        "name": "cda_full_audit",
        "description": "Run combined CodeOrphan, Entropy.dev, Thermal Death, and Apoptoza audit.",
        "inputSchema": {
            "type": "object",
            "required": ["root"],
            "properties": {
                "root": {"type": "string"},
                "baseline_entropy": {"type": "number"},
                "half_life_days": {"type": "number"},
                "now_date": {"type": "string"},
            },
        },
    },
    {
        "name": "cda_verify_license",
        "description": "Verify Community Seed or commercial HMAC-SHA256 license token.",
        "inputSchema": {
            "type": "object",
            "properties": {"token": {"type": "string"}},
        },
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "cda_scan_orphans":
        return scan_code_orphans(
            str(args["root"]),
            ignore_tests=bool(args.get("ignore_tests", True)),
        )
    if name == "cda_entropy_delta":
        raw_base = args.get("baseline_entropy")
        return measure_entropy_delta(
            str(args["root"]),
            baseline_entropy=float(raw_base) if raw_base is not None else None,
            warn_delta=float(args.get("warn_delta", 0.35)),
            critical_delta=float(args.get("critical_delta", 0.75)),
        )
    if name == "cda_thermal_death":
        raw_now = args.get("now_ts")
        return evaluate_thermal_death(
            str(args["root"]),
            half_life_days=float(args.get("half_life_days", 90.0)),
            now_ts=float(raw_now) if raw_now is not None else None,
            write_tombstone=bool(args.get("write_tombstone", False)),
        )
    if name == "cda_apoptosis_gate":
        raw_date = args.get("now_date")
        return evaluate_apoptosis_gate(
            str(args["root"]),
            now_date=str(raw_date) if raw_date is not None else None,
            warning_window_days=int(args.get("warning_window_days", 14)),
        )
    if name == "cda_full_audit":
        raw_base = args.get("baseline_entropy")
        raw_date = args.get("now_date")
        return run_full_audit(
            str(args["root"]),
            baseline_entropy=float(raw_base) if raw_base is not None else None,
            half_life_days=float(args.get("half_life_days", 90.0)),
            now_date=str(raw_date) if raw_date is not None else None,
        )
    if name == "cda_verify_license":
        raw_tok = args.get("token")
        return verify_license_token(str(raw_tok) if raw_tok is not None else None)
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
