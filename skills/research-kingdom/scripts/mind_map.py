"""Render an annotated claim_support record as an offline reading map and optional FreeMind file."""
import argparse
from html import escape
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from claim_support import evaluate, named, require

STYLE = Path(__file__).resolve().parents[1] / "assets" / "mind-map" / "map.css"
LANGS = ("en", "zh-Hant", "zh-Hans", "ru")
KINDS = ("mechanism", "observation", "comparison", "scenario", "inference", "proof", "interpretation")
PARTS = ("comparison", "change", "response")
LABELS = {
    "map": ("Research question", "研究問題", "研究问题", "Вопрос исследования"),
    "reply": ("What follows", "綜合判斷", "综合判断", "Вывод"),
    "guide": ("Select a finding to read the reasoning and sources.",
              "點選各項發現，查看推論與出處。", "点选各项发现，查看推论与出处。",
              "Выберите вывод, чтобы увидеть обоснование и источники."),
    "bridge": ("Why this matters", "推論的下一步", "推论的下一步", "Следующий вопрос"),
    "back": ("Back to the map", "回到總圖", "回到总图", "К карте"),
    "supported": ("Supported", "有依據", "有依据", "Подтверждено"),
    "conditional": ("Conditional", "有條件成立", "有条件成立", "При условии"),
    "unresolved": ("Open question", "尚待判別", "尚待判别", "Открытый вопрос"),
    "contradicted": ("Contradicted", "與證據相反", "与证据相反", "Опровергнуто"),
    "mechanism": ("Mechanism", "機制", "机制", "Механизм"),
    "observation": ("Observation", "觀察", "观察", "Наблюдение"),
    "scenario": ("Scenario", "情境推演", "情景推演", "Сценарий"),
    "inference": ("Inference", "推論", "推论", "Следствие"),
    "proof": ("Proof", "證明", "证明", "Доказательство"),
    "interpretation": ("Interpretation", "解讀", "解读", "Интерпретация"),
    "comparison": ("Comparison", "對照分析", "对照分析", "Сопоставление"),
    "baseline": ("Comparison", "比較基準", "比较基准", "База сравнения"),
    "change": ("What changes", "條件變化", "条件变化", "Что меняется"),
    "response": ("Response", "如何反應", "如何反应", "Реакция"),
    "reason": ("Reasoning", "推理依據", "推理依据", "Обоснование"),
    "challenge": ("What could change the answer?", "什麼會改變判斷？", "什么会改变判断？",
                  "Что может изменить вывод?"),
    "assumption": ("Condition", "成立條件", "成立条件", "Условие"),
    "evidence": ("Sources", "出處", "出处", "Источники"),
    "requires": ("Depends on", "所需前提", "所需前提", "Предпосылки"),
    "and": (" and ", " 與 ", " 与 ", " и "),
    "or": (" or ", " 或 ", " 或 ", " или "),
}


def clean(value):
    """Keep labels usable as plain text in both XML and HTML."""
    require(named(value), "Expected a non-empty label")
    require(all(c in "\n\r\t" or ord(c) >= 32 and c not in "\ufffe\uffff" for c in value),
            "Invalid control character in a label")
    value.encode("utf-8")
    return value.strip()


def prepare(data):
    result = evaluate(data)
    spec = data.get("mind_map")
    require(isinstance(spec, dict), "Add mind_map with source, language and branches")
    lang = spec.get("language", "en")
    require(lang in LANGS, f"Unknown language. Choose from {LANGS}")
    labels = {k: row[LANGS.index(lang)] for k, row in LABELS.items()}
    source = clean(spec.get("source"))
    lead = clean(spec["lead"]) if "lead" in spec else ""
    groups = spec.get("branches")
    require(isinstance(groups, list) and groups, "Supply at least one branch")
    root = result["root"]
    nodes = result["claims"]
    for item in data["claims"]:
        key = item["id"]
        row = nodes[key]
        kind = item.get("kind")
        require(kind in KINDS, f"{key}: choose kind from {KINDS}")
        row["kind"] = kind
        if key == root or "question" in item:
            row["question"] = clean(item.get("question"))
        if kind == "mechanism" or "mechanism" in item:
            mech = item.get("mechanism")
            require(isinstance(mech, dict) and set(mech) == set(PARTS)
                    and all(named(mech[k]) for k in PARTS),
                    f"{key}: mechanism needs comparison, change and response")
            require(named(row.get("challenge")), f"{key}: give a boundary or competing account")
            row["mechanism"] = {k: clean(mech[k]) for k in PARTS}
        for k in ("reason", "text", "challenge", "assumption"):
            if k in row:
                row[k] = clean(row[k])
        row["sources"] = [clean(e["family"]) + " · " + clean(e["locator"]) for e in row["evidence"]]
    # Grouping is for the reader. Only requires determines the strength and logic of a claim.
    order = {root: "00"}
    branches = []
    for group in groups:
        require(isinstance(group, dict), "Each branch needs a title and claim IDs")
        title = clean(group.get("title"))
        ids = group.get("claims")
        require(isinstance(ids, list) and ids, f"{title}: empty branch")
        for key in ids:
            require(named(key) and key in nodes, f"{title}: unknown claim {key}")
            require(key not in order, f"{key}: repeated or root claim in branch")
            order[key] = f"{len(order):02d}"
        bridge = None
        if "bridge" in group:
            edge = group["bridge"]
            require(isinstance(edge, dict) and named(edge.get("to")) and edge["to"] in nodes
                    and edge["to"] not in ids and named(edge.get("reason")),
                    f"{title}: bridge needs a claim in another branch or the root and a reason")
            bridge = (edge["to"], clean(edge["reason"]))
        branches.append((title, [nodes[k] for k in ids], bridge))
    require(set(order) == set(nodes), f"Claims missing from map: {sorted(nodes.keys() - order.keys())}")
    return dict(lang=lang, labels=labels, source=source, lead=lead, root=nodes[root], branches=branches, order=order)


def info(row, view):
    """Exact fields shared by the interactive view and the editable copy."""
    labels = view["labels"]
    for k, v in row.get("mechanism", {}).items():
        yield labels["baseline" if k == "comparison" else k], v
    for k in ("reason", "assumption", "challenge"):
        if k in row:
            yield labels[k], row[k]
    if row["sources"]:
        yield labels["evidence"], " • ".join(row["sources"])


def dependencies(row, view, link):
    labels = view["labels"]
    choices = []
    for route in row["routes"]:
        numbers = [link(view["order"][k]) for k in route["all_of"]]
        if len(numbers) > 2 and view["lang"].startswith("zh"):
            group = "、".join(numbers[:-1]) + labels["and"] + numbers[-1]
        else:
            group = labels["and"].join(numbers)
        choices.append("(" + group + ")" if len(numbers) > 1 and len(row["routes"]) > 1 else group)
    return labels["or"].join(choices)


def bridge_name(view, target):
    if target == "00":
        return "↑ " + view["labels"]["reply"]
    return f'{view["labels"]["bridge"]} → {target}'


def render_mm(view):
    """Use the FreeMind 1.0 tree format. Locators are plain text, never executable links."""
    def add(parent, text, **attrs):
        # Some readers interpret an HTML prefix as rich text even in a TEXT attribute.
        if text.lstrip().lower().startswith("<html"):
            text = "· " + text
        return ET.SubElement(parent, "node", TEXT=text, **attrs)

    def populate(parent, row):
        number = view["order"][row["id"]]
        title = row.get("question", row["text"]) if row is not root else row["text"]
        name = " · ".join([number, title, labels[row["kind"]], labels[row["status"]]])
        node = add(parent, name, ID="ID_" + number, FOLDED="true")
        if title != row["text"]:
            add(node, row["text"])
        for title, content in info(row, view):
            add(add(node, title), content)
        if row["routes"]:
            add(add(node, labels["requires"]), dependencies(row, view, str))

    root, labels = view["root"], view["labels"]
    tree = ET.Element("map", version="1.0.1")
    centre = add(tree, root["question"])
    add(centre, view["source"])
    if view["lead"]:
        add(centre, view["lead"])
    for i, (title, rows, bridge) in enumerate(view["branches"]):
        side = "left" if i % 2 else "right"
        parent = add(centre, title, POSITION=side)
        for row in rows:
            populate(parent, row)
        if bridge:
            destination, reason = bridge
            target = view["order"][destination]
            add(parent, f'{bridge_name(view, target)} · {reason}', LINK="#ID_" + target)
    populate(add(centre, labels["reply"]), root)
    ET.indent(tree)
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True)


def render_html(view):
    labels, root = view["labels"], view["root"]
    style = STYLE.read_text(encoding="utf-8")
    esc = escape

    states = {row["status"] for _, rows, _ in view["branches"] for row in rows}

    def badge(row, overview=False):
        kind = f'<span class="kind">{labels[row["kind"]]}</span>'
        if overview and len(states) == 1 and row["status"] in ("supported", "conditional"):
            return kind
        return kind + f' <span class="state {row["status"]}">{labels[row["status"]]}</span>'

    def reasoning(row):
        html = ['<dl>']
        for title, content in info(row, view):
            html.append(f'<div><dt>{title}</dt><dd>{esc(content)}</dd></div>')
        if row["routes"]:
            text = dependencies(row, view, lambda n: f'<a href="#n{n}">{n}</a>')
            html.append(f'<div><dt>{labels["requires"]}</dt><dd>{text}</dd></div>')
        return "".join(html) + "</dl>"

    def detail(row):
        number = view["order"][row["id"]]
        question = esc(row.get("question", ""))
        return (f'<article id="n{number}" tabindex="-1"><div class="number">{number}</div>'
                f'<div class="node"><div>{badge(row)}</div>'
                f'<h3>{question}</h3><p class="outcome">{esc(row["text"])}</p>'
                f'{reasoning(row)}</div></article>')

    def leaf(row):
        number = view["order"][row["id"]]
        question = esc(row.get("question", ""))
        return (f'<a class="leaf" href="#n{number}"><span class="tag"><b>{number}</b> {badge(row, overview=True)}</span>'
                f'<strong>{question}</strong><span>{esc(row["text"])}</span></a>')

    forest, pages = [], []
    for i, (title, rows, bridge) in enumerate(view["branches"]):
        onward = ""
        if bridge:
            destination, reason = bridge
            target = view["order"][destination]
            onward = (f'<a class="bridge" href="#n{target}">'
                      f'<b>{bridge_name(view, target)}</b><span>{esc(reason)}</span></a>')
        tone = f"c{i % 4}"
        heading = f'<span>{i + 1:02d}</span> {esc(title)}'
        forest.append(f'<section class="branch {tone}"><h2>{heading}</h2>'
                      f'<div class="leaves">{"".join(leaf(row) for row in rows)}</div></section>')
        pages.append(f'<section class="page {tone}"><header><h2>{heading}</h2>'
                     f'<a href="#overview">↑ {labels["back"]}</a></header>'
                     f'{"".join(detail(row) for row in rows)}{onward}</section>')
    question = esc(root["question"])
    lead = f'<p class="lead">{esc(view["lead"])}</p>' if view["lead"] else ""
    # Cap row width. A second row gets its own connector, never a line between unrelated findings.
    columns = min(4, len(forest))
    bands = []
    for start in range(0, len(forest), columns):
        band = forest[start:start + columns]
        bands.append(f'<div class="tree count{len(band)}">{"".join(band)}</div>')
    return f"""<!doctype html>
<html lang="{view['lang']}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{question}</title><style>{style}</style></head>
<body><main>
<section id="overview" tabindex="-1">
<header><b>{esc(view['source'])}</b><span>{labels["guide"]}</span></header>
<div class="centre"><span>{labels["map"]}</span><h1>{question}</h1>{lead}</div>
{"".join(bands)}
<footer id="n00" tabindex="-1"><div class="synthesis">
<b>{labels["reply"]}</b> {badge(root)}<p>{esc(root["text"])}</p></div>
{reasoning(root)}</footer></section>
{"".join(pages)}
</main></body></html>
"""


def load_map(path):
    def unique(pairs):
        mapping = {}
        for key, value in pairs:
            require(key not in mapping, f"Duplicate JSON key {key}")
            mapping[key] = value
        return mapping
    return prepare(json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("html", type=Path)
    parser.add_argument("--mm", type=Path, help="Optional editable .mm copy")
    args = parser.parse_args()
    try:
        view = load_map(args.input)
        files = [(args.html, ".html", render_html(view).encode("utf-8"))]
        if args.mm:
            files.append((args.mm, ".mm", render_mm(view)))
        for path, suffix, _ in files:
            require(path.suffix.lower() == suffix, f"Expected a {suffix} output")
            require(path.parent.is_dir() and not path.exists() and not path.is_symlink(),
                    f"Choose a new path in an existing directory: {path}")
        for path, _, payload in files:
            with path.open("xb") as output:
                output.write(payload)
            print(path)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
