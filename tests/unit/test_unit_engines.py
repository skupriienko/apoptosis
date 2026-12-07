"""Unit tests for all four consolidated engines and license guard."""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from codeorphan_deadcode_apoptosis.engine import (
    evaluate_apoptosis_gate,
    evaluate_thermal_death,
    measure_entropy_delta,
    scan_code_orphans,
)
from codeorphan_deadcode_apoptosis.license_guard import issue_offline_token, verify_license_token


def test_scan_code_orphans_detects_dead_symbol_zombie_flag_and_env(tmp_path: Path) -> None:
    (tmp_path / "mod_a.py").write_text(
        "import argparse\n"
        "import os\n\n"
        "def alive_helper() -> str:\n"
        "    return os.getenv('USED_ENV', 'ok')\n\n"
        "def orphan_fn() -> int:\n"
        "    return 42\n\n"
        "def build_cli() -> None:\n"
        "    p = argparse.ArgumentParser()\n"
        "    p.add_argument('--active-flag', action='store_true')\n"
        "    p.add_argument('--zombie-flag', action='store_true')\n"
        "    args = p.parse_args()\n"
        "    if args.active_flag:\n"
        "        alive_helper()\n",
        encoding="utf-8",
    )
    (tmp_path / "mod_b.py").write_text(
        "from mod_a import alive_helper, build_cli\n\n"
        "def main() -> None:\n"
        "    alive_helper()\n"
        "    build_cli()\n",
        encoding="utf-8",
    )
    (tmp_path / ".env.example").write_text(
        "USED_ENV=1\nGHOST_ENV_KEY=unused\n",
        encoding="utf-8",
    )

    res = scan_code_orphans(tmp_path)
    dead_names = {d["name"] for d in res["dead_symbols"]}
    zombie_flags = {z["flag"] for z in res["zombie_flags"]}
    env_names = {e["name"] for e in res["unreferenced_env_vars"]}

    assert dead_names == {"orphan_fn"}
    assert zombie_flags == {"--zombie-flag"}
    assert env_names == {"GHOST_ENV_KEY"}


def test_scan_code_orphans_respects_all_exports(tmp_path: Path) -> None:
    (tmp_path / "public_api.py").write_text(
        "__all__ = ['exported_fn']\n\n"
        "def exported_fn() -> int:\n"
        "    return 1\n",
        encoding="utf-8",
    )
    res = scan_code_orphans(tmp_path)
    assert res["dead_symbol_count"] == 0


def test_measure_entropy_delta_computes_shannon_entropy(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("def f1() -> None:\n    pass\n", encoding="utf-8")
    (tmp_path / "b.py").write_text("def f2() -> None:\n    pass\n", encoding="utf-8")

    res = measure_entropy_delta(tmp_path, baseline_entropy=0.2)
    assert res["module_count"] == 2
    assert res["current_entropy"] == pytest.approx(1.0, abs=1e-6)
    assert res["normalized_entropy"] == pytest.approx(1.0, abs=1e-6)
    assert res["entropy_delta"] == pytest.approx(0.8, abs=1e-6)
    assert res["status"] == "CRITICAL_ENTROPY"


def test_evaluate_thermal_death_and_tombstone_write(tmp_path: Path) -> None:
    target = tmp_path / "stale.py"
    target.write_text("x = 1\n", encoding="utf-8")
    old_ts = 1_700_000_000.0
    os.utime(target, (old_ts, old_ts))

    now_ts = old_ts + (400.0 * 86400.0)
    res = evaluate_thermal_death(tmp_path, half_life_days=90.0, now_ts=now_ts, write_tombstone=True)
    assert res["thermal_state"] == "THERMAL_DEATH"
    assert res["archive_recommended"] is True
    assert len(res["tombstone_sha256"]) == 64
    assert (tmp_path / "TOMBSTONE.json").is_file()


def test_evaluate_apoptosis_gate_states(tmp_path: Path) -> None:
    (tmp_path / "legacy.py").write_text(
        "# APOPTOSIS: ttl=2026-12-01 owner=platform reason=\"remove v1\"\n"
        "# APOPTOSIS: ttl=2026-12-15 owner=core reason=\"migrate v2\"\n"
        "# APOPTOSIS: ttl=2027-06-01 owner=core reason=\"future cleanup\"\n",
        encoding="utf-8",
    )
    res = evaluate_apoptosis_gate(tmp_path, now_date="2026-12-07", warning_window_days=14)
    assert res["passed"] is False
    assert res["expired_count"] == 1
    assert res["expiring_soon_count"] == 1
    assert res["active_count"] == 1


def test_license_guard_tokens(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CODEORPHAN_ENFORCE_LICENSE", raising=False)
    monkeypatch.delenv("CODEORPHAN_LICENSE_TOKEN", raising=False)

    seed = verify_license_token(None)
    assert seed["valid"] is True
    assert seed["tier"] == "community_seed"

    tok = issue_offline_token("acme", "pro", secret="unit-secret")
    verified = verify_license_token(tok, secret="unit-secret")
    assert verified["valid"] is True
    assert verified["org"] == "acme"

    live = verify_license_token("cda_live_1234567890abcdef")
    assert live["valid"] is True
    assert live["tier"] == "pro_live"

    bad = verify_license_token("cda_offline_acme_pro_000000000000000000000000", secret="unit-secret")
    assert bad["valid"] is False
