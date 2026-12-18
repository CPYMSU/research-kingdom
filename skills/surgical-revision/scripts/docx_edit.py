"""Run-level, math-safe text edits on WordprocessingML paragraphs, with a yellow highlight on inserted text
(and mark(): another highlight colour on text that stays unchanged).

A paragraph is read as a sequence of atoms: text runs (w:r) and inline equations (m:oMath, also inside
m:oMathPara). An equation is shown as "⟦its text⟧" in the paragraph's flat text and is never split: an edit may
remove it, keep it (by naming it as ⟦text⟧ in the new markup, which moves the original element) or leave it alone,
but a span that cuts through an equation is an error. Runs are split at the edges of an edit, so the text around an
edit keeps its formatting and stays unhighlighted.

Markup for new text: <i>, <b>, <sub>, <sup> (nestable) and ⟦…⟧ for an equation kept from the replaced span.
Straight and curly quotes and apostrophes match each other when old text is searched for.
"""
import copy
import re

from lxml import etree

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
W = "{%s}" % W_NS
M = "{%s}" % M_NS

RPR_ORDER = ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike", "outline",
             "shadow", "emboss", "imprint", "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing", "w",
             "kern", "position", "sz", "szCs", "highlight", "u", "effect", "bdr", "shd", "fitText", "vertAlign",
             "rtl", "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath"]
CONTAINERS = {W + "hyperlink", W + "smartTag", W + "ins", W + "sdt", W + "sdtContent", W + "fldSimple",
              W + "customXml", M + "oMathPara"}
OBJ = "￼"

HIGHLIGHT = True          # switched off for the clean copy
COLOR = "yellow"          # highlight colour for inserted text (a later round can use another colour)
LOG = []                  # every edit, for the response letter
LAST = []                 # elements inserted (or marked) by the latest edit, for anchoring a comment


class EditError(Exception):
    pass


# ---------------------------------------------------------------- reading
def run_text(r):
    out = []
    for ch in r:
        tag = ch.tag
        if tag == W + "t":
            out.append(ch.text or "")
        elif tag == W + "tab":
            out.append("\t")
        elif tag in (W + "br", W + "cr"):
            out.append("\n")
        elif tag == W + "noBreakHyphen":
            out.append("‑")
        elif tag == W + "softHyphen":
            out.append("­")
        elif tag in (W + "rPr", W + "lastRenderedPageBreak", W + "commentReference", W + "annotationRef"):
            continue
        else:
            out.append(OBJ)
    return "".join(out)


def math_text(o):
    return "⟦" + "".join(t.text or "" for t in o.iter(M + "t")) + "⟧"


class Atom:
    __slots__ = ("kind", "el", "text", "start", "end")

    def __init__(self, kind, el, text, start):
        self.kind, self.el, self.text, self.start = kind, el, text, start
        self.end = start + len(text)


def atoms(p):
    out, pos = [], 0

    def walk(node):
        nonlocal pos
        for ch in node:
            if ch.tag == M + "oMath":
                a = Atom("m", ch, math_text(ch), pos)
            elif ch.tag == W + "r":
                a = Atom("r", ch, run_text(ch), pos)
            elif ch.tag in CONTAINERS:
                walk(ch)
                continue
            else:
                continue
            out.append(a)
            pos = a.end
    walk(p)
    return out


def text(p):
    return "".join(a.text for a in atoms(p))


def normalize(p):
    """One content element per run (w:t, w:tab, ...), so a run can be split by its text alone."""
    for r in [a.el for a in atoms(p) if a.kind == "r"]:
        for lb in r.findall(W + "lastRenderedPageBreak"):
            r.remove(lb)
        content = [c for c in r if c.tag != W + "rPr"]
        if len(content) <= 1:
            continue
        rpr = r.find(W + "rPr")
        prev = r
        for c in content[1:]:
            nr = etree.Element(W + "r")
            if rpr is not None:
                nr.append(copy.deepcopy(rpr))
            nr.append(c)          # moves c out of r
            prev.addnext(nr)
            prev = nr


def pattern(old):
    out = []
    for ch in old:
        if ch in "'’":
            out.append("['’]")
        elif ch in '"“”':
            out.append('["“”]')
        else:
            out.append(re.escape(ch))
    return "".join(out)


def find(p, old):
    t = text(p)
    hits = [m.span() for m in re.finditer(pattern(old), t)]
    if len(hits) != 1:
        raise EditError(f"{len(hits)} matches for {old!r} in paragraph {t[:90]!r}")
    return hits[0]


# ---------------------------------------------------------------- run properties
def _put(rpr, name, val=None):
    for old in rpr.findall(W + name):
        rpr.remove(old)
    el = etree.Element(W + name)
    if val is not None:
        el.set(W + "val", val)
    k = RPR_ORDER.index(name)
    for i, ch in enumerate(rpr):
        local = etree.QName(ch).localname
        if local in RPR_ORDER and RPR_ORDER.index(local) > k:
            rpr.insert(i, el)
            return el
    rpr.append(el)
    return el


def base_rpr(r):
    """A run's properties without the character formatting that markup and highlighting set."""
    src = r.find(W + "rPr") if r is not None else None
    rpr = copy.deepcopy(src) if src is not None else etree.Element(W + "rPr")
    for name in ("rStyle", "b", "bCs", "i", "iCs", "vertAlign", "highlight", "u", "strike"):
        for el in rpr.findall(W + name):
            rpr.remove(el)
    for el in rpr.findall(W + "rPrChange"):
        rpr.remove(el)
    return rpr


def highlight_run(r, color="yellow"):
    if not HIGHLIGHT:
        return
    rpr = r.find(W + "rPr")
    if rpr is None:
        rpr = etree.Element(W + "rPr")
        r.insert(0, rpr)
    _put(rpr, "highlight", color)


def highlight_math(o, color="yellow"):
    """Highlight every math run of an equation (m:r carries w:rPr after m:rPr)."""
    if not HIGHLIGHT:
        return
    for mr in o.iter(M + "r"):
        rpr = mr.find(W + "rPr")
        if rpr is None:
            rpr = etree.Element(W + "rPr")
            mrpr = mr.find(M + "rPr")
            if mrpr is not None:
                mrpr.addnext(rpr)
            else:
                mr.insert(0, rpr)
        _put(rpr, "highlight", color)


def make_run(txt, flags, base):
    r = etree.Element(W + "r")
    rpr = copy.deepcopy(base)
    if "b" in flags:
        _put(rpr, "b"); _put(rpr, "bCs")
    if "i" in flags:
        _put(rpr, "i"); _put(rpr, "iCs")
    if "sub" in flags:
        _put(rpr, "vertAlign", "subscript")
    if "sup" in flags:
        _put(rpr, "vertAlign", "superscript")
    if HIGHLIGHT:
        _put(rpr, "highlight", COLOR)
    if len(rpr):
        r.append(rpr)
    t = etree.SubElement(r, W + "t")
    t.text = txt
    t.set(XML_SPACE, "preserve")
    return r


TOKEN = re.compile(r"(</?(?:i|b|sub|sup)>|⟦[^⟧]*⟧)")


def parse(markup):
    segs, flags = [], []
    for tok in TOKEN.split(markup):
        if not tok:
            continue
        m = re.fullmatch(r"<(/?)(i|b|sub|sup)>", tok)
        if m:
            if m.group(1):
                if not flags or flags[-1] != m.group(2):
                    raise EditError(f"unbalanced </{m.group(2)}> in {markup!r}")
                flags.pop()
            else:
                flags.append(m.group(2))
        elif tok.startswith("⟦"):
            segs.append(("m", tok, None))
        else:
            segs.append(("t", tok, frozenset(flags)))
    if flags:
        raise EditError(f"unclosed tags {flags} in {markup!r}")
    return segs


def plain(markup):
    return re.sub(r"</?(?:i|b|sub|sup)>", "", markup)


# ---------------------------------------------------------------- editing
def _split_at(p, pos):
    for a in atoms(p):
        if a.start < pos < a.end:
            if a.kind == "m":
                raise EditError(f"edit boundary at {pos} cuts the equation {a.text!r}")
            t = a.el.find(W + "t")
            if t is None:
                raise EditError(f"cannot split run {a.text!r}")
            k = pos - a.start
            r2 = copy.deepcopy(a.el)
            s = t.text or ""
            t.text = s[:k]
            t.set(XML_SPACE, "preserve")
            t2 = r2.find(W + "t")
            t2.text = s[k:]
            t2.set(XML_SPACE, "preserve")
            a.el.addnext(r2)
            return


def _climb(el, p, before):
    """Move an insertion point out of hyperlinks and display-math wrappers it sits at the edge of."""
    while el.getparent() is not p and el.getparent().tag in CONTAINERS:
        par = el.getparent()
        kids = [c for c in par if c.tag in (W + "r", M + "oMath") or c.tag in CONTAINERS]
        edge = kids[0] if before else kids[-1]
        if edge is not el and par.tag != M + "oMathPara":
            break
        if par.tag == M + "oMathPara" and len([c for c in par if c.tag == M + "oMath"]) > 1:
            raise EditError("insertion inside a multi-equation display")
        el = par
    return el


def replace_span(p, s, e, markup, base_from=None):
    normalize(p)
    _split_at(p, s)
    _split_at(p, e)
    at = atoms(p)
    inside = [a for a in at if a.start >= s and a.end <= e and (a.end > a.start or s < a.start < e)]
    segs = parse(markup)
    kept = {}
    for kind, tok, _ in segs:
        if kind == "m":
            cand = [a for a in inside if a.kind == "m" and a.text == tok and id(a) not in kept.values()]
            if not cand:
                raise EditError(f"equation {tok} is not in the replaced span of {text(p)[:80]!r}")
            kept[tok + str(len(kept))] = id(cand[0])
    kept_ids = set(kept.values())
    # formatting source
    if base_from is not None:
        base = base_rpr(base_from)
    else:
        src = next((a.el for a in inside if a.kind == "r" and a.text.strip()), None)
        if src is None:
            src = next((a.el for a in reversed(at) if a.kind == "r" and a.end <= s and a.text.strip()), None)
        if src is None:
            src = next((a.el for a in at if a.kind == "r" and a.start >= e), None)
        base = base_rpr(src)
    # where to insert
    if not at:
        anchor, before = None, False
    elif inside:
        anchor, before = inside[0].el, True
    else:
        prev = [a for a in at if a.end <= s and a.end > a.start]
        if prev:
            anchor, before = prev[-1].el, False
        else:
            anchor, before = at[0].el, True
    if anchor is None:              # empty paragraph: append after its properties
        ppr = p.find(W + "pPr")
        anchor = ppr if ppr is not None else None
        if anchor is None:
            for el in [make_run(tok, flags, base) for kind, tok, flags in segs if kind == "t"]:
                p.append(el)
            return
    else:
        anchor = _climb(anchor, p, before)
    by_id = {id(a): a for a in inside}
    new = []
    used = set()
    for kind, tok, flags in segs:
        if kind == "t":
            new.append(make_run(tok, flags, base))
        else:
            a = next(by_id[i] for i in kept_ids if by_id[i].text == tok and i not in used)
            used.add(id(a))
            new.append(a.el)
    if not new:                     # pure deletion: keep an empty run as the anchor of its comment
        new.append(etree.Element(W + "r"))
    LAST[:] = new
    # insert (moving kept equations), then remove the rest of the span
    if before:
        for el in new:
            anchor.addprevious(el)
    else:
        ref = anchor
        for el in new:
            ref.addnext(el)
            ref = el
    for a in inside:
        if id(a) in kept_ids:
            continue
        par = a.el.getparent()
        if par is not None:
            par.remove(a.el)
            if par.tag == M + "oMathPara" and par.find(M + "oMath") is None:
                par.getparent().remove(par)


def sub(p, old, new, tag="", base_from=None):
    s, e = find(p, old)
    replace_span(p, s, e, new, base_from)
    LOG.append({"kind": "sub", "tag": tag, "old": old, "new": plain(new), "par": p})


def sub_between(p, start_text, end_text, new, tag="", base_from=None):
    """Replace from the start of start_text to the end of end_text (each unique in the paragraph)."""
    s, _ = find(p, start_text)
    _, e = find(p, end_text)
    if e <= s:
        raise EditError(f"{end_text!r} does not follow {start_text!r}")
    old = text(p)[s:e]
    replace_span(p, s, e, new, base_from)
    LOG.append({"kind": "sub", "tag": tag, "old": old, "new": plain(new), "par": p})


def sub_to_end(p, start_text, new, tag="", base_from=None):
    """Replace from the start of start_text to the end of the paragraph."""
    s, _ = find(p, start_text)
    t = text(p)
    e = len(t.rstrip())
    if OBJ in t[s:e]:
        raise EditError("span holds an object")
    replace_span(p, s, e, new, base_from)
    LOG.append({"kind": "sub", "tag": tag, "old": t[s:e], "new": plain(new), "par": p})


def delete_final_period(p, tag=""):
    t = text(p).rstrip()
    if not t.endswith("."):
        raise EditError(f"no final period in {t[-60:]!r}")
    replace_span(p, len(t) - 1, len(t), "")
    LOG.append({"kind": "delete", "tag": tag, "old": ".", "new": "", "par": p})


def ins_after(p, anchor_text, new, tag="", base_from=None):
    s, e = find(p, anchor_text)
    replace_span(p, e, e, new, base_from)
    LOG.append({"kind": "insert", "tag": tag, "old": "", "new": plain(new), "par": p})


def ins_before(p, anchor_text, new, tag="", base_from=None):
    s, e = find(p, anchor_text)
    replace_span(p, s, s, new, base_from)
    LOG.append({"kind": "insert", "tag": tag, "old": "", "new": plain(new), "par": p})


def delete(p, old, tag=""):
    s, e = find(p, old)
    replace_span(p, s, e, "")
    LOG.append({"kind": "delete", "tag": tag, "old": old, "new": "", "par": p})


def mark(p, old, part=None, color="red", tag=""):
    """Highlight text that stays as it is in another colour: part (default: all of old) inside the one match of
    old. An equation the marked text touches is marked whole. The text does not change; logged as kind 'mark'."""
    s, e = find(p, old)
    if part is not None:
        span = text(p)[s:e]
        k = span.find(part)
        if k < 0 or span.find(part, k + 1) >= 0:
            raise EditError(f"{part!r} is not once in {old!r}")
        s, e = s + k, s + k + len(part)
    for a in atoms(p):
        if a.kind == "m" and a.start < e and a.end > s:
            s, e = min(s, a.start), max(e, a.end)
    normalize(p)
    _split_at(p, s)
    _split_at(p, e)
    LAST[:] = []
    for a in atoms(p):
        if a.start >= s and a.end <= e and a.end > a.start:
            LAST.append(a.el)
            if a.kind == "r":
                highlight_run(a.el, color)
            else:
                highlight_math(a.el, color)
    marked_text = text(p)[s:e]
    LOG.append({"kind": "mark", "tag": tag, "old": marked_text, "new": marked_text, "par": p})
    return marked_text


def rewrite(p, new, tag="", base_from=None):
    t = text(p)
    if OBJ in t:
        raise EditError(f"paragraph holds an object: {t[:80]!r}")
    replace_span(p, 0, len(t), new, base_from)
    LOG.append({"kind": "rewrite", "tag": tag, "old": t, "new": plain(new), "par": p})


def new_paragraph_after(ref, new, like=None, tag="", base_from=None):
    """A paragraph after ref, with the paragraph properties of like (default ref)."""
    like = ref if like is None else like
    p = etree.Element(W + "p")
    ppr = like.find(W + "pPr")
    if ppr is not None:
        ppr = copy.deepcopy(ppr)
        for el in ppr.findall(W + "sectPr"):
            ppr.remove(el)
        p.append(ppr)
    if base_from is None:
        base_from = next((a.el for a in atoms(like) if a.kind == "r" and a.text.strip()), None)
    base = base_rpr(base_from)
    for kind, tok, flags in parse(new):
        if kind != "t":
            raise EditError("a new paragraph cannot take an existing equation")
        p.append(make_run(tok, flags, base))
    ref.addnext(p)
    LAST[:] = [r for r in p if r.tag == W + "r"]
    LOG.append({"kind": "new paragraph", "tag": tag, "old": "", "new": plain(new), "par": p})
    return p


def new_paragraph_before(ref, new, like=None, tag="", base_from=None):
    holder = etree.Element(W + "p")
    ref.addprevious(holder)
    p = new_paragraph_after(holder, new, like=like if like is not None else ref, tag=tag, base_from=base_from)
    holder.getparent().remove(holder)
    return p


def highlight_paragraph(p):
    for a in atoms(p):
        if a.kind == "r":
            highlight_run(a.el)
        else:
            highlight_math(a.el)


def find_paragraph(root, needle, style=None):
    hits = []
    for p in root.iter(W + "p"):
        if style is not None:
            st = p.find(f"{W}pPr/{W}pStyle")
            if st is None or st.get(W + "val") != style:
                continue
        if re.search(pattern(needle), text(p)):
            hits.append(p)
    if len(hits) != 1:
        raise EditError(f"{len(hits)} paragraphs contain {needle!r}")
    return hits[0]


def set_runs(p, markup, base_from=None):
    """Replace all runs and equations of a (table-cell) paragraph with new text, keeping its properties."""
    if base_from is None:
        base_from = next((a.el for a in atoms(p) if a.kind == "r"), None)
    base = base_rpr(base_from)
    for ch in list(p):
        if ch.tag != W + "pPr":
            p.remove(ch)
    for kind, tok, flags in parse(markup):
        if kind != "t":
            raise EditError("set_runs takes text only")
        p.append(make_run(tok, flags, base))


def _styled_paragraph(style, markup, base, align=None, indent_zero=False, keep_next=False):
    p = etree.Element(W + "p")
    ppr = etree.SubElement(p, W + "pPr")
    if style:
        st = etree.SubElement(ppr, W + "pStyle")
        st.set(W + "val", style)
    if keep_next:
        etree.SubElement(ppr, W + "keepNext")
    if indent_zero:
        ind = etree.SubElement(ppr, W + "ind")
        ind.set(W + "left", "0")
        ind.set(W + "firstLine", "0")
    if align:
        jc = etree.SubElement(ppr, W + "jc")
        jc.set(W + "val", align)
    for kind, tok, flags in parse(markup):
        if kind != "t":
            raise EditError("a new table cannot take an existing equation")
        p.append(make_run(tok, flags, base))
    return p


def _border(parent, name, val="single", sz="8"):
    b = etree.SubElement(parent, W + name)
    b.set(W + "val", val)
    if val != "nil":
        b.set(W + "sz", sz)
        b.set(W + "space", "0")
        b.set(W + "color", "000000")
    return b


def new_table_after(ref, spec, tag=""):
    """A captioned three-line table (caption, header row, body rows, optional footer) after paragraph ref.

    spec: caption (markup), rows (list of lists of cell markup; row 0 is the header), footer (markup, optional),
    widths (fractions summing to 1, optional), width and indent (twips; default: the text column of ref),
    caption_style, cell_style, footer_style (style IDs; defaults are the MDPI ones), font_half_points (default 18).
    Returns (caption paragraph, list of every new paragraph, table element)."""
    rows = spec["rows"]
    ncol = len(rows[0])
    if any(len(r) != ncol for r in rows):
        raise EditError("every table row needs the same number of cells")
    base_from = next((a.el for a in atoms(ref) if a.kind == "r" and a.text.strip()), None)
    base = base_rpr(base_from)
    cell_base = copy.deepcopy(base)
    hp = str(spec.get("font_half_points", 18))
    _put(cell_base, "sz", hp)
    _put(cell_base, "szCs", hp)
    indent = int(spec.get("indent", 0))
    width = int(spec["width"])
    fr = spec.get("widths") or [1 / ncol] * ncol
    cols = [int(width * f) for f in fr]
    cols[-1] += width - sum(cols)
    cap = _styled_paragraph(spec.get("caption_style", "MDPI41tablecaption"), spec["caption"], base, keep_next=True)
    tbl = etree.Element(W + "tbl")
    tpr = etree.SubElement(tbl, W + "tblPr")
    tw = etree.SubElement(tpr, W + "tblW")
    tw.set(W + "w", str(width))
    tw.set(W + "type", "dxa")
    ti = etree.SubElement(tpr, W + "tblInd")
    ti.set(W + "w", str(indent))
    ti.set(W + "type", "dxa")
    bd = etree.SubElement(tpr, W + "tblBorders")
    _border(bd, "top")
    _border(bd, "left", "nil")
    _border(bd, "bottom")
    _border(bd, "right", "nil")
    _border(bd, "insideH", "nil")
    _border(bd, "insideV", "nil")
    lay = etree.SubElement(tpr, W + "tblLayout")
    lay.set(W + "type", "fixed")
    mar = etree.SubElement(tpr, W + "tblCellMar")
    for side, v in (("left", "57"), ("right", "57")):
        m = etree.SubElement(mar, W + side)
        m.set(W + "w", v)
        m.set(W + "type", "dxa")
    grid = etree.SubElement(tbl, W + "tblGrid")
    for c in cols:
        g = etree.SubElement(grid, W + "gridCol")
        g.set(W + "w", str(c))
    new_ps = [cap]
    for i, row in enumerate(rows):
        tr = etree.SubElement(tbl, W + "tr")
        trpr = etree.SubElement(tr, W + "trPr")
        etree.SubElement(trpr, W + "cantSplit")
        if i == 0:
            etree.SubElement(trpr, W + "tblHeader")
        for j, cell in enumerate(row):
            tc = etree.SubElement(tr, W + "tc")
            tcpr = etree.SubElement(tc, W + "tcPr")
            cw = etree.SubElement(tcpr, W + "tcW")
            cw.set(W + "w", str(cols[j]))
            cw.set(W + "type", "dxa")
            if i == 0:
                cb = etree.SubElement(tcpr, W + "tcBorders")
                _border(cb, "bottom", sz="4")
            va = etree.SubElement(tcpr, W + "vAlign")
            va.set(W + "val", "center")
            markup = f"<b>{cell}</b>" if i == 0 and cell and "<b>" not in cell else cell
            p = _styled_paragraph(spec.get("cell_style", "MDPI42tablebody"), markup, cell_base,
                                  align="left" if j == 0 else "center", indent_zero=True, keep_next=i == 0)
            tc.append(p)
            new_ps.append(p)
    ref.addnext(cap)
    cap.addnext(tbl)
    last = tbl
    if spec.get("footer"):
        foot = _styled_paragraph(spec.get("footer_style", "MDPI43tablefooter"), spec["footer"], cell_base)
        tbl.addnext(foot)
        new_ps.append(foot)
        last = foot
    LAST[:] = [r for r in cap if r.tag == W + "r"]
    LOG.append({"kind": "new table", "tag": tag, "old": "", "new": plain(spec["caption"]), "par": cap})
    return cap, new_ps, tbl
