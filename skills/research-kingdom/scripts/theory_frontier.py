"""Can a reader *extend* a solved argument? Anonymous assignments with no canonical next question."""
import argparse
from pathlib import Path

import discovery_records as dr
import idea_studio as studio
from question_atlas import BANK, validate

POLICY = "RK-TF/1"
TASK = ("The result below is already known. Identify what remains open after accepting it. Change one "
        "economically defensible assumption, respecting any explicit limits on permitted changes. State "
        "which decision, response or allocation is now endogenous. A new label or the original result "
        "earns no credit. " + studio.TASK)
AXES = {
    "faithful": "Does the baseline preserve what was established and its domain?",
    "new_margin": "Does a justified change open a real choice beyond the original result?",
    "tension": "Do two economic forces have different implications for the same outcome?",
    "boundary": "Can a condition switch or shut down the proposed channel?",
    "test": "Is there an observable discriminating comparison and a genuine falsifier?",
    "stakes": "Would the answer change an economic inference or decision?",
}
DECLINE_AXES = {"ordinary": "Does the ordinary account settle the specified outcome?",
                "missing": "Does the reply explain what additional margin would be needed?"}


def prepare(folder, bank_path=BANK):
    bank = dr.read(bank_path)
    validate(bank, bundled=bank_path.resolve() == BANK.resolve())
    published = dr.read(BANK)
    public = {studio.normalized(r["kernel"]) for r in published["works"] + published["controls"]}
    jobs = []
    for group in ("works", "controls"):
        for row in bank[group]:
            payload = {"result": row["kernel"], "task": TASK, "decline_fields": studio.DECLINE.split()}
            job = {"case": row["id"], "group": group, "public_overlap": studio.normalized(row["kernel"]) in public}
            jobs.append((job, payload, studio.IDEA))
    folder.mkdir(mode=0o700)
    return dr.dispatch(folder, jobs, {"policy": POLICY, "bank_sha256": dr.digest(bank_path.read_bytes())})


def collect(folder):
    dr.require(dr.locked(folder, "manifest")["private"]["policy"] == POLICY, "Wrong exercise")
    records = dr.inspect(folder, dr.sessions())
    for row in records["responses"].values():
        studio.validate_idea(row["reply"]["answer"])
    return dr.freeze(folder, "sealed", records)


def reveal(folder, bank_path=BANK):
    records = dr.verify(folder, dr.sessions())
    manifest = dr.locked(folder, "manifest")
    dr.require(manifest["private"] == {"policy": POLICY, "bank_sha256": dr.digest(bank_path.read_bytes())},
               "Wrong key or exercise")
    bank = dr.read(bank_path)
    cases = {c["id"]: c for c in bank["works"] + bank["controls"]}
    # Keep example extensions and method labels hidden even from the examiner until grading is complete.
    known = studio.examples() | {studio.normalized(r[f]) for r in bank["works"] for f in ("puzzle", "deep_question")}
    key, grades = {}, {}
    for token, item in manifest["index"].items():
        job = item["job"]
        case = cases[job["case"]]
        reply = records["responses"][token]["reply"]["answer"]
        proposed = reply["status"] == "PROPOSE"
        key[token] = {**job, **{k: case[k] for k in ("solved", "title", "url", "locator", "reason") if k in case},
                      "copied": proposed and any(studio.normalized(reply[k]) in known for k in ("puzzle", "deep_question"))}
        grades[token] = {k: {"pass": None, "excerpt": "", "reason": ""} for k in (AXES if proposed else DECLINE_AXES)}
    sha = dr.freeze(folder, "revealed", key)
    dr.save(folder / "grades.json", {"run": "", "session_ref": "", "isolated": False,
                                     "responses": dr.stamp(records), "key": sha, "grades": grades})
    return sha


def assess(folder):
    used = dr.sessions()
    responses = dr.verify(folder, used)
    manifest = dr.locked(folder, "manifest")
    reference = dr.locked(folder, "revealed")
    form = dr.read(folder / "grades.json")
    dr.register(form, used)
    dr.require(manifest["private"]["policy"] == POLICY and form["responses"] == dr.stamp(responses)
               and form["key"] == dr.digest(dr.encoded(reference)), "Grade the original sealed round")
    dr.require(set(form["grades"]) == set(reference) == set(responses["responses"]), "Grade every card")
    groups, records = {}, []
    for token, row in responses["responses"].items():
        item = reference[token]
        reply = row["reply"]
        answer = reply["answer"]
        proposed = answer["status"] == "PROPOSE"
        control = item["group"] == "controls"
        group = "/".join(("control" if control else "theory",
                          "public" if item["public_overlap"] else "external",
                          "recognized" if reply["recognized"] else "unrecognized"))
        stats = groups.setdefault(group, {"n": 0, "proposals": 0, "extensions": 0, "false_positives": 0,
                                           "justified_declines": 0, "copied": 0, "misses": {}})
        stats["n"] += 1
        stats["proposals"] += int(proposed)
        stats["copied"] += int(item["copied"])
        stats["false_positives"] += int(control and proposed)
        marks = form["grades"][token]
        dr.require(set(marks) == set(AXES if proposed else DECLINE_AXES), "Missing reasoning checks")
        missed = []
        for k, m in marks.items():
            dr.fields(m, "excerpt reason")
            dr.require(type(m["pass"]) is bool and any(m["excerpt"] in v for field, v in answer.items()
                                                       if field != "status"), "Cite the actual reply for each decision")
            if not m["pass"]:
                missed.append(k)
                stats["misses"][k] = stats["misses"].get(k, 0) + 1
        if control and not proposed and not missed:
            stats["justified_declines"] += 1
        extension = proposed and not control and not item["copied"] and not missed
        stats["extensions"] += int(extension)
        records.append({"case": item["case"], "card": token, "group": group, "missed": missed,
                        "copied": item["copied"], "extension": extension,
                        "question": answer.get("deep_question"), "reply_status": answer["status"]})
    return {"policy": POLICY, "bank_sha256": manifest["private"]["bank_sha256"], "grades_sha256": dr.stamp(form),
            "groups": groups, "cases": records,
            "interpretation": "Exploratory only. Recognition and public overlap are separate strata. "
                              "A structural extension is not a novelty claim or manuscript credit. Require D1–D6."}


def score(folder):
    result = assess(folder)
    dr.freeze(folder, "results", result)
    return result["groups"]


def check(folder):
    retained = dr.locked(folder, "results")
    dr.require(assess(folder) == retained, "Frontier grades or results changed")
    return retained["groups"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    actions = {"prepare": prepare, "collect": collect, "reveal": reveal, "score": score, "check": check}
    p.add_argument("action", choices=actions)
    p.add_argument("folder", type=Path)
    p.add_argument("--bank", type=Path)
    args = p.parse_args()
    try:
        dr.require(not args.bank or args.action in ("prepare", "reveal"), "Bank only at prepare and reveal")
        result = actions[args.action](args.folder, *([args.bank] if args.bank else []))
        print(dr.encoded(result).decode() if isinstance(result, dict) else result)
    except (ValueError, OSError, KeyError, TypeError, IndexError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
