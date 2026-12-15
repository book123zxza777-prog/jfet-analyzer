"""Capture real CLI outputs as Lab 05 verification evidence.

Run from anywhere in the project:

    py scripts/capture_evidence.py

The script writes docs/evidence/cli_runs.txt with the exact command,
exit code, stdout and stderr for every validation case.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "evidence" / "cli_runs.txt"

CASES = [
    (
        "Transfer curve (Figure evidence)",
        [
            "transfer",
            "--idss-ma",
            "8",
            "--vp",
            "-4",
            "--output",
            "outputs/transfer_curve.png",
        ],
    ),
    (
        "J1 - Transfer at VGS = 0 V",
        ["point", "--idss-ma", "8", "--vp", "-4", "--vgs", "0"],
    ),
    (
        "J2 - Cutoff at VGS = VP = -4 V",
        ["point", "--idss-ma", "8", "--vp", "-4", "--vgs", "-4"],
    ),
    (
        "J3 - Transfer at VGS = -2 V",
        ["point", "--idss-ma", "8", "--vp", "-4", "--vgs", "-2"],
    ),
    (
        "J4 - Self-bias Q-point at VDD = 15 V",
        [
            "qpoint",
            "--vdd",
            "15",
            "--rd-kohm",
            "2",
            "--rs-kohm",
            "1",
            "--idss-ma",
            "8",
            "--vp",
            "-4",
            "--output",
            "outputs/qpoint.png",
        ],
    ),
    (
        "J5 - Low VDD warning at VDD = 6 V",
        [
            "qpoint",
            "--vdd",
            "6",
            "--rd-kohm",
            "2",
            "--rs-kohm",
            "1",
            "--idss-ma",
            "8",
            "--vp",
            "-4",
            "--output",
            "outputs/qpoint_warning.png",
        ],
    ),
    (
        "J6a - Invalid VP (must exit 2)",
        ["point", "--idss-ma", "8", "--vp", "2", "--vgs", "-1"],
    ),
    (
        "J6b - Invalid VGS > 0 (must exit 2)",
        ["point", "--idss-ma", "8", "--vp", "-4", "--vgs", "1"],
    ),
    (
        "D1 - Design RS for target ID = 3 mA",
        [
            "design-rs",
            "--vdd",
            "15",
            "--rd-kohm",
            "2",
            "--idss-ma",
            "8",
            "--vp",
            "-4",
            "--target-id-ma",
            "3",
            "--output",
            "outputs/design_rs.png",
        ],
    ),
    (
        "D2 - Design RS for target VGS = -1.5 V",
        [
            "design-rs",
            "--vdd",
            "15",
            "--rd-kohm",
            "2",
            "--idss-ma",
            "8",
            "--vp",
            "-4",
            "--target-vgs",
            "-1.5",
            "--output",
            "outputs/design_rs_vgs.png",
        ],
    ),
]


def main() -> int:
    lines: list[str] = [
        "Lab 05 - JFET Analyzer: Actual CLI Verification Runs",
        f"Captured: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Working directory: {ROOT}",
        f"Python: {sys.version.split()[0]}",
        "",
        "Each block below is a real subprocess run. STDERR is included only",
        "when the command writes to it (the J6 cases intentionally do).",
        "",
    ]

    for title, args in CASES:
        command = [sys.executable, "main.py", *args]
        display = "py main.py " + " ".join(args)
        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        lines.append("=" * 78)
        lines.append(f"CASE: {title}")
        lines.append(f"COMMAND: {display}")
        lines.append(f"EXIT CODE: {result.returncode}")
        lines.append("--- STDOUT ---")
        lines.append(result.stdout.rstrip())
        if result.stderr.strip():
            lines.append("--- STDERR ---")
            lines.append(result.stderr.rstrip())
        lines.append("")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
