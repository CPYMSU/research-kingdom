"""ERES/1. Validate evidence, never infer quality from term counts."""
import hashlib
from fractions import Fraction
import unicodedata

POLICY = "ERES/1"
GROUPS = ("concept", "reasoning", "depth", "density", "progression")
ITEMS = tuple(f"EW{i:02d}" for i in range(1, 21))
DESK = ("subject", "puzzle", "concept", "mechanism", "discovery", "implication")
TAGS = {"REPORT", "JARGON", "PARALLEL", "MECHANISM", "DILUTION", "NO_SYNTHESIS", "OVERCLAIM"}
LENSES = {
    "academic": ("definition", "measure", "identification", "boundary"),
    "taste": ("prior", "hinge", "reinterpretation", "judgment"),
    "output": ("precedent", "increment", "transfer", "limit"),
}
TESTS = ("case", "order", "compression", "transfer")


def require(ok, message):
    if not ok:
        raise ValueError("ERES: " + message)


def filled(row, *fields):
    for key in fields:
        require(isinstance(row.get(key), str) and row[key].strip(), "missing " + key)


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def template(keys):
    return {key: {"location": "", "quote": "", "answer": "", "reason": ""} for key in keys}


def evidence(rows, keys, text):
    require(isinstance(rows, dict) and set(rows) == set(keys), "expected " + ", ".join(keys))
    source = norm(text)
    for key, row in rows.items():
        require(isinstance(row, dict), key)
        filled(row, "location", "quote", "answer", "reason")
        quote = norm(row["quote"])
        require(len(quote) >= 8 and quote in source, key + " needs a manuscript passage")


def desk(editors, text):
    for entry in editors:
        evidence(entry.get("economics"), DESK, text)
        tags = entry.get("expression_tags", [])
        require(isinstance(tags, list) and set(tags) <= TAGS, "unknown editorial tag")
    return [{"economics": e["economics"], "tags": e.get("expression_tags", [])} for e in editors]


def report(record):
    out = []
    for i, entry in enumerate(record["editors"], 1):
        out.append(f"## ERES/1 · {i}")
        for key in DESK:
            row = entry["economics"][key]
            out.append(f'**{key}** ({row["location"]}) {row["answer"]} — {row["reason"]}')
        out.append(", ".join(entry.get("expression_tags", [])))
    return "\n\n".join(out) + "\n"


def instruction(role):
    return (" Apply references/economic-expression.md after the sealed reading. "
            "Return economic_expression in the lead judgment, keyed by "
            + ", ".join(LENSES[role]) + ". Each value has location, quote, answer and reason. "
            "Cite the nearest attempt for a missing step. No extra deductions or bonus.")


def attach(plan, role, record, result, paragraphs):
    require(plan["expression_policy"] == POLICY, "unknown policy")
    rows = record.get("economic_expression")
    if rows is None and record.get("score") is None:
        result["economic_expression"] = None
        return
    require(paragraphs, "readable source required")
    evidence(rows, LENSES[role], " ".join(paragraphs))
    result["economic_expression"] = rows


def signature(folder, result):
    fields = ("scope", "scope_description", "work_id", "manuscript_version", "source_sha256", "manuscript_sha256")
    return {**{k: result[k] for k in fields},
            "inventory_sha256": hashlib.sha256((folder / "sentences.csv").read_bytes()).hexdigest()}


def card(folder, result):
    return {"policy": POLICY, "lock": signature(folder, result), "reviewer": "",
            "items": {k: {"unit": "", "quote": "", "met": None, "reason": "", "finding": "",
                          **({"trial_cut": "", "loss": ""} if k == "EW16" else {}),
                          **({"prior_unit": "", "prior_quote": "", "change": ""}
                             if k in ("EW18", "EW19", "EW20") else {})}
                      for k in ITEMS},
            "blind": {k: {"status": "NOT_RUN"} for k in TESTS}}


def blind(rows, root, source):
    from economic_blind import verify
    checked = {}
    require(isinstance(rows, dict) and set(rows) == set(TESTS), "record all four blind tests")
    runs, readers = set(), set()
    for name, row in rows.items():
        require(isinstance(row, dict), name)
        status = row["status"]
        if status == "NOT_RUN":
            continue
        if status == "INELIGIBLE":
            filled(row, "reason")
            continue
        require(status in ("PASS", "FAIL", "MIXED"), "unknown test result")
        filled(row, "run", "reason", "reader")
        require(row.get("independent") is True and row.get("withheld") is True and
                row.get("recognized") is False, "exposed reader")
        run = norm(row["run"])
        require(run not in runs, "reuse of blind run")
        require(norm(row["reader"]) not in readers, "reuse of blind reader")
        readers.add(norm(row["reader"]))
        runs.add(run)
        checked[name] = verify(root, name, row, source)
        filled(row, *{"case": ("rule", "boundary"), "order": ("sequence", "dependencies"),
                       "compression": ("deleted", "lost"), "transfer": ("before", "after", "rival")}[name])
    return {k: {"status": v["status"], **checked.get(k, {})} for k, v in rows.items()}


def evaluate(folder, result, record):
    # Import here so desk and institute reviews never need ELQA ledgers.
    import english_quality_audit as en
    require(isinstance(record, dict), "record must be an object")
    require(record["policy"] == POLICY and record["lock"] == signature(folder, result),
            "wrong version, scope or inventory")
    tests = blind(record["blind"], folder / "blind", result["source_sha256"])
    units = {r["unit_id"]: r["text"] for r in en.read_csv(folder / "sentences.csv", en.UNIT_FIELDS)
             if r["kind"] == "INCLUDE"}
    order = {unit: i for i, unit in enumerate(units)}
    errors = en.read_csv(folder / "errors.csv", en.ERROR_FIELDS)
    used = {norm(r["error_id"]) for r in errors if r["status"] == "CONFIRMED"}
    rows = record["items"]
    require(set(rows) == set(ITEMS), "expected EW01 through EW20")
    totals = dict.fromkeys(GROUPS, 0)
    pending = []
    reasons = set()
    for i, key in enumerate(ITEMS):
        row = rows[key]
        require(isinstance(row, dict), key)
        if row["met"] is None:
            pending.append(key)
            continue
        require(type(row["met"]) is bool, key + " needs boolean or null")
        filled(row, "reason", "unit", "quote")
        require(row["unit"] in units and len(row["quote"].strip()) >= 8 and
                row["quote"] in units[row["unit"]], key + " quote outside included unit")
        if key == "EW16":
            filled(row, "trial_cut", "loss")
            require(row["trial_cut"] in units[row["unit"]], "the cut must occur in the cited unit")
        if key in ("EW18", "EW19", "EW20"):
            filled(row, "prior_unit", "prior_quote", "change")
            prior = row["prior_unit"]
            require(prior in units and order[prior] < order[row["unit"]] and
                    len(row["prior_quote"].strip()) >= 8 and row["prior_quote"] in units[prior],
                    key + " needs a verified earlier unit")
        reason = norm(row["reason"])
        require(reason not in reasons, "explain each separate consequence")
        reasons.add(reason)
        if row["met"]:
            require(not row.get("finding"), "passing item cannot charge a finding")
            totals[GROUPS[i // 4]] += 2 * (1 + i % 4)
        else:
            filled(row, "finding")
            finding = norm(row["finding"])
            require(finding not in used, "duplicate finding or ELQA charge")
            used.add(finding)
    out = {"policy": POLICY, "blind": tests, "pending": pending, "scope": result["scope"],
           "score": None, "groups": None, "economic_english": None, "status": "NE"}
    if pending or result["exact_score"] is None:
        return out
    filled(record, "reviewer")
    language, _ = en.score_counts(result["included_words"], result["weighted_errors"])
    base = sum(language[k] * w for k, w in dict(GR=15, RD=15, MS=10, VO=10).items()) / 100
    # Reasoning and depth share 15 points. Keep exact fractions through the last operation.
    expression = Fraction(6*totals["concept"] + 3*(totals["reasoning"] + totals["depth"])
                             + 4*(totals["density"] + totals["progression"]), 8)
    return {**out, "status": "DIAGNOSTIC", "groups": totals, "score": sum(totals.values()),
            "economic_english": en.display(base + expression), "exact_economic_english": str(base + expression)}
