#!/usr/bin/env python3
"""Compare aligned plain text or Markdown. Exit 1 for discrepancies, 2 for input errors."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import re
import sys
import unicodedata

from claims import compare_claims, read_claims

SECTION = re.compile(r"(?m)^@@[ \t]+(\S+)[ \t]*$")
PROTECTED = re.compile(
    r"(?P<code>\x60{3}.*?\x60{3}|\x60[^\x60\n]+\x60)"
    r"|(?P<formula>\$\$.*?\$\$|\$[^$\n]+\$|\\\(.*?\\\)|\\\[.*?\\\])"
    r"|(?P<url>https?://[^\s<>()\]]+)"
    r"|(?P<citation>\[\d+(?:[\s,،–-]+\d+)*\])"
    r"|(?P<version>(?<!\w)v?\d+(?:\.\d+){2,}(?:[-+][\w.-]+)?)"
    r"|(?P<identifier>(?<![A-Za-z0-9_])(?:[A-Za-z][A-Za-z0-9_]*_[A-Za-z0-9_]+|"
    r"[A-Z]{2,}[A-Za-z0-9]*|[A-Za-z]+[A-Z][a-z]+[A-Za-z0-9]*)(?![A-Za-z0-9_]))",
    re.S)
INTERVAL = re.compile(
    r"(?<!\w)([+−-]?\d+(?:\.\d+)?)\s*(?:–|—|-|\bto\b|تا)\s*([+−-]?\d+(?:\.\d+)?)")
QUANTITY = re.compile(
    r"(?<![A-Za-z0-9_])(?:[<>≤≥]=?\s*)?[+−-]?(?:\d+(?:[.,]\d+)*|\.\d+)"
    r"(?:[eE][+−-]?\d+)?(?:[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)?"
    r"(?:[ \t]*(?:%|°[CF]|[kMGT]?i?[Bb](?:/s)?|[numµμkMG]?(?:Hz|s|g|m|L|V|A|W|Pa|J|mol)"
    r"(?:/[a-zA-Z]+)?[²³]?)(?![A-Za-z]))?")
LABEL = re.compile(
    r"(?<!\w)(Figure|Fig\.?|Table|Eq\.?|Equation|Section|Chapter|Appendix|"
    r"شکل|جدول|معادله|بخش|فصل|پیوست)\s*\(?([0-9]+(?:\.[0-9]+)*|(?-i:[A-Z])\b)", re.I)
LABELS = dict(zip("figure fig table eq equation section chapter appendix".split(),
                  "شکل شکل جدول معادله معادله بخش فصل پیوست".split()))
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٪", "01234567890123456789.%")


def sections(path):
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.strip():
        raise ValueError(f"{path}: empty document")
    chunks = SECTION.split(raw)
    result = {}
    if chunks[0].strip():
        result["(body)"] = chunks[0]
    for name, body in zip(chunks[1::2], chunks[2::2]):
        if name in result or not body.strip():
            raise ValueError(f"{path}: duplicate or empty section {name}")
        result[name] = body
    return result


def ledger(path):
    if not path:
        return set(), False
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    exact = any(re.fullmatch(r"#\s*(policy:\s*source-exact|english_forms:\s*preserve-source)\s*", line)
                for line in lines)
    data = [line for line in lines if line.strip() and not line.lstrip().startswith("#")]
    if not data:
        return set(), exact
    has_header = data[0].split("\t")[:2] in (["source", "output"], ["english", "output"])
    rows = csv.DictReader(data, delimiter="\t",
                          fieldnames=None if has_header else ["source", "output"])
    terms = set()
    for row in rows:
        term = row.get("source") or row.get("english")
        if term and re.search("[A-Za-z]", row.get("output") or ""):
            terms.add(term.strip())
    return terms, exact


# Only compare unambiguous assignments. Word order varies across languages.
CLAUSE = re.compile(r"[؛;،\n]|[.,](?!\d)|\b(?:and|versus|vs|و|در مقابل)\b", re.I)
GROUP = re.compile(
    r"\b(?:(?P<control>control|شاهد|کنترل)|(?P<treatment>treatment|درمان|درمانی)"
    r"|(?P<intervention>intervention|مداخله)|(?P<placebo>placebo|دارونما)"
    r"|(?:group|arm|گروه|بازو(?:ی)?)\s+(?P<label>(?-i:[A-Z])))\b", re.I)


def assignments(text):
    pairs = {}
    for clause in CLAUSE.split(text):
        groups = list(GROUP.finditer(clause))
        values = QUANTITY.findall(clause)
        if len(groups) != 1 or len(values) != 1:
            continue
        group = groups[0]["label"] or groups[0].lastgroup
        pairs.setdefault(group, Counter())[re.sub(r"\s+", "", values[0])] += 1
    return pairs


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
    return items, assignments(normalized)


def compare(source, target, terms, exact):
    if source.keys() == target.keys() and list(source) != list(target):
        yield "(document)", "section order differs"
    for name in dict.fromkeys([*source, *target]):
        if name not in target or name not in source:
            yield name, "missing section" if name in source else "extra section"
            continue
        left, source_groups = inventory(source[name], terms, exact)
        right, target_groups = inventory(target[name], terms, exact)
        for message in reassigned(source_groups, target_groups):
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
    args = parser.parse_args()
    try:
        terms, exact = ledger(args.terms)
        source, target = sections(args.source), sections(args.target)
        differences = list(compare(source, target, terms, exact or args.source_exact))
        if args.claims:
            left = read_claims(args.claims[0], source)
            right = read_claims(args.claims[1], target)
            differences.extend(compare_claims(left, right))
            print(f"Claims: {len(left)} source, {len(right)} translation")
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    for section, message in differences:
        print(f"{section}: {message}")
    print(f"Fidelity: {len(differences)} differences to review")
    return int(bool(differences))


if __name__ == "__main__":
    sys.exit(main())
