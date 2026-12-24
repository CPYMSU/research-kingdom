"""Optional offline Mermaid rendering. The source-only command needs no browser or packages."""
from html import escape
from pathlib import Path
import re
from urllib.parse import quote

from claim_support import require
from mind_map import LANGS

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "mind-map"
UI = {
    "overview": ("Overview", "總圖", "总图", "Обзор"),
    "prev": ("Previous", "上一張", "上一张", "Назад"),
    "next": ("Next", "下一張", "下一张", "Далее"),
    "guide": ("Select a topic to open its diagram. The centre links to the synthesis.",
              "點選主題查看分圖，點選中央閱讀綜合判斷。", "点选主题查看分图，点选中央阅读综合判断。",
              "Нажмите на тему, чтобы открыть схему. В центре ссылка на общий вывод."),
    "zoom": ("Enlarge", "放大圖表", "放大图表", "Увеличить"),
    "swipe": ("Scroll sideways to see the whole diagram.", "左右滑動查看全圖。", "左右滑动查看全图。",
              "Прокрутите в сторону, чтобы увидеть всю схему."),
    "source": ("Mermaid source", "Mermaid 原始碼", "Mermaid 源码", "Код Mermaid"),
    "save": ("Save", "下載", "下载", "Скачать"),
    "topic": ("Starting point", "起點", "起点", "Отправная точка"),
    "step": ("Response", "過程", "过程", "Процесс"),
    "condition": ("Condition", "條件", "条件", "Условие"),
    "result": ("Finding", "推論", "推论", "Вывод"),
    "evidence": ("Evidence or example", "觀察或算例", "观察或算例", "Данные или пример"),
    "counter": ("Boundary or counterexample", "界限或反例", "边界或反例", "Граница или контрпример"),
    "then": ("Mechanism", "作用方向", "作用方向", "Механизм"),
    "compare": ("Comparison", "分支對照", "分支对照", "Сопоставление"),
    "note": ("Context", "對應說明", "对应说明", "Пояснение"),
}


def linked(svg, targets):
    """Only the assembled reader contains links. Each separate SVG is self-contained."""
    for key, target in targets.items():
        pattern = r'<g\b[^>]* data-key="' + re.escape(key) + r'"[^>]*>.*?</g>'
        svg, n = re.subn(pattern, lambda m: f'<a href="#sheet{target}">' + m[0] + '</a>',
                         svg, flags=re.S)
        require(n == 1, f"Missing overview link for {key}")
    return svg


def reader(view, sheets, diagrams, colours):
    lang, labels = view["lang"], view["labels"]
    ui = {k: v[LANGS.index(lang)] for k, v in UI.items()}
    css = (ASSETS / "mermaid.css").read_text(encoding="utf-8")
    html = [f'<!doctype html><html lang="{lang}"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;; '
            'style-src &#39;unsafe-inline&#39;; img-src data:">',
            f'<title>{escape(sheets[0]["title"])}</title><style>{css}</style><body><main>']
    require(len(sheets) == len(diagrams), "Missing rendered diagrams")
    last = len(sheets) - 1
    for i, (sheet, svg) in enumerate(zip(sheets, diagrams)):
        desc = (ui["overview"] if not i else labels["reply"] if i == last else sheet["term"])
        nav = ""
        if i:
            nav += f'<a href="#sheet0">{ui["overview"]}</a>'
        if i > 1:
            nav += f'<a href="#sheet{i-1}">‹ {ui["prev"]}</a>'
        if i < last:
            nav += f'<a href="#sheet{i+1}">{ui["next"]} ›</a>'
        title = escape(sheet["title"])
        status = labels[sheet["status"]] if i else ""
        roles = "".join(f'<span><b style="background:{bg};border-color:{border}"></b>{ui[k]}</span>'
                        for k, (bg, border, _) in colours.items() if k in sheet["roles"])
        lines = [("then", "-->", "→"), ("compare", "---", "―"), ("note", "-.-", "┄")]
        roles += "".join(f'<span><i>{icon}</i>{ui[k]}</span>' for k, sign, icon in lines
                         if f" {sign} " in sheet["code"])
        if not i:
            svg = linked(svg, sheet["targets"])
            roles = ui["guide"]
        caption = escape(sheet.get("caption", ""))
        sources = "".join("<span>" + escape(x) + "</span>" for x in sheet["sources"])
        uri = "data:text/plain;charset=utf-8," + quote(sheet["code"])
        html += [f'<section id="sheet{i}"><header><strong>{i:02d}</strong>',
                 f'<span>{escape(desc)}</span><small>{status}</small><nav>{nav}</nav></header>',
                 f'<h1>{title}</h1><div class="legend">{roles}</div>',
                 f'<div class="viewer"><input type="checkbox" id="zoom{i}">'
                 f'<label for="zoom{i}">{ui["zoom"]}</label><small>{ui["swipe"]}</small>'
                 f'<figure tabindex="0" aria-label="{title}">{svg}</figure></div>',
                 f'<p>{caption}</p>' if caption else '',
                 f'<footer>{sources}</footer>',
                 f'<details><summary>{ui["source"]}</summary><a download="{i:02d}.mmd" href="{uri}">'
                 f'{ui["save"]} {i:02d}.mmd</a><pre>{escape(sheet["code"])}</pre></details></section>']
    return "\n".join(html + ['</main></body></html>'])


def render(view, sheets, folder, bundle, colours, channel=None):
    require(bundle.is_file(), "Supply a trusted local Mermaid browser bundle")
    from playwright.sync_api import Error, sync_playwright
    layout = (ASSETS / "mermaid-layout.js").read_text(encoding="utf-8")
    options = dict(startOnLoad=False, securityLevel="strict", theme="base", htmlLabels=False,
                   themeVariables=dict(fontFamily="Microsoft JhengHei, Microsoft YaHei, Noto Sans CJK TC, Arial, sans-serif",
                                       fontSize="18px", primaryTextColor="#15374a", lineColor="#46657e"),
                   flowchart=dict(curve="basis", nodeSpacing=30, rankSpacing=38, wrappingWidth=274,
                                  htmlLabels=False, useMaxWidth=False),
                   mindmap=dict(useMaxWidth=False, padding=19))
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=channel, args=["--disable-background-networking"])
            try:
                page = browser.new_page(viewport={"width": 1600, "height": 1100}, service_workers="block")
                page.route("**/*", lambda r: r.abort())
                page.set_content('<div id="map"></div>')
                page.add_script_tag(path=str(bundle.resolve()))
                page.evaluate("(config) => {mermaid.initialize(config)}", options)
                diagrams = []
                for i, sheet in enumerate(sheets):
                    svg = page.evaluate(layout, dict(index=i, lang=view["lang"], labels=sheet["labels"],
                                                     code=sheet["code"], colours=colours))
                    diagrams.append(svg)
                html = reader(view, sheets, diagrams, colours)
                page.set_content(html)
                page.emulate_media(media="print")
                page.evaluate("document.fonts.ready")
                require(page.evaluate("""() => [...document.querySelectorAll("section")].every(s =>
                    s.scrollHeight <= s.clientHeight + 1 && s.scrollWidth <= s.clientWidth + 1 &&
                    s.querySelector("figure").clientHeight > 320)"""),
                        "A printed sheet overflowed. Split the diagram or shorten the heading.")
                pdf = page.pdf(prefer_css_page_size=True, print_background=True)
            finally:
                browser.close()
    except Error as exc:
        raise RuntimeError(f"Check the local browser and Mermaid layout. {exc}") from exc
    for i, svg in enumerate(diagrams):
        (folder / f"{i:02d}.svg").write_text(svg, encoding="utf-8")
    (folder / "map.html").write_text(html, encoding="utf-8")
    (folder / "map.pdf").write_bytes(pdf)
    print(f"Rendered {len(diagrams)} SVGs, map.html and map.pdf locally")
