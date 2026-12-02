#!/usr/bin/env python3
"""Plan a Skill-led review and verify the local records of actual Agent work."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

PROTOCOL = "research-kingdom/agents/1"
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
}
QIDS = [f"Q{i}" for i in range(1, 7)]
CRITICAL = {"claim", "indicator", "limits"}
TOPICS = CRITICAL | {"evidence", "mechanism", "significance"}


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def descriptor(path):
    return {"path": str(path.resolve()), "sha256": digest(path)}


def plan(profile, readers=None):
    roles = PROFILES[profile]
    if readers is None:
        readers = int("reader" in roles)
    if type(readers) is not int or readers < 0 or ("reader" in roles) != (readers > 0):
        raise ValueError(
            "Use at least one reader for a full comprehension test; use zero for other profiles."
        )
    assignments = {}
    for role in roles:
        for number in range(1, (readers if role == "reader" else 1) + 1):
            slot = f"reader-{number}" if role == "reader" else role
            assignments[slot] = {"role": "research_" + role, "run_id": "", "reply": {}}
    return {
        "protocol": PROTOCOL,
        "profile": profile,
        "reader_count": readers,
        "coordinator_run": "",
        "sources": [],
        "questions": {},
        "key": {},
        "runs": assignments,
    }


def validate(record, folder):
    if not isinstance(record, dict) or record.get("protocol") != PROTOCOL:
        raise ValueError("Unknown Agent review protocol.")
    if not isinstance(record.get("profile"), str) or record["profile"] not in PROFILES:
        raise ValueError("Unknown review profile.")
    base = plan(record["profile"], record.get("reader_count"))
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
    ids = [r.get("run_id") for r in runs.values() if isinstance(r, dict) and text(r.get("run_id"))]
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
        if assignment["role"] != "research_reader":
            try:
                raw = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                raw = ""
            location = row.get("locator")
            if not text(location) or location not in raw or not raw.strip():
                note(slot, "cite a source locator that appears in the preserved specialist reply")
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
    state = "INCOMPLETE" if issues else "COMPLETE"
    reader_gate = None
    if base["reader_count"]:
        reader_gate = (
            "FAIL" if failed else "PASS" if len(readers) == base["reader_count"] else "UNKNOWN"
        )
    return {
        "profile": record["profile"],
        "workflow": state,
        "reader_gate": reader_gate,
        "readers": readers,
        "readers_below_threshold": failed,
        "pending": issues,
    }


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
    prepare.add_argument("--key", type=Path)
    prepare.add_argument("--out", type=Path)
    check = sub.add_parser("check", help="verify retained Agent replies and input hashes")
    check.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "plan":
            result = plan(args.profile, args.readers)
            result["sources"] = [descriptor(p) for p in args.source]
            for name in ("questions", "key"):
                path = getattr(args, name)
                if path:
                    result[name] = descriptor(path)
            if args.out:
                with args.out.open("x", encoding="utf-8") as stream:
                    json.dump(result, stream, indent=2, ensure_ascii=False)
                    stream.write("\n")
        else:
            record = json.loads(args.record.read_text(encoding="utf-8-sig"))
            result = validate(record, args.record.resolve().parent)
        print(json.dumps(result, indent=2, ensure_ascii=True))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    return 0 if args.action == "plan" or result["workflow"] == "COMPLETE" else 1


if __name__ == "__main__":
    sys.exit(main())
