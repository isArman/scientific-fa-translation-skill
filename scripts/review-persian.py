#!/usr/bin/env python3
"""Read only a Persian projection and emit review evidence before alignment."""
import argparse
import json
from pathlib import Path

from review import inspect_text, sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("persian", type=Path)
    args = parser.parse_args()
    try:
        records = {name: inspect_text(text, "fa") for name, text in sections(args.persian).items()}
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(records, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
