"""Checks around the drawing: the page before it, the colours, the finished files and the finished document.

    python check_figures.py page manuscript.docx          # how wide a figure may be
    python check_figures.py colours "#0072B2,#D55E00"     # which colours readers can tell apart
    python check_figures.py files figures --width 6.5     # size, resolution, fonts and smallest text
    python check_figures.py document paper.pdf            # holes in pages, wide or soft pictures, fonts

`page` and `colours` need only Python. PDF files need PyMuPDF. The exit code is 1 when something should be changed.
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

# ---------------------------------------------------------------- colours
# Simulation for full colour blindness (Machado, Oliveira and Fernandes 2009), applied to linear RGB.
EYES = {
    "all readers": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "red-blind": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "green-blind": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "blue-blind": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
# OKLab (Ottosson 2020): equal distances look roughly equally large.
CONES = ((0.4122214708, 0.5363325363, 0.0514459929), (0.2119034982, 0.6806995451, 0.1073969566),
         (0.0883024619, 0.2817188376, 0.6299787005))
OKLAB = ((0.2104542553, 0.7936177850, -0.0040720468), (1.9779984951, -2.4285922050, 0.4505937099),
         (0.0259040371, 0.7827717662, -0.8086757660))
APART, CLOSE = 10, 6  # distances below 6 were lost to red-blind or green-blind readers in known bad pairs


def linear(colour):
    """A colour such as #0072B2 as linear light."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", colour):
        raise SystemExit(f"write each colour as #rrggbb, not {colour!r}")
    values = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]


def _times(matrix, vector):
    return [sum(a * b for a, b in zip(line, vector)) for line in matrix]


def oklab(colour, eye="all readers"):
    seen = [min(1.0, max(0.0, v)) for v in _times(EYES[eye], linear(colour))]
    return [100 * v for v in _times(OKLAB, [v ** (1 / 3) for v in _times(CONES, seen)])]


def distance(first, second, eye="all readers"):
    return sum((a - b) ** 2 for a, b in zip(oklab(first, eye), oklab(second, eye))) ** 0.5


def contrast(first, second):
    """Contrast ratio from 1 to 21. Text needs 4.5 and a line or a mark needs 3."""
    light = sorted((_times(((0.2126, 0.7152, 0.0722),), linear(c))[0] for c in (first, second)), reverse=True)
    return (light[0] + 0.05) / (light[1] + 0.05)


def compare_colours(colours, background="#ffffff"):
    """One line for every colour and every pair, and whether something has to change."""
    lines, fault = [], False
    for colour in colours:
        ratio = contrast(colour, background)
        use = "text, lines and areas" if ratio >= 4.5 else "lines and areas" if ratio >= 3 else "areas with a label only"
        lines.append(f"{colour}  contrast {ratio:4.1f}  {use}")
    for i, first in enumerate(colours):
        for second in colours[i + 1:]:
            seen = {eye: distance(first, second, eye) for eye in EYES}
            worst = min(("all readers", "red-blind", "green-blind"), key=seen.get)
            verdict = "apart" if seen[worst] >= APART else f"close for {worst}: add a shape, a line style or a name" \
                if seen[worst] >= CLOSE else f"too close for {worst}: change one of them"
            fault |= seen[worst] < CLOSE
            grey = abs(oklab(first)[0] - oklab(second)[0]) < 8
            lines.append(f"{first} {second}  {verdict}" + ("  (the same grey in a black and white print)" if grey else ""))
    return lines, fault


# ---------------------------------------------------------------- the page that the figure goes to
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
EXTENT = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent"


def _number(element, name, default=None):
    value = None if element is None else element.get(W + name)
    return default if value is None else float(value)


def _indent(properties):
    """Left and right indent in twips, or None where the element says nothing."""
    ind = None if properties is None else properties.find(W + "ind")
    left = _number(ind, "left", _number(ind, "start"))
    return left, _number(ind, "right", _number(ind, "end"))


def read_page(path):
    """Every section of a Word file with its page and columns, the column that most of the text uses, and the pictures."""
    with zipfile.ZipFile(path) as z:
        body = ElementTree.fromstring(z.read("word/document.xml")).find(W + "body")
        styles = ElementTree.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in z.namelist() else None
    known, normal, base = {}, None, (None, None)
    if styles is not None:
        base = _indent(styles.find(f"{W}docDefaults/{W}pPrDefault/{W}pPr"))
        for style in styles.iter(W + "style"):
            if style.get(W + "type") == "paragraph":
                parent = style.find(W + "basedOn")
                known[style.get(W + "styleId")] = (None if parent is None else parent.get(W + "val"),
                                                   _indent(style.find(W + "pPr")))
                if style.get(W + "default") in ("1", "true", "on"):
                    normal = style.get(W + "styleId")

    def effective(properties):
        """The indents of a paragraph: its own, else those of its style and of the styles below it."""
        found = list(_indent(properties))
        name = None if properties is None else properties.find(W + "pStyle")
        name, seen = normal if name is None else name.get(W + "val"), set()
        while name in known and name not in seen:
            seen.add(name)
            name, ind = known[name]
            found = [own if own is not None else new for own, new in zip(found, ind)]
        return tuple(f if f is not None else b or 0.0 for f, b in zip(found, base))

    sections, text = [], Counter()

    def close(properties):
        size, margins, columns = (None if properties is None else properties.find(W + n) for n in ("pgSz", "pgMar", "cols"))
        wide, high = _number(size, "w"), _number(size, "h")
        if wide is None:
            sections.append(None)
        else:
            left, right = _number(margins, "left", 1440), _number(margins, "right", 1440)
            room = wide - left - right - _number(margins, "gutter", 0)
            own = [] if columns is None else [_number(c, "w") for c in columns.findall(W + "col")]
            count = len(own) or int(_number(columns, "num", 1))
            column = min(own) if own else (room - (count - 1) * _number(columns, "space", 720)) / count
            indent = text.most_common(1)[0][0] if text else (0.0, 0.0)
            sections.append(dict(page=(wide / 1440, high / 1440), margins=(left / 1440, right / 1440), columns=count,
                                 column=column / 1440, indent=(indent[0] / 1440, indent[1] / 1440),
                                 text=(column - sum(indent)) / 1440, letters=sum(text.values())))
        text.clear()

    for block in body:
        if block.tag == W + "p":
            properties = block.find(W + "pPr")
            letters = sum(len(t.text or "") for t in block.iter(W + "t"))
            if letters:
                text[effective(properties)] += letters
            section = None if properties is None else properties.find(W + "sectPr")
            if section is not None:
                close(section)
    close(body.find(W + "sectPr"))
    pictures = [float(e.get("cx")) / 914400 for e in body.iter(EXTENT)]
    return sections, pictures


def report_page(path):
    sections, pictures = read_page(path)
    lines, fault = [], False
    for number, s in enumerate(sections, 1):
        if s is None:
            lines.append(f"section {number}: the file sets no page size, so the printed width is open. Set the size first.")
            fault = True
            continue
        columns = "1 column" if s["columns"] == 1 else f"{s['columns']} columns"
        lines.append(f"section {number}: page {s['page'][0]:.2f} x {s['page'][1]:.2f} in, margins {s['margins'][0]:.2f} "
                     f"and {s['margins'][1]:.2f} in, {columns} of {s['column']:.2f} in")
        if sum(s["indent"]) > 0.02:
            lines.append(f"  most of the text is indented by {s['indent'][0]:.2f} and {s['indent'][1]:.2f} in")
    main = max((s for s in sections if s), key=lambda s: s["letters"], default=None)
    if main:
        advice = f"draw figures {main['text']:.2f} in wide"
        if sum(main["indent"]) > 0.02:
            advice += f", or up to {main['column']:.2f} in where the journal lets figures use the indent"
        if main["columns"] > 1:
            advice += f", or {main['page'][0] - sum(main['margins']):.2f} in across both columns"
        lines.append(advice)
    if pictures:
        lines.append(f"pictures now in the file: {len(pictures)}, from {min(pictures):.2f} to {max(pictures):.2f} in wide")
    return lines, fault


# ---------------------------------------------------------------- the finished files
def _fitz():
    try:
        import pymupdf
    except ImportError:
        raise SystemExit("PDF files need PyMuPDF: python -m pip install pymupdf") from None
    return pymupdf


def inspect_file(path, width=None, smallest=6.0):
    """The printed size of a figure file, and what an editor or a reader would object to."""
    path, faults = Path(path), []
    data, kind = path.read_bytes(), path.suffix.lower()
    note = ""
    if kind == ".png":
        across, down = struct.unpack(">II", data[16:24])
        at = data.find(b"pHYs")
        dpi = struct.unpack(">I", data[at + 4:at + 8])[0] * 0.0254 if at > 0 else None
        if not dpi:
            return f"{path.name}: {across} x {down} pixels", ["no resolution in the file, so its printed size is open"]
        size, note = (across / dpi, down / dpi), f", {dpi:.0f} dpi"
        if dpi < 299:
            faults.append("less than 300 dpi")
    elif kind == ".svg":
        head = data[:4000].decode("utf-8", "replace")
        found = [re.search(rf'<svg[^>]*?\b{side}="([\d.]+)(pt|in|mm|px|)"', head) for side in ("width", "height")]
        if not all(found):
            return path.name, ["no size in the file"]
        unit = {"pt": 72, "in": 1, "mm": 25.4}.get(found[0][2], 96)
        size = float(found[0][1]) / unit, float(found[1][1]) / unit
        if b"<text" in data:
            faults.append("live text, which Word spaces badly: export letters as outlines")
    elif kind == ".pdf":
        page = _fitz().open(path)[0]
        size = page.rect.width / 72, page.rect.height / 72
        if any(font[2] == "Type3" for font in page.get_fonts()):
            faults.append("Type 3 fonts, which many journals refuse")
        sizes = [s["size"] for b in page.get_text("dict")["blocks"] for line in b.get("lines", ()) for s in line["spans"]
                 if re.search(r"\w.*\w.*\w", s["text"])]  # words, not subscripts
        if sizes:
            note = f", text from {min(sizes):.1f} to {max(sizes):.1f} pt"
            if min(sizes) < smallest - 0.05:
                faults.append(f"text of {min(sizes):.1f} pt, smaller than {smallest:g}")
        if page.get_images() and not page.get_drawings():
            faults.append("a picture inside a PDF, not a vector drawing")
    else:
        return path.name, [f"no check for {kind} files"]
    if width and abs(size[0] - width) > 0.02 and size[0] > width:
        faults.append(f"{size[0] - width:.2f} in wider than the column")
    return f"{path.name}: {size[0]:.2f} x {size[1]:.2f} in{note}", faults


def report_files(paths, width=None):
    files = [f for p in map(Path, paths) for f in (sorted(p.iterdir()) if p.is_dir() else [p])
             if not p.is_dir() or f.suffix.lower() in (".png", ".svg", ".pdf")]
    lines, fault = [], not files
    for file in files:
        size, faults = inspect_file(file, width)
        lines += [size, *(f"  - {f}" for f in faults)]
        fault |= bool(faults)
    return lines or ["no figure files found"], fault


# ---------------------------------------------------------------- the finished document
def report_document(path, hole=1.2, dpi=290):
    """Look for what goes wrong when figures are put on pages."""
    pymupdf = _fitz()
    document = pymupdf.open(path)
    pages, repeated = [], Counter()
    for page in document:
        words = []
        for block in page.get_text("dict")["blocks"]:
            if block["type"] == 0:
                text = " ".join(span["text"] for line in block["lines"] for span in line["spans"])
                words.append((pymupdf.Rect(block["bbox"]), re.sub(r"\s+", " ", text).strip()))
        words = [(box, text) for box, text in words if text]
        pages.append((page, words))
        repeated.update({(round(box.y0 / 6), re.sub(r"\d+", "#", text)) for box, text in words})
    often = {key for key, count in repeated.items() if count > max(1, 0.4 * len(pages))}
    lines, faults, feet, captions, starts, right = [], [], [], [], Counter(), 0
    for number, (page, words) in enumerate(pages, 1):
        body = [(box, text) for box, text in words if (round(box.y0 / 6), re.sub(r"\d+", "#", text)) not in often]
        edge = min([box.y0 for box, text in words if box.y0 > 0.85 * page.rect.height and (box, text) not in body],
                   default=page.rect.height)
        marks = [pymupdf.Rect(b) for _, b in page.get_bboxlog()]
        marks = [m for m in marks if m.y1 < edge and m.height < 0.9 * page.rect.height and m.width > 0 and m.y0 >= 0]
        feet.append(max([m.y1 for m in marks if not (m.y1 < 0.08 * page.rect.height)], default=0))
        named = (re.match(r"((?:Figure|Fig\.|Table)\s+[A-Z]?\d+)\s*[.:|]\s", text) for _, text in body)
        captions += [(number, match[1]) for match in named if match]
        for box, text in body:
            if len(text) > 200:
                starts[round(box.x0)] += len(text)
                right = max(right, box.x1)
        for picture in page.get_image_info():
            box = pymupdf.Rect(picture["bbox"])
            if box.width > 60 and picture["width"] / (box.width / 72) < dpi:
                faults.append(f"page {number}: a picture with {picture['width'] / (box.width / 72):.0f} dpi")
        if any(font[2] == "Type3" for font in page.get_fonts()):
            faults.append(f"page {number}: Type 3 fonts")
    foot = sorted(feet)[-max(1, len(feet) // 10)] if feet else 0
    for number, bottom in enumerate(feet[:-1], 1):
        free = (foot - bottom) / 72
        if free > hole:
            following = [name for at, name in captions if at == number + 1]
            faults.append(f"page {number}: {free:.1f} in empty at the foot"
                          + (f", before {following[0]}" if following else ""))
    if starts:
        usual = [x for x, letters in starts.items() if letters > 0.05 * sum(starts.values())]
        left = min(usual or starts)
        for number, (page, _) in enumerate(pages, 1):
            wide = [pymupdf.Rect(p["bbox"]) for p in page.get_image_info()]
            if any(box.width > 60 and (box.x0 < left - 8 or box.x1 > right + 8) for box in wide):
                faults.append(f"page {number}: a picture wider than the text")
    listed = "; ".join(f"{name} on page {at}" for at, name in captions)
    lines.append(f"{len(pages)} pages. {listed or 'No captions found.'}")
    return lines + [f"  - {f}" for f in faults], bool(faults)


def main(arguments=None):
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    what = ask.add_subparsers(dest="what", required=True)
    page = what.add_parser("page", help="how wide a figure may be in a Word manuscript")
    page.add_argument("manuscript")
    colours = what.add_parser("colours", help="contrast and colour blindness")
    colours.add_argument("list", help='for example "#0072B2,#D55E00"')
    colours.add_argument("--background", default="#ffffff")
    files = what.add_parser("files", help="figure files or folders with them")
    files.add_argument("paths", nargs="+")
    files.add_argument("--width", type=float, help="width of the column in inches")
    document = what.add_parser("document", help="a finished PDF")
    document.add_argument("pdf")
    given = ask.parse_args(arguments)
    if given.what == "page":
        lines, fault = report_page(given.manuscript)
    elif given.what == "colours":
        lines, fault = compare_colours([c.strip() for c in given.list.split(",")], given.background)
    elif given.what == "files":
        lines, fault = report_files(given.paths, given.width)
    else:
        lines, fault = report_document(given.pdf)
    print("\n".join(lines))
    return int(fault)


if __name__ == "__main__":
    sys.exit(main())
