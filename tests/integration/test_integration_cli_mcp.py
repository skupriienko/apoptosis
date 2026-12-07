"""End-to-end integration tests for CLI and MCP stdio server."""
from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from codeorphan_deadcode_apoptosis.cli import main as cli_main
from codeorphan_deadcode_apoptosis.mcp_server import PROTOCOL_VERSION, run_stdio_server


def test_integration_cli_all_subcommands(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "app.py").write_text(
        "# APOPTOSIS: ttl=2027-01-01 owner=team reason=ok\n"
        "def main() -> int:\n"
        "    return 0\n",
        encoding="utf-8",
    )

    assert cli_main(["orphans", "--root", str(tmp_path)]) == 0
    out_orphans = json.loads(capsys.readouterr().out)
    assert out_orphans["dead_symbol_count"] == 0

    assert cli_main(["entropy", "--root", str(tmp_path)]) == 0
    out_entropy = json.loads(capsys.readouterr().out)
    assert out_entropy["status"] == "STABLE"

    assert cli_main(["thermal-death", "--root", str(tmp_path)]) == 0
    out_thermal = json.loads(capsys.readouterr().out)
    assert out_thermal["thermal_state"] == "ACTIVE"

    assert cli_main(["apoptosis", "--root", str(tmp_path), "--now-date", "2026-12-07"]) == 0
    out_apop = json.loads(capsys.readouterr().out)
    assert out_apop["passed"] is True

    assert cli_main(["audit", "--root", str(tmp_path), "--now-date", "2026-12-07"]) == 0
    out_audit = json.loads(capsys.readouterr().out)
    assert out_audit["overall_passed"] is True

    assert cli_main(["verify-license"]) == 0
    out_lic = json.loads(capsys.readouterr().out)
    assert out_lic["valid"] is True


def test_integration_cli_apoptosis_gate_fails_on_expired(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "expired.py").write_text(
        "# APOPTOSIS: ttl=2026-01-01 owner=team reason=old\n",
        encoding="utf-8",
    )
    rc = cli_main(["apoptosis", "--root", str(tmp_path), "--now-date", "2026-12-07"])
    assert rc == 1
    out = json.loads(capsys.readouterr().out)
    assert out["passed"] is False


def test_integration_mcp_stdio_protocol_and_tools(tmp_path: Path) -> None:
    (tmp_path / "svc.py").write_text(
        "# APOPTOSIS: ttl=2027-05-01 owner=svc reason=future\n"
        "def unused_helper() -> int:\n"
        "    return 7\n",
        encoding="utf-8",
    )
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "cda_scan_orphans", "arguments": {"root": str(tmp_path)}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "cda_full_audit", "arguments": {"root": str(tmp_path), "now_date": "2026-12-07"}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)

    responses = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(responses) == 5
    assert responses[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert responses[1]["result"] == {}
    assert len(responses[2]["result"]["tools"]) >= 4

    orphans_payload = json.loads(responses[3]["result"]["content"][0]["text"])
    assert orphans_payload["dead_symbol_count"] == 1

    audit_payload = json.loads(responses[4]["result"]["content"][0]["text"])
    assert audit_payload["overall_passed"] is False
