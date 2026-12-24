"""Build a Mermaid overview and one diagram per research question, with an optional local render."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import sys
import unicodedata

from claim_support import require
from mind_map import clean, load_map

# A solid arrow is the author's proposed sequence. Undirected lines cannot assert causality.
EDGES = {"then": "-->", "compare": "---", "note": "-.-"}
COLOURS = {
    "topic": ("#15374A", "#15374A", "#FFFFFF"),
    "step": ("#F0F5FA", "#839EB7", "#15374A"),
    "condition": ("#FFF4DD", "#BD8128", "#623D08"),
    "result": ("#DDF3EB", "#338272", "#0D5149"),
    "evidence": ("#E8EEFF", "#6781BE", "#203E7F"),
    "counter": ("#FBE9E4", "#B8624E", "#832D1E"),
}
STOP = re.compile(r"[。！？!?]|[.](?!\d)|(?<!\d)[.]")


def label(value, *, term=False):
    """Validate the authored unit. Never guess sentence boundaries by cutting up a paragraph."""
    text = clean(value)
    require(not any(unicodedata.category(c) in {"Cc", "Zp", "Zl"} for c in value),
            "Remove hard breaks and control characters from the node label")
    require(not re.search(r'[<>\[\]{}|#\x60"\\;；:：•▪●…]|%%|^(?:[-+*]|\d+[.)、])\s', text),
            f"Use a single plain label without markup, lists or line breaks: {text!r}")
    stops = list(STOP.finditer(text))
    if stops:
        require(not term and len(stops) == 1 and stops[0].end() == len(text),
                f"Write one sentence per node or a short term: {text!r}")
    else:
        require(not re.search(r"[,，、。…·•()（）]", text)
                and len(text.split()) <= 6 and len(re.findall(r"[\u3400-\u9fff]", text)) <= 14,
                f"Use a short term or give a complete sentence its final punctuation: {text!r}")
    require(any(c.isalnum() for c in text), "Supply a meaningful label")
    if term:
        # An overview term goes into an unquoted Mermaid shape.
        require(all(c.isalnum() or unicodedata.category(c).startswith("M")
                    or c in " -–‑'’" for c in text),
                f"Use plain words for an overview term: {text!r}")
    return text


def check_keys(obj, needed, allowed, where):
    require(isinstance(obj, dict) and set(needed) <= obj.keys() <= set(allowed),
            f"{where}: expected {', '.join(needed)}. Allowed keys: {', '.join(allowed)}")


def detail(page, row):
    key = row["id"]
    fields = ("term", "question", "nodes", "links")
    check_keys(page, fields, (*fields, "direction", "caption"), key)
    direction = page.get("direction", "TB")
    require(direction in ("TB", "LR"), f"{key}: use TB or LR")
    nodes, links = page["nodes"], page["links"]
    require(isinstance(nodes, dict) and nodes, f"{key}: supply nodes")
    require(isinstance(links, list), f"{key}: supply a list of links")
    # Generate identifiers ourselves. No external keys are interpolated into Mermaid syntax.
    ids = {name: f"p{i}" for i, name in enumerate(nodes)}
    lines = ["flowchart " + direction]
    roles, titles, selected = {}, {}, {}
    for name, pair in nodes.items():
        require(isinstance(name, str) and name.strip() and isinstance(pair, list) and len(pair) == 2,
                f"{key}: each named node needs [role, label]")
        role, value = pair
        require(isinstance(role, str) and role in COLOURS, f"{key}/{name}: unknown role")
        title = label(value)
        roles[name] = role
        titles[ids[name]] = title
        selected.setdefault(role, []).append(ids[name])
        lines.append(f'  {ids[name]}["{title}"]')
    if row["status"] == "conditional" or row.get("assumption"):
        require("condition" in selected, f"{key}: show the condition in a separate node")
    if row["status"] in ("unresolved", "contradicted"):
        require("counter" in selected, f"{key}: show what remains open or conflicts in a separate node")
    if row.get("challenge"):
        require("condition" in selected or "counter" in selected,
                f"{key}: show the boundary or the counterexample")
    adjacent = {x: set() for x in ids}
    for edge in links:
        require(isinstance(edge, list) and len(edge) == 3 and all(isinstance(x, str) for x in edge),
                f"{key}: use [from, relation, to]")
        a, relation, b = edge
        require(relation in EDGES and a in ids and b in ids and a != b and b not in adjacent[a],
                f"{key}: invalid or repeated link {edge}")
        if relation == "then":
            require("evidence" not in (roles[a], roles[b]),
                    f"{key}: attach observations by note or compare, never a mechanism arrow")
        adjacent[a].add(b)
        adjacent[b].add(a)
        lines.append(f"  {ids[a]} {EDGES[relation]} {ids[b]}")
    seen, todo = set(), [next(iter(ids))]
    while todo:
        here = todo.pop()
        if here not in seen:
            seen.add(here)
            todo.extend(adjacent[here] - seen)
    require(seen == set(ids), f"{key}: unconnected nodes {sorted(set(ids) - seen)}")
    for role, names in selected.items():
        bg, border, fg = COLOURS[role]
        lines.append(f"  classDef rk{role} fill:{bg},stroke:{border},color:{fg},stroke-width:1.5px")
        lines.append(f"  class {','.join(names)} rk{role}")
    return {"term": label(page["term"], term=True), "title": label(page["question"]),
            "code": "\n".join(lines) + "\n", "labels": titles, "roles": list(selected),
            "sources": row["sources"], "status": row["status"],
            "caption": label(page["caption"]) if "caption" in page else ""}


def build(view, plan):
    check_keys(plan, ("branches", "pages"), ("branches", "pages"), "display plan")
    branches, pages = plan["branches"], plan["pages"]
    require(isinstance(branches, list) and len(branches) == len(view["branches"]),
            "Give one display term per original branch in reading order")
    require(isinstance(pages, dict) and set(pages) == set(view["order"]),
            "Give one page per claim ID, including the root")
    root = view["root"]
    summary = detail(pages[root["id"]], root)
    lines = ["mindmap", f'  rk0({summary["term"]})']
    overview = dict(term=summary["term"], title=summary["title"], sources=[view["source"]],
                    labels={"rk0": summary["term"]}, targets={}, roles=[], status=None)
    sheets = [overview]
    for i, (_, rows, _) in enumerate(view["branches"], 1):
        name = label(branches[i - 1], term=True)
        group = f"g{i}"
        lines.append(f"    {group}({name})")
        overview["labels"][group] = name
        overview["targets"][group] = len(sheets)
        for row in rows:
            sheet = detail(pages[row["id"]], row)
            leaf = f"q{len(sheets)}"
            lines.append(f'      {leaf}[{sheet["term"]}]')
            overview["labels"][leaf] = sheet["term"]
            overview["targets"][leaf] = len(sheets)
            sheets.append(sheet)
    overview["code"] = "\n".join(lines) + "\n"
    overview["targets"]["rk0"] = len(sheets)
    sheets.append(summary)
    return sheets


def read_plan(path):
    def unique(pairs):
        record = {}
        for key, value in pairs:
            require(key not in record, f"Repeated key in display plan: {key}")
            record[key] = value
        return record
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def md_text(value):
    text = " ".join(escape(value, quote=False).splitlines())
    return re.sub(r"([\\\[\]*_`~|])", r"\\\1", text)


def markdown(view, sheets):
    parts = []
    for index, sheet in enumerate(sheets):
        title = sheet["title"]
        parts += [f"## {index:02d} · {md_text(title)}", ""]
        if sheet["status"]:
            parts += [view["labels"][sheet["status"]], ""]
        parts += ["\x60\x60\x60mermaid", sheet["code"].rstrip(), "\x60\x60\x60", ""]
        if sheet.get("caption"):
            parts += [md_text(sheet["caption"]), ""]
        for text in sheet["sources"]:
            parts += ["- " + md_text(text)]
        parts.append("")
    return "\n".join(parts)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path, help="New directory in the private workspace")
    parser.add_argument("--bundle", type=Path, help="Trusted local mermaid.min.js for offline rendering")
    parser.add_argument("--channel", help="Local Playwright Chromium channel, for example chrome")
    args = parser.parse_args()
    if args.channel and not args.bundle:
        parser.error("--channel needs a trusted local --bundle")
    try:
        view = load_map(args.record)
        sheets = build(view, read_plan(args.plan))
        folder = args.output
        folder.mkdir(exist_ok=False)
        for index, sheet in enumerate(sheets):
            (folder / f"{index:02d}.mmd").write_text(sheet["code"], encoding="utf-8")
        (folder / "map.md").write_text(markdown(view, sheets), encoding="utf-8")
        print(f"{len(sheets)} Mermaid diagrams in {folder}")
        if args.bundle:
            from mermaid_render import render
            render(view, sheets, folder, args.bundle, COLOURS, args.channel)
    except (ValueError, RuntimeError, OSError, RecursionError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
