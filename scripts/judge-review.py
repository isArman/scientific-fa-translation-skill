#!/usr/bin/env python3
"""Run a trusted local model adapter independently for each aligned section."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from independent_review import TASK, findings, packets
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
    if not args.adapter or args.timeout < 1:
        parser.error("provide a model adapter and a positive timeout")
    try:
        if args.output.exists():
            parser.error("choose a new output file")
        source, target = sections(args.source), sections(args.translation)
        if source.keys() != target.keys():
            parser.error("resolve unaligned sections before model review")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "answers.jsonl"
            with path.open("w", encoding="utf-8") as stream:
                for _, row in packets(source, target):
                    prompt = json.dumps(dict(task=TASK, **row), ensure_ascii=False)
                    result = subprocess.run(args.adapter, input=prompt + "\n", encoding="utf-8",
                                            capture_output=True, timeout=args.timeout, check=True)
                    # Preserve raw JSON for duplicate-field validation.
                    answer = result.stdout.strip()
                    if len(answer.splitlines()) != 1:
                        raise ValueError(f"{row['id']}: expected one JSON line")
                    print(answer, file=stream)
            issues = list(findings(path, source, target))
            with args.output.open("x", encoding="utf-8") as dest:
                dest.write(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    for section, issue in issues:
        print(f"{section}: {issue}")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
