"""Inventory every paragraph, then verify the reader's answers and chapter joins."""
import argparse
import json
from pathlib import Path

from agent_review import digest
from chair_quotes import manuscript_paragraphs


def inventory(source):
    paragraphs = manuscript_paragraphs(source)
    if not paragraphs:
        raise ValueError("No readable paragraphs. Check the render and supply an accessible source.")
    return dict(source_sha256=digest(source), joins=[], paragraphs=[
        dict(id=i, opening=text[:64], role="", chapter="", why="", answer="", basis="", use="",
             verdict="OPEN") for i, text in enumerate(paragraphs, 1)
    ])


def check(record, source, label, expected=None):
    if not isinstance(record, dict) or record.get("source_sha256") != digest(source):
        raise ValueError("Bind paragraph review to the submitted source")
    if expected is not None and record["source_sha256"] != expected:
        raise ValueError("Wrong manuscript for paragraph review")
    original = inventory(source)["paragraphs"]
    rows = record.get("paragraphs")
    if not isinstance(rows, list) or len(rows) != len(original):
        raise ValueError("Keep every source paragraph in order")
    chapters, seen, issues = [], set(), []
    for item, src in zip(rows, original):
        if (not isinstance(item, dict) or type(item.get("id")) is not int
                or item["id"] != src["id"] or item.get("opening") != src["opening"]):
            raise ValueError("Missing, duplicated or displaced paragraph")
        role = item.get("role")
        if role == "STRUCTURE":
            label(item.get("reason"), "non-prose reason")
            continue
        if role not in ("QUESTION", "DEFINITION", "THEORY", "METHOD", "EVIDENCE", "LIMIT",
                        "TRANSITION", "INTERPRETATION", "CONCLUSION", "CONTEXT"):
            raise ValueError("Assign a paragraph function")
        chapter = label(item.get("chapter"), "chapter")
        if not chapters or chapter != chapters[-1]:
            if chapter in chapters:
                raise ValueError("Use distinct consecutive chapter identifiers")
            chapters.append(chapter)
        key = tuple(label(item.get(k), k) for k in ("why", "answer", "basis", "use"))
        if key in seen:
            raise ValueError("Review each paragraph in its own context")
        seen.add(key)
        if item.get("verdict") not in ("WORKS", "REPEAT", "ORPHAN", "GAP", "OPEN"):
            raise ValueError("Record paragraph verdict")
        if item["verdict"] != "WORKS":
            label(item.get("effect"), "effect of unresolved paragraph")
            issues.append(item["id"])
    if not chapters:
        raise ValueError("No prose reviewed")
    joins = record.get("joins")
    if not isinstance(joins, list) or len(joins) != len(chapters) - 1:
        raise ValueError("Check each adjacent chapter pair")
    for i, link in enumerate(joins):
        if not isinstance(link, dict) or [link.get("from"), link.get("to")] != chapters[i:i + 2]:
            raise ValueError("Match each join to the chapter order")
        for field in ("result", "next_question", "dependency", "location"):
            label(link.get(field), field)
        if link.get("verdict") not in ("WORKS", "GAP", "OPEN"):
            raise ValueError("Review chapter dependency")
        if link["verdict"] != "WORKS":
            issues.append(chapters[i:i + 2])
    return dict(prose=len(seen), structural=len(rows)-len(seen), joins=len(joins), issues=issues)


if __name__ == "__main__":
    from institute_review import evidence_label
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.out:
        data = inventory(args.source)
        with args.out.open("x", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
    else:
        result = check(json.loads(args.check.read_text(encoding="utf-8")), args.source, evidence_label)
        print(json.dumps(result, ensure_ascii=False))
        raise SystemExit(int(bool(result["issues"])))
