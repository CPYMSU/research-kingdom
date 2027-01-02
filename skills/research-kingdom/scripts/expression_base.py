#!/usr/bin/env python3
"""Commission, check and use the expression base of a field: its concepts, how they are earned, and how its scholars write."""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from functools import lru_cache
from pathlib import Path

import agent_review
import audit
from benchmark import filled, link
from chair_quotes import manuscript_paragraphs

PROTOCOL = "research-kingdom/expression-base/1"
LEDGER = "research-kingdom/expression-ledger/1"
FOLDER = Path(__file__).resolve().parents[1] / "references" / "expression-bases"
LEAST = {"sources": 6, "terms": 12, "moves": 8, "strength": 3, "avoid": 4}
TERM = ("term", "says", "earns", "confused")
MOVE = ("id", "function", "does", "weak", "strong")
FUNCTIONS = ("question", "setting", "concept", "mechanism", "design", "result", "magnitude", "rival", "limit", "implication")
VERDICTS = {
    "KEEP": "The passage already says what it has to say as a scholar of the field would.",
    "NAME": "The passage describes a concept of the field without naming it, and the text already meets its conditions.",
    "EARN": "The passage uses a term whose condition is not met anywhere. Supply what is missing or withdraw the term.",
    "ANALYSE": "A story, an image or a list stands where the relation should stand. State who decides, what binds and what changes.",
    "PLAIN": "A technical word does no work here. Say it in ordinary words.",
}
COMMON = set("that this these those they them their there then than with without from into onto over under about after before because "
             "would could should have does were been being what which when where while will more most less much many very same other another "
             "some each every still also even just only make made gets".split())
WORDS = re.compile(r"\d+(?:[.,]\d+)*")
STARTS = {
    "builder-1": ("research_quality_concepts", "Begin with the works that gave the field its concepts, and read how they define them."),
    "builder-2": ("research_language", "Begin with recent articles in the journals that the field reads first, and look at what "
                                       "each paragraph does for the argument."),
}
BUILDER = """# Expression base of a field · {builder}

You are `{role}`. Scholars will use this base to write and to review works of the field below. You do not know which works. Show how the best writing of this field turns an observation into an argument, and which concepts it uses for that.

- Field: {field}
- What the field studies: {object}
- Kind of work: {kind}
- Language of the base: {language}

{start} Work alone. Quote only from texts that you have opened yourself, never from memory or from a summary.

## What to find

1. **Eight or more sources.** They are works whose text you can read in full or in large part, by different authors and of different kinds. Save the text that you read as `sources/SOURCE_ID.txt` beside your answer, so that a program can find every quotation again.
2. **Twenty or more terms.** Take concepts that carry arguments and leave out words that only sound learned. For each one say
   - `says`: the exact meaning, with the objects that it relates
   - `earns`: what a text has to show before it may use the term. Name a comparison, an assumption or a measurement that a reviewer can look for.
   - `confused`: the neighbouring term that people put in its place, and the difference
   - `cues`: two to six short everyday phrases with which writers describe this concept when they do not know or do not use its name. A program searches drafts for them, so avoid phrases that appear everywhere.
   - `example`: one sentence of a source that uses the term at work, at most 45 words, copied exactly
3. **Ten or more moves.** A move is what a passage does for the argument. Cover at least seven of these functions: {functions}. For each one give an exact example from a source, a `weak` version as a beginner or a reporter would write it, and a `strong` version of the same invented content. Say in `does` what the strong version lets a reader infer that the weak one does not. Describe the step, and never offer a sentence to copy.
4. **A scale of strength.** For each kind of evidence in this field say which verbs it permits and which it forbids.
5. **Habits to avoid**, each with the reason and with what to do instead. Include the two opposite faults: everyday storytelling in place of analysis, and technical words without work.

## What to return

Write one JSON object in plain, complete sentences to `{builder}.json`.

```json
{skeleton}
```
"""
CHALLENGER = """# Expression base of a field · challenger

Others have drawn up an expression base for the field "{field}" ({object}). Scholars will write by it and be judged by it. You took no part. Bring down whatever does not deserve its place.

1. **Terms.** Is the meaning exactly right? Would a referee of the field accept a text that meets `earns`, and is anything essential missing from it? Is the demand so high that good papers of the field fail it? Is the neighbouring term the one that people really confuse? Will the `cues` hit passages that have nothing to do with the concept?
2. **Quotations.** Does the sentence show the term or the move at work, in its context?
3. **Moves.** Does the strong version really say more, or does it only sound more learned? Does it claim more than the weak one supports?
4. **Strength.** Does a permitted verb promise more than its evidence?
5. **Gaps.** Which concept would a scholar of this field miss first?

Return one JSON object and nothing else.

```json
{{"terms": [{{"term": "...", "attack": "the strongest objection", "right": "the corrected wording, or empty", "stands": true}}],
 "moves": [{{"id": "...", "attack": "...", "right": "...", "stands": true}}],
 "other": [{{"where": "...", "wrong": "...", "right": "..."}}],
 "missing": [{{"term": "...", "why": "..."}}]}}
```
"""
EXAMPLE = {"source": "author-year", "where": "section or page", "quote": "..."}
SKELETON = {
    "sources": [{"id": "author-year", "work": "Author, title, year", "link": "https://..."}],
    "terms": [{"term": "...", "names": [], "says": "...", "earns": "...", "confused": "...", "cues": ["..."], "example": EXAMPLE}],
    "moves": [{"id": "...", "function": "...", "does": "...", "weak": "...", "strong": "...", "example": EXAMPLE}],
    "strength": [{"evidence": "...", "permits": ["..."], "forbids": ["..."]}],
    "avoid": [{"habit": "...", "why": "...", "instead": "..."}],
}


def plain(text):
    """Compare wording and ignore line breaks, kinds of quotation marks and hyphenation at the end of a line."""
    text = unicodedata.normalize("NFKC", str(text)).replace("\u00ad", "")
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)
    return " ".join(re.sub("[\u2018\u2019]", "'", re.sub("[\u201c\u201d]", '"', re.sub("[\u2010-\u2015]", "-", text))).casefold().split())


def bare_text(text):
    """PDF text keeps or loses hyphens at line ends at random, so the search for a quotation ignores them."""
    return re.sub(r"-\s*", "", plain(text))


def rows(record, name):
    value = record.get(name)
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def problems(record, texts=None):
    """Name what keeps a base from being ready. With a folder of source texts every quotation is looked up."""
    found = []

    def need(ok, message):
        if not ok:
            found.append(message)

    need(record.get("protocol") == PROTOCOL, f"protocol has to be {PROTOCOL}")
    for name in ("id", "field", "language"):
        need(filled(record.get(name)) or (name == "language" and bool(record.get(name))), f"fill in {name}")
    covers = record.get("covers")
    need(isinstance(covers, list) and covers and all(map(filled, covers)), "covers has to name the fields that this base fits")
    for name, least in LEAST.items():
        need(len(rows(record, name)) >= least, f"{name} needs at least {least} entries")
    sources = [row.get("id") for row in rows(record, "sources")]
    need(all(map(filled, sources)) and len(set(sources)) == len(sources), "every source needs an id of its own")
    for row in rows(record, "sources"):
        need(filled(row.get("work")) and link(row.get("link")), f"source {row.get('id')}: give the work and a link")
    cited, library = set(), {}

    def example(row, name):
        quote = row.get("example") if isinstance(row.get("example"), dict) else {}
        source = quote.get("source")
        need(source in sources and filled(quote.get("quote")) and bool(quote.get("where")), f"{name}: needs an exact example with source and place")
        need(len(str(quote.get("quote")).split()) <= 45, f"{name}: quote at most 45 words")
        cited.add(source)
        if texts is not None and source in sources:
            if source not in library:
                path = texts / f"{source}.txt"
                library[source] = bare_text(path.read_text(encoding="utf-8", errors="replace")) if path.is_file() else None
            need(library[source] is not None and bare_text(quote.get("quote")) in library[source], f"{name}: the quotation is not in the text of {source}")

    names = [plain(row.get("term")) for row in rows(record, "terms")]
    need(len(set(names)) == len(names), "a term is listed twice")
    for row in rows(record, "terms"):
        name = f"term {row.get('term')}"
        need(all(filled(row.get(key)) for key in TERM), f"{name}: fill in {', '.join(TERM)}")
        need(isinstance(row.get("cues"), list) and all(filled(cue) and len(cue) >= 4 for cue in row["cues"]), f"{name}: cues are phrases of four letters or more")
        example(row, name)
    moves = [row.get("id") for row in rows(record, "moves")]
    need(len(set(moves)) == len(moves), "a move is listed twice")
    for row in rows(record, "moves"):
        name = f"move {row.get('id')}"
        need(all(filled(row.get(key)) for key in MOVE) and row.get("function") in FUNCTIONS, f"{name}: fill in {', '.join(MOVE)} with a known function")
        need(plain(row.get("weak")) != plain(row.get("strong")), f"{name}: weak and strong are the same")
        example(row, name)
    need(len({row.get("function") for row in rows(record, "moves")}) >= 6, "the moves need at least six different functions")
    for row in rows(record, "strength"):
        need(filled(row.get("evidence")) and bool(row.get("permits")) and bool(row.get("forbids")), "every step of strength names its evidence, permitted and forbidden verbs")
    for row in rows(record, "avoid"):
        need(all(filled(row.get(key)) for key in ("habit", "why", "instead")), "every habit needs a reason and an alternative")
    need(len(cited & set(sources)) >= LEAST["sources"], f"the examples have to come from at least {LEAST['sources']} sources")
    built = record.get("built") if isinstance(record.get("built"), dict) else {}
    builders = built.get("builders") if isinstance(built.get("builders"), list) else []
    runs = [run.get("run") for run in [*builders, built.get("challenger")] if isinstance(run, dict)]
    need(len(builders) >= 2 and len(runs) == len(builders) + 1 and all(map(filled, runs)) and len(set(runs)) == len(runs),
         "built needs two builders and a challenger with a run of their own")
    return found


def locate(name):
    """A base is named by its id in the Skill or by the path of its file."""
    preset = FOLDER / f"{name}.json"
    path = preset if preset.is_file() else Path(name)
    if not path.is_file():
        raise ValueError(f"No expression base {name}. `expression_base.py list` shows the presets. Build one for another field with "
                         "`expression_base.py brief`, as references/expression-base.md explains.")
    return path


def brief(field, about, kind, language, out):
    values = {"field": audit.label(field, "field"), "object": audit.label(about, "object"), "kind": audit.label(kind, "kind"), "language": language}
    out.mkdir(parents=True)
    (out / "sources").mkdir()
    for name, (role, start) in STARTS.items():
        (out / f"{name}.md").write_text(BUILDER.format(builder=name, role=role, start=start, functions=", ".join(FUNCTIONS),
                                                       skeleton=json.dumps(SKELETON, indent=1), **values), encoding="utf-8")
    (out / "challenger.md").write_text(CHALLENGER.format(**values), encoding="utf-8")
    draft = {"protocol": PROTOCOL, "id": "", "field": field, "covers": [], "language": language, **{name: [] for name in SKELETON},
             "built": {"date": date.today().isoformat(), "builders": [{"role": role, "run": "", "model": ""} for role, _ in STARTS.values()],
                       "challenger": {"run": "", "model": ""}}}
    save(out / "base.json", draft)
    return {"written": sorted(path.name for path in out.iterdir()),
            "next": "Send each builder its own file in a fresh context. Then `merge`, send the result with challenger.md to a third agent, correct it and `check`."}


def merge(paths, out):
    """Put the lists of several builders together. The first wording of a term stays and the others are kept beside it for a decision."""
    record = audit.read_json(out)
    for path in paths:
        part = audit.read_json(path)
        for name, key in (("sources", "id"), ("terms", "term"), ("moves", "id"), ("strength", "evidence"), ("avoid", "habit")):
            have = {plain(row.get(key)): row for row in record[name]}
            for row in rows(part, name):
                twin = have.get(plain(row.get(key)))
                if twin is None:
                    record[name].append(row)
                    have[plain(row.get(key))] = row
                elif name != "sources" and twin != row:
                    twin.setdefault("also", []).append(row)
    save(out, record)
    return {"terms": len(record["terms"]), "moves": len(record["moves"]), "sources": len(record["sources"]),
            "to_decide": [row.get("term") or row.get("id") or row.get("evidence") or row.get("habit")
                          for name in ("terms", "moves", "strength", "avoid") for row in record[name] if "also" in row]}


def save(path, record):
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


@lru_cache(maxsize=None)
def pattern(phrase):
    phrase = plain(phrase)
    return re.compile(r"(?<!\w)" + re.escape(phrase) + r"(?:s|es)?(?!\w)" if re.fullmatch(r"[\x00-\u024f]+", phrase) else re.escape(phrase))


@lru_cache(maxsize=None)
def stems(cue):
    found = {word[:max(4, len(word) - 2)] for word in re.findall(r"[a-z]{4,}", plain(cue)) if word not in COMMON}
    return [re.compile(r"(?<!\w)" + stem) for stem in found] if len(found) > 1 else []


def spotted(phrase, text):
    """Latin phrases match whole words. Chinese has no spaces, so there the characters decide."""
    return pattern(phrase).search(text)


def hinted(cue, sentences):
    """Writers seldom use the exact phrase. A cue also counts when one sentence holds the beginnings of all its longer words."""
    return any(spotted(cue, sentence) or (stems(cue) and all(stem.search(sentence) for stem in stems(cue))) for sentence in sentences)


def scan(base, source):
    """Show where a concept may be described without its name and where a term stands. This is a reading list and no verdict."""
    terms, paragraphs = rows(base, "terms"), [p for p in manuscript_paragraphs(source) if p.strip()]
    seen, places, bare = [], {}, []
    for number, paragraph in enumerate(paragraphs, 1):
        text = plain(paragraph)
        sentences = re.split(r"(?<=[.!?;。！？；])\s*", text)
        used = [row["term"] for row in terms if any(spotted(name, text) for name in [row["term"], *row.get("names", [])])]
        described = [{"term": row["term"], "cue": cue} for row in terms if row["term"] not in used
                     for cue in row["cues"] if hinted(cue, sentences)]
        for term in used:
            places.setdefault(term, []).append(number)
        if not used and len(text) > 600:
            bare.append(number)
        if used or described:
            seen.append({"paragraph": number, "opening": paragraph[:100], "uses": used, "may_describe": described})
    return {"paragraphs": len(paragraphs), "read": seen, "terms_used": {term: {"times": len(at), "first": at[0]} for term, at in places.items()},
            "long_paragraphs_without_a_term": bare, "terms_never_used": [row["term"] for row in terms if row["term"] not in places],
            "note": "A cue is a reason to read a passage, and most passages that need a concept carry no cue. Read the long paragraphs without a term too. Neither the number of terms nor a missing term says anything about quality."}


def ledger(base_path, source):
    return {"protocol": LEDGER, "base": agent_review.descriptor(base_path), "source": agent_review.descriptor(source), "reader": "",
            "concepts": [{"term": "", "work": "", "home": ""}],
            "entries": [{"id": "X01", "paragraph": 0, "quote": "", "function": "", "relation": "", "verdict": "", "term": "", "earned_by": "",
                         "reason": "", "rewrite": "", "adds": "", "changed_numbers": ""}]}


def check_ledger(record, base, source):
    """Check one reader's decisions. The program finds the passages and the lost numbers, and a scholar judges the meaning."""
    if record.get("protocol") != LEDGER:
        raise ValueError(f"protocol has to be {LEDGER}")
    if audit.obj(record.get("source"), "source").get("sha256") != agent_review.descriptor(source)["sha256"]:
        raise ValueError("The manuscript changed after this ledger was written.")
    paragraphs = [p for p in manuscript_paragraphs(source) if p.strip()]
    whole = plain("\n".join(paragraphs))
    terms = {plain(name): row for row in rows(base, "terms") for name in [row["term"], *row.get("names", [])]}
    found, ids = [], set()
    if not filled(record.get("reader")):
        found.append("name the reader")
    if not rows(record, "entries"):
        found.append("the ledger has no entries")
    plan = {plain(row.get("term") or "") for row in rows(record, "concepts")}
    for row in rows(record, "concepts"):
        if not all(filled(row.get(key)) for key in ("term", "work", "home")):
            found.append("each row of concepts names the term, the step of the argument that fails without it and the place where it is introduced")
            break
    for entry in rows(record, "entries"):
        name, verdict = entry.get("id"), entry.get("verdict")

        def need(ok, message):
            if not ok:
                found.append(f"{name}: {message}")
        need(filled(name) and name not in ids, "needs an id of its own")
        ids.add(name)
        number = entry.get("paragraph")
        here = plain(paragraphs[number - 1]) if type(number) is int and 0 < number <= len(paragraphs) else ""
        need(filled(entry.get("quote")) and plain(entry.get("quote")) in here, "the quotation has to stand in the paragraph named")
        need(verdict in VERDICTS, f"verdict is one of {', '.join(VERDICTS)}")
        need(entry.get("function") in FUNCTIONS, f"function is one of {', '.join(FUNCTIONS)}")
        need(filled(entry.get("relation")), "say in relation who or what acts on what, under which condition")
        need(filled(entry.get("reason")), "give the reason")
        if verdict == "KEEP":
            continue
        rewrite = plain(entry.get("rewrite") or "")
        if verdict in ("NAME", "EARN"):
            row = terms.get(plain(entry.get("term") or ""))
            new = audit.obj(entry.get("new_term", {}), "new_term")
            need(row is not None or (all(filled(new.get(key)) for key in TERM[1:]) and link(new.get("link"))),
                 "the term is not in the base. Give new_term with says, earns, confused and a link to a source that uses it")
        if verdict == "NAME":
            need(filled(entry.get("earned_by")) and plain(entry["earned_by"]) in whole, "earned_by has to quote the passage that meets the condition of the term")
            names = [entry.get("term"), *((terms.get(plain(entry.get("term") or "")) or {}).get("names", []))]
            need(any(spotted(term, rewrite) for term in names if term), "the rewrite does not use the term")
            need(any(plain(term) in plan for term in names if term), "the term is not in concepts. Say there which step of the argument needs it, or leave the passage in plain words")
        need(filled(entry.get("rewrite")) and rewrite != plain(entry.get("quote") or ""), "give a rewrite that differs from the passage")
        grown = len(rewrite.split()) > len(plain(entry.get("quote") or "").split()) or len(rewrite) > 1.1 * len(plain(entry.get("quote") or ""))
        need(not grown or filled(entry.get("adds")), "the rewrite is longer. Say in adds what a reader can now infer, or shorten it")
        lost = [n for n in WORDS.findall(entry.get("quote") or "") if n not in WORDS.findall(entry.get("rewrite") or "")]
        added = [n for n in WORDS.findall(entry.get("rewrite") or "") if n not in WORDS.findall(whole)]
        need(not lost and not added or filled(entry.get("changed_numbers")), f"explain the numbers in changed_numbers, lost {lost}, new {added}")
    counts = {verdict: sum(entry.get("verdict") == verdict for entry in rows(record, "entries")) for verdict in VERDICTS}
    return {"status": "INCOMPLETE" if found else "COMPLETE", "problems": found, "verdicts": counts}


def compare(base, old, new):
    """Show where a revision became heavier without saying more. The program counts, and a reader decides."""
    read = lambda source: [plain(p) for p in manuscript_paragraphs(source) if p.strip()]
    before, after = read(old), read(new)
    kept = set(before)
    changed = [(number, text) for number, text in enumerate(after, 1) if text not in kept]
    names = [[row["term"], *row.get("names", [])] for row in rows(base, "terms")]
    within = lambda text: [group[0] for group in names if any(spotted(name, text) for name in group)]
    crowded, openings = [], Counter()
    for number, text in changed:
        for sentence in re.split(r"(?<=[.!?。！？])\s*", text):
            held = within(sentence)
            if len(held) > 2:
                crowded.append({"paragraph": number, "terms": held, "sentence": sentence[:200]})
            words = sentence.split()
            if len(words) > 5:
                openings[" ".join(words[:3])] += 1
    frames = lambda texts: Counter(frame for text in texts for words in [re.findall(r"\w+", text)]
                                   for frame in {" ".join(words[i:i + 5]) for i in range(len(words) - 4)})
    had, has = frames(before), frames(text for _, text in changed)
    used = lambda texts: Counter(term for text in texts for term in within(text))
    first, last = used(before), used(after)
    size = lambda texts: sum(len(text.split()) for text in texts)
    return {"paragraphs": {"before": len(before), "after": len(after), "new_or_changed": len(changed)}, "words": {"before": size(before), "after": size(after)},
            "crowded_sentences": crowded,
            "repeated_openings": {key: times for key, times in openings.most_common() if times > max(3, len(changed) // 20)},
            "new_repeated_phrases": {key: times for key, times in has.most_common() if times > 3 and had[key] < 2},
            "terms_that_spread": {term: [first[term], last[term]] for term in last if last[term] > max(5, 3 * first[term])},
            "lost_numbers": sorted(set(WORDS.findall(" ".join(before))) - set(WORDS.findall(" ".join(after)))),
            "new_numbers": sorted(set(WORDS.findall(" ".join(after))) - set(WORDS.findall(" ".join(before)))),
            "note": "Read every place that is listed. A reader without either label then says what each version lets them infer."}


def show(base, only=None):
    """Print the base as a page. `only` narrows it to one term or one function."""
    names = {row["id"]: f"[{row['work']}]({row['link']})" for row in rows(base, "sources")}
    wanted = lambda *keys: only is None or any(plain(only) in plain(key) for key in keys)
    cite = lambda row: f"> {row['example']['quote']}\n>\n> {names.get(row['example']['source'], row['example']['source'])}, {row['example']['where']}"
    out = [f"# Expression base · {base['field']}", f"Covers: {', '.join(base.get('covers') or [])}."]
    terms = [row for row in rows(base, "terms") if wanted(row["term"], *row.get("names", []))]
    moves = [row for row in rows(base, "moves") if wanted(row["id"], row["function"])]
    if terms:
        out.append("## Terms")
    for row in terms:
        out += [f"### {row['term']}" + (f" · {', '.join(row['names'])}" if row.get("names") else ""), row["says"],
                f"**Earned by.** {row['earns']}", f"**Often confused.** {row['confused']}", cite(row)]
    if moves:
        out.append("## Moves")
    for row in moves:
        out += [f"### {row['id']} · {row['function']}", row["does"], f"- Weak: {row['weak']}\n- Strong: {row['strong']}", cite(row)]
    if only is None:
        out += ["## Strength", "| Evidence | Permits | Forbids |\n| --- | --- | --- |\n" + "\n".join(
            f"| {row['evidence']} | {', '.join(row['permits'])} | {', '.join(row['forbids'])} |" for row in rows(base, "strength"))]
        out += ["## Avoid", "\n".join(f"- **{row['habit']}** {row['why']} {row['instead']}" for row in rows(base, "avoid"))]
    if not terms and not moves:
        raise ValueError(f"Nothing in this base answers to {only}.")
    return "\n\n".join(out) + "\n"


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="name the bases that the Skill already has")
    prepare = commands.add_parser("brief", help="write the assignments for a new field")
    for name in ("field", "object", "kind"):
        prepare.add_argument(f"--{name}", required=True)
    prepare.add_argument("--language", default="en")
    prepare.add_argument("--out", type=Path, required=True)
    join = commands.add_parser("merge", help="put the lists of the builders into base.json")
    join.add_argument("parts", type=Path, nargs="+")
    join.add_argument("--into", type=Path, required=True)
    test = commands.add_parser("check", help="say what a base still lacks")
    test.add_argument("base")
    test.add_argument("--texts", type=Path, help="folder with SOURCE_ID.txt, to look up every quotation")
    page = commands.add_parser("show", help="print a base, one term or one function")
    page.add_argument("base")
    page.add_argument("--only")
    change = commands.add_parser("compare", help="show where a revision became heavier, repetitive or lost numbers")
    change.add_argument("old", type=Path)
    change.add_argument("new", type=Path)
    change.add_argument("--base", required=True)
    for name, text in (("scan", "list the passages worth reading and write an empty ledger"), ("ledger", "check a filled ledger")):
        use = commands.add_parser(name, help=text)
        use.add_argument("manuscript", type=Path)
        use.add_argument("--base", required=True)
        use.add_argument("--ledger", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "list":
            result = [{**{key: row.get(key) for key in ("id", "field", "covers", "language")}, "terms": len(rows(row, "terms")), "moves": len(rows(row, "moves")),
                       "status": "DRAFT" if problems(row) else "READY"} for row in map(audit.read_json, sorted(FOLDER.glob("*.json")))]
        elif args.action == "brief":
            result = brief(args.field, args.object, args.kind, args.language, args.out)
        elif args.action == "merge":
            result = merge(args.parts, args.into)
        else:
            path = locate(args.base)
            base = audit.read_json(path)
            if args.action == "show":
                print(show(base, args.only))
                return 0
            if args.action == "check":
                missing = problems(base, args.texts)
                result = {"id": base.get("id"), "status": "DRAFT" if missing else "READY", "quotations": "looked up" if args.texts else "not looked up", "missing": missing}
            elif args.action == "compare":
                result = compare(base, args.old, args.new)
            elif args.action == "scan":
                with args.ledger.open("x", encoding="utf-8", newline="\n") as out:
                    json.dump(ledger(path, args.manuscript), out, indent=2, ensure_ascii=False)
                result = scan(base, args.manuscript)
            else:
                record = audit.read_json(args.ledger)
                if audit.obj(record.get("base"), "base").get("sha256") != agent_review.descriptor(path)["sha256"]:
                    raise ValueError("The ledger was written with another version of this base.")
                result = check_ledger(record, base, args.manuscript)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(isinstance(result, dict) and result.get("status") in ("DRAFT", "INCOMPLETE"))


if __name__ == "__main__":
    raise SystemExit(main())
