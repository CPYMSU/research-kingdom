"""Validate the teaching set and render a readable bilingual-source guide. Coordinator only."""
import argparse
from pathlib import Path
import re

import discovery_records as dr
from idea_studio import METHODS, normalized

ROOT = Path(__file__).resolve().parents[1] / "references"
BANK = ROOT / "question-bank.json"
ATLAS = ROOT / "question-atlas.md"


def validate(bank, *, bundled=False):
    dr.require(bank["version"] == "RK-QB/1", "Wrong question bank")
    standards, works, controls = (bank.get(k, []) for k in ("standards", "works", "controls"))
    dr.require(works and controls, "Include solved cases and closed controls")
    if bundled:
        dr.require([len(rows) for rows in (standards, works, controls)] == [4, 20, 4], "Unexpected case count")
        dr.require(len({row["url"] for row in works}) == 20, "Use twenty distinct works")
        dr.require({m for row in standards for m in row["methods"]} == set(METHODS), "Missing training method")
    labels, kernels, questions = set(), set(), set()
    for row in standards + works + controls:
        dr.fields(row, "id")
        dr.require(row["id"] not in labels, "Duplicate case")
        labels.add(row["id"])
    for row in standards + works:
        dr.fields(row, "puzzle deep_question contrast")
        dr.require(row["methods"] and set(row["methods"]) <= set(METHODS), "Unknown method")
        for key in ("puzzle", "deep_question"):
            question = normalized(row[key])
            dr.require(question and question not in questions, "Repeated question")
            questions.add(question)
    for row in standards:
        dr.fields(row, "ordinary forces breaks")
    for row in works:
        dr.fields(row, "title authors url locator solved")
        dr.require(row["url"].startswith("https://"), "Missing original work")
        if bundled:
            dr.fields(row, "laureates award_url")
            dr.require(re.match(r"^https://(www\.kva\.se|(?:www|data)\.nobelprize\.org)/", row["award_url"]),
                       "Missing official award source")
            dr.require(0 < row["year"] <= row["award_year"], "Check work and prize dates")
    for row in controls:
        dr.fields(row, "reason")
    for row in works + controls:
        dr.fields(row, "kernel")
        kernel = normalized(row["kernel"])
        dr.require(kernel not in kernels and not re.search(r"[?？]|https?://|\b(?:18|19|20)\d\d\b", row["kernel"]),
                   "Repeated or identifying theory prompt")
        dr.require(not any(q in kernel for q in questions), "Question in solved theory")
        for field in ("authors", "title", "laureates", "contrast", "reason"):
            if field in row:
                dr.require(normalized(row[field]) not in kernel, "Key in theory packet")
        kernels.add(kernel)


def render(bank):
    validate(bank, bundled=True)
    lines = ["# 經濟學的好問題從哪裡來？",
             "經濟學問題發現研究所 · RK-QB/1 · 教學與封存後討論專用",
             "先讀第一問，試著用最便宜的解釋回答。再讀第二問，指出同一個行動透過哪兩條途徑改變結果。"
             "先寫下會讓自己改變看法的觀察，再討論題目是否值得做。盲測期間請勿派發本頁、原始題庫或示例。",
             "## 四個標準案例",
             "以下保留兩層原問。它們示範如何提問，並不預設現象已成立。後附的推理和檢驗是供討論的研究設計。"]
    for w in bank["standards"]:
        lines += [f"### {w['id']} · {w['puzzle']}", "**" + w["deep_question"] + "**",
                  " · ".join(METHODS[k][1] for k in w["methods"]),
                  "**先排除常規答案**　" + w["ordinary"], "**兩股力量**　" + w["forces"],
                  "**如何分辨**　" + w["contrast"], "**什麼會推翻它**　" + w["breaks"]]
    lines += ["## 二十部諾貝爾經濟學獎得主的代表作",
              "標題中的問題由研究所依原作提煉，均為中文改寫。「再追一問」是研究所提出的延伸假說，"
              "未經文獻排重，不歸於原作者。獎項授予學者。這裡分列作品署名、出版年與其中獲獎者的獲獎年，"
              "避免把某一篇作品或全部共同作者都列為得獎者。每題可沿原作連結和定位回查。",
              "方法索引　" + "　".join(k + " " + label for k, (_, label, _) in METHODS.items())]
    for row in bank["works"]:
        url = row["url"].replace("(", "%28").replace(")", "%29")
        lines += [f"### {row['id']} · {row['puzzle']}",
                  f"{row['authors']} ({row['year']}). [{row['title']}]({url}). {row['locator']}.",
                  f"[{row['award_year']} 年獲獎資料]({row['award_url']}) · {row['laureates']} · "
                  + " / ".join(row["methods"]), "**原作回答到哪裡**　" + row["solved"]]
        if row.get("correction"):
            lines.append(f"[期刊勘誤]({row['correction']})　原摘要將兩組成本對調。此處按更正後的方向解讀。")
        lines += ["**再追一問**　" + row["deep_question"], "**如何分辨**　" + row["contrast"]]
    lines += ["## 怎樣使用",
              "一個問題可以沿幾條路發展。相同的結論換上新產業名稱，還不足以形成新問題。"
              "先說清楚誰原本不能改變什麼，再讓這個選擇成為模型的一部分，推導可分辨的後果。",
              "見[研究所流程](question-discovery.md)與[從經典理論提出新問題的盲測](theory-frontier.md)。"]
    return "\n\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["write", "check"])
    args = parser.parse_args()
    source = render(dr.read(BANK))
    if args.mode == "write":
        ATLAS.write_text(source, encoding="utf-8")
    elif ATLAS.read_text(encoding="utf-8") != source:
        parser.error("Published questions differ from their bank")
    print("4 standards, 20 distinct works, 4 closed controls")
