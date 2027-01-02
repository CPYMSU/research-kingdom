#!/usr/bin/env python3
"""Show how laureates of economics open their dissertations, articles, books and lectures."""

import argparse
import json
import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parents[1] / "references" / "openings.json"
KINDS = ("dissertation", "article", "book", "lecture")


def library():
    return json.loads(LIBRARY.read_text(encoding="utf-8"))


def choose(records, kind=None, family=None, author=None):
    return [row for row in records if (not kind or row["kind"] == kind) and (not family or family.casefold() in row["family"])
            and (not author or author.casefold() in row["author"].casefold())]


def page(records):
    parts = []
    for row in records:
        steps = "\n".join(f"{number}. {step}" for number, step in enumerate(row["steps"], 1))
        note = f"\n\nCheck. {row['check']}" if row.get("check") else ""
        parts.append(f"## {row['author']} · {row['work']} ({row['year']})\n\n{row['kind']} · {row['family']} · [{row['where']}]({row['link']})\n\n"
                     f"> {row['first_sentence']}\n\n{steps}\n\nWords until the question or thesis: {row['words_until_question']}\n\nAvoid. {row['avoid']}{note}")
    return "\n\n".join(parts) + "\n"


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=KINDS)
    parser.add_argument("--family", help="for example turned, proposition, fact, question, definition, case, thesis")
    parser.add_argument("--author")
    parser.add_argument("--list", action="store_true", help="first sentences only")
    args = parser.parse_args()
    found = choose(library(), args.kind, args.family, args.author)
    if not found:
        parser.error("No opening answers to this choice.")
    print("\n".join(f"- {row['author']}, {row['year']} ({row['kind']}, {row['family']}): {row['first_sentence']}" for row in found) if args.list else page(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
