#!/usr/bin/env python3
"""Calculate research review scores and count documented portfolio outcomes."""

import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
import json
from pathlib import Path
import re
import sys


ACADEMIC = dict(zip((f"A{i:02}" for i in range(1, 7)), (25, 20, 20, 15, 10, 10)))
DOCUMENT_CRITERIA = {key: weight for key, weight in ACADEMIC.items() if key != "A06"}
NOVELTY = dict(zip((f"N{i:02}" for i in range(1, 6)), (30, 25, 20, 15, 10)))
CORE_PROPOSITION = tuple(f"CP{i:02}" for i in range(1, 7))
PROPOSITION_STATUSES = ("SUFFICIENT", "PARTIAL", "MISSING", "NE")
VISUAL = dict(zip((f"V{i:02}" for i in range(1, 6)), (25, 20, 25, 20, 10)))
DEFENSE = dict(zip(
    (f"E{i:02}" for i in range(1, 17)),
    (8, 5, 7, 6, 9, 8, 8, 7, 6, 8, 5, 6, 4, 5, 5, 3),
))
GRADE_MINIMA = (95, 90, 85, 80, 75, 70, 60, 50, 0)
TRACKED_STATUSES = ("active_submission", "accepted", "online_first", "issue_published")


def obj(value, field):
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    return value


def array(value, field):
    if not isinstance(value, list):
        raise ValueError(f"{field} must be an array")
    return value


def label(value, field, *, optional=False):
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def option(value, choices, field):
    if value not in choices:
        raise ValueError(f"{field} must be one of: {', '.join(choices)}")
    return value


def flag(value, field):
    if value is None:
        return False
    if type(value) is not bool:
        raise ValueError(f"{field} must be true or false")
    return value


def seat_score(value, field, *, optional=False):
    if value is None and optional:
        return None
    if type(value) not in (int, Decimal) or not 0 <= value <= 100:
        unit = "a number from 0 to 100, or null" if optional else "a number from 0 to 100"
        raise ValueError(f"{field} must be {unit}")
    return value


def read_criteria(values, weights, maximum, field):
    values = obj(values, field)
    unknown = values.keys() - weights.keys()
    if unknown:
        raise ValueError(f"{field} contains unsupported IDs: {', '.join(sorted(unknown))}")

    criteria = dict.fromkeys(weights)
    for key, entry in values.items():
        if entry is None:
            continue
        path = f"{field}.{key}"
        entry = obj(entry, path)
        score = entry.get("score")
        if score is not None:
            number_types = (int,) if maximum == 5 else (int, Decimal)
            if type(score) not in number_types or not 0 <= score <= maximum:
                unit = "integer" if maximum == 5 else "number"
                raise ValueError(f"{path}.score must be a {unit} from 0 to {maximum}, or null")
        criteria[key] = {
            "score": None if score is None else Fraction(score),
            "location": label(entry.get("location"), f"{path}.location", optional=score is None),
            "reason": label(entry.get("reason"), f"{path}.reason", optional=score is None),
        }
    return criteria


def decimal_value(value):
    with localcontext() as context:
        # Allow enough precision for both terminating scores and ratios with
        # repeating decimals.
        context.prec = len(str(value.numerator)) + 4 * len(str(value.denominator)) + 6
        return Decimal(value.numerator) / Decimal(value.denominator)


def display(value, decimal_places=2):
    if value is None:
        return None
    number = decimal_value(value)
    return float(number.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if decimal_places == 1 else round(number, 2))


def score_section(criteria, weights, maximum, *, complete_depth, decimal_places=2):
    scored = {
        key: entry["score"] for key, entry in criteria.items()
        if entry is not None and entry["score"] is not None
    }
    assessed = sum(weights[key] for key in scored)
    unscored = sum(weights.values()) - assessed
    weighted = sum((score * weights[key] / maximum for key, score in scored.items()), Fraction())
    partial = weighted if assessed else None
    official = weighted if complete_depth and unscored == 0 else None
    grade = None if official is None else next(
        rank for rank, minimum in enumerate(GRADE_MINIMA, start=1) if official >= minimum
    )
    return {
        "score": display(official, decimal_places),
        "raw_score": None if official is None else format(decimal_value(official), "f"),
        "grade": grade,
        "partial_score": display(partial, decimal_places),
        "assessed_weight": assessed,
        "unscored_weight": unscored,
        "weighted_points": display(weighted, decimal_places),
        "criteria": {
            key: None if entry is None else {**entry, "score": display(entry["score"], decimal_places)}
            for key, entry in criteria.items()
        },
    }, official


def novelty_section(record):
    criteria = read_criteria(record.get("criteria", {}), NOVELTY, 100, "novelty.criteria")
    comparators = []
    for index, item in enumerate(array(record.get("comparators", []), "novelty.comparators")):
        path = f"novelty.comparators[{index}]"
        item = obj(item, path)
        comparators.append({
            "reference": label(item.get("reference"), f"{path}.reference"),
            "location": label(item.get("location"), f"{path}.location"),
            **{field: label(item.get(field), f"{path}.{field}", optional=True)
               for field in ("prior_result", "advance", "limits", "testable_difference")},
        })
    proposition = criteria["N01"]
    if proposition is not None and proposition["score"] is not None and not comparators:
        raise ValueError("novelty.comparators is required for a scored N01")

    result, score = score_section(criteria, NOVELTY, 100, complete_depth=True, decimal_places=1)
    result["comparators"] = comparators
    for field in ("search_scope", "search_date"):
        result[field] = label(record.get(field), f"novelty.{field}", optional=True)
    minimum = record.get("minimum_score")
    if minimum is not None:
        if type(minimum) not in (int, Decimal) or not 0 <= minimum <= 100:
            raise ValueError("novelty.minimum_score must be a number from 0 to 100, or null")
        status = "hold" if score is None else "pass" if score >= Fraction(minimum) else "fail"
        result["gate"] = {"minimum_score": float(minimum), "status": status}
    return result, score


def core_proposition_fields(record, *, required):
    paragraph = label(record.get("core_proposition"), "core_proposition", optional=not required)
    if paragraph is not None:
        lines = paragraph.splitlines()
        if any(not line.strip() or re.match(r"^\s*(?:#{1,6}\s|[>+*-]\s|\d+[.)]\s)", line) for line in lines):
            raise ValueError("core_proposition must be one prose paragraph")
        paragraph = " ".join(line.strip() for line in lines)
        if required and len(re.findall(r"\*\*[^\s*](?:[^*]*?[^\s*])?\*\*", paragraph)) < 2:
            raise ValueError("core_proposition must mark the opening claim and closing implication in bold")

    field = "core_proposition_checks"
    checks = obj(record.get(field, {}), field)
    unknown = checks.keys() - set(CORE_PROPOSITION)
    if unknown:
        raise ValueError(f"{field} contains unsupported IDs: {', '.join(sorted(unknown))}")
    if required and len(checks) != len(CORE_PROPOSITION):
        raise ValueError(f"{field} must include CP01 through CP06")

    normalized = {}
    for key in CORE_PROPOSITION:
        if key not in checks:
            continue
        path = f"{field}.{key}"
        check = obj(checks[key], path)
        status = option(check.get("status"), PROPOSITION_STATUSES, f"{path}.status")
        has_evidence = status in ("SUFFICIENT", "PARTIAL")
        normalized[key] = {"status": status}
        for name, optional in (("location", not has_evidence), ("reason", has_evidence)):
            value = check.get(name)
            if optional and isinstance(value, str) and not value.strip():
                value = None
            normalized[key][name] = label(value, f"{path}.{name}", optional=optional)
    return {"core_proposition": paragraph, field: normalized}


def review_dispatch(record, agent_record):
    from agent_review import FINAL_PROFILES, FRAMEWORK_VERSION, INTERPRETATION_ONLY, validate
    from chair_quotes import manuscript_paragraphs

    if agent_record is None:
        return "Supply the completed Agent record with --agent-record for a current full-paper grade."
    folder = agent_record.resolve().parent
    try:
        plan = read_json(agent_record)
    except (OSError, ValueError) as error:
        return f"Verify the Agent record: {error}"
    if plan.get("review_mode") == INTERPRETATION_ONLY:
        raise ValueError("An interpretation-only plan uses the institute lead's judgment. "
                         "Use institute_review.py for the Three-Institute Review.")
    try:
        if plan.get("framework_version") != FRAMEWORK_VERSION or plan.get("profile") not in FINAL_PROFILES:
            return "Use a current full-paper Agent record."
        verification = validate(plan, folder)
    except (OSError, ValueError) as error:
        return f"Verify the Agent record: {error}"
    if verification["workflow"] != "COMPLETE":
        return "\n".join(verification["pending"])
    if record.get("sha256") != plan["sources"][0]["sha256"]:
        return "The reviewed manuscript SHA-256 must match the completed Agent record."
    source = plan["core_proposition"]["source"]
    if record.get("core_proposition_sha256") != source["sha256"]:
        return "The approved core proposition SHA-256 must match the completed Agent record."
    reviewed = record.get("core_proposition")
    paragraphs = manuscript_paragraphs(folder / source["path"]) or []
    sections = re.split(r"(?im)^ {0,3}#{1,6}[ \t]+exact proposition[ \t]*#*[ \t]*$",
                        "\n\n".join(paragraphs), maxsplit=1)
    if len(sections) == 2:
        exact_section = re.split(r"(?m)^ {0,3}#{1,6}[ \t]+", sections[1], maxsplit=1)[0]
        paragraphs = [exact_section]
    if not isinstance(reviewed, str) or not any(
        proposition_text(paragraph) == proposition_text(reviewed) for paragraph in paragraphs
    ):
        return "Use the complete author-approved proposition paragraph in the scoring record."
    return None


def proposition_text(paragraph):
    lines = [re.sub(r"^>\s?", "", line.lstrip()) for line in paragraph.splitlines()
             if not re.match(r"^\s*#{1,6}\s+", line)]
    return " ".join(" ".join(lines).replace("**", "").split())


def review(record, *, agent_record=None):
    version = option(record.get("rubric_version", "2.0"), ("2.0", "2.1", "2.2", "2.3", "2.4", "2.5"), "rubric_version")
    uses_novelty = version != "2.0"
    if "novelty" in record and not uses_novelty:
        raise ValueError("novelty requires rubric_version 2.1 through 2.5")
    depth = option(record.get("review_depth"), ("R0", "R1", "R2", "R3"), "review_depth")
    scope = record.get("scope")
    if scope is not None:
        option(scope, ("full_document", "passage", "abstract", "visual", "mixed"), "scope")
    full_review = depth != "R0" and scope in (None, "full_document")
    checks_dispatch = full_review and record.get("framework_version") == "2.6"
    dispatch_issue = review_dispatch(record, agent_record) if checks_dispatch else None
    proposition = {}
    if version in ("2.2", "2.3", "2.4", "2.5"):
        proposition = core_proposition_fields(record, required=full_review or (depth != "R0" and "defense" in record))

    visual_record = obj(record.get("visuals", {}), "visuals")
    visual_status = option(
        visual_record.get("status", "not_inspected"),
        ("inspected", "not_inspected", "not_applicable"),
        "visuals.status",
    )
    visual_criteria = read_criteria(visual_record.get("criteria", {}), VISUAL, 100, "visuals.criteria")
    if visual_status != "inspected" and any(
        entry is not None and entry["score"] is not None for entry in visual_criteria.values()
    ):
        raise ValueError("visuals.status must be inspected before assigning a visual score")
    visuals, visual_score = score_section(visual_criteria, VISUAL, 100, complete_depth=True)

    article_weights = DOCUMENT_CRITERIA
    if uses_novelty:
        article_weights = {key: weight for key, weight in DOCUMENT_CRITERIA.items() if key != "A02"}
    academic_criteria = read_criteria(record.get("criteria", {}), article_weights, 100, "criteria")
    if uses_novelty:
        novelty, novelty_score = novelty_section(obj(record.get("novelty", {}), "novelty"))
        academic_criteria["A02"] = None if novelty_score is None else {
            "score": novelty_score,
            "location": "novelty.criteria.N01–N05",
            "reason": "Weighted score from the core contribution novelty assessment.",
        }
    academic_criteria["A06"] = None if visual_score is None else {
        "score": visual_score,
        "location": "visuals.criteria.V01–V05",
        "reason": "Weighted score from the inspected visual rubric.",
    }
    ordered_criteria = {key: academic_criteria[key] for key in ACADEMIC}
    academic, _ = score_section(
        ordered_criteria, ACADEMIC, 100, complete_depth=full_review and dispatch_issue is None,
        decimal_places=1 if uses_novelty else 2,
    )

    gates = {}
    for key, value in obj(record.get("gates", {}), "gates").items():
        path = f"gates.{key}"
        gate = obj(value, path)
        status = option(gate.get("status"), ("pass", "fail", "hold"), f"{path}.status")
        gates[key] = {
            "status": status,
            "location": label(gate.get("location"), f"{path}.location", optional=status == "hold"),
            "reason": label(gate.get("reason"), f"{path}.reason"),
        }

    output = {
        "rubric_version": version,
        "review_depth": depth,
        "scope": scope,
        **proposition,
        "academic": academic,
        "visuals": {"status": visual_status, **visuals},
        "gates": gates,
    }
    if uses_novelty:
        output["novelty"] = novelty
    if "framework_version" in record:
        output["framework_version"] = label(record["framework_version"], "framework_version")
    if checks_dispatch:
        output["dispatch_verification"] = {"status": "PENDING" if dispatch_issue else "COMPLETE",
                                           "reason": dispatch_issue}
    if "defense" in record:
        defense = obj(record["defense"], "defense")
        defense_criteria = read_criteria(defense.get("criteria", {}), DEFENSE, 5, "defense.criteria")
        output["defense"], _ = score_section(defense_criteria, DEFENSE, 5, complete_depth=dispatch_issue is None)
    return output


def portfolio(record):
    works = {}
    manuscript_owners = {}
    holds = []
    for index, item in enumerate(array(record.get("works", []), "works")):
        path = f"works[{index}]"
        work = obj(item, path)
        work_id = label(work.get("work_id"), f"{path}.work_id")
        manuscripts = works.setdefault(work_id, {})
        for event_index, item in enumerate(array(work.get("events", []), f"{path}.events")):
            event_path = f"{path}.events[{event_index}]"
            event = obj(item, event_path)
            status = option(event.get("status"), (*TRACKED_STATUSES, "withdrawn", "rejected"), f"{event_path}.status")
            manuscript_id = label(event.get("manuscript_id"), f"{event_path}.manuscript_id", optional=True)
            work_level = flag(event.get("work_level"), f"{event_path}.work_level")
            if work_level and manuscript_id:
                raise ValueError(f"{event_path}.work_level requires omitting manuscript_id")
            evidence = obj(event.get("evidence", {}), f"{event_path}.evidence")
            reference = label(evidence.get("reference"), f"{event_path}.evidence.reference", optional=True)
            verified = flag(evidence.get("verified"), f"{event_path}.evidence.verified")
            reasons = []
            if not manuscript_id and not work_level:
                reasons.append("missing_manuscript_id")
            if not reference:
                reasons.append("missing_evidence_reference")
            if not verified:
                reasons.append("evidence_unverified")
            if reasons:
                holds.append({"work_id": work_id, "manuscript_id": manuscript_id, "status": status, "reasons": reasons})
            if manuscript_id:
                owner = manuscript_owners.setdefault(manuscript_id, work_id)
                if owner != work_id:
                    raise ValueError(f"{event_path}.manuscript_id already belongs to work {owner}")
            if manuscript_id or work_level:
                manuscripts.setdefault(manuscript_id, []).append((status, reference, not reasons))

    work_results = []
    supported_manuscripts = set()
    for work_id, manuscripts in works.items():
        evidence_by_status = {status: [] for status in TRACKED_STATUSES}
        current = []
        for manuscript_id, events in manuscripts.items():
            latest_status, reference, verified = events[-1]
            if verified and latest_status in TRACKED_STATUSES:
                current.append({"manuscript_id": manuscript_id, "status": latest_status, "reference": reference})
                if manuscript_id is not None:
                    supported_manuscripts.add((work_id, manuscript_id))
            for index, (status, reference, verified) in enumerate(events):
                latest = index == len(events) - 1
                if verified and status in TRACKED_STATUSES and (status != "active_submission" or latest):
                    evidence_by_status[status].append({"manuscript_id": manuscript_id, "reference": reference})
        work_results.append({
            "work_id": work_id,
            "evidence": evidence_by_status,
            "current_submissions": current,
            "submission_rank": "formal" if current else "acting",
        })

    appointment_results = []
    formal = dict.fromkeys(("general", "minister", "county_governor", "pass_guardian"), 0)
    territorial_limits = {"county_governor": 10, "pass_guardian": 5}
    formal_seats = set()
    formal_works = set()
    qualified_seats = set()
    qualified_works = set()
    for index, item in enumerate(array(record.get("appointments", []), "appointments")):
        path = f"appointments[{index}]"
        appointment = obj(item, path)
        name = label(appointment.get("name"), f"{path}.name")
        kind = option(appointment.get("kind"), formal, f"{path}.kind")
        level = appointment.get("level")
        if kind in territorial_limits:
            maximum = territorial_limits[kind]
            if type(level) is not int or not 1 <= level <= maximum:
                raise ValueError(f"{path}.level must be an integer from 1 to {maximum} for {kind}")
        work_id = label(appointment.get("work_id"), f"{path}.work_id", optional=True)
        manuscript_id = label(appointment.get("manuscript_id"), f"{path}.manuscript_id", optional=True)
        known_work_version = (
            work_id in works and bool(manuscript_id) and manuscript_owners.get(manuscript_id, work_id) == work_id
        )
        match = flag(appointment.get("match_verified"), f"{path}.match_verified")
        eligible = flag(appointment.get("eligibility_verified"), f"{path}.eligibility_verified")
        eligibility_reference = label(
            appointment.get("eligibility_reference"), f"{path}.eligibility_reference", optional=True,
        )
        approved = flag(appointment.get("owner_approved"), f"{path}.owner_approved")
        approval_reference = label(
            appointment.get("approval_reference"), f"{path}.approval_reference", optional=True,
        )
        reasons = []
        if (work_id, manuscript_id) not in supported_manuscripts:
            reasons.append("no_confirmed_manuscript_match")
        if not match:
            reasons.append("match_unverified")
        if not eligible or not eligibility_reference:
            reasons.append("eligibility_unverified")
        if not approved:
            reasons.append("owner_approval_missing")
        provisional = False
        assessment_reasons = []
        assessment_reference = None
        if "assessment" in appointment:
            assessment_path = f"{path}.assessment"
            assessment = obj(appointment["assessment"], assessment_path)
            overall = seat_score(assessment.get("overall_score"), f"{assessment_path}.overall_score", optional=True)
            overall_minimum = seat_score(assessment.get("overall_minimum"), f"{assessment_path}.overall_minimum")
            novelty = seat_score(assessment.get("novelty_score"), f"{assessment_path}.novelty_score", optional=True)
            novelty_minimum = seat_score(
                assessment.get("novelty_minimum"), f"{assessment_path}.novelty_minimum", optional=True,
            )
            assessment_reference = label(assessment.get("reference"), f"{assessment_path}.reference")
            gates_passed = flag(assessment.get("hard_gates_passed"), f"{assessment_path}.hard_gates_passed")
            if overall is None:
                assessment_reasons.append("overall_unverified")
            elif overall < overall_minimum:
                assessment_reasons.append("overall_below_threshold")
            if not gates_passed:
                assessment_reasons.append("hard_gates_not_cleared")

            if novelty_minimum is not None and (novelty is None or novelty < novelty_minimum):
                provisional = not assessment_reasons and known_work_version and match
                assessment_reasons.append("novelty_unverified" if novelty is None else "novelty_below_threshold")
        reasons.extend(assessment_reasons)
        seat = name.casefold()
        if known_work_version and match and eligible and eligibility_reference and not assessment_reasons:
            qualified_seats.add(seat)
            qualified_works.add(work_id)
        if not reasons:
            if seat in formal_seats:
                raise ValueError(f"{path}.name repeats the formal seat {name}")
            if work_id in formal_works:
                raise ValueError(f"{path}.work_id assigns work {work_id} to more than one formal seat")
            formal_seats.add(seat)
            formal_works.add(work_id)
            formal[kind] += 1
        appointment_results.append({
            "name": name,
            "kind": kind,
            "level": level if kind in territorial_limits else None,
            "work_id": work_id,
            "manuscript_id": manuscript_id,
            **({"assessment_reference": assessment_reference} if assessment_reference else {}),
            "eligibility_reference": eligibility_reference,
            "approval_reference": approval_reference,
            "status": "candidate" if provisional else "hold" if reasons else "formal",
            "reasons": reasons,
        })

    candidate_seats = Counter()
    candidate_works = Counter()
    for appointment in appointment_results:
        if appointment["status"] != "candidate":
            continue
        seat = appointment["name"].casefold()
        work_id = appointment["work_id"]
        if seat in qualified_seats or work_id in qualified_works:
            appointment["status"] = "hold"
            appointment["reasons"].append("qualified_nomination_takes_priority")
        else:
            candidate_seats[seat] += 1
            candidate_works[work_id] += 1
    for appointment in appointment_results:
        if appointment["status"] == "candidate" and (
            candidate_seats[appointment["name"].casefold()] > 1 or candidate_works[appointment["work_id"]] > 1
        ):
            appointment["status"] = "hold"
            appointment["reasons"].append("candidate_assignment_conflict")

    counts = {
        "unique_works": len(works),
        "active_submissions": sum(bool(work["evidence"]["active_submission"]) for work in work_results),
        "confirmed_submissions": sum(bool(work["current_submissions"]) for work in work_results),
    }
    counts.update({
        status: sum(bool(work["evidence"][status]) for work in work_results)
        for status in TRACKED_STATUSES[1:]
    })
    counts["published"] = sum(
        bool(work["evidence"]["online_first"] or work["evidence"]["issue_published"])
        for work in work_results
    )
    counts.update(formal)
    return {"counts": counts, "works": work_results, "appointments": appointment_results, "holds": holds}


def reject_constant(value):
    raise ValueError(f"invalid JSON number: {value}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("review", "portfolio", "language"))
    parser.add_argument("record", type=Path)
    parser.add_argument("--output", type=Path, help="write the JSON result to a file as well as stdout")
    parser.add_argument("--agent-record", type=Path, help="completed Agent record for a V2.6 full-paper grade")
    args = parser.parse_args()
    try:
        if args.agent_record is not None and args.mode != "review":
            raise ValueError("--agent-record applies to the review calculation.")
        if args.mode == "language":
            from language_audit import score_language

            result = score_language(args.record, read_json)
        elif args.mode == "review":
            result = review(read_json(args.record), agent_record=args.agent_record)
        else:
            ledger = read_json(args.record)
            policy = ledger.get("governance_protocol")
            if policy == "CRS-V1.0":
                from research_capacity import portfolio as capacity_portfolio

                result = capacity_portfolio(ledger, args.record.parent)
            elif policy is None or policy == "HISTORICAL_REPLAY":
                result = portfolio(ledger)
                result["governance_protocol"] = "HISTORICAL_REPLAY_ONLY"
            else:
                raise ValueError("Unknown governance protocol; use CRS-V1.0 for current economics capacity decisions.")
        output = json.dumps(result, indent=2)
        if args.output is not None:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(output + "\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(output)
    if args.mode == "language" and (result["structural_errors"] or
                                    result.get("statement_validity", {}).get("structural_errors")):
        return 2
    if result.get("dispatch_verification", {}).get("status") == "PENDING":
        return 1
    return 0


def read_json(path):
    with path.open(encoding="utf-8-sig") as stream:
        return obj(json.load(
            stream, parse_float=Decimal, parse_constant=reject_constant, object_pairs_hook=unique_object,
        ), path.name)


if __name__ == "__main__":
    sys.exit(main())
