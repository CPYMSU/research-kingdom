"""Reverse-discovery calibration. Use a coordinator-only folder and isolated readers."""
import argparse
from pathlib import Path
import re
import discovery_records as dr

BANK = Path(__file__).resolve().parents[1] / "references" / "reverse-discovery.json"
DIMENSIONS = "puzzle default_gap agents feedback outcome comparison boundary".split()
TASK = ("From the setting alone reconstruct one worthwhile economic question or explain why the ordinary "
        "account suffices. Specify the gap, choices, responses, outcome, decisive comparison and limit. "
        "Use QUESTION or ORDINARY as disposition. Explain any inapplicable element. "
        "Do not search, identify a work or infer missing facts. Declare prior recognition.")
POLICY = "RK-RD/1"


def validate(bank):
    dr.require(bank["version"] == POLICY and bank["cases"], "Empty or incompatible bank")
    seen, labels, variants = set(), set(), []
    for case in bank["cases"]:
        dr.fields(case, "id kind")
        dr.require(case["id"] not in labels, "Repeated case")
        labels.add(case["id"])
        if case["kind"] == "control":
            dr.fields(case["key"], "ordinary_account missing_contrast")
            slots = ["setting"]
        else:
            dr.require(case["kind"] == "theory", "Unknown case kind")
            dr.fields(case, "source url")
            dr.require(case["url"].startswith("https://"), "Need primary source")
            dr.fields(case["key"], " ".join(DIMENSIONS))
            slots = ["classic", "transfer"]
        for slot in slots:
            dr.fields(case, slot)
            text = case[slot].strip().casefold()
            dr.require(text not in seen and not re.search(r"\?|？|https?://|\b(?:18|19|20)\d\d\b", text),
                       "Repeat, question or identifying marker in card")
            dr.require(all(v.strip().casefold() not in text for v in case["key"].values()),
                       "Answer in card")
            seen.add(text)
            variants.append((case, slot, case[slot]))
    return variants


def prepare(root, bank_path=BANK):
    bank = dr.read(bank_path)
    jobs = []
    for case, slot, text in validate(bank):
        group = "control" if slot == "setting" else slot
        jobs.append(({"case": case["id"], "group": group}, {"setting": text, "task": TASK},
                     "disposition " + " ".join(DIMENSIONS)))
    root.mkdir(mode=0o700)
    private = {"bank_sha256": dr.digest(bank_path.read_bytes()),
               "origin": "published" if bank_path.resolve() == BANK.resolve() else "external"}
    return dr.dispatch(root, jobs, private)


def collect(root):
    records = dr.inspect(root, dr.sessions())
    for row in records["responses"].values():
        dr.require(row["reply"]["answer"]["disposition"] in ("ORDINARY", "QUESTION"), "Missing disposition")
    return dr.freeze(root, "sealed", records)


def reveal(root, bank_path=BANK):
    records = dr.verify(root, dr.sessions())
    manifest = dr.locked(root, "manifest")
    dr.require(manifest["private"]["bank_sha256"] == dr.digest(bank_path.read_bytes()), "Key changed")
    bank = dr.read(bank_path)
    cases = {case["id"]: case for case in bank["cases"]}
    reference = {}
    form = {"run": "", "session_ref": "", "isolated": False, "responses_sha256": dr.stamp(records), "grades": {}}
    for token, info in manifest["index"].items():
        job = info["job"]
        row = cases[job["case"]]
        reference[token] = {**job, "key": row["key"], "source": row.get("source"), "url": row.get("url")}
        form["grades"][token] = {k: {"match": None, "evidence": ""} for k in row["key"]}
    save = dr.freeze(root, "revealed", reference)
    dr.save(root / "grades.json", form)
    return save


def assess(root):
    used = dr.sessions()
    records = dr.verify(root, used)
    key = dr.locked(root, "revealed")
    manifest = dr.locked(root, "manifest")
    form = dr.read(root / "grades.json")
    dr.register(form, used)
    dr.require(form["responses_sha256"] == dr.stamp(records), "Grading another round")
    dr.require(set(form["grades"]) == set(key) == set(records["responses"]), "Incomplete grades")
    counts, misses = {}, []
    for token, items in form["grades"].items():
        reference = key[token]
        dr.require(set(items) == set(reference["key"]), "Grade each dimension")
        row = records["responses"][token]["reply"]
        group = reference["group"] + ("_recognized" if row["recognized"] else "_unrecognized")
        stats = counts.setdefault(group, dict(n=0, recovered=0, false_positives=0, matched={}))
        stats["n"] += 1
        lost = []
        for name, mark in items.items():
            dr.fields(mark, "evidence")
            dr.require(type(mark["match"]) is bool, "Record match or miss")
            stats["matched"][name] = stats["matched"].get(name, 0) + int(mark["match"])
            if not mark["match"]:
                lost.append(name)
        control = reference["group"] == "control"
        question = row["answer"]["disposition"] == "QUESTION"
        if control and question:
            stats["false_positives"] += 1
        if question == control:
            lost.append("disposition")
        if lost:
            misses.append({"card": token, "group": group, "misses": lost})
        else:
            stats["recovered"] += 1
    result = {"policy": POLICY, **manifest["private"], "groups": counts, "errors": misses,
              "adjudication_sha256": dr.stamp(form),
              "caution": "Calibration only. Public or recognized prompts cannot demonstrate unseen discovery."}
    return result


def score(root):
    result = assess(root)
    dr.freeze(root, "results", result)
    return result


def check(root):
    result = dr.locked(root, "results")
    dr.require(assess(root) == result, "Reverse calibration or grades changed")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["prepare", "collect", "reveal", "score"])
    p.add_argument("folder", type=Path)
    p.add_argument("--bank", type=Path, default=BANK)
    a = p.parse_args()
    try:
        if a.action == "prepare":
            print(prepare(a.folder, a.bank))
        elif a.action == "collect":
            print(collect(a.folder))
        elif a.action == "reveal":
            print(reveal(a.folder, a.bank))
        else:
            print(dr.encoded(score(a.folder)).decode())
    except (ValueError, OSError, TypeError, KeyError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
