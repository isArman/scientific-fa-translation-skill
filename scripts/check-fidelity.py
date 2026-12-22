#!/usr/bin/env python3
"""Compare aligned plain text or Markdown. Exit 1 for discrepancies, 2 for input errors."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

import independent_review
from coverage_checks import omissions, shared_assignments, term_checks
from claims import compare_claims, read_claims
from review import (DIGITS, INTERVAL, LABEL, LABELS, PROTECTED, QUANTITY,
                    inspect_text, sections, semantic_changes)


def ledger(path):
    if not path:
        return set(), False, {}
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    exact = any(re.fullmatch(r"#\s*(policy:\s*source-exact|english_forms:\s*preserve-source)\s*", line)
                for line in lines)
    data = [line for line in lines if line.strip() and not line.lstrip().startswith("#")]
    if not data:
        return set(), exact, {}
    has_header = data[0].split("\t")[:2] in (["source", "output"], ["english", "output"])
    rows = csv.DictReader(data, delimiter="\t",
                          fieldnames=None if has_header else ["source", "output"])
    terms = set()
    locks = {}
    for row in rows:
        term = row.get("source") or row.get("english")
        if (row.get("status") or "").strip() == "locked":
            output = (row.get("output") or "").strip()
            if not term or not term.strip() or not output or term.strip() in locks:
                raise ValueError("locked rows require a unique source and nonempty output")
            alternatives = (row.get("admitted") or "").split("|")
            locks[term.strip()] = {output, *(v.strip() for v in alternatives if v.strip())}
        if term and re.search("[A-Za-z]", row.get("output") or ""):
            terms.add(term.strip())
    return terms, exact, locks


def reassigned(source, target):
    if len(source) < 2 or source.keys() != target.keys():
        return
    # Require the same pool of values and the same sample count per label.
    if any(sum(source[g].values()) != sum(target[g].values()) for g in source):
        return
    if sum(source.values(), Counter()) != sum(target.values(), Counter()):
        return
    for group in sorted(source):
        if source[group] != target[group]:
            missing = sorted((source[group] - target[group]).elements())
            extra = sorted((target[group] - source[group]).elements())
            yield f"group {group}: source {', '.join(missing)}, translation {', '.join(extra)}"


def inventory(text, terms, exact):
    items = Counter()

    def capture(match):
        value = match[0]
        if match.lastgroup == "url":
            value = value.rstrip(".,،؛؟")
        # Ordinary English "not OK" is often translated as a single adjective.
        if value == "OK" and not exact and re.search(r"\bnot\s+$", text[:match.start()], re.I):
            return " "
        items[match.lastgroup, value] += 1
        return " "

    plain = PROTECTED.sub(capture, text)
    normalized = unicodedata.normalize("NFC", plain).translate(DIGITS)
    for match in LABEL.finditer(normalized):
        label = match[1].lower().rstrip(".")
        items["reference", LABELS.get(label, label) + " " + match[2]] += 1
    for match in INTERVAL.finditer(normalized):
        items["interval", match[1] + "…" + match[2]] += 1
    for match in QUANTITY.finditer(normalized):
        items["quantity", re.sub(r"\s+", "", match[0])] += 1
    for symbol in re.findall(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺₀-₉]+|[±×≤≥≠≈∑√∞]", normalized):
        items["symbol", symbol] += 1
    if exact:
        # Keep case and inflection. Compare complete Latin tokens, including
        # multiword names in the ledger, without masking source identifiers.
        for term in terms:
            count = len(re.findall(r"(?<![A-Za-z0-9_])" + re.escape(term)
                                   + r"(?![A-Za-z0-9_])", text))
            if count:
                items["term", term] += count
                suffix = re.escape(term) + r"\u200c?ها(?:یی?)?(?![\u0621-\u06cc])"
                if re.search(suffix, text):
                    items["suffix", term] += 1
        for word in re.findall(r"[A-Za-z][A-Za-z0-9_-]*", plain):
            items["latin", word] += 1
    return items


def compare(source, target, terms, exact, locks):
    if source.keys() == target.keys() and list(source) != list(target):
        yield "(document)", "section order differs"
    for name in dict.fromkeys([*source, *target]):
        if name not in target or name not in source:
            yield name, "missing section" if name in source else "extra section"
            continue
        left = inventory(source[name], terms, exact)
        right = inventory(target[name], terms, exact)
        fa = inspect_text(target[name], "fa")
        en = inspect_text(source[name], "en")
        for message in omissions(source[name], target[name]):
            yield name, message
        for message in term_checks(source[name], target[name], locks):
            yield name, message
        for message in reassigned(*shared_assignments(source[name], target[name], locks)):
            yield name, message
        for message in semantic_changes(en["signals"], fa["signals"]):
            yield name, message
        for field in ("groups", "rates"):
            for message in reassigned(en[field], fa[field]):
                yield name, message
        if exact:
            # Ordinary English prose gets translated. Inspect only surviving
            # Latin tokens and explicitly locked terms for omissions.
            for key in list(left):
                if key[0] == "latin" and key not in right:
                    del left[key]
        for kind, token in sorted(left.keys() | right.keys()):
            before, after = left[kind, token], right[kind, token]
            if before != after:
                yield name, f"{kind} {token!r}: source {before}, translation {after}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--terms", type=Path)
    parser.add_argument("--source-exact", action="store_true")
    parser.add_argument("--claims", type=Path, nargs=2, metavar=("SOURCE", "TARGET"),
                        help="compare evidence-backed JSONL claim records")
    parser.add_argument("--persian-review", type=Path,
                        help="verify the frozen output of review-persian.py against the translation")
    parser.add_argument("--export-review", type=Path, help="write new blind JSONL packets")
    parser.add_argument("--hybrid-report", type=Path, help="new JSON report requiring full semantic review")
    parser.add_argument("--judge-timeout", type=int, default=120, help="seconds per adapter call")
    judge = parser.add_mutually_exclusive_group()
    judge.add_argument("--judge-adapter", nargs=argparse.REMAINDER,
                       help="last option: independent reviewer command and arguments")
    judge.add_argument("--verdicts", type=Path, help="require complete JSONL judge responses")
    parser.add_argument("--summary", action="store_true", help="report whole-document coverage")
    args = parser.parse_args()
    if args.hybrid_report and args.export_review:
        parser.error("export requests separately before combining verdicts")
    if args.hybrid_report and not (args.verdicts or args.judge_adapter):
        parser.error("--hybrid-report requires --verdicts or --judge-adapter")
    try:
        terms, exact, locks = ledger(args.terms)
        source, target = sections(args.source), sections(args.target)
        if args.persian_review:
            frozen = json.loads(args.persian_review.read_text(encoding="utf-8"))
            current = {name: inspect_text(text, "fa") for name, text in target.items()}
            if frozen != current:
                raise ValueError("Persian review differs from current evidence; regenerate after editing")
        differences = list(compare(source, target, terms, exact or args.source_exact, locks))
        if args.claims:
            left = read_claims(args.claims[0], source)
            right = read_claims(args.claims[1], target)
            differences.extend(compare_claims(left, right))
            print(f"Claims: {len(left)} source, {len(right)} translation")
        reviews = {}
        if args.hybrid_report:
            if source.keys() != target.keys():
                raise ValueError("resolve unaligned sections before hybrid review")
            if args.hybrid_report.exists():
                raise ValueError("choose a new hybrid report path")
        if args.verdicts:
            reviews = dict(independent_review.verdicts(args.verdicts, source, target))
        elif args.judge_adapter is not None:
            reviews = independent_review.run_adapter(source, target, args.judge_adapter, args.judge_timeout)
        if args.hybrid_report:
            counts = independent_review.combine(args.hybrid_report, source, target, differences, reviews)
            print("Hybrid:", " ".join(f"{key}={value}" for key, value in counts.items()))
        for name, issues in reviews.items():
            for issue in issues:
                differences.append((name, f"judge {issue['quote']!r}: {issue['reason']!r}"))
        if args.export_review:
            independent_review.export(args.export_review, source, target)
        if args.summary:
            aligned = source.keys() & target.keys()
            print(f"Sections: {len(source)} source, {len(target)} translation, "
                  f"{len(aligned)} aligned, {len(set(s for s, _ in differences))} flagged")
    except (OSError, ValueError, csv.Error, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    for section, message in differences:
        print(f"{section}: {message}")
    print(f"Fidelity: {len(differences)} differences to review")
    return int(bool(differences))


if __name__ == "__main__":
    sys.exit(main())
