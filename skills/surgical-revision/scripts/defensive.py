"""Find sentences that state a doubt without its explanation, and edits that add one. Every hit needs a judgment.

"The estimate should be interpreted with caution" marks a place where the analysis is missing. Each hit comes
with the question that the analysis has to answer. A sentence that gives its reason or the size of the change is
left out. An empty list does not show that a text explains its results. No model calls.

find and scan   sentences that state a doubt and keep its cause to themselves
closing_limit   a last sentence that says what the paper cannot do, with or without a reason
weaker          the words of doubt that a new wording adds to an old one

research-kingdom, reviewer-acceptance and surgical-revision carry the same file. Change the copies together.
"""
from collections import Counter
import re

DATA = (r"(?:data|records?|evidence|estimates?|results?|findings?|analys[ei]s|design|samples?|stud(?:y|ies)|paper|"
        r"comparisons?|statistics|regressions?|surveys?|files|index(?:es)?|indices|indicators?|interactions?|scenarios?|"
        r"exercises?|illustrations?|prox(?:y|ies)|specifications?|coefficients?|intervals?|panel|registers?|tests?)")
WEAK = (r"(?:uncertain|imprecise|unstable|fragile|weak|limited|inconclusive|unreliable|insufficient|sensitive|noisy|small|"
        r"not (?:\w+ )?(?:robust|reliable|precise|stable|conclusive|significant|strong))")
CANNOT = r"(?:cannot|can not|could not|(?:are|is|were|was) (?:unable|not able) to)"
KINDS = (
    ("caution", "What could change the result, by how much, and what stays the same?",
     r"\b(?:interpret|read|treat|view|tak|understood|use|consider|describ|regard|present)\w*\b[^.;]{0,60}?"
     r"\b(?:with (?:\w+ ){0,2}caution|(?:more )?cautiously)\b|"
     r"\b(?:caution (?:is|should be|must be|remains)|(?:calls?|calling) for (?:\w+ )?caution|urge (?:\w+ )?caution|"
     r"more (?:cautiously|guardedly)|(?:more )?(?:cautious|guarded) (?:\w+ )?(?:interpretations?|reading|wording|language|tone|conclusions?|claims?|statements?))\b|"
     r"\b(?:should|must|can|could)(?: not|not)(?: \w+)? be (?:interpreted|read|taken|understood|seen|construed|regarded|viewed) as\b|"
     r"\bsuggestive (?:at best|only)\b|\b(?:merely|only|purely) (?:suggestive|indicative)\b|"
     r"(?:應|应|需|須|须|宜)(?:當|当|要)?(?:更加|更為|更为|保持)?(?:謹慎|谨慎|審慎|审慎)|"
     r"(?:謹慎|谨慎|審慎|审慎)(?:地)?(?:解讀|解读|解釋|解释|看待|對待|对待|理解)|"
     r"(?:不應|不应|不宜|不能)(?:被|簡單|简单)?(?:解讀|解读|理解|視|视)(?:為|为|作|成)|僅供參考|仅供参考"),
    ("admission", "What produces the problem, which claim does it change and what still holds?",
     r"\bwe (?:\w+ ){0,2}?(?:acknowledge|recogni[sz]e|admit|concede|are (?:\w+ )?aware)\b "
     r"(?!(?:\w+ ){0,4}(?:support|funding|help|assistance|comments|contributions?|reviewers?|referees?|editors?|colleagues)\b)"
     r"(?:that|the|this|these|some|our|both|of)\b|"
     rf"\bwe (?:\w+ ){{0,2}}?(?:agree|accept|share)\b[^.;]{{0,80}}?\b{WEAK}\b|"
     rf"\b(?:right|correct|justified|valid|fair) (?:that|to (?:say|note|point out))\b[^.;]{{0,80}}?\b{WEAK}\b|"
     r"(?:同意|認同|认同|接受)[^，。；]{0,24}(?:不穩|不稳|不確定|不确定|不精確|不精确|不可靠|不足|薄弱|有限|敏感)|"
     r"(?:我們|我们|作者|筆者|笔者|本文)(?:也|亦|充分|完全|必須|必须)?(?:承認|承认|意識到|意识到)"),
    ("cannot", "What do the data show, within which range, and which record would settle the rest?",
     rf"\b{DATA}\b (?:\w+ ){{0,3}}?{CANNOT} (?:\w+ ){{0,2}}?(?:show|tell|establish|identify|determine|distinguish|separate|"
     r"prove|confirm|demonstrate|say|reveal|allow|permit|speak to|indicate|answer|support|isolate|measure|capture|rule out)\b|"
     rf"\b{DATA}\b (?:\w+ ){{0,3}}?do(?:es)? not (?:\w+ )?(?:allow us|let us|tell us|settle|permit|establish|identify|prove|constitute|speak to|distinguish|imply|isolate|measure|capture)\b|"
     rf"\b(?:{DATA}|magnitude|size|direction|sign|strength|effect|association|relation(?:ship)?)\b (?:[\w-]+ ){{0,6}}?"
     r"(?:is|are|was|were|remains?) (?:\w+ )?(?:inconclusive|unclear|uncertain|unknown|hypothetical)\b|"
     rf"\bwe (?:\w+ )?{CANNOT} (?:\w+ ){{0,2}}?(?:claim|rule out|exclude|determine|establish|say|tell|infer|conclude|identify|"
     r"prove|distinguish|separate|confirm)\b|"
     r"\bwe (?:do not|did not|make no|never) (?:\w+ )?(?:claims?|infer|conclude|imply|interpret)\b|"
     r"\bit is (?:not possible|impossible|difficult|hard) to (?:\w+ )?(?:say|tell|determine|establish|rule out|know|distinguish|separate|identify)\b|"
     r"\bremains? (?:\w+ ){0,2}?(?:uncertain|unclear|unknown|inconclusive|an open question)\b|"
     r"\b(?:finds?|found|see|is|are|gives?|provides?|offers?) no (?:\w+ )?(?:clear|strong|robust|conclusive|convincing|firm|direct) (?:evidence|support)\b|"
     r"\bneither (?:\w+ ){1,2}?(?:establish|identif|prove|demonstrate|confirm)\w*\b|"
     r"沒有(?:找到|發現)?(?:明確|充分|直接|可靠)(?:的)?證據|没有(?:找到|发现)?(?:明确|充分|直接|可靠)(?:的)?证据|"
     r"(?:無法|无法|不能|未能|難以|难以)(?:直接|據此|据此|完全|進一步|进一步|有效)?(?:證明|证明|說明|说明|判斷|判断|斷定|断定|確定|确定|確認|确认|"
     r"區分|区分|識別|识别|看出|得知|排除|反映|表明|顯示|显示|回答)"),
    ("scope", "Does the claim need this point? Answer it, or leave it out.",
     r"\b(?:beyond|outside|exceeds?) the (?:\w+ )?scope of\b|\b(?:leave|left) (?:\w+ ){0,5}(?:for|to) future (?:research|work|studies)\b|"
     r"超出(?:了)?(?:本文|本研究|論文|论文|報告|报告)|(?:有待|留待|留給|留给)(?:未來|未来|後續|后续|今後|今后|進一步|进一步)"),
    ("limitation", "Which claim does it change, by how much, and what still holds?",
     r"\b(?:due|owing|attributable) to (?:\w+ ){0,3}(?:limitations?|constraints)\b|\bbecause of (?:\w+ ){0,3}(?:limitations?|constraints)\b|"
     r"\b(?:data|sample) limitations?\b|\b(?:has|have|(?:is|are) subject to|suffers? from) (?:\w+ ){0,3}limitations\b|"
     r"\b(?:an?|another|one|the main|a further) (?:\w+ )?(?:limitation|shortcoming|weakness) (?:of|is|concerns)\b|"
     r"(?:受限於|受限于|囿於|囿于|受|由於|由于)[^，。；]{0,8}(?:數據|数据|資料|资料|樣本|样本)(?:的)?(?:限制|局限|侷限|所限)|"
     r"(?:存在|具有|有)(?:一定|若干|諸多|诸多|某些)?(?:的)?(?:局限|侷限|不足)"),
    ("other-factors", "Which factor, in which direction, and how large?",
     r"\b(?:other|additional|unobserved|omitted|further) (?:factors|explanations|mechanisms|variables|channels|influences) (?:may|might|could)\b|"
     r"(?:其他|其它)(?:因素|機制|机制|解釋|解释|變量|变量|變數)(?:也)?(?:可能|或許|或许)"),
    ("unstable", "What does each version count, which one moves the result and what stays the same?",
     rf"\b{DATA}\b (?:\w+ ){{0,3}}?(?:changes?|changed|switch(?:es|ed)?|flips?|flipped) signs?\b|"
     rf"\b{DATA}\b (?:\w+ ){{0,3}}?(?:(?:is|are|was|were) (?:\w+ )?(?:sensitive to|unstable)|depends? on the "
     r"(?:\w+ )?(?:method|specification|sample|estimator|model|controls?))\b|"
     r"(?:估計|估计|結果|结果|符號|符号|方向)[^，。；]{0,8}(?:變號|变号|不穩定|不稳定)"),
    ("tone", "What did the text claim, what does it claim now, and which result moved it?",
     r"\b(?:ton(?:ed|e|ing) down|softened|moderated|tempered|weakened) (?:\w+ ){0,4}?(?:language|wording|tone|claims?|interpretations?|statements?|conclusions?)\b|"
     r"\b(?:language|wording|tone|claims?|interpretations?|statements?|conclusions?) (?:\w+ ){0,3}?(?:toned down|softened|moderated|tempered)\b|"
     r"\b(?:we|and|now) (?:\w+ ){0,2}?(?:present|describe|treat|frame|label|interpret|regard|recast|report)(?:ed)?\b[^.;]{0,80}?\bas (?:an? )?(?:\w+ )?"
     r"(?:hypothes[ie]s|suggestive|preliminary|tentative|illustrative|illustrations?|possib(?:le|ilit(?:y|ies))|(?:\w+ )?associations?)\b|"
     r"(?:弱化|軟化|软化|緩和|缓和|放軟|放软)(?:了)?[^，。；]{0,6}(?:語氣|语气|措辭|措辞|表述|主張|主张)|"
     r"(?:措辭|措辞|表述|語氣|语气)(?:更|更加|更為|更为)(?:謹慎|谨慎|審慎|审慎)"),
)
KINDS = tuple((kind, question, re.compile(pattern, re.I)) for kind, question, pattern in KINDS)
REASON = re.compile(r"\bbecause\b(?! of (?:\w+ ){0,3}(?:limitations?|constraints))|\bsince (?!(?:19|20)\d\d|then\b|the )|"
                    r"\b(?:comes?|came|stems?|arises?|results?) from\b|\bdriven by\b|\baccounts? for\b|\bthe reason\b|\bunless\b|\bonly (?:if|when|where)\b|"
                    r"因為|因为|源於|源于|來自|来自|取決於|取决于|原因(?:是|在)|是由|只有|除非", re.I)
SIZE = re.compile(r"\d\s?(?:%|％|percent\b|percentage points?\b|個百分點|个百分点)|\bfrom [^.;]{0,30}\d[^;]{0,30}? to [^.;]{0,15}\d|"
                  r"\bbetween [−+-]?\d[^;]{0,20}? and [−+-]?\d|\b\d+ of (?:the |all )?\d|[\[(][^\])]*(?:[−+]\d|\d\.\d)[^\])]*[\])]", re.I)
YEAR = re.compile(r"\b(?:19|20)\d\d\b")
END = re.compile(r"(?<=[.!?])[\"”’)\]]*\s+(?=[\"“‘(\[]?[A-Z0-9])|(?<=[。！？])")


HEDGE = re.compile(r"\b(?:may|might|could|perhaps|possibl[ey]|potential(?:ly)?|appears? to|seems?|suggest(?:s|ed|ive)?|"
                   r"preliminary|tentative(?:ly)?|provisional(?:ly)?|hypothes[ie]s|hypothetical|illustrative|"
                   r"(?:is|are|was|were) (?:consistent|associated|correlated) with|go(?:es)? (?:together |along )?with|(?:linked|related) to|limited|partly|uncertain|inconclusive|"
                   r"cautious(?:ly)?|caution)\b|可能|或許|或许|也許|也许|似乎|初步|不確定|不确定|假說|假说|在一定程度上", re.I)
DOUBT = re.compile(r"\b(?:uncertain|inconclusive|imprecise|preliminary|tentative|suggestive|limited|cautious(?:ly)?|caution)\b|初步|不確定|不确定", re.I)
ZERO = re.compile(r"\binclud(?:e|es|ed|ing) zero\b|包含零|包含0", re.I)


def find(sentence):
    """Return (kind, phrase, question) for a doubt that comes without a reason or a size, otherwise None."""
    if REASON.search(sentence) or SIZE.search(YEAR.sub("", sentence)):
        return None
    for kind, question, pattern in KINDS:
        match = pattern.search(sentence)
        if match:
            return kind, match[0].strip(), question
    return None


def scan(text):
    """Return (sentence, kind, phrase, question) for each hit in running text."""
    return [(s.strip(), *hit) for s in END.split(" ".join(text.split())) if (hit := find(s))]


def closing_limit(text):
    """Return the last sentence if it says what the paper, its data or its results cannot do."""
    sentences = [s.strip() for s in END.split(" ".join(text.split())) if s.strip()]
    if sentences and (ZERO.search(sentences[-1]) or any(p.search(sentences[-1]) for _, _, p in KINDS)):
        return sentences[-1]
    return None


def weaker(old, new):
    """Return the words of doubt that the new wording adds to the old one. A new text has old = ''."""
    words = HEDGE if old else DOUBT  # "may" is ordinary in a new sentence, "uncertain" is not
    before = Counter(m[0].lower() for m in words.finditer(old))
    after = Counter(m[0].lower() for m in words.finditer(new))
    added = [w for w in after if after[w] > before[w]] if sum(after.values()) > sum(before.values()) else []
    for _, _, pattern in KINDS:
        added += [m[0].strip() for m in pattern.finditer(new) if m[0] not in old and not any(w in m[0].lower() for w in added)]
    return added
