"""Synthetic provenance tests for an optional result-quality review record."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_review import QUALITY_SLOTS, descriptor


SCRIPT = Path(__file__).with_name("agent_review.py")


class ResultQualityRecords(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.record = self.folder / "review.json"
        self.deliverable = self.write("analysis.txt", "Finished synthetic analysis, version 1.")
        self.source = self.write("source.csv", "observation,value\n1,2\n")
        self.first = self.write("lead-first.md", "The result appears limited to the observed cases.")
        self.replies = {slot: self.write(f"{slot}.md", f"{slot}: fixture-specific reading.") for slot in QUALITY_SLOTS}

    def write(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf8")
        return path

    def cli(self, *args, exit_code=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)], cwd=self.folder, capture_output=True, text=True,
            check=False,
        )
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def plan(self, *extra, mode="INDEPENDENT"):
        return self.cli(
            "quality-plan", "--deliverable", self.deliverable, "--version", "v1", "--scope", "Sample result",
            "--source", self.source, "--creator-run", "creator-1", "--mode", mode, "--out", self.record, *extra,
        )

    def seal(self, exit_code=0):
        return self.cli(
            "quality-seal", self.record, "--lead-run", "run-lead", "--first-read", self.first,
            "--deliverable-only", exit_code=exit_code,
        )

    def finish(self, slots, *extra, shared=False, exit_code=0):
        arguments = ["quality-finish", self.record]
        for slot in slots:
            arguments.extend(["--reply", slot, "same-run" if shared else f"run-{slot}", self.replies[slot]])
        if "lead" in slots:
            arguments.extend(["--report", self.replies["lead"]])
        return self.cli(*arguments, *extra, exit_code=exit_code)

    def full_review(self):
        plan = self.plan()
        self.assertEqual([plan["runs"][slot]["role"] for slot in QUALITY_SLOTS],
                         [f"research_quality_{slot}" for slot in QUALITY_SLOTS])
        self.assertEqual(self.seal()["status"], "PARTIAL")
        self.assertEqual(self.finish(QUALITY_SLOTS[:-1], "--lead-saw-findings")["status"], "PARTIAL")
        self.assertEqual(self.finish(("lead",))["status"], "FINAL")

    def test_complete_record_preserves_lead_reads_and_reviewed_inputs(self):
        self.full_review()
        result = self.cli("quality-check", self.record)
        self.assertEqual(result["status"], "FINAL")
        self.assertEqual((result["version"], result["scope"]), ("v1", "Sample result"))
        record = json.loads(self.record.read_text(encoding="utf8"))
        self.assertEqual(record["lead_first"]["reply"], descriptor(self.first))
        self.assertEqual(record["lead_first"]["run_id"], record["runs"]["lead"]["run_id"])
        self.assertEqual(record["report"], descriptor(self.replies["lead"]))
        self.assertEqual(record["sources"], [descriptor(self.source)])
        self.assertEqual(self.deliverable.read_text(encoding="utf8"), "Finished synthetic analysis, version 1.")

    def test_altered_first_reply_or_registered_source_blocks_a_final_label(self):
        self.full_review()
        original_first = self.first.read_bytes()
        self.first.write_text("Replaced after handoff.", encoding="utf8")
        result = self.cli("quality-check", self.record, exit_code=1)
        self.assertEqual(result["status"], "INVALID")
        self.assertIn("lead first reading", " ".join(result["issues"]))
        self.first.write_bytes(original_first)
        original_deliverable = self.deliverable.read_bytes()
        self.deliverable.write_text("Version 1 with a new conclusion.", encoding="utf8")
        self.assertIn("SHA-256", self.cli("quality-check", self.record, exit_code=2))
        self.deliverable.write_bytes(original_deliverable)
        self.source.unlink()
        self.assertIn(self.source.name, self.cli("quality-check", self.record, exit_code=2))

    def test_unavailable_sources_limit_scope_and_missing_role_evidence_remains_partial(self):
        self.plan("--missing-source", "Independent benchmark data")
        self.seal()
        result = self.finish(QUALITY_SLOTS[:-1], "--lead-saw-findings")
        self.assertEqual(result["status"], "PARTIAL")
        self.assertTrue(any(issue.startswith("lead:") for issue in result["issues"]))
        result = self.finish(("lead",))
        self.assertEqual(result["status"], "FINAL")
        self.assertEqual(result["unavailable_sources"], ["Independent benchmark data"])

    def test_shared_runs_and_unverified_first_reads_cannot_be_final(self):
        self.plan(mode="SHARED")
        result = self.finish(QUALITY_SLOTS, "--lead-saw-findings", shared=True)
        self.assertEqual(result["status"], "SHARED")
        self.record.unlink()
        self.plan()
        result = self.finish(QUALITY_SLOTS, "--lead-saw-findings")
        self.assertEqual(result["status"], "PARTIAL")
        self.assertIn("first reading", " ".join(result["issues"]))
        self.assertIn("before", self.seal(exit_code=2))

    def test_reused_runs_or_copied_replies_cannot_complete_an_independent_review(self):
        self.plan()
        self.seal()
        self.assertIn("distinct actual runs", self.finish(QUALITY_SLOTS, shared=True, exit_code=2))
        self.replies["literature"].write_bytes(self.replies["findings"].read_bytes())
        self.assertIn("separate original content", self.finish(QUALITY_SLOTS, exit_code=2))
        record = json.loads(self.record.read_text(encoding="utf8"))
        self.assertFalse(record["runs"]["findings"]["reply"])

    def test_lead_identity_and_original_seal_cannot_be_substituted(self):
        self.plan()
        self.seal()
        result = self.cli(
            "quality-finish", self.record, "--reply", "lead", "creator-1", self.replies["lead"], exit_code=2,
        )
        self.assertIn("same lead run", result)
        self.assertIn("creator and review lead", result)
        self.first.write_text("A plausible replacement reading.", encoding="utf8")
        self.assertIn("original sealed lead reading", self.seal(exit_code=2))


if __name__ == "__main__":
    unittest.main()
