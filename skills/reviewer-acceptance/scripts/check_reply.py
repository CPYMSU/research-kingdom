#!/usr/bin/env python3
"""Compare a reply to reviewers with the report and the revised paper.

    python check_reply.py --report report.md --reply reply.md --manuscript paper.md \
        [--appendix appendix.md] [--previous previous_paper.md] [--terms "term one; term two"]
        [--abstract-max 200] [--cells cells.csv]

Text or Markdown files (convert Word first, e.g. `pandoc in.docx -t markdown --wrap=none -o out.md`).
FIX includes unresolved explicit cell checks. LOOK flags possible issues for inspection, among them
sentences that state a doubt without its reason. With --previous, such sentences that the reviewer
has already read in the paper are counted and not listed.
Exit 1 on FIX, 2 on invalid input. A broad scan does not verify a particular row or inference.
"""
import argparse
import csv
from collections import Counter
import pathlib
import re
import sys

from defensive import scan as doubts
from table_checks import check_cells, known, numbers, table_warnings

THANKS = re.compile(r"^(thank|thanks|we (?:sincerely |greatly |very much )?(?:thank|appreciate)|we are (?:very |deeply )?grateful|i (?:thank|appreciate))", re.I)
ANSWER = re.compile(r"\b(agree|disagree|yes|no|correct|right|mistaken|partly|cannot|can not|does not|do not|did not|no longer|have (?:now )?(?:added|removed|changed|corrected|replaced|moved|rewritten)|now (?:says?|reports?|gives?|states?|shows?)|(?:Table|Figure)\s+[A-Z]?\d+[a-z]?\s+(?:reports|shows|gives)|is clustered|are clustered|already)\b", re.I)
INTERNAL = re.compile(r"\b(rehears\w*|simulated re(?:ader|viewer)s?|Claude|ChatGPT|LLM|AI reviewer|reviewer-acceptance|committee score)\b", re.I)
HEAD = re.compile(r"^\W*(?:response|reply|answer)\s*(?:to\s+(?:comment|point)\s*)?([A-Z]{0,2}\.?\d+(?:\.\d+)*)?\W*$", re.I)
COMMENT = re.compile(r"^\W*(?:(?:reviewer|referee)\s*#?\d*\W+)?(?:[a-z ]{0,30}\s)?(?:comment|point|remark)s?\s+([A-Z]{0,2}\.?\d+(?:\.\d+)*)(?:\s*(?:and|,|-|–|--)\s*\d+)*\W*$", re.I)
# "**Response** We agree ..." or "Response 2: We agree ..." with the answer on the same line
INLINE = re.compile(r"^\s*(?:(?:\*\*|__)\s*(?:response|reply|answer)\s*(?:to\s+(?:comment|point)\s*)?([A-Z]{0,2}\.?\d+(?:\.\d+)*)?\W{0,3}(?:\*\*|__)\W{0,3}|(?:response|reply|answer)\s*([A-Z]{0,2}\.?\d+(?:\.\d+)*)?\s*:\s*)(?=\w)(.+)$", re.I)
LOCATION = re.compile(r"\b(Section|Sections|Table|Tables|Figure|Fig\.|Appendix|Equation|abstract|page|pages|lines?|p\.|pp\.)\b", re.I)


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8-sig") if path else ""


def flat(s):
    s = re.sub(r"\\([\[\]*_$#%&~^<>'\"-])", r"\1", s)
    s = re.sub(r"[*_`$]", "", s).replace("---", "—").replace("--", "–")
    for a, b in (("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"), ("−", "-"), ("–", "-"), ("—", "-"), ("\u00a0", " ")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def responses(reply):
    """[(label, text)] for each response block; quoted reviewer text is left out."""
    out, label, buf, on = [], None, [], False
    for line in reply.splitlines():
        h, c, q = HEAD.match(line.strip()), COMMENT.match(line.strip()), INLINE.match(line)
        if q:
            if on:
                out.append((label, "\n".join(buf)))
            on, buf, label = True, [q.group(3)], q.group(1) or q.group(2) or label
        elif h or c:
            if on:
                out.append((label, "\n".join(buf)))
            on, buf = bool(h), []
            label = (h.group(1) if h else c.group(1)) or (label if h else None)
        elif on:
            if re.match(r"^\W*(quality of english|sincerely|yours|kind regards|the authors)\b", line.strip(), re.I):
                out.append((label, "\n".join(buf))); on = False
            else:
                buf.append(line)
    if on:
        out.append((label, "\n".join(buf)))
    if out:
        return out
    # no 'Response n' lines: fall back to one numbered paragraph per answer
    parts = re.split(r"(?m)^\s*(?=\d{1,2}\\?[.)]\s+\S)", reply); n = 0
    for part in parts:
        m = re.match(r"\s*(\d{1,2})\\?[.)]\s+", part)
        if m and int(m.group(1)) == n + 1:
            n += 1; out.append((m.group(1), part[m.end():]))
        elif out:
            out[-1] = (out[-1][0], out[-1][1] + part)
    return out


def places(paper, term):
    """Where a contested term still stands: title, abstract, keywords, headings, captions."""
    lines = [l.strip() for l in paper.splitlines()]
    text = [l for l in lines if l]
    hits = []
    rx = re.compile(r"(?<!\w)" + re.escape(term) + r"(?:s|es)?(?!\w)", re.I)
    title = next((l for l in text if len(l.split()) > 3 and not l.lower().startswith(("article", "manuscript"))), "")
    for l in text:
        s = flat(l)
        if not rx.search(s):
            continue
        words = len(s.split())
        if l is title:
            hits.append(("title", s))
        elif re.match(r"^#+\s", l) or (re.match(r"^\d+(\.\d+)*\\?\.?\s+[A-Z]", s) and words < 25 and not s.endswith(".")):
            hits.append(("heading", s))
        elif re.match(r"^(table|figure|fig\.)\s*[A-Z]?\d", s, re.I):
            hits.append(("caption", s))
        elif "keywords" in s.lower():
            hits.append(("keywords", s[s.lower().index("keywords"):]))
    a = abstract(paper)
    if a and rx.search(a):
        hits.append(("abstract", next(x for x in re.split(r"(?<=[.!?])\s+", a) if rx.search(x))))
    return hits


def abstract(paper):
    m = re.search(r"(?im)^\W*abstract\W*(?:$|[:.])", paper)
    if not m:
        return ""
    for block in re.split(r"\n\s*\n", paper[m.end():]):
        b = flat(block)
        if len(b.split()) > 30:
            return b
    return ""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--report"); p.add_argument("--reply", required=True); p.add_argument("--manuscript", required=True)
    p.add_argument("--appendix"); p.add_argument("--previous"); p.add_argument("--terms", default=""); p.add_argument("--abstract-max", type=int)
    p.add_argument("--cells", help="CSV mapping literal response excerpts to single Markdown table cells")
    a = p.parse_args()
    report, reply, paper, app, prev = (read(x) for x in (a.report, a.reply, a.manuscript, a.appendix, a.previous))
    fix, look = [], []
    R = responses(reply); body = flat(paper + "\n" + app); pool = {v for _, v in numbers(paper + "\n" + app)}
    # 1 every comment answered
    if not R:
        fix.append("No response blocks found. Use a line such as 'Response 1' before each answer.")
    ids = Counter(label for label, _ in R if label)
    for label, count in ids.items():
        if count > 1:
            look.append(f"Response {label} occurs {count} times. Check numbering and recipient.")
    if report:
        n = [int(x) for x in re.findall(r"(?m)^\s*(\d{1,2})\\?[.)]\s+\S", report)]
        n = [x for i, x in enumerate(n) if x == 1 + max(n[:i], default=0)]
        if n and len(n) != len(R):
            look.append(f"The report numbers {len(n)} comments and the reply has {len(R)} responses.")
        if n and ids and all(x.isdigit() for x in ids):
            missing = [str(i) for i in n if str(i) not in ids]
            if missing:
                look.append(f"Check coverage of comment labels {', '.join(missing)}. Inspect any combined answers.")
    if a.cells:
        try:
            matched, issues = check_cells(a.cells, R, paper, app)
        except (OSError, ValueError, csv.Error) as exc:
            p.error(f"Cannot check the cell list: {exc}")
        print(f"Explicit cell comparisons: {matched} matched, {len(issues)} unresolved.")
        fix.extend(issues)
    for label, t in R:
        name = f"Response {label}" if label else "A response"
        own = "\n".join(l for l in t.splitlines() if not l.lstrip().startswith((">", "|"))); s = flat(own)
        if not s:
            fix.append(f"{name} has no answer outside quotations or tables.")
            continue
        if len(s.split()) < 8:
            look.append(f"{name} is short. Check the requested change and location.")
        sent = re.split(r"(?<=[.!?])\s+", s)
        # 2 answer first
        k = 0
        while k < len(sent) and THANKS.match(sent[k]):
            k += 1
        if k:
            look.append(f"{name} opens with thanks. Check the requested format and the next sentence. “{' '.join(sent[k:k+1])[:140]}”")
        if not ANSWER.search(" ".join(sent[k:k + 2])):
            look.append(f"{name}: the first two sentences do not say whether you agree or what changed: “{' '.join(sent[k:k+2])[:180]}”")
        # 3 location
        if not LOCATION.search(s):
            look.append(f"{name} gives no location in the paper.")
        # 4 quotations
        for q in re.findall(r"(?m)^\s*>\s*(.+)$", t):
            for piece in re.split(r"\s*(?:\[\.\.\.\]|…|\.\.\.)\s*", flat(q).strip('" ')):
                if len(piece.split()) >= 5 and piece.strip('" ') not in body:
                    fix.append(f"{name} quotes text that is not in the paper: “{piece[:150]}”")
        # 5 numbers
        miss = []
        for w, v in numbers("\n".join(l for l in t.splitlines() if not l.lstrip().startswith(">"))):
            if not known(v, pool) and w not in miss:
                miss.append(w)
        if miss:
            look.append(f"{name}: numbers not found in the paper or appendix: {', '.join(miss[:12])}")
        # 6 a doubt without its explanation
        for sentence, _, _, question in doubts(s):
            look.append(f"{name} states a doubt without explaining it: “{sentence[:200]}” {question}")
        for warning in table_warnings(own, paper, app):
            look.append(f"{name}: {warning}")
        # 7 'new table' that is not new
        for kind, num in re.findall(r"\bnew (Table|Figure) ([A-Z]?\d+)", s, re.I):
            if prev and re.search(rf"(?im)^\W*{kind} {num}\b", prev):
                look.append(f"{name} calls {kind} {num} new. The previous version used that number. Check any renumbering.")
            if not re.search(rf"(?im)^\W*{kind} {num}\b", paper + "\n" + app):
                fix.append(f"{name} refers to {kind} {num}, which has no caption in the paper or appendix.")
    # 8 the same search in the paper, leaving out what the reviewer has already read
    seen, passed = flat(prev), 0
    for line in (paper + "\n" + app).splitlines():
        for sentence, _, _, question in doubts(flat(line)):
            if seen and sentence in seen:
                passed += 1
            else:
                look.append(f"The paper states a doubt without explaining it: “{sentence[:200]}” {question}")
    if passed:
        print(f"{passed} sentences of the previous version also state a doubt without explaining it. Change one only if a comment concerns it.")
    # 9 internal talk
    for nm, t in (("reply", reply), ("manuscript", paper), ("appendix", app)):
        for m in INTERNAL.finditer(t):
            look.append(f"The {nm} mentions “{m.group(0)}”. Check for internal deliberations. Keep any required disclosure.")
    # 10 contested terms
    for term in [x.strip() for x in a.terms.split(";") if x.strip()]:
        for where, s in places(paper, term):
            look.append(f"Contested term “{term}” still stands in the {where}: “{s[:140]}”")
    ab = abstract(paper)
    if a.abstract_max and ab and len(ab.split()) > a.abstract_max:
        fix.append(f"The abstract has {len(ab.split())} words (limit {a.abstract_max}).")
    for x in fix:
        print("FIX ", x)
    for x in look:
        print("LOOK", x)
    print(f"\n{len(R)} responses" + "".join(f", {l or '?'}: {len(re.findall(r'[A-Za-z][A-Za-z]+', t))} words" for l, t in R) + f". {len(fix)} to fix, {len(look)} to look at.")
    print("Only entries supplied via --cells are compared to specific cells. Review the underlying analysis separately.")
    return 1 if fix else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
