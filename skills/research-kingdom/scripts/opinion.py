"""The opinion and the independent advice of every editor and every institute. No model calls."""

from institute_scores import plain, quoted

POLICY = "research-kingdom/independent-opinion/1"
KINDS = ("TEXT", "RESEARCH")
FIELDS = ("where", "problem", "why", "do", "done")
MOST = 5
ADVICE = {"kind": "", **{name: "" for name in FIELDS}, "quote": ""}
WORDS = {
    "en": dict(title="Opinions of the three institutes", lead="Each institute read the work alone, wrote its opinion before it saw the others, and answers only its own question.",
               academic=("Scientific Assessment", "Can a careful reader rely on the central claim?"),
               taste=("Economic Thought and Scholarly Taste", "Does the reader understand better how the world runs?"),
               output=("Research Advancement", "What is known or possible now that was not before?"),
               score="Score", state="Status", view="Opinion", stands="What stands and should be kept", advice="Advice", passage="Passage", TEXT="can be done with the material at hand",
               RESEARCH="needs new research", where="Place", problem="What is missing or wrong", why="Why it matters", do="What to do", done="It is done when",
               shared="Raised by more than one institute", sharedlead="These passages were named by institutes that had not seen each other's reports. Look at them first."),
    "zh-Hant": dict(title="三個學院的審閱意見", lead="每個學院各自獨立審讀，在看到其他學院的報告之前寫下意見，並且只回答自己的問題。",
                    academic=("科學評定院", "細心的讀者能不能信賴論文的核心結論？"), taste=("經濟思想與學術品味院", "讀者讀完以後，是不是更懂得世界怎樣運行？"),
                    output=("研究推進院", "有什麼是以前不知道、做不到，而現在知道或做得到的？"),
                    score="分數", state="狀態", view="審閱意見", stands="已經站得住、應當保留的部分", advice="修改建議", passage="原文", TEXT="用現有材料就能做到", RESEARCH="需要新的研究",
                    where="位置", problem="缺少或錯誤的地方", why="為什麼重要", do="怎樣修改", done="做到什麼程度才算完成",
                    shared="不只一個學院指出的地方", sharedlead="這些段落由互相沒有看過報告的學院各自指出，應當最先處理。")}


def said(row, name, where):
    value = row.get(name) if isinstance(row, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} needs `{name}`.")
    return " ".join(value.split())


def passage(row, text, where):
    """The passage has to stand in the manuscript. Without a readable text it stays unverified."""
    value = said(row, "quote", where)
    if text is not None and not quoted(value, text):
        raise ValueError(f"{where}: this passage does not stand in the manuscript: {value!r}")
    return value


def advice(rows, text, where):
    """Return one to five pieces of advice in the order in which the author should take them up."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= MOST:
        raise ValueError(f"{where} gives one to {MOST} pieces of advice, the most important first.")
    checked = []
    for number, row in enumerate(rows, 1):
        place = f"{where}, advice {number}"
        if not isinstance(row, dict) or row.get("kind") not in KINDS:
            raise ValueError(f"{place}: `kind` is TEXT when the material at hand is enough and RESEARCH when it is not.")
        checked.append({"kind": row["kind"], **{name: said(row, name, place) for name in FIELDS}, "quote": passage(row, text, place)})
    if len({row["do"].casefold() for row in checked}) != len(checked):
        raise ValueError(f"{where} gives the same advice twice.")
    return checked


def check(record, text, where):
    """Verify the opinion of one institute. It is due with every judgment, also without a number."""
    if not isinstance(record, dict):
        raise ValueError(f"{where} needs `opinion`: its view, what stands and its own advice. See references/independent-opinions.md.")
    stands = record.get("stands")
    return {"view": said(record, "view", where),
            "stands": {"what": said(stands, "what", f"{where}, stands"), "quote": passage(stands, text, f"{where}, stands")},
            "advice": advice(record.get("advice"), text, where)}


def own(opinions):
    """Refuse advice or views that one institute has taken over from another."""
    seen = {}
    for institute, opinion in opinions.items():
        for sentence in (opinion["view"], *(row["do"] for row in opinion["advice"])):
            key = plain(sentence).casefold()
            if seen.setdefault(key, institute) != institute:
                raise ValueError(f"The institutes {seen[key]} and {institute} give the same words. Each one writes its own opinion.")


def show(row, number, language):
    w = WORDS[language]
    lines = [f"**{number}. {row['do']}** ({w[row['kind']]})", f"> {row['quote']}"]
    lines.append("\n".join(f"- **{w[name]}**: {row[name]}" for name in ("where", "problem", "why", "done")))
    return "\n\n".join(lines)


def render(results, language):
    """Set the opinions side by side. They are never merged, and nobody's advice is averaged away."""
    w = WORDS[language]
    out = [f"# {w['title']}", w["lead"]]
    places = {}
    for institute, result in results.items():
        for number, row in enumerate(result["opinion"]["advice"], 1):
            places.setdefault(plain(row["quote"]), []).append((institute, number, row["quote"]))
    shared = [rows for rows in places.values() if len({row[0] for row in rows}) > 1]
    if shared:
        out += [f"## {w['shared']}", w["sharedlead"], "\n".join(
            f"- “{rows[0][2]}” ({', '.join(f'{w[name][0]} {number}' for name, number, _ in rows)})" for rows in shared)]
    for institute, result in results.items():
        name, question = w[institute]
        opinion = result["opinion"]
        out += [f"## {name}", f"*{question}*", f"{w['score']}: {'NE' if result['value'] is None else result['value']} · {w['state']}: {result['status']}",
                f"### {w['view']}", opinion["view"], f"### {w['stands']}", opinion["stands"]["what"], f"> {opinion['stands']['quote']}", f"### {w['advice']}"]
        out += [show(row, number, language) for number, row in enumerate(opinion["advice"], 1)]
    return "\n\n".join(out) + "\n"
