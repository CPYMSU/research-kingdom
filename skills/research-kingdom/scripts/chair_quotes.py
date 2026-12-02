"""Locate verbatim evidence by paragraph in a locked manuscript."""

import re
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WORD_BREAKS = {WORD + name for name in ("tab", "br", "cr")}


def _docx_paragraphs(path: Path) -> list[str]:
    with ZipFile(path) as archive:
        document = ElementTree.fromstring(archive.read("word/document.xml"))
    body = document.find(WORD + "body")
    if body is None:
        return []
    paragraphs = []
    for paragraph in body.iter(WORD + "p"):
        parts = []
        for node in paragraph.iter():
            if node.tag == WORD + "t":
                parts.append(node.text or "")
            elif node.tag in WORD_BREAKS:
                parts.append(" ")
        paragraphs.append("".join(parts))
    return paragraphs


def manuscript_paragraphs(path: Path) -> list[str] | None:
    """Return nonempty paragraphs in source order, or None if text is unavailable."""
    path = Path(path)
    try:
        suffix = path.suffix.lower()
        if suffix == ".docx":
            paragraphs = _docx_paragraphs(path)
        else:
            if suffix in (".txt", ".md", ".rst", ".tex"):
                text = path.read_text(encoding="utf-8-sig")
            elif suffix == ".pdf":
                extractor = shutil.which("pdftotext")
                if extractor is None:
                    return None
                process = subprocess.run(
                    [extractor, "-enc", "UTF-8", str(path.resolve()), "-"],
                    capture_output=True, check=True, encoding="utf-8-sig", timeout=15,
                )
                text = process.stdout
            else:
                return None
            paragraphs = re.split(r"\n[^\S\n]*\n|\f", text)
        return [paragraph.strip() for paragraph in paragraphs if paragraph.strip()] or None
    except (OSError, UnicodeError, BadZipFile, KeyError, ElementTree.ParseError, subprocess.SubprocessError):
        return None


def quote_matches(paragraphs: list[str] | None, citation: dict, source_sha256: str) -> bool:
    """Check a one-based paragraph citation, ignoring only whitespace layout."""
    if paragraphs is None or not isinstance(citation, dict) or not source_sha256:
        return False
    if citation.get("source_sha256") != source_sha256:
        return False
    number = citation.get("paragraph")
    locator = citation.get("locator")
    quote = citation.get("quote")
    if (
        type(number) is not int or not 1 <= number <= len(paragraphs)
        or not isinstance(locator, str) or not locator.strip()
        or not isinstance(quote, str) or not quote.strip()
    ):
        return False
    return " ".join(quote.split()) in " ".join(paragraphs[number - 1].split())
