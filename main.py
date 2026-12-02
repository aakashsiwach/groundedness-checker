"""Command-line interface for the Groundedness Checker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from groundedness import check_groundedness


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check whether answer claims are grounded in a reference text."
    )
    parser.add_argument("--reference", required=True, type=Path, help="Path to reference text file")
    parser.add_argument("--answer", required=True, type=Path, help="Path to answer text file")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        reference_text = args.reference.read_text(encoding="utf-8")
        answer_text = args.answer.read_text(encoding="utf-8")
        result = check_groundedness(reference_text, answer_text)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
