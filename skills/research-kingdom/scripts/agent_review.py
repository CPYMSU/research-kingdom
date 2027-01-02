#!/usr/bin/env python3
"""Plan a Skill-led review and verify the local records of actual Agent work."""

import argparse
import opportunities
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

from personnel import assign_identities

PROTOCOL = "research-kingdom/agents/1"
FRAMEWORK_VERSION = "2.6"
INTERPRETATION_ONLY = "INTERPRETATION_ONLY"
EVALUATION_POLICY = "MK-V2.5-2026-12-03-L3"
SIX_DIMENSION_EVALUATION_POLICY = "MK-V2.5-2026-12-03-L2"
SEVEN_DIMENSION_EVALUATION_POLICY = "MK-V2.5-2026-12-03"
EVALUATION_POLICIES = (EVALUATION_POLICY, SIX_DIMENSION_EVALUATION_POLICY, SEVEN_DIMENSION_EVALUATION_POLICY)
ROLES = (
    "question",
    "originality",
    "methods",
    "evidence",
    "visuals",
    "language",
    "reader",
    "publication",
    "council",
    "discipline",
    "writer",
    "taste_committee",
)
FULL = (
    "question",
    "originality",
    "methods",
    "evidence",
    "visuals",
    "language",
    "reader",
    "council",
)
PROFILES = {
    "article": FULL,
    "thesis": FULL,
    "comparison": FULL,
    "submission-readiness": FULL[:-1] + ("publication", "council"),
    "core-proposition": ("question", "methods", "evidence"),
    "novelty": ("originality",),
    "visuals": ("visuals",),
    "methods": ("methods",),
    "evidence": ("evidence",),
    "academic-gates": ("methods", "evidence", "originality", "council"),
    "language": ("language", "reader"),
    "passage": ("language",),
    "statement-validity": ("language", "evidence"),
    "publication": ("publication",),
    "portfolio": ("evidence", "publication", "council"),
    "discipline-calibration": ("discipline", "council"),
    "scholarly-taste": ("taste_committee",),
}
QIDS = [f"Q{i}" for i in range(1, 7)]
CRITICAL = {"claim", "indicator", "limits"}
TOPICS = CRITICAL | {"evidence", "mechanism", "significance"}
FINAL_VERSION = "FR-V1.0"
FINAL_PROFILES = {"article", "thesis", "comparison", "submission-readiness"}
FINAL_CHECKS = ("claim", "significance", "comprehension", "expression")
CLAIM_CHECKS = ("overclaiming", "underclaiming")
MK_NARRATIVE = "mk-economics"
NARRATIVE_CHECKS = ("abstract", "introduction", "discussion", "flow", "boundaries")
FINAL_STATUSES = ("PASS", "FAIL", "UNKNOWN")
QUALITY_PROTOCOL = "research-kingdom/result-quality-review/1"
QUALITY_SLOTS = ("index", "findings", "literature", "concepts", "synthesis", "lead")
QUALITY_MODES = ("INDEPENDENT", "SHARED", "PROVISIONAL")


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def descriptor(path):
    return {"path": str(path.resolve()), "sha256": digest(path)}


def empty_checks(names):
    return {
        name: {"status": "UNKNOWN", "locator": "", "reason": "", "next_action": ""}
        for name in names
    }


def plan(profile, readers=None, narrative_profile=None, *, legacy=False, confirmed_cp=None, cp_approval=None,
         interpretation_only=None, candidate_cp=None):
    roles = PROFILES[profile]
    if legacy and interpretation_only:
        raise ValueError("An interpretation-only assignment requires a current review plan.")
    if profile == "scholarly-taste" and not legacy:
        raise ValueError("Use committee_review.py for the current seven-expert committee, or --legacy for a pinned V1.1 review.")
    if narrative_profile is not None and (
        not legacy or narrative_profile != MK_NARRATIVE or profile not in FINAL_PROFILES
    ):
        raise ValueError("Use --legacy for the historical full MK economics narrative profile.")
    if readers is None:
        readers = int(legacy and "reader" in roles)
    if (
        type(readers) is not int or readers < 0
        or (readers > 0 and "reader" not in roles)
        or (legacy and "reader" in roles and readers == 0)
    ):
        raise ValueError(
            "Use at least one reader for a full comprehension test; use zero for other profiles."
        )
    assignments = {}
    for role in roles:
        for number in range(1, (readers if role == "reader" else 1) + 1):
            slot = f"reader-{number}" if role == "reader" else role
            assignments[slot] = {"role": "research_" + role, "run_id": "", "reply": {}}
            if role == "taste_committee":
                assignments[slot].update(initial_reply={}, prior_exposure="UNKNOWN")
    record = {
        "protocol": PROTOCOL,
        "profile": profile,
        "reader_count": readers,
        "coordinator_run": "",
        "sources": [],
        "questions": {},
        "key": {},
        "runs": assignments,
    }
    if not legacy:
        record["framework_version"] = FRAMEWORK_VERSION
        record["evaluation_policy"] = EVALUATION_POLICY
        if interpretation_only is not False:
            record["review_mode"] = INTERPRETATION_ONLY
            status, proposition = review_proposition(confirmed_cp, cp_approval, candidate_cp)
            record.update(core_proposition_status=status, core_proposition=proposition)
        elif candidate_cp is not None:
            raise ValueError("Candidate core propositions apply to read-only interpretation.")
        elif profile in FINAL_PROFILES or confirmed_cp is not None or cp_approval is not None:
            # Reproduce the contract of an earlier weighted Agent plan for pinned callers.
            record["core_proposition"] = proposition_descriptor(confirmed_cp, cp_approval)
        assign_identities(record, assignments.values())
    elif confirmed_cp is not None or cp_approval is not None or candidate_cp is not None:
        raise ValueError("Use the inputs recorded under the pinned historical rules.")
    elif profile in FINAL_PROFILES:
        record["final_review"] = {
            "version": FINAL_VERSION,
            "source_sha256": "",
            "council_run_id": "",
            "checks": empty_checks(FINAL_CHECKS),
            "claim_balance": empty_checks(CLAIM_CHECKS),
        }
        if narrative_profile:
            record["final_review"].update(
                narrative_profile=narrative_profile,
                narrative_checks=empty_checks(NARRATIVE_CHECKS),
                boundaries_ledger={},
            )
    return record


def proposition_descriptor(path, approval):
    if path is None and approval is None:
        return {}
    if path is None or not isinstance(approval, str) or not approval.strip():
        raise ValueError("Provide the confirmed proposition file and the exact author approval reference together.")
    return {"source": descriptor(path), "approval": approval.strip()}


def verify_proposition(proposition, folder, excluded=()):
    if not isinstance(proposition, dict) or not quality_reported(proposition.get("approval")):
        raise ValueError("Record the author's approval of the exact standalone core proposition.")
    path, _ = quality_file(proposition.get("source"), folder)
    if path in excluded:
        raise ValueError("Keep the approved core proposition in a separate file.")
    return path


def review_proposition(confirmed, approval, candidate=None):
    """Describe an available proposition without making it a prerequisite to reading."""
    if candidate is not None:
        if confirmed is not None or approval is not None:
            raise ValueError("Register a candidate or an author-approved proposition for this review.")
        return "CANDIDATE", {"source": descriptor(candidate)}
    approved = proposition_descriptor(confirmed, approval)
    return ("APPROVED", approved) if approved else ("ABSENT", {})


def verify_review_proposition(proposition, status, folder, excluded=()):
    if status == "APPROVED":
        return verify_proposition(proposition, folder, excluded)
    if status == "ABSENT" and proposition == {}:
        return None
    if status == "CANDIDATE" and isinstance(proposition, dict) and set(proposition) == {"source"}:
        path, _ = quality_file(proposition["source"], folder)
        if path not in excluded:
            return path
    raise ValueError("Record an approved, unapproved candidate, or absent standalone core proposition.")


def validate(record, folder, require_final=False, require_narrative=None, *, inputs_only=False):
    if not isinstance(record, dict) or record.get("protocol") != PROTOCOL:
        raise ValueError("Unknown Agent review protocol.")
    if not isinstance(record.get("profile"), str) or record["profile"] not in PROFILES:
        raise ValueError("Unknown review profile.")
    policy = record.get("evaluation_policy")
    if policy is not None and policy not in EVALUATION_POLICIES:
        raise ValueError("Unknown evaluation policy.")
    legacy = policy is None
    if legacy and record.get("framework_version") == FRAMEWORK_VERSION:
        raise ValueError("Current framework plans require a recorded evaluation policy.")
    if "review_mode" in record and (
        legacy or record.get("framework_version") != FRAMEWORK_VERSION
        or record["review_mode"] != INTERPRETATION_ONLY
    ):
        raise ValueError("Use a current plan for interpretation-only assignments.")
    status = record.get("core_proposition_status")
    if "core_proposition_status" in record and record.get("review_mode") != INTERPRETATION_ONLY:
        raise ValueError("Use a read-only interpretation plan for current proposition status.")
    if not legacy and (require_final or require_narrative or "final_review" in record):
        raise ValueError("Historical text acceptance applies only to a legacy review record.")
    base = plan(record["profile"], record.get("reader_count"), require_narrative, legacy=legacy)
    issues, failed, readers = [], [], {}

    def note(label, message):
        issues.append(f"{label}: {message}")

    def inspect(item, label):
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("path"), str)
            or not item["path"].strip()
        ):
            note(label, "file path and SHA-256 required")
            return None
        path = folder / item["path"]
        try:
            if digest(path) != item.get("sha256"):
                note(label, "file does not match its recorded SHA-256")
                return None
            return path.resolve()
        except OSError:
            note(label, "missing or unreadable file")

    def parse(path, label):
        if path:
            try:
                value = json.loads(path.read_text(encoding="utf-8-sig"))
                if isinstance(value, dict):
                    return value
            except (OSError, UnicodeError, ValueError):
                pass
            note(label, "expected a UTF-8 JSON object")
        return {}

    def text(value):
        return isinstance(value, str) and bool(value.strip())

    sources = record.get("sources")
    if not isinstance(sources, list) or len(sources) < (
        2 if record["profile"] == "comparison" else 1
    ):
        note("sources", "register the material inspected, including both drafts for a comparison")
        sources = []
    input_paths = [inspect(item, "source") for item in sources]
    if len(set(input_paths)) != len(input_paths):
        note("sources", "duplicate source files")
    primary = sources[0].get("sha256") if sources and isinstance(sources[0], dict) else None
    if not legacy and record.get("framework_version") == FRAMEWORK_VERSION and (
        "core_proposition_status" in record or record["profile"] in FINAL_PROFILES or record.get("core_proposition")
    ):
        try:
            proposition = (
                verify_review_proposition(record.get("core_proposition"), status, folder, input_paths[:1])
                if "core_proposition_status" in record else
                verify_proposition(record.get("core_proposition"), folder, input_paths[:1])
            )
            if proposition is not None and proposition not in input_paths:
                input_paths.append(proposition)
        except (OSError, RuntimeError, ValueError) as error:
            note("core_proposition", str(error))
    coordinator = record.get("coordinator_run")
    if not text(coordinator):
        note("coordinator_run", "actual host run identity required")
    seen_ids, seen_paths = {coordinator} if text(coordinator) else set(), set()
    if base["reader_count"]:
        questions = parse(inspect(record.get("questions"), "questions"), "questions")
        key = parse(inspect(record.get("key"), "key"), "key")
        if (
            set(questions) != set(QIDS)
            or not all(text(questions.get(qid)) for qid in QIDS)
            or len({str(v).strip() for v in questions.values()}) != 6
        ):
            note("questions", "six distinct preassigned prompts required")
        topics = set()
        for qid in QIDS:
            row = key.get(qid)
            if (
                not isinstance(row, dict)
                or not text(row.get("expected"))
                or not text(row.get("location"))
            ):
                note(qid, "missing expected answer or location in locked key")
            elif (
                not isinstance(row.get("topic"), str)
                or row["topic"] not in TOPICS
                or type(row.get("critical")) is not bool
            ):
                note(qid, "invalid topic or critical setting in locked key")
            else:
                topics.add(row["topic"])
                if row["topic"] in CRITICAL and not row["critical"]:
                    note(qid, "required critical topic")
        if set(key) != set(QIDS) or topics != TOPICS:
            note("key", "the six specified topics must each occur once")
    else:
        key = {}
    runs = record.get("runs")
    if not isinstance(runs, dict):
        runs = {}
    if set(runs) != set(base["runs"]):
        note("runs", "return every registered assignment and keep each reader")
    shared_inputs_valid = not issues
    if inputs_only:
        return {"profile": record["profile"], "dispatch": "READY" if shared_inputs_valid else "PENDING",
                "pending": issues}
    ids = [r.get("run_id") for r in runs.values() if isinstance(r, dict) and text(r.get("run_id"))]
    council_run = None
    council_reply = ""
    for slot, assignment in base["runs"].items():
        initial = len(issues)
        row = runs.get(slot)
        if not isinstance(row, dict) or row.get("role") != assignment["role"]:
            note(slot, "missing or incorrect assigned role")
            continue
        run_id = row.get("run_id")
        if not text(run_id) or run_id in seen_ids or ids.count(run_id) > 1:
            note(slot, "distinct actual host run ID required")
        else:
            seen_ids.add(run_id)
        path = inspect(row.get("reply"), slot)
        if path is None:
            continue
        if path in seen_paths or path in input_paths:
            note(slot, "retain a separate original reply from this run")
        seen_paths.add(path)
        if row.get("source_sha256") != primary or not primary:
            note(slot, "wrong reviewed version")
        if slot == "taste_committee":
            initial_reply = inspect(row.get("initial_reply"), "committee initial reading")
            if initial_reply is not None and (initial_reply in seen_paths or initial_reply in input_paths):
                note(slot, "retain the initial reading in its own file")
            if row.get("prior_exposure") not in ("WITHHELD", "VISIBLE", "UNKNOWN"):
                note(slot, "record whether earlier reviews or grades were visible during the initial reading")
        if assignment["role"] != "research_reader":
            try:
                raw = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                raw = ""
            location = row.get("locator")
            if not text(location) or location not in raw or not raw.strip():
                note(slot, "cite a source locator that appears in the preserved specialist reply")
            if slot == "council" and len(issues) == initial:
                council_run = run_id
                council_reply = raw
            continue
        if any(
            row.get(flag) is not True
            for flag in ("independent", "fresh_context", "blind_inputs_only")
        ):
            note(slot, "independent fresh run and blind handoff required")
        if not isinstance(record.get("questions"), dict) or row.get("questions_sha256") != record[
            "questions"
        ].get("sha256"):
            note(slot, "prompt set differs from the locked six")
        answers = parse(path, slot)
        if isinstance(answers.get("answers"), dict):
            answers = answers["answers"]
        if set(answers) != set(QIDS) or not all(text(answers.get(qid)) for qid in QIDS):
            note(slot, "retain six original answers")
        grades = row.get("grades")
        if not isinstance(grades, dict) or set(grades) != set(QIDS):
            note(slot, "record all six scores and reasons")
            grades = {}
        scores = {}
        for qid, grade in grades.items():
            if (
                not isinstance(grade, dict)
                or type(grade.get("score")) is not int
                or grade["score"] not in (0, 1, 2)
                or not text(grade.get("reason"))
            ):
                note(slot, f"{qid} needs a 0–2 mark and evidence-linked reason")
            else:
                scores[qid] = grade["score"]
        if (
            shared_inputs_valid
            and len(issues) == initial
            and len(scores) == 6
            and all(isinstance(key.get(q), dict) for q in QIDS)
        ):
            total = sum(scores.values())
            misses = [q for q in QIDS if key[q].get("critical") is True and scores[q] != 2]
            readers[slot] = {"total": total, "missed_critical": misses}
            if total < 11 or misses:
                failed.append(slot)
    reader_gate = None
    if base["reader_count"]:
        reader_gate = (
            "FAIL" if failed else "PASS" if len(readers) == base["reader_count"] else "UNKNOWN"
        )
    result = {
        "profile": record["profile"],
        "reader_gate": reader_gate,
        "readers": readers,
        "readers_below_threshold": failed,
        "pending": issues,
    }
    if not legacy:
        result["evaluation_policy"] = policy
        if policy == EVALUATION_POLICY:
            result["delivery"] = "UNASSESSED"
        if "framework_version" in record:
            result["framework_version"] = record["framework_version"]
        del result["reader_gate"]
        del result["readers_below_threshold"]
        for reader in readers.values():
            del reader["missed_critical"]
    if record["profile"] in FINAL_PROFILES and (
        require_final or require_narrative or "final_review" in record
    ):
        final_review = record.get("final_review")
        final_gate, final_checks = "UNKNOWN", {}
        if (
            not isinstance(final_review, dict)
            or final_review.get("version") != FINAL_VERSION
            or not input_paths
            or input_paths[0] is None
            or final_review.get("source_sha256") != primary
            or not council_run
            or final_review.get("council_run_id") != council_run
        ):
            note("final_review", "retain the final review with the locked manuscript and council run")
        else:
            def read_checks(group, expected):
                rows = final_review.get(group)
                if not isinstance(rows, dict):
                    rows = {}
                if set(rows) != set(expected):
                    note(f"final_review.{group}", "record every expected check")
                decisions = {}
                for name in expected:
                    row = rows.get(name)
                    if (
                        not isinstance(row, dict)
                        or row.get("status") not in FINAL_STATUSES
                        or not text(row.get("locator"))
                        or row["locator"].strip().upper() in {"UNKNOWN", "N/A", "NE", "TBD"}
                        or row["locator"] not in council_reply
                        or not text(row.get("reason"))
                        or (row["status"] != "PASS" and not text(row.get("next_action")))
                    ):
                        note(f"final_review.{group}.{name}", "record a verdict, locator, reason and any required action")
                        decisions[name] = "UNKNOWN"
                    else:
                        decisions[name] = row["status"]
                return decisions

            final_checks = read_checks("checks", FINAL_CHECKS)
            if reader_gate == "FAIL":
                final_checks["comprehension"] = "FAIL"
            elif reader_gate != "PASS" and final_checks["comprehension"] == "PASS":
                final_checks["comprehension"] = "UNKNOWN"
            balance = read_checks("claim_balance", CLAIM_CHECKS)
            result["claim_balance"] = balance
            statuses = [*final_checks.values(), *balance.values()]
            profile = final_review.get("narrative_profile")
            if profile not in (None, MK_NARRATIVE) or (require_narrative and profile != require_narrative):
                note("final_review.narrative_profile", "record the required MK economics profile")
            if profile == MK_NARRATIVE:
                narrative = read_checks("narrative_checks", NARRATIVE_CHECKS)
                result["narrative_checks"] = narrative
                statuses.extend(narrative.values())
                ledger = parse(inspect(final_review.get("boundaries_ledger"), "boundaries ledger"), "boundaries ledger")
                claims = ledger.get("claims")
                if (
                    ledger.get("source_sha256") != primary
                    or not isinstance(claims, list)
                    or not claims
                    or any(
                        not isinstance(row, dict)
                        or row.get("status") not in ("VERIFIED", "CONDITIONAL", "UNSUPPORTED")
                        or not all(text(row.get(field)) for field in ("claim", "locator", "boundary"))
                        for row in claims
                    )
                ):
                    note("boundaries ledger", "record supported claims and limits for the locked manuscript")
            final_gate = (
                "FAIL" if "FAIL" in statuses
                else "PASS" if not issues and all(status == "PASS" for status in statuses)
                else "UNKNOWN"
            )
        result.update(final_gate=final_gate, final_checks=final_checks)
    result["workflow"] = "INCOMPLETE" if issues else "COMPLETE"
    return result


def quality_plan(deliverables, version, scope, sources=(), missing_sources=(), creator_run="", mode="PROVISIONAL"):
    record = {
        "protocol": QUALITY_PROTOCOL,
        "framework_version": FRAMEWORK_VERSION,
        "deliverable": {"version": version, "files": [descriptor(path) for path in deliverables]},
        "scope": scope,
        "sources": [descriptor(path) for path in sources],
        "missing_sources": list(missing_sources),
        "creator_run": creator_run,
        "mode": mode,
        "runs": {slot: {"role": f"research_quality_{slot}", "run_id": "", "reply": {}} for slot in QUALITY_SLOTS},
        "lead_first": {},
        "lead_handoff": {},
        "report": {},
    }
    assign_identities(record, record["runs"].values())
    quality_inputs(record, Path.cwd())
    return record


def quality_reported(value):
    return isinstance(value, str) and bool(value.strip())


def quality_file(item, folder):
    if not isinstance(item, dict) or not quality_reported(item.get("path")):
        raise ValueError("record the retained file path and SHA-256")
    path = (folder / item["path"]).resolve(strict=True)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"missing or empty file {item['path']}")
    if digest(path) != item.get("sha256"):
        raise ValueError(f"file differs from recorded SHA-256: {item['path']}")
    return path, item["sha256"]


def quality_inputs(record, folder):
    if not isinstance(record, dict) or record.get("protocol") != QUALITY_PROTOCOL:
        raise ValueError("Unknown result-quality review protocol.")
    deliverable = record.get("deliverable")
    sources = record.get("sources")
    missing = record.get("missing_sources")
    if (
        not isinstance(deliverable, dict) or not quality_reported(deliverable.get("version"))
        or not isinstance(deliverable.get("files"), list) or not deliverable["files"]
        or not quality_reported(record.get("scope")) or record.get("mode") not in QUALITY_MODES
        or not isinstance(record.get("creator_run"), str)
        or not isinstance(sources, list) or not isinstance(missing, list) or not all(map(quality_reported, missing))
    ):
        raise ValueError("Record the deliverable version and files, scope, mode and supporting source inventory.")
    files = [quality_file(item, folder) for item in deliverable["files"] + sources]
    if len({path for path, _ in files}) != len(files):
        raise ValueError("Register each deliverable or supporting file once.")
    return files


def quality_lead_binding(record):
    deliverable = record["deliverable"]
    return {"version": deliverable["version"], "sha256": [item["sha256"] for item in deliverable["files"]]}


def quality_review_handoff(runs):
    return {
        slot: {"run_id": runs[slot]["run_id"], "sha256": runs[slot]["reply"]["sha256"]}
        for slot in QUALITY_SLOTS[:-1]
    }


def quality_validate(record, folder):
    inputs = quality_inputs(record, folder)
    paths = {path for path, _ in inputs}
    hashes = {sha for _, sha in inputs}
    errors = []
    pending = []
    runs = record.get("runs")
    if not isinstance(runs, dict) or set(runs) != set(QUALITY_SLOTS):
        raise ValueError("Keep the six result-quality role assignments.")

    def retain(item, label, *, verbatim_report=None):
        try:
            retained = quality_file(item, folder)
            path, sha = retained
            if retained == verbatim_report:
                return retained
            if path in paths or sha in hashes:
                raise ValueError("separate original content required")
            paths.add(path)
            hashes.add(sha)
            return retained
        except (OSError, RuntimeError, ValueError) as exc:
            errors.append(f"{label}: {exc}")
            return None

    replies = {}
    creator = record["creator_run"].strip()
    seen = set()
    for slot in QUALITY_SLOTS:
        row = runs[slot]
        if not isinstance(row, dict) or row.get("role") != f"research_quality_{slot}":
            raise ValueError(f"Incorrect result-quality assignment for {slot}.")
        identity = row.get("run_id")
        if not quality_reported(identity) or not row.get("reply"):
            pending.append(f"{slot}: retain the actual run identity and original reply.")
            continue
        identity = identity.strip()
        if record["mode"] == "INDEPENDENT" and identity in seen:
            errors.append(f"{slot}: independent assignments require distinct actual runs.")
        seen.add(identity)
        replies[slot] = retain(row["reply"], slot)

    lead = runs["lead"].get("run_id")
    lead = lead.strip() if quality_reported(lead) else ""
    first = record.get("lead_first")
    isolated = False
    first_run = ""
    if first:
        if not isinstance(first, dict) or not quality_reported(first.get("run_id")):
            raise ValueError("Record the lead first-reading identity.")
        first_run = first["run_id"].strip()
        first_reply = retain(first.get("reply"), "lead first reading")
        if first.get("deliverable") != quality_lead_binding(record) or not quality_reported(first.get("sealed_at")):
            errors.append("Lead first reading differs from the sealed deliverable version.")
        if lead and lead != first_run:
            errors.append("Use the same lead run for the first reading and final reply.")
        isolated = first_reply is not None and first.get("deliverable_only") is True
    if creator and creator in (first_run, lead):
        errors.append("The deliverable creator and review lead need distinct runs.")

    handoff = record.get("lead_handoff")
    if handoff and (
        not all(replies.get(slot) for slot in QUALITY_SLOTS[:-1]) or handoff != quality_review_handoff(runs)
    ):
        errors.append("Lead handoff differs from the five retained specialist replies.")
    if record.get("report"):
        retain(record["report"], "report", verbatim_report=replies.get("lead"))
    else:
        pending.append("Retain the delivered report.")

    mode = record["mode"]
    if mode == "INDEPENDENT":
        if not isolated:
            pending.append("Lead isolation requires a sealed deliverable-only first reading.")
        if not handoff:
            pending.append("Confirm that the same lead received the five original specialist readings before the final reply.")
    status = "FINAL" if mode == "INDEPENDENT" else mode
    if errors:
        status = "INVALID"
    elif pending:
        status = "PARTIAL"
    result = {
        "status": status, "declared_mode": mode, "version": record["deliverable"]["version"],
        "scope": record["scope"], "unavailable_sources": record["missing_sources"], "issues": errors + pending,
    }
    if "framework_version" in record:
        result["framework_version"] = record["framework_version"]
    return result


def quality_seal(record, folder, lead_run, first_read, deliverable_only):
    quality_inputs(record, folder)
    if not quality_reported(lead_run) or record["creator_run"].strip() == lead_run.strip():
        raise ValueError("Use the actual lead run, distinct from the recorded creator.")
    seal = {"run_id": lead_run, "reply": descriptor(first_read), "deliverable_only": deliverable_only,
            "deliverable": quality_lead_binding(record)}
    existing = record.get("lead_first")
    if existing:
        if any(existing.get(key) != value for key, value in seal.items()):
            raise ValueError("Keep the original sealed lead reading.")
        return
    if record["runs"]["lead"].get("reply"):
        raise ValueError("Seal the first reading before recording the lead's final reply.")
    record["lead_first"] = {**seal, "sealed_at": datetime.now(timezone.utc).isoformat()}


def quality_finish(record, folder, replies, lead_saw_findings, report):
    quality_inputs(record, folder)
    runs = record["runs"]
    previous_final = bool(runs["lead"].get("reply"))
    for slot, identity, path in replies:
        if slot not in QUALITY_SLOTS or not quality_reported(identity):
            raise ValueError(f"Use a planned role slot and an actual run identity: {slot}")
        row = runs[slot]
        item = descriptor(Path(path))
        if row.get("reply") and (row["reply"] != item or row.get("run_id") != identity):
            raise ValueError(f"Keep the original retained {slot} reply and run identity.")
        row.update(run_id=identity, reply=item)
    if lead_saw_findings:
        if not all(runs[slot].get("reply") for slot in QUALITY_SLOTS[:-1]):
            raise ValueError("Retain the five original specialist replies before recording their handoff.")
        handoff = quality_review_handoff(runs)
        existing_handoff = record.get("lead_handoff")
        if existing_handoff and existing_handoff != handoff:
            raise ValueError("Keep the original five replies recorded in the lead handoff.")
        if previous_final and not existing_handoff:
            raise ValueError("Record the handoff before or with the lead's final reply.")
        record["lead_handoff"] = handoff
    if report:
        item = descriptor(report)
        if record.get("report") and record["report"] != item:
            raise ValueError("Keep the original retained report.")
        record["report"] = item


def update_quality_record(args):
    path = args.record.resolve(strict=True)
    lock = path.with_name(f".{path.name}.lock")
    lock.touch(exist_ok=False)
    temporary = None
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
        if args.action == "quality-seal":
            quality_seal(record, path.parent, args.lead_run, args.first_read, args.deliverable_only)
        else:
            quality_finish(record, path.parent, args.reply, args.lead_saw_findings, args.report)
        result = quality_validate(record, path.parent)
        if result["status"] == "INVALID":
            raise ValueError("\n".join(result["issues"]))
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(record, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        temporary.replace(path)
        return result
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    prepare = sub.add_parser("plan", help="print the assignments and empty run records")
    prepare.add_argument("profile", choices=PROFILES)
    prepare.add_argument("--readers", type=int)
    prepare.add_argument(
        "--source",
        action="append",
        default=[],
        type=Path,
        help="locked local input; primary manuscript first",
    )
    prepare.add_argument("--questions", type=Path)
    propositions = prepare.add_mutually_exclusive_group()
    propositions.add_argument("--confirmed-cp", type=Path, metavar="FILE", help="standalone author-approved core proposition")
    propositions.add_argument("--candidate-cp", type=Path, metavar="FILE", help="unapproved proposition for context after first reading")
    prepare.add_argument("--cp-approval", metavar="REF", help="where the author confirmed the exact proposition")
    prepare.add_argument("--coordinator-run", default="", metavar="ID", help="actual host coordinator run")
    prepare.add_argument("--key", type=Path)
    prepare.add_argument("--out", type=Path)
    prepare.add_argument("--legacy", action="store_true", help="use the historical text-acceptance protocol")
    prepare.add_argument("--interpretation-only", action="store_true", default=None,
                         help="retain qualitative specialist findings (the default for current plans)")
    prepare.add_argument("--narrative-profile", choices=(MK_NARRATIVE,))
    check = sub.add_parser("check", help="verify retained Agent replies and input hashes")
    check.add_argument("record", type=Path)
    check.add_argument("--inputs-only", action="store_true", help="verify inputs before dispatch")
    check.add_argument("--require-final", action="store_true", help="verify FR-V1.0 for a pinned historical review")
    check.add_argument("--require-narrative", choices=(MK_NARRATIVE,), help="require the MK economics narrative checks")
    quality = sub.add_parser("quality-plan", help="lock the result deliverable and plan the six quality roles")
    quality.add_argument("--deliverable", action="append", type=Path, required=True)
    quality.add_argument("--version", required=True)
    quality.add_argument("--scope", required=True)
    quality.add_argument("--source", type=Path, action="append", default=[])
    quality.add_argument("--missing-source", action="append", default=[], metavar="LABEL")
    quality.add_argument("--creator-run", default="", metavar="ID")
    quality.add_argument("--mode", choices=QUALITY_MODES, default="PROVISIONAL")
    quality.add_argument("--out", type=Path)
    seal = sub.add_parser("quality-seal", help="retain the original lead reading before the findings handoff")
    seal.add_argument("record", type=Path)
    seal.add_argument("--lead-run", required=True, metavar="ID")
    seal.add_argument("--first-read", type=Path, required=True)
    seal.add_argument("--deliverable-only", action="store_true", help="attest to a fresh lead with only the locked deliverable")
    finish = sub.add_parser("quality-finish", help="retain actual role replies, the host's handoff record and the report")
    finish.add_argument("record", type=Path)
    finish.add_argument("--reply", action="append", nargs=3, default=[], metavar=("SLOT", "RUN_ID", "FILE"))
    finish.add_argument("--lead-saw-findings", action="store_true", help="attest that the lead received the five specialist replies")
    finish.add_argument("--report", type=Path)
    quality_check = sub.add_parser("quality-check", help="verify retained result-quality inputs and replies")
    quality_check.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "plan":
            result = plan(args.profile, args.readers, args.narrative_profile, legacy=args.legacy,
                          confirmed_cp=args.confirmed_cp, cp_approval=args.cp_approval,
                          interpretation_only=args.interpretation_only, candidate_cp=args.candidate_cp)
            result["sources"] = [descriptor(p) for p in args.source]
            result["coordinator_run"] = args.coordinator_run
            if "final_review" in result and result["sources"]:
                result["final_review"]["source_sha256"] = result["sources"][0]["sha256"]
            for name in ("questions", "key"):
                path = getattr(args, name)
                if path:
                    result[name] = descriptor(path)
        elif args.action == "quality-plan":
            result = quality_plan(args.deliverable, args.version, args.scope, args.source, args.missing_source,
                                  args.creator_run, args.mode)
        elif args.action in ("quality-seal", "quality-finish"):
            result = update_quality_record(args)
        elif args.action == "quality-check":
            record = json.loads(args.record.read_text(encoding="utf-8-sig"))
            result = quality_validate(record, args.record.resolve().parent)
        else:
            record = json.loads(args.record.read_text(encoding="utf-8-sig"))
            result = validate(record, args.record.resolve().parent, args.require_final, args.require_narrative,
                              inputs_only=args.inputs_only)
        if args.action == "quality-check" and result["status"] not in ("INVALID", "PARTIAL"):
            opportunities.handoff(args.record, record["deliverable"]["files"][0]["sha256"],
                                  record["scope"], result["status"])
        if (args.action == "check" and not args.inputs_only and result["workflow"] == "COMPLETE"
                and record.get("evaluation_policy") == EVALUATION_POLICY and record.get("sources")):
            opportunities.handoff(args.record, record["sources"][0]["sha256"], record["profile"], result["workflow"])
        if args.action in ("plan", "quality-plan") and args.out:
            with args.out.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
        print(json.dumps(result, indent=2, ensure_ascii=True))
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    if args.action == "quality-check":
        return int(result["status"] in ("PARTIAL", "INVALID"))
    if args.action.startswith("quality-"):
        return 0
    if args.action == "check" and args.inputs_only:
        return int(result["dispatch"] != "READY")
    return 0 if args.action == "plan" or result["workflow"] == "COMPLETE" else 1


if __name__ == "__main__":
    sys.exit(main())
