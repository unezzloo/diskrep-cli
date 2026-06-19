'''Command line entry point for diskrep.'''

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .report import REPORT_SCHEMA, collect_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='diskrep',
        description='Summarize disk usage by top-level directory.',
    )
    parser.add_argument('root', nargs='?', help='directory to inspect')
    parser.add_argument('--top', type=int, default=15, help='maximum entries to keep')
    parser.add_argument(
        '--min-mb',
        type=float,
        default=0.0,
        help='only include directories at least this many MiB',
    )
    parser.add_argument(
        '--schema',
        action='store_true',
        help='print the report JSON schema and exit',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.schema:
        print(json.dumps(REPORT_SCHEMA, indent=2, sort_keys=True))
        return 0
    if not args.root:
        parser.error('the following arguments are required: root')
    if args.top < 1:
        parser.error('--top must be at least 1')
    if args.min_mb < 0:
        parser.error('--min-mb must not be negative')
    root = Path(args.root)
    if not root.exists():
        print(f'diskrep: root does not exist: {root}', file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f'diskrep: root is not a directory: {root}', file=sys.stderr)
        return 2
    min_bytes = int(args.min_mb * 1024 * 1024)
    report = collect_report(root, top=args.top, min_bytes=min_bytes)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
