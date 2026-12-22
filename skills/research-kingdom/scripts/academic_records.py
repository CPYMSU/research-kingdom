"""Initialize or inspect a private work's Research Identity Records."""

import argparse
import hashlib
import json
from pathlib import Path
import re


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "academic-records"
DIRECTORY = "ACADEMIC_RECORDS"
SCHEMA = "research-academic-records-v1"
STATUSES = {"unverified", "candidate", "verified", "confirmed", "not_applicable"}
ACTIVE_STATUSES = {"verified", "confirmed"}
ARTIFACT_KINDS = {"manuscript", "dissertation", "autoreferat", "presentation"}


def read_index(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError(f"Unsupported academic-record index: {path}")
    return data


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def local_path(reference, work, roots):
    if not has_text(reference):
        raise ValueError("A file path is required")
    path = (work / reference).resolve()
    if not any(path.is_relative_to(root) for root in roots):
        raise ValueError(f"File is outside the selected work and allowed roots: {reference}")
    return path


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def valid_hash(digest):
    return isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest) is not None


def write_new(path, content):
    """Leave pre-existing files intact, including files from a partial run."""
    try:
        with path.open("xb") as stream:
            stream.write(content)
    except FileExistsError:
        if not path.is_file():
            raise
        return False
    return True


def init(work, work_id, profile=""):
    if not has_text(work_id):
        raise ValueError("Use the existing stable work ID")
    work = work.resolve()
    catalog = read_index(ASSETS / "INDEX.json")
    records = local_path(DIRECTORY, work, (work,))
    records.mkdir(parents=True, exist_ok=True)
    index_path = local_path("INDEX.json", records, (records,))
    index = {**catalog, "work_id": work_id, "profile": profile}
    created = []
    if write_new(index_path, (json.dumps(index, indent=2) + "\n").encode("utf-8")):
        created.append("INDEX.json")
    elif read_index(index_path).get("work_id") != work_id:
        raise ValueError("The existing index belongs to a different work ID")
    for field in catalog["fields"]:
        name = field["record"]
        if write_new(local_path(name, records, (records,)), (ASSETS / name).read_bytes()):
            created.append(name)
    return {"work_id": work_id, "index": str(index_path), "created": created}


def load_fields(index, catalog):
    entries = index.get("fields")
    if not isinstance(entries, list) or len(entries) != len(catalog):
        raise ValueError("The index must contain all 22 field IDs")
    fields = {}
    for entry in entries:
        key = entry.get("id") if isinstance(entry, dict) else None
        if not has_text(key) or key not in catalog or key in fields:
            raise ValueError(f"Invalid or duplicate field ID: {key!r}")
        fields[key] = entry
    return {key: fields[key] for key in catalog}


def inspect(work, allow_roots=()):
    work = work.resolve()
    roots = (work, *(root.resolve() for root in allow_roots))
    records = local_path(DIRECTORY, work, (work,))
    index = read_index(local_path("INDEX.json", records, (records,)))
    if not has_text(index.get("work_id")):
        raise ValueError("The index must identify the work")
    catalog = {row["id"]: row for row in read_index(ASSETS / "INDEX.json")["fields"]}
    fields = load_fields(index, catalog)
    issues, stale_fields, stale_deliverables = [], [], []

    def check_file(info, scope):
        path = local_path(info.get("path"), work, roots)
        if not path.is_file():
            issues.append(f"{scope}: file unavailable: {info['path']}")
            return path, True
        expected = info.get("sha256")
        if expected is not None and not valid_hash(expected):
            issues.append(f"{scope}: SHA-256 must be 64 lowercase hexadecimal characters")
        elif expected is not None and file_hash(path) != expected:
            issues.append(f"{scope}: content differs from the pinned SHA-256")
            return path, True
        return path, False

    for key, field in fields.items():
        spec = catalog[key]
        if any(field.get(name) != spec[name] for name in ("standard", "record")):
            issues.append(f"{key}: use the catalog's standard and record filenames")
        record = local_path(spec["record"], records, (records,))
        if not record.is_file():
            issues.append(f"{key}: record unavailable: {spec['record']}")
        dependencies = field.get("depends_on")
        if not isinstance(dependencies, list) or any(
            not has_text(item) or item not in fields or item == key for item in dependencies
        ):
            raise ValueError(f"{key}: depends_on must list other field IDs")
        status = field.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            issues.append(f"{key}: unknown status: {status!r}")
            continue
        if status == "not_applicable" and not has_text(field.get("reason")):
            issues.append(f"{key}: record the reason this field is not applicable")
        if status not in ACTIVE_STATUSES:
            if field.get("active") is not None:
                issues.append(f"{key}: active pointer requires a verified or confirmed status")
            continue
        if key == "CORE_PROPOSITION" and status != "confirmed":
            issues.append(f"{key}: only an author-confirmed proposition may be active")
        active = field.get("active")
        if not isinstance(active, dict) or not all(
            has_text(active.get(item)) for item in ("path", "version", "source", "sha256")
        ):
            issues.append(f"{key}: active record requires path, version, source and SHA-256")
            continue
        if status == "confirmed" and not has_text(active.get("approval")):
            issues.append(f"{key}: locate the author's approval of the exact version")
        path, stale = check_file(active, key)
        if stale:
            stale_fields.append(key)
        if key == "CORE_PROPOSITION" and path == record:
            issues.append(f"{key}: link the standalone proposition rather than its index pointer")
        if path.is_file() and active["sha256"] == file_hash(ASSETS / spec["record"]):
            issues.append(f"{key}: the template cannot serve as active wording")

    deliverables = index.get("deliverables")
    if not isinstance(deliverables, list):
        raise ValueError("deliverables must be a list of artifact versions")
    for item in deliverables:
        if not isinstance(item, dict) or not all(
            has_text(item.get(key)) for key in ("kind", "path", "version")
        ) or item["kind"] not in ARTIFACT_KINDS:
            raise ValueError("Each deliverable requires a supported kind, path and version")
        locators = item.get("fields")
        if not isinstance(locators, dict) or any(
            key not in fields or not isinstance(places, list) or not places
            or not all(has_text(place) for place in places)
            for key, places in locators.items()
        ):
            raise ValueError(f"{item['path']}: fields must map field IDs to a list of locators")
        _, stale = check_file(item, item["path"])
        if stale:
            stale_deliverables.append(item["path"])

    check = {
        "work_id": index["work_id"],
        "profile": index.get("profile", ""),
        "valid": not issues,
        "delivery": "UNASSESSED",
        "field_statuses": {key: field.get("status") for key, field in fields.items()},
        "issues": issues,
        "stale_fields": stale_fields,
        "stale_deliverables": stale_deliverables,
    }
    return fields, deliverables, check


def impact(fields, deliverables, changed):
    unknown = set(changed) - set(fields)
    if unknown:
        raise ValueError(f"Unknown field IDs: {', '.join(sorted(unknown))}")
    relevant = set(changed)
    pending = list(relevant)
    downstream = {key: [] for key in fields}
    for key, field in fields.items():
        for dependency in field["depends_on"]:
            downstream[dependency].append(key)
    while pending:
        source = pending.pop()
        for key in downstream[source]:
            if key not in relevant and fields[key].get("status") != "not_applicable":
                relevant.add(key)
                pending.append(key)
    affected = []
    mapped = set()
    for artifact in deliverables:
        locators = {key: places for key, places in artifact["fields"].items() if key in relevant}
        if locators:
            affected.append({**artifact, "fields": locators})
            mapped.update(locators)
    return {
        "changed_fields": [key for key in fields if key in changed],
        "related_prerequisites": [
            key for key in fields if key not in relevant
            and any(key in fields[source]["depends_on"] for source in changed)
        ],
        "possibly_affected_fields": [key for key in fields if key in relevant and key not in changed],
        "affected_deliverables": affected,
        "unmapped_fields": [key for key in fields if key in relevant and key not in mapped],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    initialize = sub.add_parser("init", help="Copy missing templates into a private work directory")
    initialize.add_argument("work_dir", type=Path)
    initialize.add_argument("--work-id", required=True)
    initialize.add_argument("--profile", default="")
    for name in ("check", "impact"):
        command = sub.add_parser(name)
        command.add_argument("work_dir", type=Path)
        command.add_argument("--allow-root", type=Path, action="append", default=[],
                             help="Search a separately authorized local reference directory")
        if name == "impact":
            command.add_argument("fields", nargs="*", metavar="FIELD",
                                 help="Analyze a proposed material change; defaults to stale pins")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            result = init(args.work_dir, args.work_id, args.profile)
        else:
            fields, deliverables, result = inspect(args.work_dir, args.allow_root)
            if args.command == "impact":
                changed = args.fields or result["stale_fields"]
                result["impact_basis"] = "selected_fields" if args.fields else "stale_active_pins"
                result.update(impact(fields, deliverables, changed))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, indent=2))
    return 1 if args.command == "check" and not result["valid"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
