"""CLI for sec-env-drift."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__
from .core import compare


def build_parser():
    p = argparse.ArgumentParser(
        prog="sec-env-drift", description="Detect env documentation and runtime drift."
    )
    p.add_argument("--example", type=Path, default=Path(".env.example"))
    p.add_argument("--source-dir", type=Path, default=Path("."))
    p.add_argument("--runtime-file", type=Path, help="JSON object of runtime config keys")
    p.add_argument("--runtime-prefix", default="")
    p.add_argument("--use-process-env", action="store_true", help="compare against os.environ")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-drift", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        runtime = None
        if args.use_process_env:
            runtime = dict(os.environ)
        elif args.runtime_file:
            runtime = json.loads(args.runtime_file.read_text(encoding="utf-8"))
        report = compare(
            args.example, args.source_dir, runtime=runtime, runtime_prefix=args.runtime_prefix
        )
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(
                f"ok={report.ok} documented={len(report.documented)} "
                f"referenced={len(report.referenced)}"
            )
            for label in (
                "undocumented_references",
                "unused_documented",
                "missing_at_runtime",
                "extra_at_runtime",
            ):
                for value in getattr(report, label):
                    print(f"{label}: {value}")
        return 1 if args.fail_on_drift and not report.ok else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
