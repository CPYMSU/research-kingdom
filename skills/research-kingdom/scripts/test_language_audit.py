"""Synthetic regression checks for the independent language rubric."""

import csv
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from audit import read_json, review
from language_audit import score_language
from statement_audit import Q_CODES, TEST_FIELDS, score_statement_validity


EXAMPLES = Path(__file__).resolve().parents[3] / "examples"
TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "language-review"


class LanguageAuditTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "review"
        shutil.copytree(EXAMPLES / "rain-garden-language", self.path)
        self.write_metadata(rubric_version="V2.3")

    def write_metadata(self, **changes):
        path = self.path / "review.json"
        meta = read_json(path)
        meta.update(changes)
        path.write_text(json.dumps(meta), encoding="utf-8")

    def update_rows(self, name, update, *, remove_fields=()):
        path = self.path / f"{name}.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            fields = [field for field in reader.fieldnames if field not in remove_fields]
            rows = list(reader)
        update(rows)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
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
        self.assertEqual(review({**record, "rubric_version": "2.4"}), {**v22, "rubric_version": "2.4"})

    def test_v23_language_without_q_columns_keeps_its_output(self):
        self.complete_synthetic_fixture()
        baseline = self.calculate()
        self.update_rows("sentences", lambda rows: None, remove_fields=(*TEST_FIELDS.values(), "q_basis"))
        self.assertEqual(self.calculate(), baseline)
        self.assertNotIn("statement_validity", baseline)
        self.assertNotIn("language_readiness", baseline)
        self.assertNotIn("base_gate", baseline["language"])

    def test_all_q_issue_codes_override_a_high_l_score_even_at_p2(self):
        self.complete_synthetic_fixture()
        self.write_metadata(rubric_version="V2.4")
        for code, unit in zip(Q_CODES, ("S3", "S3", "S2", "E1", "CL1", "S1", "S2", "S1")):
            with self.subTest(code=code, unit=unit):
                self.update_rows("issues", lambda rows: rows[0].update(dimension="Q", code=code, unit_id=unit))
                result = self.calculate()
                self.assertEqual(result["language"]["total"], 99.2)
                self.assertEqual(result["language"]["base_gate"], "PASS")
                self.assertEqual(result["language"]["gate"], "FAIL")
                self.assertEqual(result["language_readiness"], "FAIL")
                q = result["statement_validity"]
                self.assertEqual(q, score_statement_validity(self.path))
                self.assertEqual(q["gate"], "FAIL")
                self.assertEqual(q["open_issues"], ["I1"])
                self.assertEqual(q["open_issue_counts_by_code"], {key: int(key == code) for key in Q_CODES})

    def test_each_q_test_is_required_and_can_fail_independently(self):
        self.complete_synthetic_fixture()
        self.write_metadata(rubric_version="V2.4")
        self.assertEqual(self.calculate()["language_readiness"], "PASS")
        for label, field in TEST_FIELDS.items():
            with self.subTest(test=label):
                self.update_rows("sentences", lambda rows: rows[0].update({field: "UNKNOWN"}))
                result = self.calculate()
                self.assertEqual(result["language"]["base_gate"], "PASS")
                self.assertEqual(result["language_readiness"], "UNKNOWN")
                q = result["statement_validity"]
                self.assertEqual(q["sentence_tests"]["S1"][label], "UNKNOWN")
                self.assertEqual(q["sentence_coverage"], {"registered": 3, "fully_assessed": 2, "fully_passed": 2})
                self.update_rows("sentences", lambda rows: rows[0].update({field: "FAIL"}))
                q = self.calculate()["statement_validity"]
                self.assertEqual(q["gate"], "FAIL")
                self.assertEqual(q["sentence_tests"]["S1"][label], "FAIL")
                self.update_rows("sentences", lambda rows: rows[0].update({field: "PASS"}))

    def test_missing_basis_and_partial_scope_leave_q_unknown(self):
        self.complete_synthetic_fixture()
        self.write_metadata(rubric_version="V2.4")
        with self.subTest(gap="evidence"):
            def incomplete_basis(rows):
                retained = [item for item in rows[0]["q_basis"].split("|") if not item.strip().startswith("Q-T1:")]
                rows[0].update(q_t1="FAIL", q_basis=" | ".join(["Q-T1: FAIL", *retained]))

            self.update_rows("sentences", incomplete_basis)
            q = self.calculate()["statement_validity"]
            self.assertEqual(q["gate"], "UNKNOWN")
            self.assertEqual(q["sentence_tests"]["S1"]["Q-T1"], "UNKNOWN")
            self.assertEqual(q["known_failures"], [])
        with self.subTest(gap="coverage"):
            shutil.copyfile(EXAMPLES / "rain-garden-language" / "sentences.csv", self.path / "sentences.csv")
            self.write_metadata(review_scope="partial")
            q = self.calculate()["statement_validity"]
            self.assertEqual(q["gate"], "UNKNOWN")
            self.assertFalse(q["inventory_and_scope_confirmed"])
            self.assertEqual(q["sentence_coverage"]["fully_passed"], 3)
            self.assertTrue(all(count == 0 for count in q["open_issue_counts_by_code"].values()))
            self.update_rows("issues", lambda rows: rows[0].update(code="Q02", dimension="Q"))
            self.assertEqual(self.calculate()["statement_validity"]["gate"], "FAIL")

    def test_only_verified_closure_on_the_current_manuscript_releases_the_gate(self):
        self.complete_synthetic_fixture()
        self.write_metadata(rubric_version="V2.4")
        self.update_rows("issues", lambda rows: rows[0].update(dimension="Q", code="Q02", status="CLOSED"))
        self.assertEqual(self.calculate()["language_readiness"], "FAIL")

        shutil.copyfile(TEMPLATES / "revisions.csv", self.path / "revisions.csv")
        self.update_rows("revisions", lambda rows: rows.append(dict(
            revision_id="RV1", old_ids="S3-old", new_ids="S3", affected_ids="E2;CL3", action="CLARIFY",
            old_text="The results reveal a deep uncertainty.", new_text="Field performance is unknown.",
            fidelity_status="PASS", recheck_status="PASS", reviewer="Synthetic reviewer", date="2026-12-02",
        )))
        self.update_rows("issues", lambda rows: rows[0].update(
            unit_id="S3-old", verification=f"RV1: sha256={'0' * 64}; Verified revised results and related evidence.",
            reviewer="Synthetic reviewer", date="2026-12-02",
        ))
        result = self.calculate()
        self.assertEqual(result["language"]["base_gate"], "PASS")
        self.assertEqual(result["language_readiness"], "PASS")
        self.assertEqual(result["statement_validity"]["verified_closed_issues"], ["I1"])

        self.write_metadata(sha256="1" * 64)
        self.assertEqual(self.calculate()["language_readiness"], "FAIL")

    def test_q_cannot_pass_when_a_required_column_or_ledger_is_missing(self):
        self.complete_synthetic_fixture()
        self.write_metadata(rubric_version="V2.4")
        self.update_rows("sentences", lambda rows: None, remove_fields=("q_t4",))
        result = self.calculate()
        self.assertEqual(result["language"]["base_gate"], "PASS")
        self.assertEqual(result["language_readiness"], "UNKNOWN")
        self.assertEqual(result["statement_validity"]["sentence_tests"]["S1"]["Q-T4"], "UNKNOWN")

        shutil.copyfile(EXAMPLES / "rain-garden-language" / "sentences.csv", self.path / "sentences.csv")
        (self.path / "issues.csv").unlink()
        self.assertEqual(self.calculate()["statement_validity"]["gate"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
