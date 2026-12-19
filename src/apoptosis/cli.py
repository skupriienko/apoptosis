"""Zero-dependency CLI for apoptosis."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .engine import (
    evaluate_apoptosis_gate,
    evaluate_thermal_death,
    measure_entropy_delta,
    run_full_audit,
    scan_code_orphans,
)
from .license_guard import verify_license_token


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="apoptosis",
        description="Dead AST hunter, Shannon entropy drift, thermal-death tombstoner, and TTL apoptosis gate.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_orphans = sub.add_parser(
        "orphans", help="Hunt dead AST symbols, zombie CLI flags, and unreferenced env vars."
    )
    p_orphans.add_argument("--root", default=".", help="Target repository root path.")
    p_orphans.add_argument(
        "--include-tests", action="store_true", help="Include test_* symbols in dead symbol scan."
    )

    p_entropy = sub.add_parser(
        "entropy", help="Measure Shannon structural architecture entropy and drift delta."
    )
    p_entropy.add_argument("--root", default=".", help="Target repository root path.")
    p_entropy.add_argument(
        "--baseline-entropy", type=float, default=None, help="Baseline Shannon entropy."
    )
    p_entropy.add_argument(
        "--warn-delta", type=float, default=0.35, help="Warning drift delta threshold."
    )
    p_entropy.add_argument(
        "--critical-delta", type=float, default=0.75, help="Critical drift delta threshold."
    )

    p_thermal = sub.add_parser(
        "thermal-death", help="Evaluate repository dormancy and generate tombstone manifest."
    )
    p_thermal.add_argument("--root", default=".", help="Target repository root path.")
    p_thermal.add_argument(
        "--half-life-days", type=float, default=90.0, help="Cooling half-life in days."
    )
    p_thermal.add_argument(
        "--write-tombstone", action="store_true", help="Write TOMBSTONE.json if dormant."
    )

    p_apop = sub.add_parser(
        "apoptosis", help="Enforce programmed TTL deprecation/self-pruning markers."
    )
    p_apop.add_argument("--root", default=".", help="Target repository root path.")
    p_apop.add_argument("--now-date", default=None, help="Reference ISO date (YYYY-MM-DD).")
    p_apop.add_argument(
        "--warning-window-days", type=int, default=14, help="Warning window before TTL expiry."
    )

    p_audit = sub.add_parser("audit", help="Run all four consolidated engines in one pass.")
    p_audit.add_argument("--root", default=".", help="Target repository root path.")
    p_audit.add_argument(
        "--baseline-entropy", type=float, default=None, help="Baseline Shannon entropy."
    )
    p_audit.add_argument(
        "--half-life-days", type=float, default=90.0, help="Cooling half-life in days."
    )
    p_audit.add_argument("--now-date", default=None, help="Reference ISO date (YYYY-MM-DD).")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or commercial license token."
    )
    p_lic.add_argument("--token", default=None, help="Commercial license token.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    payload: dict[str, Any]
    exit_code = 0

    if args.command == "orphans":
        payload = scan_code_orphans(args.root, ignore_tests=not bool(args.include_tests))
    elif args.command == "entropy":
        payload = measure_entropy_delta(
            args.root,
            baseline_entropy=args.baseline_entropy,
            warn_delta=float(args.warn_delta),
            critical_delta=float(args.critical_delta),
        )
    elif args.command == "thermal-death":
        payload = evaluate_thermal_death(
            args.root,
            half_life_days=float(args.half_life_days),
            write_tombstone=bool(args.write_tombstone),
        )
    elif args.command == "apoptosis":
        payload = evaluate_apoptosis_gate(
            args.root,
            now_date=args.now_date,
            warning_window_days=int(args.warning_window_days),
        )
        exit_code = 0 if payload["passed"] else 1
    elif args.command == "audit":
        payload = run_full_audit(
            args.root,
            baseline_entropy=args.baseline_entropy,
            half_life_days=float(args.half_life_days),
            now_date=args.now_date,
        )
        exit_code = 0 if payload["overall_passed"] else 1
    elif args.command == "verify-license":
        payload = verify_license_token(args.token)
        exit_code = 0 if payload["valid"] else 1
    else:  # pragma: no cover
        parser.error(f"Unknown command: {args.command}")
        return 2

    sys.stdout.write(json.dumps(payload, indent=2) + "\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
