"""Local checks for displayed numbers and explicitly cited Markdown table cells."""
import csv
from decimal import Decimal
import re


# Preserve inequalities, the mathematical minus sign and displayed percentages.
# Bare integers are useful for an explicit cell check but noisy in prose.
VALUE = re.compile(
    r"(?:(?P<op><=|>=|<|>|≤|≥|=)[ \t]*|(?<![\w.+<=>≤≥-]))"
    r"(?P<n>[+-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+))"
    r"(?P<pct>[ \t]*%)?(?![\w%]|[.,]\d)"
)
TABLE = re.compile(r"\bTable\s+[A-Z]?\d+(?:\.\d+)*[a-z]?\b(?:\s*\([a-z0-9]+\))?", re.I)
SYMBOLS = str.maketrans("−﹣－＋％＜＞＝", "---+%<>=")
FIELDS = ["response", "source", "table", "row", "column", "claim"]


def clean(text):
    text = text.translate(SYMBOLS).replace(r"\%", "%")
    text = re.sub(r"[‐‑‒–—](?=\s*(?:\d|\.\d))", "-", text)
    text = re.sub(r"(?<!\w)([+-])\s+(?=\d|\.\d)", r"\1", text)
    # Only unwrap paired bold. A trailing ** can be a significance mark.
    text = re.sub(r"(?<!\w)\*\*([^*]+?)\*\*(?!\w)", r"\1", text)
    return " ".join(text.split())


def quantity(match):
    op = match["op"] or "="
    return ({"≤": "<=", "≥": ">="}.get(op, op),
            Decimal(match["n"].replace(",", "")), bool(match["pct"]))


def numbers(text):
    """Decimal or percentage candidates for a loose scan. Never certify a result."""
    text = re.sub(r"https?://\S+", " ", clean(text))
    text = re.sub(r"\b(?:Sections?|Tables?|Figures?|Fig\.|Equations?|Appendix|Models?|Chapter|HS|Response|Comment)\s*[A-Z]?\.?\d+(?:\.\d+)*[a-z]?\b", " ", text)
    for m in VALUE.finditer(text):
        if m["pct"] or "." in m["n"]:
            yield m.group().lstrip("= "), quantity(m)


def known(item, pool):
    """Permit rounding in the broad scan only."""
    op, value, percent = item
    tolerance = Decimal("0.5").scaleb(value.as_tuple().exponent)
    return any(rel == op and unit == percent and
               (other == value or (op == "=" and other * value > 0 and abs(other - value) <= tolerance))
               for rel, other, unit in pool)


def unique(items, what):
    if len(items) != 1:
        raise ValueError(f"need one {what}, found {len(items)}")
    return items[0]


def table_rows(text, label):
    """Require a unique caption immediately above one rectangular pipe table."""
    if not TABLE.fullmatch(label):
        raise ValueError("expected a table label such as Table 3 or Table S1")
    lines = [clean(line).lstrip("# ") for line in text.splitlines()]
    start = unique([i for i, line in enumerate(lines) if (m := TABLE.match(line))
                    and m.group().casefold() == label.casefold()], "caption")
    rows = []
    for line in lines[start + 1:]:
        if not line and not rows:
            continue
        if "|" not in line:
            break
        if r"\|" in line:
            raise ValueError("escaped pipe needs manual inspection")
        rows.append([x.strip() for x in line.removeprefix("|").removesuffix("|").split("|")])
    if (len(rows) < 3 or len(rows[0]) < 2 or any(len(r) != len(rows[0]) for r in rows)
            or not all(re.fullmatch(r":?-{3,}:?", c) for c in rows[1])):
        raise ValueError("need a rectangular Markdown pipe table below the caption")
    return [rows[0], *rows[2:]]


def table_warnings(answer, paper, appendix):
    """Warn about possible cross-table matches in a paragraph with one table citation."""
    for paragraph in re.split(r"\n\s*\n", answer):
        labels = set(TABLE.findall(clean(paragraph)))
        if len(labels) != 1 or re.search(r"\b(?:Tables|Figures?|Fig\.)\s", paragraph, re.I):
            continue
        label = labels.pop()
        try:
            rows = table_rows(paper + "\n\n" + appendix, label)
        except ValueError:
            continue  # Broad scan has no cell evidence. Explicit checks report gaps.
        pool = {v for row in rows[1:] for cell in row[1:] for _, v in numbers(cell)}
        missing = list(dict.fromkeys(w for w, v in numbers(paragraph) if not known(v, pool)))
        if missing:
            yield f"check the citation to {label}. Values absent from its data cells: {', '.join(missing[:12])}"

def answer_value(text, claim, label):
    """Match one excerpt in an answer. Refuse fragments that cut off a sign, bound or unit."""
    claim = clean(claim)
    paragraphs = [clean(x) for x in re.split(r"\n\s*\n", text)]
    pairs = [(p, m) for p in paragraphs for m in re.finditer(re.escape(claim), p)]
    paragraph, match = unique(pairs, "literal claim excerpt in this response")
    cited = {s.casefold() for s in TABLE.findall(paragraph)}
    if cited != {label.casefold()}:
        raise ValueError("the claim paragraph must cite just the specified table")
    part = unique(list(VALUE.finditer(claim)), "number in the claim excerpt")
    if re.search(r"\d", claim[:part.start()] + claim[part.end():]):
        raise ValueError("additional digits in the claim excerpt need manual inspection")
    start = match.start() + part.start()
    stop = match.start() + part.end()
    if not any(m.span() == (start, stop) for m in VALUE.finditer(paragraph)):
        raise ValueError("excerpt clips a sign, relation, number or percent unit")
    return part.group(), quantity(part)


def check_one(record, responses, sources):
    if None in record or any(not (v or "").strip() for v in record.values()):
        raise ValueError("incomplete or extra fields")
    response, source, label, row, column, claim = [record[f].strip() for f in FIELDS]
    if source not in sources or not sources[source]:
        raise ValueError("supply the named source (paper or appendix)")
    answer = unique([t for key, t in responses if key == response], "matching response label")
    answer = "\n".join(line for line in answer.splitlines() if not line.lstrip().startswith((">", "|")))
    shown, amount = answer_value(answer, claim, label)
    header, *data = table_rows(sources[source], label)
    col = unique([i for i, title in enumerate(header) if i and title == clean(column)], "matching data column")
    values = unique([r for r in data if r[0] == clean(row)], "matching row")
    cell = values[col]
    target = VALUE.fullmatch(cell)
    if not target:
        raise ValueError(f"need a single plain numeric cell, found {cell[:70]!r}")
    if quantity(target) != amount:
        raise ValueError(f"reply {shown!r} differs from cell {cell!r}")


def check_cells(path, responses, paper, appendix):
    """Return (successful comparisons, issues). Missing evidence is never a match."""
    matched, issues = 0, []
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("expected CSV header " + ",".join(FIELDS))
        for record in reader:
            try:
                check_one(record, responses, {"paper": paper, "appendix": appendix})
            except ValueError as exc:
                where = " / ".join((record.get(k) or "?") for k in FIELDS[:-1])
                issues.append(f"CSV line {reader.line_num} ({where}) unresolved: {exc}.")
            else:
                matched += 1
    if not matched and not issues:
        raise ValueError("empty cell checklist")
    return matched, issues
