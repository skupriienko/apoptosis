"""Core static-analysis, Shannon entropy, thermal-death, and apoptosis engines."""

from __future__ import annotations

import ast
import hashlib
import json
import math
import re
import time
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from .models import (
    ApoptosisGateReport,
    ApoptosisMarker,
    DeadSymbol,
    EntropyReport,
    OrphanScanReport,
    ThermalDeathReport,
    UnreferencedEnvVar,
    ZombieFlag,
)

SKIP_DIRS = frozenset(
    {
        ".git",
        "__pycache__",
        ".venv",
        "venv",
        "node_modules",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "dist",
        "build",
    }
)

APOPTOSIS_RE = re.compile(
    r"#\s*(?:APOPTOSIS|DEPRECATED)\s*:?\s*"
    r".*?ttl\s*=\s*(\d{4}-\d{2}-\d{2})"
    r"(?:.*?owner\s*=\s*([A-Za-z0-9_.-]+))?"
    r"(?:.*?reason\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s#]+)))?",
    re.IGNORECASE,
)

ENV_LINE_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=")


def _iter_files(root: Path, suffix: str | None = None) -> list[Path]:
    """Deterministically list files under ``root``, skipping build/cache directories."""
    if not root.exists():
        raise FileNotFoundError(f"Root path does not exist: {root}")
    collected: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file() and (suffix is None or path.suffix == suffix):
            collected.append(path)
    return collected


def _extract_env_ref_name(node: ast.AST) -> str | None:
    """Extract env var name from os.getenv('X'), os.environ.get('X'), or os.environ['X']."""
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in {"getenv", "get"}
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
    ):
        return node.args[0].value
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "getenv"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
    ):
        return node.args[0].value
    if (
        isinstance(node, ast.Subscript)
        and isinstance(node.slice, ast.Constant)
        and isinstance(node.slice.value, str)
    ):
        if isinstance(node.value, ast.Attribute) and node.value.attr == "environ":
            return node.slice.value
        if isinstance(node.value, ast.Name) and node.value.id == "environ":
            return node.slice.value
    return None


def _extract_cli_flag(node: ast.Call) -> tuple[str, str] | None:
    """Extract (flag, dest) from argparse add_argument or click option call."""
    if isinstance(node.func, ast.Attribute):
        if node.func.attr not in {"add_argument", "option"}:
            return None
    elif isinstance(node.func, ast.Name):
        if node.func.id != "option":
            return None
    else:
        return None

    long_flag: str | None = None
    for arg in node.args:
        if (
            isinstance(arg, ast.Constant)
            and isinstance(arg.value, str)
            and arg.value.startswith("--")
        ):
            long_flag = arg.value
            break
    if long_flag is None:
        return None

    dest = long_flag.lstrip("-").replace("-", "_")
    for kw in node.keywords:
        if (
            kw.arg == "dest"
            and isinstance(kw.value, ast.Constant)
            and isinstance(kw.value.value, str)
        ):
            dest = kw.value.value
            break
    return long_flag, dest


def _extract_all_exports(tree: ast.Module) -> set[str]:
    """Extract exported symbol names from module-level ``__all__``."""
    exports: set[str] = set()
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for target in stmt.targets:
                if (
                    isinstance(target, ast.Name)
                    and target.id == "__all__"
                    and isinstance(stmt.value, (ast.List, ast.Tuple, ast.Set))
                ):
                    for elt in stmt.value.elts:
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                            exports.add(elt.value)
    return exports


def scan_code_orphans(root: str | Path, ignore_tests: bool = True) -> dict[str, Any]:
    """Scan Python modules and .env* files for dead symbols, zombie CLI flags, and unreferenced env vars."""
    root_path = Path(root)
    py_files = _iter_files(root_path, suffix=".py")

    definitions: list[DeadSymbol] = []
    cli_flags: list[tuple[ZombieFlag, int]] = []
    referenced_names: set[str] = set()
    referenced_env_vars: set[str] = set()
    flag_def_nodes: set[int] = set()

    parsed_trees: list[tuple[str, ast.Module, bool]] = []
    for py_file in py_files:
        rel = str(py_file.relative_to(root_path))
        is_test_file = (
            py_file.name.startswith("test_") or "tests" in py_file.relative_to(root_path).parts
        )
        try:
            source = py_file.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=rel)
        except (OSError, SyntaxError):
            continue
        parsed_trees.append((rel, tree, is_test_file))

    for rel, tree, is_test_file in parsed_trees:
        exports = _extract_all_exports(tree)
        referenced_names.update(exports)

        if not (ignore_tests and is_test_file):
            for stmt in tree.body:
                if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    name = stmt.name
                    if name == "main" or name.startswith(("_", "test_")):
                        continue
                    kind = "class" if isinstance(stmt, ast.ClassDef) else "function"
                    definitions.append(
                        DeadSymbol(module=rel, name=name, kind=kind, lineno=stmt.lineno)
                    )

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                flag_info = _extract_cli_flag(node)
                if flag_info is not None:
                    flag, dest = flag_info
                    flag_def_nodes.add(id(node))
                    cli_flags.append(
                        (ZombieFlag(module=rel, flag=flag, dest=dest, lineno=node.lineno), id(node))
                    )
            env_name = _extract_env_ref_name(node)
            if env_name is not None:
                referenced_env_vars.add(env_name)

    # Collect all references excluding flag definition keyword nodes
    flag_kw_ids: set[int] = set()
    for _, tree, _ in parsed_trees:
        for node in ast.walk(tree):
            if id(node) in flag_def_nodes and isinstance(node, ast.Call):
                for kw in node.keywords:
                    flag_kw_ids.add(id(kw.value))

    for _, tree, _ in parsed_trees:
        for node in ast.walk(tree):
            if id(node) in flag_kw_ids:
                continue
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                referenced_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                referenced_names.add(node.attr)

    dead_symbols = tuple(d for d in definitions if d.name not in referenced_names)
    zombie_flags = tuple(zf for zf, _ in cli_flags if zf.dest not in referenced_names)

    unreferenced_envs: list[UnreferencedEnvVar] = []
    for file_path in _iter_files(root_path):
        if file_path.name == ".env" or file_path.name.startswith(".env."):
            rel_env = str(file_path.relative_to(root_path))
            try:
                lines = file_path.read_text(encoding="utf-8").splitlines()
            except OSError:
                continue
            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                match = ENV_LINE_RE.match(line)
                if match:
                    var_name = match.group(1)
                    if var_name not in referenced_env_vars:
                        unreferenced_envs.append(
                            UnreferencedEnvVar(source_file=rel_env, name=var_name, lineno=idx)
                        )

    report = OrphanScanReport(
        root=str(root_path),
        files_scanned=len(parsed_trees),
        dead_symbols=dead_symbols,
        zombie_flags=zombie_flags,
        unreferenced_env_vars=tuple(unreferenced_envs),
    )
    return report.to_dict()


def measure_entropy_delta(
    root: str | Path,
    baseline_entropy: float | None = None,
    warn_delta: float = 0.35,
    critical_delta: float = 0.75,
) -> dict[str, Any]:
    """Compute Shannon structural entropy H = -sum(p_i * log2(p_i)) and drift delta."""
    root_path = Path(root)
    py_files = _iter_files(root_path, suffix=".py")
    module_weights: dict[str, int] = {}

    for py_file in py_files:
        rel = str(py_file.relative_to(root_path))
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=rel)
        except (OSError, SyntaxError):
            continue
        weight = sum(
            1
            for stmt in tree.body
            if isinstance(
                stmt,
                (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom),
            )
        )
        if weight > 0:
            module_weights[rel] = weight

    total_symbols = sum(module_weights.values())
    module_count = len(module_weights)

    if total_symbols == 0 or module_count <= 1:
        current_entropy = 0.0
        max_entropy = 0.0
        normalized_entropy = 0.0
    else:
        current_entropy = -sum(
            (w / total_symbols) * math.log2(w / total_symbols)
            for w in module_weights.values()
            if w > 0
        )
        max_entropy = math.log2(module_count)
        normalized_entropy = current_entropy / max_entropy if max_entropy > 0 else 0.0

    base = current_entropy if baseline_entropy is None else float(baseline_entropy)
    entropy_delta = current_entropy - base
    drift_ratio = abs(entropy_delta) / max(base, 1e-9) if base > 0 else 0.0

    abs_delta = abs(entropy_delta)
    if abs_delta >= critical_delta:
        status = "CRITICAL_ENTROPY"
    elif abs_delta >= warn_delta:
        status = "DRIFT_WARNING"
    else:
        status = "STABLE"

    report = EntropyReport(
        root=str(root_path),
        module_count=module_count,
        total_symbols=total_symbols,
        current_entropy=round(current_entropy, 6),
        max_entropy=round(max_entropy, 6),
        normalized_entropy=round(normalized_entropy, 6),
        baseline_entropy=round(base, 6),
        entropy_delta=round(entropy_delta, 6),
        drift_ratio=round(drift_ratio, 6),
        status=status,
        module_weights=module_weights,
    )
    return report.to_dict()


def evaluate_thermal_death(
    root: str | Path,
    half_life_days: float = 90.0,
    now_ts: float | None = None,
    write_tombstone: bool = False,
) -> dict[str, Any]:
    """Score repository dormancy using exponential cooling and generate an archival tombstone."""
    if half_life_days <= 0:
        raise ValueError("half_life_days must be positive")
    root_path = Path(root)
    files = _iter_files(root_path)
    ref_ts = float(now_ts) if now_ts is not None else time.time()

    latest_mtime = max((f.stat().st_mtime for f in files), default=ref_ts)
    dormancy_days = max(0.0, (ref_ts - latest_mtime) / 86400.0)
    decay_lambda = math.log(2.0) / half_life_days
    heat_score = math.exp(-decay_lambda * dormancy_days)

    if heat_score >= 0.50:
        thermal_state = "ACTIVE"
    elif heat_score >= 0.25:
        thermal_state = "COOLING"
    elif heat_score >= 0.10:
        thermal_state = "DORMANT"
    else:
        thermal_state = "THERMAL_DEATH"

    archive_recommended = thermal_state in {"DORMANT", "THERMAL_DEATH"}
    manifest: dict[str, Any] = {
        "schema": "thermal-death-tombstone/v1",
        "root": root_path.name or str(root_path),
        "file_count": len(files),
        "dormancy_days": round(dormancy_days, 3),
        "half_life_days": half_life_days,
        "heat_score": round(heat_score, 6),
        "thermal_state": thermal_state,
        "archive_recommended": archive_recommended,
    }
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    tombstone_sha256 = hashlib.sha256(canonical).hexdigest()

    if write_tombstone and archive_recommended:
        tombstone_path = root_path / "TOMBSTONE.json"
        tombstone_payload = {**manifest, "tombstone_sha256": tombstone_sha256}
        tombstone_path.write_text(json.dumps(tombstone_payload, indent=2) + "\n", encoding="utf-8")

    report = ThermalDeathReport(
        root=str(root_path),
        file_count=len(files),
        dormancy_days=round(dormancy_days, 3),
        half_life_days=half_life_days,
        heat_score=round(heat_score, 6),
        thermal_state=thermal_state,
        archive_recommended=archive_recommended,
        tombstone_sha256=tombstone_sha256,
        tombstone_manifest=manifest,
    )
    return report.to_dict()


def evaluate_apoptosis_gate(
    root: str | Path,
    now_date: str | None = None,
    warning_window_days: int = 14,
) -> dict[str, Any]:
    """Scan Python files for programmed TTL apoptosis markers and enforce expiry gate."""
    if warning_window_days < 0:
        raise ValueError("warning_window_days must be non-negative")
    root_path = Path(root)
    ref_date = date.fromisoformat(now_date) if now_date else datetime.now(UTC).date()

    markers: list[ApoptosisMarker] = []
    for py_file in _iter_files(root_path, suffix=".py"):
        rel = str(py_file.relative_to(root_path))
        try:
            lines = py_file.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for idx, line in enumerate(lines, start=1):
            match = APOPTOSIS_RE.search(line)
            if not match:
                continue
            ttl_str = match.group(1)
            try:
                ttl_dt = date.fromisoformat(ttl_str)
            except ValueError:
                continue
            owner = match.group(2) or "unassigned"
            reason = match.group(3) or match.group(4) or match.group(5) or "scheduled_apoptosis"
            days_remaining = (ttl_dt - ref_date).days
            if days_remaining < 0:
                state = "EXPIRED_PRUNE"
            elif days_remaining <= warning_window_days:
                state = "EXPIRING_SOON"
            else:
                state = "ACTIVE"
            markers.append(
                ApoptosisMarker(
                    file=rel,
                    lineno=idx,
                    ttl_date=ttl_str,
                    owner=owner,
                    reason=reason,
                    days_remaining=days_remaining,
                    state=state,
                )
            )

    active_count = sum(1 for m in markers if m.state == "ACTIVE")
    expiring_soon_count = sum(1 for m in markers if m.state == "EXPIRING_SOON")
    expired_count = sum(1 for m in markers if m.state == "EXPIRED_PRUNE")

    report = ApoptosisGateReport(
        root=str(root_path),
        now_date=ref_date.isoformat(),
        warning_window_days=warning_window_days,
        passed=expired_count == 0,
        active_count=active_count,
        expiring_soon_count=expiring_soon_count,
        expired_count=expired_count,
        markers=tuple(markers),
    )
    return report.to_dict()


def run_full_audit(
    root: str | Path,
    baseline_entropy: float | None = None,
    half_life_days: float = 90.0,
    now_date: str | None = None,
    now_ts: float | None = None,
) -> dict[str, Any]:
    """Run all four consolidated engines (CodeOrphan, Entropy, Thermal Death, Apoptosis)."""
    orphans = scan_code_orphans(root)
    entropy = measure_entropy_delta(root, baseline_entropy=baseline_entropy)
    thermal = evaluate_thermal_death(root, half_life_days=half_life_days, now_ts=now_ts)
    apoptosis = evaluate_apoptosis_gate(root, now_date=now_date)
    overall_passed = (
        bool(apoptosis["passed"])
        and int(orphans["dead_symbol_count"]) == 0
        and int(orphans["zombie_flag_count"]) == 0
    )
    return {
        "root": str(root),
        "overall_passed": overall_passed,
        "orphans": orphans,
        "entropy": entropy,
        "thermal_death": thermal,
        "apoptosis": apoptosis,
    }
