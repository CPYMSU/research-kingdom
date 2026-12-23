#!/usr/bin/env python3
"""Compare a reply to reviewers with the report and the revised paper.

    python check_reply.py --report report.md --reply reply.md --manuscript paper.md \
        [--appendix appendix.md] [--previous previous_paper.md] [--terms "term one; term two"]
        [--abstract-max 200]

Text or Markdown files (convert Word first, e.g. `pandoc in.docx -t markdown --wrap=none -o out.md`).
FIX lines are errors a reviewer can catch. LOOK lines need a human eye. Exit code 1 if any FIX.
The script finds mismatches. It cannot tell whether an answer is good.
"""
import argparse
import pathlib
import re
import sys

THANKS = re.compile(r"^(thank|thanks|we (?:sincerely |greatly |very much )?(?:thank|appreciate)|we are (?:very |deeply )?grateful|i (?:thank|appreciate))", re.I)
ANSWER = re.compile(r"\b(agree|disagree|yes|no|correct|right|mistaken|partly|cannot|can not|does not|do not|did not|no longer|have (?:now )?(?:added|removed|changed|corrected|replaced|moved|rewritten)|now (?:says?|reports?|gives?|states?|shows?)|is clustered|are clustered|already)\b", re.I)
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


def numbers(s):
    """Numbers that carry a result: decimals and percentages. Returns (as written, value, decimals)."""
    s = flat(s)
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"\b(?:Sections?|Tables?|Figures?|Fig\.|Equations?|Appendix|Models?|Chapter|HS|Response|Comment)\s*[A-Z]?\.?[\d.]+[a-z]?(?:\s*(?:-|,|and|to)\s*[A-Z]?\d[\d.]*[a-z]?)*", " ", s)
    for m in re.finditer(r"(?<![\w.])([+-]?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(\s?%)?(?![\w])", s):
        if m.group(3) or m.group(4):
            v = float(m.group(2).replace(",", "") + (m.group(3) or ""))
            yield m.group(0).strip(), v, len(m.group(3) or ".") - 1


def known(value, dec, pool):
    return any(round(p, dec) == value or abs(p - value) <= 0.5 * 10 ** -dec + 1e-9 for p in pool)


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
    a = p.parse_args()
    report, reply, paper, app, prev = (read(x) for x in (a.report, a.reply, a.manuscript, a.appendix, a.previous))
    fix, look = [], []
    R = responses(reply); body = flat(paper + "\n" + app); pool = {v for _, v, _ in numbers(paper + "\n" + app)}
    # 1 every comment answered
    if not R:
        fix.append("No response blocks found. Use a line such as 'Response 1' before each answer.")
    if report:
        n = [int(x) for x in re.findall(r"(?m)^\s*(\d{1,2})\\?[.)]\s+\S", report)]
        n = [x for i, x in enumerate(n) if x == 1 + max(n[:i], default=0)]
        if n and len(n) != len(R):
            look.append(f"The report numbers {len(n)} comments and the reply has {len(R)} responses.")
    for label, t in R:
        name = f"Response {label}" if label else "A response"
        own = "\n".join(l for l in t.splitlines() if not l.lstrip().startswith((">", "|"))); s = flat(own)
        if len(s.split()) < 8:
            fix.append(f"{name} is empty or nearly empty."); continue
        sent = re.split(r"(?<=[.!?])\s+", s)
        # 2 answer first
        k = 0
        while k < len(sent) and THANKS.match(sent[k]):
            k += 1
        if k:
            look.append(f"{name} opens with thanks. Put the answer first: “{' '.join(sent[k:k+1])[:140]}”")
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
        for w, v, d in numbers("\n".join(l for l in t.splitlines() if not l.lstrip().startswith(">"))):
            if not known(v, d, pool) and w not in miss:
                miss.append(w)
        if miss:
            look.append(f"{name}: numbers not found in the paper or appendix: {', '.join(miss[:12])}")
        # 6 'new table' that is not new
        for kind, num in re.findall(r"\bnew (Table|Figure) ([A-Z]?\d+)", s, re.I):
            if prev and re.search(rf"(?im)^\W*{kind} {num}\b", prev):
                fix.append(f"{name} calls {kind} {num} new, but the previous version already had one with that number.")
            if not re.search(rf"(?im)^\W*{kind} {num}\b", paper + "\n" + app):
                fix.append(f"{name} refers to {kind} {num}, which has no caption in the paper or appendix.")
    # 7 internal talk
    for nm, t in (("reply", reply), ("manuscript", paper), ("appendix", app)):
        for m in INTERNAL.finditer(t):
            look.append(f"The {nm} mentions “{m.group(0)}”. Internal checks do not belong in it.")
    # 8 contested terms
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
    return 1 if fix else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
