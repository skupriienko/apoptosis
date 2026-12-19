"""Mutation sensitivity tests for boundary conditions and enforcement gates."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from apoptosis.engine import (
    evaluate_apoptosis_gate,
    evaluate_thermal_death,
    measure_entropy_delta,
)
from apoptosis.license_guard import verify_license_token


def test_mutation_apoptosis_one_day_boundary(tmp_path: Path) -> None:
    (tmp_path / "m.py").write_text(
        "# APOPTOSIS: ttl=2026-12-07 owner=ops reason=cutoff\n", encoding="utf-8"
    )

    on_day = evaluate_apoptosis_gate(tmp_path, now_date="2026-12-07")
    day_after = evaluate_apoptosis_gate(tmp_path, now_date="2026-12-08")
    assert on_day["passed"] is True
    assert day_after["passed"] is False


def test_mutation_entropy_status_thresholds(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("def a() -> None:\n    pass\n", encoding="utf-8")
    (tmp_path / "b.py").write_text("def b() -> None:\n    pass\n", encoding="utf-8")

    stable = measure_entropy_delta(
        tmp_path, baseline_entropy=0.9, warn_delta=0.35, critical_delta=0.75
    )
    warn = measure_entropy_delta(
        tmp_path, baseline_entropy=0.6, warn_delta=0.35, critical_delta=0.75
    )
    crit = measure_entropy_delta(
        tmp_path, baseline_entropy=0.2, warn_delta=0.35, critical_delta=0.75
    )

    assert stable["status"] == "STABLE"
    assert warn["status"] == "DRIFT_WARNING"
    assert crit["status"] == "CRITICAL_ENTROPY"


def test_mutation_thermal_half_life_sensitivity(tmp_path: Path) -> None:
    f = tmp_path / "f.py"
    f.write_text("x = 1\n", encoding="utf-8")
    t0 = 1_700_000_000.0
    os.utime(f, (t0, t0))

    fast_cool = evaluate_thermal_death(tmp_path, half_life_days=10.0, now_ts=t0 + 40.0 * 86400.0)
    slow_cool = evaluate_thermal_death(tmp_path, half_life_days=365.0, now_ts=t0 + 40.0 * 86400.0)
    assert fast_cool["archive_recommended"] is True
    assert slow_cool["archive_recommended"] is False


def test_mutation_license_enforcement_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CODEORPHAN_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("CODEORPHAN_LICENSE_TOKEN", raising=False)
    res = verify_license_token(None)
    assert res["valid"] is False
    assert res["tier"] == "unlicensed"
