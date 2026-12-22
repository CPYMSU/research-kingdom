"""Check named analysis decisions against private text and Word files. Read-only, no network."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import ZipFile, BadZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
SURFACES = {"body", "table", "caption", "drawing", "comment", "header", "footer", "note"}
AUX = re.compile(r"word/(comments|footnotes|endnotes|header\d*|footer\d*)\.xml$")
BASIS = {"author", "reviewer", "correction", "evidence", "internal"}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def labels(a):
    return isinstance(a, list) and all(isinstance(x, str) and x.strip() for x in a)


def normalize(txt):
    txt = unicodedata.normalize("NFKC", txt).casefold().replace("\u00ad", "")
    return re.sub(r"[\s\u2010-\u2015./_\-]+", " ", txt).strip()


def pattern(aliases):
    check(labels(aliases) and aliases, "Need nonempty literal aliases")
    terms = set()
    for alias in aliases:
        word = normalize(alias)
        check(any(c.isalnum() for c in word), "Empty alias after normalization")
        left = r"(?<![a-z0-9])" if word[0].isascii() else ""
        right = r"(?![a-z0-9])" if word[-1].isascii() else ""
        terms.add(left + re.escape(word) + right)
    return re.compile("|".join(sorted(terms, key=len, reverse=True)))


def word_blocks(z, skip):
    def walk(node, scope):
        if node.tag in (W+"del", W+"moveFrom"):
            return
        if node.tag == W+"tbl" and scope == "body":
            scope = "table"
        if node.tag in (W+"txbxContent", W+"drawing", W+"pict"):
            scope = "drawing"
        if node.tag == W+"p":
            style = node.find(W+"pPr/"+W+"pStyle")
            style = style.get(W+"val", "") if style is not None else ""
            if style in skip:
                yield "skipped", style
                return
            if scope == "body" and "caption" in style.lower():
                scope = "caption"
            chars = []
            def gather(el):
                if el.tag in (W+"del", W+"moveFrom", W+"drawing", W+"pict", W+"txbxContent"):
                    return
                if el.tag in (W+"t", M+"t", A+"t"):
                    chars.append(el.text or "")
                if el.tag in (W+"br", W+"tab", W+"cr"):
                    chars.append(" ")
                for child in el:
                    gather(child)
            gather(node)
            yield scope, "".join(chars)
        if scope == "drawing":
            for name in ("descr", "title"):
                if node.get(name):
                    yield scope, node.get(name)
            if node.tag == A+"t":
                yield scope, node.text or ""
        for child in node:
            yield from walk(child, scope)

    check("word/document.xml" in z.namelist(), "Word main part missing")
    for name in z.namelist():
        match = AUX.fullmatch(name)
        if name == "word/document.xml":
            scope = "body"
        elif match:
            section = match[1].rstrip("0123456789")
            scope = {"footnotes":"note", "endnotes":"note", "comments":"comment"}.get(section, section)
        else:
            continue
        for i, (kind, text) in enumerate(walk(ET.fromstring(z.read(name)), scope), 1):
            yield kind, f"{name}#{i}", text


def inspect(path, skip):
    if path.suffix.lower() == ".docx":
        with ZipFile(path) as z:
            remaining = sorted(f for f in z.namelist() if f.startswith(
                ("word/media/", "word/charts/", "word/embeddings/", "word/diagrams/")))
            blocks = list(word_blocks(z, skip))
    else:
        check(path.suffix.lower() in (".txt", ".md", ".tsv"), f"Unsupported file {path.name}")
        check(not skip, "Style exclusions require a Word file")
        remaining = []
        blocks = [("body", f"line {n}", line) for n, line in
                  enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1)]
    skipped = Counter(text for k, _, text in blocks if k == "skipped")
    check(set(skip) == set(skipped), f"Missing excluded style in {path.name}")
    corpus = [(k, loc, normalize(text)) for k, loc, text in blocks if k != "skipped" and text.strip()]
    check(corpus, f"No searchable text in {path.name}")
    return corpus, dict(blocks=len(corpus), excluded_styles=dict(skipped), inspect_manually=remaining)


def run(plan, folder):
    check(isinstance(plan, dict) and set(plan) == {"sources", "outputs", "items"},
          "Use sources, outputs and items")
    files, records, problems, report = {}, {}, [], {}
    used = set()
    for kind in ("sources", "outputs"):
        entries = plan[kind]
        check(isinstance(entries, dict) and entries, f"Need {kind}")
        for label, ref in entries.items():
            check(isinstance(label, str) and label.strip() and label not in files, "Ambiguous file ID")
            check(isinstance(ref, dict) and set(ref) <= {"path", "sha256", "skip_styles"}
                  and isinstance(ref.get("path"), str) and ref["path"].strip(), f"Invalid file {label}")
            path = (folder / ref["path"]).resolve()
            check(path not in used, f"File reused under another ID: {label}")
            used.add(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if kind == "sources" or "sha256" in ref:
                check(ref.get("sha256") == digest, f"{label}: different version of locked input")
            skip = ref.get("skip_styles", [])
            check(labels(skip) and (not skip or kind == "outputs"), f"{label}: invalid style exclusion")
            files[label], records[label] = inspect(path, skip)
            records[label]["sha256"] = digest
    check(isinstance(plan["items"], list) and plan["items"], "No decisions to check")
    for item in plan["items"]:
        check(isinstance(item, dict) and set(item) <= {"id","history","basis","reason","aliases",
              "required","allowed"}, "Invalid decision keys")
        key = item.get("id")
        check(labels([key, item.get("history"), item.get("reason")]) and key not in report,
              "Each decision needs a unique ID, history and reason")
        basis = item.get("basis")
        check(isinstance(basis, str) and basis in BASIS, f"{key}: unsupported decision basis")
        needed, extra = item.get("required", {}), item.get("allowed", {})
        for mapping in (needed, extra):
            check(isinstance(mapping, dict) and set(mapping) <= plan["outputs"].keys(),
                  f"{key}: unknown output")
            for choices in mapping.values():
                check(labels(choices) and choices and (choices == ["*"] or set(choices) <= SURFACES),
                      f"{key}: invalid surface")
        if basis == "internal":
            check(not (needed or extra), f"{key}: internal analysis cannot be assigned to readers")
        else:
            check(needed, f"{key}: name the required destination")
        match = pattern(item.get("aliases")).search
        report[key] = {}
        for label, corpus in files.items():
            hits = [(scope, where) for scope, where, s in corpus if match(s)]
            report[key][label] = hits
            if label in plan["sources"]:
                continue
            found = {k for k, _ in hits}
            required = set(needed.get(label, []))
            allowed = required.union(extra.get(label, []))
            missing = (required - found) if "*" not in required else (set() if found else {"*"})
            unexpected = (found - allowed) if "*" not in allowed else set()
            if missing:
                problems.append(f"{key} / {label}: missing from {sorted(missing)}")
            if unexpected:
                problems.append(f"{key} / {label}: unexpected in {sorted(unexpected)}")
    return dict(files=records, matches=report, problems=problems,
                scope="Named text only. Check meaning, quotations, graphics and rendered files separately.")


def main():
    # Piped Windows consoles may default to a legacy local code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        raw = args.plan.read_bytes()
        report = run(json.loads(raw.decode("utf-8-sig")), args.plan.parent)
        report["plan_sha256"] = hashlib.sha256(raw).hexdigest()
    except (ValueError, OSError, ET.ParseError, BadZipFile, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["problems"]))


if __name__ == "__main__":
    sys.exit(main())
