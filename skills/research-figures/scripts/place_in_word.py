"""Put figure files into a copy of a Word manuscript, each above its caption, at the size they were drawn.

    python place_in_word.py manuscript.docx copy.docx 1=figures/fig1_episode 2=figures/fig2_sample
    python place_in_word.py manuscript.docx copy.docx 1=figures/fig1_episode --alt alt.json

`1=figures/fig1_episode` stands for fig1_episode.png and, if it exists, fig1_episode.svg. Word draws the SVG, and
programs that cannot read it show the PNG. The new picture takes the place of the picture beside the caption that begins
with "Figure 1". A caption without a picture gets one above it. Captions and text stay as they are, and the manuscript is
only read. alt.json maps figure numbers to alternative texts. It needs lxml.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_figures import read_page  # noqa: E402

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
      "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "asvg": "http://schemas.microsoft.com/office/drawing/2016/SVG/main"}
RELATIONS = "http://schemas.openxmlformats.org/package/2006/relationships"
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
SVG_EXTENSION = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"
EMU = 914400  # per inch
NEW_PICTURE = """<w:p xmlns:w="{w}" xmlns:wp="{wp}" xmlns:a="{a}" xmlns:pic="{pic}" xmlns:r="{r}"><w:pPr><w:keepNext/>
<w:spacing w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0"
distL="0" distR="0"><wp:extent cx="0" cy="0"/><wp:docPr id="0" name=""/><wp:cNvGraphicFramePr><a:graphicFrameLocks
noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="{pic}"><pic:pic><pic:nvPicPr><pic:cNvPr id="0"
name=""/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr>
<a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>""".replace("\n", " ")


class PlacingError(RuntimeError):
    """The manuscript does not show clearly where a figure belongs."""


def q(name):
    prefix, tag = name.split(":")
    return f"{{{NS[prefix]}}}{tag}"


def text_of(paragraph):
    return "".join(t.text or "" for t in paragraph.iter(q("w:t"))).strip()


def picture_size(png):
    """Width and height of a PNG in EMU, from its pixels and its resolution."""
    data = png.read_bytes()
    across, down = struct.unpack(">II", data[16:24])
    at = data.find(b"pHYs")
    if at < 0:
        raise PlacingError(f"{png.name} has no resolution, so its printed size is open")
    per_metre = struct.unpack(">I", data[at + 4:at + 8])[0]
    return tuple(round(v / (per_metre * 0.0254) * EMU) for v in (across, down))


def match_pictures(paragraphs):
    """Which picture belongs to which caption, as positions in the list of paragraphs.

    A picture can stand between two captions. It then belongs to the one on the side where most captions of this
    manuscript have their picture, and to the caption below it when the manuscript gives no hint."""
    begins = re.compile(r"(?:Figure|Fig\.?|圖|图)\s*[A-Z]?\d")
    holds = [p.find(".//w:drawing", NS) is not None for p in paragraphs]
    texts = [text_of(p) for p in paragraphs]

    def beside(i, step):
        for j in (i + step, i + 2 * step):
            if not 0 <= j < len(paragraphs) or (texts[j] and not holds[j]):
                return None
            if holds[j]:
                return j

    captions = [i for i, text in enumerate(texts) if begins.match(text)]
    found = {i: i for i in captions if holds[i]}
    sides = {i: {step: beside(i, step) for step in (-1, 1)} for i in captions if i not in found}
    below = sum(s[1] is not None and s[-1] is None for s in sides.values())
    above = sum(s[-1] is not None and s[1] is None for s in sides.values())
    usual = 1 if below > above else -1
    for step in (usual, -usual):
        for i, places in sides.items():
            if i not in found and places[step] is not None and places[step] not in found.values():
                found[i] = places[step]
    return found


def find_place(paragraphs, number):
    """The caption of a figure and the paragraph that holds its picture, or None where there is no picture."""
    begins = re.compile(rf"(?:Figure|Fig\.?|圖|图)\s*{re.escape(number)}(?![\d.]*\d)")
    pictures, captions = match_pictures(paragraphs), []
    for i, paragraph in enumerate(paragraphs):
        if begins.match(text_of(paragraph)):
            style = paragraph.find("w:pPr/w:pStyle", NS)
            named = style is not None and re.search("caption|beschriftung|légende", style.get(q("w:val")), re.I)
            captions.append((paragraph, paragraphs[pictures[i]] if i in pictures else None, bool(named)))
    for wanted in (lambda c: c[1] is not None and c[2], lambda c: c[1] is not None, lambda c: c[2], lambda c: True):
        fitting = [c for c in captions if wanted(c)]
        if len(fitting) == 1:
            return fitting[0][:2]
        if fitting:
            break
    raise PlacingError(f"{len(captions)} paragraphs begin with 'Figure {number}', and none of them is clearly the caption"
                       if captions else f"no paragraph begins with 'Figure {number}'")


def place(source, target, figures, alt=None):
    """Write `target`, a copy of `source` with the pictures. `figures` maps a number to a path without its ending."""
    source, target = Path(source), Path(target)
    if target.exists():
        raise PlacingError(f"{target} exists already: choose a new name")
    with zipfile.ZipFile(source) as z:
        parts = {item: z.read(item) for item in z.infolist()}
    content = {item.filename: data for item, data in parts.items()}
    safe = etree.XMLParser(resolve_entities=False, no_network=True)
    document = etree.fromstring(content["word/document.xml"], safe)
    links = etree.fromstring(content["word/_rels/document.xml.rels"], safe)
    types = etree.fromstring(content["[Content_Types].xml"], safe)
    paragraphs = list(document.iter(q("w:p")))
    serial = max([int(e.get("id", 0)) for e in document.iter(q("wp:docPr"))], default=0)
    replaced, report, files = set(), [], {}
    column = max((s["column"] for s in read_page(source)[0] if s), default=None)

    def link(path):
        name = f"media/figure-{path.stem}{path.suffix}"
        new = f"rIdFigure{len(files) + 1}"
        while any(e.get("Id") == new for e in links):
            new += "x"
        etree.SubElement(links, f"{{{RELATIONS}}}Relationship", Id=new, Type=NS["r"] + "/image", Target=name)
        files[f"word/{name}"] = path.read_bytes()
        if not any(e.get("Extension", "").lower() == path.suffix[1:] for e in types):
            kind = {".png": "image/png", ".svg": "image/svg+xml"}[path.suffix]
            types.insert(0, etree.Element(f"{{{TYPES}}}Default", Extension=path.suffix[1:], ContentType=kind))
        return new

    for number, base in figures.items():
        png, svg = Path(f"{base}.png"), Path(f"{base}.svg")
        width, height = picture_size(png)
        caption, holder = find_place(paragraphs, number)
        if holder is None:
            holder = etree.fromstring(NEW_PICTURE.format(**NS), safe)
            caption.addprevious(holder)
            serial += 1
            for named in (holder.find(".//wp:docPr", NS), holder.find(".//pic:cNvPr", NS)):
                named.set("id", str(serial))
                named.set("name", f"Figure {number}")
        pictures = holder.findall(".//pic:pic", NS)
        if len(pictures) != 1 or len(holder.findall(".//w:drawing", NS)) != 1:
            raise PlacingError(f"Figure {number} has {len(pictures)} pictures in one paragraph: leave one of them first")
        drawing, picture = holder.find(".//w:drawing", NS)[0], pictures[0]
        old = [int(drawing.find("wp:extent", NS).get(k)) / EMU for k in ("cx", "cy")]
        for size in (drawing.find("wp:extent", NS), picture.find("pic:spPr/a:xfrm/a:ext", NS)):
            size.set("cx", str(width))
            size.set("cy", str(height))
        for cut in picture.findall("pic:blipFill/a:srcRect", NS):
            cut.getparent().remove(cut)
        blip = picture.find("pic:blipFill/a:blip", NS)
        replaced |= {e.get(q("r:embed")) for e in blip.iter() if e.get(q("r:embed"))}
        blip.clear()
        blip.set(q("r:embed"), link(png))
        if svg.exists():
            extension = etree.SubElement(etree.SubElement(blip, q("a:extLst")), q("a:ext"), uri=SVG_EXTENSION)
            etree.SubElement(extension, q("asvg:svgBlip"), nsmap={"asvg": NS["asvg"]}).set(q("r:embed"), link(svg))
        if alt and number in alt:
            drawing.find("wp:docPr", NS).set("descr", alt[number])
        notes = []
        properties = holder.find("w:pPr", NS)
        if properties is None:
            properties = etree.Element(q("w:pPr"))
            holder.insert(0, properties)
        if holder is not caption and properties.find("w:keepNext", NS) is None and holder.getnext() is caption:
            keep, style = etree.Element(q("w:keepNext")), properties.find("w:pStyle", NS)
            properties.insert(0 if style is None else 1, keep)
        spacing = properties.find("w:spacing", NS)
        if spacing is not None and spacing.get(q("w:lineRule")) == "exact":
            notes.append("its paragraph has an exact line height, which cuts pictures off")
        if column and width / EMU > column + 0.02:
            notes.append(f"wider than the column of {column:.2f} in")
        if not svg.exists():
            notes.append("PNG only")
        report.append(f"Figure {number}: {width / EMU:.2f} x {height / EMU:.2f} in" + (
            f", before {old[0]:.2f} x {old[1]:.2f}" if old[0] else ", new picture") + "".join(f"\n  - {n}" for n in notes))

    used = {e.get(q("r:embed")) for e in document.iter() if e.get(q("r:embed"))}
    gone = set()
    for entry in list(links):
        if entry.get("Id") in replaced - used:
            links.remove(entry)
            gone.add("word/" + entry.get("Target").lstrip("/").removeprefix("word/"))
    kept = {entry.get("Target") for entry in links}
    for name, data in content.items():
        if name.endswith(".rels") and name != "word/_rels/document.xml.rels":
            kept |= {entry.get("Target") for entry in etree.fromstring(data, safe)}
    gone = {name for name in gone if name.removeprefix("word/") not in kept}
    changed = {"word/document.xml": document, "word/_rels/document.xml.rels": links, "[Content_Types].xml": types}
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for item, data in parts.items():
            if item.filename in changed:
                data = etree.tostring(changed[item.filename], xml_declaration=True, encoding="UTF-8", standalone=True)
            if item.filename not in gone and item.filename not in files:
                z.writestr(item, data)
        for name, data in files.items():
            z.writestr(name, data)
    return report


def main(arguments=None):
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("manuscript")
    ask.add_argument("copy")
    ask.add_argument("figures", nargs="+", metavar="NUMBER=PATH")
    ask.add_argument("--alt", help="JSON file with an alternative text for each figure number")
    given = ask.parse_args(arguments)
    figures = dict(f.split("=", 1) for f in given.figures)
    alt = json.loads(Path(given.alt).read_text(encoding="utf-8")) if given.alt else None
    try:
        print("\n".join(place(given.manuscript, given.copy, figures, alt)))
    except PlacingError as problem:
        print(f"nothing was written: {problem}")
        return 1
    print(f"written: {given.copy}. Export it and look at every page with a figure.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
