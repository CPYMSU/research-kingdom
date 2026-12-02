#!/usr/bin/env python3
"""Plan a creative committee consultation and verify its retained records."""

import argparse
import json
import os
import sys
from pathlib import Path

from agent_review import descriptor, digest

PROTOCOL = "research-kingdom/creative-committee/1"
SLOTS = ("core", "abstract", "introduction", "theory", "model", "data", "conclusion")
MODES = ("INDEPENDENT", "ROLE_PASSES")
SCIENCE_STATES = ("CLEAR", "UNRESOLVED", "UNKNOWN")


def plan(source, evidence=(), mode="INDEPENDENT"):
    primary = descriptor(source)
    return {
        "protocol": PROTOCOL,
        "mode": mode,
        "source": primary,
        "evidence": [descriptor(item) for item in evidence],
        "runs": {
            slot: {
                "role": f"research_creative_{slot}",
                "run_id": "",
                "source_sha256": primary["sha256"],
                "reply": {},
            }
            for slot in SLOTS
        },
        "consensus": {
            "source_sha256": primary["sha256"],
            "reviews": {slot: {"run_id": "", "sha256": ""} for slot in SLOTS},
            "document": {},
            "science": "UNKNOWN",
        },
    }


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


def validate(record, folder, output=None):
    if not isinstance(record, dict) or record.get("protocol") != PROTOCOL:
        raise ValueError("Unknown creative committee protocol.")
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

    consensus = record.get("consensus")
    science = "UNKNOWN"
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

    workflow = "INCOMPLETE" if pending else "COMPLETE"
    write_status = "NOT_REQUESTED"
    if output is not None:
        if science != "CLEAR":
            pending.append("Resolve material scientific issues in the proposed content.")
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
        if os.path.lexists(output) or output.resolve() in retained:
            pending.append("Choose a vacant new draft destination.")
        write_status = "BLOCKED" if pending else "VALIDATED"

    return {
        "workflow": workflow, "mode": mode, "science": science,
        "write": write_status, "pending": pending,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    prepare = sub.add_parser("plan", help="record the locked source and seven assignments")
    prepare.add_argument("--source", type=Path, required=True)
    prepare.add_argument("--evidence", type=Path, action="append", default=[])
    prepare.add_argument("--mode", choices=MODES, default=MODES[0])
    prepare.add_argument("--out", type=Path)
    check = sub.add_parser("check", help="verify consultation or separately recorded writing permission")
    check.add_argument("record", type=Path)
    check.add_argument("--for-write", type=Path, metavar="NEW_DRAFT", help="verify records for a vacant new draft")
    args = parser.parse_args()
    try:
        if args.action == "plan":
            result = plan(args.source, args.evidence, args.mode)
            if args.out:
                with args.out.open("x", encoding="utf-8") as stream:
                    stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
        else:
            record = json.loads(args.record.read_text(encoding="utf-8-sig"))
            result = validate(record, args.record.resolve().parent, args.for_write)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if args.action == "plan" or not result["pending"] else 1


if __name__ == "__main__":
    sys.exit(main())
