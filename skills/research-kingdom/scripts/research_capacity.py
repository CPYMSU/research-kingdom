"""CRS-V1.0: fixed-denominator economics research capacity and current governance."""
import argparse
import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

PROTOCOL = "CRS-V1.0"
PROFILE = "ECONOMICS"
WEIGHTS = {"CR01": 20, "CR02": 20, "CR03": 20, "CR04": 15, "CR05": 15, "CR06": 10}
OWNERS = {"CR01": "taste", "CR02": "output", "CR03": "academic", "CR04": "academic", "CR05": "output", "CR06": "taste"}
SUBS = {"CR03": {"ER01": 15, "ER02": 20, "ER03": 20, "ER04": 20, "ER05": 15, "ER06": 10},
        "CR04": {"MR01": 15, "MR02": 30, "MR03": 25, "MR04": 20, "MR05": 10}}
STATES = ("ZERO", "ASSESSED", "NE", "ABSTAIN")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def label(x, name):
    require(isinstance(x, str) and x.strip() and x.strip().lower() not in ("ne", "n/a", "unknown", "tbd", "none", "-", "..."), f"{name}: substantive text required")
    return x.strip()


def unique(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, f"Duplicate JSON key {k}")
        out[k] = v
    return out


def invalid_constant(x):
    raise ValueError(f"Invalid number {x}")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique, parse_constant=invalid_constant, parse_float=Decimal)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def display(x):
    if x is None:
        return None
    n = x * 100 + Fraction(1, 2)
    return (n.numerator // n.denominator) / 100


def number(x, name):
    require(type(x) is int and 0 <= x <= 100, f"{name}: integer 0–100 required")
    return Fraction(x)


def threshold(x, name):
    require(type(x) in (int, float, str, Decimal), f"{name}: numeric threshold required")
    try:
        n = Fraction(str(x))
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"{name}: invalid threshold") from None
    require(0 <= n <= 100, f"{name}: threshold outside 0–100")
    return n


def indexed(rows, expected, name):
    require(isinstance(rows, list), f"{name}: array required")
    out = {}
    for row in rows:
        require(isinstance(row, dict), f"{name}: object required")
        key = row.get("id")
        require(key in expected and key not in out, f"{name}: invalid/duplicate ID {key}")
        out[key] = row
    require(set(out) == set(expected), f"{name}: all fixed IDs required; use ZERO, NE or ABSTAIN explicitly")
    return out


def findings(row, name):
    ids = row.get("result_ids", [])
    require(isinstance(ids, list), f"{name}: result_ids array required")
    ids = [label(x, name + ".result_ids") for x in ids]
    require(len(ids) == len(set(ids)), f"{name}: repeated result IDs")
    return ids


def disposition(row, name):
    state = row.get("status")
    require(state in STATES, f"{name}: invalid status; no N/A or skipped weight")
    label(row.get("reason"), name + ".reason")
    label(row.get("locator"), name + ".locator")
    if state == "ABSTAIN":
        label(row.get("next_reviewer"), name + ".next_reviewer")
    if state == "ZERO":
        require(type(row.get("score")) is int and row["score"] == 0, f"{name}: ZERO requires score 0")
        require(row.get("absence_verified") is True, f"{name}: ZERO needs confirmed absence")
        return Fraction(0)
    if state == "ASSESSED":
        return number(row.get("score"), name + ".score")
    require("score" in row and row["score"] is None, f"{name}: unresolved score must be null")
    return None


def dimensions(record):
    require(record.get("protocol") == PROTOCOL and record.get("profile") == PROFILE, "Use CRS-V1.0 ECONOMICS profile")
    rows = indexed(record.get("dimensions"), WEIGHTS, "dimensions")
    scores = {}
    for key, row in rows.items():
        require(row.get("owner") == OWNERS[key], f"{key}: wrong responsible institute")
        label(row.get("review_ref"), key + ".review_ref")
        ids = findings(row, key)
        if key in SUBS and row.get("status") == "ASSESSED":
            require(row.get("score") is None and "score" in row, f"{key}: calculate from subcriteria, do not supply score")
            label(row.get("reason"), key + ".reason")
            label(row.get("locator"), key + ".locator")
            require(ids and row.get("completed_result_verified") is True, f"{key}: actual completed result required")
            sub = indexed(row.get("components"), SUBS[key], key)
            parts = {k: disposition(v, k) for k, v in sub.items()}
            require(all(v is not None for v in parts.values()), f"{key}: unresolved component; mark dimension NE or ABSTAIN")
            scores[key] = sum((parts[k] * w / 100 for k, w in SUBS[key].items()), Fraction())
        else:
            require(not row.get("components"), f"{key}: components only in assessed ERQ/MRQ")
            scores[key] = disposition(row, key)
            if row["status"] == "ZERO":
                require(not ids, f"{key}: absent result cannot list completed results")
            if row["status"] == "ASSESSED":
                require(ids, f"{key}: evidence/result IDs required")
    return rows, scores


def arithmetic(scores):
    require(set(scores) == set(WEIGHTS), "Fixed six dimensions required")
    for k, v in scores.items():
        require(v is None or isinstance(v, Fraction) and 0 <= v <= 100, f"{k}: invalid score")
    floor = sum((v * WEIGHTS[k] / 100 for k, v in scores.items() if v is not None), Fraction())
    unknown = sum(WEIGHTS[k] for k, v in scores.items() if v is None)
    return floor if not unknown else None, floor, floor + unknown


def assess(record, manuscript, *, joint_plan=None, seals=()):
    for k in ("work_id", "version", "manuscript_id", "scope"):
        label(record.get(k), k)
    require(record.get("source_sha256") == digest(manuscript), "Manuscript digest mismatch")
    require(record.get("scope_kind") in ("FULL", "SCOPED"), "Declare FULL or SCOPED")
    rows, scores = dimensions(record)
    total, lower, upper = arithmetic(scores)
    aqs, science, execution, sealed_rows, policy = None, "HOLD", "ROLE_PERSPECTIVES", {}, None
    if joint_plan is not None:
        import institute_review as joint
        import agent_review
        plan = joint.read(Path(joint_plan))
        require(plan.get("protocol") == joint.PROTOCOL, "CRS requires current /4 academic plan")
        for k in ("work_id", "version", "scope"):
            require(plan.get(k) == record[k], f"Joint plan {k} mismatch")
        require(plan["source"]["sha256"] == record["source_sha256"], "Joint plan source mismatch")
        policy = plan.get("score_policy")
        checked = joint.check(Path(joint_plan), [Path(s) for s in seals])
        science = checked["composite"]["scientific_status"]
        execution = checked["review_execution"]["status"]
        aqs = checked["composite"]
        for path in seals:
            entry = joint.read(Path(path))
            judgment_path, _ = agent_review.quality_file(entry["lead_judgment"], Path(path).parent)
            judgment = joint.read(judgment_path)
            for row in judgment.get("crs_rows", []):
                key = row.get("id")
                require(key in OWNERS and OWNERS[key] == entry["institute"] and key not in sealed_rows, "Wrong/duplicate sealed CRS dimension")
                require(row == rows[key], f"{key}: capacity row differs from sealed lead judgment")
                sealed_rows[key] = row
    else:
        require(not seals, "Seals require their joint plan")
    formal = (total is not None and record["scope_kind"] == "FULL" and execution == "INDEPENDENT_RECORDED"
              and science == "PASS" and aqs is not None and aqs["status"] == "ASSESSED"
              and aqs.get("assessed_scope") == record["scope"] and set(sealed_rows) == set(WEIGHTS))
    status = "ASSESSED" if formal else "INCOMPLETE" if total is None else "DIAGNOSTIC" if science != "PASS" else "PROVISIONAL"
    return {"protocol": PROTOCOL, "profile": PROFILE, **{k: record[k] for k in ("work_id", "version", "manuscript_id", "source_sha256", "scope", "scope_kind")},
            "status": status, "scientific_status": science, "review_execution": execution,
            "score_policy": policy, "aqs": aqs, "crs": display(total), "exact_crs": str(total) if total is not None else None,
            "formal_crs": display(total) if formal else None, "known_points": display(lower), "possible_upper_bound": display(upper),
            "dimensions": {k: {"weight": WEIGHTS[k], "status": rows[k]["status"], "score": display(v), "exact_score": str(v) if v is not None else None, "sealed": k in sealed_rows} for k, v in scores.items()},
            "open": [k for k, v in scores.items() if v is None], "reassign": [k for k, r in rows.items() if r["status"] == "ABSTAIN"]}


def qualification(review, rule):
    profile = rule.get("seat_profile")
    require(profile in ("comprehensive", "specialist"), "Declare seat_profile")
    minimum = threshold(rule.get("overall_minimum"), "overall_minimum")
    minima = rule.get("dimension_minima", {})
    require(isinstance(minima, dict) and set(minima) <= set(WEIGHTS), "Invalid dimension minima")
    require(profile != "specialist" or minima, "Specialist seat needs explicit dimension minima")
    minima = {k: threshold(v, k) for k, v in minima.items()}
    novelty = rule.get("novelty_minimum")
    novelty = None if novelty is None else threshold(novelty, "novelty_minimum")
    if review is None or review["status"] != "ASSESSED":
        return {"eligible": False, "candidate": False, "reasons": ["current_formal_crs_required"]}
    overall = Fraction(review["exact_crs"] if profile == "comprehensive" else review["aqs"]["raw_score"])
    reasons = []
    if overall < minimum:
        reasons.append("overall_below_threshold")
    for k, n in minima.items():
        if Fraction(review["dimensions"][k]["exact_score"]) < n:
            reasons.append(k + "_below_threshold")
    candidate = not reasons and novelty is not None and Fraction(review["dimensions"]["CR02"]["exact_score"]) < novelty
    if candidate:
        reasons.append("novelty_below_threshold")
    return {"eligible": not reasons, "candidate": candidate, "reasons": reasons, "exact_overall": str(overall)}


def strength(reviews, work_ids):
    n = len(work_ids)
    out = {}
    for k in WEIGHTS:
        known = [Fraction(r["dimensions"][k]["exact_score"]) for r in reviews.values() if r["status"] == "ASSESSED"]
        total = sum(known, Fraction())
        out[k] = {"verified_works": len(known), "registered_works": n, "verified_mean": display(total / len(known)) if known else None,
                  "all_work_lower_bound": display(total / n) if n else None,
                  "all_work_upper_bound": display((total + 100 * (n - len(known))) / n) if n else None}
    return out


def portfolio(record, folder):
    import audit
    require(record.get("governance_protocol") == PROTOCOL, "Declare CRS-V1.0 governance")
    folder = Path(folder)
    work_ids = {label(w.get("work_id"), "work_id") for w in record.get("works", [])}
    reviews = {}
    for item in record.get("capacity_records", []):
        ref = folder / label(item.get("record"), "capacity record")
        plan = item.get("joint_plan")
        result = assess(read(ref), folder / label(item.get("manuscript"), "manuscript"),
                        joint_plan=folder / plan if plan else None, seals=[folder / s for s in item.get("seals", [])])
        wid = result["work_id"]
        require(wid in work_ids and wid not in reviews, "One current review per registered work")
        reviews[wid] = result
    legacy = {"works": record.get("works", []), "appointments": []}
    decisions, seat_rules = [], {}
    for app in record.get("appointments", []):
        app = dict(app)
        rule = app.get("qualification", {})
        name = label(app.get("name"), "seat name").casefold()
        require(name not in seat_rules or seat_rules[name] == rule, "Use identical qualification rule for competing seat candidates")
        seat_rules[name] = rule
        review = reviews.get(app.get("work_id"))
        if review is not None and (review["manuscript_id"] != app.get("manuscript_id") or review["source_sha256"] != app.get("manuscript_sha256")):
            review = None
        q = qualification(review, rule)
        decisions.append(q)
        # Use the legacy submission/approval/conflict verifier, but never trust supplied overall scores.
        app.pop("assessment", None)
        app["assessment"] = {"reference": "CRS-V1.0 verified capacity qualification", "overall_score": 100 if q["eligible"] or q["candidate"] else None,
                             "overall_minimum": 100, "hard_gates_passed": q["eligible"] or q["candidate"],
                             "novelty_score": 0 if q["candidate"] else 100, "novelty_minimum": 100}
        legacy["appointments"].append(app)
    result = audit.portfolio(legacy)
    for app, q in zip(result["appointments"], decisions):
        app["capacity_qualification"] = q
    ranking = sorted((r for r in reviews.values() if r["status"] == "ASSESSED"), key=lambda r: (-Fraction(r["exact_crs"]), r["work_id"]))
    require(len({r["score_policy"] for r in ranking}) <= 1,
            "These reviews use different score scales. Keep one portfolio for each scale or assess the earlier works again")
    result.update(governance_protocol=PROTOCOL, capacity_reviews=reviews,
                  capacity_ranking=[r["work_id"] for r in ranking], strength=strength(reviews, work_ids),
                  unresolved_capacity=sorted(work_ids - {r["work_id"] for r in ranking}))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="mode", required=True)
    a = cmd.add_parser("assess")
    a.add_argument("record", type=Path)
    a.add_argument("--manuscript", required=True, type=Path)
    a.add_argument("--joint-plan", type=Path)
    a.add_argument("--seal", action="append", type=Path, default=[])
    p = cmd.add_parser("portfolio")
    p.add_argument("record", type=Path)
    for sub in (a, p):
        sub.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        rec = read(args.record)
        result = assess(rec, args.manuscript, joint_plan=args.joint_plan, seals=args.seal) if args.mode == "assess" else portfolio(rec, args.record.parent)
        output = json.dumps(result, ensure_ascii=False, indent=2)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                f.write(output + "\n")
        print(output)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        parser.exit(2, f"Invalid CRS record: {e}\n")


if __name__ == "__main__":
    main()
