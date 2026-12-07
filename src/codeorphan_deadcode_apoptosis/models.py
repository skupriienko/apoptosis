"""Immutable data models for codeorphan-deadcode-apoptosis."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class DeadSymbol:
    """A top-level function, async function, or class with zero cross-module references."""

    module: str
    name: str
    kind: str
    lineno: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ZombieFlag:
    """A CLI flag defined via argparse/click that is never referenced in code."""

    module: str
    flag: str
    dest: str
    lineno: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class UnreferencedEnvVar:
    """An environment variable declared in .env* files with no Python AST reference."""

    source_file: str
    name: str
    lineno: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class OrphanScanReport:
    """Combined CodeOrphan (#166) scan output."""

    root: str
    files_scanned: int
    dead_symbols: tuple[DeadSymbol, ...]
    zombie_flags: tuple[ZombieFlag, ...]
    unreferenced_env_vars: tuple[UnreferencedEnvVar, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "root": self.root,
            "files_scanned": self.files_scanned,
            "dead_symbol_count": len(self.dead_symbols),
            "zombie_flag_count": len(self.zombie_flags),
            "unreferenced_env_var_count": len(self.unreferenced_env_vars),
            "dead_symbols": [item.to_dict() for item in self.dead_symbols],
            "zombie_flags": [item.to_dict() for item in self.zombie_flags],
            "unreferenced_env_vars": [item.to_dict() for item in self.unreferenced_env_vars],
        }


@dataclass(frozen=True, slots=True)
class EntropyReport:
    """Shannon structural architecture drift delta (#165 Entropy.dev)."""

    root: str
    module_count: int
    total_symbols: int
    current_entropy: float
    max_entropy: float
    normalized_entropy: float
    baseline_entropy: float
    entropy_delta: float
    drift_ratio: float
    status: str
    module_weights: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ThermalDeathReport:
    """Dormant repository cooling score and archival tombstone manifest (#130 Thermal Death)."""

    root: str
    file_count: int
    dormancy_days: float
    half_life_days: float
    heat_score: float
    thermal_state: str
    archive_recommended: bool
    tombstone_sha256: str
    tombstone_manifest: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ApoptosisMarker:
    """A programmed TTL deprecation/self-pruning marker (#161 Apoptoza)."""

    file: str
    lineno: int
    ttl_date: str
    owner: str
    reason: str
    days_remaining: int
    state: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ApoptosisGateReport:
    """Apoptosis TTL gate evaluation result."""

    root: str
    now_date: str
    warning_window_days: int
    passed: bool
    active_count: int
    expiring_soon_count: int
    expired_count: int
    markers: tuple[ApoptosisMarker, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "root": self.root,
            "now_date": self.now_date,
            "warning_window_days": self.warning_window_days,
            "passed": self.passed,
            "active_count": self.active_count,
            "expiring_soon_count": self.expiring_soon_count,
            "expired_count": self.expired_count,
            "markers": [item.to_dict() for item in self.markers],
        }
