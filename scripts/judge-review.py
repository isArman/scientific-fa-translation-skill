#!/usr/bin/env python3
"""Run a trusted local model adapter independently for each aligned section."""
import argparse
from pathlib import Path
import subprocess
import sys

from independent_review import run_adapter
from review import sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("translation", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--adapter", nargs=argparse.REMAINDER, required=True,
                        help="last option: executable and arguments; JSON on stdin/stdout")
    args = parser.parse_args()
    try:
        reviews = run_adapter(sections(args.source), sections(args.translation),
                              args.adapter, args.timeout, args.output)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    for name, issues in reviews.items():
        for issue in issues:
            print(f"{name}: judge {issue['quote']!r}: {issue['reason']!r}")
    return int(any(reviews.values()))


if __name__ == "__main__":
    sys.exit(main())
