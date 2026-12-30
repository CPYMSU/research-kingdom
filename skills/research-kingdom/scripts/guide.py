"""Read a Research Kingdom task guide in bounded, resumable parts using only the standard library."""
import argparse
import hashlib
from pathlib import Path
import re
import shlex
import sys

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 5400  # UTF-8 bytes, including line endings, for the selected text


def entry(root=ROOT):
    """Return the entry page. A Skill that carries this folder names it ENTRY.md, because a Skill may hold only one SKILL.md."""
    page = root / "SKILL.md"
    return page if page.is_file() else root / "ENTRY.md"


def routes(root=ROOT):
    source = entry(root).read_text(encoding="utf-8-sig")
    rows = {}
    for match in re.finditer(r"^- `([a-z-]+)` (.+)$", source, re.M):
        name, task = match.groups()
        if name in rows:
            raise ValueError(f"Duplicate route {name}")
        rows[name] = (task, re.findall(r"\]\(([^)]+)\)", task))
    return rows


def guide_path(name, root=ROOT):
    directory = (root / "references").resolve()
    path = (directory / name.removeprefix("references/")).resolve()
    if not path.is_relative_to(directory) or path.suffix != ".md" or not path.is_file():
        raise ValueError("Choose an existing Markdown file under references/")
    return path


def headings(lines):
    fence = ""
    for i, line in enumerate(lines):
        code = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if code:
            mark, rest = code.groups()
            if not fence:
                fence = mark
            elif mark.startswith(fence) and not rest.strip():
                fence = ""
        if not fence:
            found = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*$", line)
            if found:
                yield i, len(found[1]), found[2]


def section(lines, title):
    if title is None:
        return lines
    hs = list(headings(lines))
    matches = [(i, level) for i, level, h in hs if h.casefold() == title.casefold()]
    if len(matches) != 1:
        raise ValueError("Heading unknown or ambiguous. Use 'outline' or read the complete guide.")
    start, level = matches[0]
    end = next((i for i, depth, _ in hs if i > start and depth <= level), len(lines))
    return lines[start:end]


def parts(lines, limit=LIMIT):
    """Cut at line boundaries where possible. Never discard a character or split a code point."""
    chunk, size = [], 0
    for line in lines:
        width = len(line.encode())
        if chunk and width <= limit < size + width:
            yield "".join(chunk)
            chunk, size = [], 0
        if width <= limit:
            chunk.append(line)
            size += width
            continue
        for char in line:
            width = len(char.encode())
            if size + width > limit:
                yield "".join(chunk)
                chunk, size = [], 0
            chunk.append(char)
            size += width
    if chunk:
        yield "".join(chunk)


def read_part(name, mode, title=None, part=1, sha=None, root=ROOT):
    raw = guide_path(name, root).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if sha and digest != sha:
        raise ValueError("Guide changed. Restart at part 1.")
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    if mode == "outline":
        lines = [f"{i+1}  {h}\n" for i, _, h in headings(lines)]
    else:
        lines = section(lines, title)
    pages = list(parts(lines))
    if not 1 <= part <= len(pages):
        raise ValueError(f"Part must be in 1..{len(pages)}")
    header = f"{name} | {part}/{len(pages)} | SHA-256 {digest}"
    end = "END of selected text"
    if part < len(pages):
        cmd = ["python", "scripts/guide.py", mode, name, "--part", str(part + 1), "--sha", digest]
        if title:
            cmd += ["--section", title]
        end = "NEXT " + shlex.join(cmd)
    return f"{header}\n{pages[part-1]}\n{end}"


def main():
    # Piped Windows consoles may default to a legacy local code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    task = modes.add_parser("route")
    task.add_argument("name", choices=routes())
    for mode in ["outline", "read"]:
        reader = modes.add_parser(mode)
        reader.add_argument("name")
        reader.add_argument("--part", type=int, default=1)
        reader.add_argument("--sha")
        if mode == "read":
            reader.add_argument("--section")
    args = parser.parse_args()
    try:
        if args.mode == "route":
            summary, paths = routes()[args.name]
            print(summary)
            for link in paths:
                name = link.split("#")[0]
                if name.startswith("references/"):
                    path = guide_path(name)
                    print(f"{path.stat().st_size:6d} bytes  {link}")
            return
        print(read_part(args.name, args.mode, getattr(args, "section", None), args.part, args.sha))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
