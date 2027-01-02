"""Build work from the native Research Kingdom protocols, never from available capacity."""
from pathlib import Path

import agent_review as agents
import discovery_records as dr
import idea_studio as studio
import institute_dispatch as native
import institute_review as joint
import opportunities as op
import taste_desk
import reverse_discovery as reverse
import theory_frontier as frontier
from dispatch_core import STAFF, ROLES, add, phase, pin, current, submit, need, verified, log


def path_of(record):
    need(record is not None, "This phase needs --record. See status for the expected evidence.")
    return Path(record).resolve(strict=True)


def leads(s, group, lead, experts, second=False):
    first = group + ".first"
    add(s, first, lead, "first", group=group)
    before = [first]
    for role in experts:
        key = group + "." + role
        add(s, key, role, "specialist", group=group)
        before.append(key)
    if second:
        key = group + ".reader"
        add(s, key, lead, "reader", group=group)
        before.append(key)
    add(s, group + ".return", lead, "return", before, group=group, back=first)


def plan(s, route, source, capacity, *, record=None, profile=None, readers=0, attempts=3, extra=()):
    need(type(attempts) is int and attempts > 0, "Set a positive attempt limit")
    s.update(route=route, source=pin(s, source), budget=capacity, attempts=attempts, extra=list(extra))
    log(s, "INIT", route=route, budget=capacity)
    if route == "full":
        allowed = {STAFF[r] for g, rows in native.SPECIALISTS.items() for r in rows if r not in native.REQUIRED[g]}
        need(set(extra) <= allowed and len(set(extra)) == len(extra), "Use each optional specialist once")
        phase(s, "DESK", "Submit the editor row. If SEND supply the checked Taste desk record to advance.")
        add(s, "desk.first", "T02", "editor")
    elif route == "opportunity":
        discovery(s, path_of(record), "review")
    elif route in ("frontier", "reverse"):
        folder = path_of(record)
        s["calibration"] = str(folder)
        manifest = dr.locked(folder, "manifest")
        private = manifest["private"]
        bank = dr.read(Path(s["source"]))
        if route == "frontier":
            need(private.get("policy") == frontier.POLICY, "Wrong theory round")
            expected = sorted((c["id"], g) for g in ("works", "controls") for c in bank[g])
        else:
            need(private.get("origin") in ("published", "external"), "Wrong recovery round")
            expected = sorted((c["id"], "control" if group == "setting" else group)
                              for c, group, _ in reverse.validate(bank))
        observed = sorted((r["job"]["case"], r["job"]["group"]) for r in manifest["index"].values())
        need(private["bank_sha256"] == s["pins"][s["source"]] and observed == expected,
             "All cases in the registered bank must be scheduled")
        phase(s, "THEORY", "Seal all anonymous responses before revealing any case.")
        packets(s, folder, route, neutral="Q19")
    else:
        phase(s, "ASSIGNMENTS", "Use the native route validator separately. No grade or delivery from this queue.")
        if route == "scoped":
            need(profile in agents.PROFILES and profile != "scholarly-taste", "Select a current review profile")
            runs = agents.plan(profile, readers=readers)["runs"]
            if "council" in runs:
                add(s, "scope.first", "A01", "first", group="scope")
            for slot, row in runs.items():
                if slot != "council":
                    add(s, "scope." + slot, STAFF[row["role"]], "specialist", group="scope")
            if "council" in runs:
                add(s, "scope.return", "A01", "return", s["stage"], group="scope", back="scope.first")
        elif route in ("committee", "quality"):
            g = "taste" if route == "committee" else "output"
            roster = native.SPECIALISTS[g]
            leads(s, g, STAFF[joint.INSTITUTES[g][0]], [STAFF[r] for r in roster])
            if g == "taste":
                add(s, "liaison.check", "T09", "check", ["taste.return"])
        elif route == "tasks":
            # Extra work has no way to replace a full review or change its mandatory roster.
            rows = dr.read(Path(pin(s, path_of(record))))
            need(isinstance(rows, list) and rows, "Supply a nonempty topologically ordered assignment list")
            for r in rows:
                dr.fields(r, "id role brief")
                need(isinstance(r["after"], list), "List the prerequisite task IDs")
                add(s, r["id"], r["role"], "assignment", r["after"], brief=r["brief"])
        else:
            raise ValueError("Unknown route")


def joint_plan(s, plan_file):
    doc = dr.read(plan_file)
    need(doc["protocol"] == joint.PROTOCOL and doc.get("desk") == agents.descriptor(Path(s["desk"])),
         "The current joint plan must reference this SEND")
    joint.verify_inputs(doc, plan_file.parent)
    need(doc["source"]["sha256"] == s["pins"][s["source"]], "Wrong manuscript")
    s["joint"] = pin(s, plan_file)
    phase(s, "INSTITUTES", "Use the first and Turn 2 seals. Advance with the native prepare-exchange JSON.")
    for g, (lead, _) in joint.INSTITUTES.items():
        roster = list(native.REQUIRED[g]) + [r for r in native.SPECIALISTS[g] if STAFF[r] in s["extra"]]
        leads(s, g, STAFF[lead], [STAFF[r] for r in roster], second=True)


def match_exchange(s, path):
    data = dr.read(path)
    native.dated(data.pop("prepared_at"), "exchange prepared_at")
    seals = [Path(pin(s, agents.quality_file(item, path.parent)[0])) for item in data["seals"].values()]
    result = joint.check(Path(s["joint"]), seals)
    need(result == data and result["status"] == "READY_FOR_EXCHANGE" and
         result["review_execution"]["status"] == "INDEPENDENT_RECORDED", "Incomplete or different exchange")
    for seal in seals:
        row = dr.read(seal)
        g = row["institute"]
        chain = dr.read(agents.quality_file(row["workflow"], seal.parent)[0])
        first = dr.read(agents.quality_file(chain["first_read"], Path(row["workflow"]["path"]).parent)[0])
        tasks = s["tasks"]
        def matches(key, receipt, reply):
            t = tasks[g + "." + key]
            need(receipt["sha256"] == s["pins"][t["receipt"]] and reply["sha256"] == t["sha256"],
                 "Exchange and duty ledger disagree on " + g + "." + key)
        matches("first", first["receipt"], first["reply"])
        matches("return", row["turn_2_receipt"], row["report"])
        roster = {t["role"] for t in tasks.values() if t["group"] == g and t["kind"] == "specialist"}
        need(roster == {STAFF[r["role"]] for r in chain["specialists"]}, "Specialist roster mismatch")
        for specialist in chain["specialists"]:
            matches(STAFF[specialist["role"]], specialist["receipt"], specialist["reply"])


def discovery(s, record, prefix):
    b = op.binding(record)
    need(b["policy"] == op.POLICY and b["source_sha256"] == s["pins"][s["source"]], "Different review source")
    s.update(record=pin(s, record), prefix=prefix)
    s["runs"].extend(sorted(op.participants(record)["run"] - set(s["runs"])))
    phase(s, "FRAME", "Complete the independent frame. Advance generates the eight packets.")
    add(s, prefix + ".frame", "Q01", "form", reply_to=str(op.paths(record) / "frame.json"))


def packets(s, folder, prefix, neutral=None):
    manifest = dr.locked(folder, "manifest")
    pin(s, folder / "manifest.json")
    need(neutral is None or manifest["index"], "Empty calibration")
    for token, item in manifest["index"].items():
        file = pin(s, folder / "packets" / (token + ".json"))
        need(s["pins"][file] == item["packet_sha256"], "Different packet")
        role = neutral or item["job"]["role"]
        add(s, prefix + "." + token, role, "packet", packet=file, reply_to=str(folder / "inbox" / (token + ".json")))


def finish(s):
    phase(s, "COMPLETE", "Run check. Execution coverage alone cannot authorize a score, edit or publication.")


def advance_discovery(s):
    record = Path(s["record"])
    folder = op.paths(record)
    prefix = s["prefix"]
    # Native steps are create-only. A committed output may predate a crash before the DB commit.
    if s["phase"] == "FRAME":
        if not (folder / "studio/manifest.json").exists():
            op.generate(record)
        manifest = dr.locked(folder / "studio", "manifest")
        need(manifest["private"] == {"binding": op.binding(record), "frame": dr.read(folder / "frame.json")},
             "Different studio frame")
        jobs = sorted((i["job"]["method"], i["job"]["role"]) for i in manifest["index"].values())
        need(jobs == sorted((k, v[0]) for k, v in studio.METHODS.items()), "Require eight different methods")
        phase(s, "IDEAS", "Wait for eight verified idea methods, including reasoned declines.")
        packets(s, folder / "studio", prefix + ".ideas")
    elif s["phase"] == "IDEAS":
        if not (folder / "screen.json").exists():
            op.pool(record)
        studio.studio(folder, op.binding(record), op.participants(record))
        pin(s, folder / "ideas.json")
        phase(s, "SYNTHESIS", "Record the disposition of every idea and any genuine candidates.")
        add(s, prefix + ".screen", "Q19", "form", reply_to=str(folder / "screen.json"))
    elif s["phase"] == "SYNTHESIS":
        if not (folder / "manifest.json").exists():
            op.prepare(record)
        _, screen, index, _ = op.context(record)
        n = len(screen["candidate_questions"])
        expected = sorted((j, k, v[0]) for j in range(n) for k, v in op.JOBS.items())
        need(sorted((i["job"]["candidate"], i["job"]["slot"], i["job"]["role"])
                    for i in index.values()) == expected, "Incomplete candidate test matrix")
        phase(s, "TESTS", "Run nine isolated assignments per candidate for six tests. With no candidates advance now.")
        packets(s, folder, prefix + ".tests")
        log(s, "CANDIDATES", count=n, jobs=len(index), reason=screen.get("no_candidate_reason"))
    elif s["phase"] == "TESTS":
        if not (folder / "decision.json").exists():
            op.collect(record)
        dr.verify(folder, op.context(record)[3])
        phase(s, "CHALLENGE", "Independent challenge, including a no-candidate disposition.")
        add(s, prefix + ".decision", "Q03", "form", reply_to=str(folder / "decision.json"))
    elif s["phase"] == "CHALLENGE":
        if not (folder / "receipt.json").exists():
            op.finish(record)
        report = pin(s, op.check(record, Path(s["source"])))
        s["reports"].append(str(record))
        log(s, "OPPORTUNITY", record=str(record), report=report)
        if prefix == "desk" and s["decision"] == "SEND":
            phase(s, "PLAN", "Advance with --record pointing to a benchmarked institute_review.py plan with --desk.")
        else:
            finish(s)
    else:
        raise ValueError("Unexpected discovery phase")


def advance(s, record=None):
    name = s["phase"]
    need(name != "COMPLETE" and verified(s, s["stage"]), "Unverified work or already complete")
    if name == "DESK":
        first = dr.read(Path(s["tasks"]["desk.first"]["reply"]))
        if first["decision"] == "REJECT" and "desk.second" not in s["tasks"]:
            add(s, "desk.second", "A02", "editor", ["desk.first"])
            s["hint"] = "The second editor reads independently. Advance with the checked two-editor desk record."
            return
        path = path_of(record)
        doc = dr.read(path)
        need(doc["protocol"] == taste_desk.PROTOCOL and doc["source"]["sha256"] == s["pins"][s["source"]],
             "Wrong desk protocol or source")
        need(doc["editors"] == [dr.read(Path(s["tasks"][k]["reply"])) for k in s["stage"]], "Different editor rows")
        s["decision"] = taste_desk.check(doc, path.parent)["decision"]
        s["desk"] = pin(s, path)
        op.request(path, doc["source"]["sha256"], "Taste desk", s["decision"])
        discovery(s, path, "desk")
    elif name == "PLAN":
        joint_plan(s, path_of(record))
    elif name == "INSTITUTES":
        path = path_of(record)
        match_exchange(s, path)
        s["exchange"] = pin(s, path)
        discovery(s, path, "exchange")
    elif name == "ASSIGNMENTS":
        finish(s)
    elif name == "THEORY":
        engine = frontier if s["route"] == "frontier" else reverse
        folder = Path(s["calibration"])
        if not (folder / "sealed.json").exists():
            engine.collect(folder)
        if not (folder / "grades.json").exists():
            engine.reveal(folder, Path(s["source"]))
        pin(s, folder / "revealed.json")
        phase(s, "GRADING", "An independent examiner grades every sealed theory card.")
        add(s, "theory.grade", "Q20" if engine is frontier else "Q03", "form", reply_to=str(folder / "grades.json"))
    elif name == "GRADING":
        engine = frontier if s["route"] == "frontier" else reverse
        folder = Path(s["calibration"])
        if not (folder / "results.json").exists():
            engine.score(folder)
        engine.check(folder)
        finish(s)
    else:
        advance_discovery(s)


def receive(s, ticket, reply, receipt=None, *, stopped=False):
    key, task = current(s, ticket, ("RUNNING",))
    path = path_of(reply)
    if "reply_to" in task:
        need(str(path) == task["reply_to"], "Wrong form")
        data = dr.read(path)
        dr.register(data, {"run": set(), "session_ref": set(s["sessions"])})
        session = data["session_ref"].strip().casefold()
        need(data["run"] == task["run"], "Wrong form session")
        if "packet" in task:
            card = dr.read(Path(task["packet"]))
            need(data["id"] == card["id"] and data["packet_sha256"] == s["pins"][task["packet"]],
                 "Wrong packet response")
            need(type(data["recognized"]) is bool, "Declare recognition")
            fields = card["decline_fields"] if data["answer"].get("status") == "NO_OPENING" else card["return_fields"]
            dr.fields(data["answer"], " ".join(fields))
            need(set(data["answer"]) == set(fields), "Unexpected response fields")
            if s["route"] == "reverse":
                need(data["answer"]["disposition"] in ("QUESTION", "ORDINARY"), "Give a recovery decision")
            if "decline_fields" in card:
                studio.validate_idea(data["answer"])
            stamp = dr.stamp({k: v.strip().casefold() for k, v in data["answer"].items()})
            need(stamp not in [t.get("answer") for t in s["tasks"].values() if t.get("packet")
                               and t["status"] in ("SUBMITTED", "VERIFIED") and t["packet"] != task["packet"]
                               and Path(t["packet"]).parent == Path(task["packet"]).parent], "Duplicate answer")
            task["answer"] = stamp
        elif s["phase"] == "FRAME":
            dr.fields(data, studio.FRAME)
        elif s["phase"] == "SYNTHESIS":
            record = Path(s["record"])
            op.register_screen(op.paths(record), op.binding(record), data, op.participants(record))
            dr.fields(data, op.FINDINGS)
            if not data["candidate_questions"]:
                dr.fields(data, "no_candidate_reason")
            for proposal in data["candidate_questions"]:
                dr.fields(proposal, op.CANDIDATE)
        elif s["phase"] == "CHALLENGE":
            op.render(Path(s["record"]), data)
        elif s["phase"] == "GRADING":
            engine = frontier if s["route"] == "frontier" else reverse
            engine.assess(Path(s["calibration"]))
        s["sessions"].append(session)
        retained = str(path)
    else:
        ref = path_of(receipt)
        retained = pin(s, ref)
        r = native.receipt(agents.descriptor(ref), ref.parent)
        host = s["budget"]["host"]
        need(host == "generic" or r["host"] == host, "Record the selected native host")
        need(r["run_id"] == task["run"] and r["exposure"] == "WITHHELD", "Exposed or mismatched host receipt")
        pin(s, agents.quality_file(r["input_record"], ref.parent)[0])
        for item in r["inputs"]:
            pin(s, agents.quality_file(item, ref.parent)[0])
        src = s["pins"][s["source"]]
        inputs = [i["sha256"] for i in r["inputs"]]
        need(agents.digest(path) not in inputs + [r["input_record"]["sha256"], s["pins"][retained]],
             "An instruction or input is not a reply")
        if task["kind"] in ("first", "editor"):
            need(inputs == [src], "Manuscript only")
        elif task["kind"] == "return":
            first = s["tasks"][task["back"]]
            need(r["host"] == dr.read(Path(first["receipt"]))["host"], "Different lead host")
            if s["phase"] == "INSTITUTES":
                need(len(inputs) == 1, "Turn 2 requires the native handoff only")
                handoff = agents.quality_file(r["inputs"][0], ref.parent)[0]
                plan_file = Path(s["joint"])
                initial, _, _, rows = native.verify_handoff(dr.read(plan_file), task["group"],
                                                           agents.digest(plan_file), dr.read(handoff), handoff.parent)
                need(initial["reply"]["sha256"] == first["sha256"] and initial["run_id"] == task["run"],
                     "Wrong first seal")
                expected = {ROLES[t["role"]]["agent_id"]: t["sha256"] for t in s["tasks"].values()
                            if t["kind"] == "specialist" and t["group"] == task["group"]}
                need(expected == {role: row["reply"]["sha256"] for role, row in rows.items()}, "Wrong specialists")
        else:
            need(inputs[:1] == [src], "Begin with the registered source")
            if s["phase"] == "INSTITUTES":
                plan_doc = dr.read(Path(s["joint"]))
                allowed = {src, *(e["sha256"] for e in plan_doc["evidence"])}
                if task["kind"] == "reader":
                    allowed = {src, plan_doc["benchmark"].get("sha256")}
                need(set(inputs) <= allowed, "Outside the assigned reading")
        if task["kind"] == "editor":
            editor = dr.read(path)
            need(editor["run"] == task["run"] and editor["decision"] in ("SEND", "REJECT"), "Wrong editor")
    submit(s, ticket, path, retained, stopped=stopped)


def gate(s):
    if "joint" in s:
        path = Path(s["joint"])
        joint.verify_inputs(dr.read(path), path.parent)
    if "exchange" in s:
        match_exchange(s, Path(s["exchange"]))
    for record in s["reports"]:
        op.check(Path(record), Path(s["source"]))
    if s["phase"] != "COMPLETE" or s["held"] or not verified(s, s["tasks"]):
        return False
    if s["route"] == "full":
        need(s["decision"] in ("REJECT", "SEND") and len(s["reports"]) == (1 if s["decision"] == "REJECT" else 2),
             "Missing opportunity report")
    if s["route"] in ("frontier", "reverse"):
        engine = frontier if s["route"] == "frontier" else reverse
        engine.check(Path(s["calibration"]))
    return True
