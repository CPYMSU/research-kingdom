"""Synthetic regression checks for the independent language rubric."""

import csv
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from audit import read_json, review
from language_audit import score_language


EXAMPLES = Path(__file__).resolve().parents[3] / "examples"


class LanguageAuditTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "review"
        shutil.copytree(EXAMPLES / "rain-garden-language", self.path)

    def write_metadata(self, **changes):
        path = self.path / "review.json"
        meta = read_json(path)
        meta.update(changes)
        path.write_text(json.dumps(meta), encoding="utf-8")

    def update_rows(self, name, update):
        path = self.path / f"{name}.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            fields = reader.fieldnames
            rows = list(reader)
        update(rows)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def complete_synthetic_fixture(self):
        self.write_metadata(
            sha256="0" * 64, date="2026-12-02", review_scope="full_document",
            inventory_verified="PASS", full_scope_verified="PASS", cp_trace_verified="PASS",
            fidelity_verified="PASS", cross_document_verified="PASS",
            reader_kind="HUMAN", reader_independent="PASS", reader_date="2026-12-02",
            reader_evidence="Synthetic fixture only. No actual reader or manuscript claimed.",
        )
        self.update_rows("chapters", lambda rows: rows[0].update(task_status="PASS"))

        def score_synthetic_answers(rows):
            for row in rows:
                row.update(actual_answer=row["expected_answer"], score="2", reason="Synthetic fixture.")

        self.update_rows("reader_test", score_synthetic_answers)

    def calculate(self):
        return score_language(self.path, read_json)

    def test_partial_example_and_confirmed_coverage(self):
        language = self.calculate()["language"]
        self.assertEqual(language["recorded_total"], 99.2)
        self.assertIsNone(language["total"])
        self.assertEqual(language["gate"], "UNKNOWN")

        self.complete_synthetic_fixture()
        result = self.calculate()
        self.assertEqual(result["structural_errors"], [])
        self.assertEqual(result["language"]["total"], 99.2)
        self.assertEqual(result["language"]["raw_total"], "595/6")
        self.assertEqual(result["language"]["gate"], "PASS")

    def test_ai_results_do_not_certify_human_reading(self):
        self.complete_synthetic_fixture()
        self.write_metadata(reader_kind="AI")
        self.update_rows("reader_test", lambda rows: rows[0].update(score="0"))
        language = self.calculate()["language"]
        self.assertEqual(language["recorded_reader_total"], 10)
        self.assertIsNone(language["reader_total"])
        self.assertEqual(language["gate"], "UNKNOWN")

    def test_critical_reader_question_and_open_defect_are_independent_gates(self):
        self.complete_synthetic_fixture()
        self.update_rows("reader_test", lambda rows: rows[0].update(score="1"))
        self.update_rows("issues", lambda rows: rows[0].update(severity="P0"))
        result = self.calculate()
        self.assertEqual(result["language"]["reader_total"], 11)
        self.assertEqual(result["language"]["open_P0_P1"], ["I1"])
        self.assertEqual(result["language"]["gate"], "FAIL")
        self.assertEqual(len(result["known_failures"]), 2)

    def test_missing_adjacency_does_not_count_as_a_fully_scored_corpus(self):
        self.complete_synthetic_fixture()
        self.write_metadata(inventory_counts={"sentences": 3, "paragraphs": 1, "chapters": 1, "links": 1, "claims": 3})
        self.update_rows("links", lambda rows: rows.pop())
        result = self.calculate()
        self.assertIsNone(result["language"]["total"])
        self.assertEqual(result["language"]["gate"], "UNKNOWN")
        self.assertTrue(any("Missing adjacency link" in reason for reason in result["pending"]))

    def test_bad_reference_cannot_pass(self):
        self.complete_synthetic_fixture()
        self.update_rows("claims", lambda rows: rows[0].update(evidence_ids="; ;"))
        self.update_rows("issues", lambda rows: rows[0].update(unit_id="unregistered"))
        result = self.calculate()
        self.assertEqual(len(result["structural_errors"]), 2)
        self.assertEqual(result["language"]["gate"], "UNKNOWN")

    def test_separate_dimension_minimum(self):
        self.complete_synthetic_fixture()
        self.update_rows("links", lambda rows: rows[0].update(L03="3", reason="Synthetic reasoning issue."))
        result = self.calculate()
        self.assertGreater(result["language"]["total"], 90)
        self.assertEqual(result["language"]["dimension_results"]["L03"]["score"], 87.5)
        self.assertEqual(result["language"]["gate"], "FAIL")

    def test_v23_keeps_academic_scores_and_core_proposition(self):
        record = read_json(EXAMPLES / "rain-garden-review.json")
        v22 = review({**record, "rubric_version": "2.2"})
        self.assertEqual(review({**record, "rubric_version": "2.3"}), {**v22, "rubric_version": "2.3"})


if __name__ == "__main__":
    unittest.main()
