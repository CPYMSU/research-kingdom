#!/usr/bin/env python3
"""Plan a read-only Three-Institute review and verify its independent reports."""

import argparse
import json
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

import agent_review
import audit
import committee_review
from personnel import PERSONNEL_VERSION, identity_card

LEGACY_PROTOCOL = "research-kingdom/three-institute-review/1"
HOLISTIC_PROTOCOL = "research-kingdom/three-institute-review/2"
PROTOCOL = "research-kingdom/three-institute-review/3"
SEAL_PROTOCOL = "research-kingdom/institute-report-seal/3"
EXCHANGE_PROTOCOL = "research-kingdom/institute-exchange/3"
SEAL_PROTOCOLS = {
    LEGACY_PROTOCOL: "research-kingdom/institute-report-seal/1",
    HOLISTIC_PROTOCOL: "research-kingdom/institute-report-seal/2",
    PROTOCOL: SEAL_PROTOCOL,
}
EXCHANGE_PROTOCOLS = {
    LEGACY_PROTOCOL: "research-kingdom/institute-exchange/1",
    HOLISTIC_PROTOCOL: "research-kingdom/institute-exchange/2",
    PROTOCOL: EXCHANGE_PROTOCOL,
}
LEAD_JUDGMENT_PROTOCOL = "research-kingdom/institute-lead-judgment/1"
COMPARISON_LIMIT = "MATCHED_RESEARCH_DESIGN_ONLY"
EVIDENCE_STATES = ("SUPPORTED", "MISSING", "UNVERIFIED", "CONTRADICTED")
INSTITUTES = {
    "academic": ("research_council", "academic_score"),
    "taste": ("research_creative_chair", "taste_score"),
    "output": ("research_quality_lead", "output_quality_score"),
}


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        return audit.obj(json.load(stream, parse_constant=audit.reject_constant,
                                   object_pairs_hook=audit.unique_object), path.name)


def write(path, record):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(record, indent=2, ensure_ascii=False) + "\n")


def source_hash(proposition):
    return proposition["source"]["sha256"]


def evidence_label(value, field):
    label = audit.label(value, field)
    placeholders = {"?", "-", "—", "…", "...", "na", "n/a", "ne", "none", "null", "tbd",
                    "todo", "unknown", "not applicable", "placeholder"}
    if label.casefold() in placeholders:
        raise ValueError(f"{field} must state a substantive value.")
    return label


def comparison_basis(record):
    record = audit.obj(record, "comparison_basis")
    basis = {field: evidence_label(record.get(field), f"comparison_basis.{field}")
             for field in ("field", "design", "claim_scope")}
    rows = audit.array(record.get("required_evidence"), "comparison_basis.required_evidence")
    if not rows:
        raise ValueError("Register at least one indispensable evidence requirement for the assessed claim.")
    requirements = []
    ids = set()
    for row in rows:
        row = audit.obj(row, "required evidence")
        requirement = {field: evidence_label(row.get(field), f"required_evidence.{field}")
                       for field in ("id", "claim", "requirement")}
        key = requirement["id"].casefold()
        if key in ids:
            raise ValueError("Each required evidence ID must be unique.")
        ids.add(key)
        requirements.append(requirement)
    return {**basis, "required_evidence": requirements}


def verify_inputs(record, folder):
    protocol = record.get("protocol")
    if (not isinstance(protocol, str) or protocol not in SEAL_PROTOCOLS
            or record.get("framework_version") != agent_review.FRAMEWORK_VERSION
            or record.get("mode") != "READ_ONLY"):
        raise ValueError("Use a current Three-Institute review plan.")
    for field in ("version", "scope"):
        audit.label(record.get(field), field)
    evidence = audit.array(record.get("evidence"), "evidence")
    files = [agent_review.quality_file(item, folder)[0] for item in [record.get("source"), *evidence]]
    if len(files) != len(set(files)):
        raise ValueError("Register each shared source once.")
    agent_review.verify_proposition(record.get("core_proposition"), folder, files)
    if protocol == PROTOCOL:
        basis = comparison_basis(record.get("comparison_basis"))
        if basis != record["comparison_basis"]:
            raise ValueError("Retain the validated comparison basis in the joint plan.")


def plan(source, version, scope, cp, approval, evidence, *, protocol=PROTOCOL, comparison=None):
    record = {
        "protocol": protocol,
        "framework_version": agent_review.FRAMEWORK_VERSION,
        "personnel_version": PERSONNEL_VERSION,
        "mode": "READ_ONLY",
        "version": version,
        "scope": scope,
        "source": agent_review.descriptor(source),
        "core_proposition": agent_review.proposition_descriptor(cp, approval),
        "evidence": [agent_review.descriptor(path) for path in evidence],
        "institutes": {
            institute: {"role": role, "identity_card": identity_card(role)}
            for institute, (role, _) in INSTITUTES.items()
        },
    }
    if protocol == PROTOCOL:
        record["comparison_basis"] = comparison_basis(comparison)
    elif comparison is not None:
        raise ValueError("A historical review retains its original comparison procedure.")
    verify_inputs(record, Path.cwd())
    return record


def verify_workflow(institute, joint, workflow_path, report_hash):
    record = read(workflow_path)
    folder = workflow_path.parent
    if record.get("framework_version") != joint["framework_version"]:
        raise ValueError("Use a current workflow record for this institute.")
    primary = joint["source"]["sha256"]
    cp = joint["core_proposition"]
    shared = {item["sha256"] for item in joint["evidence"]}
    first_read = None
    if institute == "academic":
        if record.get("profile") not in agent_review.FINAL_PROFILES:
            raise ValueError("The academic institute needs a full-work review profile.")
        if joint["protocol"] != LEGACY_PROTOCOL and record.get("review_mode") != agent_review.INTERPRETATION_ONLY:
            raise ValueError("Use an interpretation-only academic workflow for the current lead judgment.")
        result = agent_review.validate(record, folder)
        if result["workflow"] != "COMPLETE":
            raise ValueError("Complete the academic workflow. " + " ".join(result["pending"]))
        lead = record["runs"]["council"]
        workflow_source, *evidence = record["sources"]
        expected_report = lead["reply"]
    elif institute == "taste":
        if record.get("protocol") != committee_review.PROTOCOL or record.get("mode") != "INDEPENDENT":
            raise ValueError("Use a current independent Scholarly Taste Committee record.")
        consensus = audit.obj(record.get("consensus"), "committee consensus")
        if record.get("authorization") or consensus.get("reviewed_text"):
            raise ValueError("Use an assessment of the locked manuscript in read-only mode.")
        result = committee_review.validate(record, folder)
        if result["workflow"] != "COMPLETE" or result["chair_isolation"] != "RECORDED":
            raise ValueError("Complete the isolated committee workflow. " + " ".join(result["pending"]))
        lead = record["chair"]
        first_read = lead["first_read"]
        workflow_source = record["source"]
        evidence = record["evidence"] + record["frozen_protocols"]
        expected_report = consensus["document"]
    else:
        result = agent_review.quality_validate(record, folder)
        if result["status"] != "FINAL":
            raise ValueError("Complete the independent output workflow. " + " ".join(result["issues"]))
        if record["deliverable"]["version"] != joint["version"] or record["scope"] != joint["scope"]:
            raise ValueError("The output review must use the joint review version and scope.")
        deliverables = record["deliverable"]["files"]
        if len(deliverables) != 1:
            raise ValueError("Assess the same single locked deliverable in all three institutes.")
        workflow_source = deliverables[0]
        evidence = record["sources"]
        shared.add(source_hash(cp))
        lead = record["runs"]["lead"]
        first_read = record["lead_first"]["reply"]
        expected_report = record["report"]

    if workflow_source["sha256"] != primary:
        raise ValueError("The workflow used a different manuscript.")
    if institute in ("academic", "taste"):
        recorded_cp = audit.obj(record.get("core_proposition"), "core proposition")
        if (recorded_cp.get("source", {}).get("sha256") != source_hash(cp)
                or recorded_cp.get("approval") != cp["approval"]):
            raise ValueError("Use the same approved core proposition in the workflow.")
    if not shared.issubset({item["sha256"] for item in evidence}):
        raise ValueError("Include all shared supporting evidence in the institute's workflow record.")
    if report_hash != expected_report["sha256"]:
        raise ValueError("Use the original report retained in the verified workflow.")
    identities = {row["run_id"].strip() for row in record["runs"].values()}
    identities.add(lead["run_id"].strip())
    if institute == "taste":
        identities.add(record["liaison"]["run_id"].strip())
    used_hashes = set()
    if joint["protocol"] != LEGACY_PROTOCOL:
        used_hashes.update(item["sha256"] for item in [workflow_source, cp["source"], *evidence])
        used_hashes.update(row["reply"]["sha256"] for row in record["runs"].values())
        used_hashes.add(report_hash)
    return lead["run_id"].strip(), identities, first_read, used_hashes


def score(institute, state, value, assessment, workflow_path):
    if state == "NE":
        if value is not None or assessment is not None:
            raise ValueError("Record NE without a numeric value or assessment.")
        return None, {}
    if state not in ("ASSESSED", "PROVISIONAL"):
        raise ValueError("Use an assessed, provisional or NE score.")
    if institute != "academic":
        if assessment is not None or type(value) is not int or not 0 <= value <= 100:
            raise ValueError("Give the Chair's or output lead's holistic score as a whole number from 0 to 100.")
        return value, {}
    if value is not None or assessment is None:
        raise ValueError("Calculate the academic score from its existing rubric input.")
    academic = audit.read_json(assessment)
    if (academic.get("framework_version") != agent_review.FRAMEWORK_VERSION
            or academic.get("scope", "full_document") != "full_document"
            or academic.get("review_depth") not in ("R1", "R2", "R3")):
        raise ValueError("Use a current full-document academic scoring record.")
    result = audit.review(academic, agent_record=workflow_path)
    if result["dispatch_verification"]["status"] != "COMPLETE":
        raise ValueError(result["dispatch_verification"]["reason"])
    marks = result["academic"]
    if marks["score"] is None:
        raise ValueError("Keep an incomplete weighted academic result as NE.")
    return marks["score"], {
        "rubric_version": result["rubric_version"],
        "grade": marks["grade"] if state == "ASSESSED" else None,
    }


def lead_comparators(record, *, scored, scoped=False, final=False):
    comparisons, coverage = [], set()
    for item in audit.array(record.get("comparators", []), "comparators"):
        item = audit.obj(item, "comparator")
        kind = audit.option(item.get("kind"), ("closest", "benchmark", "both"), "comparator.kind")
        fields = ("reference", "locator", "finding", "comparison")
        checked = {"kind": kind, **{key: audit.label(item.get(key), f"comparator.{key}") for key in fields}}
        if kind == "both":
            checked["justification"] = audit.label(item.get("justification"), "comparator.justification")
            coverage.update(("closest", "benchmark"))
        else:
            coverage.add(kind)
        if scoped:
            checked["fit"] = audit.option(item.get("fit"), ("MATCHED", "PARTIAL"), "comparator.fit")
            checked["fit_reason"] = evidence_label(item.get("fit_reason"), "comparator.fit_reason")
        comparisons.append(checked)
    if scored and not {"closest", "benchmark"}.issubset(coverage):
        raise ValueError("A lead score requires the closest prior work and a relevant exemplary benchmark.")
    if scoped and final and not any(item["kind"] in ("closest", "both") and item["fit"] == "MATCHED"
                                    for item in comparisons):
        raise ValueError("A final score requires a matched closest comparator for the recorded comparison basis.")
    return comparisons


def evidence_checks(record, requirements, state, scientific_status):
    expected = {row["id"] for row in requirements}
    checks = {}
    for item in audit.array(record.get("evidence_checks"), "evidence_checks"):
        item = audit.obj(item, "evidence check")
        key = evidence_label(item.get("id"), "evidence_check.id")
        if key not in expected or key in checks:
            raise ValueError("Supply exactly one evidence check per indispensable requirement in the comparison basis.")
        checks[key] = {
            "id": key,
            "status": audit.option(item.get("status"), EVIDENCE_STATES, "evidence_check.status"),
            "location": evidence_label(item.get("location"), "evidence_check.location"),
            "reason": evidence_label(item.get("reason"), "evidence_check.reason"),
        }
    if checks.keys() != expected:
        raise ValueError("Supply exactly one evidence check per indispensable requirement in the comparison basis.")
    states = {check["status"] for check in checks.values()}
    if "CONTRADICTED" in states and scientific_status != "FAIL":
        raise ValueError("Contradicted indispensable evidence requires a scientific FAIL.")
    if states & {"MISSING", "UNVERIFIED"}:
        if scientific_status not in ("HOLD", "FAIL"):
            raise ValueError("Missing or unverified indispensable evidence requires a scientific HOLD or FAIL.")
        if state == "ASSESSED":
            raise ValueError("Missing or unverified indispensable evidence requires a provisional score or NE.")
    return [checks[row["id"]] for row in requirements]


def lead_judgment(joint, institute, entry, folder, lead, report_hash, original_first, used_hashes):
    path, _ = agent_review.quality_file(entry.get("lead_judgment"), folder)
    record = read(path)
    if (record.get("protocol") != LEAD_JUDGMENT_PROTOCOL or record.get("lead_run_id") != lead
            or record.get("source_sha256") != joint["source"]["sha256"]
            or record.get("report_sha256") != report_hash):
        raise ValueError("Match the lead judgment to the actual lead run, locked manuscript and original report.")
    first, first_hash = agent_review.quality_file(record.get("first_read"), path.parent)
    if record.get("first_read_scope") != "MANUSCRIPT_ONLY" or first_hash in used_hashes:
        raise ValueError("Retain a separate manuscript-only first reading by the same lead.")
    if original_first is not None and first_hash != original_first["sha256"]:
        raise ValueError("Match the original sealed first reading in this workflow.")

    state, value = entry.get("state"), record.get("score")
    scored = state in ("ASSESSED", "PROVISIONAL")
    if entry.get("assessment") is not None:
        raise ValueError("Use the lead's whole judgment rather than a weighted assessment in the current protocol.")
    if state not in ("ASSESSED", "PROVISIONAL", "NE") or "score" not in record:
        raise ValueError("Record an assessed, provisional or NE lead judgment.")
    if (scored and (type(value) is not int or not 0 <= value <= 100)) or (not scored and value is not None):
        raise ValueError("Record a whole-number lead score from 0 to 100, or null for NE.")
    if type(entry.get("holistic_score")) is not type(value) or value != entry.get("holistic_score"):
        raise ValueError("Use the score recorded by the lead.")

    scientific = record.get("scientific_check")
    if institute == "academic" or scientific is not None:
        scientific = audit.obj(scientific, "scientific_check")
        scientific = {
            "status": audit.option(scientific.get("status"), ("PASS", "HOLD", "FAIL"), "scientific_check.status"),
            "location": audit.label(scientific.get("location"), "scientific_check.location"),
            "reason": audit.label(scientific.get("reason"), "scientific_check.reason"),
        }
    scoped = joint["protocol"] == PROTOCOL
    result = {
        "value": value,
        "lead_name": identity_card(INSTITUTES[institute][0])["display_name"],
        "first_read": {"path": str(first), "sha256": first_hash},
        "comparators": lead_comparators(record, scored=scored, scoped=scoped, final=state == "ASSESSED"),
        "scientific_check": scientific,
    }
    if scoped and institute == "academic":
        result["evidence_checks"] = evidence_checks(
            record, joint["comparison_basis"]["required_evidence"], state, scientific["status"],
        )
    return result


def evaluate_entry(joint, institute, entry, folder):
    basis = audit.label(entry.get("basis"), "basis")
    coverage = audit.label(entry.get("coverage"), "coverage")
    if entry.get("prior_exposure") != "WITHHELD":
        raise ValueError("Seal the independent report before sharing any other institute's review.")
    workflow, _ = agent_review.quality_file(entry.get("workflow"), folder)
    report, report_hash = agent_review.quality_file(entry.get("report"), folder)
    lead, identities, first_read, used_hashes = verify_workflow(institute, joint, workflow, report_hash)
    result = {"status": entry["state"], "basis": basis, "coverage": coverage,
              "lead_run_id": lead, "report": str(report)}
    if joint["protocol"] == LEGACY_PROTOCOL:
        assessment = entry.get("assessment")
        if assessment is not None:
            assessment, _ = agent_review.quality_file(assessment, folder)
        assessed, rubric = score(institute, entry.get("state"), entry.get("holistic_score"), assessment, workflow)
        result.update(value=assessed, **rubric)
    else:
        result.update(lead_judgment(joint, institute, entry, folder, lead, report_hash, first_read, used_hashes))
    return result, identities


def seal(joint_path, institute, workflow, report, basis, coverage, assessment, value, provisional, ne,
         *, judgment=None):
    joint = read(joint_path)
    verify_inputs(joint, joint_path.parent)
    entry = {
        "protocol": SEAL_PROTOCOLS[joint["protocol"]],
        "plan_sha256": agent_review.digest(joint_path),
        "institute": institute,
        "prior_exposure": "WITHHELD",
        "workflow": agent_review.descriptor(workflow),
        "report": agent_review.descriptor(report),
        "assessment": agent_review.descriptor(assessment) if assessment is not None else None,
        "state": "NE" if ne else "PROVISIONAL" if provisional else "ASSESSED",
        "holistic_score": value,
        "basis": basis,
        "coverage": coverage,
        "sealed_at": timestamp(),
    }
    if joint["protocol"] != LEGACY_PROTOCOL:
        if judgment is None or assessment is not None:
            raise ValueError("Use --judgment for each lead and reserve --assessment for the historical protocol.")
        entry["lead_judgment"] = agent_review.descriptor(judgment)
    elif judgment is not None:
        raise ValueError("A historical seal uses its original scoring protocol.")
    entry["judgment"], _ = evaluate_entry(joint, institute, entry, joint_path.parent)
    return entry


def combined_judgment(results, missing):
    checks = [judgment["scientific_check"]["status"] for judgment in results.values()
              if judgment["scientific_check"] is not None]
    scientific = "FAIL" if "FAIL" in checks else "HOLD" if "HOLD" in checks or missing else "PASS"
    result = {"status": "PENDING", "value": None, "raw_score": None, "grade": None,
              "scientific_status": scientific}
    if missing:
        return result
    if any(judgment["status"] != "ASSESSED" for judgment in results.values()):
        result["status"] = "INCOMPLETE"
        return result
    mean = Fraction(sum(judgment["value"] for judgment in results.values()), len(INSTITUTES))
    result.update(status="ASSESSED" if scientific == "PASS" else "DIAGNOSTIC", value=audit.display(mean),
                  raw_score=str(mean))
    if scientific == "PASS":
        result["grade"] = next(rank for rank, minimum in enumerate(audit.GRADE_MINIMA, 1) if mean >= minimum)
    return result


def check(joint_path, seal_paths):
    joint = read(joint_path)
    verify_inputs(joint, joint_path.parent)
    plan_hash = agent_review.digest(joint_path)
    results, seals = {}, {}
    historical = joint["protocol"] == LEGACY_PROTOCOL
    seal_protocol = SEAL_PROTOCOLS[joint["protocol"]]
    identities, readings = set(), set()
    for seal_path in seal_paths:
        entry = read(seal_path)
        institute = audit.label(entry.get("institute"), "institute")
        if (entry.get("protocol") != seal_protocol or entry.get("plan_sha256") != plan_hash
                or institute not in INSTITUTES or institute in results):
            raise ValueError("Supply one seal per institute from the exact joint plan.")
        if datetime.fromisoformat(audit.label(entry.get("sealed_at"), "sealed_at")).tzinfo is None:
            raise ValueError("Record when the institute's independent report was sealed.")
        judgment, runs = evaluate_entry(joint, institute, entry, seal_path.parent)
        new_readings = {entry["report"]["sha256"]}
        if not historical:
            new_readings.add(judgment["first_read"]["sha256"])
        if runs & identities or new_readings & readings:
            raise ValueError("Independent institutes require distinct runs and original reports.")
        if judgment != entry.get("judgment"):
            raise ValueError("The report or score differs from the sealed judgment.")
        identities.update(runs)
        readings.update(new_readings)
        results[institute] = judgment
        seals[institute] = agent_review.descriptor(seal_path)
    missing = [institute for institute in INSTITUTES if institute not in results]
    scores = {
        key: results.get(institute, {"status": "PENDING", "value": None,
                                    **({} if historical else {"lead_name": identity_card(role)["display_name"]})})
        for institute, (role, key) in INSTITUTES.items()
    }
    result = {
        "protocol": EXCHANGE_PROTOCOLS[joint["protocol"]],
        "plan_sha256": plan_hash,
        "status": "PENDING" if missing else "READY_FOR_EXCHANGE",
        "pending_institutes": missing,
        "seals": seals,
        "scores": scores,
    }
    if not historical:
        result["composite"] = combined_judgment(results, missing)
    if joint["protocol"] == PROTOCOL:
        result.update(comparison_basis=joint["comparison_basis"], comparison_limit=COMPARISON_LIMIT)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("plan", help="set the common locked inputs")
    prepare.add_argument("--source", type=Path, required=True)
    prepare.add_argument("--confirmed-cp", type=Path, required=True)
    prepare.add_argument("--cp-approval", required=True)
    prepare.add_argument("--version", required=True)
    prepare.add_argument("--scope", required=True)
    prepare.add_argument("--comparison-basis", type=Path, required=True,
                         help="JSON field, design, claim scope and indispensable evidence requirements")
    prepare.add_argument("--evidence", type=Path, action="append", default=[])
    prepare.add_argument("--out", type=Path, required=True)
    complete = commands.add_parser("seal", help="retain one institute's original report before exchange")
    complete.add_argument("review", type=Path)
    complete.add_argument("institute", choices=INSTITUTES)
    complete.add_argument("--workflow", type=Path, required=True)
    complete.add_argument("--report", type=Path, required=True)
    complete.add_argument("--basis", required=True, help="evidence location and reason for the judgment")
    complete.add_argument("--coverage", required=True, help="sources covered and limits on the judgment")
    complete.add_argument("--isolated", action="store_true", required=True,
                          help="attest that other institutes' reviews and scores were withheld")
    mark = complete.add_mutually_exclusive_group(required=True)
    mark.add_argument("--assessment", type=Path, help="academic calculator input for a historical /1 plan")
    mark.add_argument("--score", type=int, help="lead's holistic score from 0 to 100")
    mark.add_argument("--ne", action="store_true", help="insufficient evidence for a score")
    complete.add_argument("--judgment", type=Path, help="retained lead judgment for a holistic /2 or /3 plan")
    complete.add_argument("--provisional", action="store_true", help="only the stated scope supports the numeric score")
    complete.add_argument("--out", type=Path, required=True)
    verify = commands.add_parser("check", help="verify the three seals and any retained exchange record")
    exchange = commands.add_parser("prepare-exchange", help="lock the three independent reports before sharing")
    for action in (verify, exchange):
        action.add_argument("review", type=Path)
        action.add_argument("--seal", type=Path, action="append", default=[])
    verify.add_argument("--exchange", type=Path)
    exchange.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "plan":
            result = plan(args.source, args.version, args.scope, args.confirmed_cp, args.cp_approval,
                          args.evidence, comparison=read(args.comparison_basis))
        elif args.action == "seal":
            if args.ne and args.provisional:
                raise ValueError("Use a provisional numeric score or NE.")
            result = seal(args.review, args.institute, args.workflow, args.report, args.basis, args.coverage,
                          args.assessment, args.score, args.provisional, args.ne, judgment=args.judgment)
        else:
            result = check(args.review, args.seal)
            if args.action == "prepare-exchange":
                if result["pending_institutes"]:
                    raise ValueError("Retain all three independent reports before exchange.")
                result["prepared_at"] = timestamp()
            elif args.exchange:
                recorded = read(args.exchange)
                prepared = datetime.fromisoformat(audit.label(recorded.pop("prepared_at", None), "prepared_at"))
                if prepared.tzinfo is None or result != recorded or result["pending_institutes"]:
                    raise ValueError("The reports and scores differ from the retained exchange record.")
                result["status"] = "EXCHANGE_VERIFIED"
        if hasattr(args, "out"):
            write(args.out, result)
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(bool(result.get("pending_institutes")))


if __name__ == "__main__":
    raise SystemExit(main())
