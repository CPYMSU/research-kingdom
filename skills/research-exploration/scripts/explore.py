"""Keep the record of an exploratory scan: shared rules, frozen plans and a ledger of everything tried.

Uses only the standard library. The record shows the order of work to people who can see the folder.
It is no external registration.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DECIDED = ("keep", "qualify", "park", "drop", "untestable", "aside")
VERDICTS = ("open",) + DECIDED
SURVIVES = ("keep", "qualify")
SUPPORT = ("placebo", "robustness", "evidence", "next_test")
LEDGER = ("utc", "id", "pattern", "verdict", "reason") + SUPPORT
FREEZE = ("utc", "file", "sha256", "bytes", "note")
COPY_LIMIT = 1_000_000


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def table(path):
    if not path.is_file():
        return []
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def append(path, fields, row):
    new = not path.exists()
    # The byte order mark lets a spreadsheet open names in any script.
    with path.open("a", encoding="utf-8-sig" if new else "utf-8", newline="") as out:
        writer = csv.DictWriter(out, fields, lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(row)


def is_public(work):
    """Inside this skill's own folder, or inside any checkout of the public skill repository."""
    return any(place == ROOT or ((place / ".git").exists() and (place / "skills/research-kingdom/SKILL.md").is_file())
               for place in (work, *work.parents))


def fill(name, **values):
    text = (ROOT / "assets" / name).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{" + key + "}", value)
    return text


def init(work, lines, title="", hold_out=""):
    work = work.resolve()
    if is_public(work):
        raise ValueError("Choose a private folder outside the public skill checkout")
    names = [name.strip() for name in lines.split(",") if name.strip()]
    if not names or len({name.casefold() for name in names}) != len(names):
        raise ValueError("Give each line its own name, separated by commas")
    if any(re.search(r'[\\/:*?"<>|]|^\.|\.$', name) for name in names):
        raise ValueError("A line name must also work as a folder name")
    work.mkdir(parents=True, exist_ok=False)
    reserved = hold_out.strip().rstrip(".") or "TODO Decide which years, places or episodes to reserve"
    listed = "\n".join(f"- `lines/{name}/`: TODO Name its question or body of data." for name in names)
    (work / "RULES.md").write_text(
        fill("rules.md", title=title or work.name, hold_out=reserved + ".", lines=listed), encoding="utf-8")
    (work / "SUMMARY.md").write_text(fill("summary.md", title=title or work.name), encoding="utf-8")
    for name in names:
        folder = work / "lines" / name
        for part in ("scripts", "out"):
            (folder / part).mkdir(parents=True)
        (folder / "PLAN.md").write_text(fill("line-plan.md", line=name), encoding="utf-8")
        (folder / "DEVIATIONS.md").write_text(
            f"# Deviations: {name}\n\nDate | what changed | why | which results had been seen\n", encoding="utf-8")
    return names


def freeze(path, note="", amend=""):
    path = path.resolve()
    data = path.read_bytes()
    try:
        if "TODO" in data.decode("utf-8-sig"):
            raise ValueError(f"{path.name}: complete or remove the TODO items before freezing")
    except UnicodeDecodeError:
        pass  # A binary file can be frozen as it is.
    log, sha = path.parent / "FREEZE.csv", digest(data)
    earlier = [row for row in table(log) if row["file"] == path.name]
    if earlier and earlier[-1]["sha256"] == sha:
        return f"{path.name} is unchanged since {earlier[-1]['utc']}"
    if earlier and not amend:
        raise ValueError(f"{path.name} was frozen at {earlier[-1]['utc']} and has changed. Restore the frozen text and "
                         "put new ideas in an addendum, or record the reason with --amend")
    if len(data) <= COPY_LIMIT:
        copy = path.parent / "frozen" / f"{sha[:12]}-{path.name}"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(data)
    append(log, FREEZE, dict(zip(FREEZE, (now(), path.name, sha, len(data), f"AMENDED: {amend}" if amend else note))))
    return f"{path.name} frozen, SHA-256 {sha}"


def add(folder, **entry):
    folder = folder.resolve()
    if not (folder / "PLAN.md").is_file():
        raise ValueError("Give the folder of one line, the one that holds PLAN.md")
    entry = {key: (value or "").strip() for key, value in entry.items()}
    if entry.get("verdict") not in VERDICTS:
        raise ValueError("Verdict must be one of " + ", ".join(VERDICTS))
    if not entry.get("id") or not entry.get("pattern"):
        raise ValueError("Give the ID and the pattern in one sentence")
    if entry["verdict"] in SURVIVES:
        missing = [name for name in SUPPORT if not entry.get(name)]
        if missing:
            raise ValueError(f"To {entry['verdict']} a candidate, also give " + ", ".join(missing))
    if entry["verdict"] not in ("keep", "open") and not entry.get("reason"):
        raise ValueError("Give the reason for this verdict")
    append(folder / "ledger.csv", LEDGER, {"utc": now(), **{name: entry.get(name, "") for name in LEDGER[1:]}})


def lines_of(work):
    found = sorted(path.parent for path in (work / "lines").glob("*/PLAN.md"))
    if not found:
        raise ValueError(f"No lines found in {work}. Start with init")
    return found


def current(folder):
    """The last row for each ID counts. Earlier rows stay as history."""
    rows = {}
    for row in table(folder / "ledger.csv"):
        rows[row["id"]] = row
    return rows


def frozen_problems(folder):
    log, last = table(folder / "FREEZE.csv"), {}
    for row in log:
        last[row["file"]] = row
        copy = folder / "frozen" / f"{row['sha256'][:12]}-{row['file']}"
        if copy.is_file() and digest(copy.read_bytes()) != row["sha256"]:
            yield f"the frozen copy {copy.name} was altered"
    for name, row in last.items():
        path = folder / name
        if not path.is_file():
            yield f"{name} was frozen and is missing"
        elif digest(path.read_bytes()) != row["sha256"]:
            yield f"{name} changed after it was frozen at {row['utc']}"


def mentions(path, key):
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return bool(re.search(r"(?<!\w)" + re.escape(key) + r"(?!\w)", text))


def line_problems(folder):
    yield from frozen_problems(folder)
    rows = current(folder)
    computed = {key: row for key, row in rows.items() if row["verdict"] != "aside"}
    plans = [row["utc"] for row in table(folder / "FREEZE.csv") if row["file"] == "PLAN.md"]
    if computed and not plans:
        yield "patterns were computed but PLAN.md was never frozen"
    if plans:
        first = {}
        for row in table(folder / "ledger.csv"):
            first.setdefault(row["id"], row["utc"])
        early = [key for key in computed if first[key] < plans[0]]
        if early:
            yield "recorded before the plan was frozen: " + ", ".join(early)
        explained = (folder / "DEVIATIONS.md").read_text(encoding="utf-8") if (folder / "DEVIATIONS.md").is_file() else ""
        start = datetime.strptime(plans[0], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
        for path in sorted((folder / "out").rglob("*")):
            if path.is_file() and path.stat().st_mtime < start and path.name not in explained:
                yield (f"out/{path.relative_to(folder / 'out').as_posix()} is older than the frozen plan. "
                       "Explain it in DEVIATIONS.md")
    for key, row in rows.items():
        if row["verdict"] not in VERDICTS:
            yield f"{key} has the unknown verdict {row['verdict']!r}"
        elif row["verdict"] == "open":
            yield f"{key} still has no verdict"
        elif row["verdict"] in SURVIVES:
            missing = [name for name in SUPPORT if not row.get(name)]
            if missing:
                yield f"{key} is missing " + ", ".join(missing)
            for evidence in filter(None, map(str.strip, row.get("evidence", "").split(";"))):
                if not (folder / evidence).exists():
                    yield f"{key} names the evidence {evidence!r}, which is not in the line folder"
            for name, need in (("FINDINGS.md", "a written finding"), ("VERIFICATION.md", "a check by someone else")):
                if not mentions(folder / name, key):
                    yield f"{key} has no entry in {name} ({need})"


def check(work):
    work = work.resolve()
    problems = [f"shared rules: {text}" for text in frozen_problems(work)]
    if not any(row["file"] == "RULES.md" for row in table(work / "FREEZE.csv")):
        problems.append("shared rules: RULES.md was never frozen")
    summary = work / "SUMMARY.md"
    if not summary.is_file() or "TODO" in summary.read_text(encoding="utf-8"):
        problems.append("report: SUMMARY.md is missing or still has TODO items")
    for folder in lines_of(work):
        problems += [f"{folder.name}: {text}" for text in line_problems(folder)]
        problems += [f"report: SUMMARY.md does not mention {folder.name}/{key}" for key, row in current(folder).items()
                     if row["verdict"] in SURVIVES and not mentions(summary, key)]
    return problems


def tally(work):
    work = work.resolve()
    counts, survivors = {}, []
    for folder in lines_of(work):
        row = counts.setdefault(folder.name, dict.fromkeys(VERDICTS, 0))
        for key, entry in current(folder).items():
            if entry["verdict"] in row:
                row[entry["verdict"]] += 1
            if entry["verdict"] in SURVIVES:
                survivors.append((folder.name, key, entry["verdict"], entry["pattern"]))
    return counts, survivors


def report(work):
    counts, survivors = tally(work)
    width = max(4, *(len(name) for name in counts))
    head = ("computed",) + VERDICTS
    out = ["line".ljust(width) + "".join(name.rjust(12) for name in head)]
    total = dict.fromkeys(head, 0)
    for name, row in counts.items():
        row = {"computed": sum(row.values()) - row["aside"], **row}
        out.append(name.ljust(width) + "".join(str(row[key]).rjust(12) for key in head))
        for key in head:
            total[key] += row[key]
    if len(counts) > 1:
        out.append("all".ljust(width) + "".join(str(total[key]).rjust(12) for key in head))
    out.append("")
    out.append(f"Computed: {total['computed']}. Kept: {total['keep']}. Narrowed: {total['qualify']}. "
               f"Parked: {total['park']}. Dropped: {total['drop']}. Untestable: {total['untestable']}. "
               f"Undecided: {total['open']}. Set aside before computing: {total['aside']}.")
    if total["computed"]:
        out.append(f"If nothing were there, about {0.05 * total['computed']:.1f} of the {total['computed']} would still "
                   "pass a 5% test by luck.")
    out += [f"{verdict:8} {line}/{key}  {pattern}" for line, key, verdict, pattern in survivors]
    return "\n".join(out)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    one = modes.add_parser("init", help="create the shared rules and one folder for each line")
    one.add_argument("work", type=Path)
    one.add_argument("--lines", required=True, help="names separated by commas")
    one.add_argument("--title", default="")
    one.add_argument("--hold-out", default="", help="the data nobody opens during this search")
    one = modes.add_parser("freeze", help="record the SHA-256 and time of a completed plan")
    one.add_argument("files", type=Path, nargs="+")
    one.add_argument("--note", default="", help="what had been seen when it was frozen")
    one.add_argument("--amend", default="", help="reason for replacing a frozen text")
    one = modes.add_parser("add", help="append a pattern to the ledger of one line")
    one.add_argument("line", type=Path)
    for name in LEDGER[1:]:
        one.add_argument("--" + name.replace("_", "-"), default="", choices=VERDICTS if name == "verdict" else None)
    for mode, text in (("check", "list what is missing or changed"), ("tally", "count verdicts by line")):
        modes.add_parser(mode, help=text).add_argument("work", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "init":
            names = init(args.work, args.lines, args.title, args.hold_out)
            print(f"Created {args.work} with {len(names)} line(s). Complete RULES.md, then each PLAN.md, and freeze them.")
        elif args.mode == "freeze":
            for path in args.files:
                print(freeze(path, args.note, args.amend))
        elif args.mode == "add":
            add(args.line, **{name: getattr(args, name) for name in LEDGER[1:]})
            print(f"{args.id}: {args.verdict}")
        elif args.mode == "check":
            problems = check(args.work)
            print("\n".join("- " + text for text in problems) or "The record is complete. Nothing changed after freezing.")
            return 1 if problems else 0
        else:
            print(report(args.work))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
