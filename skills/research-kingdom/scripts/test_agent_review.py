"""Synthetic checks of the dispatch contract. Fixtures contain no real Agent work."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_review import PROFILES, QIDS, ROLES, descriptor, plan, validate


class AgentRecords(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name)

    def save(self, path, data):
        file = self.p / path
        file.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf8")
        return descriptor(file)

    def fixture(self, profile="article", readers=2):
        result = plan(profile, readers)
        result["coordinator_run"] = "synthetic-coordinator"
        source = self.save("subject.txt", "Fictional test document, section 1.")
        result["sources"] = [source]
        if profile == "comparison":
            result["sources"].append(self.save("earlier.txt", "An earlier fixture."))
        if readers:
            result["questions"] = self.save(
                "questions.json", {q: f"Synthetic prompt {q}?" for q in QIDS}
            )
            topics = ("claim", "evidence", "indicator", "mechanism", "limits", "significance")
            result["key"] = self.save(
                "key.json",
                {
                    q: {
                        "expected": "fixture",
                        "location": "sec. 1",
                        "topic": t,
                        "critical": t in {"claim", "indicator", "limits"},
                    }
                    for q, t in zip(QIDS, topics)
                },
            )
        for name, row in result["runs"].items():
            row.update(run_id="fixture-" + name, source_sha256=source["sha256"])
            if row["role"] == "research_reader":
                row.update(
                    independent=True,
                    fresh_context=True,
                    blind_inputs_only=True,
                    questions_sha256=result["questions"]["sha256"],
                    grades={q: {"score": 2, "reason": "Fixture matches sec. 1."} for q in QIDS},
                )
                row["reply"] = self.save(
                    name + ".json", {q: f"Original {name} {q} in fixture." for q in QIDS}
                )
            else:
                row["locator"] = "sec. 1"
                row["reply"] = self.save(name + ".txt", name + " inspected sec. 1 of the fixture.")
        return result

    def test_routes_and_bundled_roles(self):
        skill = Path(__file__).resolve().parents[1]
        bundled = skill / "assets" / "examples"
        checkout_examples = skill.parents[1] / "examples"
        if (checkout_examples / "rain-garden-study.md").is_file():
            for source in bundled.rglob("*"):
                if source.is_file():
                    original = checkout_examples / source.relative_to(bundled)
                    self.assertEqual(
                        source.read_text(encoding="utf8"), original.read_text(encoding="utf8")
                    )
        for role in ROLES:
            local = skill / "agents" / f"research_{role}.toml"
            self.assertIn('name = "research_' + role + '"', local.read_text(encoding="utf8"))
            checkout = skill.parents[1] / ".codex" / "agents" / local.name
            if checkout.exists():
                self.assertEqual(
                    checkout.read_text(encoding="utf8"), local.read_text(encoding="utf8")
                )
        for profile in PROFILES:
            count = int("reader" in PROFILES[profile])
            record = self.fixture(profile, count)
            self.assertEqual(validate(record, self.p)["workflow"], "COMPLETE", profile)

    def test_pending_without_work(self):
        r = plan("article")
        self.assertEqual(validate(r, self.p)["workflow"], "INCOMPLETE")
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")

    def test_all_readers_must_pass(self):
        r = self.fixture()
        r["runs"]["reader-1"]["grades"]["Q2"]["score"] = 1
        self.assertEqual(validate(r, self.p)["reader_gate"], "PASS")
        r["runs"]["reader-1"]["grades"]["Q2"]["score"] = 2
        r["runs"]["reader-1"]["grades"]["Q1"]["score"] = 1
        result = validate(r, self.p)
        self.assertEqual(result["reader_gate"], "FAIL")
        self.assertEqual(result["readers"]["reader-1"]["total"], 11)
        r["runs"]["reader-2"]["fresh_context"] = False
        self.assertEqual(validate(r, self.p)["reader_gate"], "FAIL")

    def test_reused_identity_or_reply(self):
        r = self.fixture()
        r["runs"]["reader-2"]["run_id"] = r["runs"]["reader-1"]["run_id"]
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")
        r = self.fixture()
        r["runs"]["evidence"]["reply"] = r["runs"]["methods"]["reply"]
        self.assertEqual(validate(r, self.p)["workflow"], "INCOMPLETE")

    def test_version_and_key_bindings(self):
        r = self.fixture()
        (self.p / "subject.txt").write_text("changed")
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")
        r = self.fixture()
        r["runs"]["reader-1"]["questions_sha256"] = "mismatch"
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")
        r = self.fixture()
        key = json.loads((self.p / "key.json").read_text())
        key["Q3"]["critical"] = False
        r["key"] = self.save("key.json", key)
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")

    def test_incomplete_sources_and_assessments(self):
        r = self.fixture("comparison", 1)
        r["sources"] = r["sources"][:1]
        self.assertEqual(validate(r, self.p)["workflow"], "INCOMPLETE")
        r = self.fixture("evidence", 0)
        r["runs"]["evidence"]["locator"] = "absent"
        self.assertEqual(validate(r, self.p)["workflow"], "INCOMPLETE")
        r = self.fixture()
        r["runs"]["reader-2"]["reply"] = self.save("r.json", {"Q1": "Just one answer."})
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")

    def test_no_reader_in_partial_review(self):
        with self.assertRaises(ValueError):
            plan("article", 0)
        with self.assertRaises(ValueError):
            plan("passage", 1)
        r = self.fixture("passage", 0)
        self.assertIsNone(validate(r, self.p)["reader_gate"])


if __name__ == "__main__":
    unittest.main()
