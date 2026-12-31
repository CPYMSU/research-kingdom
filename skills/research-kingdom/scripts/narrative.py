"""Read the human-editable atlas and audit chapter order separately from study dependencies."""
import argparse
from pathlib import Path
import re
import sys
from unicodedata import normalize, category

ATLAS = Path(__file__).resolve().parents[1] / "references/narrative-atlas.md"
KINDS = ("premise", "parallel", "rival", "scale", "return", "boundary")
END = {"thesis": ("defence", "objection", "reply"),
       "monograph": ("initial", "revised", "new_case")}
SCOPE = {"text", "outline", "edition", "record", "account"}


def catalogue(path=ATLAS):
    works = {}
    for part in path.read_text(encoding="utf8").split("\n### ")[1:]:
        lines = part.splitlines()
        key, author, title = lines[0].split(" · ", 2)
        edition, scope, move = lines[2].rsplit(" · ", 2)
        if key in works or scope not in SCOPE or not re.fullmatch(r"[a-z]+-[bd]", key):
            raise ValueError(f"Invalid atlas entry {key}")
        if (scope == "text") != (move != "archive") or "https://" not in lines[4]:
            raise ValueError(f"Check sources and scope for {key}")
        steps = []
        for line in lines:
            if line.startswith("| ") and " → " in line:
                place, basis, action = line.strip("| ").split(" | ")
                steps.append((place, basis, action))
        for i, (place, basis, action) in enumerate(steps, 1):
            if place != f"{i} → {i+1 if i < len(steps) else '收束'}" or not action.strip():
                raise ValueError(f"Check the sequence in {key}")
            if scope == "text" and basis not in ("選段", "結構"):
                raise ValueError(f"Check the evidence in {key}")
        if scope == "text" and len(steps) < 2:
            raise ValueError(f"No transition in {key}")
        works[key] = dict(form="thesis" if key.endswith("-d") else "monograph",
                          title=title, author=author, edition=edition, scope=scope, move=move,
                          steps=steps, source=lines[4], body="\n".join(lines).split("\n## ")[0])
    if not works:
        raise ValueError("Empty narrative atlas")
    return works


def pair(form, primary, contrast):
    works = catalogue()
    for key in (primary, contrast):
        if not isinstance(key, str) or key not in works or works[key]["scope"] != "text":
            raise ValueError(f"{key} cannot establish chapter order. Use a text entry.")
    if primary == contrast or works[primary]["form"] != form:
        raise ValueError("Choose a primary of the same form and a distinct contrast.")
    return {k: works[k] for k in (primary, contrast)}


def template(form, count, primary, contrast):
    pair(form, primary, contrast)
    if type(count) is not int or count < 2:
        raise ValueError("Map at least two chapters.")
    return {"primary": primary, "contrast": contrast, "why": "", "difference": "",
            "chapters": [dict(title="", studies=[], task="", gain="", remove="", passage="")
                         for _ in range(count)],
            "links": [dict(start=i, end=i+1, kind="", example=primary, step=None,
                           question="", test="", reread="", limit="")
                      for i in range(1, count)],
            "closing": dict.fromkeys(END[form], "")}


def require(row, *fields):
    for name in fields:
        if not isinstance(row, dict) or not isinstance(row.get(name), str) or not row[name].strip():
            raise ValueError(f"Narrative needs {name}.")


def clean(value):
    value = normalize("NFKC", value).translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"}))
    return "".join(c for c in value if not c.isspace() and category(c) not in ("Cf", "Pd"))


def audit(record, manuscript):
    item = record["narrative"]
    require(item, "primary", "contrast", "why", "difference")
    form = record["form"]
    works = pair(form, item["primary"], item["contrast"])
    chapters, links = item.get("chapters"), item.get("links")
    if not isinstance(chapters, list) or len(chapters) < 2 or not isinstance(links, list):
        raise ValueError("List the chapters and transitions.")
    available = {s["id"] for s in record["studies"]}
    seen, titles, cursor = set(), set(), 0
    text = clean(manuscript or "")
    for chapter in chapters:
        require(chapter, "title", "task", "gain", "remove")
        title = clean(chapter["title"])
        if title in titles:
            raise ValueError("Duplicate chapter title.")
        titles.add(title)
        ids = chapter.get("studies")
        if not isinstance(ids, list) or any(not isinstance(s, str) or s not in available for s in ids):
            raise ValueError("Unknown study in chapter.")
        seen.update(ids)
        if manuscript is not None:
            require(chapter, "passage")
            needle = clean(chapter["passage"])
            if len(needle) < 8 or text.count(needle) != 1 or text.find(needle) < cursor:
                raise ValueError("Use a unique manuscript passage in chapter order.")
            cursor = text.find(needle) + len(needle)
        elif chapter.get("passage"):
            raise ValueError("A plan cannot quote an absent manuscript.")
    if available != seen:
        raise ValueError("Place every study in the chapter map.")
    edges, questions, used = set(), set(), set()
    for link in links:
        require(link, "kind", "example", "question", "test", "reread", "limit")
        a, b, step = (link.get(n) for n in ("start", "end", "step"))
        if type(a) is not int or type(b) is not int or not 1 <= a < b <= len(chapters):
            raise ValueError("Use forward chapter numbers. Record the return in reread.")
        if (a, b) in edges or clean(link["question"]) in questions or link["kind"] not in KINDS:
            raise ValueError("Use one distinct question per transition and a valid kind.")
        questions.add(clean(link["question"]))
        edges.add((a, b))
        key = link["example"]
        if key not in works or type(step) is not int or not 1 <= step < len(works[key]["steps"]):
            raise ValueError("Cite a transition in one of the selected texts, excluding the closing row.")
        used.add(key)
    if any((i, i+1) not in edges for i in range(1, len(chapters))):
        raise ValueError("Missing adjacent transition.")
    if len(links) > 1 and used != set(works):
        raise ValueError("Compare both examples across the transitions.")
    end = item.get("closing")
    require(end, *END[form])
    if form == "thesis":
        if end["defence"] not in [row["claim"] for row in record["provisions"]]:
            raise ValueError("Use a recorded defence claim.")
    elif clean(end["initial"]).casefold() == clean(end["revised"]).casefold():
        raise ValueError("Explain the changed judgment.")
    return works


def report(record, works):
    zh = record["language"] == "zh-Hant"
    if not works:
        return ("## 章際比較尚未執行\n\n原有研究檢查未涵蓋逐章對照。" if zh else
                "## Chapter comparison pending\n\nThe study checks leave chapter comparison open.")
    item = record["narrative"]
    heading = "章際推演" if zh else "Chapter argument"
    stage = ("稿件定位" if zh else "Manuscript anchors") if record["manuscript"] else ("設計" if zh else "Plan")
    lines = [f"## {heading} · {stage}", item["why"], item["difference"]]
    for key, source in works.items():
        lines.append(f"**{key} · {source['title']}**  \n{source['source']}")
    if record["form"] == "thesis":
        stage = next(row["stage"] for row in record["provisions"] if row["claim"] == item["closing"]["defence"])
        lines.append(f"**{stage}** · {item['closing']['defence']}")
    for i, ch in enumerate(item["chapters"], 1):
        lines.append(f"### {i} · {ch['title']} ({', '.join(ch['studies'])})")
        lines.extend([ch["task"], ch["gain"], ("刪除後損失" if zh else "Lost on deletion") + " — " + ch["remove"]])
        if ch.get("passage"):
            lines.append("> " + ch["passage"])
        for link in item["links"]:
            if link["start"] != i:
                continue
            key = link["example"]
            position, basis, action = works[key]["steps"][link["step"]-1]
            lines.extend([f"**{i} → {link['end']} · {link['kind']}**  \n{link['question']}",
                          f"*{key} · {position} · {basis}*  \n{action}",
                          ("檢驗" if zh else "Test") + " — " + link["test"],
                          ("重讀前章" if zh else "Revisit") + " — " + link["reread"],
                          ("類比界限" if zh else "Limit") + " — " + link["limit"]])
    lines.append("### 收束" if zh else "### Closing")
    labels = {"defence": "答辯命題", "objection": "最強異議", "reply": "回應",
              "initial": "原判斷", "revised": "修正後", "new_case": "新案例"}
    for name in END[record["form"]]:
        lines.append((labels[name] if zh else name.replace("_", " ").title()) + " — " + item["closing"][name])
    return "\n\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", nargs="?")
    parser.add_argument("--form", choices=("thesis", "monograph"))
    args = parser.parse_args()
    books = catalogue()
    if args.key:
        if args.key not in books:
            parser.error("Unknown atlas entry")
        print(books[args.key]["body"])
    else:
        for key, data in books.items():
            if not args.form or data["form"] == args.form:
                print(key, data["scope"], data["move"], data["title"], sep=" | ")
