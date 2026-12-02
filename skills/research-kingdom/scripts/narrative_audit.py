"""Verify the unweighted W-V1.0 findings for a locked full-manuscript review."""

from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re

from statement_audit import iso_date, recorded


RULES = json.loads((Path(__file__).resolve().parents[1] / "rubric.json").read_text(encoding="utf-8"))
VERSION = RULES["narrative_version"]
GATES = tuple(RULES["narrative_gate"]["required_gates"])
STATUSES = tuple(RULES["narrative_gate"]["statuses"])
LEDGER_FIELDS = (
    "ledger_id", "branch_ids", "cp_ids", "role", "importance", "importance_basis", "source_ids",
    "source_location", "evidence_type", "verification", "depth", "exact_result", "conditions",
    "upper_bound", "minimum_informative_claim", "economic_mechanism", "mechanism_status",
    "decision_implication", "local_qualifier", "limitation_home", "required_locations",
)
GATE_FIELDS = (
    "gate_id", "unit_id", "ledger_ids", "required_location", "actual_sentence_ids", "status",
    "basis", "issue_id", "reviewer", "date", "lower_bound", "upper_bound",
    "evidence_sentence_ids", "mechanism_sentence_ids", "implication_sentence_ids",
)
LEDGER_ROLES = (
    "FACT", "THEORY", "MECHANISM", "COUNTEREVIDENCE", "BOUNDARY", "IMPLICATION", "DEFINITION", "METHOD",
)
ISSUE_FIELDS = ("issue_id", "dimension", "code", "severity", "status", "verification", "reviewer", "date")
CLOSED = "CLOSED"


def digest(value):
    return value.lower() if isinstance(value, str) and re.fullmatch("[a-fA-F0-9]{64}", value) else None


def ids(value):
    return {item.strip() for item in re.split(r"[|;]", value) if item.strip()}


def decision(statuses):
    return "FAIL" if "FAIL" in statuses else "UNKNOWN" if "UNKNOWN" in statuses else "PASS"


def read_table(folder, name, fields, pending, *, expected_digest=None):
    path = folder / f"{name}.csv"
    try:
        data = path.read_bytes()
        if expected_digest is not None and hashlib.sha256(data).hexdigest() != expected_digest:
            pending.append(f"{path.name}: contents differ from the locked SHA-256.")
            return []
        source = io.StringIO(data.decode("utf-8-sig"), newline="")
        reader = csv.DictReader(source, strict=True)
        header = reader.fieldnames or []
        if not set(fields) <= set(header) or len(header) != len(set(header)):
            pending.append(f"{path.name}: missing or duplicate column names.")
            return []
        rows = []
        for row in reader:
            if None in row or None in row.values():
                pending.append(f"{path.name}:{reader.line_num}: wrong number of columns.")
                continue
            stripped = {field: value.strip() for field, value in row.items()}
            if any(stripped.values()):
                rows.append(stripped)
        return rows
    except (OSError, UnicodeError, csv.Error):
        pending.append(f"{path.name}: missing or unreadable.")
        return []


def read_ids(folder, name, field, pending):
    rows = read_table(folder, name, (field,), pending)
    values = [row[field] for row in rows]
    if any(not recorded(value) for value in values) or len(values) != len(set(values)):
        pending.append(f"{name}.csv: missing or duplicate {field}.")
    return set(values)


def read_ledger(folder, narrative, ledger_hash, pending):
    rows = (
        read_table(folder, "claims_boundaries_ledger", LEDGER_FIELDS, pending, expected_digest=ledger_hash)
        if ledger_hash else []
    )
    if not rows or type(narrative.get("ledger_rows")) is not int or narrative["ledger_rows"] != len(rows):
        pending.append("The locked ledger needs a non-empty, matching inventory count.")

    branches = read_ids(folder, "cp_map", "branch_id", pending)
    sources = read_ids(folder, "evidence", "evidence_id", pending)
    sources.update(read_ids(folder, "claims", "claim_id", pending))
    core_ids = {f"CP{i:02}" for i in range(1, 7)}
    counts = Counter(row["ledger_id"] for row in rows)
    ledger, required = {}, {}
    for row in rows:
        claim = row["ledger_id"]
        if not recorded(claim) or counts[claim] != 1:
            pending.append(f"Claims ledger has a missing or duplicate ID: {claim!r}.")
            continue
        ledger[claim] = row
        mapped = ids(row["required_locations"])
        classification = row["importance"]
        if classification == "REQUIRED":
            required[claim] = mapped
        if classification not in ("REQUIRED", "OPTIONAL") or row["role"] not in LEDGER_ROLES:
            pending.append(f"{claim}: classify importance and claim role.")
            continue
        if classification == "OPTIONAL":
            continue
        if not all(recorded(row[field]) for field in (
            "importance_basis", "source_location", "exact_result", "conditions", "upper_bound",
            "minimum_informative_claim",
        )):
            pending.append(f"{claim}: complete the evidence basis, result, limits and minimum claim.")
        if not (
            ids(row["branch_ids"]) and ids(row["branch_ids"]) <= branches
            and ids(row["cp_ids"]) and ids(row["cp_ids"]) <= core_ids
            and ids(row["source_ids"]) and ids(row["source_ids"]) <= sources
        ):
            pending.append(f"{claim}: resolve the proposition, branch and source references.")
        if (
            not mapped or any(not recorded(location) for location in mapped)
            or row["verification"] not in ("VERIFIED", "PARTIAL", "REFUTED")
            or row["evidence_type"] not in ("T", "D", "A", "I")
            or row["depth"] not in ("R1", "R2", "R3")
        ):
            pending.append(f"{claim}: record justified placement and verify the required evidence.")
        if row["role"] == "MECHANISM" and not (
            recorded(row["economic_mechanism"]) and recorded(row["mechanism_status"])
        ):
            pending.append(f"{claim}: state the mechanism and its evidentiary status.")
        if row["role"] == "IMPLICATION" and not recorded(row["decision_implication"]):
            pending.append(f"{claim}: state the verified or conditional decision implication.")
    if not required:
        pending.append("Identify the necessary claims, conditions, or counterevidence in the locked ledger.")
    return ledger, required


def verify_identity(folder, meta, narrative, pending):
    manuscript = digest(meta.get("sha256"))
    audited = digest(narrative.get("ledger_manuscript_sha256"))
    ledger_hash = digest(narrative.get("ledger_sha256"))
    mode = narrative.get("mode")
    if narrative.get("version") != VERSION or not manuscript or digest(narrative.get("manuscript_sha256")) != manuscript:
        pending.append("Bind the W version and reviewed records to the current manuscript SHA-256.")
    label = meta.get("manuscript_path")
    try:
        if not recorded(label):
            raise OSError("missing manuscript path")
        source_hash = hashlib.sha256()
        with (folder / label).open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                source_hash.update(block)
        if source_hash.hexdigest() != manuscript:
            pending.append("The manuscript file differs from the locked SHA-256.")
    except (OSError, ValueError):
        pending.append("Retain the readable manuscript identified by manuscript_path.")
    if not ledger_hash or not audited or not recorded(narrative.get("ledger_version")):
        pending.append("Record the frozen ledger version, SHA-256 and audited manuscript SHA-256.")
    runs = [narrative.get("auditor_run"), narrative.get("gatekeeper_run")]
    if mode == "REVIEW_ONLY":
        if manuscript != audited:
            pending.append("A review-only ledger must be locked to the current manuscript.")
    elif mode == "REVISION":
        runs.append(narrative.get("writer_run"))
        if not ledger_hash or digest(narrative.get("ledger_approved_sha256")) != ledger_hash:
            pending.append("The revision needs an approval reference for the exact frozen ledger SHA-256.")
        mapping_hash = digest(narrative.get("revisions_sha256"))
        if mapping_hash:
            revisions = read_table(
                folder, "revisions", ("revision_id", "old_ids", "new_ids", "reason"),
                pending, expected_digest=mapping_hash,
            )
            if not revisions or not all(
                recorded(row["revision_id"]) and recorded(row["reason"])
                and (ids(row["old_ids"]) or ids(row["new_ids"])) for row in revisions
            ):
                pending.append("Record the old and new units and reason for each revision.")
        else:
            pending.append("Bind the authorized revision to the retained revisions.csv SHA-256.")
    else:
        pending.append("Record whether this is REVIEW_ONLY or an authorized REVISION.")
    reader_runs = [meta.get("reader_run_id")]
    panel = meta.get("reader_panel")
    if isinstance(panel, list):
        reader_runs.extend(member.get("run_id") for member in panel if isinstance(member, dict))
    if (
        not all(recorded(run) for run in runs)
        or len({run.strip() for run in runs}) != len(runs)
        or {run.strip() for run in runs if recorded(run)}.intersection(
            reader.strip() for reader in reader_runs if recorded(reader)
        )
        or narrative.get("gatekeeper_independent") != "PASS"
        or iso_date(narrative.get("auditor_date")) is None
    ):
        pending.append("Record distinct role runs, the audit date, and an independent gatekeeper.")
    return ledger_hash


def audit_narrative(folder, meta):
    """Return recorded W decisions. The caller evaluates L/Q and the full readiness result."""
    folder = Path(folder)
    pending, failures = [], []
    narrative = meta.get("narrative")
    if not isinstance(narrative, dict):
        narrative = {}
    ledger_hash = verify_identity(folder, meta, narrative, pending)
    identity_verified = not pending
    if (
        meta.get("review_scope") != "full_document"
        or meta.get("inventory_verified") != "PASS"
        or meta.get("full_scope_verified") != "PASS"
    ):
        pending.append("Confirm the whole-manuscript scope and inventory.")
    ledger_problems = len(pending)
    ledger, required = read_ledger(folder, narrative, ledger_hash, pending)
    ledger_complete = len(pending) == ledger_problems
    sentence_ids = read_ids(folder, "sentences", "sentence_id", pending)
    issue_rows = read_table(folder, "issues", ISSUE_FIELDS, pending)
    issues = {row["issue_id"]: row for row in issue_rows}
    if len(issues) != len(issue_rows) or any(not recorded(issue_id) for issue_id in issues):
        pending.append("issues.csv: missing or duplicate issue IDs.")
    rows = read_table(folder, "narrative_gates", GATE_FIELDS, pending)
    seen_units = Counter((row["gate_id"], row["unit_id"]) for row in rows)
    gate_outcomes, coverage = defaultdict(list), defaultdict(list)
    for row in rows:
        gate, unit = row["gate_id"], row["unit_id"]
        if gate not in GATES or not recorded(unit) or seen_units[(gate, unit)] != 1:
            pending.append(f"Narrative gate or unit is invalid or duplicated: {gate}/{unit}.")
            continue
        outcome, location = row["status"], row["required_location"]
        claims = ids(row["ledger_ids"])
        passages = ids(row["actual_sentence_ids"])
        incident = issues.get(row["issue_id"])
        complete = (
            identity_verified and recorded(location) and recorded(row["basis"])
            and recorded(row["reviewer"]) and iso_date(row["date"]) is not None
            and claims <= ledger.keys() and passages <= sentence_ids and outcome in STATUSES
        )
        if gate in ("W03", "W06") and not claims:
            complete = False
        if gate == "W03" and outcome == "PASS":
            arc = [ids(row[f"{step}_sentence_ids"]) for step in ("evidence", "mechanism", "implication")]
            if not all(step and step <= passages for step in arc):
                complete = False
        if gate == "W06":
            bounds = (row["lower_bound"], row["upper_bound"])
            if (
                any(bound not in STATUSES for bound in bounds) or outcome != decision(bounds)
                or any(location not in required.get(claim, set()) for claim in claims)
            ):
                complete = False
        if outcome == "PASS" and not passages:
            complete = False
        if outcome == "FAIL":
            if not incident or incident["status"] not in ("OPEN", "IN_PROGRESS", "RECHECK"):
                complete = False
            elif not passages and (
                incident.get("expected_location") != location
                or (gate == "W06" and incident.get("ledger_id") not in claims)
            ):
                complete = False
        if not complete or outcome == "UNKNOWN":
            pending.append(f"{gate}/{unit}: complete the version-bound evidence, reviewer and judgment.")
            outcome = "UNKNOWN"
        elif outcome == "FAIL":
            failures.append(f"{gate}/{unit}: {row['issue_id']} at {location}.")
        gate_outcomes[gate].append(outcome)
        if gate == "W06":
            for claim in sorted(claims):
                if location in required.get(claim, set()):
                    coverage[(claim, location)].append(outcome)

    if identity_verified:
        for issue_id, issue in issues.items():
            related = ids(issue.get("related_gates", ""))
            if issue["dimension"] != "W" and issue["code"] not in GATES and not related.intersection(GATES):
                continue
            verified = recorded(issue["verification"]) and recorded(issue["reviewer"]) and iso_date(issue["date"])
            if issue["severity"] in ("P0", "P1") and not (issue["status"] == CLOSED and verified):
                if verified and issue["status"] in ("OPEN", "IN_PROGRESS", "RECHECK"):
                    failures.append(f"{issue_id}: verified unresolved W issue.")
                else:
                    pending.append(f"{issue_id}: verify the status of the serious W issue.")

    placement_outcomes = {}
    for claim, locations in required.items():
        for location in sorted(locations):
            matches = coverage[(claim, location)]
            if len(matches) != 1:
                pending.append(f"{claim}/{location}: need one review of both expression bounds.")
                matches = [*matches, "UNKNOWN"]
            placement_outcomes[(claim, location)] = decision(matches)
    for gate in GATES:
        if not gate_outcomes[gate]:
            pending.append(f"{gate}: no assessment record.")
    checks = {gate: decision(outcomes or ["UNKNOWN"]) for gate, outcomes in gate_outcomes.items()}
    if placement_outcomes and ledger_complete:
        checks["W06"] = decision([checks["W06"], *placement_outcomes.values()])
    else:
        checks["W06"] = decision([checks["W06"], "UNKNOWN"])

    return {
        "version": VERSION,
        "gate": decision([*checks.values(), *(["FAIL"] if failures else []), *(["UNKNOWN"] if pending else [])]),
        "checks": checks,
        "pending": pending,
        "known_failures": failures,
        "coverage": {
            "required_claims": len(required),
            "required_locations": len(placement_outcomes),
            "reviewed_locations": sum(status in ("PASS", "FAIL") for status in placement_outcomes.values()),
            "passed_locations": sum(status == "PASS" for status in placement_outcomes.values()),
        },
    }
