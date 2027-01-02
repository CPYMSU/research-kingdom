#!/usr/bin/env python3
"""Plan a read-only Three-Institute review and verify its independent reports."""

import argparse
import opportunities
import json
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

import agent_review
import economic_expression as eres
import audit
import argument_review
import benchmark
import taste_desk
import institute_scores
import opinion
import paragraph_logic
import committee_review
import institute_dispatch
from chair_quotes import manuscript_paragraphs
from personnel import PERSONNEL_VERSION, identity_card

LEGACY_PROTOCOL = "research-kingdom/three-institute-review/1"
HOLISTIC_PROTOCOL = "research-kingdom/three-institute-review/2"
SCOPED_PROTOCOL = "research-kingdom/three-institute-review/3"
PROTOCOL = "research-kingdom/three-institute-review/4"
SEAL_PROTOCOL = "research-kingdom/institute-report-seal/4"
EXCHANGE_PROTOCOL = "research-kingdom/institute-exchange/4"
SEAL_PROTOCOLS = {
    LEGACY_PROTOCOL: "research-kingdom/institute-report-seal/1",
    HOLISTIC_PROTOCOL: "research-kingdom/institute-report-seal/2",
    SCOPED_PROTOCOL: "research-kingdom/institute-report-seal/3",
    PROTOCOL: SEAL_PROTOCOL,
}
EXCHANGE_PROTOCOLS = {
    LEGACY_PROTOCOL: "research-kingdom/institute-exchange/1",
    HOLISTIC_PROTOCOL: "research-kingdom/institute-exchange/2",
    SCOPED_PROTOCOL: "research-kingdom/institute-exchange/3",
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
    if protocol == PROTOCOL:
        evidence_label(record.get("work_id"), "work_id")
        if any(record[key] != evidence_label(record[key], key) for key in ("version", "scope")):
            raise ValueError("Retain the normalized manuscript version and requested scope.")
        if "discipline" in record:
            evidence_label(record["discipline"], "discipline")
        agent_review.verify_review_proposition(record.get("core_proposition"), record.get("core_proposition_status"),
                                               folder, files)
        if institute_scores.has_gate(record) or "benchmark" in record:
            benchmark.verify(record.get("benchmark"), folder)
        if "desk" in record:
            desk_path, _ = agent_review.quality_file(record["desk"], folder)
            if "expression_policy" in read(desk_path) or "expression_policy" in record:
                eres.require(read(desk_path).get("expression_policy") == record.get("expression_policy") == eres.POLICY,
                             "plan must retain the desk policy")
    else:
        agent_review.verify_proposition(record.get("core_proposition"), folder, files)
    if protocol in (SCOPED_PROTOCOL, PROTOCOL):
        basis = comparison_basis(record.get("comparison_basis"))
        if basis != record["comparison_basis"]:
            raise ValueError("Retain the validated comparison basis in the joint plan.")


def plan(source, version, scope, cp=None, approval=None, evidence=(), *, protocol=PROTOCOL, comparison=None,
         work_id=None, candidate_cp=None, discipline=None, thesis=False, field_benchmark=None, desk=None, language="en"):
    record = {
        "protocol": protocol,
        "framework_version": agent_review.FRAMEWORK_VERSION,
        "personnel_version": PERSONNEL_VERSION,
        "mode": "READ_ONLY",
        "version": version,
        "scope": scope,
        "source": agent_review.descriptor(source),
        "evidence": [agent_review.descriptor(path) for path in evidence],
        "institutes": {
            institute: {"role": role, "identity_card": identity_card(role)}
            for institute, (role, _) in INSTITUTES.items()
        },
    }
    if protocol == PROTOCOL:
        record["argument_policy"] = argument_review.POLICY
        record["score_policy"] = institute_scores.POLICY
        record["opinions"] = {"policy": opinion.POLICY, "language": audit.option(language, tuple(opinion.WORDS), "language")}
        if field_benchmark is None:
            raise ValueError("Name the benchmark of this field. `benchmark.py list` shows the presets. For another field "
                             "build one before anybody scores, as references/benchmark.md explains.")
        record["benchmark"] = benchmark.describe(benchmark.locate(field_benchmark))
        if record["benchmark"]["id"] == "economics" or (desk is not None and "expression_policy" in read(desk)):
            record["expression_policy"] = eres.POLICY
            if desk is not None:
                eres.require(read(desk).get("expression_policy") == eres.POLICY,
                             "use taste_desk.py card --economics for a new economics plan")
        if desk is not None:
            record["desk"] = taste_desk.admit(desk, source)
            thesis = thesis or read(desk).get("form", "paper") != "paper"  # a book gets the audit of its chapters as well
        if thesis:
            record["thesis"] = True
        state, proposition = agent_review.review_proposition(cp, approval, candidate_cp)
        record.update(work_id=evidence_label(work_id, "work_id"), core_proposition_status=state,
                      core_proposition=proposition, version=evidence_label(version, "version"),
                      scope=evidence_label(scope, "scope"))
        if discipline is not None:
            record["discipline"] = evidence_label(discipline, "discipline")
    else:
        if any(value is not None for value in (work_id, candidate_cp, discipline, field_benchmark, desk)):
            raise ValueError("A historical review retains its original work and proposition records.")
        record["core_proposition"] = agent_review.proposition_descriptor(cp, approval)
    if protocol in (SCOPED_PROTOCOL, PROTOCOL):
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


def lead_comparators(record, *, scored, scoped=False, final=False, reading_scope=False):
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
        if reading_scope:
            checked["reading_scope"] = evidence_label(item.get("reading_scope"), "comparator.reading_scope")
        comparisons.append(checked)
    if scored and not {"closest", "benchmark"}.issubset(coverage):
        raise ValueError("A lead score requires the closest prior work and a relevant exemplary benchmark.")
    if scoped and final and not any(item["kind"] in ("closest", "both") and item["fit"] == "MATCHED"
                                    for item in comparisons):
        raise ValueError("A final score requires a matched closest comparator for the recorded comparison basis.")
    return comparisons


def evidence_checks(record, requirements, state, scientific_status, *, full_scope=False):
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
        if full_scope and state == "PROVISIONAL":
            raise ValueError("A provisional number needs a narrower supported scope when indispensable evidence is missing.")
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

    current = joint["protocol"] == PROTOCOL
    label = evidence_label if current else audit.label
    scientific = record.get("scientific_check")
    if institute == "academic" or scientific is not None:
        scientific = audit.obj(scientific, "scientific_check")
        scientific = {
            "status": audit.option(scientific.get("status"), ("PASS", "HOLD", "FAIL"), "scientific_check.status"),
            "location": label(scientific.get("location"), "scientific_check.location"),
            "reason": label(scientific.get("reason"), "scientific_check.reason"),
        }
    scoped = joint["protocol"] in (SCOPED_PROTOCOL, PROTOCOL)
    if current and record.get("assessed_scope") != entry.get("assessed_scope"):
        raise ValueError("Use the assessed scope recorded by the lead in the retained judgment.")
    result = {
        "value": value,
        "lead_name": identity_card(INSTITUTES[institute][0])["display_name"],
        "first_read": {"path": str(first), "sha256": first_hash},
        "comparators": lead_comparators(record, scored=scored, scoped=scoped, final=state == "ASSESSED",
                                       reading_scope=current),
        "scientific_check": scientific,
    }
    argument_review.attach(joint, record, result, evidence_label, first_hash)
    if joint.get("thesis") and institute == "taste":
        review = record.get("paragraph_logic")
        if review is None:
            if state == "ASSESSED":
                raise ValueError("A final thesis judgment requires paragraph_logic")
            result["paragraph_logic"] = {"status": "PENDING"}
        else:
            ledger, digest = agent_review.quality_file(review, path.parent)
            source, expected = agent_review.quality_file(joint["source"], folder)
            summary = paragraph_logic.check(read(ledger), source, evidence_label, expected)
            result["paragraph_logic"] = dict(summary, sha256=digest)
        if review is None or summary["issues"]:
            prior = result.get("scientific_check")
            if not prior or prior["status"] == "PASS":
                result["scientific_check"] = dict(status="HOLD", location="paragraph_logic",
                                                  reason="Unresolved paragraph or chapter review")
    if scoped and institute == "academic":
        result["evidence_checks"] = evidence_checks(
            record, joint["comparison_basis"]["required_evidence"], state, scientific["status"],
            full_scope=current and entry["assessed_scope"] == joint["scope"],
        )
    source = agent_review.quality_file(joint["source"], folder)[0]
    if "expression_policy" in joint:
        eres.attach(joint, institute, record, result, manuscript_paragraphs(Path(source)))
    institute_scores.attach(joint, institute, record, result, evidence_label, source)
    attach_opinion(joint, institute, record, result, source)
    return result


def attach_opinion(joint, institute, record, result, source):
    """Every institute owes the author its own opinion and advice, with a number or without one."""
    if "opinions" not in joint:
        return
    if joint["opinions"].get("policy") != opinion.POLICY:
        raise ValueError("Unknown opinion policy")
    paragraphs = manuscript_paragraphs(source)
    result["opinion"] = opinion.check(record.get("opinion"), institute_scores.plain("".join(paragraphs)) if paragraphs else None,
                                      identity_card(INSTITUTES[institute][0])["display_name"])


def write_opinions(joint, scores, path):
    """Write the opinions of all institutes side by side next to the record."""
    results = {institute: scores[key] for institute, (_, key) in INSTITUTES.items() if "opinion" in scores[key]}
    if "opinions" in joint and results:
        path.with_suffix(".opinions.md").write_text(opinion.render(results, joint["opinions"]["language"]), encoding="utf-8", newline="\n")


def evaluate_entry(joint, institute, entry, folder):
    current = joint["protocol"] == PROTOCOL
    label = evidence_label if current else audit.label
    basis = label(entry.get("basis"), "basis")
    coverage = label(entry.get("coverage"), "coverage")
    if not current and entry.get("prior_exposure") != "WITHHELD":
        raise ValueError("Seal the independent report before sharing any other institute's review.")
    workflow, _ = agent_review.quality_file(entry.get("workflow"), folder)
    report, report_hash = agent_review.quality_file(entry.get("report"), folder)
    if current:
        if entry.get("assessment") is not None:
            raise ValueError("Use only a lead's holistic judgment or NE for the current protocol.")
        assessed_scope = evidence_label(entry.get("assessed_scope"), "assessed_scope")
        if entry["state"] == "ASSESSED" and assessed_scope != joint["scope"]:
            raise ValueError("A narrower assessed scope may only receive a provisional score.")
        if entry["state"] == "ASSESSED" and joint.get("benchmark", {}).get("status", "READY") != "READY":
            raise ValueError("Without a finished benchmark of the field a score stays provisional.")
        lead, identities, first_read, used_hashes, execution, specialist_hashes = institute_dispatch.assessment(
            joint, institute, entry, folder,
        )
    else:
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
    if current:
        result.update(assessed_scope=assessed_scope, review_execution=execution,
                      specialist_reply_hashes=sorted(specialist_hashes))
    return result, identities


def seal(joint_path, institute, workflow, report, basis, coverage, assessment, value, provisional, ne,
         *, judgment=None, turn_2_receipt=None, assessed_scope=None):
    joint = read(joint_path)
    verify_inputs(joint, joint_path.parent)
    entry = {
        "protocol": SEAL_PROTOCOLS[joint["protocol"]],
        "plan_sha256": agent_review.digest(joint_path),
        "institute": institute,
        "workflow": agent_review.descriptor(workflow),
        "report": agent_review.descriptor(report),
        "assessment": agent_review.descriptor(assessment) if assessment is not None else None,
        "state": "NE" if ne else "PROVISIONAL" if provisional else "ASSESSED",
        "holistic_score": value,
        "basis": basis,
        "coverage": coverage,
        "sealed_at": timestamp(),
    }
    if joint["protocol"] == PROTOCOL:
        if turn_2_receipt is None or assessed_scope is None:
            raise ValueError("Supply the native Turn 2 receipt and actual assessed scope.")
        entry.update(turn_2_receipt=agent_review.descriptor(turn_2_receipt),
                     assessed_scope=evidence_label(assessed_scope, "assessed_scope"))
    else:
        if turn_2_receipt is not None or assessed_scope is not None:
            raise ValueError("A historical seal retains its native record format.")
        entry["prior_exposure"] = "WITHHELD"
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


def system_view(results):
    """Say whether the work proves a system. The joint report opens with this answer."""
    review = results.get("taste", {}).get("score_review", {})
    found = review.get("system")
    if found is None:
        return {"verdict": "OPEN", "meaning": "The Taste institute has not decided the row on the system."}
    steps = [entry["score_review"]["influence"]["ten_years"] for entry in results.values() if "score_review" in entry]
    policy = review.get("policy", institute_scores.POLICY)
    view = {**found, "meaning": institute_scores.VERDICTS[policy][found["verdict"]]}
    if found["verdict"] != "SYSTEM" and max(steps, default=0) >= 4:
        view["say_with_it"] = ("An institute expects this work to change how others work or think. Say so in the same "
                               "opening, and name the missing proof of the system as the next step.")
    return view


def scoped_composite(results, missing, *, grade_eligible=True):
    """Report the arithmetic separately from eligibility for a formal grade."""
    states = {judgment["scientific_check"]["status"] for judgment in results.values()
              if judgment["scientific_check"] is not None}
    science = ("FAIL" if "FAIL" in states else "HOLD"
               if missing or "HOLD" in states or "PASS" not in states else "PASS")
    result = {"status": "PENDING", "value": None, "raw_score": None, "grade": None,
              "scientific_status": science}
    if missing:
        return result
    if any(entry["value"] is None for entry in results.values()):
        return {**result, "status": "INCOMPLETE"}
    scopes = {entry["assessed_scope"] for entry in results.values()}
    if len(scopes) != 1:
        return {**result, "status": "SCOPE_MISMATCH"}
    provisional = not grade_eligible or any(entry["status"] != "ASSESSED" for entry in results.values())
    stops = system_view(results)["verdict"] == "PHENOMENON"
    status = ("DIAGNOSTIC" if science != "PASS" else "FILTERED" if stops else "PROVISIONAL" if provisional
              else "ASSESSED")
    mean = Fraction(sum(entry["value"] for entry in results.values()), len(INSTITUTES))
    result.update(status=status, value=audit.display(mean), raw_score=str(mean), assessed_scope=scopes.pop())
    if status == "ASSESSED":
        result["grade"] = next(rank for rank, minimum in enumerate(audit.GRADE_MINIMA, 1) if mean >= minimum)
    return result


def influence_view(results):
    """Place the three estimates of influence side by side. They are never averaged."""
    return {INSTITUTES[institute][1]: judgment["score_review"]["influence"]
            for institute, judgment in results.items() if "score_review" in judgment}


def role_perspectives(joint_path, views_path):
    """Display a shared-runtime assessment under an explicit non-independent result."""
    joint = read(joint_path)
    verify_inputs(joint, joint_path.parent)
    if joint["protocol"] != PROTOCOL:
        raise ValueError("Role perspectives require a current comparison basis.")
    views = read(views_path)
    if views.get("plan_sha256") != agent_review.digest(joint_path):
        raise ValueError("Bind role perspectives to the exact work, scope and comparison plan.")
    results = {}
    for entry in audit.array(views.get("perspectives"), "perspectives"):
        entry = audit.obj(entry, "perspective")
        institute = audit.option(entry.get("institute"), tuple(INSTITUTES), "perspective.institute")
        if institute in results or "score" not in entry:
            raise ValueError("Record one score or NE for each assessed role perspective.")
        score = entry["score"]
        if score is not None and (type(score) is not int or not 0 <= score <= 100):
            raise ValueError("Use a whole-number score from 0 to 100 or null for NE.")
        result = {
            "lead_name": identity_card(INSTITUTES[institute][0])["display_name"],
            "status": "NE" if score is None else "PROVISIONAL",
            "value": score,
            "assessed_scope": evidence_label(entry.get("assessed_scope"), "assessed_scope"),
            "basis": evidence_label(entry.get("basis"), "basis"),
            "coverage": evidence_label(entry.get("coverage"), "coverage"),
            "scientific_check": None,
        }
        if institute == "academic" or entry.get("scientific_check") is not None:
            scientific = audit.obj(entry.get("scientific_check"), "scientific_check")
            result["scientific_check"] = {
                "status": audit.option(scientific.get("status"), ("PASS", "HOLD", "FAIL"), "scientific_check.status"),
                **{key: evidence_label(scientific.get(key), f"scientific_check.{key}") for key in ("location", "reason")},
            }
        if institute == "academic":
            result["evidence_checks"] = evidence_checks(
                entry, joint["comparison_basis"]["required_evidence"], result["status"],
                result["scientific_check"]["status"], full_scope=result["assessed_scope"] == joint["scope"],
            )
        argument_review.attach(joint, entry, result, evidence_label)
        source = agent_review.quality_file(joint["source"], joint_path.parent)[0]
        institute_scores.attach(joint, institute, entry, result, evidence_label, source)
        attach_opinion(joint, institute, entry, result, source)
        results[institute] = result
    opinion.own({institute: row["opinion"] for institute, row in results.items() if "opinion" in row})
    missing = [institute for institute in INSTITUTES if institute not in results]
    return {
        "protocol": "research-kingdom/institute-role-perspectives/1",
        "plan_sha256": views["plan_sha256"],
        "work_id": joint["work_id"],
        "version": joint["version"],
        "requested_scope": joint["scope"],
        "core_proposition_status": joint["core_proposition_status"],
        "review_execution": {"status": "ROLE_PERSPECTIVES"},
        "comparison_basis": joint["comparison_basis"],
        "comparison_limit": COMPARISON_LIMIT,
        "pending_institutes": missing,
        "scores": {score_key: results.get(institute, {"status": "PENDING", "value": None})
                   for institute, (_, score_key) in INSTITUTES.items()},
        "composite": scoped_composite(results, missing, grade_eligible=False),
        **({"expected_influence": influence_view(results)} if "score_policy" in joint else {}),
        **({"system_standard": system_view(results), "benchmark": joint["benchmark"]}
           if institute_scores.has_gate(joint) else {}),
    }


def check(joint_path, seal_paths):
    joint = read(joint_path)
    verify_inputs(joint, joint_path.parent)
    plan_hash = agent_review.digest(joint_path)
    results, seals = {}, {}
    current = joint["protocol"] == PROTOCOL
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
        if current:
            new_readings.update(judgment["specialist_reply_hashes"])
        if runs & identities or new_readings & readings:
            raise ValueError("Independent institutes require distinct runs and original reports.")
        if judgment != entry.get("judgment"):
            raise ValueError("The report or score differs from the sealed judgment.")
        identities.update(runs)
        readings.update(new_readings)
        results[institute] = judgment
        seals[institute] = agent_review.descriptor(seal_path)
    opinion.own({institute: row["opinion"] for institute, row in results.items() if "opinion" in row})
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
    if current:
        states = {judgment["review_execution"]["status"] for judgment in results.values()}
        execution = ("UNVERIFIED" if "UNVERIFIED" in states else "PARTIAL"
                     if missing or "PARTIAL" in states else "INDEPENDENT_RECORDED")
        result.update(
            review_execution={"status": execution},
            composite=scoped_composite(results, missing, grade_eligible=execution == "INDEPENDENT_RECORDED"),
            work_id=joint["work_id"], version=joint["version"], requested_scope=joint["scope"],
            core_proposition_status=joint["core_proposition_status"],
        )
        if "score_policy" in joint:
            result["expected_influence"] = influence_view(results)
        if institute_scores.has_gate(joint):
            result.update(system_standard=system_view(results), benchmark=joint["benchmark"])
    elif not historical:
        result["composite"] = combined_judgment(results, missing)
    if joint["protocol"] in (SCOPED_PROTOCOL, PROTOCOL):
        result.update(comparison_basis=joint["comparison_basis"], comparison_limit=COMPARISON_LIMIT)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    prepare = commands.add_parser("plan", help="set the common locked inputs")
    prepare.add_argument("--source", type=Path, required=True)
    proposition = prepare.add_mutually_exclusive_group()
    proposition.add_argument("--confirmed-cp", type=Path)
    proposition.add_argument("--candidate-cp", type=Path)
    prepare.add_argument("--cp-approval")
    prepare.add_argument("--thesis", action="store_true", help="require a paragraph and chapter audit from Taste")
    prepare.add_argument("--work-id", required=True)
    prepare.add_argument("--discipline", help="neutral disciplinary background for the manuscript-only first reading")
    prepare.add_argument("--version", required=True)
    prepare.add_argument("--scope", required=True)
    prepare.add_argument("--comparison-basis", type=Path, required=True,
                         help="JSON field, design, claim scope and indispensable evidence requirements")
    prepare.add_argument("--benchmark", help="id or file of the field's benchmark. Without one of its own a field first "
                                              "gets one from agents, see references/benchmark.md")
    prepare.add_argument("--desk", type=Path, help="record of the Taste desk that sends this manuscript to the review, see "
                                                   "references/taste-desk.md")
    prepare.add_argument("--language", choices=tuple(opinion.WORDS), default="en", help="the language of the opinions for the author")
    prepare.add_argument("--evidence", type=Path, action="append", default=[])
    prepare.add_argument("--out", type=Path, required=True)
    card = commands.add_parser("first-read-card", help="print or retain the manuscript-only lead assignment")
    reading = commands.add_parser("seal-first-read", help="retain the actual native dispatch and first reply")
    handoff = commands.add_parser("prepare-turn-2", help="bind the same lead, specialist replies and common evidence")
    for action in (card, reading, handoff):
        action.add_argument("review", type=Path)
        action.add_argument("institute", choices=INSTITUTES)
        action.add_argument("--out", type=Path, required=action != card)
    reading.add_argument("--card", type=Path, required=True)
    reading.add_argument("--receipt", type=Path, required=True)
    reading.add_argument("--reply", type=Path, required=True)
    handoff.add_argument("--first-read", type=Path, required=True)
    handoff.add_argument("--specialist", nargs=3, action="append", default=[], metavar=("ROLE", "RECEIPT", "REPLY"))
    complete = commands.add_parser("seal", help="retain one institute's original report before exchange")
    complete.add_argument("review", type=Path)
    complete.add_argument("institute", choices=INSTITUTES)
    workflow = complete.add_mutually_exclusive_group(required=True)
    workflow.add_argument("--workflow", type=Path, help="original workflow file for a pinned /1–3 review")
    workflow.add_argument("--handoff", dest="workflow", type=Path, help="retained /4 Turn 2 handoff")
    complete.add_argument("--receipt", type=Path, help="actual /4 Turn 2 dispatch receipt")
    complete.add_argument("--assessed-scope", help="scope the lead actually assessed")
    complete.add_argument("--report", type=Path, required=True)
    complete.add_argument("--basis", required=True, help="evidence location and reason for the judgment")
    complete.add_argument("--coverage", required=True, help="sources covered and limits on the judgment")
    complete.add_argument("--isolated", action="store_true",
                          help="attest that other institutes' reviews and scores were withheld")
    mark = complete.add_mutually_exclusive_group(required=True)
    mark.add_argument("--assessment", type=Path, help="academic calculator input for a historical /1 plan")
    mark.add_argument("--score", type=int, help="lead's holistic score from 0 to 100")
    mark.add_argument("--ne", action="store_true", help="insufficient evidence for a score")
    complete.add_argument("--judgment", type=Path, help="retained lead judgment for a holistic plan")
    complete.add_argument("--provisional", action="store_true", help="only the stated scope supports the numeric score")
    complete.add_argument("--out", type=Path, required=True)
    verify = commands.add_parser("check", help="verify the three seals and any retained exchange record")
    exchange = commands.add_parser("prepare-exchange", help="lock the three independent reports before sharing")
    for action in (verify, exchange):
        action.add_argument("review", type=Path)
        action.add_argument("--seal", type=Path, action="append", default=[])
    verify.add_argument("--exchange", type=Path)
    exchange.add_argument("--out", type=Path, required=True)
    perspectives = commands.add_parser("role-perspectives", help="report a non-independent shared-runtime assessment")
    perspectives.add_argument("review", type=Path)
    perspectives.add_argument("--judgments", type=Path, required=True)
    perspectives.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == "plan":
            if args.desk is None:
                raise ValueError("Let the Taste desk read the manuscript first, as references/taste-desk.md explains, and "
                                 "name its record with --desk.")
            result = plan(args.source, args.version, args.scope, args.confirmed_cp, args.cp_approval,
                          args.evidence, comparison=read(args.comparison_basis), work_id=args.work_id,
                          candidate_cp=args.candidate_cp, discipline=args.discipline, thesis=args.thesis,
                          field_benchmark=args.benchmark, desk=args.desk, language=args.language)
        elif args.action in ("first-read-card", "seal-first-read", "prepare-turn-2"):
            joint = read(args.review)
            verify_inputs(joint, args.review.parent)
            if joint["protocol"] != PROTOCOL:
                raise ValueError("Native dispatch records require a current /4 plan.")
            if args.action == "first-read-card":
                result = institute_dispatch.first_card(joint, args.institute)
            elif args.action == "seal-first-read":
                result = institute_dispatch.seal_first(joint, args.institute, agent_review.digest(args.review),
                                                       args.card, args.receipt, args.reply, args.review.parent)
            else:
                result = institute_dispatch.prepare_handoff(
                    joint, args.institute, agent_review.digest(args.review), args.first_read,
                    [(role, Path(receipt), Path(reply)) for role, receipt, reply in args.specialist], args.review.parent,
                )
        elif args.action == "seal":
            if args.ne and args.provisional:
                raise ValueError("Use a provisional numeric score or NE.")
            if read(args.review).get("protocol") != PROTOCOL and not args.isolated:
                raise ValueError("Retain the original isolation declaration for a pinned /1–3 review.")
            result = seal(args.review, args.institute, args.workflow, args.report, args.basis, args.coverage,
                          args.assessment, args.score, args.provisional, args.ne, judgment=args.judgment,
                          turn_2_receipt=args.receipt, assessed_scope=args.assessed_scope)
        elif args.action == "role-perspectives":
            result = role_perspectives(args.review, args.judgments)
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
        if getattr(args, "out", None) is not None:
            write(args.out, result)
            if args.action in ("prepare-exchange", "role-perspectives"):
                joint = read(args.review)
                write_opinions(joint, result["scores"], args.out)
                if joint["protocol"] == PROTOCOL:
                    status = result["composite"].get("status") or result["review_execution"]["status"]
                    opportunities.handoff(args.out, joint["source"]["sha256"], joint["scope"], status)
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(bool(result.get("pending_institutes")))


if __name__ == "__main__":
    raise SystemExit(main())
