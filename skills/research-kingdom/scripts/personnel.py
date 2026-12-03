#!/usr/bin/env python3
"""Prepare role identity and task inputs for a host's Agent dispatch."""

import argparse
import json
from functools import lru_cache
from pathlib import Path

PERSONNEL_VERSION = "1.1"
REPOSITORY = "research-kingdom"
COMPANION = "econ-research-evaluation"
REGISTRY = Path(__file__).resolve().parents[1] / "references" / "personnel-registry.json"


@lru_cache(maxsize=1)
def registry():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def identity_card(role, repo=REPOSITORY, *, historical=False):
    data = registry()
    for person in data["roles"]:
        primary = person["repo"] == repo and person["agent_id"] == role
        alias = repo == COMPANION and person.get("claude_alias") == role
        if primary or alias:
            break
    else:
        raise ValueError(f"Unknown Agent role {role!r} in {repo}.")
    if person["status"] == "historical" and not historical:
        raise ValueError(f"{role} is reserved for explicitly pinned historical reviews.")

    institution = next((item["name_en"] for item in data["institutions"]
                        if item["id"] == person["institution"]), "Historical protocols")
    card = {
        "staff_id": f"staff:{person['id']}",
        "technical_role": role,
        "status": person["status"],
        "display_name": person["display_name"],
        "chinese_name": person["persona_name"],
        "office": person["office_en"],
        "institution": institution,
        "expertise": person["expertise_persona"],
        "signature_question": person["signature_question"],
        "mandate": person["mandate"],
        "specialist_responsibility": person["economic_judgment_mandate"],
        "authority": person["authority"],
        "deliverable": person["deliverable"],
        "attribution": "Fictional AI research persona. Academic titles are role settings.",
        "scope": "Apply the role's technical instructions, evidence standards and permissions for this discipline and task.",
    }
    if alias:
        card["corresponding_role"] = person["agent_id"]
        if person.get("claude_alias_scope"):
            card["alias_scope"] = person["claude_alias_scope"]
    return card


def assign_identities(record, rows):
    record["personnel_version"] = PERSONNEL_VERSION
    for row in rows:
        row["identity_card"] = identity_card(row["role"])


def dispatch_card(record, slot, *, first_read=False, example_after_first_read=False):
    """Project an assignment without passing unrelated replies, scores or blind-reading keys."""
    if record.get("personnel_version") != PERSONNEL_VERSION:
        raise ValueError("Use the personnel edition recorded in the plan.")
    protocol = record.get("protocol", "")
    if first_read and (protocol != "research-kingdom/agents/1" or slot != "council" or example_after_first_read):
        raise ValueError("Use --first-read for the academic council's manuscript-only assignment.")
    row = record.get("runs", {}).get(slot)
    phase = "independent specialist reading"
    if protocol == "research-kingdom/agents/1":
        mode = f"read-only academic assessment ({record['profile']})"
        inputs = {"sources": record["sources"]}
        if slot.startswith("reader-"):
            phase = "blind reader"
            inputs = {"sources": record["sources"][:1], "questions": record["questions"]}
        elif first_read:
            phase = "manuscript-only first reading"
            inputs = {"sources": record["sources"][:1]}
        else:
            if slot == "council":
                phase = "academic synthesis"
            if record.get("core_proposition"):
                inputs["core_proposition"] = record["core_proposition"]["source"]
    elif protocol.startswith("research-kingdom/creative-committee/"):
        mode = f"read-only committee interpretation ({record['mode']})"
        inputs = {"sources": [record["source"]]}
        if slot in ("chair", "liaison"):
            row = record[slot]
        if slot == "chair":
            phase = "manuscript-only first reading"
        elif slot == "liaison":
            phase = "author guidance"
        else:
            inputs["evidence"] = record["evidence"]
            inputs["frozen_protocols"] = record["frozen_protocols"]
    elif protocol == "research-kingdom/result-quality-review/1":
        mode = f"read-only result quality review ({record['mode']})"
        inputs = {"sources": record["deliverable"]["files"]}
        if slot == "lead":
            phase = "deliverable-only first reading"
        else:
            inputs["related_sources"] = record["sources"]
    else:
        raise ValueError("Use an academic Agent, creative committee or result-quality plan.")
    if not isinstance(row, dict) or "role" not in row:
        raise ValueError(f"No role assigned to {slot!r}.")
    if not inputs["sources"]:
        raise ValueError("Lock the source before preparing an assignment.")
    identity = identity_card(row["role"])
    if row.get("identity_card") != identity:
        raise ValueError(f"The identity for {slot!r} differs from its recorded personnel edition.")
    task = {"authority": "READ_ONLY", "responsibility": identity["mandate"], "deliverable": identity["deliverable"]}
    if phase in ("manuscript-only first reading", "deliverable-only first reading"):
        task.update(
            responsibility="Read the locked work in isolation and reconstruct what it establishes.",
            deliverable="Retain the original independent reading with the actual run identity.",
        )
    card = {
        "slot": slot,
        "task_mode": mode,
        "phase": phase,
        "role_guide": f"agents/{row['role']}.toml",
        "identity_card": identity,
        "task": task,
        "inputs": inputs,
    }
    if example_after_first_read:
        card.update(phase="post-read worked example", inputs={}, example_reference={
            "path": "references/role-examples.md",
            "heading": row["role"],
            "use": "Consult after retaining the original independent reading or initial diagnosis.",
        })
        task.update(
            responsibility="Consult only the assigned role's worked example.",
            deliverable="Apply the example's reasoning to the already recorded case where appropriate.",
        )
    return card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    identity = commands.add_parser("identity", help="look up a fictional Agent by technical role")
    identity.add_argument("role")
    identity.add_argument("--repo", choices=(REPOSITORY, COMPANION), default=REPOSITORY)
    identity.add_argument("--historical", action="store_true")
    card = commands.add_parser("card", help="prepare the initial assignment for a planned slot")
    card.add_argument("plan", type=Path)
    card.add_argument("slot")
    phase = card.add_mutually_exclusive_group()
    phase.add_argument("--first-read", action="store_true", help="restrict the academic council to the manuscript")
    phase.add_argument("--example-after-first-read", action="store_true", help="return a role example locator only")
    args = parser.parse_args()
    try:
        if args.command == "identity":
            result = identity_card(args.role, args.repo, historical=args.historical)
        else:
            record = json.loads(args.plan.read_text(encoding="utf-8-sig"))
            result = dispatch_card(record, args.slot, first_read=args.first_read,
                                   example_after_first_read=args.example_after_first_read)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
