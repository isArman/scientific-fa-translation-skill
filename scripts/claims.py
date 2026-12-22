"""Validate evidence and compare independently annotated scientific claims."""
import json

REQUIRED = {"id", "section", "quote", "subject", "metric", "polarity"}
OPTIONAL = {"value", "unit", "direction", "baseline", "time", "condition",
            "scope", "certainty", "causality", "evidence", "comparator"}


def unique_fields(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("duplicate claim field")
    return record


def read_claims(path, sections):
    claims = {}
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        where = f"{path}:{number}"
        try:
            row = json.loads(line, object_pairs_hook=unique_fields)
        except ValueError as exc:
            raise ValueError(f"{where}: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{where}: expected a JSON object")
        missing = REQUIRED - row.keys()
        unknown = row.keys() - REQUIRED - OPTIONAL
        if missing or unknown:
            raise ValueError(f"{where}: missing {sorted(missing)}, unknown {sorted(unknown)}")
        for key, value in row.items():
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{where}: expected trimmed nonempty string for {key}")
        if row["polarity"] not in {"positive", "negative", "unclear"}:
            raise ValueError(f"{where}: invalid polarity")
        key = row.pop("id")
        if key in claims:
            raise ValueError(f"{where}: duplicate claim {key}")
        if row.pop("quote") not in sections.get(row["section"], ""):
            raise ValueError(f"{where}: claim {key} quote absent from section")
        claims[key] = row
    if not claims:
        raise ValueError(f"{path}: empty claim file")
    return claims


def compare_claims(source, target):
    for key in sorted(source.keys() | target.keys()):
        left, right = source.get(key), target.get(key)
        if left is None:
            yield right["section"], f"extra claim {key}"
        elif right is None:
            yield left["section"], f"missing claim {key}"
        else:
            for field in sorted(left.keys() | right.keys()):
                before, after = left.get(field), right.get(field)
                if before != after:
                    yield left["section"], f"claim {key} {field}: {before!r} -> {after!r}"
                elif before == "unclear":
                    yield left["section"], f"claim {key} unresolved {field}"
