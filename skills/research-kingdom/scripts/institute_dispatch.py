"""Bind a host's real first reading and later handoff across the three institutes."""

from datetime import datetime, timezone

import agent_review
import audit
import argument_review
import economic_expression as eres
import committee_review
import institute_scores
import personnel

FIRST_PROTOCOL = "research-kingdom/institute-first-read/1"
HANDOFF_PROTOCOL = "research-kingdom/institute-turn-2/1"
ACADEMIC = tuple(f"research_{slot}" for slot in agent_review.FULL if slot not in ("reader", "council"))
TASTE = tuple(f"research_creative_{slot}" for slot in committee_review.SLOTS)
SPECIALISTS = {
    "academic": ACADEMIC + ("research_reader", "research_publication", "research_discipline"),
    "taste": TASTE + (committee_review.LIAISON_ROLE,),
    "output": tuple(f"research_quality_{slot}" for slot in agent_review.QUALITY_SLOTS if slot != "lead"),
}
REQUIRED = {**SPECIALISTS, "academic": ACADEMIC, "taste": TASTE}
OPINION_INSTRUCTION = (
    " Whatever the number, write your institute's own opinion and its own advice for the author in {language} with "
    "references/independent-opinions.md, before you see any other institute. Put it into the judgment as opinion: the view, "
    "what stands with its passage, and one to five pieces of advice, the most important first."
)
PROPOSITION_REVIEW_INSTRUCTION = (
    "Assess the submitted manuscript and registered evidence in every proposition state. Treat ABSENT or "
    "CANDIDATE as author-record status only. Base any numeric judgment, provisional scope or NE on the "
    "actual support, expressed argument, and fit of the primary comparisons. Never withhold, defer or "
    "reduce a score because a standalone proposition has not been approved."
)


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def dated(value, field):
    time = datetime.fromisoformat(audit.label(value, field))
    if time.tzinfo is None or time.utcoffset() is None:
        raise ValueError(f"Use a timezone-aware timestamp for {field}.")
    return time


def retained(item, folder):
    return agent_review.quality_file(item, folder)[0]


def first_card(joint, institute):
    card = personnel.first_read_card(institute, joint["source"], discipline=joint.get("discipline"))
    if "argument_policy" in joint:
        card["task"]["deliverable"] = argument_review.FIRST
    return card


def review_instruction(joint, institute):
    return (PROPOSITION_REVIEW_INSTRUCTION + (argument_review.SECOND if "argument_policy" in joint else "")
            + (institute_scores.instruction(institute, joint["score_policy"]) if "score_policy" in joint else "")
            + (eres.instruction(institute) if "expression_policy" in joint else "")
            + (OPINION_INSTRUCTION.format(language=joint["opinions"]["language"])
               if "opinions" in joint else ""))


def receipt(item, folder):
    path = retained(item, folder)
    record = audit.read_json(path)
    for field in ("host", "run_id"):
        audit.label(record.get(field), f"host receipt {field}")
    audit.option(record.get("exposure"), ("WITHHELD", "UNKNOWN", "VISIBLE"), "host receipt exposure")
    sent = dated(record.get("dispatched_at"), "dispatched_at")
    returned = dated(record.get("returned_at"), "returned_at")
    if returned < sent:
        raise ValueError("The original reply predates the recorded native host dispatch.")
    descriptor = record.get("input_record")
    prompt = retained(descriptor, path.parent)
    files = [retained(source, path.parent) for source in audit.array(record.get("inputs"), "receipt.inputs")]
    if len(set(files)) != len(files) or prompt in files or path in files:
        raise ValueError("Record the dispatched instruction separately from the material it supplied.")
    return record


def verify_first(joint, institute, plan_hash, first, folder):
    record = audit.obj(first, "first reading seal")
    if (
        record.get("protocol") != FIRST_PROTOCOL or record.get("plan_sha256") != plan_hash
        or record.get("institute") != institute
    ):
        raise ValueError("Bind the first reading to the same institute and exact joint plan.")
    card = retained(record.get("card"), folder)
    if audit.read_json(card) != first_card(joint, institute):
        raise ValueError("The first card must contain only the locked manuscript, neutral task and identity.")
    observed = receipt(record.get("receipt"), folder)
    if observed["inputs"] != [joint["source"]]:
        raise ValueError("The first native dispatch may supply only the locked manuscript.")
    reply = retained(record.get("reply"), folder)
    reserved = {joint["source"]["sha256"], record["card"]["sha256"], record["receipt"]["sha256"],
                observed["input_record"]["sha256"], *(item["sha256"] for item in joint["evidence"])}
    if record["reply"]["sha256"] in reserved or observed["run_id"] != record.get("run_id"):
        raise ValueError("Retain the lead's original first reply and the actual host run that returned it.")
    if dated(record.get("sealed_at"), "first reading seal") < dated(observed["returned_at"], "returned_at"):
        raise ValueError("Seal the lead's original reply after the first dispatch returns.")
    return observed, reply


def seal_first(joint, institute, plan_hash, card, dispatch, original, folder):
    dispatch_item = agent_review.descriptor(dispatch)
    observed = receipt(dispatch_item, folder)
    record = {
        "protocol": FIRST_PROTOCOL,
        "plan_sha256": plan_hash,
        "institute": institute,
        "run_id": observed["run_id"],
        "card": agent_review.descriptor(card),
        "receipt": dispatch_item,
        "reply": agent_review.descriptor(original),
        "sealed_at": timestamp(),
    }
    verify_first(joint, institute, plan_hash, record, folder)
    return record


def specialist_records(joint, institute, rows, lead, folder):
    shared = [joint["source"], *joint["evidence"]]
    known = {item["sha256"] for item in shared}
    registered, identities = {}, {lead["run_id"]}
    for row in audit.array(rows, "specialists"):
        row = audit.obj(row, "specialist")
        role = audit.option(row.get("role"), SPECIALISTS[institute], "specialist.role")
        observed = receipt(row.get("receipt"), folder)
        retained(row.get("reply"), folder)
        if observed["inputs"][:1] != [joint["source"]] or any(item not in shared for item in observed["inputs"]):
            raise ValueError("Specialists may use the manuscript and its registered supporting evidence.")
        reply_hash = row["reply"]["sha256"]
        if (
            role in registered or observed["run_id"] in identities or reply_hash in known
            or reply_hash in (observed["input_record"]["sha256"], row["receipt"]["sha256"])
        ):
            raise ValueError("Each specialist needs an assigned role, distinct native run and original reply.")
        registered[role] = {
            "role": role, "receipt": row["receipt"], "reply": row["reply"], "run_id": observed["run_id"],
            "exposure": observed["exposure"], "returned_at": observed["returned_at"],
        }
        known.add(reply_hash)
        identities.add(observed["run_id"])
    return registered


def prepare_handoff(joint, institute, plan_hash, first_path, specialists, folder):
    first = audit.read_json(first_path)
    verify_first(joint, institute, plan_hash, first, first_path.parent)
    rows = [{"role": role, "receipt": agent_review.descriptor(event), "reply": agent_review.descriptor(reply)}
            for role, event, reply in specialists]
    observed = specialist_records(joint, institute, rows, first, folder)
    handoff = {
        "protocol": HANDOFF_PROTOCOL,
        "plan_sha256": plan_hash,
        "institute": institute,
        "lead_run_id": first["run_id"],
        "first_read": agent_review.descriptor(first_path),
        "work_id": joint["work_id"],
        "source": joint["source"],
        "version": joint["version"],
        "requested_scope": joint["scope"],
        "common_evidence": joint["evidence"],
        "core_proposition_status": joint["core_proposition_status"],
        "core_proposition": joint["core_proposition"],
        "comparison_basis": joint["comparison_basis"],
        **({"benchmark": joint["benchmark"]} if "benchmark" in joint else {}),
        "specialists": list(observed.values()),
        "review_instruction": review_instruction(joint, institute),
        "prepared_at": timestamp(),
    }
    verify_handoff(joint, institute, plan_hash, handoff, folder)
    return handoff


def verify_handoff(joint, institute, plan_hash, handoff, folder):
    binding = {
        "protocol": HANDOFF_PROTOCOL,
        "plan_sha256": plan_hash,
        "institute": institute,
        "work_id": joint["work_id"],
        "source": joint["source"],
        "version": joint["version"],
        "requested_scope": joint["scope"],
        "common_evidence": joint["evidence"],
        "core_proposition_status": joint["core_proposition_status"],
        "core_proposition": joint["core_proposition"],
        "comparison_basis": joint["comparison_basis"],
        "benchmark": joint.get("benchmark"),
    }
    if any(handoff.get(key) != value for key, value in binding.items()):
        raise ValueError("The Turn 2 handoff must match the exact work, scope and evidence in the joint plan.")
    if handoff.get("review_instruction", PROPOSITION_REVIEW_INSTRUCTION) != review_instruction(joint, institute):
        raise ValueError("The read-only handoff must preserve the proposition review instruction.")
    path = retained(handoff.get("first_read"), folder)
    first = audit.read_json(path)
    observed, original = verify_first(joint, institute, plan_hash, first, path.parent)
    if handoff.get("lead_run_id") != first["run_id"]:
        raise ValueError("Turn 2 must go to the same native lead as the sealed first reading.")
    registered = specialist_records(joint, institute, handoff.get("specialists"), first, folder)
    if list(registered.values()) != handoff["specialists"]:
        raise ValueError("Retain the original specialist replies and exact host records in the handoff.")
    prepared = dated(handoff.get("prepared_at"), "Turn 2 handoff")
    if (prepared < dated(first["sealed_at"], "first reading seal")
            or any(prepared < dated(row["returned_at"], "specialist returned_at") for row in registered.values())):
        raise ValueError("Freeze the first reading and delivered specialist replies before preparing Turn 2.")
    if any(row["reply"]["sha256"] == first["reply"]["sha256"] for row in registered.values()):
        raise ValueError("Keep distinct original lead and specialist replies.")
    return first, observed, original, registered


def assessment(joint, institute, entry, folder):
    workflow = retained(entry.get("workflow"), folder)
    handoff = audit.read_json(workflow)
    first, observed, original, specialists = verify_handoff(
        joint, institute, entry["plan_sha256"], handoff, workflow.parent,
    )
    second = receipt(entry.get("turn_2_receipt"), folder)
    if second["run_id"] != first["run_id"] or second["host"] != observed["host"]:
        raise ValueError("The same native lead and host must receive the Turn 2 handoff.")
    if second["inputs"] != [entry["workflow"]]:
        raise ValueError("The actual Turn 2 dispatch must point to the exact retained handoff.")
    if (
        dated(second["dispatched_at"], "Turn 2 dispatch") < dated(handoff["prepared_at"], "Turn 2 handoff")
        or dated(entry["sealed_at"], "report seal") < dated(second["returned_at"], "Turn 2 returned_at")
    ):
        raise ValueError("Seal and deliver the Turn 2 handoff before reading the lead's final reply.")
    omitted = [role for role in REQUIRED[institute] if role not in specialists]
    recorded = all(row["exposure"] == "WITHHELD" for row in [observed, second, *specialists.values()])
    execution = {
        "status": ("PARTIAL" if omitted else "INDEPENDENT_RECORDED") if recorded else "UNVERIFIED",
        "missing_roles": omitted,
    }
    if entry["state"] == "ASSESSED" and execution["status"] != "INDEPENDENT_RECORDED":
        raise ValueError("Use provisional or NE when native review execution is incomplete or unverified.")
    identities = {first["run_id"], *(row["run_id"] for row in specialists.values())}
    reply_hashes = {row["reply"]["sha256"] for row in specialists.values()}
    used_hashes = {joint["source"]["sha256"], entry["report"]["sha256"],
                   *(item["sha256"] for item in joint["evidence"]), *reply_hashes}
    if joint["core_proposition"]:
        used_hashes.add(joint["core_proposition"]["source"]["sha256"])
    if entry["report"]["sha256"] in reply_hashes | {first["reply"]["sha256"]}:
        raise ValueError("The final judgment must retain its own original response.")
    return first["run_id"], identities, agent_review.descriptor(original), used_hashes, execution, reply_hashes
