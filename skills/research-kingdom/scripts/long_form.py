"""Design or review a thesis or a book that grows out of several studies. No model calls.

card   locks the studies (and the manuscript, when there is one) and writes the empty record.
check  verifies the quotations and the rules and writes the report beside the record.
       Exit 0: the whole is derived and written, and two fresh readers confirm it. 1: something remains. 2: the record is faulty.
"""
import argparse
import json
from pathlib import Path
import sys

import agent_review
import narrative
from chair_quotes import manuscript_paragraphs
from desk_report import FIVE, LEVELS as NAMES, ROMAN, cell, quote as marked
from institute_scores import plain, quoted
from taste_desk import LEVELS, chain, rows, said

PROTOCOL = "research-kingdom/long-form/1"
FORMS = ("thesis", "monograph")
STATES = ("WRITTEN", "READY", "OPEN")
WORK = ("question", "evidence", "right", "wrong")
JOIN = ("leaves", "first", "second", "question", "carries", "means_from", "means_to", "back")
KINDS = {"FACT": True, "REGULARITY": True, "DERIVED": True, "CONDITIONAL": True, "EXPLORATORY": False, "FAILED": False}  # may it be a premise?
BOUND = ("REGULARITY", "DERIVED", "CONDITIONAL")  # these hold only within a range or under conditions, and `under` names them
EFFECTS = ("SUPPORTS", "DEEPENS", "LIMITS", "CORRECTS", "OVERTURNS")
WORDS = {
    "en": dict(
        title="Report on the whole work", thesis="Thesis", monograph="Scholarly book", puzzle="The puzzle", whole="What only the whole proves",
        WHOLE="The whole is derived and written, and two fresh readers followed it. Its truth is for the review to judge.",
        READ="The whole is derived and written. Two fresh readers still have to follow it without help.", WRITE="The material for every step exists. The marked reasoning still has to be written.",
        RESEARCH="The whole does not hold yet. New research has to close at least one step.",
        first="Do this first", firstlead="{}. {} later step(s) rest on it.", lastlead="{}. This is the last step, and all the others serve it.", sidelead="{}. This is a side branch. No later step rests on it.", none="No step is waiting for research.",
        system="The system", solid="A solid arrow is carried by a study. A dashed arrow is carried by none.", circle="The system acts back on itself: {}.",
        halfcircle="This circle closes only through an arrow that no study carries: {}.", line="No outcome acts back on what came before it. The work describes a line of causes and no system yet.",
        apart="The drawing falls into {} parts that nothing connects. This is more than one work.", bare="Arrows without a study", idle="Studies that carry no arrow: {}. Give each one a task, or leave it out.",
        studies="The studies", studyhead="| Study | What it establishes | What it cannot say alone | What the whole loses without it | If its finding falls, these fall |",
        nothing="**nothing in the final proposition**", own="It carries a claim of its own.", FACT="observed fact", REGULARITY="regularity", DERIVED="derived result", CONDITIONAL="conditional inference", EXPLORATORY="exploratory, opens questions only", FAILED="prediction that failed, corrects the theory only",
        SUPPORTS="supports it", DEEPENS="deepens it", LIMITS="limits it", CORRECTS="corrects it", OVERTURNS="overturns it", nofall="nothing", tested="How it was tested", above="This is the step described at the beginning of the report.",
        change="Sentences of the manuscript that have to change", why="Why", to="What it should say",
        rival="The strongest other account of everything", against="What tells the two apart", gain="What someone who knows every study still learns", joins="The joins", join="From {} to {}", WRITTEN="derived in the manuscript", READY="can be written with the studies at hand", OPEN="needs new research",
        loose="No join leads to or from {}. If these studies meet the others only in the final steps, say why the reader needs them there.", side="side branch",
        leaves="What the earlier result leaves open", explain="Two explanations that both still fit it", question="The question that this forces", carries="What is carried across", means="It means in {}: {} In {}: {}",
        answer="How the next study decides", back="What this does to the earlier result, and what the two show together", passage="Passage",
        evidence="What would answer it", right="If the explanation is right, one will see", wrong="If it is wrong, one will see, and this teaches",
        chain="The steps of the final proposition", order="Order", fixed="The order of the studies is fixed by the joins.", free="{} do not rest on each other and could change places. Present them as a comparison, and say why the reader meets them in this order.",
        shared="Counted once", sharedlead="These studies use the same evidence, so together they are one witness: ", levels="The twelve levels of the whole",
        climb="The whole climbs to level {}. The best study alone climbs to {}.", nolevel="no level", same="**Joined together, the studies climb no higher than the best of them alone.**", levelhead="| Level | Study | Passage, or what is missing | How it grows out of the levels before |",
        five="Five questions to the whole", fivehead="| Question | What the whole answers | What it should ask next |", open="open",
        form_thesis="What is defended", form_monograph="What the reader understands", provision="| Claim | Studies | Stage |", ACHIEVED="achieved", TARGET="still a target",
        reader="| After | The reader believed | The reader now sees |", readers="Two fresh readers",
        noreaders="Not done yet. Give one fresh reader the puzzle of the whole and one earlier result at a time, and ask for the next question. Give another the chapters in a shuffled order and ask for the right one.",
        asked="{} → {}: the reader asked “{}”", arrived="and arrived at the same question.", missed="and did not arrive at the author's question. The join is not derived yet.",
        good="The second reader restored an order that fits all joins.", bad="The second reader placed {} before {}. The text does not show why the order has to be the other way round."),
    "zh-Hant": dict(
        title="整體作品報告", thesis="學位論文", monograph="學術著作", puzzle="要解開的謎", whole="只有整部作品才能證明的命題",
        WHOLE="整體命題已經推導並寫成，兩位新讀者也讀得通。它是否為真，由評審判斷。",
        READ="整體命題已經推導並寫成，還需要兩位新讀者在沒有提示的情況下讀通它。", WRITE="每一步的材料都已具備，標出的推理還需要寫出來。",
        RESEARCH="整體命題還不能成立，至少有一步需要新的研究。",
        first="最先要做的事", firstlead="{}。後面有 {} 步依賴它。", lastlead="{}。這是最後一步，其餘各步都為它服務。", sidelead="{}。這是一條支線，後面沒有任何一步依賴它。", none="沒有任何一步在等待新的研究。",
        system="整個系統", solid="實線由某一項研究支撐，虛線還沒有任何研究支撐。", circle="結果會反過來改變起點：{}。",
        halfcircle="這個循環要靠一條還沒有研究支撐的箭頭才能閉合：{}。", line="沒有任何結果反過來影響前面的環節。目前寫的是一條因果鏈，還不是一個系統。",
        apart="這張圖分成互不相連的 {} 塊，所以這不只是一部作品。", bare="還沒有研究支撐的箭頭", idle="沒有支撐任何箭頭的研究：{}。請給它一項任務，或者不收入本書。",
        studies="各項研究", studyhead="| 研究 | 它證明了什麼 | 它單獨說不出什麼 | 刪去它，整體失去什麼 | 它的發現若被推翻，哪些隨之失效 |",
        nothing="**整體命題不受影響**", own="它支撐一條自己的論點。", FACT="觀察到的事實", REGULARITY="經驗規律", DERIVED="推導出的命題", CONDITIONAL="有條件的推論", EXPLORATORY="探索性發現，只能用來提出問題", FAILED="未通過檢驗的預測，只能用來修正理論",
        SUPPORTS="支持它", DEEPENS="深化它", LIMITS="限制它", CORRECTS="修正它", OVERTURNS="推翻它", nofall="沒有", tested="怎樣檢驗過", above="就是報告開頭說的那一步。",
        change="書稿中必須修改的句子", why="原因", to="應該說明什麼",
        rival="能解釋全部現象的最強對手理論", against="什麼證據能分辨兩者", gain="讀過每一篇的人還能學到什麼", joins="每一次連接", join="從 {} 到 {}", WRITTEN="書稿中已經推導", READY="現有研究足以寫出", OPEN="需要新的研究",
        loose="沒有任何連接通向或來自 {}。如果它們只在最後的推導裡才與其他研究相遇，請說明讀者為什麼在那裡需要它們。", side="可有可無的分支",
        leaves="前一項結果留下了什麼", explain="仍然說得通的兩種解釋", question="因此必須追問", carries="哪個概念跨到下一項研究", means="它在 {} 裡指：{} 在 {} 裡指：{}",
        answer="後一項研究怎樣作出判斷", back="它怎樣改變前一項結果，兩項合起來說明了什麼", passage="原文",
        evidence="用什麼來回答", right="如果解釋正確，會看到", wrong="如果解釋錯誤，會看到什麼，又能學到什麼",
        chain="推出最終命題的步驟", order="次序", fixed="各項研究的先後由連接關係決定，不能調換。", free="{} 互不依賴，可以調換。請寫成並列比較，並說明為什麼讓讀者按這個次序讀。",
        shared="只能算一次的證據", sharedlead="這些研究用了同一份證據，合起來只是一位證人：", levels="整部作品的十二個研究層次",
        climb="整部作品走到第 {} 層；最好的單項研究獨自走到第 {} 層。", nolevel="零", same="**連接起來以後，並沒有比最好的單項研究走得更深。**", levelhead="| 層次 | 研究 | 原文，或所缺的內容 | 怎樣從前面的層次遞進而來 |",
        five="向整部作品提出的五個問題", fivehead="| 問題 | 整部作品已經回答的 | 接下來應該問的 |", open="尚未回答",
        form_thesis="要答辯的論點", form_monograph="讀者的理解怎樣改變", provision="| 論點 | 依據的研究 | 階段 |", ACHIEVED="已取得", TARGET="仍是目標",
        reader="| 讀完 | 讀者原來相信 | 讀者現在看到 |", readers="兩位新讀者的測試",
        noreaders="尚未進行。請把全書的謎告訴一位新讀者，每次只給一項前面的結果，請他說出下一個必須問的問題；再請另一位把打亂的章節排回次序。",
        asked="{} → {}：讀者問的是「{}」", arrived="與作者的問題相同。", missed="沒有想到作者的問題，所以這次連接還沒有推導出來。",
        good="第二位讀者排出的次序符合所有連接。", bad="第二位讀者把 {} 排在 {} 前面。文字還沒有說明為什麼次序必須相反。")}


def card(form, studies, manuscript=None, language="en"):
    """`studies` holds (id, path) in reading order."""
    ids = [name for name, _ in studies]
    record = {"protocol": PROTOCOL, "form": form, "language": language, "manuscript": agent_review.descriptor(manuscript) if manuscript else None, "puzzle": "",
              "system": [{"from": "", "to": "", "says": "", "study": "", "quote": "", "ask": ""}],
              "studies": [{"id": name, "source": agent_review.descriptor(path), "finding": "", "kind": "", "under": "", "quote": "", "evidence": [], "alone": "", "without": ""} for name, path in studies],
              "joins": [{"from": a, "to": b, **{name: "" for name in JOIN}, "effect": "", "needed": True, "status": "", "answer": "", "quote": "", "written": "", "work": {name: "" for name in WORK}} for a, b in zip(ids, ids[1:])],
              "whole": {"proposition": "", "gain": "", "rival": "", "against": "", "tested": "", "steps": [{"studies": [], "says": ""}], "status": "", "written": "", "work": {name: "" for name in WORK}},
              "levels": {level: {"answer": "", "studies": [], "quote": "", "from": "", "missing": ""} for level in LEVELS},
              "changes": [{"quote": "", "why": "", "to": ""}] if manuscript else [], "five": [{"answer": "", "ask": ""} for _ in range(5)], "readers": {"next": [], "order": []}}
    if form == "thesis":
        record["provisions"] = [{"claim": "", "studies": [], "stage": ""}]
    else:
        record["reader"] = [{"after": name, "before": "", "now": ""} for name in ids]
    return record


def reached(starts, edges):
    """Everything that can be reached from `starts` along the pairs in `edges`."""
    seen, todo = set(), list(starts)
    while todo:
        here = todo.pop()
        for a, b in edges:
            if a == here and b not in seen:
                seen.add(b)
                todo.append(b)
    return seen


def circle(edges):
    """Return one shortest closed walk through the pairs, or nothing."""
    best = []
    for start, step in edges:
        paths, seen = [[start, step]], {step}
        while paths:
            path = paths.pop(0)
            if path[-1] == start:
                if not best or len(path) < len(best):
                    best = path
                break
            for a, b in edges:
                if a == path[-1] and (b == start or b not in seen):
                    seen.add(b)
                    paths.append(path + [b])
    return best


def reader(path):
    paragraphs = manuscript_paragraphs(Path(path))
    if paragraphs is None:
        raise ValueError(f"The text of {Path(path).name} cannot be read. Supply Word, Markdown or plain text.")
    return plain(" ".join(paragraphs))


def check(record, folder):
    """Apply the rules to a filled record and return what follows from them."""
    if not isinstance(record, dict) or record.get("protocol") != PROTOCOL or record.get("form") not in FORMS or record.get("language") not in WORDS:
        raise ValueError("Use the record that `long_form.py card` writes, with the form thesis or monograph.")
    said(record, "puzzle", "The record")
    texts, order, evidence, idle = {}, [], {}, []
    for row in rows(record, "studies", "The record"):
        name = said(row, "id", "Every study")
        if name in texts:
            raise ValueError(f"Two studies are called {name}.")
        path, _ = agent_review.quality_file(row.get("source"), folder)
        texts[name] = reader(path)
        order.append(name)
        said(row, "finding", name)
        said(row, "alone", name)
        if row.get("kind") not in KINDS:
            raise ValueError(f"{name}: `kind` is one of {', '.join(KINDS)}.")
        if row["kind"] in BOUND:
            said(row, "under", f"{name} holds only within a range or under conditions and")
        found(row.get("quote"), texts[name], name)
        if not isinstance(row.get("without"), str) or not isinstance(row.get("evidence"), list) or not row["evidence"]:
            raise ValueError(f"{name} needs `without`, which stays empty when the whole loses nothing, and the list `evidence` of its data, cases or proofs.")
        for item in {plain(str(item)).casefold(): str(item) for item in row["evidence"]}.items():
            evidence.setdefault(item[0], (item[1], []))[1].append(name)
    if len(order) < 2:
        raise ValueError("A whole needs at least two studies.")
    book = None
    if record.get("manuscript"):
        path, _ = agent_review.quality_file(record["manuscript"], folder)
        book = reader(path)

    arrows, carried = [], []
    for row in rows(record, "system", "The record"):
        a, b = said(row, "from", "Every arrow"), said(row, "to", "Every arrow")
        where = f"Arrow {a} → {b}"
        said(row, "says", where)
        arrows.append((a, b))
        if row.get("study"):
            known([row["study"]], texts, where)
            found(row.get("quote"), texts[row["study"]], where)
            carried.append((a, b))
        else:
            said(row, "ask", f"{where} is carried by no study and")
    if not arrows:
        raise ValueError("Draw the system first.")
    idle = [name for name in order if name not in {row.get("study") for row in record["system"]}]
    both, blocks, left = arrows + [(b, a) for a, b in arrows], 0, {place for pair in arrows for place in pair}
    while left:
        blocks, start = blocks + 1, min(left)
        left -= {start} | reached([start], both)

    joins, asked, optional = [], set(), []
    for row in rows(record, "joins", "The record"):
        known([row.get("from"), row.get("to")], texts, "A join")
        a, b = row["from"], row["to"]
        where = f"Join {a} → {b}"
        if order.index(a) >= order.index(b):
            raise ValueError(f"{where} runs against the reading order. What a later result does to an earlier one belongs in `back` or in the system.")
        for name in JOIN:
            said(row, name, where)
        if plain(row["first"]).casefold() == plain(row["second"]).casefold():
            raise ValueError(f"{where} needs two different explanations. If only one fits the earlier result, no question is open and no join is needed.")
        if row.get("effect") not in EFFECTS:
            raise ValueError(f"{where}: `effect` is one of {', '.join(EFFECTS)}. It says what the next study does to the earlier result.")
        question = plain(row["question"]).casefold()
        if not question.endswith("?") or question in asked:
            raise ValueError(f"{where} needs a question of its own.")
        asked.add(question)
        state(row, book, where)
        if row["status"] != "OPEN":
            said(row, "answer", where)
            found(row.get("quote"), texts[b], f"{where}, the deciding passage of {b}")
        if type(row.get("needed")) is not bool:
            raise ValueError(f"{where}: `needed` is true when {b} cannot stand without {a}, and false for a useful side branch.")
        (joins if row["needed"] else optional).append((a, b))
    if len(set(joins + optional)) != len(joins + optional):
        raise ValueError("Two joins connect the same studies. Write one.")

    whole = record.get("whole")
    proposition = plain(said(whole, "proposition", "The whole")).casefold()
    for name in ("gain", "rival", "against", "tested"):
        said(whole, name, "The whole")
    for row in record["studies"]:
        if plain(row["finding"]).casefold() == proposition:
            raise ValueError(f"{row['id']} already says what the whole proves. The whole needs a proposition of its own.")
    used = set()
    for number, step in enumerate(rows(whole, "steps", "The whole"), 1):
        said(step, "says", f"Step {number} of the whole")
        if not isinstance(step.get("studies"), list):
            raise ValueError(f"Step {number} names the list `studies`, which stays empty for a step of pure reasoning.")
        known(step["studies"], texts, f"Step {number}")
        used |= set(step["studies"])
    for row in record["studies"]:
        if row["id"] in used and not KINDS[row["kind"]]:
            raise ValueError(f"{row['id']} is {row['kind']}. It can open a question or correct a theory. It cannot carry a step of the final proposition.")
    if len(used) < 2:
        raise ValueError("The final proposition rests on fewer than two studies, so it is no result of the whole.")
    state(whole, book, "The whole")
    for row in record["studies"]:
        if bool(row["without"].strip()) != (row["id"] in used or row["id"] in {a for a, b in joins if b in used or reached([b], joins) & used}):
            raise ValueError(f"{row['id']}: `without` and the steps of the whole disagree. A study that the whole rests on names what is lost, and any other study leaves `without` empty.")

    falls = {name: [b for b in order if b in reached([name], joins)] + ["whole"] * bool(({name} | reached([name], joins)) & used) for name in order}
    waiting = []
    for row in record["joins"]:
        if row["status"] == "OPEN":
            rests = {row["to"]} | reached([row["to"]], joins) if row["needed"] else set()
            waiting.append((len(rests) + bool(rests & used), row))
    if whole["status"] == "OPEN":
        waiting.append((0, whole))
    waiting.sort(key=lambda pair: (-pair[0], pair[1] is not whole))
    once([row["written"] for row in record["joins"] + [whole] if row["status"] == "WRITTEN"], "Two joins")
    states = [row["status"] for row in record["joins"]] + [whole["status"]]
    decision = "RESEARCH" if "OPEN" in states else "WRITE" if "READY" in states else "READ"
    readers = fresh(record.get("readers"), joins + optional, joins, order)
    if decision == "READ" and readers["passed"]:
        decision = "WHOLE"
    changes = rows(record, "changes", "The record")
    if book is not None and decision in ("RESEARCH", "WRITE") and not changes:
        raise ValueError("The manuscript does not carry the whole yet, so `changes` names at least one of its sentences that has to change.")
    for row in changes:
        found(row.get("quote"), book or "", "A sentence that has to change")
        said(row, "why", "A sentence that has to change")
        said(row, "to", "A sentence that has to change")

    levels = record.get("levels")
    if not isinstance(levels, dict) or set(levels) != set(LEVELS):
        raise ValueError("Answer the twelve levels I to XII for the whole.")
    for level in LEVELS:
        row, where = levels[level], f"Level {level}"
        if not isinstance(row, dict) or row.get("answer") not in ("yes", "no"):
            raise ValueError(f"{where}: answer yes or no.")
        if row["answer"] == "no":
            said(row, "missing", where)
            continue
        if not isinstance(row.get("studies"), list) or not isinstance(row.get("from"), str):
            raise ValueError(f"{where} needs `from` and the list `studies`, which stays empty when only the joined text reaches the level.")
        known(row["studies"], texts, where)
        if not row["studies"] and book is None:
            raise ValueError(f"{where} names neither a study nor a manuscript that contains it.")
        found(row.get("quote"), "\n".join([texts[name] for name in row["studies"]] or [book]), where)
    once([row["quote"] for row in levels.values() if row["answer"] == "yes"], "Two levels")
    alone = {name: chain({level: {**row, "answer": "yes" if row["answer"] == "yes" and name in row["studies"] else "no"} for level, row in levels.items()}) for name in order}
    five = rows(record, "five", "The record")
    if len(five) != 5:
        raise ValueError("Answer the five questions for the whole.")
    for number, row in enumerate(five, 1):
        said(row, "ask", f"Question {number} of the five")
        if not isinstance(row.get("answer"), str):
            raise ValueError(f"Question {number} of the five needs `answer`, which stays empty when it is open.")
    if record["form"] == "thesis":
        for row in rows(record, "provisions", "A thesis") or [None]:
            claim = said(row, "claim", "Every claim to be defended")
            known(row.get("studies") or [None], texts, claim)
            if row.get("stage") not in ("ACHIEVED", "TARGET"):
                raise ValueError(f"{claim}: the stage is ACHIEVED or TARGET.")
    else:
        for row in rows(record, "reader", "A book"):
            known([row.get("after")], texts, "The reader")
            if plain(said(row, "before", "The reader")) == plain(said(row, "now", "The reader")):
                raise ValueError(f"After {row['after']} the reader has learnt nothing.")
    comparison = narrative.audit(record, book) if "narrative" in record else None
    return {"comparison": comparison, "decision": decision, "waiting": waiting, "idle": idle, "blocks": blocks, "circle": circle(carried), "halfcircle": circle(arrows), "bare": [row for row in record["system"] if not row.get("study")],
            "loose": [name for name in order if name not in {end for pair in joins + optional for end in pair}], "free": [(a, b) for n, a in enumerate(order) for b in order[n + 1:] if b not in reached([a], joins + optional)], "shared": [pair for pair in evidence.values() if len(pair[1]) > 1],
            "falls": falls, "top": chain(levels), "alone": max(alone.values()), "readers": readers}


def known(names, texts, where):
    for name in names:
        if name not in texts:
            raise ValueError(f"{where} names no study of this record: {name!r}")


def once(quotes, where):
    """One sentence cannot prove everything."""
    if len({plain(text) for text in quotes}) != len(quotes):
        raise ValueError(f"{where} rest on the same sentence. Each needs a passage of its own.")


def found(quote, text, where):
    if not isinstance(quote, str) or not quoted(quote, text):
        raise ValueError(f"{where}: this passage does not stand in the source: {quote!r}")


def state(row, book, where):
    """WRITTEN stands in the manuscript, READY can be written from the studies, OPEN needs new research."""
    if row.get("status") not in STATES:
        raise ValueError(f"{where}: `status` is one of {', '.join(STATES)}.")
    if row["status"] == "WRITTEN":
        if book is None:
            raise ValueError(f"{where} is WRITTEN, but the record has no manuscript.")
        found(row.get("written"), book, f"{where}, the author's own reasoning")
    if row["status"] == "OPEN":
        for name in WORK:
            said(row.get("work"), name, f"{where}, open work")


def fresh(row, every, joins, order):
    """What the two fresh readers found. Both tests may still be missing."""
    row = row or {}
    questions = rows(row, "next", "The first reader") if row.get("next") else []
    for entry in questions:
        if (entry.get("from"), entry.get("to")) not in every or type(entry.get("same")) is not bool:
            raise ValueError("The first reader answers for a join with `from`, `to`, `asked` and `same`, which is true or false.")
        said(entry, "asked", "The first reader")
    placed = row.get("order") or []
    if placed and sorted(placed) != sorted(order):
        raise ValueError("The second reader places every study once.")
    wrong = [(b, a) for a, b in joins if placed and placed.index(a) > placed.index(b)]
    met = {(entry["from"], entry["to"]) for entry in questions if entry["same"]}
    return {"next": questions, "order": placed, "wrong": wrong, "passed": bool(placed) and not wrong and set(joins) <= met}


def render(record, result):
    """Return the whole report as Markdown."""
    language = record["language"]
    w, names, comma = WORDS[language], NAMES[language], "、" if language == "zh-Hant" else ", "
    label = lambda place: (ROMAN[LEVELS[place - 1]] if language == "zh-Hant" else LEVELS[place - 1]) if place else w["nolevel"]
    join = lambda row: w["join"].format(row["from"], row["to"]) if "from" in row else w["whole"]
    points = lambda row, keys: "\n".join(f"- **{w[key]}**: {cell(row[key])}" for key in keys)
    out = [f"# {w['title']}", f"**{w[record['form']]}. {w[result['decision']]}**" if language == "en" else f"**{w[record['form']]}：{w[result['decision']]}**",
           f"## {w['puzzle']}", cell(record["puzzle"]), f"## {w['whole']}", f"**{cell(record['whole']['proposition'])}**", points(record["whole"], ("gain", "rival", "against", "tested")), f"## {w['first']}"]
    if result["waiting"]:
        count, row = result["waiting"][0]
        out += [w["firstlead" if count else "lastlead" if row is record["whole"] else "sidelead"].format(join(row), count), points(row["work"], WORK)]
    else:
        out.append(w["none"])
    if record["changes"]:
        out += [f"## {w['change']}", "\n\n".join(f"> {cell(row['quote'])}\n\n{points(row, ('why', 'to'))}" for row in record["changes"])]
    places = {}
    for row in record["system"]:
        for place in (row["from"], row["to"]):
            places.setdefault(place, f"N{len(places) + 1}")
    clean = lambda text: cell(text).replace('"', "'")
    drawing = ["```mermaid", "flowchart TD"] + [f'    {mark}["{clean(place)}"]' for place, mark in places.items()]
    drawing += [f'    {places[row["from"]]} {"-->" if row.get("study") else "-.->"}|"{clean(row.get("study") or "?")}"| {places[row["to"]]}' for row in record["system"]]
    walk = lambda path: " → ".join(path)
    out += [f"## {w['system']}", "\n".join(drawing + ["```"]), w["solid"],
            w["circle"].format(walk(result["circle"])) if result["circle"] else w["halfcircle"].format(walk(result["halfcircle"])) if result["halfcircle"] else w["line"],
            "\n".join(f"- **{cell(row['from'])} → {cell(row['to'])}** ({row.get('study') or '?'}): {cell(row['says'])}" for row in record["system"])]
    if result["blocks"] > 1:
        out.append(w["apart"].format(result["blocks"]))
    if result["idle"]:
        out.append(w["idle"].format(comma.join(result["idle"])))
    if result["bare"]:
        out += [f"**{w['bare']}**", "\n".join(f"- {cell(row['from'])} → {cell(row['to'])}: {cell(row['ask'])}" for row in result["bare"])]
    claimed = {name for row in record.get("provisions") or [] for name in row["studies"]}
    out += [f"## {w['studies']}", "\n".join([w["studyhead"], "| --- | --- | --- | --- | --- |"] + [
        f"| **{row['id']}** | {cell(row['finding'])}<br>**{w[row['kind']]}** {cell(row['under'])}<br>{marked(row['quote'], language)} | {cell(row['alone'])} | {cell(row['without']) or w['nothing'] + (' ' + w['own'] if row['id'] in claimed else '')} | "
        f"{comma.join(w['whole'] if name == 'whole' else name for name in result['falls'][row['id']]) or w['nofall']} |" for row in record["studies"]])]
    if result["shared"]:
        out += [f"**{w['shared']}**", "\n".join(f"- {w['sharedlead']}{comma.join(users)} ({cell(item)})" for item, users in result["shared"])]
    out.append(f"## {w['joins']}")
    if result["loose"]:
        out.append(w["loose"].format(comma.join(result["loose"])))
    for row in record["joins"]:
        out += [f"### {join(row)}: {w[row['status']]}" + ("" if row["needed"] else f" ({w['side']})"), "\n".join([f"- **{w['leaves']}**: {cell(row['leaves'])}", f"- **{w['explain']}**: (1) {cell(row['first'])} (2) {cell(row['second'])}",
                                                                 f"- **{w['question']}**: {cell(row['question'])}", f"- **{w['carries']}**: {cell(row['carries'])}\n- {w['means'].format(row['from'], cell(row['means_from']), row['to'], cell(row['means_to']))}"])]
        if row["status"] == "OPEN":
            out.append(w["above"] if row is result["waiting"][0][1] else points(row["work"], WORK[1:]))
        else:
            out += [f"- **{w['answer']}**: {cell(row['answer'])}\n- **{w['passage']}** ({row['to']}): {marked(row['quote'], language)}"]
        if row["status"] == "WRITTEN":
            out.append("> " + cell(row["written"]))
        out.append(f"- **{w['back']} ({w[row['effect']]})**: {cell(row['back'])}")
    out += [f"### {w['chain']}: {w[record['whole']['status']]}", "\n".join(
        f"{number}. {cell(step['says'])}" + (f" ({comma.join(step['studies'])})" if step["studies"] else "") for number, step in enumerate(record["whole"]["steps"], 1))]
    if record["whole"]["status"] == "WRITTEN":
        out.append("> " + cell(record["whole"]["written"]))
    elif record["whole"]["status"] == "OPEN":
        out.append(w["above"] if record["whole"] is result["waiting"][0][1] else points(record["whole"]["work"], WORK))
    out += [f"## {w['order']}", w["free"].format(comma.join(f"{a} / {b}" for a, b in result["free"])) if result["free"] else w["fixed"]]
    test = result["readers"]
    out.append(f"## {w['readers']}")
    if test["next"]:
        out.append("\n".join(f"- {w['asked'].format(row['from'], row['to'], cell(row['asked']))} {w['arrived' if row['same'] else 'missed']}" for row in test["next"]))
    if test["order"]:
        out.append("\n".join(f"- {w['bad'].format(b, a)}" for b, a in test["wrong"]) or w["good"])
    if not test["next"] or not test["order"]:
        out.append(w["noreaders"])
    if record["form"] == "thesis":
        table = [w["provision"], "| --- | --- | --- |"] + [f"| {cell(row['claim'])} | {comma.join(row['studies'])} | {w[row['stage']]} |" for row in record["provisions"]]
    else:
        table = [w["reader"], "| --- | --- | --- |"] + [f"| {row['after']} | {cell(row['before'])} | {cell(row['now'])} |" for row in record["reader"]]
    out += [f"## {w['form_' + record['form']]}", "\n".join(table)]
    out += [f"## {w['levels']}", w["climb"].format(label(result["top"]), label(result["alone"]))]
    if result["top"] <= result["alone"]:
        out.append(w["same"])
    table = [w["levelhead"], "| --- | --- | --- | --- |"]
    for place, level in enumerate(LEVELS, 1):
        row = record["levels"][level]
        yes = row["answer"] == "yes"
        table.append(f"| **{label(place)} · {names[place - 1][0]}**<br>{names[place - 1][1]} | {comma.join(row['studies']) or w['whole'] if yes else ''} | {marked(row['quote'], language) if yes else cell(row['missing'])} | {cell(row['from']) if yes else ''} |")
    out.append("\n".join(table))
    out += [f"## {w['five']}", "\n".join([w["fivehead"], "| --- | --- | --- |"] + [
        f"| {text} | {cell(row['answer']) or w['open']} | {cell(row['ask'])} |" for text, row in zip(FIVE[language], record["five"])])]
    out.append(narrative.report(record, result.get("comparison")))
    return "\n\n".join(out) + "\n"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest="action", required=True)
    make = actions.add_parser("card")
    make.add_argument("form", choices=FORMS)
    make.add_argument("--study", action="append", required=True, metavar="ID=FILE", help="one earlier study, in reading order. Repeat it.")
    make.add_argument("--manuscript", type=Path, help="the thesis or the book, as far as it is written")
    make.add_argument("--out", type=Path, required=True)
    make.add_argument("--language", choices=tuple(WORDS), default="en", help="the language of the report")
    make.add_argument("--chapters", type=int, help="number of chapters for the narrative comparison")
    make.add_argument("--primary", help="same-form atlas ID")
    make.add_argument("--contrast", help="second atlas ID")
    verify = actions.add_parser("check")
    verify.add_argument("--require-map", action="store_true", help="require chapter comparison as well as study checks")
    verify.add_argument("record", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "card":
            studies = [item.partition("=") for item in args.study]
            if not all(name and path for name, _, path in studies):
                raise ValueError("Name every study as ID=FILE.")
            record = card(args.form, [(name, Path(path)) for name, _, path in studies], args.manuscript, args.language)
            if any(arg is not None for arg in (args.chapters, args.primary, args.contrast)):
                record["narrative"] = narrative.template(args.form, args.chapters, args.primary, args.contrast)
            with args.out.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(record, stream, ensure_ascii=False, indent=2)
            print(args.out)
            return 0
        record = json.loads(args.record.read_text(encoding="utf-8-sig"))
        if args.require_map and "narrative" not in record:
            raise ValueError("Chapter comparison pending. Add the narrative map to the record.")
        result = check(record, args.record.resolve().parent)
        out = args.record.with_suffix(".report.md")
        out.write_text(render(record, result), encoding="utf-8", newline="\n")
        print(f"{result['decision']} | {WORDS['en'][result['decision']]}\n{out}")
        return int(result["decision"] != "WHOLE")
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
