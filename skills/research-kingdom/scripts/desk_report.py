"""The editor's report of the Taste desk, written from a checked record. Every reading ends in one, whatever the decision. No model calls."""

import desk_audit
import desk_whole
import opinion

REASONS = {
    "en": {"QUESTION": "the author never asks the next question", "EVIDENCE": "the next question is asked, and nothing in the work carries an answer",
           "REASONING": "the next question is answered, and the answer does not follow from the level before",
           "SUBJECT": "the subject has no next level", "COMPLETE": "the work has reached the last level"},
    "zh-Hant": {"QUESTION": "作者沒有問出下一個問題", "EVIDENCE": "下一個問題已經提出，但論文裡沒有證據能回答它",
                "REASONING": "下一個問題已經回答，但答案不能從上一層推出來", "SUBJECT": "研究對象本身沒有下一層", "COMPLETE": "論文已經走到最後一層"}}
GROUNDS = {
    "en": {"PHENOMENON": "The work reports a phenomenon and never says why anybody or anything responds.", "BROKEN": "Two steps of the argument do not fit.",
           "ORIGIN": "The explanation ends before it reaches the people who judged and chose.",
           "EVIDENCE": "The mechanism that the work puts first appears only in its model."},
    "zh-Hant": {"PHENOMENON": "論文只報告了現象，沒有說明為什麼會有人或事物作出反應。", "BROKEN": "論證中有兩步接不上。",
                "ORIGIN": "解釋還沒有追到作出判斷和選擇的人，就停下來了。", "EVIDENCE": "論文放在最前面的機制只在模型裡成立。"}}
for _language, _text in desk_whole.GROUND.items():
    GROUNDS[_language]["COLLECTION"] = _text
    GROUNDS[_language]["REMAINS"] = desk_audit.GROUND[_language]
LEVELS = {
    "en": [("Observation", "What happened?"), ("Regularity", "Which phenomena follow a common rule?"), ("Cause", "What brought these phenomena about?"),
           ("Mechanism", "Through which process did the cause lead to the result?"),
           ("Understanding and judgment", "How did people understand the world as it was then?"),
           ("Choice and constraint", "Why did they choose as they did, with what they knew and under the conditions of the time?"),
           ("Interaction", "How did the choices of different people change, offset and amplify each other?"),
           ("Emerging order", "Why did countless individuals together create a result that none of them had designed?"),
           ("Balance of forces", "Which forces kept the existing order, and why had the change not come before?"),
           ("Critical change", "Which growing push or which fading resistance made the system change direction at this moment?"),
           ("Irreversibility", "When did the system lose the ability to return, and when did people notice?"),
           ("The making and the loss of possibilities",
            "Why did history realise this possibility in the end, while others that had really existed disappeared step by step?")],
    "zh-Hant": [("現象觀察", "發生了什麼？"), ("規律發現", "哪些現象具有共同規律？"), ("因果識別", "什麼原因造成了這些現象？"), ("機制解釋", "原因通過什麼過程產生結果？"),
                ("認知與判斷", "人們如何理解當時的客觀世界？"), ("選擇與約束", "在當時的資訊和條件下，人們為什麼作出這些選擇？"),
                ("相互作用", "不同主體的選擇如何相互影響、抵消與放大？"), ("秩序湧現", "為什麼無數個體共同創造了任何個體都未曾設計的結果？"),
                ("動態制衡", "哪些力量維持了現有秩序？為什麼變化此前沒有發生？"), ("臨界轉變", "哪一種推力的積累或阻力的消失，使系統在特定時刻改變方向？"),
                ("不可逆性", "系統何時失去了返回原有狀態的能力？人們何時才意識到這一點？"),
                ("可能性的形成與消失", "為什麼歷史最終實現了這一種可能性，而其他曾經真實存在的可能性逐漸消失？")]}
FIVE = {
    "en": ["Why is the world as it is today?", "How else could the world have been?",
           "Who, with what understanding and under what constraints, led the world to today, and through which choices?",
           "At which moment were the other possibilities destroyed, and did the people of the time know that they were destroying them?",
           "Which futures, still unnoticed, are we destroying today through choices that seem sensible?"],
    "zh-Hant": ["世界為什麼是今天這個樣子？", "世界原本還可以是什麼樣子？", "是誰在什麼認知與約束下，通過哪些選擇，使世界走向了今天？",
                "在什麼時刻，其他可能性被消滅了？當時的人們是否知道自己正在消滅這些可能性？", "今天的我們，正在通過哪些看似合理的選擇，消滅哪些尚未被自己意識到的未來？"]}
EIGHT = {
    "en": ["Has the author found an objective phenomenon in the real world that is worth explaining?",
           "Does the author trace the historical and actual causes that brought it about?",
           "Does the author identify the people or bodies whose decisions shape the system?",
           "Does the author study what they knew, what they had experienced and what they could not see at the time?",
           "Does the author explain why they judged and chose as they did?", "Does the author prove how these choices together change the objective system?",
           "Does the author study how the outcome acts back on later judgments?",
           "Does the author support this mechanism with real data and experience, and does it show a rule of general meaning?"],
    "zh-Hant": ["作者是否發現了真實世界中值得解釋的客觀現象？", "作者是否追溯了產生這個現象的歷史與現實原因？", "作者是否識別了影響系統的相關決策主體？",
                "作者是否研究了主體當時掌握的資訊、經驗及認知局限？", "作者是否解釋了主體為什麼作出這些判斷與選擇？", "作者是否證明這些選擇如何共同改變客觀系統？",
                "作者是否研究了客觀結果如何反過來影響後續判斷？", "作者是否通過真實數據與經驗證據支持上述機制，並揭示具有一般意義的規律？"]}
WORDS = {
    "en": dict(title="Editor's report", SEND="Goes on to the review", REJECT="Rejected, Taste score 0", split="The two editors did not agree on a rejection, so the work goes on.",
               contains="It contains the levels {}.", none="It contains none of the twelve levels.", ends="The chain ends at level {}, {}: {}.", start="The chain ends before level I: {}.",
               idea="The idea", stands="What stands and should be kept", fault="Where exactly the argument stops", passage="Passage", step="The missing or false step", searched="Where the editor looked",
               opens="What would open the door", next="The next step", nextlead="The next study goes to level {}, {}.", question="Question", evidence="What would answer it", right="If the explanation is right, one will see",
               wrong="If it is wrong, one will see, and this teaches", changes="What people would then understand that they do not understand now", road="The road from there",
               roadlead="These questions are for the author. The editors do not answer them, and a proposal earns no credit until a new version has carried it out.",
               five="Five questions", fivehead="| Question | What the work answers | What it should ask next |", open="open", levels="The twelve levels",
               levelhead="| Level | Contained | Passage, or what is missing | How it grows out of the levels before |", yes="yes", no="no", beside="stands beside the others", where="Where the chain ends",
               eight="The eight questions of admission", eighthead="| | Question | Answer | Passage, or what is missing |", near="The nearest great ideas", nearhead="| Work | What this work shares with it | What it still lacks |",
               outside="Works without people", second="Where the second editor read otherwise", same="The second editor read alone and came to the same levels, the same answers and the same end.",
               other="Second editor", editor="Editor {}", sees="ends at", nolevel="no level", version="Manuscript", final="All twelve levels are reached."),
    "zh-Hant": dict(title="編輯報告", SEND="送審", REJECT="退稿，品味分 0", split="兩位編輯沒有就退稿達成一致，因此論文繼續送審。",
                    contains="論文包含的層次：{}。", none="十二個層次一個也沒有達到。", ends="遞進停在第 {} 層「{}」：{}。", start="遞進停在第 Ⅰ 層之前：{}。",
                    idea="論文的想法", stands="已經站得住、應當保留的部分", fault="論證停下來的準確位置", passage="原文", step="缺少或錯誤的一步", searched="編輯查找過的地方",
                    opens="怎樣才能打開這扇門", next="下一步研究", nextlead="下一步要走到第 {} 層「{}」。", question="問題", evidence="用什麼來回答", right="如果解釋正確，會看到",
                    wrong="如果解釋錯誤，會看到什麼，又能學到什麼", changes="到那時，人們會多理解什麼", road="再往上走的路",
                    roadlead="這些問題留給作者回答。編輯不代答；在新版本真正做到之前，建議本身不計入學術貢獻。",
                    five="五個問題", fivehead="| 問題 | 論文已經回答的 | 接下來應該問的 |", open="尚未回答", levels="十二個研究層次",
                    levelhead="| 層次 | 是否包含 | 原文，或所缺的內容 | 怎樣從前面的層次遞進而來 |", yes="是", no="否", beside="只是並排放著，沒有遞進", where="遞進停在哪裡",
                    eight="八個學術准入問題", eighthead="| 編號 | 問題 | 回答 | 原文，或所缺的內容 |", near="最接近的三個偉大想法", nearhead="| 作品 | 與它相同之處 | 還缺少什麼 |",
                    outside="與人無關的研究對象", second="第二位編輯的不同判斷", same="第二位編輯獨立審讀，得出相同的層次、回答和停止位置。",
                    other="第二位編輯", editor="編輯 {}", sees="停在", nolevel="沒有達到任何一層", version="稿件", final="十二個層次都已達到。")}
ROMAN = dict(zip(("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"), "ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫ"))


def cell(value):
    return " ".join(str(value or "").split()).replace("|", "\\|")


def quote(value, language):
    return f"「{cell(value)}」" if language == "zh-Hant" else f"“{cell(value)}”"


def render(record, result, ideas):
    """Return the whole report as Markdown. `record` has passed the check, and `result` is what the check returned."""
    language, editors = record["language"], record["editors"]
    w, names = WORDS[language], LEVELS[language]
    place = {level: n for n, level in enumerate(ROMAN)}
    label = (lambda level: ROMAN[level]) if language == "zh-Hant" else (lambda level: level)
    name = lambda level: names[place[level]][0]
    passage = lambda row: quote(row["quote"], language) if row["answer"] == "yes" else cell(row["missing"])
    end = lambda stop: (w["ends"].format(label(stop["level"]), name(stop["level"]), REASONS[language][stop["reason"]]) if stop["level"]
                        else w["start"].format(REASONS[language][stop["reason"]]))
    lead = editors[result["lead"]]
    others = [entry for n, entry in enumerate(editors) if n != result["lead"]]
    has = [level for level in ROMAN if lead["levels"][level]["answer"] == "yes"]
    out = [f"# {w['title']}", f"**{w[result['decision']]}**"]
    if result["decision"] == "SEND" and not result["agreed"]:
        out.append(w["split"])
    out += [(w["contains"].format(("、" if language == "zh-Hant" else ", ").join(map(label, has))) if has else w["none"]) + (" " if language == "en" else "") + end(lead["stop"]),
            cell(lead["stop"]["why"]), f"{w['version']}: {cell(record['source'].get('path', '')).replace(chr(92), '/').rsplit('/', 1)[-1]}",
            f"## {w['idea']}", cell(lead["idea"]), f"**{w['stands']}**", cell(lead["strength"]["what"]), "> " + cell(lead["strength"]["quote"])]
    if "audit" in lead:
        out += desk_audit.render(lead, language, cell, quote)
    if "whole" in lead:
        top = place[lead["stop"]["level"]] + 1 if lead["stop"]["level"] else 0
        out += desk_whole.render(lead["whole"], language, tuple(ROMAN), top, label, cell, quote)
    faults = result.get("faults") or [{"editor": n, **fault} for n, entry in enumerate(editors, 1) for fault in entry["faults"]]
    if faults:
        out.append(f"## {w['fault']}")
        for fault in faults:
            out.append(f"**{w['editor'].format(fault['editor'])}: {GROUNDS[language][fault['ground']]}** (`{fault['ground']}`)")
            out += [f"> {cell(text)}" for text in fault["quotes"]]
            out.append("\n".join(f"- **{w[key]}**: {cell(fault[key])}" for key in ("step", "searched", "opens")))
    out.append(f"## {w['next']}")
    step = lead["next"]
    if step:
        out += [w["nextlead"].format(label(step["level"]), name(step["level"])), "\n".join(
            f"- **{w[key]}**: {cell(step[key])}" for key in ("question", "evidence", "right", "wrong", "changes"))]
        road = [level for level in ROMAN if lead["levels"][level]["answer"] == "no" and level != step["level"]]
        if road:
            out += [f"## {w['road']}", w["roadlead"], "\n".join(f"- **{label(level)} · {name(level)}**: {cell(lead['levels'][level]['ask'])}" for level in road)]
    else:
        out.append(w["final"])
    out.append(f"## {opinion.WORDS[language]['advice']}")
    out += [opinion.show(row, number, language) for number, row in enumerate(opinion.advice(lead["advice"], None, w["title"]), 1)]
    table = [w["fivehead"], "| --- | --- | --- |"]
    for text, row in zip(FIVE[language], lead["five"]):
        answered = f"{cell(row['answer'])} {quote(row['quote'], language)}" if row["answer"].strip() else w["open"]
        table.append(f"| {text} | {answered} | {cell(row['ask'])} |")
    out += [f"## {w['five']}", "\n".join(table)]
    table = [w["levelhead"], "| --- | --- | --- | --- |"]
    for level in ROMAN:
        row = lead["levels"][level]
        yes = row["answer"] == "yes"
        grows = (cell(row.get("from")) or w["beside"]) if yes and level != "I" else ""
        table.append(f"| **{label(level)} · {name(level)}**<br>{names[place[level]][1]} | {w['yes' if yes else 'no']} | {passage(row)} | {grows} |")
    out += [f"## {w['levels']}", "\n".join(table), f"**{w['where']}**", end(lead["stop"]), "> " + cell(lead["stop"]["quote"])]
    table = [w["eighthead"], "| --- | --- | --- | --- |"]
    for text, (number, row) in zip(EIGHT[language], sorted(lead["questions"].items())):
        table.append(f"| {number} | {text} | {w[row['answer']]} | {passage(row)} |")
    out += [f"## {w['eight']}", "\n".join(table)]
    if lead["outside"].strip():
        out += [f"**{w['outside']}**", cell(lead["outside"])]
    table = [w["nearhead"], "| --- | --- | --- |"]
    for row in lead["nearest"]:
        table.append(f"| {cell(ideas[row['id']]['work'])} | {cell(row['shares'])} | {cell(row['lacks'])} |")
    out += [f"## {w['near']}", "\n".join(table)]
    for entry in others:
        out.append(f"## {w['second']}")
        lines = [f"- **{label(level)} · {name(level)}**: {w[entry['levels'][level]['answer']]}. {passage(entry['levels'][level])}"
                 for level in ROMAN if entry["levels"][level]["answer"] != lead["levels"][level]["answer"]]
        lines += [f"- **{number}**: {w[row['answer']]}. {passage(row)}" for number, row in sorted(entry["questions"].items())
                  if row["answer"] != lead["questions"][number]["answer"]]
        if "audit" in lead:
            lines += desk_audit.other(entry, lead, language, cell)
        if "whole" in lead:
            lines += desk_whole.other(entry["whole"], lead["whole"], language, cell)
        if entry["stop"]["level"] != lead["stop"]["level"] or entry["stop"]["reason"] != lead["stop"]["reason"]:
            lines.append(f"- {end(entry['stop'])} {cell(entry['stop']['why'])}")
        out.append("\n".join(lines) or w["same"])
        out.append(f"### {w['other']}: {opinion.WORDS[language]['advice']}")
        out += [opinion.show(row, number, language) for number, row in enumerate(opinion.advice(entry["advice"], None, w["title"]), 1)]
        if entry["next"]:
            out.append(f"**{w['next']} · {label(entry['next']['level'])}**: {cell(entry['next']['question'])} {cell(entry['next']['evidence'])}")
    return "\n\n".join(out) + "\n"
