"""Check attribution in new reviews. Readers, not this validator, assess meaning."""
POLICY = "argument-attribution/1"
FACETS = ("subject", "problem", "innovation", "contribution", "logic", "qualitative_analysis")
FIRST = (
    "Read only the submitted work. Locate the main answer or state what you could not recover. "
    "Trace its necessary steps and evidence. Identify any premise you supplied. "
    "Separate the author's conclusions from your own interpretation. Give no score or repairs."
)
SECOND = (
    " Apply references/argument-review.md. Include argument_review in the judgment. "
    "Score only supported manuscript claims and their actual reasoning. Exclude reviewer synthesis, "
    "future tests and proposed mechanisms. Judge abstracts by the six scientific functions, never by number density."
)


def check(row, score, label, first_hash=None):
    """Return a record for inclusion in the seal. Missing checks differ from demonstrated gaps."""
    def require(ok, message):
        if not ok:
            raise ValueError("argument_review: " + message)

    require(isinstance(row, dict), "supply the manuscript attribution record")
    if first_hash is not None:
        require(row.get("first_sha256") == first_hash, "retain the original independent reading")
    for key in ("first_answer", "answer_location", "counterreading", "chapter_test",
                "method_test", "score_reason"):
        label(row.get(key), key)
    status = row.get("status")
    require(status in ("SUPPORTED", "BROKEN", "UNESTABLISHED", "UNVERIFIED"), "invalid central status")
    steps = row.get("steps")
    require(isinstance(steps, list) and steps, "trace claims and indispensable transitions")
    credited, gap = set(), False
    for index, item in enumerate(steps):
        require(isinstance(item, dict), "invalid step")
        for key in ("claim", "location", "warrant", "consequence"):
            label(item.get(key), key)
        origin = item.get("origin")
        require(origin in ("TEXT", "DERIVED", "PROPOSAL", "MISSING"), "classify each source")
        require(type(item.get("necessary")) is bool and type(item.get("supported")) is bool,
                "state necessity and support")
        if origin == "TEXT" and item["supported"]:
            credited.add(index)
        elif item["necessary"]:
            gap = True
    refs = row.get("credit")
    require(isinstance(refs, list) and all(type(i) is int and i in credited for i in refs),
            "cite only supported TEXT steps by zero-based index")
    require(len(set(refs)) == len(refs), "do not count a step twice")
    require(any(item["necessary"] for item in steps), "identify the central inference")
    if status == "SUPPORTED":
        require(not gap, "central inference relies on a missing or supplied step")
    elif status in ("BROKEN", "UNESTABLISHED"):
        require(gap, "locate the failed inference")
    if score is not None:
        require(status != "UNVERIFIED", "use NE where the central evidence cannot be assessed")
        require(score == 0 or refs, "identify the manuscript basis for positive credit")
        if status == "SUPPORTED":
            require(any(steps[i]["necessary"] for i in refs), "cite the central support")
        if status == "UNESTABLISHED":
            require(score < 50, "central value unestablished belongs in the existing 0–49 band")
    abstract = row.get("abstract")
    require(isinstance(abstract, dict), "record abstract scope")
    state = abstract.get("status")
    require(state in ("PRESENT", "ABSENT", "OUT_OF_SCOPE"), "invalid abstract status")
    label(abstract.get("location"), "abstract.location")
    if state == "PRESENT":
        for key in FACETS:
            label(abstract.get(key), "abstract." + key)
        require(abstract.get("numbers") in ("OMITTED", "ESSENTIAL", "REQUIRED", "EXCESS"),
                "describe the role of any abstract numbers")
    return row


def attach(joint, record, result, label, first_hash=None):
    if "argument_policy" not in joint:
        return
    if joint["argument_policy"] != POLICY:
        raise ValueError("Unknown argument policy")
    row = check(record.get("argument_review"), result["value"], label, first_hash)
    result["argument_review"] = row
    if row["status"] != "SUPPORTED":
        science = result.get("scientific_check")
        if not science or science["status"] == "PASS":
            result["scientific_check"] = dict(status="HOLD", location=row["answer_location"],
                                              reason=row["score_reason"])
