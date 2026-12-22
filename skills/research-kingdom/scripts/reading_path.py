"""Build a page-first reading copy and retain the initial reading before close review."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from academic_records import file_hash, has_text
from author_review import inventory, specific

# These are suggested boundaries. Authors can specify a longer/shorter literal prefix.
LABEL = re.compile(
    r"(?:\d+|[IVXLCDM]+|(?:question|task|result|hypothesis|proposition|finding|"
    r"contribution|table|fig(?:ure)?|chapter|section)\s*[\dA-Z.]+|"
    r"relevance of the (?:research topic|topic|study|research)|research (?:problem|aim|object|subject|tasks?|methods)|"
    r"question|conclusions?|findings?|results?|discussion|introduction|abstract|"
    r"scientific (?:novelty|hypothesis)|theoretical significance|practical significance|"
    r"degree of development of the research topic|актуальность (?:темы )?исследования|"
    r"цель исследования|научная проблема|актуальность работы|выводы|заключение|"
    r"研究問題|研究问题|研究目的|研究意義|研究意义|結論|结论)[.。]", re.I)
ABBREVIATION = re.compile(
    r"(?:\b(?i:e\.g|i\.e|fig|eq|dr|prof|mr|ms|mrs|vs|no|pp|p|vol|ch|al|г|рис|табл|стр|см)|"
    r"\b(?:[A-Za-zА-Яа-я]\.)+[A-Za-zА-Яа-я]|(?:^|\s)[A-ZА-Я])\.$")
END = re.compile(r"""[。！？][”’」』»"')]*|[.!?][”’"')»\]]*(?=\s|$)""")
PROSE = {"prose", "transition"}
VISIBLE = PROSE | {"heading", "caption", "note"}
KINDS = VISIBLE | {"metadata", "table", "reference", "display", "alt"}
LEAD_ROLES = {"advance", "support", "orient", "bound", "transition", "context", "repair"}


def first_sentence(line):
    begin = 0
    for match in END.finditer(line):
        prefix = line[begin:match.end()].strip()
        if LABEL.fullmatch(prefix):
            begin = match.end()
            continue
        # "2. Contract duration. A seasonal tenant..." contains two leading labels.
        if (begin and line[:begin].strip().rstrip(".").isdigit()
                and re.fullmatch(r"[\w– -]{1,40}\.", prefix) and len(prefix.split()) <= 4):
            begin = match.end()
            continue
        if prefix.endswith(".") and ABBREVIATION.search(prefix):
            continue
        return line[:match.end()]
    return line


def normalized(value):
    return "".join(c for c in unicodedata.normalize("NFKC", value).casefold() if c.isalnum())


def locate(lines, pages):
    """Propose unique page starts. Leave ambiguous, short and unmatched units for inspection."""
    texts = [normalized(page) for page in pages]
    for line in lines:
        key = normalized(line)
        matches = [n for n, page in enumerate(texts, 1)
                   if len(key) >= 16 and key[:48] in page]
        start = matches[0] if len(matches) == 1 else None
        end = None
        if start:
            endings = [n for n in range(start, min(start + 2, len(texts)) + 1)
                       if key[-48:] in texts[n-1]]
            if len(endings) == 1:
                end = endings[0]
        yield start, end


def layout(source, rendering, pages=None):
    sha, lines = inventory(source)
    if pages is None:
        try:
            import pymupdf
        except ImportError as exc:
            raise ValueError("Use --pages N with the native page map, or install PyMuPDF") from exc
        with pymupdf.open(rendering) as doc:
            pages = len(doc)
            locations = locate(lines, [page.get_text() for page in doc])
    else:
        locations = [(None, None)] * len(lines)
    return {"inventory": sha, "render": file_hash(rendering), "pages": pages,
            "depth": 2, "map_basis": "", "units": [
                {"line": n, "page": start, "end": end, "kind": "prose",
                 "lead": first_sentence(line), "attend": False}
                for n, (line, (start, end)) in enumerate(zip(lines, locations), 1)]}


def skim(source, rendering, page_map):
    sha, lines = inventory(source)
    if page_map["inventory"] != sha or page_map["render"] != file_hash(rendering):
        raise ValueError("Stale inventory or rendering. Check the final page breaks again.")
    pages, depth, units = page_map["pages"], page_map["depth"], page_map["units"]
    if type(pages) is not int or pages < 1 or type(depth) is not int or depth < 2:
        raise ValueError("Use a positive page count and read at least two new paragraphs where available")
    if not specific(page_map["map_basis"]) or len(units) != len(lines):
        raise ValueError("Reconcile every inventory line against the displayed pages and document the check")
    out = {str(n): [] for n in range(1, pages+1)}
    starts = [0] * (pages+1)
    for n, (line, unit) in enumerate(zip(lines, units), 1):
        start, end, kind = unit["page"], unit["end"], unit["kind"]
        if (type(unit["line"]) is not int or unit["line"] != n or kind not in KINDS or
                type(start) is not int or type(end) is not int or not 1 <= start <= end <= pages):
            raise ValueError(f"Reconcile location and function of line {n}")
        if kind not in VISIBLE:
            continue
        lead = unit["lead"]
        if not has_text(lead) or not line.startswith(lead) or LABEL.fullmatch(lead.strip()) and line != lead:
            raise ValueError(f"Check the first substantive sentence of line {n}")
        if lead != first_sentence(line) and not specific(unit.get("boundary_note")):
            raise ValueError(f"Explain the manual sentence boundary for line {n}")
        if kind in PROSE:
            starts[start] += 1
        if type(unit.get("attend", False)) is not bool:
            raise ValueError(f"Use a boolean for additional attention on line {n}")
        mode = ("page_start" if starts[start] <= depth else "lead") if kind in PROSE else kind
        if mode == "lead" and unit.get("attend"):
            mode = "focus"
        out[str(start)].append({"line": n, "role": mode, "lead": lead,
                                "text": line if mode in {"page_start", "heading", "focus"} else lead})
        for page in range(start + 1, end + 1):
            # Identify the original paragraph. Its fragments must never be scored as new openers.
            out[str(page)].append({"line": n, "role": "continuation", "from_page": start,
                                   "text": line})
    return out


def prose_lines(page):
    return [u["line"] for u in page if u["role"] in {"page_start", "focus", "lead"}]


def impressions(skim_copy):
    """The skim reader sees the reduced copy only. No answer key or expected scope."""
    raw = json.dumps(skim_copy, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return {"skim_sha256": hashlib.sha256(raw.encode()).hexdigest(), "reader": "",
            "context": "", "pages": {
                p: {"line": None, "quote": "", "first_impression": ""}
                for p, units in skim_copy.items() if prose_lines(units)}}


def check_impressions(skim_copy, record):
    expected = impressions(skim_copy)
    if not isinstance(record, dict) or record.get("skim_sha256") != expected["skim_sha256"]:
        raise ValueError("Read the current skim copy again after changes")
    if not has_text(record.get("reader")) or record.get("context") not in {"fresh", "familiar"}:
        raise ValueError("Identify the reader and prior exposure to this work")
    pages = record["pages"]
    if not isinstance(pages, dict) or not pages or set(pages) != set(expected["pages"]):
        raise ValueError("Retain the first reading of each page with a new paragraph")
    seen = set()
    for number, note in pages.items():
        if not isinstance(note, dict):
            raise ValueError(f"Missing first reading for page {number}")
        n, quote = note["line"], note["quote"]
        if type(n) is not int or not has_text(quote) or not normalized(quote) or not any(
                unit["role"] == "page_start" and unit["line"] == n and quote in unit["text"]
                for unit in skim_copy[number]):
            raise ValueError(f"Quote an opening passage on page {number}")
        finding = note["first_impression"]
        if not specific(finding) or normalized(finding) in seen:
            raise ValueError(f"Give the particular inference from page {number}")
        seen.add(normalized(finding))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    record = sub.add_parser("record", help="Prepare initial reading notes from the skim copy alone")
    record.add_argument("skim", type=Path)
    record.add_argument("output", type=Path)
    for name in ("map", "skim"):
        command = sub.add_parser(name)
        command.add_argument("inventory", type=Path)
        command.add_argument("render", type=Path)
        command.add_argument("layout", type=Path)
        if name == "map":
            command.add_argument("--pages", type=int, help="Fill page locations manually from this rendering")
        else:
            command.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "map":
            data = layout(args.inventory, args.render, args.pages)
            dest = args.layout
        elif args.action == "skim":
            data = skim(args.inventory, args.render, json.loads(args.layout.read_text(encoding="utf-8-sig")))
            dest = args.output
        else:
            data = impressions(json.loads(args.skim.read_text(encoding="utf-8-sig")))
            dest = args.output
        with dest.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
    except (OSError, TypeError, KeyError, ValueError, RuntimeError, AttributeError) as exc:
        parser.exit(2, f"Page check incomplete: {exc}\n")


if __name__ == "__main__":
    main()
