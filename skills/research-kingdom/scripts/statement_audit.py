#!/usr/bin/env python3
"""Check the non-scoring V2.4 statement validity gate against review ledgers."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys


TEST_FIELDS = {f"Q-T{i}": f"q_t{i}" for i in range(1, 7)}
Q_COLUMNS = {*TEST_FIELDS.values(), "q_basis"}
Q_CODES = tuple(f"Q{i:02}" for i in range(1, 9))
STATUSES = ("PASS", "FAIL", "UNKNOWN")
INVENTORIES = {
    "chapters": ("chapter_id", "source"),
    "paragraphs": ("paragraph_id", "chapter_id"),
    "sentences": ("sentence_id", "paragraph_id", "chapter_id", "source", "order", "location",
                  "original_text", "has_claims"),
    "links": ("edge_id", "from_id", "to_id", "chapter_id", "kind", "relation"),
    "claims": ("claim_id", "sentence_id", "chapter_id", "claim"),
}
ISSUE_FIELDS = ("issue_id", "unit_id", "dimension", "code", "severity", "original", "problem",
                "status", "verification", "reviewer", "date")
REVISION_FIELDS = ("revision_id", "old_ids", "new_ids", "action", "old_text", "new_text", "fidelity_status",
                   "affected_ids", "recheck_status", "reviewer", "date")
PLACEHOLDERS = {
    "", "pass", "fail", "unknown", "ne", "n/a", "na", "none", "tbd", "todo", "yes", "no", "ok",
    "checked", "verified", "same", "ditto", "not applicable", "不適用", "无", "無", "同上", "通過",
    "已查", "已查核", "已核實", "待查", "未查", "合格",
}


def recorded(text):
    return (isinstance(text, str) and any(character.isalnum() for character in text)
            and text.strip().casefold() not in PLACEHOLDERS)


def references(text):
    return {reference.strip() for reference in text.split(";") if reference.strip()}


def iso_date(value):
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def is_q_issue(row):
    return row["dimension"].upper() == "Q" or bool(re.fullmatch(r"Q\d+", row["code"], re.I))


def read_rows(folder, name, fields, errors, pending):
    path = folder / f"{name}.csv"
    if not path.is_file():
        pending.append(f"Missing {path.name} for statement validity.")
        return {}
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        try:
            header = reader.fieldnames or []
            missing = set(fields) - set(header)
            if missing or len(header) != len(set(header)):
                detail = f" Missing columns: {', '.join(sorted(missing))}." if missing else ""
                errors.append(f"{path.name}: invalid statement validity header.{detail}")
                return rows
            if name == "sentences" and Q_COLUMNS - set(header):
                pending.append(f"{path.name}: missing Q columns {', '.join(sorted(Q_COLUMNS - set(header)))}.")
            for row in reader:
                if None in row or None in row.values():
                    errors.append(f"{path.name}:{reader.line_num}: wrong number of columns.")
                    continue
                row = {field: value.strip() for field, value in row.items()}
                if not any(row.values()):
                    continue
                uid = row[fields[0]]
                if not uid or uid in rows:
                    errors.append(f"{path.name}:{reader.line_num}: missing or duplicate ID {uid!r}.")
                    continue
                rows[uid] = row
        except csv.Error as error:
            errors.append(f"{path.name}: {error}.")
    return rows


def verify_inventory(folder, meta, tables, errors, pending):
    chapters, paragraphs, sentences, links, claims = (tables[name] for name in INVENTORIES)
    for field in ("inventory_verified", "full_scope_verified"):
        if meta.get(field) != "PASS":
            pending.append(f"review.json: {field} needs a verified PASS for full Q coverage.")
    if meta.get("review_scope") != "full_document":
        pending.append("review.json: statement validity needs full_document scope for PASS.")
    digest = meta.get("sha256")
    if not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest):
        pending.append("review.json: a valid SHA-256 for the inspected manuscript is required.")
    for field in ("review_id", "work_id", "version", "reviewer"):
        value = meta.get(field)
        if not isinstance(value, str) or not value.strip() or value.strip() in {"NE", "UNKNOWN"}:
            pending.append(f"review.json: missing {field} for statement validity.")
    if not iso_date(meta.get("date")):
        pending.append("review.json: statement validity requires an ISO review date.")
    counts = meta.get("inventory_counts")
    for name, rows in tables.items():
        count = counts.get(name) if isinstance(counts, dict) else None
        if count is None:
            pending.append(f"{name}: missing independently confirmed inventory count for Q.")
        elif type(count) is not int or count != len(rows):
            errors.append(f"{name}: Q inventory count {count!r} differs from {len(rows)} rows.")
    if not sentences:
        pending.append("No sentences are registered for statement validity.")

    by_source = defaultdict(list)
    for sid, row in sentences.items():
        source, chapter, paragraph = (row[key] for key in ("source", "chapter_id", "paragraph_id"))
        if not all(recorded(row[key]) for key in ("source", "location", "original_text")):
            pending.append(f"{sid}: Q needs the source, location and original text of the current sentence.")
        if chapter not in chapters or chapters[chapter]["source"] != source:
            errors.append(f"{sid}: invalid chapter or source for Q coverage.")
        if paragraph not in paragraphs or paragraphs[paragraph]["chapter_id"] != chapter:
            errors.append(f"{sid}: invalid paragraph or chapter for Q coverage.")
        if re.fullmatch(r"[1-9][0-9]*", row["order"]):
            by_source[source].append((int(row["order"]), sid))
        else:
            errors.append(f"{sid}: sentence order must be a positive integer.")
    for table, field in ((chapters, "chapter_id"), (paragraphs, "paragraph_id")):
        used = {row[field] for row in sentences.values()}
        for uid in sorted(table.keys() - used):
            pending.append(f"{uid}: no registered sentences for Q coverage.")

    claim_count = Counter()
    for cid, row in claims.items():
        sid = row["sentence_id"]
        if sid not in sentences or sentences[sid]["chapter_id"] != row["chapter_id"]:
            errors.append(f"{cid}: invalid source sentence or chapter for Q coverage.")
        if not recorded(row["claim"]):
            pending.append(f"{cid}: missing claim text for Q coverage.")
        claim_count[sid] += 1
    for sid, row in sentences.items():
        if row["has_claims"] not in ("YES", "NO") or row["has_claims"] == "YES" and not claim_count[sid]:
            pending.append(f"{sid}: incomplete claim inventory for Q coverage.")
        elif row["has_claims"] == "NO" and claim_count[sid]:
            errors.append(f"{sid}: recorded claims contradict has_claims=NO.")

    adjacency, relations = set(), set()
    external_origins = {row["from_id"] for row in links.values() if row["kind"] == "dependency"}
    external_origins.difference_update(sentences, claims)
    evidence = read_rows(folder, "evidence", ("evidence_id",), errors, pending) if external_origins else {}
    for edge, row in links.items():
        origin, target, chapter, kind = (row[key] for key in ("from_id", "to_id", "chapter_id", "kind"))
        if origin == target or target not in sentences or sentences[target]["chapter_id"] != chapter:
            errors.append(f"{edge}: invalid link for Q coverage.")
        relation = (origin, target, row["relation"])
        if relation in relations or not re.fullmatch(r"R(0[1-9]|1[0-2])", row["relation"]):
            errors.append(f"{edge}: duplicate or invalid logical relation for Q coverage.")
        relations.add(relation)
        if kind == "dependency":
            if origin in external_origins and origin not in evidence:
                errors.append(f"{edge}: unregistered dependency origin for Q coverage.")
            continue
        if origin not in sentences or target not in sentences or (origin, target) in adjacency:
            errors.append(f"{edge}: invalid or repeated adjacency for Q coverage.")
            continue
        a, b = sentences[origin], sentences[target]
        expected = "section" if a["chapter_id"] != b["chapter_id"] else (
            "paragraph" if a["paragraph_id"] != b["paragraph_id"] else "sentence"
        )
        if kind != expected or a["source"] != b["source"]:
            errors.append(f"{edge}: incorrect adjacency level or source for Q coverage.")
        adjacency.add((origin, target))
    expected = set()
    for source, sequence in by_source.items():
        sequence.sort()
        if [number for number, _ in sequence] != list(range(1, len(sequence) + 1)):
            errors.append(f"{source}: sentence order must be consecutive and unique for Q coverage.")
        expected.update((a[1], b[1]) for a, b in zip(sequence, sequence[1:]))
    for origin, target in sorted(expected - adjacency):
        pending.append(f"Missing adjacency link {origin} → {target} for Q coverage.")
    if adjacency - expected:
        errors.append("An adjacency link joins non-adjacent sentences in the Q inventory.")


def check_tests(sentences, errors, pending, failures):
    tests = {}
    for sid, row in sentences.items():
        located = all(recorded(row[key]) for key in ("source", "location", "original_text"))
        basis = {}
        for item in row.get("q_basis", "").split("|"):
            if not item.strip():
                continue
            label, separator, reason = item.partition(":")
            label = label.strip()
            if not separator or label not in TEST_FIELDS or label in basis:
                errors.append(f"{sid}: invalid or duplicate Q test basis label {label!r}.")
                continue
            basis[label] = reason.strip()
        tests[sid] = {}
        for label, field in TEST_FIELDS.items():
            status = row.get(field) or "UNKNOWN"
            if status not in STATUSES:
                errors.append(f"{sid}/{label}: expected PASS, FAIL or UNKNOWN.")
                status = "UNKNOWN"
            if not located:
                tests[sid][label] = "UNKNOWN"
                continue
            if status != "UNKNOWN" and not recorded(basis.get(label)):
                pending.append(f"{sid}/{label}: missing substantive basis for {status}.")
                status = "UNKNOWN"
            elif status == "FAIL":
                failures.append(f"{sid}/{label}: failed statement validity test.")
            elif status == "UNKNOWN":
                pending.append(f"{sid}/{label}: assessment pending.")
            tests[sid][label] = status
    return tests


def verified_closure(issue, issue_units, units, revisions, digest):
    rev_ids, separator, evidence = issue["verification"].partition(":")
    hash_field, semicolon, finding = evidence.strip().partition(";")
    ids = references(rev_ids)
    closure_date = iso_date(issue["date"])
    if not (separator and semicolon and ids and ids <= revisions.keys() and recorded(finding)
            and isinstance(digest, str) and re.fullmatch(r"[A-Fa-f0-9]{64}", digest)
            and hash_field.strip().lower() == f"sha256={digest.lower()}"
            and recorded(issue["reviewer"]) and closure_date):
        return False
    covered = set()
    for uid in ids:
        revision = revisions[uid]
        old = references(revision["old_ids"])
        new = references(revision["new_ids"])
        affected = references(revision["affected_ids"])
        action = revision["action"]
        checked_date = iso_date(revision["date"])
        if (revision["fidelity_status"] != "PASS" or revision["recheck_status"] != "PASS"
                or not recorded(revision["reviewer"]) or not checked_date or checked_date > closure_date
                or not (new | affected) <= units):
            return False
        if action == "DELETE":
            if not old or new or not affected or old & units or not recorded(revision["old_text"]):
                return False
        elif (action not in {"KEEP", "CLARIFY", "SPLIT", "MERGE", "MOVE", "ADD"} or not new
              or not recorded(revision["new_text"]) or action != "ADD" and not recorded(revision["old_text"])):
            return False
        mapped = old | new | affected
        if not issue_units & mapped:
            return False
        covered.update(mapped)
    return issue_units <= covered


def check_issues(folder, issues, units, digest, errors, pending, failures):
    open_issues, closed_issues = [], []
    revisions = {}
    if any(row["code"] in Q_CODES and row["status"] == "CLOSED" for row in issues.values()):
        revisions = read_rows(folder, "revisions", REVISION_FIELDS, errors, pending)
    old_units = set().union(*(references(row["old_ids"]) for row in revisions.values()))
    for uid, row in issues.items():
        if not is_q_issue(row):
            continue
        code, status = row["code"], row["status"]
        if code not in Q_CODES:
            errors.append(f"{uid}: invalid statement validity issue code {code!r}. Use Q01–Q08.")
            continue
        issue_units = references(row["unit_id"])
        known_units = units | old_units if status == "CLOSED" else units
        if not issue_units or not issue_units <= known_units:
            pending.append(f"{uid}: Q issue must reference registered sentence, edge or claim IDs.")
            continue
        if not all(recorded(row[field]) for field in ("original", "problem")):
            pending.append(f"{uid}: missing original wording or explicit problem for Q issue.")
            continue
        if row["severity"] not in ("P0", "P1", "P2", "P3"):
            errors.append(f"{uid}: invalid Q issue severity.")
        if status == "CLOSED" and verified_closure(row, issue_units, units, revisions, digest):
            closed_issues.append(uid)
        elif status in ("OPEN", "IN_PROGRESS", "RECHECK", "CLOSED"):
            open_issues.append(uid)
            failures.append(f"{uid}/{code}: verified closure is absent.")
        else:
            pending.append(f"{uid}: Q defect status is unconfirmed.")
    return open_issues, closed_issues


def read_metadata(path):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path.name}: duplicate JSON key {key!r}")
            result[key] = value
        return result

    with path.open(encoding="utf-8-sig") as stream:
        meta = json.load(stream, object_pairs_hook=unique_object)
    if not isinstance(meta, dict):
        raise ValueError(f"{path.name} must be an object")
    return meta


def score_statement_validity(folder, meta=None):
    folder = Path(folder)
    if not folder.is_dir():
        raise ValueError("statement validity requires a review directory")
    errors, pending, failures = [], [], []
    metadata_path = folder / "review.json"
    if meta is None and metadata_path.is_file():
        meta = read_metadata(metadata_path)
    meta = meta or {}
    inventory_confirmed = False
    tests, issues, open_issues, closed_issues = {}, {}, [], []
    if meta.get("rubric_version") in ("V2.4", "V2.5"):
        if meta.get("language_rubric_version") not in ("L-V1.0", "L-V1.1"):
            errors.append("Expected language_rubric_version L-V1.0 or L-V1.1 for V2.4 statement validity.")
        tables = {name: read_rows(folder, name, fields, errors, pending) for name, fields in INVENTORIES.items()}
        inventory_pending = len(pending)
        verify_inventory(folder, meta, tables, errors, pending)
        unit_counts = Counter(uid for name in ("sentences", "links", "claims") for uid in tables[name])
        for uid, count in unit_counts.items():
            if count > 1:
                errors.append(f"{uid}: Q unit ID occurs in more than one inventory.")
        inventory_confirmed = not errors and all((folder / f"{name}.csv").is_file() for name in INVENTORIES)
        inventory_confirmed = inventory_confirmed and len(pending) == inventory_pending
        tests = check_tests(tables["sentences"], errors, pending, failures)
        issues = read_rows(folder, "issues", ISSUE_FIELDS, errors, pending)
        units = {uid for uid, count in unit_counts.items() if count == 1}
        open_issues, closed_issues = check_issues(folder, issues, units, meta.get("sha256"), errors, pending, failures)
    else:
        pending.append("Statement validity requires a V2.4 or V2.5 review record.")
    open_codes = Counter(issues[uid]["code"] for uid in open_issues)
    return {
        "gate": "FAIL" if failures else "UNKNOWN" if errors or pending or not inventory_confirmed else "PASS",
        "inventory_and_scope_confirmed": inventory_confirmed,
        "sentence_tests": tests,
        "sentence_coverage": {
            "registered": len(tests),
            "fully_assessed": sum("UNKNOWN" not in results.values() for results in tests.values()),
            "fully_passed": sum(all(status == "PASS" for status in results.values()) for results in tests.values()),
        },
        "open_issues": open_issues,
        "open_issue_counts_by_code": {code: open_codes[code] for code in Q_CODES},
        "verified_closed_issues": closed_issues,
        "structural_errors": errors,
        "pending": pending,
        "known_failures": failures,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = score_statement_validity(args.directory)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2))
    return 2 if result["structural_errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
