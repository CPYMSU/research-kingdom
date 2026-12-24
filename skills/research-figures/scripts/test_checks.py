"""Tests for the checks around the drawing and for placing figures in a copy of a Word file. All files are invented here."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_figures as check

try:
    import pymupdf
except ImportError:
    pymupdf = None
try:
    from lxml import etree
    import place_in_word as word
except ImportError:
    word = None

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
LETTER = '<w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:left="1440" w:right="1440" w:top="1440" w:bottom="1440"/>'


def png(across=60, down=30, dpi=600.0):
    """The smallest file that is a real picture, with or without a resolution."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    size = b"" if dpi is None else chunk(b"pHYs", struct.pack(">IIB", *[round(dpi / 0.0254)] * 2, 1))
    rows = b"".join(b"\0" + b"\x99" * across for _ in range(down))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", across, down, 8, 0, 0, 0, 0)) + size \
        + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def svg(text=False):
    inside = "<text>a</text>" if text else '<path d="M0 0L9 9"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="7.2pt" height="3.6pt">{inside}</svg>'


def paragraph(text="", style="", indent="", picture=None):
    """A paragraph of a Word file. `picture` names the relationship of the picture that it holds."""
    head = (f'<w:pStyle w:val="{style}"/>' if style else "") + indent
    drawing = "" if picture is None else (
        '<w:r><w:drawing><wp:inline><wp:extent cx="914400" cy="914400"/><wp:docPr id="7" name="old"/><a:graphic>'
        f'<a:graphicData><pic:pic><pic:blipFill><a:blip r:embed="{picture}"/><a:srcRect l="9"/></pic:blipFill><pic:spPr>'
        '<a:xfrm><a:ext cx="914400" cy="914400"/></a:xfrm></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline>'
        '</w:drawing></w:r>')
    return f"<w:p><w:pPr>{head}</w:pPr>{drawing}<w:r><w:t>{text}</w:t></w:r></w:p>"


def docx(path, *paragraphs, page=LETTER, styles="", pictures=("rId1",)):
    drawing = "http://schemas.openxmlformats.org/drawingml/2006/"
    links = "".join(f'<Relationship Id="{p}" Type="{REL}/image" Target="media/{p}.png"/>' for p in pictures)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="xml" ContentType="application/xml"/></Types>')
        z.writestr("word/document.xml", f'<w:document xmlns:w="{W}" xmlns:wp="{drawing}wordprocessingDrawing" '
                   f'xmlns:a="{drawing}main" xmlns:pic="{drawing}picture" xmlns:r="{REL}"><w:body>{"".join(paragraphs)}'
                   f"<w:sectPr>{page}</w:sectPr></w:body></w:document>")
        z.writestr("word/styles.xml", f'<w:styles xmlns:w="{W}">{styles}</w:styles>')
        z.writestr("word/_rels/document.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                   f'relationships">{links}</Relationships>')
        for p in pictures:
            z.writestr(f"word/media/{p}.png", p.encode())
    return path


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.at = Path(folder.name)

    def run_check(self, *arguments):
        shown = io.StringIO()
        with redirect_stdout(shown):
            code = check.main([str(a) for a in arguments])
        return code, shown.getvalue()


class Colours(Folder):
    def test_the_three_main_colours_stay_apart(self):
        code, shown = self.run_check("colours", "#0072B2,#D55E00,#009E73")
        self.assertEqual((code, shown.count("  apart")), (0, 3))

    def test_pairs_that_readers_confuse(self):
        for pair in ("#d62728,#2ca02c", "#1f77b4,#9467bd", "#ff7f0e,#2ca02c"):
            with self.subTest(pair=pair):
                code, shown = self.run_check("colours", pair)
                self.assertEqual(code, 1)
                self.assertRegex(shown, "too close for (red|green)-blind")

    def test_contrast_depends_on_the_background(self):
        self.assertIn("areas with a label only", self.run_check("colours", "#56B4E9")[1])
        self.assertIn("text, lines and areas", self.run_check("colours", "#56B4E9", "--background", "#161616")[1])
        self.assertAlmostEqual(check.contrast("#000000", "#ffffff"), 21)

    def test_a_colour_that_is_not_a_colour(self):
        with self.assertRaises(SystemExit):
            check.main(["colours", "red,#D55E00"])


class Page(Folder):
    def test_the_width_of_the_text(self):
        code, shown = self.run_check("page", docx(self.at / "a.docx", paragraph("Some text.")))
        self.assertEqual(code, 0)
        self.assertIn("draw figures 6.50 in wide", shown)

    def test_text_that_is_indented_by_its_style(self):
        styles = ('<w:style w:type="paragraph" w:default="1" w:styleId="N"/>'
                  '<w:style w:type="paragraph" w:styleId="Body"><w:pPr><w:ind w:left="2608"/></w:pPr></w:style>'
                  '<w:style w:type="paragraph" w:styleId="Text"><w:basedOn w:val="Body"/></w:style>')
        path = docx(self.at / "a.docx", paragraph("A title."), paragraph("A long text. " * 9, "Text"), styles=styles)
        code, shown = self.run_check("page", path)
        self.assertEqual(code, 0)
        self.assertIn("draw figures 4.69 in wide, or up to 6.50 in", shown)

    def test_two_columns(self):
        path = docx(self.at / "a.docx", paragraph("Some text."), page=LETTER + '<w:cols w:num="2" w:space="360"/>')
        self.assertIn("draw figures 3.12 in wide, or 6.50 in across both columns", self.run_check("page", path)[1])

    def test_a_file_without_a_page_size(self):
        code, shown = self.run_check("page", docx(self.at / "a.docx", paragraph("Some text."), page=""))
        self.assertEqual(code, 1)
        self.assertIn("sets no page size", shown)


class Files(Folder):
    def test_good_files_pass(self):
        (self.at / "a.png").write_bytes(png())
        (self.at / "a.svg").write_text(svg())
        code, shown = self.run_check("files", self.at, "--width", "6.5")
        self.assertEqual(code, 0, shown)
        self.assertIn("a.png: 0.10 x 0.05 in, 600 dpi", shown)
        self.assertIn("a.svg: 0.10 x 0.05 in", shown)

    def test_what_an_editor_would_object_to(self):
        for name, data, expected in (("soft.png", png(dpi=150), "less than 300 dpi"),
                                     ("open.png", png(dpi=None), "no resolution"),
                                     ("live.svg", svg(text=True).encode(), "live text"),
                                     ("wide.png", png(across=900, dpi=300), "1.00 in wider than the column")):
            with self.subTest(name=name):
                (self.at / name).write_bytes(data)
                code, shown = self.run_check("files", self.at / name, "--width", "2")
                self.assertEqual(code, 1)
                self.assertIn(expected, shown)

    def test_an_empty_folder_is_a_fault(self):
        self.assertEqual(self.run_check("files", self.at), (1, "no figure files found\n"))

    @unittest.skipUnless(pymupdf, "needs PyMuPDF")
    def test_small_type_in_a_pdf(self):
        for size, expected in ((7, 0), (4, 1)):
            document = pymupdf.open()
            document.new_page(width=300, height=150).insert_text((20, 40), "Price of flour", fontsize=size)
            document.save(self.at / f"{size}.pdf")
            self.assertEqual(self.run_check("files", self.at / f"{size}.pdf")[0], expected)


@unittest.skipUnless(pymupdf, "needs PyMuPDF")
class Document(Folder):
    WORDS = "the towns beyond our pass lost cheap flour when one landslide closed their only road to market".split()

    def paper(self, hole=False, dpi=300, width=468):
        """Three pages of text. The figure stands on the second page, and a hole can open at the foot of the first one."""
        document = pymupdf.open()
        for number in range(3):
            page = document.new_page(width=612, height=792)
            for k in range(3 if number == 1 else 0, 3 if hole and number == 0 else 7):
                turn = (5 * number + k) % len(self.WORDS)  # another text in every block, as on real pages
                text = " ".join((self.WORDS[turn:] + self.WORDS[:turn]) * 5)
                page.insert_textbox((72, 72 + 90 * k, 540, 160 + 90 * k), text, fontsize=10)
            if number == 1:
                page.insert_image((72, 72, 72 + width, 300), stream=png(round(width / 72 * dpi), 950), keep_proportion=False)
                page.insert_text((72, 325), "Figure 1. Flour became dearer.", fontsize=10)
        document.save(self.at / "paper.pdf")
        return self.run_check("document", self.at / "paper.pdf")

    def test_a_good_document_passes(self):
        code, shown = self.paper()
        self.assertEqual(code, 0, shown)
        self.assertIn("3 pages. Figure 1 on page 2", shown)

    def test_a_hole_before_a_figure(self):
        code, shown = self.paper(hole=True)
        self.assertEqual(code, 1)
        self.assertRegex(shown, r"page 1: [45]\.\d in empty at the foot, before Figure 1")

    def test_a_soft_picture_and_a_wide_one(self):
        self.assertIn("page 2: a picture with 150 dpi", self.paper(dpi=150)[1])
        self.assertIn("page 2: a picture wider than the text", self.paper(width=500)[1])


@unittest.skipUnless(word, "needs lxml")
class Placing(Folder):
    def setUp(self):
        super().setUp()
        for name in ("one", "two"):
            (self.at / f"{name}.png").write_bytes(png(600, 300))
        (self.at / "one.svg").write_text(svg())

    def place(self, *paragraphs, pictures=("rId1",), figures=None, alt=None):
        """Place the figures and return, for each paragraph of the copy, its text and the file that it shows."""
        source, target = docx(self.at / "in.docx", *paragraphs, pictures=pictures), self.at / "out.docx"
        before = hashlib.sha256(source.read_bytes()).hexdigest()
        self.report = "\n".join(word.place(source, target, figures or {"1": self.at / "one"}, alt))
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), before)
        with zipfile.ZipFile(source) as old, zipfile.ZipFile(target) as new:
            self.assertIsNone(new.testzip())
            self.assertEqual(old.read("word/styles.xml"), new.read("word/styles.xml"))
            self.names = new.namelist()
            self.document = etree.fromstring(new.read("word/document.xml"))
            links = {e.get("Id"): e.get("Target") for e in etree.fromstring(new.read("word/_rels/document.xml.rels"))}
        shown = []
        for p in self.document.iter(word.q("w:p")):
            blip = p.find(".//a:blip", word.NS)
            shown.append((word.text_of(p), None if blip is None else links[blip.get(word.q("r:embed"))]))
        return shown

    def test_a_picture_is_replaced_at_the_size_it_was_drawn(self):
        shown = self.place(paragraph("Text."), paragraph(picture="rId1"), paragraph("Figure 1. Flour.", "Caption"),
                           alt={"1": "Two lines."})
        self.assertEqual(shown, [("Text.", None), ("", "media/figure-one.png"), ("Figure 1. Flour.", None)])
        extent = self.document.find(".//wp:extent", word.NS)
        self.assertAlmostEqual(int(extent.get("cx")) / word.EMU, 1.0, places=4)
        self.assertAlmostEqual(int(extent.get("cy")) / word.EMU, 0.5, places=4)
        self.assertIsNone(self.document.find(".//a:srcRect", word.NS))
        self.assertIsNotNone(self.document.find(".//asvg:svgBlip", word.NS))
        self.assertIsNotNone(self.document.find(".//w:keepNext", word.NS))
        self.assertEqual(self.document.find(".//wp:docPr", word.NS).get("descr"), "Two lines.")
        self.assertIn("word/media/figure-one.svg", self.names)
        self.assertNotIn("word/media/rId1.png", self.names)

    def test_a_caption_without_a_picture_gets_one(self):
        shown = self.place(paragraph("Text."), paragraph("Figure 1. Flour.", "Caption"), pictures=())
        self.assertEqual(shown[1], ("", "media/figure-one.png"))
        self.assertIn("new picture", self.report)

    def test_the_picture_of_the_next_figure_is_left_alone(self):
        shown = self.place(paragraph("Text."), paragraph("Figure 1. Flour.", "Caption"), paragraph(picture="rId1"),
                           paragraph("Figure 2. Salt.", "Caption"))
        self.assertEqual([file for _, file in shown], [None, "media/figure-one.png", None, "media/rId1.png", None])

    def test_captions_above_their_pictures(self):
        body = [paragraph("Text."), paragraph("Figure 1. Flour.", "Caption"), paragraph(picture="rId1"),
                paragraph("Figure 2. Salt.", "Caption"), paragraph(picture="rId2"), paragraph("More text.")]
        shown = self.place(*body, pictures=("rId1", "rId2"), figures={"2": self.at / "two"})
        self.assertEqual([file for _, file in shown], [None, None, "media/rId1.png", None, "media/figure-two.png", None])
        self.assertIn("PNG only", self.report)

    def test_a_sentence_that_begins_like_a_caption(self):
        shown = self.place(paragraph("Figure 1 shows the price."), paragraph(picture="rId1"), paragraph("Figure 1. Flour."))
        self.assertEqual(shown[1][1], "media/figure-one.png")

    def test_nothing_is_written_when_the_place_is_unclear(self):
        twice = paragraph("Figure 1. A."), paragraph("Text."), paragraph("Figure 1. B.")
        for body, message in (((paragraph("Text."),), "no paragraph begins"), (twice, "none of them is clearly")):
            with self.subTest(message=message), self.assertRaisesRegex(word.PlacingError, message):
                self.place(*body, pictures=())
            self.assertFalse((self.at / "out.docx").exists())

    def test_an_existing_file_is_never_overwritten(self):
        (self.at / "out.docx").write_text("mine")
        with self.assertRaisesRegex(word.PlacingError, "exists already"):
            self.place(paragraph(picture="rId1"), paragraph("Figure 1. Flour."))
        self.assertEqual((self.at / "out.docx").read_text(), "mine")


class Explainer(unittest.TestCase):
    PAGE = (Path(__file__).resolve().parents[1] / "assets" / "explainer.html").read_text(encoding="utf-8")
    BROWSER = """
const vm = require("vm"), made = {}, script = require("fs").readFileSync(0, "utf8");
const element = id => made[id] ??= {innerHTML: "", textContent: "", on: {}, dataset: {demand: id}, setAttribute() {},
  addEventListener(name, run) { this.on[name] = run; }};
const page = {document: {getElementById: element, querySelectorAll: () => ["steep", "flat"].map(element)}, Math, console,
  matchMedia: () => ({matches: true}), performance: {now: () => 0}, requestAnimationFrame() {}, cancelAnimationFrame() {}};
vm.createContext(page);
vm.runInContext(script + "\\nthis.market = market;", page);
const out = [];
for (const demand of ["steep", "flat"]) for (const lost of [5, 40, 50]) {
  element(demand).on.click();
  element("lost").on.input({target: {value: String(lost)}});
  out.push({demand, lost, ...page.market(lost / 100, demand), drawing: element("market").innerHTML,
            means: element("means").textContent, spending_text: element("spending").textContent});
}
process.stdout.write(JSON.stringify(out));
"""

    def test_the_page_needs_no_connection(self):
        links = re.findall(r"(?:https?:)?//[\w.-]+\.\w+", re.sub(r"http://www\.w3\.org/\S+", "", self.PAGE))
        self.assertEqual(links, [])
        self.assertNotRegex(self.PAGE, r"<(?:script|link|img)[^>]*(?:src|href)=")
        for needed in ("prefers-reduced-motion", "prefers-color-scheme", 'name="viewport"', "<title>"):
            self.assertIn(needed, self.PAGE)

    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_every_state_shows_the_equilibrium(self):
        script = re.search(r"<script>(.*?)</script>", self.PAGE, re.S)[1]
        ran = subprocess.run([shutil.which("node"), "-e", self.BROWSER], input=script, capture_output=True, text=True,
                             encoding="utf-8", timeout=60)
        self.assertEqual(ran.returncode, 0, ran.stderr)
        states = json.loads(ran.stdout)
        self.assertEqual(len(states), 6)
        for s in states:
            with self.subTest(demand=s["demand"], lost=s["lost"]):
                self.assertAlmostEqual((1 - s["lost"] / 100) * s["price"] ** 0.9, s["quantity"], places=9)
                self.assertNotRegex(s["drawing"], "NaN|undefined|Infinity")
                self.assertEqual(s["spending"] > 1, s["demand"] == "steep")
                self.assertTrue(s["spending_text"].startswith("+" if s["demand"] == "steep" else "\u2212"))
                self.assertIn("more" if s["demand"] == "steep" else "less", s["means"].rsplit(".", 2)[1])


if __name__ == "__main__":
    unittest.main()
