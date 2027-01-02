"""The Taste desk decides whether a manuscript is worth a review. A rejection is a Taste score of 0. No model calls.

ideas  prints the core ideas of good works, or those that contain the given words.
card   locks the manuscript and writes the empty record.
check  verifies the quotations and the rules and writes the editor's report. Exit 0 is SEND, 1 is REJECT, 2 is a faulty record.
"""
import argparse
import opportunities
import json
from pathlib import Path
import sys

import agent_review
import desk_audit
import economic_expression as eres
import desk_report
import desk_whole
import opinion
from chair_quotes import manuscript_paragraphs
from institute_scores import plain, quoted

PROTOCOL = "research-kingdom/taste-desk/5"
OLDER = "research-kingdom/taste-desk/4"  # knows papers only and has no audit
LIBRARY = Path(__file__).resolve().parents[1] / "references" / "core-ideas.json"
LINKS = {"Fact": ("01", "02"), "Judgment": ("03", "04", "05"), "System": ("06", "07"), "Evidence": ("08",)}
NUMBERS = tuple(number for numbers in LINKS.values() for number in numbers)
LEVELS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII")
STEP = ("question", "evidence", "right", "wrong", "changes")
REASONS = ("QUESTION", "EVIDENCE", "REASONING", "SUBJECT", "COMPLETE")
WHOLE = 8000  # signs without spaces. A shorter text is an abstract or a summary.
GROUNDS = {"PHENOMENON": 1, "BROKEN": 2, "ORIGIN": 1, "EVIDENCE": 1, "COLLECTION": 2, "REMAINS": 1}  # the least number of quotations


def library():
    return json.loads(LIBRARY.read_text(encoding="utf-8"))["ideas"]


def card(source, language="en", form="paper", economics=False):
    entry = {"run": "", "model": "", "idea": "", "questions": {number: {"answer": "", "quote": "", "missing": ""} for number in NUMBERS}, "outside": "",
             "strength": {"what": "", "quote": ""}, "five": [{"answer": "", "quote": "", "ask": ""} for _ in range(5)],
             "levels": {level: {"answer": "", "quote": "", "from": "", "missing": "", "ask": ""} for level in LEVELS},
             "stop": {"level": "", "reason": "", "why": "", "quote": ""},
             "next": {"level": "", **{name: "" for name in STEP}}, "advice": [dict(opinion.ADVICE)],
             "audit": desk_audit.empty(),
             "nearest": [{"id": "", "shares": "", "lacks": ""} for _ in range(3)], "decision": "", "faults": []}
    if form != "paper":
        entry["whole"] = desk_whole.empty(form)
    if economics:
        entry.update(economics=eres.template(eres.DESK), expression_tags=[])
    return {**({"expression_policy": eres.POLICY} if economics else {}), "protocol": PROTOCOL, "form": form, "language": language, "source": agent_review.descriptor(source), "editors": [entry]}


def said(record, name, where):
    value = record.get(name) if isinstance(record, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} needs `{name}`.")
    return value.strip()


def rows(record, name, where):
    value = record.get(name)
    if not isinstance(value, list) or not all(isinstance(row, dict) for row in value):
        raise ValueError(f"{where} needs the list `{name}`.")
    return value


def guide(entry, found, where):
    """Verify the part of the report that leads the author on. It asks and never answers."""
    strength = entry.get("strength")
    said(strength, "what", f"{where}, strength")
    found(strength.get("quote"), f"{where}, strength")
    asks = []

    def ask(row, name, place):
        value = said(row, name, place)
        if not value.endswith(("?", "？")):
            raise ValueError(f"{place}: `{name}` is a question to the author and ends with a question mark.")
        if any(value == question for language in desk_report.LEVELS.values() for _, question in language) or \
                any(value in language for language in desk_report.FIVE.values()):
            raise ValueError(f"{place}: ask about this work. The general question alone leads nobody on.")
        asks.append(value)

    five = rows(entry, "five", where)
    if len(five) != 5:
        raise ValueError(f"{where} reads with five questions.")
    for n, row in enumerate(five, 1):
        place = f"{where}, reading question {n}"
        if not isinstance(row.get("answer"), str):
            raise ValueError(f"{place} needs `answer`, which stays empty when the work does not answer it.")
        if row["answer"].strip():
            found(row.get("quote"), place)
        ask(row, "ask", place)
    levels = entry["levels"]
    lacks = [level for level in LEVELS if levels[level]["answer"] == "no"]
    for level in lacks:
        ask(levels[level], "ask", f"{where}, level {level}")
    if len(set(asks)) != len(asks):
        raise ValueError(f"{where} asks the same question twice. Each level and each reading question opens something of its own.")
    step = entry.get("next")
    beside = [level for level in LEVELS[1:] if levels[level]["answer"] == "yes" and not str(levels[level].get("from") or "").strip()]
    if not lacks and not beside:
        if step:
            raise ValueError(f"{where}: all twelve levels are reached. Leave `next` empty as {{}}.")
        return
    if not isinstance(step, dict) or step.get("level") not in lacks + beside:
        raise ValueError(f"{where}: `next` names a level that the work does not contain yet: {', '.join(lacks + beside)}.")
    for name in STEP:
        said(step, name, f"{where}, next step")
    ask(step, "question", f"{where}, next step")


def chain(levels):
    """Return how many levels the work climbs before two in a row are missing or one merely stands beside the others."""
    top = 0
    for place, level in enumerate(LEVELS, 1):
        row = levels[level]
        if row["answer"] == "yes":
            if place > 1 and not (top and place - top <= 2 and str(row.get("from") or "").strip()):
                break
            top = place
    return top


def editor(entry, text, known, where, form="paper", audited=True):
    """Return the decision, the grounds, the open questions, the links without a yes, the levels and where they end."""
    for name in ("run", "model", "idea"):
        said(entry, name, where)

    def found(quote, place):
        if not isinstance(quote, str) or not plain(quote).strip() or not quoted(quote, text):
            raise ValueError(f"{place}: this passage does not stand in the manuscript: {quote!r}")

    questions = entry.get("questions")
    if not isinstance(questions, dict) or set(questions) != set(NUMBERS):
        raise ValueError(f"{where} answers the eight questions 01 to 08.")
    yes = set()
    for number, row in sorted(questions.items()):
        place = f"{where}, question {number}"
        if not isinstance(row, dict) or row.get("answer") not in ("yes", "no"):
            raise ValueError(f"{place}: answer yes or no.")
        if row["answer"] == "yes":
            found(row.get("quote"), place)
            yes.add(number)
        else:
            said(row, "missing", place)
    outside = entry.get("outside")
    if not isinstance(outside, str):
        raise ValueError(f"{where} needs `outside`, which stays empty when people have a part in the subject.")
    levels = entry.get("levels")
    if not isinstance(levels, dict) or set(levels) != set(LEVELS):
        raise ValueError(f"{where} answers the twelve levels I to XII.")
    for level in LEVELS:
        row, place = levels[level], f"{where}, level {level}"
        if not isinstance(row, dict) or row.get("answer") not in ("yes", "no"):
            raise ValueError(f"{place}: answer yes or no.")
        if row["answer"] == "yes":
            found(row.get("quote"), place)
        else:
            said(row, "missing", place)
    top, stop = chain(levels), entry.get("stop")
    end = LEVELS[top - 1] if top else ""
    if not isinstance(stop, dict) or stop.get("level") != end:
        raise ValueError(f"{where}: by these answers the chain ends at {end or 'no level at all'}. Record this in `stop`.")
    if stop.get("reason") not in REASONS or (stop["reason"] == "COMPLETE") != (top == len(LEVELS)):
        raise ValueError(f"{where}: the reason of the stop is one of {', '.join(REASONS)}, and COMPLETE belongs to XII.")
    said(stop, "why", f"{where}, stop")
    found(stop.get("quote"), f"{where}, stop")
    teaches = not audited or desk_audit.check(entry.get("audit"), said, rows, found, where)
    early = top < 5 and not outside.strip()
    more = form == "paper" or desk_whole.check(entry.get("whole"), form, LEVELS, said, rows, found, where)
    guide(entry, found, where)
    opinion.advice(entry.get("advice"), text, where)
    cut = [] if outside.strip() else [link for link, numbers in LINKS.items() if not yes & set(numbers)]
    nearest = rows(entry, "nearest", where)
    names = [said(row, "id", where) for row in nearest]
    if len(set(names)) != 3 or len(names) != 3 or not set(names) <= known:
        raise ValueError(f"{where} compares with three different works of the list. See `taste_desk.py ideas`.")
    for row in nearest:
        said(row, "shares", where)
        said(row, "lacks", where)
    faults = rows(entry, "faults", where)
    decision = entry.get("decision")
    if decision not in ("SEND", "REJECT") or (decision == "REJECT") != bool(faults):
        raise ValueError(f"{where} decides SEND without a fault or REJECT with at least one.")
    if decision == "SEND" and cut:
        raise ValueError(f"{where} finds no yes for {', '.join(cut)}. The circle is cut there, so the work is not sent on.")
    if decision == "SEND" and early:
        raise ValueError(f"{where}: the chain ends before level V, where people judge and choose, so the work is not sent on.")
    if decision == "SEND" and not more:
        raise ValueError(f"{where}: the {form} proves nothing beyond its chapters, so it is not sent on.")
    if decision == "SEND" and not teaches:
        raise ValueError(f"{where}: nothing remains once the cases are forgotten, so the work is not sent on.")
    if any(fault.get("ground") == "REMAINS" for fault in faults) and (teaches or not audited):
        raise ValueError(f"{where}: REMAINS needs a no to the theory without its cases.")
    if any(fault.get("ground") == "COLLECTION" for fault in faults) and more:
        raise ValueError(f"{where}: COLLECTION belongs to a thesis or a book whose `beyond` is answered with no.")
    if any(fault.get("ground") == "ORIGIN" for fault in faults) and not (set(cut) - {"Evidence"} or early):
        raise ValueError(f"{where}: ORIGIN needs a link without any yes or a chain that ends before level V.")
    if any(fault.get("ground") == "EVIDENCE" for fault in faults) and "Evidence" not in cut:
        raise ValueError(f"{where}: EVIDENCE needs a no to question 08.")
    for fault in faults:
        ground = fault.get("ground")
        if ground not in GROUNDS:
            raise ValueError(f"{where}: the grounds are {' and '.join(GROUNDS)}.")
        quotes = fault.get("quotes")
        if not isinstance(quotes, list) or len({q for q in quotes if isinstance(q, str)}) < GROUNDS[ground]:
            raise ValueError(f"{where}: {ground} needs {GROUNDS[ground]} quoted passage(s) at the exact place.")
        for quote in quotes:
            found(quote, f"{where}, fault")
        for name in ("step", "searched", "opens"):
            said(fault, name, f"{where}, fault")
    return decision, {fault["ground"] for fault in faults}, sorted(set(NUMBERS) - yes), cut, levels, top


def check(record, folder):
    """Apply the rules of the desk to a filled record."""
    if not isinstance(record, dict) or record.get("protocol") not in (PROTOCOL, OLDER):
        raise ValueError("Use the record that `taste_desk.py card` writes.")
    form = record.get("form") if record["protocol"] == PROTOCOL else "paper"
    new = [name for name in ("form", "whole", "audit") for part in (record, *(record.get("editors") or [])) if isinstance(part, dict) and name in part]
    if record["protocol"] == OLDER and new:
        raise ValueError(f"A record of protocol {OLDER} has no `{new[0]}`. Use the record that `taste_desk.py card` writes now.")
    if form == "paper" and "whole" in new:
        raise ValueError("`whole` belongs to a thesis or a book. Take it out, or name the form.")
    if form not in desk_whole.FORMS:
        raise ValueError(f"`form` is one of {', '.join(desk_whole.FORMS)}.")
    if record.get("language") not in desk_report.WORDS:
        raise ValueError(f"`language` is one of {', '.join(desk_report.WORDS)}. The editors write in it, and the report uses it.")
    source, _ = agent_review.quality_file(record.get("source"), folder)
    paragraphs = manuscript_paragraphs(Path(source))
    if paragraphs is None:
        raise ValueError("The desk needs a manuscript whose text can be read, such as Word or Markdown.")
    text, known = plain(" ".join(paragraphs)), {row["id"] for row in library()}
    editors = rows(record, "editors", "The record")
    if not 1 <= len(editors) <= 2:
        raise ValueError("One editor can send a work on. A rejection takes two.")
    found = [editor(entry, text, known, f"Editor {n}", form, record["protocol"] == PROTOCOL) for n, entry in enumerate(editors, 1)]
    if len({entry["run"].strip() for entry in editors}) != len(editors):
        raise ValueError("The second editor reads alone in a run of its own.")
    if len(editors) == 2:
        first, second = ({plain(row["do"]).casefold() for row in entry["advice"]} for entry in editors)
        if first & second:
            raise ValueError("The two editors give the same advice in the same words. Each one writes its own.")
    if "expression_policy" in record or any("economics" in e for e in editors):
        eres.require(record.get("expression_policy") == eres.POLICY, "economics desk policy missing or changed")
        eres.desk(editors, " ".join(paragraphs))
    wants = [row[0] for row in found]
    if "REJECT" in wants and len(text) < WHOLE:
        raise ValueError("A rejection needs the whole manuscript. This text is as short as an abstract.")
    if wants == ["REJECT"]:
        raise ValueError("A rejection takes a second editor who reads alone.")
    lowest = min(range(len(found)), key=lambda n: found[n][5])
    climbed = {"lead": lowest, "contains": [level for level in LEVELS if all(row[4][level]["answer"] == "yes" for row in found)],
               "stop": {name: editors[lowest]["stop"][name] for name in ("level", "reason", "why")}}
    if wants == ["REJECT", "REJECT"]:
        shared = sorted(found[0][1] & found[1][1])
        if shared:
            faults = [{"editor": n, **fault} for n, entry in enumerate(editors, 1) for fault in entry["faults"]
                      if fault["ground"] in shared]
            return {**climbed, "decision": "REJECT", "taste_score": 0, "grade": None, "grounds": shared, "faults": faults,
                    "cut": [link for link in LINKS if all(link in row[3] for row in found)]}
    return {**climbed, "decision": "SEND", "taste_score": None, "agreed": len(set(wants)) == 1 and wants[0] == "SEND",
            "open": sorted({number for row in found for number in row[2]})}


def report(path, record, result):
    """Write the complete report beside the record. No reading of the desk ends without one."""
    out = Path(path).with_suffix(".report.md")
    body = desk_report.render(record, result, {row["id"]: row for row in library()})
    if "expression_policy" in record:
        body += "\n" + eres.report(record)
    out.write_text(body, encoding="utf-8", newline="\n")
    return out


def form_of(source, named):
    """Return the form that was named. A text as long as a book is never read as a paper by mistake."""
    if named:
        return named
    paragraphs = manuscript_paragraphs(Path(source))
    if paragraphs and len(plain(" ".join(paragraphs))) >= desk_whole.LONG:
        raise ValueError("This text is as long as a thesis or a book. Name what it is with --form.")
    return "paper"


def admit(path, source):
    """Return the descriptor of a desk record that sends exactly this manuscript to the review."""
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    result = check(record, Path(path).resolve().parent)
    if record["protocol"] != PROTOCOL:
        raise ValueError("This desk record comes from an earlier version and has no audits. Give the work a new desk reading.")
    if record["source"]["sha256"] != agent_review.digest(source):
        raise ValueError("The desk has read another version. A changed manuscript gets a new desk reading.")
    report(path, record, result)
    opportunities.handoff(path, record["source"]["sha256"], "Taste desk", result["decision"])
    if result["decision"] == "REJECT":
        raise ValueError("The Taste desk has rejected this work with a Taste score of 0. No review follows.")
    return agent_review.descriptor(path)


def show(result):
    print(f"levels: {', '.join(result['contains']) or 'none'}")
    print(f"the chain ends at {result['stop']['level'] or 'no level'} | {result['stop']['reason']} | {result['stop']['why']}")
    if result["decision"] == "SEND":
        print("SEND | the review may begin" + ("" if result["agreed"] else ". The editors did not agree on a rejection"))
        print(f"open questions: {', '.join(result['open']) or 'none, all eight are answered'}")
        return
    print(f"REJECT | Taste score 0 | {', '.join(result['grounds'])} | no review and no grade")
    if result["cut"]:
        print(f"no answer in the link: {', '.join(result['cut'])}")
    for fault in result["faults"]:
        print(f"\nEditor {fault['editor']} · {fault['ground']}")
        for quote in fault["quotes"]:
            print(f"  passage: {quote}")
        print(f"  step:    {fault['step']}\n  opens:   {fault['opens']}")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest="action", required=True)
    find = actions.add_parser("ideas")
    find.add_argument("words", nargs="*")
    make = actions.add_parser("card")
    make.add_argument("--economics", action="store_true", help="include six ERES/1 desk readings")
    make.add_argument("--source", type=Path, required=True)
    make.add_argument("--out", type=Path, required=True)
    make.add_argument("--language", choices=tuple(desk_report.WORDS), default="en", help="the language of the author's report")
    make.add_argument("--form", choices=desk_whole.FORMS, help="a thesis or a monograph is also read as one work, chapter by chapter")
    verify = actions.add_parser("check")
    verify.add_argument("record", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "ideas":
            for row in library():
                if all(word.casefold() in " ".join(row.values()).casefold() for word in args.words):
                    print(f"{row['id']} | {row['work']}\n  expected: {row['expected']}\n  idea:     {row['idea']}")
            return 0
        if args.action == "card":
            record = card(args.source, args.language, form_of(args.source, args.form), economics=args.economics)
            with args.out.open("x", encoding="utf-8", newline="\n") as file:
                json.dump(record, file, ensure_ascii=False, indent=2)
            return 0
        record = json.loads(args.record.read_text(encoding="utf-8"))
        result = check(record, args.record.resolve().parent)
        show(result)
        print(f"report: {report(args.record, record, result)}")
        if record["protocol"] == PROTOCOL:
            opportunities.handoff(args.record, record["source"]["sha256"], "Taste desk", result["decision"])
        return result["decision"] == "REJECT"
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
