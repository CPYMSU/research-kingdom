#!/usr/bin/env python3
"""Prepare role identity and task inputs for a host's Agent dispatch."""

import argparse
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

PERSONNEL_VERSION = "1.2"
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


def first_read_card(institute, source, *, discipline=None):
    """Construct the same source-only dispatch for any of the three institute leads."""
    data = registry()
    office = next((row for row in data["institutions"] if row["id"] == institute), None)
    if office is None:
        raise ValueError(f"Unknown scoring institute {institute!r}.")
    person = next(row for row in data["roles"] if row["id"] == office["chair_id"])
    identity = identity_card(person["agent_id"])
    if (not isinstance(source, dict) or not isinstance(source.get("path"), str)
            or not source["path"].strip() or not isinstance(source.get("sha256"), str)
            or not re.fullmatch(r"[a-f0-9]{64}", source["sha256"])):
        raise ValueError("Supply the descriptor of the locked manuscript.")
    card = {
        "slot": institute,
        "phase": "manuscript-only first reading",
        "identity_card": {key: identity[key] for key in (
            "staff_id", "technical_role", "display_name", "office", "institution", "attribution",
        )},
        "task": {
            "authority": "READ_ONLY",
            "responsibility": "Read the manuscript independently and reconstruct what its argument establishes.",
            "deliverable": "Return your original reading with passages that determine your interpretation.",
        },
        "inputs": {"sources": [{"path": source["path"], "sha256": source["sha256"]}]},
    }
    if discipline is not None:
        if not isinstance(discipline, str) or not discipline.strip():
            raise ValueError("Record the discipline as a brief field label.")
        card["discipline"] = discipline.strip()
    return card


def dispatch_card(record, slot, *, first_read=False, example_after_first_read=False):
    """Project an assignment without passing unrelated replies, scores or blind-reading keys."""
    protocol = record.get("protocol", "")
    if protocol.startswith("research-kingdom/three-institute-review/"):
        raise ValueError("Use institute_review.py for a Three-Institute plan. For current plans, start with first-read-card.")
    if record.get("personnel_version") != PERSONNEL_VERSION:
        raise ValueError("Use the personnel edition recorded in the plan.")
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
            if "core_proposition_status" in record:
                inputs["core_proposition_status"] = record["core_proposition_status"]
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


def worked_argument(path, section=None):
    """Retain the full selected argument, with a digest of its originating file."""
    path = path.resolve(strict=True)
    raw = path.read_bytes()
    content = raw.decode("utf-8-sig")
    if section is not None:
        headings = list(re.finditer(r"^(#{1,6})[ \t]+(.+?)[ \t]*\r?$", content, re.MULTILINE))
        matches = [position for position, heading in enumerate(headings) if heading[2].strip() == section]
        if len(matches) != 1:
            raise ValueError(f"Locate the unique worked-argument heading {section!r} in {path.name}.")
        position = matches[0]
        start = headings[position]
        end = next((heading.start() for heading in headings[position + 1:] if len(heading[1]) <= len(start[1])),
                   len(content))
        content = content[start.end():end]
    if not content.strip():
        raise ValueError(f"Provide the complete worked argument in {path.name}.")
    return {
        "source": {"path": str(path), "sha256": hashlib.sha256(raw).hexdigest()},
        "section": section,
        "complete_worked_text": content.strip(),
    }


def writing_example_card(record, slot, folder, example, *, section=None, nobel=None, nobel_section=None):
    """Attach author-permitted written examples only after retaining the role's original reading."""
    if not record.get("protocol", "").startswith("research-kingdom/creative-committee/") or slot not in (
        "chair", "core", "abstract", "introduction",
    ):
        raise ValueError("Use a committee Chair, core-proposition, abstract, or introduction writing assignment.")
    row = record.get("chair", {}) if slot == "chair" else record.get("runs", {}).get(slot, {})
    first = row.get("first_read" if slot == "chair" else "reply", {})
    if (not isinstance(row.get("run_id"), str) or not row["run_id"].strip()
            or not isinstance(first, dict) or not isinstance(first.get("path"), str) or not first["path"].strip()):
        raise ValueError("Retain the assigned Agent's actual run and original independent reading first.")
    original = (folder / first["path"]).resolve(strict=True)
    raw = original.read_bytes()
    if not raw.strip() or hashlib.sha256(raw).hexdigest() != first.get("sha256"):
        raise ValueError("The retained independent reading must match its recorded digest.")
    if original == (folder / record["source"]["path"]).resolve():
        raise ValueError("Retain the original reading separately from the manuscript.")
    if nobel_section is not None and nobel is None:
        raise ValueError("Provide the Nobel-related example file for the selected section.")
    card = dispatch_card(record, slot)
    examples = {"writing": worked_argument(example, section)}
    if nobel is not None:
        examples["nobel"] = worked_argument(nobel, nobel_section)
    card.update(
        phase="post-read worked argument for writing", inputs={},
        retained_reading={"run_id": row["run_id"], "source": {"path": str(original), "sha256": first["sha256"]}},
        worked_arguments=examples,
        task={
            "authority": "READ_ONLY",
            "responsibility": "Study how the selected argument develops its finding into an insight.",
            "deliverable": "Use the current work's evidence for your own connected argument.",
        },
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
    phase.add_argument("--first-read", action="store_true", help="manuscript-only intake for a scoped or pinned academic council")
    phase.add_argument("--example-after-first-read", action="store_true", help="return a post-read role example locator")
    phase.add_argument("--writing-example", type=Path, metavar="FILE", help="provide complete worked argument after first reading")
    card.add_argument("--example-section", metavar="HEADING")
    card.add_argument("--nobel-example", type=Path, metavar="FILE")
    card.add_argument("--nobel-section", metavar="HEADING")
    args = parser.parse_args()
    try:
        if args.command == "identity":
            result = identity_card(args.role, args.repo, historical=args.historical)
        else:
            record = json.loads(args.plan.read_text(encoding="utf-8-sig"))
            if args.writing_example is not None:
                result = writing_example_card(record, args.slot, args.plan.resolve().parent, args.writing_example,
                                              section=args.example_section, nobel=args.nobel_example,
                                              nobel_section=args.nobel_section)
            else:
                if any(option is not None for option in (args.example_section, args.nobel_example, args.nobel_section)):
                    raise ValueError("Use worked-argument selection options with --writing-example.")
                result = dispatch_card(record, args.slot, first_read=args.first_read,
                                       example_after_first_read=args.example_after_first_read)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
