from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .checks import check_space


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="space-ready",
        description="Run offline preflight checks on a Hugging Face Space repository.",
    )
    parser.add_argument("path", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--large-file-mb", type=int, default=10)
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    report = check_space(args.path, large_file_mb=args.large_file_mb)
    if args.as_json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        status = "READY" if report.passed else "NOT READY"
        print(f"{status} {report.root} ({report.errors} errors, {report.warnings} warnings, sdk={report.sdk or 'unknown'})")
        for finding in report.findings:
            location = f" [{finding.path}]" if finding.path else ""
            print(f"  {finding.severity.upper():7} {finding.code}{location} - {finding.message}")
    return int(report.errors > 0 or (args.strict and report.warnings > 0))

