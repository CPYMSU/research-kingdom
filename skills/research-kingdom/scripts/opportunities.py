"""A separate non-scoring report after every review. See references/question-discovery.md."""
import argparse
import re
import sys
from pathlib import Path

import discovery_records as dr

import idea_studio as studio

POLICY = studio.POLICY
LEGACY = "RK-QD/1"
REPORT = "research-opportunities.md"
# D1 and D2 need two different sessions each. Shared role names never authorize a shared run.
JOBS = {
    "D1a": ("Q09", "What do you expect and why? Give low, medium or high confidence.",
            "prediction reason confidence"),
    "D1b": ("Q02", "What do you expect and why? Give low, medium or high confidence.",
            "prediction reason confidence"),
    "D2a": ("Q04", "Construct a plausible strategic account. Specify a comparison that could disprove it.",
            "actor incentive mechanism prediction comparison disproof"),
    "D2b": ("Q05", "Construct a plausible account using who knows what. Include the symmetric-information limit.",
            "actor information mechanism prediction comparison disproof"),
    "D3": ("Q02", "Derive the cheapest textbook explanation. What observation, if any, remains unexplained?",
           "baseline assumptions implication residual"),
    "D4a": ("Q06", "Trace individual decisions through others' responses. Under what condition does the aggregate result change or persist?",
            "choice response feedback outcome condition falsifier"),
    "D4b": ("Q07", "Follow adjustment through time. Identify what stops amplification or permits reversal.",
            "state update path boundary falsifier"),
    "D5": ("Q10", "Recover the invariant, try it elsewhere, and find a setting where it breaks.",
           "invariant other_setting mapping prediction failure_boundary"),
    "D6": ("Q08", "Search independently for the closest primary work and a challenger. Document query, locator, premise and consequence. Do not speculate about priority.",
           "query accessed closest locator premise prediction challenger challenger_locator difference"),
}
TESTS = {
    "D1": ("Direct answer", "unexpected", "obvious"),
    "D2": ("Rival predictions", "opposed", "indistinguishable"),
    "D3": ("Textbook sufficiency", "residual", "sufficient"),
    "D4": ("Equilibrium feedback", "conditional", "unsupported"),
    "D5": ("Transfer", "bounded", "cosmetic"),
    "D6": ("Rediscovery", "distinct", "known"),
}
CANDIDATE = ("setting question stripped_setting stripped_question hypothesis mechanism "
             "comparison predicted_difference existing_evidence new_evidence falsifier significance")
FINDINGS = "location author_finding overlooked anomaly discarded next_step"
DECISIONS = "direct_comparison common_contrast residual feedback_boundary transfer_limit literature_delta rationale"
PENDING = "# 研究機會報告 · Research opportunity report\n\nPENDING · Independent discovery is outstanding. No credit or recommendation.\n"


def session():
    return {"run": "", "session_ref": "", "isolated": False}


def paths(record):
    return record.parent / (record.name + "." + dr.digest(record.read_bytes())[:12] + ".discovery")


def request(record, source_sha256, scope, decision):
    """Idempotent. A new source, decision or version needs its own untouched record."""
    dr.require(re.fullmatch("[a-f0-9]{64}", source_sha256) and dr.clean(scope) and dr.clean(decision),
               "Specify locked source, scope and decision")
    root = paths(record)
    binding = dict(policy=POLICY, review_sha256=dr.digest(record.read_bytes()), source_sha256=source_sha256,
                   scope=scope, decision=decision)
    if root.exists():
        prior = dr.locked(root, "request")
        if prior == {**binding, "policy": LEGACY}:
            check(record)
        else:
            dr.require(prior == binding, "Review changed. Use a new record path.")
        return root
    root.mkdir(mode=0o700)
    dr.freeze(root, "request", binding)
    (root / REPORT).write_text(PENDING, encoding="utf-8")
    dr.save(root / "frame.json", {**session(), **dict.fromkeys(studio.FRAME.split(), "")})
    return root


def handoff(record, source_sha256, scope, decision):
    """Preserve all legacy scientific exit codes. Delivery has its own required verification."""
    root = request(Path(record), source_sha256, scope, decision)
    complete = (root / "receipt.json").is_file()
    if complete:
        check(Path(record))
    print(binding(Path(record))["policy"], "VERIFIED" if complete else "PENDING", root / REPORT, file=sys.stderr)
    return root


def snapshot(parent, label, result, source_sha256, scope, decision):
    """For stdout-only reviews keep a content-addressed copy outside reader directories."""
    record = parent / (label + "." + dr.stamp(result)[:12] + ".json")
    if not record.exists():
        dr.save(record, result)
    dr.require(dr.read(record) == result, "Conflicting review snapshot")
    return handoff(record, source_sha256, scope, decision)


def binding(record):
    b = dr.locked(paths(record), "request")
    # Only read finalized v1 receipts. No new review can enter through the retired protocol.
    historical = b["policy"] == LEGACY and (paths(record) / "receipt.json").is_file()
    dr.require(b["review_sha256"] == dr.digest(record.read_bytes()) and (b["policy"] == POLICY or historical),
               "Stale review or version")
    return b


def participants(record):
    used = dr.sessions()
    # Block reusing recorded reviewer sessions as independent discoverers or examiners.
    def visit(data):
        if isinstance(data, list):
            for item in data:
                visit(item)
        if isinstance(data, dict):
            for k, v in data.items():
                if dr.clean(v) and (k in ("run", "run_id", "session_ref") or k.endswith("_run")):
                    used["session_ref" if k == "session_ref" else "run"].add(v.strip().casefold())
                visit(v)
    if record.suffix.lower() == ".json":
        visit(dr.read(record))
    return used


def generate(record):
    return studio.generate(paths(record), binding(record), participants(record))


def pool(record):
    return studio.pool(paths(record), binding(record), participants(record), session(), CANDIDATE)


def register_screen(root, b, screen, used):
    if b["policy"] == POLICY:
        studio.verify(root, b, screen, used)
    dr.register(screen, used)


def prepare(record):
    root = paths(record)
    b = binding(record)
    dr.require(b["policy"] == POLICY and (root / "studio" / "sealed.json").is_file(),
               "Seal all eight discovery methods with generate and pool before the six tests")
    screen = dr.read(root / "screen.json")
    register_screen(root, b, screen, participants(record))
    dr.fields(screen, FINDINGS)
    proposals = screen["candidate_questions"]
    dr.require(isinstance(proposals, list), "Give a list of hypotheses")
    if proposals:
        dr.require(not screen.get("no_candidate_reason"), "Remove conflicting no-candidate statement")
    if not proposals:
        dr.fields(screen, "no_candidate_reason")
    jobs, questions = [], set()
    private = ("hypothesis", "mechanism", "predicted_difference", "force_a", "force_b",
               "deep_question", "changed_assumption", "boundary")
    for n, c in enumerate(proposals):
        dr.fields(c, CANDIDATE)
        q = c["question"].strip().casefold()
        dr.require(q not in questions, "Duplicate question")
        questions.add(q)
        dr.require(c["setting"] != c["stripped_setting"], "Strip contextual identifiers for D5")
        for slot, (role, task, keys) in JOBS.items():
            prefix = "stripped_" if slot == "D5" else ""
            payload = {"setting": c[prefix + "setting"], "question": c[prefix + "question"], "task": task}
            visible = " ".join(payload.values()).casefold()
            for key in private:
                dr.require(studio.normalized(c[key]) not in studio.normalized(visible), "Answer in packet")
            jobs.append(({"candidate": n, "slot": slot, "role": role}, payload, keys))
    return dr.dispatch(root, jobs, {"binding": b, "screen": screen})


def context(record):
    root = paths(record)
    m = dr.locked(root, "manifest")
    screen = dr.read(root / "screen.json")
    dr.require(m["private"] == {"binding": binding(record), "screen": screen}, "Screen changed")
    used = participants(record)
    register_screen(root, binding(record), screen, used)
    return root, screen, m["index"], used


def collect(record):
    root, screen, _, used = context(record)
    key = dr.collect(root, used)
    forms = []
    for _ in screen["candidate_questions"]:
        forms.append({**dict.fromkeys(DECISIONS.split(), ""),
                      "tests": {name: {"result": "", "reason": ""} for name in TESTS},
                      "sources_checked": False, "feasible": False, "verdict": ""})
    dr.save(root / "decision.json", {**session(), "sealed_sha256": key, "independent_check": "",
                                     "screen_confirmed": False, "comparison": forms})
    return key


def adjudicate(c, replies, choice):
    dr.fields(choice, DECISIONS)
    dr.require(set(replies) == set(JOBS) and set(choice["tests"]) == set(TESTS), "Incomplete tests")
    dr.require(type(choice["sources_checked"]) is bool, "Declare source verification")
    dr.require(type(choice["feasible"]) is bool, "Declare feasibility")
    failed, unresolved, lines = [], [], []
    if not choice["feasible"]:
        unresolved.append("feasibility")
    for test, (label, positive, negative) in TESTS.items():
        check = choice["tests"][test]
        dr.fields(check, "reason")
        result = check["result"]
        dr.require(result in {positive, negative, "open"}, "Invalid " + test + " result")
        if result == negative:
            failed.append(test)
        if result == "open":
            unresolved.append(test)
        lines.append(f"### {test} · {label} · {result}\n\n{check['reason']}")
        for slot in sorted(replies):
            if slot.startswith(test):
                row = replies[slot]
                answer = row["answer"]
                if slot.startswith("D1"):
                    dr.require(answer["confidence"].lower() in {"low", "medium", "high"}, "Bad confidence")
                if row["recognized"] and test != "D6":
                    unresolved.append(slot + " recognized")
                lines.append("**" + slot + "** " + " · ".join(k.replace("_", " ") + " — " + v
                                                             for k, v in answer.items()))
    # Mechanical minimums only. Meaning, overlap, the common comparison and citations need a fresh check.
    def norm(s):
        return " ".join(s.strip().casefold().split())
    direct = [replies[k]["answer"] for k in ("D1a", "D1b")]
    if all(norm(x["prediction"]) == norm(c["hypothesis"]) and
           norm(x["reason"]) == norm(c["mechanism"]) for x in direct):
        dr.require(choice["tests"]["D1"]["result"] == "obvious", "Both readers recovered the answer")
    if norm(replies["D2a"]["answer"]["prediction"]) == norm(replies["D2b"]["answer"]["prediction"]):
        dr.require(choice["tests"]["D2"]["result"] != "opposed", "Same rival prediction")
    if not choice["sources_checked"]:
        dr.require(choice["tests"]["D6"]["result"] == "open", "Unverified literature must stay open")
    if choice["tests"]["D6"]["result"] != "open":
        cited = replies["D6"]["answer"]
        dr.require(cited["locator"].strip() != cited["challenger_locator"].strip(), "Need two distinct sources")
        for key in ("locator", "challenger_locator"):
            dr.require(re.search(r'https?://\S+|10\.\d{4,9}/\S+', cited[key]),
                       "Supply a verifiable primary source locator")
    verdict = choice["verdict"]
    dr.require(verdict in {"DROP", "HOLD", "INVESTIGATE"}, "Unknown disposition")
    dr.require(not failed or verdict == "DROP", "Failed tests cannot advance")
    dr.require(not unresolved or verdict != "INVESTIGATE", "Open tests cannot advance")
    return verdict, lines


def render(record, decision):
    root, screen, index, used = context(record)
    b = binding(record)
    locked = dr.verify(root, used)
    dr.require(decision["sealed_sha256"] == dr.digest(dr.encoded(locked)), "Wrong answer seal")
    dr.register(decision, used)
    dr.fields(decision, "independent_check")
    dr.require(decision.get("screen_confirmed") is True, "Resolve independent screen objections first")
    proposals = screen["candidate_questions"]
    choices = decision["comparison"]
    dr.require(isinstance(choices, list) and len(choices) == len(proposals), "Missing adjudication")
    lines = ["# 研究機會報告 · Research opportunity report", b["policy"] + " · Taste · Institute for Economic Question Discovery",
             "Advisory only. New conjectures carry no author credit, score, clearance or edit authority.",
             f"Scope — {b['scope']} · Original decision — {b['decision']}",
             f"Source SHA-256 — {b['source_sha256']}\n\nReview SHA-256 — {b['review_sha256']}",
             "## Source and independent reading"]
    def add(row, keys):
        for k in keys.split():
            lines.append("**" + k.replace("_", " ").capitalize() + "** — " + row[k])
    if b["policy"] == POLICY and len(proposals) > 1:
        # Keep all the questions together before the detailed evidence and reviewer trail.
        lines.insert(3, "## 待研究的問題 · Questions and dispositions\n\n" + "\n\n".join(
            f"**{n} · {choice['verdict']}** {c['puzzle']}\n\n{c['deep_question']}\n\n{choice['rationale']}"
            for n, (c, choice) in enumerate(zip(proposals, choices), 1)))
    add(screen, FINDINGS)
    if not proposals:
        lines += ["## NO FIND", screen["no_candidate_reason"], "D1–D6 not run. No candidate was advanced."]
    for n, (c, choice) in enumerate(zip(proposals, choices)):
        replies = {item["job"]["slot"]: locked["responses"][token]["reply"] for token, item in index.items()
                   if item["job"]["candidate"] == n}
        verdict, evidence = adjudicate(c, replies, choice)
        if b["policy"] == POLICY:
            lines.append(f"## {n + 1} · {verdict} · {c['puzzle']}")
            lines.append("**" + c["deep_question"] + "**")
            lines.append("Methods — " + ", ".join(c["methods"]))
            add(c, "baseline changed_assumption force_a force_b boundary question")
        else:
            lines.append(f"## {n + 1} · {verdict} · {c['question']}")
        add(c, "setting hypothesis mechanism comparison predicted_difference existing_evidence new_evidence falsifier significance")
        add(choice, DECISIONS)
        lines.append("**Feasibility checked** — " + str(choice["feasible"]))
        lines.extend(evidence)
    if b["policy"] == POLICY:
        lines.extend(studio.report(root, screen))
    lines += ["## Independent check", decision["independent_check"],
              "Session evidence remains with the coordinator. Source checks and semantic judgments require human or independent review."]
    return ("\n\n".join(lines) + "\n").encode()


def finish(record):
    root = paths(record)
    decision = dr.read(root / "decision.json")
    output = render(record, decision)
    dr.require((root / REPORT).read_text(encoding="utf-8") == PENDING, "Report already edited or issued")
    key = dr.freeze(root, "receipt", {"decision": decision, "report_sha256": dr.digest(output)})
    (root / REPORT).write_bytes(output)
    return key


def check(record, source=None):
    root = paths(record)
    b = binding(record)
    if source is not None:
        dr.require(dr.digest(source.read_bytes()) == b["source_sha256"], "Source changed")
    dr.require((root / "receipt.json").exists(), "PENDING independent research opportunity report")
    receipt = dr.locked(root, "receipt")
    dr.require(receipt["decision"] == dr.read(root / "decision.json"), "Adjudication changed")
    output = render(record, receipt["decision"])
    dr.require(output == (root / REPORT).read_bytes() and dr.digest(output) == receipt["report_sha256"],
               "Report changed")
    return root / REPORT


def main():
    p = argparse.ArgumentParser(description=__doc__)
    actions = {"generate": generate, "pool": pool, "prepare": prepare,
               "collect": collect, "finish": finish, "check": check}
    p.add_argument("action", choices=["open", "deliver", *actions])
    p.add_argument("--dispatch-db", type=Path, help="Require audited execution for exactly this delivery")
    p.add_argument("--also", type=Path, action="append", default=[], help="Additional sealed review in this delivery")
    p.add_argument("record", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--scope")
    p.add_argument("--decision")
    a = p.parse_args()
    try:
        dr.require(not a.also or a.action == "deliver", "--also belongs to deliver")
        dr.require(not a.dispatch_db or a.action == "deliver", "--dispatch-db belongs to deliver")
        if a.action == "deliver":
            records = [a.record, *a.also]
            if a.dispatch_db:
                import dispatch_core
                import dispatch_routes
                with dispatch_core.ledger(a.dispatch_db) as state:
                    dr.require(dispatch_routes.gate(state), "Dispatch still has outstanding duties")
                    dr.require(set(state["reports"]) == {str(r.resolve()) for r in records},
                               "Deliver exactly the reviews covered by the dispatch ledger")
            reports = [check(r, a.source if i == 0 else None) for i, r in enumerate(records)]
            dr.require(len(set(p.resolve() for p in reports)) == len(records), "Duplicated delivery")
            used = dr.sessions()
            for record in records:
                for key, values in participants(record).items():
                    used[key].update(values)
            for record in records:
                root = paths(record)
                register_screen(root, binding(record), dr.read(root / "screen.json"), used)
                dr.verify(root, used)
                dr.register(dr.read(root / "decision.json"), used)
            print(dr.encoded({"opportunity_reports": "VERIFIED", "files": list(map(str, reports))}).decode())
        elif a.action == "open":
            dr.require(a.source and a.scope and a.decision, "Need --source --scope --decision")
            print(request(a.record, dr.digest(a.source.read_bytes()), a.scope, a.decision))
        elif a.action == "check":
            print(check(a.record, a.source))
        else:
            print(actions[a.action](a.record))
    except (ValueError, OSError, KeyError, IndexError, TypeError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
