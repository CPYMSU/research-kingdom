import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from chair_quotes import manuscript_paragraphs, quote_matches


class ChairQuotesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source_sha = "a" * 64

    def test_plain_text_citation_requires_the_version_paragraph_and_literal_quote(self):
        source = self.folder / "draft.md"
        source.write_text("Introduction\n\n需求下降，\n  成本上升。\n\nConclusions", encoding="utf-8-sig")
        paragraphs = manuscript_paragraphs(source)
        citation = {
            "source_sha256": self.source_sha,
            "paragraph": 2,
            "locator": "Introduction, paragraph 1",
            "quote": "需求下降， 成本上升。",
        }
        self.assertEqual(paragraphs, ["Introduction", "需求下降，\n  成本上升。", "Conclusions"])
        self.assertTrue(quote_matches(paragraphs, citation, self.source_sha))
        for changes in (
            {"source_sha256": "b" * 64}, {"paragraph": 1}, {"paragraph": True},
            {"locator": " "}, {"quote": "需求下降, 成本上升。"}, {"quote": "成本上升。 Conclusions"},
        ):
            with self.subTest(changes=changes):
                self.assertFalse(quote_matches(paragraphs, {**citation, **changes}, self.source_sha))
        self.assertFalse(quote_matches(None, citation, self.source_sha))

    def test_docx_preserves_text_runs_and_paragraph_order(self):
        source = self.folder / "paper.docx"
        document = '''<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
            <w:body>
                <w:p><w:r><w:t>Market</w:t><w:tab/><w:t>power</w:t></w:r></w:p>
                <w:p/>
                <w:p><w:r><w:t>Entry</w:t></w:r><w:r><w:t xml:space="preserve"> costs.</w:t></w:r></w:p>
            </w:body>
        </w:document>'''
        with ZipFile(source, "w") as archive:
            archive.writestr("word/document.xml", document)
        self.assertEqual(manuscript_paragraphs(source), ["Market power", "Entry costs."])

    def test_pdf_requires_readable_extracted_text(self):
        source = self.folder / "draft.pdf"
        with patch("chair_quotes.shutil.which", return_value=None):
            self.assertIsNone(manuscript_paragraphs(source))
        with patch("chair_quotes.shutil.which", return_value="pdftotext"), patch(
            "chair_quotes.subprocess.run", side_effect=subprocess.TimeoutExpired("pdftotext", 15),
        ):
            self.assertIsNone(manuscript_paragraphs(source))
        with patch("chair_quotes.shutil.which", return_value="pdftotext"), patch(
            "chair_quotes.subprocess.run", return_value=subprocess.CompletedProcess([], 0, "First.\f\n\nSecond."),
        ):
            self.assertEqual(manuscript_paragraphs(source), ["First.", "Second."])
