#!/usr/bin/env python3
"""List, commission, check and show the benchmark of a field: its great works and the proof it demands."""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import agent_review
import audit

PROTOCOL = "research-kingdom/benchmark/1"
FOLDER = Path(__file__).resolve().parents[1] / "references" / "benchmarks"
GENERAL = "general"
FORMS = ("theory", "proof", "experiment", "field study", "measurement", "method", "design", "synthesis",
         "interpretation")
WORK = ("before", "saw", "settled", "followed", "system")
PROOF = ("demand", "who", "failed")
LEAST = {"works": 6, "proof": 4, "ordinary": 1, "traps": 2}
BUILDERS = {
    "builder-1": ("research_discipline", "Begin with the bodies that decide what counts as proof in this field, and with "
                                         "the works that forced them to change their standards."),
    "builder-2": ("research_originality", "Begin with the beliefs that this field has given up, and look for the works "
                                          "that ended them."),
}
BUILDER = """# Benchmark of a field · {builder}

You are `{role}`. Somebody will later judge a new work of this field. You do not know which one, and nobody will tell you. Your task is to say what the best that this field has ever done looks like, so that the bar stands before anybody looks at the new work.

- Field: {field}
- What the field studies: {object}
- Kind of work: {kind}

{start} Work alone. Read the sources themselves, and never cite a page that you have not opened.

## What to find

1. **The system of this field.** Which parts act on each other, what do they make together, how does the whole act back on the parts, and which question about this is still open?
2. **Eight to twelve great works**, in at least three different forms. A work enters only if both hold.
   - It changed what the field knows or does. A source that is independent of its authors has to say so.
   - It began with a particular case or problem and showed how the system behind it runs. Name the step of the work that shows this. A work that only solved its own case does not enter, however famous it is.
   Leave a place empty rather than fill it with a good work. If the field has too few works of this rank, take the wider field and say so.
3. **Five or more demands on proof** that the strictest people of this field make. Name a case that went wrong because the demand was ignored.
4. **One or two good, ordinary, published works** and the step that separates them from the great ones.
5. **Three traps.** Describe what looks like a great work in this field and lacks the decisive thing.

## What to return

Return one JSON object and nothing else. Write plain English and complete sentences. Every link begins with https:// and leads to a page that you have opened.

```json
{skeleton}
```

`form` is one of: {forms}. `before` says what people believed. `saw` gives the idea in one sentence without the method. `settled` says what decided the matter. `followed` says what people did differently. `system` tells in one or two sentences how the parts make the whole and how the whole acts back, as the work itself shows it. `link` leads to the work and `shown_by` to the independent source.
"""
CHALLENGER = """# Benchmark of a field · challenger

Two researchers have drawn up a benchmark for the field "{field}" ({object}). It will decide how high the bar stands for every new work of the kind "{kind}". You took no part in it. Bring down whatever does not deserve its place.

Attack every work on the list with these questions, and open the sources.

1. Did it really change what the field knows or does, and does the independent source say so?
2. Is the story true? Check dates, names, numbers and who found it first.
3. Which step of the work itself shows how a system runs, or does only the entry say so?
4. Is a greater work missing, or a form of work?

Then attack the demands on proof, the ordinary works and the traps in the same way. Is a demand too weak for the strictest people of the field?

Return one JSON object and nothing else.

```json
{{"works": [{{"id": "...", "attack": "the strongest objection", "answer": "what the sources say to it", "stands": true}}],
 "missing": [{{"work": "...", "link": "https://...", "why": "..."}}],
 "proof": [{{"demand": "...", "objection": "...", "stands": true}}],
 "corrections": [{{"where": "...", "wrong": "...", "right": "...", "link": "https://..."}}]}}
```
"""
SKELETON = {
    "system": {"parts": "...", "whole": "...", "return": "...", "open": "..."},
    "works": [{"id": "author-year", "work": "Author, short title, year", "form": "...", "link": "https://...",
               **{name: "..." for name in WORK}, "shown_by": "https://..."}],
    "proof": [{"demand": "...", "who": "the body or the people who insist on it", "link": "https://...",
               "failed": "a case that went wrong without it"}],
    "ordinary": [{"work": "Author, title, year", "link": "https://...", "missing": "..."}],
    "traps": [{"looks": "...", "lacks": "..."}],
}


def filled(value):
    return isinstance(value, str) and len(value.strip()) > 2 and value.strip() != "..."


def link(value):
    return filled(value) and value.startswith("https://") and "..." not in value


def problems(record):
    """Name everything that keeps a benchmark from being ready. An empty list means that it can carry a formal score."""
    found = []

    def need(ok, message):
        if not ok:
            found.append(message)
        return ok

    need(record.get("protocol") == PROTOCOL, f"protocol has to be {PROTOCOL}")
    for name in ("id", "field"):
        need(filled(record.get(name)), f"fill in {name}")
    covers = record.get("covers")
    need(isinstance(covers, list) and covers and all(map(filled, covers)), "covers has to name the fields that this benchmark fits")
    system = record.get("system") if isinstance(record.get("system"), dict) else {}
    need(all(filled(system.get(name)) for name in SKELETON["system"]), "system needs parts, whole, return and open")

    rows = {}
    for name, least in LEAST.items():
        value = record.get(name)
        rows[name] = [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []
        need(len(rows[name]) >= least, f"{name} needs at least {least} entries")
    ids = [row.get("id") for row in rows["works"]]
    need(all(map(filled, ids)) and len(set(ids)) == len(ids), "every work needs an id of its own")
    for row in rows["works"]:
        name = row.get("id")
        need(filled(row.get("work")) and row.get("form") in FORMS, f"{name}: give the work and one of the forms {', '.join(FORMS)}")
        need(all(filled(row.get(field)) for field in WORK), f"{name}: fill in {', '.join(WORK)}")
        need(link(row.get("link")) and link(row.get("shown_by")) and row["link"] != row["shown_by"],
             f"{name}: needs a link to the work and another, independent source that shows its influence")
        need(filled(row.get("attack")) and filled(row.get("answer")), f"{name}: the challenger's objection and the answer are missing")
    need(len({row.get("form") for row in rows["works"]}) >= 2, "the works need at least two different forms")
    for row in rows["proof"]:
        need(all(filled(row.get(field)) for field in PROOF) and link(row.get("link")),
             f"proof \"{str(row.get('demand'))[:40]}\": needs who demands it, a link and a case that failed without it")
    for row in rows["ordinary"]:
        need(all(filled(row.get(field)) for field in ("work", "missing")) and link(row.get("link")),
             "every ordinary work needs a link and the step that separates it from the great works")
    need(all(filled(row.get(field)) for row in rows["traps"] for field in ("looks", "lacks")), "every trap says what it looks like and what it lacks")
    left = record.get("left_out", [])
    need(isinstance(left, list) and all(isinstance(row, dict) and filled(row.get("work")) and filled(row.get("why")) for row in left),
         "every work in left_out needs the reason why it stays out")

    built = record.get("built") if isinstance(record.get("built"), dict) else {}
    builders = built.get("builders") if isinstance(built.get("builders"), list) else []
    runs = [run.get("run") for run in [*builders, built.get("challenger")] if isinstance(run, dict)]
    need(len(builders) >= 2 and len(runs) == len(builders) + 1 and all(map(filled, runs)) and len(set(runs)) == len(runs),
         "built needs two builders and a challenger with a run of their own")
    need(filled(built.get("date")) and filled(built.get("brief")), "built needs the date and the neutral brief that the builders received")
    return found


def status(record):
    """The general ruler serves every field and settles none, so it never carries a formal score alone."""
    return "GENERAL" if record.get("id") == GENERAL else "DRAFT" if problems(record) else "READY"


def locate(name):
    """A benchmark is named by its id in the Skill or by the path of its file."""
    preset = FOLDER / f"{name}.json"
    path = preset if preset.is_file() else Path(name)
    if not path.is_file():
        raise ValueError(f"No benchmark {name}. `benchmark.py list` shows the presets. For another field build one with "
                         "`benchmark.py brief` as references/benchmark.md explains.")
    return path


def describe(path):
    record = audit.read_json(path)
    ids = [row.get("id") for row in audit.array(record.get("works"), "works")]
    return {"id": audit.label(record.get("id"), "id"), "field": audit.label(record.get("field"), "field"),
            "covers": record.get("covers"), "status": status(record), "works": ids, **agent_review.descriptor(path)}


def verify(entry, folder):
    """The bar is fixed before anybody scores. A changed file no longer fits the plan."""
    path, _ = agent_review.quality_file(audit.obj(entry, "benchmark"), folder)
    if describe(path) != entry:
        raise ValueError("The benchmark differs from the one that the plan locked before the review.")


def works(entry):
    general = describe(FOLDER / f"{GENERAL}.json")["works"]
    return {"field": set(entry["works"]), "all": {*entry["works"], *general}}


def brief(field, about, kind, out):
    """Write the neutral assignments. They contain nothing about the work that will be judged."""
    values = {"field": audit.label(field, "field"), "object": audit.label(about, "object"), "kind": audit.label(kind, "kind")}
    out.mkdir(parents=True)
    skeleton = json.dumps(SKELETON, indent=1)
    for name, (role, start) in BUILDERS.items():
        (out / f"{name}.md").write_text(BUILDER.format(builder=name, role=role, start=start, skeleton=skeleton,
                                                       forms=", ".join(FORMS), **values), encoding="utf-8")
    (out / "challenger.md").write_text(CHALLENGER.format(**values), encoding="utf-8")
    draft = {"protocol": PROTOCOL, "id": "", "field": field, "covers": [], **{name: [] if name != "system" else {} for name in SKELETON},
             "built": {"date": date.today().isoformat(), "brief": f"Field: {field}. Object: {about}. Kind of work: {kind}.",
                       "builders": [{"role": role, "run": "", "model": ""} for role, _ in BUILDERS.values()],
                       "challenger": {"run": "", "model": ""}}}
    (out / "benchmark.json").write_text(json.dumps(draft, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"written": sorted(path.name for path in out.iterdir()),
            "next": "Send each builder its own file in a fresh context. Neither sees the other or the work under review."}


def show(record):
    """Print a benchmark as a page that a reader can judge."""
    system = record.get("system") or {}
    lines = [f"# Benchmark · {record['field']}", "", f"Status: {status(record)}. Covers: {', '.join(record.get('covers') or [])}.", "",
             "| The system of this field | |", "| --- | --- |",
             *(f"| {name.capitalize()} | {system.get(name, '')} |" for name in SKELETON["system"]), "",
             "| Work | Before it | It saw that | What settled it | What followed | How the system runs |",
             "| --- | --- | --- | --- | --- | --- |"]
    lines += [f"| [{row['work']}]({row['link']}) · `{row['id']}` | " + " | ".join(
        f"{row[name]} ([source]({row['shown_by']}))" if name == "followed" else row[name] for name in WORK) + " |" for row in record["works"]]
    lines += ["", "| The strictest people of the field demand | Who | What went wrong without it |", "| --- | --- | --- |"]
    lines += [f"| {row['demand']} | {row['who']} ([source]({row['link']})) | {row['failed']} |" for row in record.get("proof") or []]
    lines += ["", "| Good, ordinary work | What separates it |", "| --- | --- |"]
    lines += [f"| [{row['work']}]({row['link']}) | {row['missing']} |" for row in record.get("ordinary") or []]
    lines += ["", "| It looks like a great work | What it lacks |", "| --- | --- |"]
    lines += [f"| {row['looks']} | {row['lacks']} |" for row in record.get("traps") or []]
    if record.get("left_out"):
        lines += ["", "| Proposed and left out | Why |", "| --- | --- |"]
        lines += [f"| {row['work']} | {row['why']} |" for row in record["left_out"]]
    return "\n".join(lines) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="name the benchmarks that the Skill already has")
    prepare = commands.add_parser("brief", help="write neutral assignments for two builders and a challenger")
    prepare.add_argument("--field", required=True)
    prepare.add_argument("--object", required=True, help="what the field studies, without a word about the work under review")
    prepare.add_argument("--kind", required=True, help="for example field experiment, theory or design")
    prepare.add_argument("--out", type=Path, required=True)
    for name, text in (("check", "say whether a benchmark is ready and what is missing"), ("show", "print it as a page")):
        commands.add_parser(name, help=text).add_argument("benchmark")
    args = parser.parse_args()
    try:
        if args.action == "list":
            result = [{name: row[name] for name in ("id", "field", "covers", "status")}
                      for row in map(describe, sorted(FOLDER.glob("*.json")))]
        elif args.action == "brief":
            result = brief(args.field, args.object, args.kind, args.out)
        else:
            record = audit.read_json(locate(args.benchmark))
            if args.action == "show":
                print(show(record))
                return 0
            result = {"id": record.get("id"), "status": status(record), "missing": problems(record)}
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(args.action == "check" and result["status"] != "READY")


if __name__ == "__main__":
    raise SystemExit(main())
