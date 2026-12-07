"""Fuzz and resilience tests for malformed inputs and oversized payloads."""
from __future__ import annotations

import io
import json
from pathlib import Path

from codeorphan_deadcode_apoptosis.engine import (
    evaluate_apoptosis_gate,
    measure_entropy_delta,
    scan_code_orphans,
)
from codeorphan_deadcode_apoptosis.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_malformed_python_and_env_files(tmp_path: Path) -> None:
    (tmp_path / "broken.py").write_text("def incomplete(:\n    pass\n", encoding="utf-8")
    (tmp_path / ".env").write_text("# comment\nINVALID_LINE_NO_EQ\nVALID_KEY=123\n", encoding="utf-8")

    orphans = scan_code_orphans(tmp_path)
    entropy = measure_entropy_delta(tmp_path)
    assert orphans["files_scanned"] == 0
    assert orphans["unreferenced_env_var_count"] == 1
    assert entropy["module_count"] == 0


def test_fuzz_malformed_apoptosis_markers(tmp_path: Path) -> None:
    (tmp_path / "weird.py").write_text(
        "# APOPTOSIS: ttl=not-a-date owner=x\n"
        "# APOPTOSIS: ttl=2026-99-99 owner=y\n"
        "# APOPTOSIS: ttl=2026-12-31\n",
        encoding="utf-8",
    )
    res = evaluate_apoptosis_gate(tmp_path, now_date="2026-12-07")
    assert len(res["markers"]) == 1
    assert res["markers"][0]["owner"] == "unassigned"


def test_fuzz_mcp_invalid_json_and_oversized_line() -> None:
    oversized = "{" + ("a" * (MAX_STDIN_LINE_BYTES + 16)) + "}\n"
    stdin = io.StringIO("{not-json\n" + oversized)
    stdout = io.StringIO()
    run_stdio_server(stdin=stdin, stdout=stdout)

    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 2
    assert lines[0]["error"]["code"] == -32700
    assert lines[1]["error"]["code"] == -32600
