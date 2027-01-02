#!/usr/bin/env python3
"""Plan a creative committee consultation and verify its retained records."""

import argparse
import opportunities
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from agent_review import FRAMEWORK_VERSION, descriptor, digest, proposition_descriptor, verify_proposition
from chair_quotes import manuscript_paragraphs, quote_matches
from personnel import assign_identities

PROTOCOL = "research-kingdom/creative-committee/6"
OPINIONS_PROTOCOL = "research-kingdom/creative-committee/5"
BRIEF_PROTOCOL = "research-kingdom/creative-committee/4"
SEALED_PROTOCOL = "research-kingdom/creative-committee/3"
CHAIR_PROTOCOL = "research-kingdom/creative-committee/2"
LEGACY_PROTOCOL = "research-kingdom/creative-committee/1"
HANDOFF_PROTOCOL = "research-kingdom/chair-turn-2/3"
BRIEF_HANDOFF_PROTOCOL = "research-kingdom/chair-turn-2/2"
LEGACY_HANDOFF_PROTOCOL = "research-kingdom/chair-turn-2/1"
LIAISON_PROTOCOLS = (PROTOCOL, OPINIONS_PROTOCOL)
BRIEF_PROTOCOLS = (*LIAISON_PROTOCOLS, BRIEF_PROTOCOL)
SEALED_PROTOCOLS = (*BRIEF_PROTOCOLS, SEALED_PROTOCOL)
SLOTS = ("core", "abstract", "introduction", "theory", "model", "data", "conclusion")
LIAISON_ROLE = "research_author_liaison"
MODES = ("INDEPENDENT", "ROLE_PASSES")
SCIENCE_STATES = ("CLEAR", "UNRESOLVED", "UNKNOWN")
AUTHOR_REQUIREMENTS_STATES = ("CLEAR", "OPEN")
CHAIR_FINDINGS = tuple(f"T{i:02d}" for i in range(1, 7))
CHAIR_DISPOSITIONS = ("READY", "TARGETED REVISION", "HOLD", "REFRAME")


def plan(source, evidence=(), mode="INDEPENDENT", frozen_protocols=(), author_brief=None, *,
         confirmed_cp=None, cp_approval=None):
    primary = descriptor(source)
    record = {
        "protocol": PROTOCOL,
        "framework_version": FRAMEWORK_VERSION,
        "mode": mode,
        "source": primary,
        "revision_opinions_required": True,
        "core_proposition": proposition_descriptor(confirmed_cp, cp_approval),
        "evidence": [descriptor(item) for item in evidence],
        "frozen_protocols": [descriptor(item) for item in frozen_protocols],
        "author_brief": descriptor(author_brief) if author_brief is not None else {},
        "runs": {
            slot: {
                "role": f"research_creative_{slot}",
                "run_id": "",
                "source_sha256": primary["sha256"],
                "reply": {},
            }
            for slot in SLOTS
        },
        "chair": {
            "role": "research_creative_chair",
            "run_id": "",
            "source_sha256": primary["sha256"],
            "first_read": {},
            "prior_exposure": "UNKNOWN",
            "first_read_inputs": "UNKNOWN",
            "handoff": {},
        },
        "liaison": {
            "role": LIAISON_ROLE,
            "run_id": "",
            "source_sha256": primary["sha256"],
            "reply": {},
        },
        "consensus": {
            "source_sha256": primary["sha256"],
            "reviews": {slot: {"run_id": "", "sha256": ""} for slot in SLOTS},
            "document": {},
            "science": "UNKNOWN",
            "author_brief_sha256": "",
            "author_brief_confirmation": "",
            "author_requirements_state": "",
            "liaison": {"run_id": "", "sha256": ""},
            "chair": {
                "run_id": "",
                "readership": "",
                "actors": "",
                "conclusion": "",
                "disposition": "",
                "findings": {key: {"answer": None, "basis": "", "citation": {}} for key in CHAIR_FINDINGS},
            },
        },
    }
    assign_identities(record, (*record["runs"].values(), record["chair"], record["liaison"]))
    return record


def recorded(value):
    return isinstance(value, str) and bool(value.strip())


def inspect(item, folder):
    if not isinstance(item, dict) or not recorded(item.get("path")):
        raise ValueError("record the file path and SHA-256")
    path = (folder / item["path"]).resolve(strict=True)
    if path.stat().st_size == 0:
        raise ValueError("retained file is empty")
    if digest(path) != item.get("sha256"):
        raise ValueError("file differs from its recorded SHA-256")
    return path


def record_revision_opinions(record, folder, document, version):
    if not isinstance(record, dict) or record.get("protocol") not in LIAISON_PROTOCOLS:
        raise ValueError("Use a current committee plan to record revision opinions.")
    if not recorded(version):
        raise ValueError("Record the version of the reviewer revision-opinions document.")
    inspect(record.get("source"), folder)
    source_sha256 = record["source"]["sha256"]
    opinions = descriptor(document)
    inspect(opinions, folder)
    if opinions["sha256"] == source_sha256:
        raise ValueError("Record reviewer revision opinions in a separate file from the manuscript.")
    return {
        **record,
        "revision_opinions_required": True,
        "revision_opinions": {
            "version": version.strip(),
            "source_sha256": source_sha256,
            "document": opinions,
        },
    }


def first_read_binding(record, folder):
    if not isinstance(record, dict) or record.get("protocol") not in SEALED_PROTOCOLS:
        raise ValueError("The two-turn handoff needs a current committee plan.")
    chair = record.get("chair")
    if (
        not isinstance(chair, dict)
        or chair.get("role") != "research_creative_chair"
        or not recorded(chair.get("run_id"))
        or chair.get("prior_exposure") != "WITHHELD"
        or chair.get("first_read_inputs") != "MANUSCRIPT_ONLY"
    ):
        raise ValueError("Record the chair's distinct run and manuscript-only first-turn inputs.")
    runs = record.get("runs")
    if not isinstance(runs, dict) or set(runs) != set(SLOTS):
        raise ValueError("Keep the seven expert assignments in the committee plan.")
    if any(
        isinstance(row, dict) and recorded(row.get("run_id"))
        and row["run_id"].strip() == chair["run_id"].strip()
        for row in runs.values()
    ):
        raise ValueError("The chair's first reading requires a run distinct from the seven expert roles.")
    source = inspect(record.get("source"), folder)
    first_read = inspect(chair.get("first_read"), folder)
    source_hash = record["source"]["sha256"]
    if chair.get("source_sha256") != source_hash or first_read == source:
        raise ValueError("Retain a separate first reading of the locked manuscript.")
    protocols = record.get("frozen_protocols")
    if not isinstance(protocols, list):
        raise ValueError("Record frozen research protocols as a list.")
    protocol_paths = [inspect(item, folder) for item in protocols]
    has_brief = record["protocol"] in BRIEF_PROTOCOLS
    binding = {
        "protocol": BRIEF_HANDOFF_PROTOCOL if has_brief else LEGACY_HANDOFF_PROTOCOL,
        "chair_run_id": chair["run_id"],
        "source_sha256": source_hash,
        "first_read_sha256": chair["first_read"]["sha256"],
        "frozen_protocols": protocols,
    }
    if has_brief:
        brief_record = record.get("author_brief")
        try:
            brief = inspect(brief_record, folder)
        except (OSError, RuntimeError, ValueError) as error:
            raise ValueError(f"Retain the author guidance before Turn 2: {error}") from error
        if brief in (source, first_read) or brief in protocol_paths:
            raise ValueError("Retain the author guidance in a separate file.")
        binding["author_brief_sha256"] = brief_record["sha256"]
    if record["protocol"] in LIAISON_PROTOCOLS:
        evidence = record.get("evidence")
        if not isinstance(evidence, list):
            raise ValueError("Record the supporting evidence files as a list.")
        for item in evidence:
            inspect(item, folder)
        binding.update(protocol=HANDOFF_PROTOCOL, evidence=evidence)
        if record.get("framework_version") == FRAMEWORK_VERSION and record.get("core_proposition"):
            proposition = record["core_proposition"]
            verify_proposition(proposition, folder, (source, first_read, brief, *protocol_paths))
            binding["core_proposition"] = proposition
    return binding


def prepare_turn_2(record, folder):
    return {**first_read_binding(record, folder), "sealed_at": datetime.now(timezone.utc).isoformat()}


def verify_turn_2(record, folder, handoff):
    expected = first_read_binding(record, folder)
    if handoff is None:
        return False
    sealed = json.loads(handoff.read_text(encoding="utf-8-sig"))
    if not isinstance(sealed, dict):
        raise ValueError("Use the retained Turn 2 handoff record.")
    timestamp = sealed.pop("sealed_at", None)
    if not isinstance(timestamp, str) or datetime.fromisoformat(timestamp).tzinfo is None or sealed != expected:
        if record["protocol"] in LIAISON_PROTOCOLS:
            raise ValueError("Turn 2 handoff differs from the locked first reading, evidence, core proposition, frozen research records or author guidance.")
        if record["protocol"] == BRIEF_PROTOCOL:
            raise ValueError("Turn 2 handoff differs from the locked first reading, frozen research records or author guidance.")
        raise ValueError("Turn 2 handoff differs from the locked first reading or frozen research records.")
    return True


def check_chair(judgment, chair_run, pending, referred, *, quote_source=None):
    if not isinstance(judgment, dict) or not chair_run or judgment.get("run_id") != chair_run:
        pending.append("Bind the final conclusion to the independent chair's actual run.")
        return {}, None
    for field in ("readership", "actors", "conclusion"):
        if not recorded(judgment.get(field)):
            pending.append(f"Chair: record {field}.")
    disposition = judgment.get("disposition")
    if disposition not in CHAIR_DISPOSITIONS:
        pending.append("Chair: record READY, TARGETED REVISION, HOLD or REFRAME.")
        disposition = None
    findings = judgment.get("findings")
    if not isinstance(findings, dict) or set(findings) != set(CHAIR_FINDINGS):
        pending.append("Chair: record the six grounded findings T01 through T06.")
        return {}, disposition
    answers = {}
    for key, finding in findings.items():
        if (
            not isinstance(finding, dict) or "answer" not in finding
            or (finding["answer"] is not None and type(finding["answer"]) is not bool)
            or not recorded(finding.get("basis"))
        ):
            pending.append(f"Chair: give {key} a yes, no, or pending judgment with its basis.")
        else:
            answer = finding["answer"]
            if answer is True and quote_source is not None:
                paragraphs, sha256 = quote_source
                if not quote_matches(paragraphs, finding.get("citation"), sha256):
                    answer = False
                    pending.append(f"Chair: {key} has no verified quotation at its source paragraph. Refer it for targeted revision.")
            if quote_source is not None and answer is False:
                referred.append(key)
            answers[key] = answer
    return answers, disposition


def validate(record, folder, output=None):
    if not isinstance(record, dict) or record.get("protocol") not in (*SEALED_PROTOCOLS, CHAIR_PROTOCOL, LEGACY_PROTOCOL):
        raise ValueError("Unknown creative committee protocol.")
    current = record["protocol"] in LIAISON_PROTOCOLS
    has_brief = record["protocol"] in BRIEF_PROTOCOLS
    strict = record["protocol"] in SEALED_PROTOCOLS
    has_chair = record["protocol"] != LEGACY_PROTOCOL
    mode = record.get("mode")
    if mode not in MODES:
        raise ValueError("Record the actual committee mode, INDEPENDENT or ROLE_PASSES.")

    pending = []
    retained = set()

    def retain(item, label):
        try:
            path = inspect(item, folder)
            if path in retained:
                raise ValueError("retain a separate file for this record")
            retained.add(path)
            return path
        except (OSError, RuntimeError, ValueError) as error:
            pending.append(f"{label}: {error}")
            return None

    source_record = record.get("source")
    source = retain(source_record, "manuscript")
    source_sha256 = source_record["sha256"] if source is not None else None
    evidence = record.get("evidence")
    if not isinstance(evidence, list):
        pending.append("Record the evidence files as a list.")
        evidence = []
    for item in evidence:
        retain(item, "evidence")
    if strict:
        protocols = record.get("frozen_protocols")
        if not isinstance(protocols, list):
            pending.append("Record frozen research protocol files as a list.")
        else:
            for item in protocols:
                retain(item, "frozen research protocol")
    brief_sha256 = None
    if has_brief:
        brief_record = record.get("author_brief")
        if retain(brief_record, "author guidance") is not None:
            brief_sha256 = brief_record["sha256"]

    runs = record.get("runs")
    if not isinstance(runs, dict):
        runs = {}
    if set(runs) != set(SLOTS):
        pending.append("Keep all seven assigned role records.")

    participants = {}
    identities = set()
    for slot in SLOTS:
        row = runs.get(slot)
        if not isinstance(row, dict) or row.get("role") != f"research_creative_{slot}":
            pending.append(f"{slot}: assigned role missing or mismatched.")
            continue
        run_id = row.get("run_id")
        valid_id = recorded(run_id)
        if not valid_id or (mode == "INDEPENDENT" and run_id.strip() in identities):
            pending.append(f"{slot}: record the actual run ID for this role and mode.")
            valid_id = False
        if valid_id:
            identities.add(run_id.strip())
        reply = retain(row.get("reply"), f"{slot} reply")
        if not source_sha256 or row.get("source_sha256") != source_sha256:
            pending.append(f"{slot}: report the locked manuscript version.")
        elif reply is not None and valid_id:
            participants[slot] = {"run_id": run_id, "sha256": row["reply"]["sha256"]}

    liaison_receipt = None
    if current:
        liaison = record.get("liaison")
        if not isinstance(liaison, dict) or liaison.get("role") != LIAISON_ROLE:
            pending.append("Assign the Author Requirements Liaison alongside the Chair and seven experts.")
        else:
            liaison_run = liaison.get("run_id")
            valid_id = recorded(liaison_run) and (mode == "ROLE_PASSES" or liaison_run.strip() not in identities)
            if valid_id:
                identities.add(liaison_run.strip())
            else:
                pending.append("Record the actual Author Requirements Liaison run ID for this mode.")
            reply = retain(liaison.get("reply"), "liaison reply")
            if not source_sha256 or liaison.get("source_sha256") != source_sha256:
                pending.append("Liaison: report the locked manuscript version.")
            elif reply is not None and valid_id:
                liaison_receipt = {"run_id": liaison_run, "sha256": liaison["reply"]["sha256"]}

    consensus = record.get("consensus")
    science = "UNKNOWN"
    indicators = {}
    disposition = None
    chair_run = None
    referred = []
    isolated = False
    requirements_state = None
    if has_chair:
        chair = record.get("chair")
        if not isinstance(chair, dict) or chair.get("role") != "research_creative_chair":
            pending.append("Assign a separate chair outside the seven expert roles.")
        else:
            candidate = chair.get("run_id")
            if not recorded(candidate) or candidate.strip() in identities:
                pending.append("Record a chair run distinct from all other assigned roles.")
            else:
                chair_run = candidate
            if not source_sha256 or chair.get("source_sha256") != source_sha256:
                pending.append("The chair must use the locked manuscript version.")
            if chair.get("prior_exposure") not in ("WITHHELD", "VISIBLE", "UNKNOWN"):
                pending.append("Record the chair's exposure to earlier judgments.")
            retain(chair.get("first_read"), "chair's first reading")
            if strict:
                handoff = retain(chair.get("handoff"), "sealed Turn 2 handoff")
                try:
                    isolated = verify_turn_2(record, folder, handoff) and chair_run is not None
                except (OSError, RuntimeError, ValueError) as error:
                    pending.append(f"Chair: {error}")
    if not isinstance(consensus, dict):
        pending.append("Retain the integrated committee result.")
    else:
        retain(consensus.get("document"), "committee result")
        if not source_sha256 or consensus.get("source_sha256") != source_sha256:
            pending.append("Bind the committee result to the locked manuscript.")
        if len(participants) != len(SLOTS) or consensus.get("reviews") != participants:
            pending.append("Bind the committee result to all seven retained role replies.")
        if consensus.get("science") in SCIENCE_STATES:
            science = consensus["science"]
        else:
            pending.append("Record the scientific state of the proposed content.")
        if current and (liaison_receipt is None or consensus.get("liaison") != liaison_receipt):
            pending.append("Bind the committee result to the retained Author Requirements Liaison reply.")
        if has_brief:
            acknowledged = brief_sha256 is not None and consensus.get("author_brief_sha256") == brief_sha256
            if not acknowledged:
                pending.append("Bind the committee result to the author guidance it considered.")
            state = consensus.get("author_requirements_state")
            if state not in AUTHOR_REQUIREMENTS_STATES:
                pending.append("Record whether applicable author requirements are CLEAR or OPEN.")
            elif acknowledged:
                requirements_state = state
        if has_chair:
            quote_source = None
            if strict:
                reviewed, reviewed_hash = source, source_sha256
                if "reviewed_text" in consensus:
                    proposal = consensus["reviewed_text"]
                    reviewed = retain(proposal, "exact reviewed proposal")
                    reviewed_hash = proposal["sha256"] if reviewed is not None else None
                paragraphs = manuscript_paragraphs(reviewed) if reviewed is not None else None
                quote_source = paragraphs, reviewed_hash
            indicators, disposition = check_chair(
                consensus.get("chair"), chair_run, pending, referred, quote_source=quote_source,
            )

    workflow = "INCOMPLETE" if pending else "COMPLETE"
    write_status = "NOT_REQUESTED"
    if output is not None:
        if current and record.get("framework_version") == FRAMEWORK_VERSION and not record.get("core_proposition"):
            pending.append("Record the author's approval of the exact standalone core proposition before writing.")
        if science != "CLEAR":
            pending.append("Resolve material scientific issues in the proposed content.")
        if requirements_state == "OPEN":
            pending.append("Resolve open author requirements before writing a new draft.")
        if has_brief and (not isinstance(consensus, dict) or not recorded(consensus.get("author_brief_confirmation"))):
            pending.append("Record where the author confirmed the acknowledged guidance before writing a new draft.")
        authorization = record.get("authorization")
        if not isinstance(authorization, dict):
            pending.append("Record explicit author permission for the new draft.")
        else:
            retain(authorization.get("evidence"), "author permission")
            if not source_sha256 or authorization.get("source_sha256") != source_sha256:
                pending.append("Bind author permission to the locked manuscript.")
            approved_path = authorization.get("output_path")
            if not recorded(approved_path) or (folder / approved_path).resolve() != output.resolve():
                pending.append("Name the same new draft destination in the permission record and check.")
        if record["protocol"] == PROTOCOL or (current and record.get("revision_opinions_required") is True):
            opinions = record.get("revision_opinions")
            if not isinstance(opinions, dict) or not recorded(opinions.get("version")):
                pending.append("Retain the versioned reviewer revision-opinions document before writing.")
            else:
                document = retain(opinions.get("document"), "reviewer revision opinions")
                if not source_sha256 or opinions.get("source_sha256") != source_sha256:
                    pending.append("Bind the reviewer revision opinions to the locked manuscript.")
                if document is not None:
                    if opinions["document"]["sha256"] == source_sha256:
                        pending.append("Record reviewer revision opinions in a separate file from the manuscript.")
                    proposition = record.get("core_proposition")
                    if proposition:
                        try:
                            verify_proposition(proposition, folder, (document,))
                        except (OSError, RuntimeError, ValueError) as error:
                            pending.append(f"Core proposition: {error}")
        if os.path.lexists(output) or output.resolve() in retained:
            pending.append("Choose a vacant new draft destination.")
        write_status = "BLOCKED" if pending else "VALIDATED"

    result = {
        "workflow": workflow, "mode": mode, "science": science,
        "write": write_status, "pending": pending,
    }
    if "framework_version" in record:
        result["framework_version"] = record["framework_version"]
    if has_chair:
        result["chair_indicators"] = indicators
        result["chair_disposition"] = disposition
    if strict:
        result["chair_isolation"] = "RECORDED" if isolated else "PROVISIONAL"
        result["chair_targeted_revision"] = referred
    if has_brief:
        result["author_requirements_state"] = requirements_state
    if record["protocol"] == PROTOCOL:
        # The assembler has no final artifact to read at the pre-write stage.
        result["delivery"] = "UNASSESSED"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    prepare = sub.add_parser("plan", help="record the locked source, specialists, Chair and liaison")
    prepare.add_argument("--source", type=Path, required=True)
    prepare.add_argument("--evidence", type=Path, action="append", default=[])
    prepare.add_argument("--frozen-protocol", type=Path, action="append", default=[])
    prepare.add_argument("--author-brief", type=Path, help="separate file containing the applicable author guidance")
    prepare.add_argument("--confirmed-cp", type=Path, metavar="FILE", help="standalone author-approved core proposition")
    prepare.add_argument("--cp-approval", metavar="REF", help="where the author confirmed the exact proposition")
    prepare.add_argument("--mode", choices=MODES, default=MODES[0])
    prepare.add_argument("--out", type=Path)
    handoff = sub.add_parser("prepare-turn-2", help="seal and retain the isolated first read before handoff")
    handoff.add_argument("record", type=Path)
    handoff.add_argument("--out", type=Path, required=True)
    opinions = sub.add_parser("record-revision-opinions", help="pin the reviewer revision-opinions document")
    opinions.add_argument("record", type=Path)
    opinions.add_argument("--document", type=Path, required=True)
    opinions.add_argument("--version", required=True)
    opinions.add_argument("--out", type=Path, required=True, help="new plan file beside the original record")
    check = sub.add_parser("check", help="verify consultation or separately recorded writing permission")
    check.add_argument("record", type=Path)
    check.add_argument("--for-write", type=Path, metavar="NEW_DRAFT", help="verify records for a vacant new draft")
    args = parser.parse_args()
    try:
        if args.action == "plan":
            result = plan(args.source, args.evidence, args.mode, args.frozen_protocol, author_brief=args.author_brief,
                          confirmed_cp=args.confirmed_cp, cp_approval=args.cp_approval)
            if args.out:
                with args.out.open("x", encoding="utf-8") as stream:
                    stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
        else:
            record = json.loads(args.record.read_text(encoding="utf-8-sig"))
            folder = args.record.resolve().parent
            if args.action == "prepare-turn-2":
                result = prepare_turn_2(record, folder)
            elif args.action == "record-revision-opinions":
                if args.out.resolve().parent != folder:
                    raise ValueError("Place the new plan beside the original record so its retained paths still resolve.")
                if args.document.resolve() == args.record.resolve():
                    raise ValueError("Record the reviewer revision opinions separately from the committee plan.")
                result = record_revision_opinions(record, folder, args.document, args.version)
            else:
                result = validate(record, folder, args.for_write)
                if not args.for_write and not result["pending"] and record["protocol"] == PROTOCOL:
                    opportunities.handoff(args.record, record["source"]["sha256"], "Taste committee", result["workflow"])
            if args.action in ("prepare-turn-2", "record-revision-opinions"):
                with args.out.open("x", encoding="utf-8") as stream:
                    stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if args.action != "check" or not result["pending"] else 1


if __name__ == "__main__":
    sys.exit(main())
