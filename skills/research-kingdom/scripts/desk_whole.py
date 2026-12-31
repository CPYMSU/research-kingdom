"""What the editor of the Taste desk asks of a thesis or a book beyond the questions to a paper. No model calls.

A paper has one argument. A thesis or a book also has joins between its chapters and has to prove something that none of them proves.
"""

FORMS = ("paper", "thesis", "monograph")
STATES = ("DERIVED", "PARALLEL", "ANNOUNCED", "MISSING")
SOUND = ("DERIVED", "PARALLEL")
LONG = 150000  # signs without spaces. Hardly any paper is as long as this.

GROUND = {"en": "The whole proves nothing that its chapters do not prove one by one. Each study in it may still go to the desk alone as a paper.", "zh-Hant": "整部作品沒有證明任何超出各章的東西。其中每項研究仍然可以作為單篇論文單獨送審。"}
WORDS = {
    "en": dict(title="The work as a whole", chapters="Chapters", head="| Chapter | What it establishes | The step of the system | Its level | What the whole loses without it |", reasons="reasoning only", case="**only its case**", cases="In {} of {} chapters the case has taken the place of the theory: {}. Let each of them begin with a step of the system and bring in the case to decide it.", nothing="nothing",
               joins="Joins between the chapters", joinhead="| From | To | State | Passage, or what is missing | Question to the author |",
               DERIVED="derived", PARALLEL="stands beside it on purpose", ANNOUNCED="announced only", MISSING="missing",
               beyond="What only the whole proves", asks="Question to the author", rests="It rests on: {}.", none="Nothing yet.",
               defended="Statements for the defence", defhead="| Statement | Rests on |", open="no chapter", change="How the reader's view changes", before="Before", after="After",
               higher="The whole ends at level {}, and its best chapter at level {}. The whole goes further than its parts.",
               even="The whole ends at level {}, and its best chapter at level {}.",
               same="The whole ends at level {}, and its best chapter at level {}. The whole goes no further than its best part.",
               sound="{} of {} joins carry the argument.", first="**Start here:** {} → {}. {}"),
    "zh-Hant": dict(title="整部作品", chapters="各章", head="| 章 | 它確立了什麼 | 證明了系統的哪一步 | 到達的層次 | 拿掉它，整部作品失去什麼 |", reasons="只作推理", case="**只講了例子**", cases="{} 章（全部 {} 章）用例子代替了理論：{}。請讓每一章先講系統的一步，再用例子來判斷它。", nothing="沒有損失",
                    joins="章與章的連接", joinhead="| 從 | 到 | 狀態 | 原文，或所缺的內容 | 問作者的問題 |",
                    DERIVED="已推導", PARALLEL="有意並列", ANNOUNCED="只有過渡句", MISSING="沒有連接",
                    beyond="只有整部作品才能證明的命題", asks="問作者的問題", rests="它依據：{}。", none="目前沒有。",
                    defended="答辯論點", defhead="| 論點 | 依據的章 |", open="沒有任何一章", change="讀者的認識怎樣改變", before="讀之前", after="讀之後",
                    higher="整部作品停在第 {} 層，最好的一章停在第 {} 層。整體比各章走得更遠。",
                    even="整部作品停在第 {} 層，最好的一章停在第 {} 層。",
                    same="整部作品停在第 {} 層，最好的一章停在第 {} 層。整體沒有比最好的一章走得更遠。",
                    sound="{} 個連接能夠承擔論證，全部連接共 {} 個。", first="**先從這裡做起：** {} → {}。{}")}


def empty(form):
    """Return the part of an editor's entry that a thesis or a book adds."""
    whole = {"chapters": [{"name": "", "establishes": "", "quote": "", "level": "", "step": "", "step_quote": "", "without": ""} for _ in range(2)],
             "joins": [{"from": "", "to": "", "state": "", "quote": "", "missing": "", "ask": ""}],
             "beyond": {"answer": "", "what": "", "quote": "", "rests_on": [], "missing": "", "ask": ""}}
    if form == "thesis":
        whole["defended"] = [{"quote": "", "rests_on": []}]
    else:
        whole["change"] = {"before": "", "after": "", "quote": ""}
    return whole


def reached(start, joins):
    """Return every chapter that sound joins connect with `start`, in either direction."""
    seen, todo = {start}, [start]
    while todo:
        here = todo.pop()
        for join in joins:
            if join["state"] in SOUND and here in (join["from"], join["to"]):
                for name in (join["from"], join["to"]):
                    if name not in seen:
                        seen.add(name)
                        todo.append(name)
    return seen


def check(whole, form, levels, said, rows, found, where):
    """Verify the reading of the whole. Return whether it proves something that no chapter proves alone."""
    if not isinstance(whole, dict):
        raise ValueError(f"{where} needs `whole`, the reading of the {form} as one work.")
    chapters = rows(whole, "chapters", where)
    for row in chapters:
        row["name"] = said(row, "name", f"{where}, chapter")
    names = [row["name"] for row in chapters]
    if len(names) < 2 or len(set(names)) != len(names):
        raise ValueError(f"{where} lists at least two chapters that carry a study, each under its own name.")
    for row in chapters:
        place = f"{where}, chapter {row['name']}"
        said(row, "establishes", place)
        found(row.get("quote"), place)
        if row.get("level") not in ("", *levels):
            raise ValueError(f"{place}: `level` is the level from I to XII at which the chapter ends, or empty for a chapter that only reasons.")
        if not isinstance(row.get("step"), str):
            raise ValueError(f"{place} needs `step`, the step of the system that it proves. It stays empty when the chapter only describes its case.")
        if row["step"].strip():
            found(row.get("step_quote"), f"{place}, step of the system")
        if not isinstance(row.get("without"), str):
            raise ValueError(f"{place} needs `without`, which stays empty when the whole loses nothing.")

    def ask(row, place):
        if not said(row, "ask", place).endswith(("?", "？")):
            raise ValueError(f"{place}: `ask` is a question to the author and ends with a question mark.")

    def rests(row, place):
        value = row.get("rests_on")
        if isinstance(value, list) and all(isinstance(name, str) for name in value):
            value = row["rests_on"] = [name.strip() for name in value]
        if not isinstance(value, list) or not all(name in names for name in value) or len(set(value)) != len(value):
            raise ValueError(f"{place}: `rests_on` lists names of chapters, each once.")
        return value

    joins, used, pairs = rows(whole, "joins", where), set(), set()
    for join in joins:
        start, end = join["from"], join["to"] = said(join, "from", f"{where}, join"), said(join, "to", f"{where}, join")
        place = f"{where}, join {start} to {end}"
        if start not in names or end not in names or names.index(start) >= names.index(end):
            raise ValueError(f"{place}: a join leads from an earlier chapter of the list to a later one.")
        if (start, end) in pairs:
            raise ValueError(f"{place} stands in the list twice.")
        pairs.add((start, end))
        if join.get("state") not in STATES:
            raise ValueError(f"{place}: `state` is one of {', '.join(STATES)}.")
        if join["state"] == "MISSING":
            said(join, "missing", place)
        else:
            found(join.get("quote"), place)
            passage = " ".join(join["quote"].split())
            if passage in used:
                raise ValueError(f"{place}: another join uses this passage already. Each join needs its own.")
            used.add(passage)
        if join["state"] == "ANNOUNCED":
            said(join, "missing", place)
        if join["state"] not in SOUND:
            ask(join, place)
    alone = [name for name in names[1:] if not any(join["to"] == name for join in joins)]
    if alone:
        raise ValueError(f"{where}: say how these chapters follow from an earlier one, or that nothing leads to them: {', '.join(alone)}.")
    beyond, place = whole.get("beyond"), f"{where}, what only the whole proves"
    if not isinstance(beyond, dict) or beyond.get("answer") not in ("yes", "no"):
        raise ValueError(f"{place}: answer yes or no.")
    if beyond["answer"] == "yes":
        said(beyond, "what", place)
        found(beyond.get("quote"), place)
        base = rests(beyond, place)
        if len(base) < 2:
            raise ValueError(f"{place}: a statement that rests on one chapter belongs to that chapter.")
        told = [row["name"] for row in chapters if row["name"] in base and not row["step"].strip()]
        if told:
            raise ValueError(f"{place}: {', '.join(told)} only describes a case and proves no step of the system, so the whole cannot rest on it.")
        cut = [name for name in base if name not in reached(base[0], joins)]
        if cut:
            raise ValueError(f"{place}: no derived join connects {', '.join(cut)} with {base[0]}. The whole claims this and does not prove it, so the answer is no.")
    else:
        said(beyond, "missing", place)
        ask(beyond, place)
    if form == "thesis":
        defended = rows(whole, "defended", where)
        if not defended:
            raise ValueError(f"{where} lists the statements that the thesis defends.")
        for row in defended:
            found(row.get("quote"), f"{where}, statement for the defence")
            rests(row, f"{where}, statement for the defence")
    else:
        change = whole.get("change")
        for name in ("before", "after"):
            said(change, name, f"{where}, change")
        found(change.get("quote"), f"{where}, change")
    return beyond["answer"] == "yes"


def render(whole, language, levels, top, label, cell, quote):
    """Return the section on the whole for the editor's report."""
    w, comma = WORDS[language], "、" if language == "zh-Hant" else ", "
    beyond, joins = whole["beyond"], whole["joins"]
    out = [f"## {w['title']}", f"**{w['beyond']}**"]
    if beyond["answer"] == "yes":
        out += [cell(beyond["what"]), "> " + cell(beyond["quote"]), w["rests"].format(comma.join(map(cell, beyond["rests_on"])))]
    else:
        out += [f"{w['none']} {cell(beyond['missing'])}", f"**{w['asks']}**: {cell(beyond['ask'])}"]
    ends = [row["level"] for row in whole["chapters"] if row["level"]]
    if ends:
        best = max(ends, key=levels.index)
        out.append(w["higher" if top > levels.index(best) + 1 and beyond["answer"] == "yes" else "even" if top > levels.index(best) + 1 else "same"].format(label(levels[top - 1]) if top else "0", label(best)))
    told = [row["name"] for row in whole["chapters"] if not row["step"].strip()]
    table = [w["head"], "| --- | --- | --- | --- | --- |"]
    table += [f"| {cell(row['name'])} | {cell(row['establishes'])} {quote(row['quote'], language)} | {cell(row['step']) + ' ' + quote(row['step_quote'], language) if row['step'].strip() else w['case']} | {label(row['level']) if row['level'] else w['reasons']} | {cell(row['without']) or w['nothing']} |" for row in whole["chapters"]]
    out += [f"### {w['chapters']}", "\n".join(table)]
    if told:
        out.append(w["cases"].format(len(told), len(whole["chapters"]), comma.join(map(cell, told))))
    table = [w["joinhead"], "| --- | --- | --- | --- | --- |"]
    for join in joins:
        parts = [quote(join["quote"], language) if join["state"] != "MISSING" else "", cell(join.get("missing")) if join["state"] not in SOUND else ""]
        table.append(f"| {cell(join['from'])} | {cell(join['to'])} | **{w[join['state']]}** | {' '.join(filter(None, parts))} | {cell(join.get('ask')) if join['state'] not in SOUND else ''} |")
    out += [f"### {w['joins']}", w["sound"].format(sum(join["state"] in SOUND for join in joins), len(joins)), "\n".join(table)]
    # a chapter that nothing sound leads to comes before a second path to a chapter that is reached already
    led = {join["to"] for join in joins if join["state"] in SOUND}
    weak = sorted((join for join in joins if join["state"] not in SOUND), key=lambda join: join["to"] in led)
    if weak:
        out.append(w["first"].format(cell(weak[0]["from"]), cell(weak[0]["to"]), cell(weak[0]["ask"])))
    if "defended" in whole:
        out += [f"### {w['defended']}", "\n".join([w["defhead"], "| --- | --- |", *(
            f"| {quote(row['quote'], language)} | {comma.join(map(cell, row['rests_on'])) or w['open']} |" for row in whole["defended"])])]
    else:
        change = whole["change"]
        out += [f"### {w['change']}", f"- **{w['before']}**: {cell(change['before'])}\n- **{w['after']}**: {cell(change['after'])} {quote(change['quote'], language)}"]
    return out


def other(second, lead, language, cell):
    """Return the lines on which the second editor reads the whole otherwise."""
    w, lines = WORDS[language], []
    if second["beyond"]["answer"] != lead["beyond"]["answer"]:
        lines.append(f"- **{w['beyond']}**: {cell(second['beyond']['what'] if second['beyond']['answer'] == 'yes' else w['none'] + ' ' + second['beyond']['missing'])}")
    states = {(join["from"], join["to"]): join["state"] for join in lead["joins"]}
    for join in second["joins"]:
        if states.get((join["from"], join["to"])) != join["state"]:
            lines.append(f"- **{cell(join['from'])} → {cell(join['to'])}**: {w[join['state']]}. {cell(join.get('ask') or join.get('quote'))}")
    return lines
