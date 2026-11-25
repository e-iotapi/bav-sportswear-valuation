#!/usr/bin/env python3
"""Validate Assignment/data/facts.csv: required fields, citations, numeric values, no conflicting duplicates.

Usage: python3 Assignment/scripts/validate_facts.py [facts.csv] [SOURCES.md]
       python3 Assignment/scripts/validate_facts.py --selftest
Exit 0 = valid, 1 = errors (printed one per line).
"""
import csv
import re
import sys
from pathlib import Path

COLUMNS = ["company", "fiscal_year", "period", "statement", "metric", "value", "unit",
           "currency", "basis", "source_id", "page", "extracted_by", "note"]
REQUIRED = [c for c in COLUMNS if c != "note"]
ENUMS = {
    "company": {"adidas", "puma", "on"},
    "period": {"FY", "H1", "Q1", "Q2", "Q3", "Q4", "9M"},
    "statement": {"IS", "BS", "CF", "SEG", "NOTE", "KPI", "MKT"},
    "basis": {"reported", "restated", "non-IFRS"},
}


def source_ids(sources_md: str) -> set[str]:
    ids = set()
    for line in sources_md.splitlines():
        m = re.match(r"\|\s*([a-z]+-[A-Za-z0-9]+-[A-Za-z0-9-]+)\s*\|", line)
        if m:
            ids.add(m.group(1))
    return ids


def validate(rows: list[dict], header: list[str], ids: set[str]) -> list[str]:
    errors = []
    if header != COLUMNS:
        return [f"header must be: {','.join(COLUMNS)}"]
    seen = {}
    for n, r in enumerate(rows, start=2):
        for c in REQUIRED:
            if not (r.get(c) or "").strip():
                errors.append(f"line {n}: missing {c}")
        for c, allowed in ENUMS.items():
            if r.get(c) and r[c] not in allowed:
                errors.append(f"line {n}: {c}={r[c]!r} not in {sorted(allowed)}")
        try:
            float(r.get("value", "").replace(",", ""))
        except ValueError:
            errors.append(f"line {n}: value {r.get('value')!r} is not numeric")
        if r.get("source_id") and r["source_id"] not in ids:
            errors.append(f"line {n}: source_id {r['source_id']!r} not registered in Assignment/data/SOURCES.md")
        key = tuple(r.get(c) for c in ("company", "fiscal_year", "period", "metric", "basis", "source_id"))
        first = seen.setdefault(key, (r.get("value"), n))
        if first[0] != r.get("value"):
            errors.append(f"line {n}: value conflicts with line {first[1]} for same key {key}")
    return errors


def main(argv: list[str]) -> int:
    if argv[1:2] == ["--selftest"]:
        return selftest()
    root = Path(__file__).resolve().parent.parent
    facts = Path(argv[1]) if len(argv) > 1 else root / "data/facts.csv"
    sources = Path(argv[2]) if len(argv) > 2 else root / "data/SOURCES.md"
    with facts.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames or []
    errors = validate(rows, header, source_ids(sources.read_text()))
    for e in errors:
        print(e)
    print(f"facts.csv: {len(rows)} rows, {len(errors)} errors", file=sys.stderr)
    return 1 if errors else 0


def selftest() -> int:
    ids = source_ids("| adidas-AR-FY2024 | adidas | Annual Report | AR | FY2024 | u | p | h | d |")
    assert ids == {"adidas-AR-FY2024"}, ids
    good = dict(zip(COLUMNS, ["adidas", "2024", "FY", "IS", "revenue", "23683", "m", "EUR",
                              "reported", "adidas-AR-FY2024", "210", "filings-analyst", ""]))
    assert validate([good], COLUMNS, ids) == []
    bad = dict(good, value="n/a", page="", source_id="x-AR-1", company="nike")
    errs = validate([bad], COLUMNS, ids)
    assert any("missing page" in e for e in errs), errs
    assert any("not numeric" in e for e in errs), errs
    assert any("not registered" in e for e in errs), errs
    assert any("company=" in e for e in errs), errs
    clash = dict(good, value="99")
    assert any("value conflicts" in e for e in validate([good, clash], COLUMNS, ids))
    assert validate([good, dict(good)], COLUMNS, ids) == []  # exact duplicate is fine
    assert validate([good], COLUMNS[:-1], ids)  # wrong header
    print("selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
