"""codeorphan-deadcode-apoptosis: Dead AST hunter, Shannon entropy drift, thermal-death tombstoner, and TTL apoptosis gate."""
from __future__ import annotations

from .engine import (
    evaluate_apoptosis_gate,
    evaluate_thermal_death,
    measure_entropy_delta,
    run_full_audit,
    scan_code_orphans,
)
from .license_guard import issue_offline_token, verify_license_token

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "evaluate_apoptosis_gate",
    "evaluate_thermal_death",
    "issue_offline_token",
    "measure_entropy_delta",
    "run_full_audit",
    "scan_code_orphans",
    "verify_license_token",
]
