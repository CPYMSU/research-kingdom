"""Verify that a revised manuscript is a surgical revision of its locked baseline.

usage: python check_revision.py LEDGER.json [--items ID ...] [--out REPORT.json]

LEDGER.json is the file written by apply_edits.py; the baseline, highlighted and clean copies are found from it
(relative to the ledger's folder when not absolute). Exit status 1 if any check fails.

Checks
 1. Files: baseline digest matches; both copies open; neither carries tracked changes.
 2. Same text: the clean and highlighted copies have identical paragraph text.
 3. Restore test: every paragraph that differs between the baseline and the clean copy is a ledger paragraph,
    and every ledger text change is present in the clean copy. No paragraph disappears.
 4. Structure: equations, drawings, tables, sections and footnote references keep their counts (tables may grow
    by the new_table_after edits; their cell and footer paragraphs count as new, highlighted ledger paragraphs).
 5. Title: the title paragraph is unchanged unless an edit carries title_change_approved.
 6. Highlights: text in the round's colour appears only in ledger paragraphs, and every inserted text is in it;
    red marks only on 'mark' edits; the clean copy has no highlight that the baseline lacked.
 7. Comments: one comment per ledger edit in the highlighted copy, each naming its items; none added to the clean copy.
 8. Items: with --items, list review items that no edit answers (a reply without a manuscript change is allowed,
    so this is reported, not failed).
 9. Claims: an edit that adds words of doubt ("may", "is uncertain", "cannot establish") names in "finding" the
    verified finding that required it. Ledgers written before this field existed get a note.
"""
import argparse
import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docx_edit as de  # noqa: E402
from defensive import weaker  # noqa: E402

W, M = de.W, de.M


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    with zipfile.ZipFile(path) as z:
        doc = etree.fromstring(z.read("word/document.xml"))
        com = etree.fromstring(z.read("word/comments.xml")) if "word/comments.xml" in z.namelist() else None
    return doc, com


def paragraphs(root):
    return [p for p in root.find(W + "body").iter(W + "p")]


def texts(root):
    return [de.text(p) for p in paragraphs(root)]


def highlighted(root, color):
    """{paragraph text: concatenated text of runs with this highlight colour}"""
    out = {}
    for p in paragraphs(root):
        parts = []
        for a in de.atoms(p):
            el = a.el
            if a.kind == "r":
                h = el.find(f"{W}rPr/{W}highlight")
                if h is not None and h.get(W + "val") == color:
                    parts.append(a.text)
            else:
                if any(h.get(W + "val") == color for h in el.iter(W + "highlight")):
                    parts.append(a.text)
        if parts:
            out.setdefault(de.text(p), []).append("".join(parts))
    return {k: "".join(v) for k, v in out.items()}


def structure(root):
    return {
        "equations": len(list(root.iter(M + "oMath"))),
        "drawings": len(list(root.iter(W + "drawing"))) + len(list(root.iter(W + "pict"))),
        "tables": len(list(root.iter(W + "tbl"))),
        "sections": len(list(root.iter(W + "sectPr"))),
        "footnote_refs": len(list(root.iter(W + "footnoteReference"))),
    }


def title_text(root):
    for p in paragraphs(root):
        st = p.find(f"{W}pPr/{W}pStyle")
        if st is not None and "title" in (st.get(W + "val") or "").lower() and de.text(p).strip():
            return de.text(p)
    for p in paragraphs(root):
        if de.text(p).strip():
            return de.text(p)
    return ""


def squash(s):
    return "".join(s.split())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ledger")
    ap.add_argument("--items", nargs="*", default=None, help="all review item IDs, to report unanswered ones")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    lp = Path(a.ledger).resolve()
    L = json.loads(lp.read_text(encoding="utf-8"))

    def resolve(x):
        x = Path(x)
        return x if x.is_absolute() else (lp.parent / x)

    base_p, hi_p, cl_p = resolve(L["baseline"]), resolve(L["highlighted"]), resolve(L["clean"])
    fails, notes = [], []

    def check(ok, msg):
        if not ok:
            fails.append(msg)

    # 1
    check(sha256(base_p) == L["baseline_sha256"], "baseline digest differs from the ledger")
    check(sha256(hi_p) == L["highlighted_sha256"], "highlighted copy changed after the ledger was written")
    check(sha256(cl_p) == L["clean_sha256"], "clean copy changed after the ledger was written")
    base, base_c = load(base_p)
    hi, hi_c = load(hi_p)
    cl, cl_c = load(cl_p)
    for name, root in (("highlighted", hi), ("clean", cl)):
        for k in ("ins", "del", "moveFrom", "moveTo"):
            check(not list(root.iter(W + k)), f"{name} copy carries tracked changes (w:{k})")
    edits = L["edits"]
    text_edits = [e for e in edits if e["op"] != "mark"]
    marks = [e for e in edits if e["op"] == "mark"]

    # 2
    tb, th, tc = texts(base), texts(hi), texts(cl)
    check(th == tc, "clean and highlighted copies differ in text")

    # 3
    after = Counter(e["paragraph_after"] for e in text_edits)
    for e in text_edits:
        after.update(e.get("added_paragraphs") or [])
    before = Counter(e["paragraph_before"] for e in text_edits if e["paragraph_before"] is not None)
    cb, cc = Counter(tb), Counter(tc)
    for t, n in (cc - cb).items():
        if t not in after:
            fails.append(f"unlogged change: {t[:100]!r}")
    for t, n in (cb - cc).items():
        if t not in before:
            fails.append(f"baseline paragraph altered or removed without a ledger entry: {t[:100]!r}")
    for e in text_edits:
        check(e["paragraph_after"] in cc, f"{e['id']}: its paragraph is not in the clean copy")
    new_paras = sum(1 + len(e.get("added_paragraphs") or []) for e in text_edits
                    if e["op"].startswith("new_paragraph") or e["op"] == "new_table_after")
    check(len(tc) == len(tb) + new_paras, f"paragraph count {len(tc)} ≠ baseline {len(tb)} + {new_paras} new")

    # 4
    sb, sc = structure(base), structure(cl)
    new_tables = sum(1 for e in text_edits if e.get("table_added"))
    for k in sb:
        want = sb[k] + (new_tables if k == "tables" else 0)
        check(sc[k] == want, f"{k}: baseline {sb[k]} (+{new_tables if k == 'tables' else 0} new) vs clean {sc[k]}")

    # 5
    if not any(e.get("title_change_approved") for e in edits):
        check(title_text(base) == title_text(cl), "title changed without approval")

    # 6
    color = L.get("highlight", "yellow")
    hb, hh, hc = highlighted(base, color), highlighted(hi, color), highlighted(cl, color)
    ledger_paras = set(after)
    for t, h in hh.items():
        if t not in ledger_paras and hb.get(t) != h:
            fails.append(f"{color} text outside a ledger paragraph: {h[:80]!r}")
    for e in text_edits:
        if e["new"].strip():
            got = squash(hh.get(e["paragraph_after"], ""))
            check(squash(e["new"]) in got, f"{e['id']}: inserted text is not fully highlighted")
    red_b, red_h = highlighted(base, "red"), highlighted(hi, "red")
    mark_paras = {e["paragraph_after"] for e in marks}
    for t, h in red_h.items():
        if red_b.get(t) != h and t not in mark_paras:
            fails.append(f"red highlight not from a mark edit: {h[:80]!r}")
    for e in marks:
        want = squash(e.get("part") or e["old"])
        check(want in squash(red_h.get(e["paragraph_after"], "")) or e.get("color") != "red",
              f"{e['id']}: mark not applied")
    for colr in ("yellow", "red", "green", color):
        b, c = highlighted(base, colr), highlighted(cl, colr)
        check(sum(len(v) for v in c.values()) <= sum(len(v) for v in b.values()),
              f"clean copy carries {colr} highlight not in the baseline")

    # 7
    def n_comments(c):
        return 0 if c is None else len(list(c.iter(W + "comment")))

    added = n_comments(hi_c) - n_comments(base_c)
    check(added == len(edits), f"{added} comments added for {len(edits)} ledger edits")
    check(n_comments(cl_c) == n_comments(base_c), "clean copy gained comments")
    if hi_c is not None:
        bodies = ["".join(t.text or "" for t in c.iter(W + "t")) for c in hi_c.iter(W + "comment")]
        for e in edits:
            tag = ", ".join(e["items"]) if e["items"] else "Author check"
            check(any(b.startswith(f"[{tag}]") for b in bodies), f"{e['id']}: no comment naming [{tag}]")

    # 8
    unanswered = []
    if a.items is not None:
        used = {i for e in edits for i in e["items"]}
        unanswered = [i for i in a.items if i not in used]
        if unanswered:
            notes.append("items with no manuscript change (need a reply-only disposition): " + ", ".join(unanswered))

    # 9
    touched = {}
    for e in text_edits:
        touched.setdefault(e["paragraph_after"], []).append(e)
    for now, group in touched.items():
        words = weaker(group[0]["paragraph_before"] or "", now)
        if words and not any(e.get("finding") for e in group):
            (fails if all("finding" in e for e in group) else notes).append(
                f"{', '.join(e['id'] for e in group)}: the text became weaker ({', '.join(words[:4])}) and no finding "
                "required it. Restore the claim, or name the finding in the plan")

    report = {
        "ledger": str(lp), "pass": not fails, "failures": fails, "notes": notes,
        "counts": {"text_edits": len(text_edits), "author_check_marks": len(marks),
                   "paragraphs_baseline": len(tb), "paragraphs_clean": len(tc)},
        "structure_baseline": sb, "structure_clean": sc, "unanswered_items": unanswered,
    }
    if a.out:
        Path(a.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("pass", "failures", "notes", "counts")}, ensure_ascii=False, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
