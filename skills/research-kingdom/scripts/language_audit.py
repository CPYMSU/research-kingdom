"""Check language ledgers and versioned text acceptance."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import re

from agent_review import EVALUATION_POLICIES, EVALUATION_POLICY, SIX_DIMENSION_EVALUATION_POLICY
from statement_audit import Q_COLUMNS, is_q_issue, score_statement_validity


TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "language-review"
WEIGHTS = {"L01": 15, "L02": 10, "L03": 25, "L04": 20, "L05": 10, "L06": 10, "L07": 10}
MINIMA = {key: 90 if key in ("L03", "L04") else 80 for key in WEIGHTS}
QUESTIONS = {f"Q{i}" for i in range(1, 7)}
REVIEW_STATUSES = ("PASS", "FAIL", "UNKNOWN")
UNSCORED = ("", "NE", "UNKNOWN")
INVENTORIES = ("chapters", "paragraphs", "sentences", "links", "claims")
LEDGER_IDS = {
    "chapters": "chapter_id", "paragraphs": "paragraph_id", "sentences": "sentence_id",
    "links": "edge_id", "claims": "claim_id", "cp_map": "branch_id", "evidence": "evidence_id",
    "issues": "issue_id", "reader_test": "question_id",
}


def rounded_score(value):
    if value is None:
        return None
    # Scores are nonnegative. Round for display only, keeping gate checks exact.
    scaled = value * 10 + Fraction(1, 2)
    return (scaled.numerator // scaled.denominator) / 10


def dimension(scores):
    count = len(scores)
    known = [score for score in scores if score is not None]
    mean = Fraction(25 * sum(known), len(known)) if known else None
    complete = mean if len(known) == count else None
    return {
        "applicable": count,
        "scored": len(known),
        "coverage": len(known) / count if count else None,
        "partial_mean": rounded_score(mean),
        "score": rounded_score(complete),
    }, complete


def read_rows(folder, name, errors, pending):
    path = folder / f"{name}.csv"
    if not path.is_file():
        pending.append(f"Missing {path.name}.")
        return {}
    with (TEMPLATES / path.name).open(encoding="utf-8-sig", newline="") as template:
        expected = set(next(csv.reader(template)))
    if name == "sentences":
        expected -= Q_COLUMNS
    if name == "issues":
        expected -= {"direction", "related_gates", "expected_location", "ledger_id"}
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        try:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames is None:
                errors.append(f"{path.name}: missing header.")
                return rows
            actual = set(reader.fieldnames)
            if len(actual) != len(reader.fieldnames) or not expected <= actual:
                errors.append(f"{path.name}: invalid header. Missing columns: {', '.join(sorted(expected - actual))}.")
                return rows
            for row in reader:
                if None in row or None in row.values():
                    errors.append(f"{path.name}:{reader.line_num}: wrong number of columns.")
                    continue
                row = {key: value.strip() for key, value in row.items()}
                if not any(row.values()):
                    continue
                row_id = row[LEDGER_IDS[name]]
                if not row_id or row_id in rows:
                    errors.append(f"{path.name}:{reader.line_num}: missing or duplicate ID {row_id!r}.")
                    continue
                rows[row_id] = row
        except csv.Error as error:
            errors.append(f"{path.name}: {error}.")
    return rows


def read_score(value, limit, location, errors):
    if value in UNSCORED:
        return None
    if value in tuple(map(str, range(limit + 1))):
        return int(value)
    errors.append(f"{location}: expected an integer from 0 to {limit}, or NE.")
    return None


def score_reader(rows, meta, required_kind, manuscript_digest, worksheet_errors, errors):
    pending, failures = [], []
    scores, critical = {}, []
    error_start = len(errors)

    def recorded(value):
        if not isinstance(value, str):
            return False
        value = value.strip()
        if required_kind == "AGENT":
            return value.upper() not in (*UNSCORED, "N/A")
        return value not in UNSCORED

    if rows.keys() != QUESTIONS:
        pending.append("Reader test needs exactly Q1 through Q6.")
    for uid, row in rows.items():
        for field in ("question", "expected_answer", "source_location", "actual_answer", "reason"):
            if not recorded(row[field]):
                pending.append(f"{uid}: missing {field}.")
        scores[uid] = read_score(row["score"], 2, uid, errors)
        if row["critical"] == "YES":
            critical.append(uid)
        elif row["critical"] != "NO":
            pending.append(f"{uid}: critical must be YES or NO.")
    if len(critical) < 3:
        pending.append("Mark the core proposition, key measure and limits of evidence as critical in the reader test.")
    has_answers = not pending
    recorded_total = (
        sum(scores.values()) if scores.keys() == QUESTIONS and all(score is not None for score in scores.values())
        else None
    )
    kind = meta.get("reader_kind", "UNKNOWN")
    independent = meta.get("reader_independent", "UNKNOWN")
    isolated = meta.get("reader_isolated")
    reader_digest = meta.get("reader_manuscript_sha256")
    confirmed = False
    if required_kind == "HUMAN":
        if kind not in ("HUMAN", "AI", "UNKNOWN") or independent not in REVIEW_STATUSES:
            errors.append("Invalid reader_kind or reader_independent value.")
        attested = kind == "HUMAN" and independent == "PASS" and all(
            recorded(meta.get(key)) for key in ("reader_date", "reader_evidence")
        )
        if not attested:
            pending.append("An actual independent human reader, date and validation record are required.")
        confirmed = attested and has_answers
    elif required_kind == "AGENT":
        if kind != "AGENT":
            pending.append("A formal Agent reader test requires reader_kind AGENT.")
        if independent != "PASS":
            pending.append("Agent reader independence requires verification (reader_independent must be PASS).")
        if isolated != "PASS":
            pending.append("Agent reader isolation requires verification (reader_isolated must be PASS).")
        for key in ("reader_agent", "reader_run_id", "reader_date", "reader_evidence"):
            if not recorded(meta.get(key)):
                pending.append(f"Agent reader record lacks {key}.")
        if not (manuscript_digest and isinstance(reader_digest, str)
                and reader_digest.lower() == manuscript_digest.lower()):
            pending.append("reader_manuscript_sha256 must match the valid SHA-256 in review.json.")
        if worksheet_errors or len(errors) != error_start:
            pending.append("Reader worksheet has structural errors.")
        confirmed = not pending and recorded_total is not None
    else:
        pending.append("Reader test rule version mismatch.")
    if recorded_total is None:
        pending.append("Reader test scoring is incomplete.")

    total = recorded_total if confirmed else None
    if confirmed:
        reader = "human" if required_kind == "HUMAN" else "Agent"
        if total is not None and total < 11:
            failures.append(f"Independent {reader} reader result is below 11/12.")
        for uid in critical:
            if scores[uid] is not None and scores[uid] < 2:
                failures.append(f"{uid}: independent {reader} reader did not pass a critical question.")
    return total, recorded_total, scores, {
        "gate": "FAIL" if failures else "UNKNOWN" if pending else "PASS",
        "required_kind": required_kind,
        "kind": meta.get("reader_kind"),
        "agent": meta.get("reader_agent"),
        "run_id": meta.get("reader_run_id"),
        "date": meta.get("reader_date"),
        "evidence": meta.get("reader_evidence"),
        "independent": meta.get("reader_independent"),
        "isolated": isolated,
        "manuscript_sha256": reader_digest,
        "critical_questions": critical,
        "pending": pending,
        "known_failures": failures,
    }


def normalized_weights(*retired):
    retained = {key: weight for key, weight in WEIGHTS.items() if key not in retired}
    total = sum(retained.values())
    return {key: Fraction(weight * 100, total) for key, weight in retained.items()}


DIAGNOSTIC_WEIGHTS = {
    EVALUATION_POLICY: normalized_weights("L01", "L07"),
    SIX_DIMENSION_EVALUATION_POLICY: normalized_weights("L01"),
}


def score_diagnostics(meta):
    from audit import array, display, label, obj, read_criteria, score_section

    policy = meta["evaluation_policy"]
    weights = DIAGNOSTIC_WEIGHTS.get(policy, WEIGHTS)
    language = obj(meta.get("language_diagnostics", {}), "language_diagnostics")
    field = "language_diagnostics.criteria"
    values = obj(language.get("criteria", {}), field)
    retired = (WEIGHTS.keys() - weights.keys()) & values.keys()
    if retired:
        raise ValueError(
            f"{field}: {', '.join(sorted(retired))} retired under {policy}. "
            f"Use {', '.join(weights)}, or reproduce the earlier review under its recorded policy."
        )
    criteria = read_criteria(values, weights, 100, field)
    summary, _ = score_section(criteria, weights, 100, complete_depth=True)
    summary.pop("grade")
    if policy in DIAGNOSTIC_WEIGHTS:
        for key in ("assessed_weight", "unscored_weight"):
            summary[key] = display(summary[key])
    summary["scope"] = label(language.get("scope"), "language_diagnostics.scope", optional=True)
    if summary["assessed_weight"] and summary["scope"] is None:
        raise ValueError("Record the scope of the language observations before scoring them.")
    result = {
        "rule_version": "V2.5",
        "evaluation_policy": policy,
        "review_id": meta.get("review_id"),
        "language": summary,
        "structural_errors": [],
    }
    for field, output in (("q_observations", "statement_validity"), ("w_observations", "narrative")):
        findings = []
        for i, value in enumerate(array(meta.get(field, []), field), start=1):
            path = f"{field}[{i}]"
            row = obj(value, path)
            findings.append({
                "code": label(row.get("code"), f"{path}.code", optional=True),
                "location": label(row.get("location"), f"{path}.location"),
                "finding": label(row.get("finding"), f"{path}.finding"),
            })
        result[output] = {"observations": findings}
    return result


def score_language(folder, read_json):
    if not folder.is_dir():
        raise ValueError("language requires a review directory")
    errors, pending, failures = [], [], []
    review_path = folder / "review.json"
    has_metadata = review_path.is_file()
    if has_metadata:
        meta = read_json(review_path)
    else:
        meta = {}
        pending.append("Missing review.json.")
    policy = meta.get("evaluation_policy")
    if policy is not None:
        if policy not in EVALUATION_POLICIES or meta.get("rubric_version") not in ("2.5", "V2.5"):
            raise ValueError("Expected V2.5 with a supported evaluation policy.")
        return score_diagnostics(meta)
    version = meta.get("rubric_version")
    statement_required = version in ("V2.4", "V2.5")
    language_version = meta.get("language_rubric_version") if has_metadata else "L-V1.0"
    required_reader_kind = None
    if language_version == "L-V1.0" and (version in ("V2.3", "V2.4") or not has_metadata):
        required_reader_kind = "HUMAN"
    elif language_version == "L-V1.1" and statement_required:
        required_reader_kind = "AGENT"
    else:
        errors.append("Expected V2.3 with L-V1.0, V2.4 with L-V1.0 or L-V1.1, or V2.5 with L-V1.1.")

    def require(row, fields, location):
        for field in fields:
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or value.strip() in UNSCORED:
                pending.append(f"{location}: missing {field}.")

    def check_refs(value, registry, location, field, *, required=False):
        if value in UNSCORED:
            if required:
                pending.append(f"{location}: missing {field} references.")
            return
        references = [item.strip() for item in value.split(";") if item.strip()]
        if not references:
            errors.append(f"{location}: {field} contains delimiters but no IDs.")
        elif any(reference in UNSCORED for reference in references):
            pending.append(f"{location}: missing {field} references.")
        for reference in references:
            if reference not in registry and reference not in UNSCORED:
                errors.append(f"{location}: unregistered reference {reference}.")

    def attestation(field):
        value = meta.get(field, "UNKNOWN")
        if value == "FAIL":
            failures.append(f"{field}: verified failure.")
        elif value == "UNKNOWN":
            pending.append(f"{field}: confirmation pending.")
        elif value != "PASS":
            errors.append(f"{field}: expected PASS, FAIL or UNKNOWN.")
        return value == "PASS"

    require(meta, ("review_id", "work_id", "version", "sha256", "reviewer", "date", "review_scope",
                   "core_proposition"), "review.json")
    digest = meta.get("sha256", "")
    valid_digest = isinstance(digest, str) and re.fullmatch("[0-9a-fA-F]{64}", digest) is not None
    if digest and not valid_digest:
        errors.append("review.json: sha256 must contain 64 hexadecimal characters.")
    inventory_ok = attestation("inventory_verified")
    scope_ok = attestation("full_scope_verified") and bool(digest)
    scope = meta.get("review_scope")
    if isinstance(scope, str) and scope.strip().lower() in {"partial", "passage", "abstract", "visual"}:
        pending.append("A partial review cannot certify full manuscript coverage.")
        scope_ok = False
    for field in ("cp_trace_verified", "fidelity_verified", "cross_document_verified"):
        attestation(field)

    tables = {name: read_rows(folder, name, errors, pending) for name in LEDGER_IDS if name != "reader_test"}
    reader_errors = []
    reader_rows = read_rows(folder, "reader_test", reader_errors, pending)
    errors.extend(reader_errors)
    chapters, paragraphs, sentences, links, claims = (tables[name] for name in INVENTORIES)
    branches, evidence = (tables[name] for name in ("cp_map", "evidence"))
    counts = meta.get("inventory_counts", {})
    if not isinstance(counts, dict):
        errors.append("inventory_counts: expected an object.")
        counts = {}
    for name in INVENTORIES:
        count = counts.get(name)
        if not (folder / f"{name}.csv").is_file():
            inventory_ok = False
        if count is None:
            pending.append(f"{name}: missing independently confirmed inventory count.")
            inventory_ok = False
        elif type(count) is not int or count != len(tables[name]):
            errors.append(f"{name}: declared inventory count {count!r} differs from {len(tables[name])} rows.")
            inventory_ok = False

    for uid, row in branches.items():
        require(row, ("proposition", "evidence_type", "status", "boundary", "cp_id"), uid)
        if row["cp_id"] and not re.fullmatch(r"CP0[1-6]", row["cp_id"]):
            errors.append(f"{uid}: invalid core proposition check ID.")
        check_refs(row["evidence_ids"], evidence, uid, "evidence_ids")
    for uid, row in evidence.items():
        require(row, ("type", "source", "location", "summary", "verification"), uid)
    for name in ("chapters", "paragraphs", "sentences", "claims"):
        for uid, row in tables[name].items():
            check_refs(row["branch_ids"], branches, uid, "branch_ids", required=True)

    per_chapter = defaultdict(lambda: defaultdict(list))

    def add_score(row, key, uid, chapter, na_reason=None):
        if row[key] == "N/A" and na_reason:
            require(row, (na_reason,), uid)
            if row[na_reason] not in UNSCORED:
                return
            errors.append(f"{uid}/{key}: N/A requires a reason.")
            value = None
        else:
            value = read_score(row[key], 4, f"{uid}/{key}", errors)
        per_chapter[chapter][key].append(value)
        if value is None:
            pending.append(f"{uid}/{key}: not assessed.")
        elif value < 4:
            require(row, ("reason",), f"{uid}/{key}")

    orders = defaultdict(list)
    by_paragraph, by_chapter, by_sentence = Counter(), Counter(), Counter()
    for uid, row in sentences.items():
        chapter, paragraph, source = row["chapter_id"], row["paragraph_id"], row["source"]
        if chapter not in chapters or chapters[chapter]["source"] != source:
            errors.append(f"{uid}: invalid chapter or inconsistent source.")
        if paragraph not in paragraphs or paragraphs[paragraph]["chapter_id"] != chapter:
            errors.append(f"{uid}: invalid paragraph or inconsistent chapter.")
        by_paragraph[paragraph] += 1
        by_chapter[chapter] += 1
        require(row, ("source", "location", "original_text", "plain_meaning", "trace_path"), uid)
        if row["function"] == "UNLINKED":
            failures.append(f"{uid}: sentence cannot be traced to the core proposition.")
        elif row["function"] not in ("DIRECT", "INDIRECT", "BOUNDARY", "STRUCTURAL", "SUMMARY"):
            pending.append(f"{uid}: argumentative function is unconfirmed.")
        if re.fullmatch(r"[1-9][0-9]*", row["order"]):
            orders[source].append((int(row["order"]), uid))
        else:
            errors.append(f"{uid}: order must be a positive integer.")
        for key in ("L01", "L02", "L04", "L07"):
            add_score(row, key, uid, chapter, "L02_na_reason" if key == "L02" else None)

    for uid, row in paragraphs.items():
        chapter = row["chapter_id"]
        require(row, ("location", "purpose", "explanation"), uid)
        if chapter not in chapters:
            errors.append(f"{uid}: paragraph chapter is unregistered.")
        if not by_paragraph[uid]:
            pending.append(f"{uid}: no registered sentences.")
            inventory_ok = False
        add_score(row, "L05", uid, chapter, "na_reason")

    adjacency, relations = set(), set()
    for uid, row in links.items():
        origin, target, chapter, kind = (row[key] for key in ("from_id", "to_id", "chapter_id", "kind"))
        if target not in sentences or sentences[target]["chapter_id"] != chapter:
            errors.append(f"{uid}: invalid link destination or destination chapter.")
        if origin not in sentences and origin not in evidence and origin not in claims:
            errors.append(f"{uid}: unregistered link origin.")
        if origin == target:
            errors.append(f"{uid}: link cannot point to itself.")
        if kind in ("sentence", "paragraph", "section"):
            if (origin, target) in adjacency:
                errors.append(f"{uid}: duplicate adjacency link.")
            adjacency.add((origin, target))
            if origin in sentences and target in sentences:
                a, b = sentences[origin], sentences[target]
                expected = "sentence"
                if a["chapter_id"] != b["chapter_id"]:
                    expected = "section"
                elif a["paragraph_id"] != b["paragraph_id"]:
                    expected = "paragraph"
                if kind != expected or a["source"] != b["source"]:
                    errors.append(f"{uid}: incorrect adjacency level or cross-source adjacency.")
        elif kind != "dependency":
            errors.append(f"{uid}: unknown link kind.")
        relation = (origin, target, row["relation"])
        if relation in relations or not re.fullmatch(r"R(0[1-9]|1[0-2])", row["relation"]):
            errors.append(f"{uid}: duplicate or invalid logical relation.")
        relations.add(relation)
        require(row, ("logic",), uid)
        if row["validity"] == "不成立":
            failures.append(f"{uid}: necessary logical relation does not hold.")
        elif row["validity"] not in ("成立", "部分成立"):
            pending.append(f"{uid}: validity of the logical relation is unconfirmed.")
        add_score(row, "L03", uid, chapter)

    expected_adjacency = set()
    for source, sequence in orders.items():
        sequence.sort()
        if [order for order, _ in sequence] != list(range(1, len(sequence) + 1)):
            errors.append(f"{source}: sentence order must be consecutive and unique.")
        expected_adjacency.update((a[1], b[1]) for a, b in zip(sequence, sequence[1:]))
    for origin, target in sorted(expected_adjacency - adjacency):
        pending.append(f"Missing adjacency link {origin} → {target}.")
        inventory_ok = False
    if adjacency - expected_adjacency:
        errors.append("An adjacency link joins non-adjacent sentences. Use a dependency for other necessary links.")

    for uid, row in claims.items():
        sid, chapter = row["sentence_id"], row["chapter_id"]
        if sid not in sentences or sentences[sid]["chapter_id"] != chapter:
            errors.append(f"{uid}: invalid source sentence or inconsistent chapter.")
        by_sentence[sid] += 1
        require(row, ("claim", "evidence_type", "verification_scope", "status", "boundary"), uid)
        check_refs(row["evidence_ids"], evidence, uid, "evidence_ids", required=True)
        add_score(row, "L06", uid, chapter)
    for sid, row in sentences.items():
        if row["has_claims"] not in ("YES", "NO") or row["has_claims"] == "YES" and not by_sentence[sid]:
            pending.append(f"{sid}: claim applicability or claim record is missing.")
            inventory_ok = False
        elif row["has_claims"] == "NO" and by_sentence[sid]:
            errors.append(f"{sid}: recorded claims contradict has_claims=NO.")

    dimensions, complete = {}, {}
    for key in WEIGHTS:
        dimensions[key], complete[key] = dimension([
            score for chapter in per_chapter.values() for score in chapter[key]
        ])
    recorded = (
        sum(complete[key] * WEIGHTS[key] for key in WEIGHTS) / 100
        if all(value is not None for value in complete.values()) else None
    )
    if recorded is None:
        pending.append("All seven dimensions need complete scores over applicable units.")

    chapter_results, low_chapters = {}, []
    if not any(row["main"] == "YES" for row in chapters.values()):
        pending.append("No major chapter is registered.")
        inventory_ok = False
    for uid in chapters:
        if not by_chapter[uid]:
            pending.append(f"{uid}: no registered sentences.")
            inventory_ok = False
    for uid, row in chapters.items():
        require(row, ("name", "task", "source", "location"), uid)
        stats = {key: dimension(per_chapter[uid][key]) for key in WEIGHTS}
        applicable = [key for key, (result, _) in stats.items() if result["applicable"] > 0]
        weight = sum(WEIGHTS[key] for key in applicable)
        total = None
        if weight and all(stats[key][1] is not None for key in applicable):
            total = sum(stats[key][1] * WEIGHTS[key] for key in applicable) / weight
        if row["main"] == "YES":
            if row["task_status"] == "FAIL":
                failures.append(f"{uid}: major chapter task not met.")
            elif row["task_status"] != "PASS":
                pending.append(f"{uid}: major chapter task is unconfirmed.")
            if total is None:
                pending.append(f"{uid}: major chapter score is incomplete.")
            elif total < 85:
                low_chapters.append(uid)
        elif row["main"] != "NO":
            pending.append(f"{uid}: main must be YES or NO.")
        chapter_results[uid] = {
            "scores": {key: result for key, (result, _) in stats.items()},
            "applicable_dimensions": applicable, "applicable_weight": weight,
            "total": rounded_score(total), "main": row["main"], "task_status": row["task_status"],
        }

    open_high = []
    issue_units = set(orders) | {f"CP{i:02}" for i in range(1, 7)}
    for name in (*INVENTORIES, "cp_map", "evidence"):
        issue_units.update(tables[name])
    issue_units.update(value for value in (meta.get("work_id"), meta.get("review_id")) if isinstance(value, str))
    for uid, row in tables["issues"].items():
        narrative_issue = version == "V2.5" and re.fullmatch(r"W0[1-6]", row["code"])
        if not narrative_issue and (not statement_required or not is_q_issue(row)):
            check_refs(row["unit_id"], issue_units, uid, "unit_id", required=True)
        if row["severity"] not in ("P0", "P1", "P2", "P3"):
            errors.append(f"{uid}: invalid defect severity.")
        if row["status"] not in ("OPEN", "IN_PROGRESS", "RECHECK", "CLOSED"):
            pending.append(f"{uid}: defect status is unconfirmed.")
        fields = ("verification", "reviewer", "date")
        closed = row["status"] == "CLOSED" and all(row[key] not in UNSCORED for key in fields)
        if row["status"] == "CLOSED":
            require(row, fields, uid)
        if not narrative_issue and row["severity"] in ("P0", "P1") and not closed:
            open_high.append(uid)
    if open_high:
        failures.append(f"Unclosed P0/P1 defects: {', '.join(open_high)}.")

    reader_total, recorded_reader_total, reader_scores, reader_test = score_reader(
        reader_rows, meta, required_reader_kind, digest if valid_digest else None, reader_errors, errors,
    )
    pending.extend(reader_test["pending"])
    failures.extend(reader_test["known_failures"])

    inventory_confirmed = inventory_ok and scope_ok and not errors
    total = recorded if inventory_confirmed else None
    if inventory_confirmed:
        if total is not None and total < 90:
            failures.append("Full manuscript score is below 90.")
        for key, minimum in MINIMA.items():
            if complete[key] is not None and complete[key] < minimum:
                failures.append(f"{key}: dimension score is below {minimum}.")
        failures.extend(f"{uid}: major chapter score is below 85." for uid in low_chapters)
    result = {
        "rule_version": version if statement_required else "V2.3",
        "language_version": language_version,
        "review_id": meta.get("review_id"),
        "language": {
            "dimension_results": dimensions, "total": rounded_score(total), "raw_total": str(total) if total is not None else None,
            "recorded_total": rounded_score(recorded), "inventory_and_scope_confirmed": inventory_confirmed,
            "chapter_results": chapter_results, "reader_total": reader_total, "reader_scores": reader_scores,
            "recorded_reader_total": recorded_reader_total, "open_P0_P1": open_high,
            "gate": "FAIL" if failures else "UNKNOWN" if pending or errors else "PASS",
        },
        "structural_errors": errors,
        "pending": pending,
        "known_failures": failures,
        "notice": (
            "Checks arithmetic and recorded structure. Reviewer attestations supply manuscript coverage, "
            "evidence fidelity and human-reader validation. Academic scores and appointments are independent."
        ),
    }
    if statement_required:
        statement_validity = score_statement_validity(folder, meta)
        language = result["language"]
        language["reader_test"] = reader_test
        language["base_gate"] = language["gate"]
        gates = (language["base_gate"], statement_validity["gate"])
        language["gate"] = "FAIL" if "FAIL" in gates else "UNKNOWN" if "UNKNOWN" in gates else "PASS"
        result["statement_validity"] = statement_validity
        result["language_readiness"] = language["gate"]
        if language_version == "L-V1.1":
            result["notice"] = (
                "Checks arithmetic and recorded structure. Reviewers verify manuscript coverage, evidence fidelity "
                "and independent Agent reader provenance. See language.reader_test.gate for the reader result. "
                "Academic scores and appointments are independent."
            )
    if version == "V2.5":
        from narrative_audit import audit_narrative

        narrative = audit_narrative(folder, meta)
        gates = (result["language_readiness"], narrative["gate"])
        acceptance = "FAIL" if "FAIL" in gates else "UNKNOWN" if "UNKNOWN" in gates else "PASS"
        result.update(narrative=narrative, text_acceptance=acceptance, language_readiness=acceptance)
    return result
