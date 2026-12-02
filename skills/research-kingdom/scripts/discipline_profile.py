#!/usr/bin/env python3
"""Validate discipline profiles and compare frozen profile pins."""

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

SCOPE_FIELDS = ("discipline", "jurisdiction", "degree_level")
DISCIPLINE_ROLES = ("classification", "discipline_standard", "representative_research")
SOURCE_ROLES = (*DISCIPLINE_ROLES, "institution", "venue")
UNIVERSAL_IDS = {f"{prefix}{index:02}" for prefix, count in (("A", 6), ("E", 16))
                 for index in range(1, count + 1)}
ANCHORS = {str(score) for score in range(6)}


def obj(value, field):
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    return value


def array(value, field):
    if not isinstance(value, list):
        raise ValueError(f"{field} must be an array")
    return value


def label(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def option(value, choices, field):
    if value not in choices:
        raise ValueError(f"{field} must be one of: {', '.join(choices)}")
    return value


def reject_constant(value):
    raise ValueError(f"invalid JSON number: {value}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path):
    raw = path.read_bytes()
    record = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    return obj(record, path.name), sha256(raw).hexdigest()


def strings(value, field):
    values = [label(item, field) for item in array(value, field)]
    if len(set(values)) != len(values):
        raise ValueError(f"{field} has duplicate entries")
    return values


def audit_profile(profile):
    """Check a profile and report missing inputs without granting approval."""
    profile_id = label(profile.get("profile_id"), "profile_id")
    version = label(profile.get("version"), "version")
    status = option(profile.get("status"), ("draft", "frozen"), "status")
    pending = []

    def required(value, field):
        if value is None:
            pending.append(field)
            return None
        return label(value, field)

    scope = obj(profile.get("scope", {}), "scope")
    for key in SCOPE_FIELDS:
        required(scope.get(key), f"scope.{key}")
    if not strings(scope.get("research_types", []), "scope.research_types"):
        pending.append("scope.research_types")

    sources, representative_urls = {}, {}
    for index, source in enumerate(array(profile.get("sources", []), "sources"), 1):
        field = f"sources[{index}]"
        source = obj(source, field)
        source_id = label(source.get("id"), f"{field}.id")
        if source_id in sources:
            raise ValueError(f"duplicate source ID: {source_id}")
        role = required(source.get("role"), f"{field}.role")
        if role is not None:
            option(role, SOURCE_ROLES, f"{field}.role")
        url = required(source.get("url"), f"{field}.url")
        if url is not None:
            parsed = urlsplit(url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError(f"{field}.url must be a direct HTTP(S) source URL")
            if role == "representative_research":
                representative_urls[source_id] = (parsed.netloc.lower(), parsed.path.rstrip("/"), parsed.query)
        checked = required(source.get("checked_on"), f"{field}.checked_on")
        if checked is not None:
            try:
                verified_date = date.fromisoformat(checked)
            except ValueError:
                raise ValueError(f"{field}.checked_on must be a YYYY-MM-DD date") from None
            if verified_date.isoformat() != checked:
                raise ValueError(f"{field}.checked_on must be a YYYY-MM-DD date")
        required(source.get("locator"), f"{field}.locator")
        sources[source_id] = role
    if not set(sources.values()).intersection(("classification", "discipline_standard")):
        pending.append("sources: field classification or professional standard")
    if "representative_research" not in sources.values():
        pending.append("sources: representative research")

    criteria = set()
    for index, criterion in enumerate(array(profile.get("criteria", []), "criteria"), 1):
        criterion = obj(criterion, f"criteria[{index}]")
        criterion_id = label(criterion.get("id"), f"criteria[{index}].id")
        field = f"criteria.{criterion_id}"
        if criterion_id in criteria:
            raise ValueError(f"duplicate criterion ID: {criterion_id}")
        criteria.add(criterion_id)
        required(criterion.get("label"), f"{field}.label")
        universal = strings(criterion.get("universal", []), f"{field}.universal")
        if not universal:
            pending.append(f"{field}.universal")
        if set(universal) - UNIVERSAL_IDS:
            raise ValueError(f"{field}.universal requires A01–A06 or E01–E16")
        refs = strings(criterion.get("source_ids", []), f"{field}.source_ids")
        if not refs:
            pending.append(f"{field}.source_ids")
        for ref in refs:
            if ref not in sources or sources[ref] is None:
                pending.append(f"{field}.source_ids: {ref} is pending")
            elif sources[ref] not in DISCIPLINE_ROLES:
                raise ValueError(f"{field}.source_ids must use discipline evidence; {ref} is a local requirement")
        anchors = obj(criterion.get("anchors", {}), f"{field}.anchors")
        if set(anchors) - ANCHORS:
            raise ValueError(f"{field}.anchors may use only 0–5")
        descriptions = [required(anchors.get(key), f"{field}.anchors.{key}") for key in sorted(ANCHORS)]
        present = [description for description in descriptions if description is not None]
        if len(set(present)) != len(present):
            raise ValueError(f"{field}.anchors must distinguish score levels")
    if not criteria:
        pending.append("criteria")

    cases, calibrated, benchmark_sources = set(), set(), set()
    for index, case in enumerate(array(profile.get("calibration", []), "calibration"), 1):
        case = obj(case, f"calibration[{index}]")
        case_id = label(case.get("case_id"), f"calibration[{index}].case_id")
        field = f"calibration.{case_id}"
        if case_id in cases:
            raise ValueError(f"duplicate calibration case ID: {case_id}")
        cases.add(case_id)
        relation = required(case.get("relation"), f"{field}.relation")
        if relation is not None and relation != "external":
            raise ValueError(f"{field}.relation must be external")
        ref = required(case.get("source_id"), f"{field}.source_id")
        if ref is not None:
            if sources.get(ref) is None:
                pending.append(f"{field}.source_id: {ref} is pending")
            elif sources[ref] != "representative_research":
                raise ValueError(f"{field}.source_id must refer to representative research")
        locator = required(case.get("locator"), f"{field}.locator")
        finding = required(case.get("finding"), f"{field}.finding")
        results = obj(case.get("results", {}), f"{field}.results")
        if set(results) - criteria:
            raise ValueError(f"{field}.results contains unknown criterion IDs")
        observed = set()
        for criterion_id, score in results.items():
            if score == "NE":
                continue
            if type(score) is not int or not 0 <= score <= 5:
                raise ValueError(f"{field}.results.{criterion_id} must be 0–5 or NE")
            observed.add(criterion_id)
        if not observed:
            pending.append(f"{field}.results: evidence-scored criteria")
        if relation == "external" and ref in representative_urls and locator and finding and observed:
            calibrated.update(observed)
            benchmark_sources.add(representative_urls[ref])
    if not cases:
        pending.append("calibration: external research cases")
    if len(benchmark_sources) < 2:
        pending.append("calibration: two distinct scored external research sources")
    for criterion_id in sorted(criteria - calibrated):
        pending.append(f"calibration: {criterion_id} requires a scored external case")

    return {"profile_id": profile_id, "version": version, "status": status, "pending": pending}


def verify_record(profile, digest, approval_path):
    result = {**audit_profile(profile), "profile_sha256": digest, "lock": "UNFROZEN"}
    if result["status"] == "draft":
        if approval_path is not None:
            raise ValueError("a draft cannot use a freeze approval record")
        return result
    if result["pending"]:
        raise ValueError("frozen profile has outstanding requirements: " + ", ".join(result["pending"]))
    if approval_path is None:
        raise ValueError("a frozen profile requires a separate approval record")
    approvals, _ = load(approval_path)
    for key in ("profile_id", "version", "profile_sha256"):
        if approvals.get(key) != result[key]:
            raise ValueError(f"approval record {key} does not match the exact profile")
    for key in ("council_review", "owner_approval"):
        record = obj(approvals.get(key), key)
        option(record.get("decision"), ("approve",), f"{key}.decision")
        label(record.get("evidence_id"), f"{key}.evidence_id")
    result["lock"] = "VERIFIED_RECORD"
    return result


def check(path, approval_path=None):
    """Verify structure, exact bytes and recorded approvals for the profile."""
    profile, digest = load(path)
    return verify_record(profile, digest, approval_path)


def compare(left, right, approval_path):
    profile, left_digest = load(left)
    _, right_digest = load(right)
    if left_digest != right_digest:
        raise ValueError("profile ID, version, and SHA-256 must match for a frozen-profile comparison")
    result = verify_record(profile, left_digest, approval_path)
    if result["lock"] != "VERIFIED_RECORD":
        raise ValueError("a comparison requires an approved frozen profile")
    return {**result, "comparison": "SAME_PROFILE"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="command", required=True)
    checker = modes.add_parser("check")
    checker.add_argument("profile", type=Path)
    checker.add_argument("--approval", type=Path)
    comparator = modes.add_parser("compare")
    comparator.add_argument("left", type=Path)
    comparator.add_argument("right", type=Path)
    comparator.add_argument("--approval", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = check(args.profile, args.approval) if args.command == "check" else compare(
            args.left, args.right, args.approval,
        )
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
