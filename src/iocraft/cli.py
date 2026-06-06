from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .extractors import VALID_TYPES, extract_from_paths, extract_from_text
from .normalize import defang, refang
from .output import render


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iocraft",
        description="Extract, normalize, defang, and export indicators of compromise from text.",
    )
    parser.add_argument("--version", action="version", version=f"iocraft {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    extract = subparsers.add_parser("extract", help="Extract IOCs from files or stdin")
    extract.add_argument("inputs", nargs="*", type=Path, help="Input text files. Reads stdin when omitted.")
    extract.add_argument("--format", choices=["table", "json", "csv", "markdown"], default="table", help="Output format")
    extract.add_argument("--output", type=Path, help="Write output to a file instead of stdout")
    extract.add_argument("--defang-output", action="store_true", help="Defang normalized values in rendered output")
    extract.add_argument("--include-private-ip", action="store_true", help="Include RFC1918/private IPv4 indicators")
    extract.add_argument("--types", help="Comma-separated IOC types to include")
    extract.set_defaults(func=run_extract)

    defang_cmd = subparsers.add_parser("defang", help="Defang text for safe sharing")
    defang_cmd.add_argument("text", nargs="+", help="Text to defang")
    defang_cmd.set_defaults(func=run_defang)

    refang_cmd = subparsers.add_parser("refang", help="Refang analyst-safe text")
    refang_cmd.add_argument("text", nargs="+", help="Text to refang")
    refang_cmd.set_defaults(func=run_refang)

    return parser


def run_extract(args: argparse.Namespace) -> int:
    try:
        if args.inputs:
            indicators = extract_from_paths(args.inputs, include_private_ip=args.include_private_ip)
        else:
            indicators = extract_from_text(sys.stdin.read(), include_private_ip=args.include_private_ip)

        requested_types = parse_types(args.types)
        if requested_types:
            indicators = [indicator for indicator in indicators if indicator.type in requested_types]

        output = render(indicators, args.format, defang_output=args.defang_output)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
        return 0
    except OSError as exc:
        print(f"iocraft: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"iocraft: {exc}", file=sys.stderr)
        return 2


def parse_types(value: str | None) -> set[str]:
    if not value:
        return set()
    types = {item.strip().lower() for item in value.split(",") if item.strip()}
    unknown = types - VALID_TYPES
    if unknown:
        raise ValueError(f"unknown IOC type(s): {', '.join(sorted(unknown))}")
    return types


def run_defang(args: argparse.Namespace) -> int:
    print(defang(" ".join(args.text)))
    return 0


def run_refang(args: argparse.Namespace) -> int:
    print(refang(" ".join(args.text)))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
