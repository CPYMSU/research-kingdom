"""Show what a text teaches without its cases. The numbers show where to look first and judge nothing. No model calls.

line   prints the headings, the first sentence of every paragraph and the last sentence of every section.
cover  hides figures, years, citations and names, so that a reader sees whether the rest is still an argument. Headings stay as they are.
"""
import argparse
from pathlib import Path
import re
import sys

from chair_quotes import manuscript_paragraphs

BLOCK = "▇"
SPLIT = r"(?:(?<=[.!?])|(?<=[.!?][”\"’)]))\s+(?=[A-ZА-Я\"“(])|(?<=[。！？])(?![」』”’）])|(?<=[。！？][」』”’）])"
ENDS = r"(?:[.。?？!！…][」』”\"’')）\]]*|[a-z]\.\d{1,3})$"  # a sentence may close with a quotation mark or the number of a note
NOISE = r"[ivxlc]+|(?:Table|Figure|Map|Source|Note)s?\b.*"  # page numbers and captions of a text taken from a PDF
CITED = r"\s*[(（][^()（）]*\b(?:1[5-9]|20)\d\d[a-z]?\b[^()（）]*[)）]"
MONTHS = "January February March April May June July August September October November December".split()


def sections(path):
    """Return [heading, paragraphs] in the order of the text."""
    paragraphs = manuscript_paragraphs(Path(path))
    if paragraphs is None:
        raise ValueError("The manuscript has to be a text that can be read, such as Word or Markdown.")
    joined = []
    lines = paragraphs[0].split("\n")
    if len(paragraphs) == 1 and Path(path).suffix.lower() == ".txt" and 2 * sum(bool(re.search(ENDS, text.strip())) for text in lines) >= len(lines):
        paragraphs = lines  # one paragraph in each line
    paragraphs = [part for text in paragraphs for part in (text.lstrip().split("\n", 1) if text.lstrip().startswith("#") else [text])]  # a heading may stand directly on its text
    for text in (" ".join(paragraph.split()) for paragraph in paragraphs):
        if joined and len(joined[-1]) > 120 and joined[-1][-1:].isalpha() and text[:1].islower():
            joined[-1] += " " + text  # a page of a PDF ends inside the sentence
        else:
            joined.append(text)
    marked = Path(path).suffix.lower() == ".md" and any(text.startswith("#") for text in joined)
    out = [["", [], False]]
    for text in joined:
        if text.startswith("#"):
            out.append([text.lstrip("# "), [], True])
            continue
        text = re.sub(r"^(?:[-*+•]|\d+[.)])\s+|\*\*|__", "", text)
        if len(text) > 120 or re.search(ENDS, text):
            out[-1][1].append(text)
        elif not re.fullmatch(NOISE, text, re.IGNORECASE) and re.search(r"[^\W\d_]{3}|[\u4e00-\u9fff]{2}", text) and not re.search(r"(?<!chapter)[\s.]\d{1,3}$", text, re.IGNORECASE):
            if marked:
                out[-1][1].append(text)
            else:
                out.append([text, [], False])
    if not any(part[1] for part in out):
        raise ValueError("No paragraph was found in this text.")
    return [part[:2] for part in out if part[1] or part[2]]


def sentences(text):
    return [part.strip() for part in re.split(SPLIT, text) if part and part.strip()]


def bare(text):
    return re.sub(CITED, "", text).strip() or text  # a source note may consist of nothing but its bracket


def line(path):
    out = []
    for heading, paragraphs in sections(path):
        if not paragraphs:
            out.append(f"\n## {heading}")
            continue
        firsts = [sentences(bare(text))[0] for text in paragraphs]
        figures = sum(bool(re.search(r"\d", first)) for first in firsts)
        last = sentences(bare(paragraphs[-1]))[-1]
        out.append(f"\n## {heading or '-'}  [{figures} of {len(firsts)} paragraphs open with a figure or a year]\n"
                   + "\n".join(f"- {first}" for first in firsts) + (f"\n- (end) {last}" if last != firsts[-1] else ""))
    return "\n".join(out).strip()


def cover(path, hide=(), keep=(), standing=False):
    """Return the covered text and how many sentences need no name, figure or year. English names are found by their capital letter."""
    # a short name such as US is hidden as a word of its own and never inside "industry" or for "us"
    named = "|".join(rf"(?<!\w)(?{'' if word.isupper() else 'i'}:{re.escape(word)})(?!\w)" if re.match(r"[A-Za-zÀ-ɏА-яЁё]", word) else re.escape(word)
                     for word in sorted(hide, key=len, reverse=True))
    kept = {word.casefold() for word in keep}
    parts = sections(path)
    text = " ".join(part for _, paragraphs in parts for paragraph in paragraphs for part in ("¶", *sentences(paragraph)))
    # a word that opens a sentence is a name when it also has its capital inside a sentence and never goes without it
    names = set(re.findall(r"(?<=[\w,;] )[A-ZА-ЯЁ][\w’'\-–]*", text)) - {word.capitalize() for word in re.findall(r"\b[a-zа-яё][\w’'\-–]*", text)}
    whole, clear, out = 0, 0, []

    def sentence(text):
        text = re.sub(CITED, "", text)
        if named:
            text = re.sub(named, BLOCK, text)

        def word(match):
            token = match[0]
            if token.casefold() in kept or token == "I" or not re.search(r"\w", text[:match.start()]) and token not in names and token not in MONTHS:
                return token
            return BLOCK
        text = re.sub(r"\b[A-ZА-ЯЁ][\w’'\-–]*", word, text)
        text = re.sub(r"[A-Za-z$€£¥.,\-–]*\d(?:[A-Za-z\d.,%\-–]*[A-Za-z\d%])?", BLOCK, text)
        return re.sub(rf"{BLOCK}(?:[\s,.%]*{BLOCK})+", BLOCK, text)

    for heading, paragraphs in parts:
        if not paragraphs:
            out.append(f"\n## {heading}")
            continue
        lines, stands, count = [], 0, 0
        for text in paragraphs:
            done = [sentence(part) for part in sentences(text)]
            count += len(done)
            stands += sum(BLOCK not in part for part in done)
            shown = [part for part in done if BLOCK not in part] if standing else done
            if shown:
                lines.append(" ".join(shown))
        whole, clear = whole + count, clear + stands
        out.append(f"\n## {heading or '-'}  [{stands} of {count} sentences stand without a name or a figure]\n\n" + "\n\n".join(lines))
    return "\n".join(out).strip() + f"\n\n{clear} of {whole} sentences stand without a name or a figure."


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("line").add_argument("manuscript", type=Path)
    make = actions.add_parser("cover")
    make.add_argument("manuscript", type=Path)
    make.add_argument("--hide", action="append", default=[], help="a further name to hide. Repeat it. Texts without capital letters, such as Chinese, need it")
    make.add_argument("--keep", action="append", default=[], help="a capitalised term of the theory that stays")
    make.add_argument("--standing", action="store_true", help="print only the sentences that need no name and no figure")
    args = parser.parse_args(argv)
    try:
        print(line(args.manuscript) if args.action == "line" else cover(args.manuscript, args.hide, args.keep, args.standing))
        return 0
    except (OSError, ValueError) as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
