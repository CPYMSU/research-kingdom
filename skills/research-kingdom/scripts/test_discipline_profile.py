import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from discipline_profile import audit_profile, check, compare, load


def example():
    """Synthetic calibration data that exercises the format without claiming approval."""
    return {
        "profile_id": "sample-field",
        "version": "1.0",
        "status": "frozen",
        "scope": {
            "discipline": "Sample field",
            "jurisdiction": "Example jurisdiction",
            "degree_level": "Doctoral",
            "research_types": ["Comparative study"],
        },
        "sources": [
            {"id": "scope", "role": "classification", "url": "https://example.org/scope",
             "checked_on": "2026-12-02", "locator": "clause 5"},
            {"id": "study", "role": "representative_research", "url": "https://example.org/study",
             "checked_on": "2026-12-02", "locator": "figure 2"},
            {"id": "contrast", "role": "representative_research", "url": "https://example.org/contrast",
             "checked_on": "2026-12-02", "locator": "table 1"},
            {"id": "school", "role": "institution", "url": "https://example.org/school",
             "checked_on": "2026-12-02", "locator": "p. 4"},
        ],
        "criteria": [{
            "id": "SC01", "label": "Explain context-sensitive mechanisms",
            "universal": ["A05", "E07"], "source_ids": ["scope", "study"],
            "anchors": dict(zip(map(str, range(6)), (
                "No mechanism is identified", "A relationship is named",
                "A mechanism is described", "Boundary conditions are explicit",
                "Competing mechanisms are distinguished", "Evidence discriminates among alternatives",
            ))),
        }],
        "calibration": [
            {"case_id": "external-study", "source_id": "study", "relation": "external",
             "locator": "figure 2 and methods", "results": {"SC01": 3},
             "finding": "The design states an outcome boundary and leaves a rival explanation open"},
            {"case_id": "external-contrast", "source_id": "contrast", "relation": "external",
             "locator": "table 1 and discussion", "results": {"SC01": 1},
             "finding": "The study reports a relationship with limited mechanism evidence"},
        ],
    }


class DisciplineProfileTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.temp = Path(work.name)

    def write(self, name, payload):
        target = self.temp / name
        target.write_text(json.dumps(payload), encoding="utf-8")
        return target

    def approval(self, path, **fields):
        record, digest = load(path)
        return self.write("approval.json", {
            "profile_id": record["profile_id"], "version": record["version"], "profile_sha256": digest,
            "council_review": {"evidence_id": "synthetic-council", "decision": "approve"},
            "owner_approval": {"evidence_id": "synthetic-owner", "decision": "approve"},
            **fields,
        })

    def test_draft_records_missing_scope_and_calibration(self):
        path = self.write("draft.json", {"profile_id": "example", "version": "0.1", "status": "draft"})
        result = check(path)
        self.assertEqual("UNFROZEN", result["lock"])
        self.assertIn("scope.discipline", result["pending"])
        self.assertIn("calibration: external research cases", result["pending"])
        with self.assertRaisesRegex(ValueError, "draft cannot use"):
            check(path, self.approval(path))

    def test_frozen_record_checks_council_owner_and_exact_bytes(self):
        profile = example()
        path = self.write("profile.json", profile)
        with self.assertRaisesRegex(ValueError, "separate approval"):
            check(path)
        missing_approval = self.approval(path, owner_approval={"decision": "approve"})
        with self.assertRaisesRegex(ValueError, "owner_approval.evidence_id"):
            check(path, missing_approval)
        control = self.approval(path)
        same = self.write("copy.json", profile)
        self.assertEqual("SAME_PROFILE", compare(path, same, control)["comparison"])
        same.write_bytes(same.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "must match"):
            compare(path, same, control)
        with self.assertRaisesRegex(ValueError, "profile_sha256 does not match"):
            check(same, control)

    def test_institution_requirements_cannot_supply_discipline_criteria(self):
        profile = example()
        profile["criteria"][0]["source_ids"] = ["school"]
        with self.assertRaisesRegex(ValueError, "local requirement"):
            audit_profile(profile)

    def test_external_evidence_and_six_distinct_anchors_are_required(self):
        profile = example()
        for case in profile["calibration"]:
            case["results"]["SC01"] = "NE"
        path = self.write("profile.json", profile)
        with self.assertRaisesRegex(ValueError, "requires a scored external case"):
            check(path, self.approval(path))
        profile["criteria"][0]["anchors"].pop("5")
        self.assertIn("criteria.SC01.anchors.5", audit_profile(profile)["pending"])
        profile["criteria"][0]["anchors"]["5"] = profile["criteria"][0]["anchors"]["4"]
        with self.assertRaisesRegex(ValueError, "distinguish score levels"):
            audit_profile(profile)

    def test_calibration_boolean_is_not_a_number(self):
        profile = example()
        profile["calibration"][0]["results"]["SC01"] = True
        with self.assertRaisesRegex(ValueError, "must be 0–5 or NE"):
            audit_profile(profile)

    def test_duplicate_references_do_not_count_as_two_benchmark_works(self):
        profile = example()
        profile["sources"][2]["url"] = "https://example.org/study#another-section"
        path = self.write("aliased-sources.json", profile)
        with self.assertRaisesRegex(ValueError, "two distinct scored external research sources"):
            check(path, self.approval(path))


if __name__ == "__main__":
    unittest.main()
