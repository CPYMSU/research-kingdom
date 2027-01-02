"""Validate ELQA-V1.0 ledgers and compute a deterministic English diagnostic."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

from english_rules import ERROR_FIELDS, RULE_VERSION, scan_units

PROTOCOL = "ELQA-V1.0"
WEIGHTS = {"GR": 35, "RD": 30, "MS": 20, "VO": 15}
SEVERITY = {"P1": 1, "P2": 3, "P3": 6}
CODES = {f"{c}{i:02d}" for c, n in (("GR", 10), ("RD", 10), ("MS", 10), ("VO", 8))
         for i in range(1, n + 1)}
UNIT_FIELDS = ("unit_id", "start", "end", "locator", "text", "kind", "reason", "review_status", "model_run_id")
WORD = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*", re.UNICODE)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames is None or set(reader.fieldnames) != set(fields) or len(reader.fieldnames) != len(fields):
            raise ValueError(f"{path.name}: invalid columns")
        rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"{path.name}: malformed row")
    return rows


def require(condition, message):
    if not condition:
        raise ValueError(message)


def offsets(row, text, label):
    try:
        a, b = int(row["start"]), int(row["end"])
    except (ValueError, TypeError):
        raise ValueError(f"{label}: invalid offsets") from None
    require(0 <= a < b <= len(text), f"{label}: offsets out of bounds")
    return a, b


def score_counts(words, weighted_errors):
    require(type(words) is int and words > 0, "Positive word count required")
    require(set(weighted_errors) == set(WEIGHTS) and all(type(x) is int and x >= 0 for x in weighted_errors.values()),
            "Invalid category error totals")
    parts = {c: max(Fraction(0), 100 - Fraction(4000 * weighted_errors[c], words)) for c in WEIGHTS}
    total = sum(parts[c] * WEIGHTS[c] / 100 for c in WEIGHTS)
    return parts, total


def display(value):
    # Round half up to two decimals for display only.
    x = value * 100 + Fraction(1, 2)
    return (x.numerator // x.denominator) / 100


def grade(total):
    return next(label for cutoff, label in ((98, "S+"), (95, "S"), (90, "A"), (85, "B"),
                                            (80, "C"), (70, "D"), (0, "E")) if total >= cutoff)


def audit(folder, manuscript):
    folder, manuscript = Path(folder), Path(manuscript)
    meta = json.loads((folder / "review.json").read_text(encoding="utf-8"))
    source_path = folder / "source.txt"
    # Preserve all characters, including CRLF; offsets are Unicode code points, not bytes.
    source = source_path.read_bytes().decode("utf-8")
    require(meta.get("protocol") == PROTOCOL and meta.get("rule_version") == RULE_VERSION, "Protocol mismatch")
    require(meta.get("manuscript_sha256") == digest(manuscript), "Manuscript digest mismatch")
    require(meta.get("source_sha256") == digest(source_path), "Source digest mismatch")
    require(meta.get("scope") in ("FULL", "SCOPED"), "Declare FULL or SCOPED scope")
    for key in ("work_id", "manuscript_version", "scope_description", "language_variant", "reviewer", "review_date", "model_backend", "model_execution"):
        require(isinstance(meta.get(key), str) and bool(meta[key].strip()), f"Missing metadata: {key}")
    units = read_csv(folder / "sentences.csv", UNIT_FIELDS)
    by_id, pending, counts = {}, [], Counter()
    end = 0
    for row in units:
        uid = row["unit_id"]
        require(uid.strip() and uid not in by_id, f"Duplicate or empty unit ID: {uid}")
        a, b = offsets(row, source, uid)
        require(a >= end and not source[end:a].strip(), f"{uid}: omitted or overlapping source text")
        require(row["text"] == source[a:b] and row["text"].strip() and row["locator"].strip(), f"{uid}: invalid source text or locator")
        end = b
        by_id[uid] = row
        require(row["kind"] in ("INCLUDE", "EXCLUDE"), f"{uid}: invalid kind")
        if row["kind"] == "EXCLUDE":
            require(row["reason"].strip() and row["review_status"] == "NA", f"{uid}: exclusion needs a reason and NA")
        else:
            n = len(WORD.findall(row["text"]))
            counts["included_units"] += 1
            counts["words"] += n
            require(row["review_status"] in ("REVIEWED", "PENDING"), f"{uid}: invalid review status")
            if row["review_status"] == "REVIEWED" and row["model_run_id"].strip():
                counts["reviewed_units"] += 1
                counts["reviewed_words"] += n
            else:
                pending.append(f"{uid}: contextual review not recorded")
    require(not source[end:].strip(), "Uninventoried trailing source text")
    require(counts["words"] > 0, "No included English words")
    if meta.get("inventory_verified") is not True or meta.get("extraction_verified") is not True:
        pending.append("Extraction/inventory reconciliation not attested")
    if meta.get("model_execution") not in ("HOST_MODEL", "LOCAL_MODEL", "HUMAN_CONTEXT_REVIEW"):
        pending.append("Contextual review execution not established")
    if meta.get("model_execution") == "HUMAN_CONTEXT_REVIEW":
        # A human pass may diagnose English, but is not a completed dual-engine ELQA run.
        pending.append("Model pass not performed; human-only diagnosis")

    errors = read_csv(folder / "errors.csv", ERROR_FIELDS)
    by_error, charged, rule_keys, weighted = {}, {}, set(), Counter({c: 0 for c in WEIGHTS})
    severity_counts, category_counts = Counter(), Counter()
    meaning_open = []
    for row in errors:
        eid, uid = row["error_id"], row["unit_id"]
        require(eid.strip() and eid not in by_error, f"Duplicate or empty error ID: {eid}")
        by_error[eid] = row
        require(uid in by_id and by_id[uid]["kind"] == "INCLUDE", f"{eid}: unknown or excluded unit")
        text = by_id[uid]["text"]
        a, b = offsets(row, text, eid)
        require(row["original"] == text[a:b], f"{eid}: original span mismatch")
        require(row["code"] in CODES and row["origin"] in ("RULE", "MODEL", "HUMAN", "BOTH"), f"{eid}: invalid code/origin")
        require(row["reason"].strip(), f"{eid}: reason required")
        status = row["status"]
        require(status in ("CONFIRMED", "PENDING", "DISMISSED", "OPTIONAL", "DUPLICATE"), f"{eid}: invalid status")
        if row["origin"] in ("RULE", "BOTH"):
            rule_keys.add((uid, a, b, row["code"]))
        if status == "PENDING":
            pending.append(f"{eid}: error not adjudicated")
        else:
            require(row["reviewer"].strip(), f"{eid}: adjudicator required")
        if status == "CONFIRMED":
            require(row["severity"] in SEVERITY, f"{eid}: invalid severity")
            require(row["meaning"] in ("PRESERVED", "REQUIRES_REVIEW", "UNKNOWN"), f"{eid}: meaning status required")
            require(not row["duplicate_of"], f"{eid}: confirmed error cannot be duplicate")
            # Count overlapping manifestations once; keep other labels as linked duplicates.
            for aa, bb in charged.setdefault(uid, []):
                require(b <= aa or a >= bb, f"{eid}: overlapping confirmed errors; reconcile into one primary")
            charged[uid].append((a, b))
            c, sev = row["code"][:2], row["severity"]
            weighted[c] += SEVERITY[sev]
            severity_counts[sev] += 1
            category_counts[c] += 1
            if row["meaning"] != "PRESERVED":
                meaning_open.append(eid)
        elif status == "OPTIONAL":
            require(row["severity"] == "P0", f"{eid}: optional style uses P0")
        else:
            require(not row["severity"], f"{eid}: noncharged row cannot carry severity")
        if status != "DUPLICATE":
            require(not row["duplicate_of"], f"{eid}: unexpected duplicate link")
    for eid, row in by_error.items():
        if row["status"] == "DUPLICATE":
            primary = by_error.get(row["duplicate_of"])
            require(primary is not None and primary["status"] == "CONFIRMED" and primary["unit_id"] == row["unit_id"],
                    f"{eid}: duplicate needs confirmed primary in same unit")
            require(int(row["start"]) < int(primary["end"]) and int(primary["start"]) < int(row["end"]),
                    f"{eid}: duplicate must overlap primary")
    expected = scan_units(units)
    for row in expected:
        key = (row["unit_id"], int(row["start"]), int(row["end"]), row["code"])
        if key not in rule_keys:
            pending.append(f"Missing rule disposition: {key}")
    # Do not let a partial denominator inflate a full-work score.
    complete = not pending
    parts, total = score_counts(counts["words"], dict(weighted))
    blocker = severity_counts["P3"] > 0 or bool(meaning_open)
    readiness = ("REVISE" if blocker else "HOLD" if not complete or meta["scope"] != "FULL"
                 else "MEETS_INTERNAL_TARGET" if total >= 95 else "REVISE")
    return {
        "protocol": PROTOCOL, "rule_version": RULE_VERSION, "work_id": meta["work_id"],
        "manuscript_version": meta["manuscript_version"], "manuscript_sha256": meta["manuscript_sha256"],
        "source_sha256": meta["source_sha256"], "scope": meta["scope"],
        "scope_description": meta["scope_description"], "language_variant": meta["language_variant"],
        "model_backend": meta["model_backend"], "model_execution": meta["model_execution"],
        "reviewer": meta["reviewer"], "review_date": meta["review_date"],
        "included_words": counts["words"], "reviewed_words": counts["reviewed_words"],
        "included_units": counts["included_units"], "reviewed_units": counts["reviewed_units"],
        "rule_candidates": len(expected), "confirmed_errors": dict(category_counts),
        "severity_counts": dict(severity_counts), "weighted_errors": dict(weighted),
        "category_scores": {c: display(v) if complete else None for c, v in parts.items()},
        "score": display(total) if complete else None,
        "exact_score": str(total) if complete else None,
        "score_scope": meta["scope"] if complete else "NE",
        "grade": grade(total) if complete else None,
        "internal_language_readiness": readiness, "meaning_review_open": meaning_open,
        "unresolved": pending, "ledger_sha256": {name: digest(folder / name) for name in ("review.json", "sentences.csv", "errors.csv")},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--manuscript", required=True, type=Path, help="Exact original manuscript file used for the text snapshot")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--economic-card", type=Path, help="write an empty ERES/1 record for this ELQA inventory")
    modes.add_argument("--economics", type=Path, help="include economic English diagnostics from this ERES/1 record")
    args = parser.parse_args()
    try:
        result = audit(args.folder, args.manuscript)
        if args.economic_card or args.economics:
            import economic_expression as eres
            if args.economic_card:
                with args.economic_card.open("x", encoding="utf-8") as out:
                    json.dump(eres.card(args.folder, result), out, ensure_ascii=False, indent=2)
            else:
                record = json.loads(args.economics.read_text(encoding="utf-8"))
                result["economic_expression"] = eres.evaluate(args.folder, result, record)
        if not args.economic_card:
            import opportunities
            opportunities.snapshot(args.folder, "english-review", result, result["manuscript_sha256"],
                                   result["scope_description"] or result["scope"], result["internal_language_readiness"])
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        parser.exit(2, f"Invalid ELQA record: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
