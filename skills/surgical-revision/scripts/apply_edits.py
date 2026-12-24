"""Apply a surgical edit plan to a locked .docx and write a highlighted copy, a clean copy and a ledger.

usage: python apply_edits.py PLAN.json --out-dir DIR [--stem NAME] [--force]

The plan (JSON, UTF-8) names the locked baseline and lists edits in the order they are applied:

{
  "baseline": "submitted.docx",                 # relative to the plan file or absolute
  "baseline_sha256": "...",                     # required; the run stops if the file differs
  "comment_author": "Authors",
  "highlight": "yellow",                        # colour of text changed in this round
  "edits": [
    {"id": "E01", "items": ["R1.2"], "op": "sub", "para": "unique text of the paragraph",
     "old": "exact old words", "new": "new words", "comment": "why, for the reviewer",
     "finding": "C03, the verified finding that required it"},    # needed when the new text is weaker
    {"id": "E02", "items": ["R2.1"], "op": "ins_after", "para": "...", "anchor": "...", "new": " Added words."},
    {"id": "E03", "items": ["R3.4"], "op": "new_paragraph_after", "para": "...", "new": "A new paragraph."},
    {"id": "N01", "items": [], "op": "mark", "para": "...", "old": "text around", "part": "0.21",
     "color": "red", "comment": "Not raised by any reviewer; the data give 0.18. Left as submitted."}
  ]
}

Operations: sub (old→new), sub_between (start, end → new), sub_to_end (start → new), ins_after (anchor, new),
ins_before (anchor, new), delete (old), rewrite (whole paragraph → new), new_paragraph_after (new),
new_paragraph_before (new), new_table_after (caption, rows[, footer, widths], width, indent: a captioned three-line
table; the comment anchors on its caption), mark (old[, part], color). New text may use <i>, <b>, <sub>, <sup> and ⟦…⟧ to keep an
equation from the replaced span (see docx_edit.py).

Rules enforced here: every edit except "mark" names at least one review item; a "mark" never changes text and
must say why; edit IDs are unique; outputs are never overwritten without --force. check_revision.py lists every edit
that adds words of doubt and has no "finding". That field stays in the ledger and is never shown to the reviewer.
"""
import argparse
import copy
import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docx_edit as de  # noqa: E402

W_NS = de.W_NS
W = de.W
M = de.M
MAIN = "word/document.xml"
COMMENTS = "word/comments.xml"
RELS = "word/_rels/document.xml.rels"
CTYPES = "[Content_Types].xml"
REL_COMMENTS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments"
CT_COMMENTS = "application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
PKG_CT = "http://schemas.openxmlformats.org/package/2006/content-types"

TEXT_OPS = {"sub", "sub_between", "sub_to_end", "ins_after", "ins_before", "delete", "rewrite",
            "new_paragraph_after", "new_paragraph_before", "new_table_after"}


class PlanError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_zip(path):
    with zipfile.ZipFile(path) as z:
        return [(i, z.read(i.filename)) for i in z.infolist()]


def write_zip(path, entries, replace):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        done = set()
        for info, data in entries:
            name = info.filename
            z.writestr(info, replace.get(name, data))
            done.add(name)
        for name, data in replace.items():
            if name not in done:
                z.writestr(name, data)


def xml_bytes(root):
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def check_plan(plan):
    seen = set()
    for e in plan.get("edits", []):
        eid = e.get("id")
        if not eid or eid in seen:
            raise PlanError(f"missing or duplicate edit id: {eid!r}")
        seen.add(eid)
        op = e.get("op")
        if op == "mark":
            if not e.get("comment"):
                raise PlanError(f"{eid}: a mark must say why (comment)")
            if e.get("new"):
                raise PlanError(f"{eid}: a mark never changes text")
        elif op in TEXT_OPS:
            if not e.get("items"):
                raise PlanError(f"{eid}: a text change must name the review item(s) it answers")
        else:
            raise PlanError(f"{eid}: unknown op {op!r}")
        if op == "new_table_after" and (not e.get("caption") or not e.get("rows") or "width" not in e):
            raise PlanError(f"{eid}: a new table needs caption, rows and width")
        if op == "new_table_after":
            e.setdefault("new", e["caption"])
        if not e.get("para"):
            raise PlanError(f"{eid}: 'para' (unique text locating the paragraph) is required")


def apply_one(root, e, highlight):
    """Apply edit e; return (paragraph element, anchored elements)."""
    p = de.find_paragraph(root, e["para"])
    op = e["op"]
    tag = e["id"]
    de.LAST[:] = []
    if op == "sub":
        de.sub(p, e["old"], e["new"], tag)
    elif op == "sub_between":
        de.sub_between(p, e["start"], e["end"], e["new"], tag)
    elif op == "sub_to_end":
        de.sub_to_end(p, e["start"], e["new"], tag)
    elif op == "ins_after":
        de.ins_after(p, e["anchor"], e["new"], tag)
    elif op == "ins_before":
        de.ins_before(p, e["anchor"], e["new"], tag)
    elif op == "delete":
        de.delete(p, e["old"], tag)
    elif op == "rewrite":
        de.rewrite(p, e["new"], tag)
    elif op == "new_paragraph_after":
        p = de.new_paragraph_after(p, e["new"], tag=tag)
    elif op == "new_paragraph_before":
        p = de.new_paragraph_before(p, e["new"], tag=tag)
    elif op == "new_table_after":
        p, extra, _ = de.new_table_after(p, e, tag=tag)
        e["_extra"] = extra
    elif op == "mark":
        if highlight:
            de.mark(p, e["old"], e.get("part"), e.get("color", "red"), tag)
        else:
            de.find(p, e["old"])            # still check the text exists once
            de.LAST[:] = []
    return p, list(de.LAST)


def para_child(el, p):
    while el.getparent() is not p:
        el = el.getparent()
        if el is None:
            raise PlanError("anchored element is not inside its paragraph")
    return el


def add_comment(comments_root, p, anchored, cid, author, text, date):
    first = para_child(anchored[0], p)
    last = para_child(anchored[-1], p)
    start = etree.Element(W + "commentRangeStart")
    start.set(W + "id", str(cid))
    end = etree.Element(W + "commentRangeEnd")
    end.set(W + "id", str(cid))
    first.addprevious(start)
    last.addnext(end)
    ref_run = etree.Element(W + "r")
    ref = etree.SubElement(ref_run, W + "commentReference")
    ref.set(W + "id", str(cid))
    end.addnext(ref_run)
    c = etree.SubElement(comments_root, W + "comment")
    c.set(W + "id", str(cid))
    c.set(W + "author", author)
    c.set(W + "initials", "".join(w[0] for w in author.split() if w)[:4] or "A")
    c.set(W + "date", date)
    for i, line in enumerate(text.split("\n")):
        cp = etree.SubElement(c, W + "p")
        r = etree.SubElement(cp, W + "r")
        t = etree.SubElement(r, W + "t")
        t.text = line
        t.set(de.XML_SPACE, "preserve")


def ensure_comment_parts(files):
    """Return the comments root and the parts to replace so that word/comments.xml is registered."""
    replace = {}
    if COMMENTS in files:
        croot = etree.fromstring(files[COMMENTS])
    else:
        croot = etree.Element(W + "comments", nsmap={"w": W_NS})
    rels = etree.fromstring(files[RELS])
    if not any(r.get("Type") == REL_COMMENTS for r in rels):
        ids = {r.get("Id") for r in rels}
        n = 1
        while f"rIdSR{n}" in ids:
            n += 1
        r = etree.SubElement(rels, "{%s}Relationship" % PKG_REL)
        r.set("Id", f"rIdSR{n}")
        r.set("Type", REL_COMMENTS)
        r.set("Target", "comments.xml")
        replace[RELS] = xml_bytes(rels)
    ct = etree.fromstring(files[CTYPES])
    if not any(o.get("PartName") == "/word/comments.xml" for o in ct):
        o = etree.SubElement(ct, "{%s}Override" % PKG_CT)
        o.set("PartName", "/word/comments.xml")
        o.set("ContentType", CT_COMMENTS)
        replace[CTYPES] = xml_bytes(ct)
    return croot, replace


def body_paragraphs(root):
    body = root.find(W + "body")
    return [p for p in body.iter(W + "p")]


def build(plan, baseline, out, highlight, author, color, date):
    entries = read_zip(baseline)
    files = {i.filename: d for i, d in entries}
    root = etree.fromstring(files[MAIN])
    de.HIGHLIGHT = highlight
    de.COLOR = color
    de.LOG.clear()
    original = {}                        # id(paragraph) -> text before this run touched it
    rows = []
    replace = {}
    if highlight:
        croot, replace = ensure_comment_parts(files)
        existing = [int(c.get(W + "id")) for c in croot.iter(W + "comment")]
        next_id = max(existing, default=-1) + 1
    for e in plan["edits"]:
        try:
            before_p = de.find_paragraph(root, e["para"])
            if id(before_p) not in original:
                original[id(before_p)] = de.text(before_p)
            p, anchored = apply_one(root, e, highlight)
        except de.EditError as err:
            raise PlanError(f"{e['id']}: {err}") from err
        if e["op"].startswith("new_paragraph") or e["op"] == "new_table_after":
            original[id(p)] = None
        if highlight and anchored:
            items = ", ".join(e.get("items") or []) or "Author check"
            note = f"[{items}] {e.get('comment', '').strip()}".strip()
            add_comment(croot, p, anchored, next_id, author, note, date)
            next_id += 1
        rows.append({"edit": e, "p": p})
    paras = body_paragraphs(root)
    index = {id(p): i + 1 for i, p in enumerate(paras)}
    ledger = []
    for r in rows:
        e, p = r["edit"], r["p"]
        ledger.append({
            "id": e["id"], "items": e.get("items", []), "op": e["op"],
            "old": e.get("old") or e.get("start") or e.get("anchor") or "",
            "new": de.plain(e.get("new", "")),
            "part": e.get("part"), "color": e.get("color") if e["op"] == "mark" else color,
            "comment": e.get("comment", ""), "finding": e.get("finding", ""),
            "paragraph_index": index.get(id(p)),
            "paragraph_before": original.get(id(p)),
            "paragraph_after": de.text(p),
            "added_paragraphs": [de.text(x) for x in e.get("_extra", [])[1:]],
            "table_added": e["op"] == "new_table_after",
            "title_change_approved": bool(e.get("title_change_approved")),
        })
    replace[MAIN] = xml_bytes(root)
    if highlight:
        replace[COMMENTS] = xml_bytes(croot)
    write_zip(out, entries, replace)
    return ledger


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("plan")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--stem", help="output name stem (default: baseline stem)")
    ap.add_argument("--force", action="store_true", help="overwrite existing outputs")
    a = ap.parse_args(argv)
    plan_path = Path(a.plan).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    check_plan(plan)
    baseline = Path(plan["baseline"])
    if not baseline.is_absolute():
        baseline = (plan_path.parent / baseline).resolve()
    digest = sha256(baseline)
    if plan.get("baseline_sha256") != digest:
        raise PlanError(f"baseline SHA-256 {digest} does not match the plan's baseline_sha256")
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = a.stem or baseline.stem
    hi = out_dir / f"{stem}_revised_highlighted.docx"
    clean = out_dir / f"{stem}_revised_clean.docx"
    led = out_dir / f"{stem}_revision_ledger.json"
    for f in (hi, clean, led):
        if f.exists() and not a.force:
            raise PlanError(f"{f} exists; use a new --out-dir or --force")
    author = plan.get("comment_author", "Authors")
    color = plan.get("highlight", "yellow")
    date = plan.get("comment_date") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ledger_hi = build(plan, baseline, hi, True, author, color, date)
    ledger_clean = build(plan, baseline, clean, False, author, color, date)
    for x, y in zip(ledger_hi, ledger_clean):
        if x["paragraph_after"] != y["paragraph_after"]:
            raise PlanError(f"{x['id']}: highlighted and clean copies differ")
    record = {
        "baseline": str(baseline), "baseline_sha256": digest,
        "plan": str(plan_path), "plan_sha256": sha256(plan_path),
        "highlighted": hi.name, "highlighted_sha256": sha256(hi),
        "clean": clean.name, "clean_sha256": sha256(clean),
        "highlight": color, "edits": ledger_hi,
    }
    led.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    n_text = sum(1 for e in ledger_hi if e["op"] != "mark")
    n_mark = len(ledger_hi) - n_text
    print(f"wrote {hi.name}, {clean.name}, {led.name}: {n_text} changes, {n_mark} author-check marks")


if __name__ == "__main__":
    try:
        main()
    except PlanError as err:
        sys.exit(f"error: {err}")
