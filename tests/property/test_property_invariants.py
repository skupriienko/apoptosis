"""Property-based tests verifying mathematical invariants."""

from __future__ import annotations

import math
import os
from datetime import date, timedelta
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

from apoptosis.engine import (
    evaluate_apoptosis_gate,
    evaluate_thermal_death,
    measure_entropy_delta,
)


@settings(max_examples=15, deadline=None)
@given(counts=st.lists(st.integers(min_value=1, max_value=8), min_size=2, max_size=6))
def test_property_shannon_entropy_bounded_by_log2_n(
    counts: list[int], tmp_path_factory: object
) -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for idx, count in enumerate(counts):
            body = "\n".join(f"def fn_{i}() -> None:\n    pass" for i in range(count))
            (root / f"m_{idx}.py").write_text(body + "\n", encoding="utf-8")

        res = measure_entropy_delta(root)
        max_h = math.log2(len(counts))
        assert 0.0 <= res["current_entropy"] <= max_h + 1e-6
        assert 0.0 <= res["normalized_entropy"] <= 1.0 + 1e-6


@settings(max_examples=15, deadline=None)
@given(
    d1=st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False),
    delta=st.floats(min_value=0.0, max_value=200.0, allow_nan=False, allow_infinity=False),
)
def test_property_thermal_cooling_monotonic(d1: float, delta: float) -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        f = root / "app.py"
        f.write_text("x = 1\n", encoding="utf-8")
        base_ts = 1_700_000_000.0
        os.utime(f, (base_ts, base_ts))

        r1 = evaluate_thermal_death(root, half_life_days=90.0, now_ts=base_ts + d1 * 86400.0)
        r2 = evaluate_thermal_death(
            root, half_life_days=90.0, now_ts=base_ts + (d1 + delta) * 86400.0
        )
        assert r1["heat_score"] >= r2["heat_score"]


@settings(max_examples=15, deadline=None)
@given(offset_days=st.integers(min_value=-30, max_value=30))
def test_property_apoptosis_gate_matches_expiry(offset_days: int) -> None:
    import tempfile

    ref = date(2026, 12, 7)
    ttl = ref + timedelta(days=offset_days)
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "mod.py").write_text(
            f"# APOPTOSIS: ttl={ttl.isoformat()} owner=qa reason=prop\n",
            encoding="utf-8",
        )
        res = evaluate_apoptosis_gate(root, now_date=ref.isoformat())
        assert res["passed"] is (offset_days >= 0)
