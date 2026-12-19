"""Quickstart example for apoptosis: dead-code, entropy, thermal-death, and TTL audit."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from apoptosis import (
    evaluate_apoptosis_gate,
    measure_entropy_delta,
    run_full_audit,
    scan_code_orphans,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "app.py").write_text(
            "import os\n"
            "API_KEY = os.getenv('APOPTOSIS_DEMO_KEY', 'dev')\n"
            "def used_fn() -> int:\n"
            "    return 42\n"
            "def dead_helper() -> int:\n"
            "    return 0\n"
            "# APOPTOSIS_TTL: 2026-12-31\n"
            "def retiring_fn() -> str:\n"
            "    return 'legacy'\n"
            "if __name__ == '__main__':\n"
            "    print(used_fn())\n",
            encoding="utf-8",
        )

        orphans = scan_code_orphans(root)
        entropy = measure_entropy_delta(root, baseline_entropy=1.0)
        ttl = evaluate_apoptosis_gate(root, now_date="2026-12-08")
        full = run_full_audit(root, baseline_entropy=1.0, now_date="2026-12-08")

        assert "dead_symbols" in orphans
        assert "current_entropy" in entropy
        assert "passed" in ttl
        assert "overall_passed" in full

        print(
            json.dumps(
                {
                    "dead_symbol_count": orphans["dead_symbol_count"],
                    "current_entropy": entropy["current_entropy"],
                    "ttl_passed": ttl["passed"],
                    "overall_passed": full["overall_passed"],
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
