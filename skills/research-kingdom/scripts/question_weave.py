"""Check that the questions woven into a manuscript are supported and answered there. Standard library only, no model calls."""
import argparse
import json
from pathlib import Path
import re
import sys

PROTOCOL = "RK-QW/1"
REACH = 6000  # characters between a question and its answer, about three pages
PREMISE = ("OBSERVED", "DERIVED")
ANSWER = ("ANSWERED", "CONDITIONAL")


def plain(text):
    for old, new in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("\u00a0", " ")):
        text = text.replace(old, new)
    return re.sub(r"\s+", " ", text).strip()


def asked(text):
    """Every sentence that ends in a question mark."""
    return [s.strip() for s in re.findall(r"[^.?!。？！]*[?？]", text) if s.strip(" ?？\"'”)")]


def quoted(item, name, problems, label):
    value = item.get(name) if isinstance(item, dict) else None
    if not isinstance(value, str) or not value.strip():
        problems.append(f"{label}: {name} is missing")
        return ""
    return plain(value)


def check(record, manuscript, abstract=None):
    problems, text = [], plain(manuscript)
    if not isinstance(record, dict) or record.get("protocol") != PROTOCOL:
        return [f"The record needs protocol {PROTOCOL}"], []
    questions = record.get("questions")
    if not isinstance(questions, list) or not questions:
        return ["The record names no question"], []
    known, answers, seen = [], {}, set()
    for n, item in enumerate(questions, 1):
        if not isinstance(item, dict):
            problems.append(f"Entry {n}: no record")
            continue
        label = str(item.get("id") or f"Entry {n}")
        if label in seen:
            problems.append(f"{label}: the id is used twice")
        seen.add(label)
        question = quoted(item, "question", problems, label)
        if question and not question.endswith(("?", "？")):
            problems.append(f"{label}: the question does not end in a question mark")
        places = [m.start() for m in re.finditer(re.escape(question), text)] if question else []
        if question and not places:
            problems.append(f"{label}: the question is not in the manuscript")
        premise = item.get("premise") if isinstance(item.get("premise"), dict) else {}
        if premise.get("status") not in PREMISE:
            problems.append(f"{label}: nothing shows that the premise is true. Test it, derive it or leave the question out")
        quote = quoted(premise, "quote", problems, f"{label}, premise")
        if quote and quote not in text:
            problems.append(f"{label}: the passage for the premise is not in the manuscript")
        if quote and question and quote == question:
            problems.append(f"{label}: the question cannot prove its own premise")
        answer = item.get("answer") if isinstance(item.get("answer"), dict) else {}
        if answer.get("status") not in ANSWER:
            problems.append(f"{label}: the work does not answer the question. Keep it for the next study")
        names = ["quote"] + (["condition"] if answer.get("status") == "CONDITIONAL" else [])
        for name in names:
            passage = quoted(answer, name, problems, f"{label}, answer")
            if not passage:
                continue
            found = [m.start() for m in re.finditer(re.escape(passage), text)]
            if not found:
                problems.append(f"{label}: the {name} of the answer is not in the manuscript")
            elif places and not any(0 < a - q <= REACH for a in found for q in places):
                problems.append(f"{label}: the {name} of the answer does not follow the question within {REACH} characters")
            if name == "quote":
                answers[question] = passage
        known.append(question)
    if abstract is not None:
        short = plain(abstract)
        if short.endswith(("?", "？")):
            problems.append("The abstract ends on a question")
        for sentence in asked(short):
            match = next((q for q in known if q and (q in sentence or sentence in q)), None)
            if match is None or answers.get(match, "\0") not in short[short.index(sentence):]:
                problems.append(f"The abstract asks without answering: {sentence}")
    others = [s for s in asked(text) if not any(q and (q in s or s in q) for q in known)]
    return problems, others


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("manuscript", type=Path)
    parser.add_argument("--abstract", type=Path)
    args = parser.parse_args(argv)
    try:
        record = json.loads(args.record.read_text(encoding="utf-8-sig"))
        manuscript = args.manuscript.read_text(encoding="utf-8-sig")
        abstract = args.abstract.read_text(encoding="utf-8-sig") if args.abstract else None
    except (OSError, ValueError) as error:
        print(f"Cannot read the files: {error}", file=sys.stderr)
        return 2
    problems, others = check(record, manuscript, abstract)
    for line in problems:
        print("STOP  " + line)
    for line in others:
        print("ALSO ASKED  " + line)
    print("The questions need work" if problems else "Every recorded question is supported and answered in the text")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
