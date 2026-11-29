"""Command line entry point."""

from __future__ import annotations

import argparse
import json
import sys

from .linter import lint_sql


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="sqllint", description="Lint SQL files for common mistakes.")
    parser.add_argument("paths", nargs="+", help=".sql files, or - for stdin")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    all_findings = []
    for path in args.paths:
        text = sys.stdin.read() if path == "-" else open(
            path, encoding="utf-8").read()
        findings = lint_sql(text)
        all_findings.extend(findings)
        if args.json:
            print(json.dumps({"file": path,
                              "findings": [f.to_dict() for f in findings]},
                             indent=2))
        else:
            for f in findings:
                print(f"{path}:{f.line}:{f.col} [{f.severity}] "
                      f"{f.rule}: {f.message}")
            if not findings:
                print(f"{path}: clean")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
