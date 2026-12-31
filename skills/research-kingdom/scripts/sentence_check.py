"""Locate sentences a reader may be unable to use. Every hit needs a judgment in context. No model calls.

scan     finds codes that were never introduced, comparisons without a baseline, references to nothing
         earlier in the text, bare counts, doubts stated without their explanation, dense catalogues of cases and runs of clipped sentences.
compare  shows what each changed paragraph lost between two versions.
gate     stops a text whose abstract reports a failed or open test, or whose body leaves one without its reason.
"""
import argparse
from collections import Counter
import difflib
import hashlib
import json
from pathlib import Path
import re
import sys
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile

from author_review import specific
from defensive import find as doubt, gate, verdicts
from reading_path import ABBREVIATION, END, LABEL
from revision_scope import word_blocks

SHORT = 8        # words in a clipped sentence
SHORT_HAN = 10   # characters in a clipped Chinese sentence
RUN = 3          # consecutive clipped sentences worth a look
DENSE = 12       # figures in a paragraph that may be a catalogue of cases, if they also outnumber the sentences three to one
BACK = 10        # paragraphs a reader can be expected to look back for "the threshold"
HAN = re.compile(r"[\u3400-\u9fff]")
WORD = re.compile(r"[^\W\d_]+")
TOKEN = re.compile(r"[^\W\d_]+(?:[-–’'][^\W\d_]+)*|\d+(?:[.,]\d+)*%?")
YEAR = r"(?:1[89]|20)\d\d"
FIGURE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*")
# A run-in heading such as 'Practical significance.' or 'Degree of development.'
RUN_IN = re.compile(r"[^\W\d_]+(?:\s+[^\W\d_]+)?[.:]|[^\W\d_]+\s+(?:of|and|for|in)\s+[^\W\d_]+[.:]")
REFERENCE = re.compile(r"^(?:[•*-]\s*)?(?:\[?\d+\]?[.)]?\s+)?[A-ZА-ЯЁ][\w’'-]+,\s+(?:[A-ZА-ЯЁ]\.[\s,]*)+|https?://|\bdoi\b|"
                       r"\bpp\.\s*\d|№|С\.\s*\d", re.I)
WORKS = re.compile(r"^(?:\d+\.?\s+)?(?:references|bibliography|works cited|список\s+(?:использованн\w+\s+)?литературы|"
                   r"參考文獻|参考文献)\b.{0,40}$", re.I)
AFTER_WORKS = re.compile(r"^(?:appendix|appendices|annex|supplement|приложени|附錄|附录)", re.I)

# Labels most scholarly readers know. Add a venue's own list with --known.
KNOWN = set("""US USA UK EU UN GDP GNP CPI PPP FDI USD EUR GBP CNY RMB RUB JPY OECD IMF WTO WHO NATO AI IT DNA RNA
CO2 CO PDF URL DOI ISBN ISSN ORCID HTML CSV API CI SE SD OLS IV GMM ANOVA SI AM PM BC AD CE TV ID OK COVID PhD MSc
PPT G7 G20 UTF SHA OCR README AND NOT OR США ЕС РФ ВВП КНР ООН МВФ ВТО""".split())
LETTERS = r"(?:[A-ZА-ЯЁ]{2,}[a-z]?\d*|[A-Z]\d{1,2}[a-z]?|[A-Z]\.\d+(?:\.\d+)*)"
CODE = re.compile(rf"(?<![\w./@$§-]){LETTERS}(?![\w/@]|\.\d)")
MATHS = r"[=+−×·^<>≤≥∈∞\u0370-\u03ff\U0001d400-\U0001d7ff]"
SYMBOL = re.compile(rf"(?<={MATHS}){LETTERS}|{LETTERS}(?={MATHS})")  # K0 in an equation
LOCATOR = re.compile(r"(?:\b(?:appendix|appendices|annex|tables?|fig(?:ure)?s?\.?|sections?|chapters?|parts?|eqs?\.?|"
                     r"equations?|propositions?|theorems?|lemmas?|remarks?|assumptions?|panels?|columns?|rows?|box|steps?|"
                     r"tasks?|results?|questions?|slides?|приложени\w+|табл\w*\.?|рис\w*\.?|раздел\w*|глав\w+)"
                     r"|§+|[附圖图表式節节錄录])\s*\(?$", re.I)
JOIN = re.compile(r"\)?(?:\s*(?:[-–,，、]|and|or|to|и|及|和|至)\s*)+\(?")
CITED = re.compile(rf"[’']?s?,?\s*[（(]?{YEAR}[a-z]?\b")
KIND_OF_THING = (r"(?:(?:[\s-]+[^\W\d_]+)?[\s-]+(?:data|database|dataset|index|indices|survey|census|panel|register|model|"
                 r"estimator|algorithm|protocol|agency|ministry|university|format|software|system|network|classification|"
                 r"tests?|codes?)\b|\s*(?:數據|数据|資料|资料|指數|指数|模型))")

BASELINE = re.compile(r"\b(?:than|compared|relative to|versus|vs|against|from|above|below|between|per|when|whenever|if|"
                      r"for each|for every|for a|over|of the|difference|as (?:much|many|large|high|low|fast))\b", re.I)
SCALE = r"\d[\d.,]*\s*(?:%|per ?cent|percentage points?|points?|times)"
MORE = re.compile(SCALE + r"\s+(?:higher|lower|larger|smaller|greater|more|less|fewer|faster|slower|stronger|weaker|"
                          r"longer|shorter|cheaper|dearer)\b", re.I)
MOVED = re.compile(r"\b(?:rose|fell|grew|increased|decreased|declined|dropped|climbed|shrank|jumped|gained|lost)\b"
                   r"(?:\s+(?:by|about|only|nearly|almost|roughly|just|some)){0,2}\s+" + SCALE, re.I)
OPEN_END = re.compile(r"\b(?:rises?|rose|falls?|fell|grows?|grew|gains?|gained|earns?|earned|sells?|sold|pays?|paid|buys?|"
                      r"bought|costs?)\s+(?:more|less|faster|slower)(?=\s*[.;)]|$)", re.I)
WHEN = re.compile(rf"\b(?:{YEAR}|since|during|after|before|until|within|annually|a (?:year|month|week|day)|"
                  r"(?:last|that|this|each|every) (?:year|quarter|month|week|day)|years?|quarters?|months?|weeks?|days?)\b", re.I)
RELATIVE = re.compile(r"\brelative\s+(?!to\b|prices?\b|importance\b|merits?\b|humidity\b|clauses?\b|pronouns?\b|"
                      r"frequenc\w+\b|risks?\b|position\b|terms\b)[a-z]", re.I)
COMPARED = re.compile(r"\b(?:relative|compared) (?:to|with)\b", re.I)

MEASURES = ("test threshold residual remainder benchmark cutoff cut-off criterion margin gradient coefficient interaction "
            "screen calibration sample subsample check gap shortfall spread ratio slope premium discount ceiling floor "
            "minimum maximum bound baseline specification prediction exclusion ranking").split()
POINTS = re.compile(r"\b(?:the same|the|this|these|those|neither|both)\s+(" + "|".join(MEASURES) + r")s?\b"
                    r"(?!\s+(?:of|in|for|from|that|which|between|on|at|with|to|by|across|among|when|where|under|above|"
                    r"below|whose|after|before|used|based|defined|given|set|over|against|we|prices?|theorem|rates?|levels?|period|"
                    r"group|years?|case|model|values?|mean|size|results?|statistic|estimates?|factor|line|condition)\b|[-–]\w)", re.I)
POINTS_HAN = re.compile(r"(?:這個|這項|這一|这个|这项|这一|該|该|上述|此)(比例|份額|份额|差值|差距|門檻|门槛|基準|基准|口徑|口径|"
                        r"指標|指标|分母|殘差|残差|斜率|係數|系数|樣本|样本|上限|下限|檢驗|检验|測試|测试|標準|标准|分歧|缺口|閾值|阈值)")
NAMING = re.compile(r"\b(?:calls?|called|define[sd]?|terms?|termed|names?|named|label+ed)\b[^.;:]{0,60}$", re.I)
OWNED = re.compile(r"\w+[’']s?\s+(?:ceiling|floor|minimum|maximum|limit|bound|threshold)"
                   r"(?=\s*[.,;:)]|\s*$|\s+(?:must|is|are|was|were|can|could|may|might|should|will|would|has|had|and|or)\b)", re.I)
TOP = re.compile(r"\bthe (?:top|bottom|largest|smallest|first|last) (?:two|three|four|five|six|seven|eight|nine|ten|"
                 r"twenty|\d+)(?=\s*[).,;:]|\s*$|\s+(?:and|or|but)\b)", re.I)
FRACTION = re.compile(r"(?<![\w./])(\d{2,4})/(\d{2,4})(?![\w/])")

PAGE = re.compile(r"第\s*\d+(?:\s*[、,，–—-]\s*\d+)*\s*[頁页]|\bpages?\s+\d|\bpp?\.\s*\d", re.I)
NAMED = re.compile(r"[《「“\"]|摘要|論文|论文|報告|报告|附錄|附录|簡報|简报|講稿|讲稿|手稿|投稿|回信|PDF|PPT|\.(?:docx|pptx|pdf|xlsx)|"
                   r"\b(?:thesis|dissertation|abstract|manuscript|paper|article|draft|report|letter|appendix|supplement|"
                   r"slides?|deck|guide|book|file)\b", re.I)
# Words that rarely cross between two written standards. A file that mixes them reads as if several people wrote it.
VOCABULARY = ("字符 信息 軟件 软件 視頻 视频 網絡 网络 服務器 服务器 數據庫 数据库 文件夾 文件夹 鼠標 鼠标 短信 合同 台賬 台账".split(),
              "字元 資訊 軟體 影音 網路 伺服器 資料庫 資料夾 滑鼠 螢幕 簡訊".split())

# What an edit can remove without breaking the grammar.
COMPARATOR = re.compile(r"\b(?:than|relative to|compared (?:with|to)|versus|vs|against)\b|相比|相對於|相对于|比|較|较", re.I)
LINK = re.compile(r"\b(?:because|since|although|though|while|whereas|so|therefore|thus|hence|if|unless|when|after|before|"
                  r"but|yet|however|despite|only)\b|因為|因为|由於|由于|所以|因此|雖然|虽然|但|如果|只有|才", re.I)
UNIT = re.compile(r"%|percentage points?|[$€£¥]|\bper \w+|\b(?:tonnes?|kg|km|hectares?|litres?|hours?|days?|weeks?|months?|"
                  r"years?|calls?|people|households?|firms?)\b|個百分點|个百分点|萬|万|億|亿|元|噸|吨", re.I)
# What one observation is, as in "pier–hour pairs" or "boat-days".
OBSERVED = re.compile(r"\b[a-z]{3,}(?:[–-][a-z]{3,})*[–-](?:[a-z]{3,}\s+(?:pair|observation|cell|combination)s?\b"
                      r"|(?:year|quarter|month|week|day|hour)s\b)", re.I)
CITATION = re.compile(rf"[\w.’'-]+,\s*{YEAR}[a-z]?(?=\s*[;,)])|\({YEAR}[a-z]?\)")
STOP = set("""the and for that this these those with from into onto than then they their them there where when while which
what were was are been being have has had does did will would could should may might must can also such some more most
only over under after before about between both each other same very just still even much many its our your his her not but
all any per via upon""".split())


def units(path):
    """Nonblank paragraphs of a UTF-8 inventory, Markdown file or Word document."""
    raw = Path(path).read_bytes()
    suffix = Path(path).suffix.lower()
    text = "" if suffix == ".docx" else raw.decode("utf-8-sig").replace("\r\n", "\n")
    if suffix == ".docx":
        with ZipFile(path) as archive:
            rows = [text for kind, _, text in word_blocks(archive, set())
                    if kind in ("body", "table", "caption", "note")]
    elif suffix == ".md":  # without code, link targets and markup
        text = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1|`[^`\n]*`|(?<=\])\([^()\s]*\)", "", text)
        rows = [re.sub(r"^\s*(?:#{1,6}\s+|[*+-]\s+|>\s*)|\*\*", "", row) for row in text.splitlines()]
    elif suffix == ".txt":
        rows = text.splitlines()
    else:
        raise ValueError(f"Use UTF-8 text, Markdown or DOCX: {Path(path).name}")
    rows = [" ".join(row.split()) for row in rows]
    rows = [row for row in rows if row]
    if not rows:
        raise ValueError(f"No text in {Path(path).name}")
    return hashlib.sha256(raw).hexdigest(), rows


def running(rows):
    """Blank the list of references and keep the paragraph numbers."""
    kept, listed = [], False
    for text in rows:
        listed = bool(WORKS.match(text)) or listed and not AFTER_WORKS.match(text)
        kept.append("" if listed else text)
    return kept


def prose(text):
    """Skip headings in capitals and bibliography entries."""
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) < .6 * len(letters) and not REFERENCE.search(text)


def sentences(text):
    found, begin = [], 0
    for match in END.finditer(text):
        piece = text[begin:match.end()].strip()
        if piece.endswith(".") and ABBREVIATION.search(piece):
            continue
        found.append(piece)
        begin = match.end()
    if text[begin:].strip():
        found.append(text[begin:].strip())
    if len(found) > 1 and (LABEL.fullmatch(found[0]) or RUN_IN.fullmatch(found[0])):
        found.pop(0)
    return found


def size(sentence):
    han = len(HAN.findall(sentence))
    words = len(TOKEN.findall(HAN.sub(" ", sentence)))
    return (han + words, SHORT_HAN) if han > words else (words, SHORT)


def clipped(sentence):
    length, limit = size(sentence)
    return 0 < length <= limit


def codes(rows):
    """First use and count of each label, leaving out pointers such as 'Table B.1' and citations."""
    seen, words = {}, {w.casefold() for text in rows for w in WORD.findall(text) if not w.isupper()}
    symbols = {symbol for text in rows for symbol in SYMBOL.findall(text)}
    for n, text in enumerate(rows):
        if not prose(text):
            continue
        pointed, last = False, 0
        for match in CODE.finditer(text):
            code, base = match[0], re.sub(r"\d+$", "", match[0])
            pointed = bool(LOCATOR.search(text[max(0, match.start() - 30):match.start()])
                           or pointed and JOIN.fullmatch(text[last:match.start()]))
            last = match.end()
            if (pointed or code in symbols or {code, base} & KNOWN or code.casefold() in words or LOCATOR.search(code)
                    or re.fullmatch(r"[IVXLCDM]+", code) or CITED.match(text, last)
                    or re.fullmatch(r"[QH]\d", code) and re.search(YEAR, text[max(0, last - 9):last + 6])):
                continue
            seen.setdefault(code, [n, 0])[1] += 1
    return seen


def spelled(code, phrase):
    """Do the letters of an acronym follow the words before it?"""
    rest = iter("".join(WORD.findall(phrase)[-len(code) - 4:]).casefold())
    return all(letter in rest for letter in re.sub(r"\d", "", code).casefold())


def explains(code, text):
    """Does this paragraph say what the code stands for?"""
    c, label = re.escape(code), bool(re.fullmatch(r"[A-Z]\d+[a-z]?", code))
    if "." in code:  # a displayed equation carries its number at the end of the line
        return bool(re.search(rf"[=<>≤≥→].*\(\s*{c}\s*\)[.,;]?$", text))
    if any(spelled(code, m[1]) for m in re.finditer(rf"[（(]([^()（）]+),\s*{c}\s*[)）]", text)):  # (free on board, FOB)
        return True
    for match in re.finditer(rf"[（(]\s*{c}((?:\s+[^\W\d_]+|[-–]\d+)?)\s*([)）,，;；])", text):
        phrase = re.split(r"[()（）]", text[:match.start()])[-1]
        names = [w for w in phrase.split()[-12:][1:] if w[0].isupper()]
        if (len(HAN.findall(phrase)) >= 2 or label and len(TOKEN.findall(phrase)) >= 4
                or not label and spelled(code, phrase)
                or not label and match[2] in ")）" and len(names) > 1):  # an organisation, survey or law
            return True
    for match in re.finditer(rf"(?<!\w){c}\s*[（(]([^()（）]+)[)）]", text):
        if not re.search(YEAR, match[1]) and (len(TOKEN.findall(match[1])) >= 2 or len(HAN.findall(match[1])) >= 3):
            return True
    says = r"denotes?|means|stands? for|refers? to|(?:states?|predicts?|holds?|says|expects?) that|is that"
    says += r"|asks|compares|concerns|examines" if label else r"|(?:is|are|was|were) (?:an?|the)"
    also = r"(?:\s*(?:,|and|or)\s*\w+)*"  # "AB, CD and EF are the ..."
    kind = rf"\bwhere\b.*?(?<!\w){c}{also}\s+(?:is|are)\s+(?:an?|the)\b|" if label else rf"(?<!\w){c}{KIND_OF_THING}|"
    return bool(re.search(
        rf"^{c}\s*[.:：]\s+\w|(?<!\w){c}{also},?\s+(?:{says})\b|{kind}{c}\s*(?:是|指|即|為|为|表示|代表)|"
        rf"(?:\b(?:called|denoted|hereafter|henceforth|label+ed|abbreviated(?: as| to)?|known as|, or)\s+|簡稱|简称|稱為|称为)"
        rf"(?:the\s+)?[\"“‘']?{c}(?!\w)", text))


def undefined(rows, known=()):
    """Codes used without an introduction by the end of their first paragraph, grouped by family."""
    known, groups, stated = set(known), {}, {}
    for n, text in enumerate(rows):
        for number in re.findall(r"\bhypothes[ie]s\s+H?(\d+)", text, re.I):
            stated.setdefault(number, n)
    for code, (n, uses) in codes(rows).items():
        label = re.fullmatch(r"[A-Z](\d+)[a-z]?", code)
        if (code in known or re.sub(r"\d+$", "", code) in known or label and stated.get(label[1], n + 1) <= n
                or any(explains(code, text) for text in (rows if "." in code else rows[:n + 1]) if code in text)):
            continue
        groups.setdefault(code[0] if re.match(r"[A-Z]\.?\d", code) else code, []).append((n, code, uses))
    return [sorted(found) for found in groups.values()]


def item(kind, unit, quote, detail, key=None):
    key = "".join(c for c in (key or quote).casefold() if c.isalnum())
    return {"id": f"{kind}:{hashlib.sha256(key.encode()).hexdigest()[:10]}", "kind": kind, "unit": unit,
            "quote": quote, "detail": detail}


def scan(rows, known=(), report=False):
    """Return candidates in reading order. The number is the nonblank paragraph."""
    rows, found = running(rows), []
    for family in undefined(rows, known):
        n, code, _ = family[0]
        names = ", ".join(code for _, code, _ in family)
        found.append(item("undefined-code", n + 1, next((s for s in sentences(rows[n]) if code in s), rows[n]),
                          f"{names} · used {sum(uses for *_, uses in family)}×", names))
    for n, text in enumerate(rows, 1):
        if not prose(text):
            continue
        parts, run = sentences(text), []
        for part in [*parts, ""]:
            if part and clipped(part):
                run.append(part)
                continue
            if len(run) >= RUN:
                found.append(item("clipped-run", n, " ".join(run), f"{len(run)} in a row"))
            run = []
        figures = len(FIGURE.findall(re.sub(r"\[\d+(?:[,–-]\s*\d+)*\]", "", text)))
        if figures >= DENSE and figures >= 3 * len(parts) and len(WORD.findall(text)) > figures:
            found.append(item("catalogue", n, parts[0], f"{figures} figures in {len(parts)} sentences · which explanation do they decide?", text))
        for part, phrase in verdicts(text):
            found.append(item("bare-verdict", n, part, f"{phrase} · why did it turn out this way, and what follows from it?"))
        near, before = " ".join(rows[max(0, n - 3):n - 1]) + " ", ""
        earlier = " ".join(rows[max(0, n - 1 - BACK):n - 1]).casefold().replace("-", "") + " "
        for part in parts:
            baseline = BASELINE.search(part)
            if (RELATIVE.search(part) and re.search(r"\d", CITATION.sub("", part)) and not COMPARED.search(near + part)
                    or MORE.search(part) and not baseline and not WHEN.search(before)
                    or OPEN_END.search(part) and not re.search(r"\b(?:than|as|the more|the less)\b", part, re.I)
                    or MOVED.search(part) and not baseline and not WHEN.search(before + part)):
                found.append(item("no-comparator", n, part, "relative to what, or from what level and when"))
            hits = [m[0] for m in [*POINTS.finditer(part), *POINTS_HAN.finditer(part)]
                    if not NAMING.search(part[:m.start()]) and m[1].casefold().replace("-", "")
                    not in earlier + part[:m.start()].casefold().replace("-", "")]
            hits += [m[0].strip() for m in (OWNED.search(part), TOP.search(part)) if m]
            if hits:
                found.append(item("no-antecedent", n, part, " · ".join(hits)))
            if any(not re.fullmatch(YEAR, a) for a, _ in FRACTION.findall(part)):
                found.append(item("bare-count", n, part, "say what is counted"))
            hit = doubt(part)
            if hit:
                found.append(item("unexplained-doubt", n, part, hit[2]))
            if report and PAGE.search(part) and not NAMED.search(part):
                found.append(item("bare-page", n, part, "name the document"))
            before = part + " "
            near += before
            earlier += before.casefold().replace("-", "")
    used = [[word for word in words if any(word in text for text in rows)] for words in VOCABULARY]
    if all(used):
        n = next(i for i, text in enumerate(rows) if used[1][0] in text)
        found.append(item("mixed-terms", n + 1, next(s for s in sentences(rows[n]) if used[1][0] in s),
                          "、".join(used[0]) + " / " + "、".join(used[1])))
    unique = {}
    for x in found:
        unique.setdefault(x["id"], x)
    return sorted(unique.values(), key=lambda x: x["unit"])


def stem(word):
    word = re.sub(r"[’']s?$", "", word.casefold())
    return word[:-1] if len(word) > 4 and word.endswith("s") else word


def lost_phrases(old, new):
    """Runs of removed words that carry at least one word the paragraph no longer contains."""
    if len(HAN.findall(old)) > len(TOKEN.findall(HAN.sub(" ", old))):
        gone = [old[i:j].strip() for tag, i, j, _, _ in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
                if tag in ("delete", "replace")]
        return [text for text in gone if len(HAN.findall(text)) >= 2 and text not in new], []
    a, b = TOKEN.findall(old), TOKEN.findall(new)
    kept, phrases, gone = {stem(word) for word in b}, [], []
    for tag, i, j, _, _ in difflib.SequenceMatcher(None, [stem(w) for w in a], [stem(w) for w in b],
                                                   autojunk=False).get_opcodes():
        missing = [w for w in a[i:j] if tag in ("delete", "replace") and stem(w) not in kept
                   and len(w) > 3 and w.casefold() not in STOP]
        if missing:
            phrases.append(" ".join(a[i:j]))
            gone += missing
    return phrases, gone


def pairs(old, new):
    """Match each changed paragraph with the earlier paragraph that shares most of its words."""
    bags = [[Counter(map(stem, TOKEN.findall(text))) for text in rows] for rows in (old, new)]
    for tag, i, j, k, l in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        ranked, chosen, left = [], {}, set(range(i, j))
        if (j - i) * (l - k) <= 60000:  # larger blocks are rewrites, listed without pairs
            for a in range(i, j):
                for b in range(k, l):
                    x, y = bags[0][a], bags[1][b]
                    share = 2 * sum((x & y).values()) / max(1, sum(x.values()) + sum(y.values()))
                    if share > .2:
                        ranked.append((-share, abs((a - i) - (b - k)), a, b))
        for _, _, a, b in sorted(ranked):
            if a in left and b not in chosen:
                chosen[b] = a
                left.remove(a)
        rest = [b for b in range(k, l) if b not in chosen]
        if len(left) == len(rest) == 1:  # a full rewrite of one paragraph
            chosen[rest[0]] = left.pop()
        yield from ((a, None) for a in sorted(left))
        yield from ((chosen.get(b), b) for b in range(k, l))


def compare(old, new):
    """List changed paragraphs with what a reader can no longer find in them."""
    old_text, new_text = running(old), running(new)
    before_codes, unexplained = codes(old_text), {code for family in undefined(old_text) for _, code, _ in family}
    dropped = {}
    for family in undefined(new_text):
        for _, code, _ in family:
            if code in before_codes and code not in unexplained:
                dropped.setdefault(before_codes[code][0], []).append(code)
    corpus = {stem(word) for text in new for word in TOKEN.findall(text)}
    whole = " ".join(new).casefold().replace("–", "-")
    rows = []
    for a, b in pairs(old, new):
        before, after = old[a] if a is not None else "", new[b] if b is not None else ""
        row = {"change": "changed" if before and after else "removed" if before else "added",
               "old_unit": None if a is None else a + 1, "new_unit": None if b is None else b + 1,
               "old": before, "new": after, "losses": [], "phrases": [], "gone": [], "links": [], "terms": [],
               "undefined": dropped.get(a, [])}
        if before and after:
            def fewer(pattern):
                return len(pattern.findall(before)) > len(pattern.findall(after))

            def absent(pattern):
                return sorted({m.casefold() for m in pattern.findall(before)} - {m.casefold() for m in pattern.findall(after)})

            row["phrases"], missing = lost_phrases(before, after)
            row["gone"] = [w for w in missing if stem(w) not in corpus]
            row["links"] = absent(LINK)
            row["terms"] = [t for t in dict.fromkeys(OBSERVED.findall(before))
                            if t.casefold().replace("–", "-").rstrip("s") not in whole]
            years = [set(re.findall(rf"\b{YEAR}\b", CITATION.sub("", text))) for text in (before, after)]
            shorter = len(TOKEN.findall(after)) < len(TOKEN.findall(before))  # a longer rewrite may join facts differently
            row["losses"] = [name for name, lost in (
                ("comparator", fewer(COMPARATOR)), ("period", bool(years[0] - years[1])),
                ("unit", bool(re.search(r"\d", after) and absent(UNIT))), ("link", shorter and fewer(LINK)),
                ("clipped", sum(map(clipped, sentences(after))) > sum(map(clipped, sentences(before))) + 1),
                ("term", bool(row["terms"]))) if lost]
        if row["undefined"]:
            row["losses"].append("definition")
        rows.append(row)
    return rows


def shape(rows):
    lengths = [size(s) for text in running(rows) if prose(text) for s in sentences(text)]
    total = max(1, len(lengths))
    return {"sentences": len(lengths), "mean_length": round(sum(n for n, _ in lengths) / total, 1),
            "clipped_percent": round(100 * sum(0 < n <= limit for n, limit in lengths) / total)}


def show_scan(name, result):
    print(f"{name} | SHA-256 {result['sha256']}\n{result['sentences']} sentences, mean length "
          f"{result['mean_length']}, {result['clipped_percent']}% clipped")
    for x in result["open"]:
        print(f"\n[{x['id']}] paragraph {x['unit']} · {x['detail']}\n  {x['quote'][:400]}")
    if result["stale"]:
        print(f"\n{len(result['stale'])} decisions refer to text that is no longer there: {', '.join(result['stale'])}")
    print(f"\n{len(result['open'])} open, {result['kept']} kept with a reason. Repair the sentence or give the reason. "
          "A clean list is no proof that the text reads well.")


def show_compare(result):
    for name in ("old", "new"):
        info = result[name]
        print(f"{name}: {info['sentences']} sentences, mean length {info['mean_length']}, {info['clipped_percent']}% clipped")
    for r in result["changes"]:
        print(f"\n{r['change']} · old {r['old_unit'] or '–'} · new {r['new_unit'] or '–'}"
              + (f" · LOST {', '.join(r['losses'])}" if r["losses"] else ""))
        for label, value in (("no longer introduced", r["undefined"]), ("observation no longer named", r["terms"]),
                             ("links dropped", r["links"]),
                             ("words dropped", r["phrases"]), ("gone from the document", r["gone"])):
            if value:
                print(f"  {label}: " + " | ".join(value[:12]))
        print(f"  OLD {r['old'][:700]}\n  NEW {r['new'][:700]}")
    print("\nRead each pair. Restore the earlier wording where the reader lost something the new text does not supply.")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = parser.add_subparsers(dest="mode", required=True)
    one = modes.add_parser("scan", help="inspect one final text")
    one.add_argument("final", type=Path)
    one.add_argument("--known", default="", help="comma-separated labels this audience knows")
    one.add_argument("--decisions", type=Path, help="JSON object of candidate ID and the reason for keeping it")
    one.add_argument("--report", action="store_true", help="a report to the author: page references name their document")
    two = modes.add_parser("compare", help="show what changed paragraphs lost")
    two.add_argument("old", type=Path)
    two.add_argument("new", type=Path)
    three = modes.add_parser("gate", help="refuse an abstract with a verdict and a verdict without its reason")
    three.add_argument("final", type=Path)
    three.add_argument("--abstract", action="store_true", help="the file holds an abstract only")
    for mode in (one, two, three):
        mode.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.mode == "scan":
            sha, rows = units(args.final)
            kept = json.loads(args.decisions.read_text(encoding="utf-8-sig")) if args.decisions else {}
            if not isinstance(kept, dict):
                raise ValueError("Decisions map each candidate ID to a reason")
            found = scan(rows, {k.strip() for k in args.known.split(",") if k.strip()}, args.report)
            still = [x for x in found if not specific(kept.get(x["id"]))]
            result = {"sha256": sha, **shape(rows), "open": still, "kept": len(found) - len(still),
                      "stale": sorted(set(kept) - {x["id"] for x in found})}
        elif args.mode == "gate":
            sha, rows = units(args.final)
            still = [dict(zip(("paragraph", "place", "sentence", "phrase"), hit)) for hit in gate(running(rows), args.abstract)]
            result = {"sha256": sha, "open": still}
        else:
            (old_sha, old), (new_sha, new) = units(args.old), units(args.new)
            rows = sorted(compare(old, new), key=lambda r: (-len(r["losses"]), r["new_unit"] or r["old_unit"]))
            still = [r for r in rows if r["losses"]]
            result = {"old_sha256": old_sha, "new_sha256": new_sha, "old": shape(old), "new": shape(new), "changes": rows}
    except (OSError, ValueError, BadZipFile, ParseError) as exc:
        parser.exit(2, f"INVALID: {exc}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.mode == "scan":
        show_scan(args.final.name, result)
    elif args.mode == "gate":
        for x in still:
            print(f"[{x['place']}] paragraph {x['paragraph']} · {x['phrase']}\n  {x['sentence'][:400]}")
        print(f"{'STOP' if still else 'CLEAR'} | {args.final.name} | {len(still)} verdicts without their analysis")
    else:
        show_compare(result)
    return 1 if still else 0


if __name__ == "__main__":
    raise SystemExit(main())
