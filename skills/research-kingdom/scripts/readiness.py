"""Per-reviewer six-question manuscript screen tied to the same sources and argument maps."""
import argparse
import opportunities
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from claim_support import evaluate, require
from defensive import gate as unexplained
from sentence_check import running, units

DIMENSIONS = {
    "D1": "Introduction, context and relevant references",
    "D2": "Research design",
    "D3": "Methods",
    "D4": "Presentation of results",
    "D5": "Conclusions supported by results",
    "D6": "Clarity of all figures and tables",
}
IMPACT = {"YES": "clear", "CAN": "minor", "MUST": "material", "NA": "unknown", "NE": "unknown"}
FIELDS = {"grade", "impact", "where", "finding", "challenge", "action"}
PLAN = {"version", "scope", "proposition", "agents", "files", "arguments", "visuals"}
# See references/system-thinking.md. Plans locked before this standard have no "system", and those of version 3.6 name no
# object. Both are checked as before.
VERDICTS = ("SYSTEM", "HALF", "PHENOMENON")
QUOTED = re.compile(r"[“\"「]([^”\"」]{15,})[”\"」]")
PLACES = ("question", "result", "explanation", "conclusion")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"Duplicate key {key}")
        obj[key] = value
    return obj


def parse(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def real(value):
    return (isinstance(value, str) and any(c.isalnum() for c in value)
            and value.strip().casefold() not in {"tbd", "todo", "none", "n/a", "ok", "pass",
                                                  "yes", "checked", "unknown", "待填", "通過"})


def manifest(path, new=False):
    raw = path.read_bytes()
    spec = parse(raw)
    require(isinstance(spec, dict) and set(spec) - {"system"} == PLAN, "Invalid plan fields")
    require("system" in spec or not new,
            "Quote the widest claim of the work and name its object under system, as references/readiness.md describes")
    require(real(spec["version"]) and real(spec["scope"]), "Missing version or scope")
    require(spec["proposition"] in ("candidate","approved","absent"), "Record proposition status")
    for key in ("agents", "visuals"):
        values = spec[key]
        require(isinstance(values, list) and all(real(v) for v in values) and
                len(set(values)) == len(values), f"Invalid or duplicated {key}")
    require(spec["agents"] and all(re.fullmatch(r"[a-zA-Z0-9_-]+", a) for a in spec["agents"]),
            "Name the full assigned review roster")
    require(isinstance(spec["files"], dict) and spec["files"] and isinstance(spec["arguments"], dict)
            and spec["arguments"], "Need locked artifacts and claim maps")
    require(set(spec["arguments"]) < set(spec["files"]), "Bind arguments and manuscript separately")
    paths = set()
    for key, row in spec["files"].items():
        require(real(key) and not re.search(r"\s", key) and isinstance(row, dict)
                and set(row) == {"path","sha256"} and real(row["path"]), f"Invalid file record {key}")
        file = (path.parent / row["path"]).resolve()
        require(file not in paths, f"Duplicate input {key}")
        paths.add(file)
        require(digest(file.read_bytes()) == row["sha256"], f"Source changed: {key}")
    if "system" in spec:
        row = spec["system"]
        require(isinstance(row, dict) and set(row) - {"object"} == {"claim", "where"} and real(row["claim"])
                and isinstance(row["where"], str), "system needs the quoted claim and where it stands")
        require(real(row["object"]) if "object" in row else not new, "system names the object that the work examined")
        source, _, locator = row["where"].partition(" ")
        require(source in spec["files"] and source not in spec["arguments"] and real(locator),
                "system: name a locked source and specific location")
    if new:
        for key in set(spec["files"]) - set(spec["arguments"]):
            file = (path.parent / spec["files"][key]["path"]).resolve()
            if file.suffix.lower() in (".docx", ".md", ".txt"):
                stop = [hit for hit in unexplained(running(units(file)[1])) if hit[1] == "abstract"]
                require(not stop, f"{key}: the abstract reports a verdict or a doubt. Give the finding, what is new and what "
                                  f"follows, and keep the test with its reason in the body: {stop[0][2] if stop else ''}")
    return spec, digest(raw)


def check_report(row, agent, spec, seal):
    require(isinstance(row, dict) and set(row) == {"agent", "run", "lock", "visuals", "judgments"} | set(spec) & {"system"},
            "Invalid report keys")
    if "system" in spec:
        found, alone = row["system"], {"stands"} if "object" in spec["system"] else set()
        require(isinstance(found, dict) and set(found) == {"verdict", "without_object", "reason"} | alone
                and found["verdict"] in VERDICTS and real(found["reason"]),
                "system needs a verdict, the claim without its object, a reason and what stands when the object stands alone")
        stands = found.get("stands", [])
        require(isinstance(stands, list) and all(place in PLACES for place in stands),
                "system.stands names some of these places: " + ", ".join(PLACES))
        require(not stands or found["verdict"] == "PHENOMENON",
                "system: a work proves no system while its argument still stands when the object stands alone")
        require(real(found["without_object"]) or found["verdict"] == "PHENOMENON" and found["without_object"] == "",
                "system: say what remains when the object is taken out")
    require(row["agent"] == agent and row["lock"] == seal and real(row["run"]),
            "Wrong reviewer, run or lock")
    visuals = row["visuals"]
    require(isinstance(visuals, list) and all(real(v) for v in visuals) and
            len(set(visuals)) == len(visuals) and set(visuals) <= set(spec["visuals"]),
            "Invalid rendering coverage")
    scores = row["judgments"]
    require(isinstance(scores, dict) and set(scores) == set(DIMENSIONS), "Need all six answers")
    findings = set()
    for key, item in scores.items():
        require(isinstance(item, dict) and set(item) == FIELDS
                and isinstance(item["grade"], str) and all(real(item[k]) for k in FIELDS - {"grade"}),
                f"{key}: missing evidence, challenge, action or grade")
        require(item["grade"] in IMPACT and IMPACT[item["grade"]] == item["impact"],
                f"{key}: grade and impact disagree")
        source, _, locator = item["where"].partition(" ")
        require(source in spec["files"] and source not in spec["arguments"] and real(locator),
                f"{key}: name a locked source and specific location")
        require(item["finding"].strip() not in findings, f"{key}: repeated assessment")
        if "object" in spec.get("system", {}):  # reports under earlier plans stay as they were written
            bare = [hit for text in QUOTED.findall(item["action"]) for hit in unexplained([text], whole=True)
                    if "abstract" in item["action"].casefold() or unexplained([text])]
            require(not bare, f"{key}: the proposed wording states a verdict without its analysis. Ask for the reason and "
                              f"what follows from it, or for a narrower claim: {bare[0][2] if bare else ''}")
        findings.add(item["finding"].strip())
    return scores


def assess(path, votes, expected):
    spec, seal = manifest(path)
    require(expected == seal, "Changed plan. Verify the original roster and the frozen inputs")
    holds, gaps, matrix, receipts, graphs, system = [], [], {}, {}, {}, {}
    runs, replies = set(), set()
    for label, standard in spec["arguments"].items():
        require(standard in ("supported", "conditional"), f"Unsupported claim type {label}")
        file = spec["files"][label]
        raw = (path.parent / file["path"]).read_bytes()
        require(digest(raw) == file["sha256"], f"Argument changed: {label}")
        result = evaluate(parse(raw))
        graphs[label] = {k: result[k] for k in ("root","status","depth","required_depth","review")}
        if result["status"] in ("unresolved", "contradicted") or (
                standard == "supported" and result["status"] != "supported"):
            holds.append(f"{label}: {result['status']} at {result['root']}")
    require(votes.is_dir(), "Need a review directory")
    extra = {f.stem for f in votes.glob("*.json")} - set(spec["agents"])
    if extra:
        gaps.append(f"Unreconciled reviewers: {sorted(extra)}")
    for agent in spec["agents"]:
        try:
            raw = (votes / (agent + ".json")).read_bytes()
            row = parse(raw)
            scores = check_report(row, agent, spec, seal)
            content = tuple((k, scores[k]["finding"].strip().casefold()) for k in DIMENSIONS)
            require(row["run"].strip() not in runs and content not in replies, "Reused run or report")
            runs.add(row["run"].strip())
            replies.add(content)
            receipts[agent] = {"run": row["run"], "sha256": digest(raw)}
            missing = set(spec["visuals"]) - set(row["visuals"])
            if missing:
                gaps.append(f"{agent}/D6: no rendered check for {sorted(missing)}")
            if "system" in spec:
                system[agent] = row["system"]["verdict"]
                if system[agent] == "PHENOMENON":
                    stands = ", ".join(row["system"].get("stands", []))
                    holds.append(f"{agent}/system: the work proves no system"
                                 + (f", and this stands when the object stands alone: {stands}" if stands else "")
                                 + f". {row['system']['reason']}")
            matrix[agent] = {key: scores[key]["grade"] for key in DIMENSIONS}
            for key, grade in matrix[agent].items():
                if grade == "MUST":
                    holds.append(f"{agent}/{key}: {scores[key]['where']}")
                elif grade not in ("YES", "CAN"):
                    gaps.append(f"{agent}/{key}: {grade}")
        except (OSError, ValueError) as exc:
            gaps.append(f"{agent}: {exc}")
    counts = Counter(v for row in matrix.values() for v in row.values())
    return dict(status="HOLD" if holds else "INCOMPLETE" if gaps else "PASS", lock=seal,
                version=spec["version"], agents=spec["agents"], expected=len(spec["agents"])*6,
                counts=dict(counts), matrix=matrix, arguments=graphs, holds=holds, gaps=gaps,
                system=system if "system" in spec else "Not asked by this earlier plan",
                reports=receipts, scope="Six-question internal check only. No submission authority.")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for mode in ("lock", "check"):
        sub = modes.add_parser(mode)
        sub.add_argument("plan", type=Path)
        if mode == "check":
            sub.add_argument("votes", type=Path)
            sub.add_argument("--lock", required=True)
    args = parser.parse_args()
    try:
        if args.mode == "lock":
            spec, key = manifest(args.plan, new=True)
            print(json.dumps(dict(lock=key, agents=spec["agents"], dimensions=DIMENSIONS), indent=2))
            return 0
        result = assess(args.plan, args.votes, args.lock)
        spec, _ = manifest(args.plan)
        sources = [v for k, v in spec["files"].items() if k not in spec["arguments"]]
        if result["status"] != "INCOMPLETE" and sources:
            opportunities.snapshot(args.plan.parent, args.plan.stem + ".readiness", result,
                                   sources[0]["sha256"], "Readiness", result["status"])
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    sys.exit(main())
