"""Offline candidate checks; every suggestion needs contextual adjudication."""
import argparse
import csv
import re
from pathlib import Path

RULE_VERSION = "ELQA-RULES-V1.0"
ERROR_FIELDS = ("error_id", "unit_id", "start", "end", "original", "code", "severity",
                "status", "origin", "reason", "replacement", "reviewer", "meaning", "duplicate_of")
RULES = (
    ("MS05", re.compile(r"(?<=[A-Za-z]) {2,}(?=[A-Za-z])"), "Repeated internal spaces", " "),
    ("MS01", re.compile(r"(?<=[A-Za-z])[ \t]+(?=[,;:!?])"), "Space before punctuation", ""),
    ("MS05", re.compile(r"(?<=[A-Za-z]),(?=[A-Za-z])"), "Possible missing space after comma", ", "),
    ("RD05", re.compile(r"\b([A-Za-z]+)(?:[ \t]+)\1\b", re.I), "Possible repeated word", None),
    ("MS01", re.compile(r"(?<!\.)\.{2}(?!\.)|,{2,}|;{2,}|:{2,}"), "Possible repeated punctuation", None),
)


def scan_units(units):
    """Return stable candidates with offsets relative to each included unit."""
    rows = []
    for unit in units:
        if unit["kind"] != "INCLUDE":
            continue
        text = unit["text"]
        for code, pattern, reason, replacement in RULES:
            for m in pattern.finditer(text):
                rows.append(dict.fromkeys(ERROR_FIELDS, "") | {
                    "error_id": f"RULE-{len(rows)+1:06d}", "unit_id": unit["unit_id"],
                    "start": str(m.start()), "end": str(m.end()), "original": m.group(),
                    "code": code, "status": "PENDING", "origin": "RULE",
                    "reason": reason, "replacement": replacement if replacement is not None else "",
                })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path, help="New CSV path; never overwrites an existing ledger")
    args = parser.parse_args()
    with (args.folder / "sentences.csv").open(encoding="utf-8-sig", newline="") as f:
        units = list(csv.DictReader(f))
    rows = scan_units(units)
    with args.output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ERROR_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{RULE_VERSION}: {len(rows)} unconfirmed candidates")


if __name__ == "__main__":
    main()
