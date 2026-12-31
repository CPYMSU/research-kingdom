"""The seven audits of the Taste desk. They ask whether a work teaches how the world runs once its cases are forgotten. No model calls.

Three are answered here: the theory without its cases, the task of every case, and the line of thought in the openings.
The other four read answers that the record already holds, so that nobody answers the same question twice.
"""
import re

TASKS = ("SHOW", "DECIDE", "TEST", "REVISE", "NONE")
GROUND = {"en": "Once the cases are forgotten, the work leaves no understanding that its readers did not have before.",
          "zh-Hant": "忘記案例之後，論文沒有留下讀者原本不知道的認識。"}
WORDS = {
    "en": dict(title="The seven audits", head="| Audit | Passed | What the editor found | Question to the author |", yes="yes", no="**no**", none="for a thesis or a book only", nobody="no person has a part",
               main="The claim that the work puts first", theory="The theory without its cases", cases="The task of every case", system="From the choices to the whole", feedback="From the whole back to the choices",
               joins="Each chapter carries a later one", beyond="What only the whole teaches", reading="Openings and endings tell the theory",
               remains="What remains when the cases are forgotten", before="Before, a reader would have thought", now="Now the reader understands", elsewhere="The reader now sees something else differently",
               rebuild="**The theory has to be built again.** Without its cases the work leaves only what readers knew before. Do not add a closing sentence. Return to the question and derive what the cases can decide.",
               list="| Case | Task | The relation of the theory that it serves |", SHOW="makes it visible", DECIDE="decides between two explanations", TEST="tests it", REVISE="corrects it", NONE="**none**",
               count="{} of {} cases have a task.", nocase="The work uses no case.", together="How do these separate choices together bring about the result?", fall="Which later step or conclusion would fall without: {}?", again="What did these people judge or choose differently once they saw this result?", idle="No later chapter and no conclusion of the whole builds on: {}.", sound="Every chapter is used later."),
    "zh-Hant": dict(title="七項審查", head="| 審查 | 通過 | 編輯看到的 | 問作者的問題 |", yes="是", no="**否**", none="只適用於學位論文和著作", nobody="研究對象與人無關",
                    main="論文放在首位的主張", theory="理論獨立性", cases="案例必要性", system="系統完整性", feedback="反饋完整性", joins="跨章推論", beyond="知識增量", reading="學術閱讀體驗",
                    remains="忘記案例之後，還留下什麼", before="讀之前，讀者會以為", now="讀之後，讀者明白", elsewhere="讀者會因此重新看待另一件事",
                    rebuild="**需要重新構建立論。** 拿掉案例之後，剩下的只是讀者原本就知道的道理。加一句總結解決不了問題，請回到研究問題，推導出這些案例能夠判斷的東西。",
                    list="| 案例 | 任務 | 它服務的理論關係 |", SHOW="說明", DECIDE="區分兩種解釋", TEST="檢驗", REVISE="修正", NONE="**沒有任務**",
                    count="{} 個案例有明確任務，全部 {} 個。", nocase="論文沒有使用案例。", together="這些各自作出的選擇，合在一起怎樣造成了這個結果？", fall="拿走以下各章，後面哪一步推論或結論會站不住：{}？", again="他們看到這個結果以後，下一次的判斷或選擇有什麼改變？", idle="後面的章節和整體結論都沒有用到：{}。", sound="每一章都為後面的推論所用。")}


def empty():
    return {"main": {"claim": "", "quote": ""},
            "theory": {"answer": "", "before": "", "teaches": "", "quote": "", "elsewhere": "", "missing": "", "ask": ""},
            "cases": [{"name": "", "task": "", "relation": "", "quote": "", "ask": ""}],
            "reading": {"answer": "", "theory": "", "missing": "", "ask": ""}}


def check(audit, said, rows, found, where):
    """Verify the three answers. Return whether the work teaches something without its cases."""
    if not isinstance(audit, dict):
        raise ValueError(f"{where} needs `audit`, the reading without the cases.")

    def ask(row, place):
        if not said(row, "ask", place).endswith(("?", "？")):
            raise ValueError(f"{place}: `ask` is a question to the author and ends with a question mark.")

    def answered(name, place):
        row = audit.get(name)
        if not isinstance(row, dict) or row.get("answer") not in ("yes", "no"):
            raise ValueError(f"{place}: answer yes or no.")
        if row["answer"] == "no":
            said(row, "missing", place)
            ask(row, place)
        return row

    place = f"{where}, the claim that the work puts first"
    said(audit.get("main"), "claim", place)
    found(audit["main"].get("quote"), place)
    place = f"{where}, the theory without its cases"
    theory = answered("theory", place)
    said(theory, "before", place)
    if theory["answer"] == "yes":
        teaches = said(theory, "teaches", place)
        if re.search(r"\d", teaches):
            raise ValueError(f"{place}: `teaches` contains a figure or a year. Say what a reader understands without the case.")
        if " ".join(teaches.split()).casefold() == " ".join(theory["before"].split()).casefold():
            raise ValueError(f"{place}: the reader thought so before, so the answer is no.")
        said(theory, "elsewhere", place)
        found(theory.get("quote"), place)
    names = [said(row, "name", f"{where}, case") for row in rows(audit, "cases", where)]
    if len(set(names)) != len(names):
        raise ValueError(f"{where}: a case stands in the list twice.")
    for row in audit["cases"]:
        place = f"{where}, case {row['name']}"
        if row.get("task") not in TASKS:
            raise ValueError(f"{place}: `task` is one of {', '.join(TASKS)}.")
        found(row.get("quote"), place)
        if row["task"] == "NONE":
            ask(row, place)
        else:
            said(row, "relation", place)
    place = f"{where}, openings and endings"
    if answered("reading", place)["answer"] == "yes":
        said(audit["reading"], "theory", place)
    return theory["answer"] == "yes"


def idle(whole):
    """Return the chapters on which neither a later chapter nor the conclusion of the whole builds."""
    used = {join["from"] for join in whole["joins"] if join["state"] in ("DERIVED", "PARALLEL")} | set(whole["beyond"].get("rests_on") or [])
    used |= {name for row in whole.get("defended") or [] for name in row["rests_on"]}
    return [row["name"] for row in whole["chapters"] if row["name"] not in used]


def render(entry, language, cell, quote):
    """Return the section for the editor's report."""
    w, audit, asked = WORDS[language], entry["audit"], entry["questions"]
    comma = "、" if language == "zh-Hant" else ", "
    theory, reading, cases, whole = audit["theory"], audit["reading"], audit["cases"], entry.get("whole")
    out = [f"## {w['main']}", cell(audit["main"]["claim"]), "> " + cell(audit["main"]["quote"]), f"## {w['remains']}"]
    if theory["answer"] == "yes":
        out += [f"**{cell(theory['teaches'])}**", "> " + cell(theory["quote"]), f"- **{w['before']}**: {cell(theory['before'])}\n- **{w['elsewhere']}**: {cell(theory['elsewhere'])}"]
    else:
        out += [w["rebuild"], f"- **{w['before']}**: {cell(theory['before'])}\n- {cell(theory['missing'])}\n- {cell(theory['ask'])}"]
    useless = [row for row in cases if row["task"] == "NONE"]

    def row(name, passed, text, question=""):
        return f"| {w[name]} | {w['none'] if passed is None else w['yes' if passed else 'no']} | {cell(text)} | {cell(question) if passed is False else ''} |"

    def number(name, key, question):
        answer = asked[key]
        if entry["outside"].strip() and answer["answer"] == "no":
            return f"| {w[name]} | {w['nobody']} | {cell(entry['outside'])} |  |"
        yes = answer["answer"] == "yes"
        return row(name, yes, quote(answer["quote"], language) if yes else answer["missing"], question)

    table = [w["head"], "| --- | --- | --- | --- |",
             row("theory", theory["answer"] == "yes", theory["teaches"] if theory["answer"] == "yes" else theory["missing"], theory.get("ask")),
             row("cases", not useless, w["count"].format(len(cases) - len(useless), len(cases)) if cases else w["nocase"], useless[0]["ask"] if useless else ""),
             number("system", "06", w["together"]), number("feedback", "07", w["again"])]
    if whole:
        left = idle(whole)
        yes = whole["beyond"]["answer"] == "yes"
        table += [row("joins", not left, w["idle"].format(comma.join(left)) if left else w["sound"], w["fall"].format(comma.join(left))),
                  row("beyond", yes, whole["beyond"]["what" if yes else "missing"], whole["beyond"].get("ask"))]
    else:
        table += [row("joins", None, ""), row("beyond", None, "")]
    table.append(row("reading", reading["answer"] == "yes", reading["theory"] if reading["answer"] == "yes" else reading["missing"], reading.get("ask")))
    out += [f"## {w['title']}", "\n".join(table)]
    if cases:
        out.append("\n".join([w["list"], "| --- | --- | --- |", *(
            f"| {cell(case['name'])} {quote(case['quote'], language)} | {w[case['task']]} | {cell(case['relation'] if case['task'] != 'NONE' else case['ask'])} |" for case in cases)]))
    return out


def other(second, lead, language, cell):
    """Return the lines on which the second editor reads otherwise."""
    w, lines = WORDS[language], []
    if " ".join(second["audit"]["main"]["quote"].split()) != " ".join(lead["audit"]["main"]["quote"].split()):
        lines.append(f"- **{w['main']}**: {cell(second['audit']['main']['claim'])}")
    for name in ("theory", "reading"):
        mine, theirs = second["audit"][name], lead["audit"][name]
        if mine["answer"] != theirs["answer"]:
            lines.append(f"- **{w[name]}**: {w[mine['answer']]}. {cell(mine['teaches' if name == 'theory' else 'theory'] if mine['answer'] == 'yes' else mine['missing'])}")
    return lines
