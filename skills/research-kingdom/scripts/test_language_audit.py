"""Synthetic regression checks for the independent language rubric."""

import csv
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from agent_review import EVALUATION_POLICY, SIX_DIMENSION_EVALUATION_POLICY, SEVEN_DIMENSION_EVALUATION_POLICY
from audit import read_json, review
from language_audit import score_language
from statement_audit import Q_CODES, TEST_FIELDS, score_statement_validity


EXAMPLES = Path(__file__).resolve().parents[1] / "assets" / "examples"
TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "language-review"


class LanguageAuditTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "review"
        shutil.copytree(EXAMPLES / "rain-garden-language", self.path)
        self.write_metadata(rubric_version="V2.3", language_rubric_version="L-V1.0")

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

    def complete_synthetic_agent_fixture(self):
        self.complete_synthetic_fixture()
        self.write_metadata(
            rubric_version="V2.4", language_rubric_version="L-V1.1",
            sha256="a1" * 32, reader_kind="AGENT", reader_isolated="PASS",
            reader_agent="Synthetic reader fixture", reader_run_id="fixture-only",
            reader_manuscript_sha256="A1" * 32,
        )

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

    def test_current_template_and_worked_excerpt_leave_independent_reader_unverified(self):
        for path, version in ((TEMPLATES, "V2.5"), (EXAMPLES / "rain-garden-language", "V2.4")):
            with self.subTest(path=path):
                result = score_language(path, read_json)
                self.assertEqual(result["rule_version"], version)
                self.assertEqual(result["language_version"], "L-V1.1")
                self.assertEqual(result["structural_errors"], [])
                self.assertIsNone(result["language"]["reader_total"])
                self.assertEqual(result["language"]["reader_test"]["gate"], "UNKNOWN")
                self.assertEqual(result["language"]["reader_test"]["required_kind"], "AGENT")
                self.assertEqual(result["statement_validity"]["gate"], "UNKNOWN")
                self.assertEqual(result["language_readiness"], "UNKNOWN")

    def test_v25_l_and_q_pass_cannot_cover_missing_w(self):
        self.complete_synthetic_agent_fixture()
        self.write_metadata(rubric_version="V2.5")
        result = self.calculate()
        self.assertEqual(result["language"]["base_gate"], "PASS")
        self.assertEqual(result["statement_validity"]["gate"], "PASS")
        self.assertEqual(result["narrative"]["gate"], "UNKNOWN")
        self.assertEqual(result["text_acceptance"], "UNKNOWN")

    def test_current_language_observations_work_without_legacy_worksheets(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        review = Path(directory.name)
        template = TEMPLATES.parent / "evaluation" / "review.json"
        record = read_json(template)
        self.assertEqual(record["evaluation_policy"], EVALUATION_POLICY)
        record["language_diagnostics"] = {
            "scope": "Representative abstract and discussion passages",
            "criteria": {
                key: {"score": 85 if key == "L03" else 70, "location": "Discussion, paragraph 2", "reason": "Fixture"}
                for key in ("L02", "L03", "L04", "L05", "L06")
            },
        }
        record["q_observations"] = [{"code": "Q03", "location": "Discussion", "finding": "Unclear inference."}]
        (review / "review.json").write_text(json.dumps(record), encoding="utf-8")
        result = score_language(review, read_json)
        self.assertEqual(result["language"]["score"], 75)
        self.assertEqual(result["language"]["assessed_weight"], 100)
        self.assertEqual(set(result["language"]["criteria"]), {"L02", "L03", "L04", "L05", "L06"})
        self.assertEqual(result["statement_validity"]["observations"][0]["code"], "Q03")
        self.assertNotIn("gate", result["language"])
        self.assertNotIn("text_acceptance", result)
        self.assertNotIn("language_readiness", result)
        del record["language_diagnostics"]["criteria"]["L06"]
        (review / "review.json").write_text(json.dumps(record), encoding="utf-8")
        partial = score_language(review, read_json)["language"]
        self.assertIsNone(partial["score"])
        self.assertEqual(partial["partial_score"], 65.67)
        self.assertEqual(partial["assessed_weight"], 86.67)
        self.assertEqual(partial["unscored_weight"], 13.33)

    def test_retired_dimensions_only_score_under_pinned_earlier_policies(self):
        criteria = {
            key: {"score": 20 if key == "L01" else 70, "location": "Paragraph 2", "reason": "Fixture"}
            for key in ("L01", "L02", "L03", "L04", "L05", "L06", "L07")
        }
        criteria["L03"]["score"] = 85
        self.write_metadata(
            rubric_version="V2.5", evaluation_policy=EVALUATION_POLICY,
            language_diagnostics={"scope": "Paragraph 2", "criteria": criteria},
        )
        with self.assertRaisesRegex(ValueError, f"L01, L07 retired under {EVALUATION_POLICY}"):
            self.calculate()

        self.write_metadata(evaluation_policy=SIX_DIMENSION_EVALUATION_POLICY)
        with self.assertRaisesRegex(ValueError, f"L01 retired under {SIX_DIMENSION_EVALUATION_POLICY}"):
            self.calculate()

        six_criteria = {key: entry for key, entry in criteria.items() if key != "L01"}
        self.write_metadata(language_diagnostics={"scope": "Paragraph 2", "criteria": six_criteria})
        result = self.calculate()
        self.assertEqual(result["evaluation_policy"], SIX_DIMENSION_EVALUATION_POLICY)
        self.assertEqual(result["language"]["score"], 74.41)
        self.assertEqual(result["language"]["criteria"]["L07"]["score"], 70)

        self.write_metadata(
            evaluation_policy=SEVEN_DIMENSION_EVALUATION_POLICY,
            language_diagnostics={"scope": "Paragraph 2", "criteria": criteria},
        )
        result = self.calculate()
        self.assertEqual(result["evaluation_policy"], SEVEN_DIMENSION_EVALUATION_POLICY)
        self.assertEqual(result["language"]["score"], 66.25)
        self.assertEqual(result["language"]["criteria"]["L01"]["score"], 20)

    def test_v25_confirmed_omission_blocks_passing_l_and_q(self):
        self.complete_synthetic_agent_fixture()
        draft = self.path / "draft.txt"
        draft.write_text("Synthetic draft with a missing required finding.", encoding="utf-8")
        digest = hashlib.sha256(draft.read_bytes()).hexdigest()

        def rows(name, data):
            with (TEMPLATES / f"{name}.csv").open(encoding="utf-8") as template:
                fields = next(csv.reader(template))
            path = self.path / f"{name}.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(data)
            return hashlib.sha256(path.read_bytes()).hexdigest()

        ledger_hash = rows("claims_boundaries_ledger", [{
            "ledger_id": "CB1", "branch_ids": "B1", "cp_ids": "CP03", "role": "FACT",
            "importance": "REQUIRED", "importance_basis": "Primary measured comparison",
            "source_ids": "EV1", "source_location": "Results Table 1", "evidence_type": "D",
            "verification": "VERIFIED", "depth": "R2", "exact_result": "Mean difference −3.5 L",
            "conditions": "Four trials in the bench apparatus",
            "upper_bound": "The recorded paired values in the apparatus",
            "minimum_informative_claim": "State the measured comparison and the trial scope",
            "required_locations": "Abstract result",
        }])
        rows("issues", [{
            "issue_id": "I1", "dimension": "W", "code": "W06", "severity": "P0",
            "direction": "UNDER", "status": "OPEN", "verification": "Read the entire abstract",
            "reviewer": "Fixture reviewer", "date": "2026-12-02", "ledger_id": "CB1",
            "expected_location": "Abstract result",
        }])
        rows("narrative_gates", [{
            "gate_id": "W06", "unit_id": "W06-abstract", "ledger_ids": "CB1", "issue_id": "I1",
            "required_location": "Abstract result", "status": "FAIL",
            "basis": "The abstract omits the measured 3.5 L comparison.",
            "reviewer": "Fixture reviewer", "date": "2026-12-02",
            "lower_bound": "FAIL", "upper_bound": "PASS",
        }])
        self.write_metadata(
            rubric_version="V2.5", manuscript_path=draft.name, sha256=digest,
            reader_manuscript_sha256=digest, narrative={
                "version": "W-V1.0", "mode": "REVIEW_ONLY", "ledger_version": "fixture",
                "manuscript_sha256": digest, "ledger_manuscript_sha256": digest,
                "ledger_sha256": ledger_hash, "ledger_rows": 1,
                "auditor_run": "fixture-auditor", "auditor_date": "2026-12-02",
                "gatekeeper_run": "fixture-council", "gatekeeper_independent": "PASS",
            },
        )
        result = self.calculate()
        self.assertEqual(result["language"]["base_gate"], "PASS")
        self.assertEqual(result["statement_validity"]["gate"], "PASS")
        self.assertEqual(result["narrative"]["checks"]["W06"], "FAIL")
        self.assertEqual(result["text_acceptance"], "FAIL")

    def test_agent_reader_requires_eleven_points_and_full_credit_on_critical_questions(self):
        self.complete_synthetic_agent_fixture()
        for question, score, total, gate in (
            ("Q2", "1", 11, "PASS"), ("Q1", "1", 11, "FAIL"), ("Q2", "0", 10, "FAIL"),
        ):
            with self.subTest(question=question, score=score):
                def update_scores(rows):
                    for row in rows:
                        row["score"] = score if row["question_id"] == question else "2"

                self.update_rows("reader_test", update_scores)
                result = self.calculate()
                language = result["language"]
                self.assertEqual(result["structural_errors"], [])
                self.assertEqual(language["reader_total"], total)
                self.assertEqual(language["recorded_reader_total"], total)
                self.assertEqual(language["reader_scores"][question], int(score))
                self.assertEqual(language["base_gate"], gate)
                self.assertEqual(result["language_readiness"], gate)
                self.assertEqual(result["statement_validity"], score_statement_validity(self.path))
                self.assertEqual(result["statement_validity"]["gate"], "PASS")
                self.assertEqual(language["reader_test"], {
                    "gate": gate, "required_kind": "AGENT", "kind": "AGENT",
                    "agent": "Synthetic reader fixture", "run_id": "fixture-only", "date": "2026-12-02",
                    "evidence": "Synthetic fixture only. No actual reader or manuscript claimed.",
                    "independent": "PASS", "isolated": "PASS", "manuscript_sha256": "A1" * 32,
                    "critical_questions": ["Q1", "Q3", "Q5"], "pending": [],
                    "known_failures": result["known_failures"],
                })
                self.assertEqual(bool(result["known_failures"]), gate == "FAIL")

    def test_unverified_agent_provenance_cannot_establish_reader_failure(self):
        for field, value in (
            ("reader_kind", "AI"), ("reader_kind", "HUMAN"), ("reader_independent", "FAIL"),
            ("reader_independent", True), ("reader_isolated", "UNKNOWN"), ("reader_isolated", "YES"),
            ("reader_agent", None), ("reader_run_id", " unknown "), ("reader_date", "NE"),
            ("reader_evidence", "   "), ("reader_manuscript_sha256", "1" * 64),
            ("sha256", "invalid"),
        ):
            with self.subTest(field=field, value=value):
                self.complete_synthetic_agent_fixture()
                self.write_metadata(**{field: value})
                self.update_rows("reader_test", lambda rows: rows[0].update(score="0"))
                result = self.calculate()
                language = result["language"]
                self.assertEqual(language["recorded_reader_total"], 10)
                self.assertIsNone(language["reader_total"])
                self.assertEqual(language["reader_test"]["gate"], "UNKNOWN")
                self.assertEqual(language["reader_test"]["known_failures"], [])
                self.assertEqual(result["known_failures"], [])
                self.assertEqual(language["base_gate"], "UNKNOWN")
                self.assertEqual(result["language_readiness"], "UNKNOWN")

    def test_incomplete_agent_reader_worksheet_cannot_establish_reader_failure(self):
        for update in (
            lambda rows: rows.pop(),
            lambda rows: rows.append(rows[0]),
            lambda rows: rows[1].update(critical="yes"),
            lambda rows: rows[2].update(critical="NO"),
            lambda rows: rows[1].update(score="NE"),
            lambda rows: rows[1].update(score="3"),
            lambda rows: rows[1].update(actual_answer="N/A"),
            lambda rows: rows[1].update(reason=" unknown "),
        ):
            self.complete_synthetic_agent_fixture()
            self.update_rows("reader_test", lambda rows: rows[0].update(score="0"))
            self.update_rows("reader_test", update)
            result = self.calculate()
            language = result["language"]
            self.assertIsNone(language["reader_total"])
            self.assertEqual(language["reader_test"]["gate"], "UNKNOWN")
            self.assertEqual(language["reader_test"]["known_failures"], [])
            self.assertEqual(result["known_failures"], [])
            self.assertEqual(result["language_readiness"], "UNKNOWN")

    def test_agent_reader_cannot_override_statement_validity(self):
        self.complete_synthetic_agent_fixture()
        self.update_rows("issues", lambda rows: rows[0].update(dimension="Q", code="Q02", unit_id="S3"))
        result = self.calculate()
        self.assertEqual(result["language"]["reader_test"]["gate"], "PASS")
        self.assertEqual(result["language"]["base_gate"], "PASS")
        self.assertEqual(result["statement_validity"]["gate"], "FAIL")
        self.assertEqual(result["language_readiness"], "FAIL")

    def test_incompatible_versions_do_not_certify_a_reader(self):
        self.complete_synthetic_agent_fixture()
        self.write_metadata(rubric_version="V2.3")
        result = self.calculate()
        self.assertTrue(result["structural_errors"])
        self.assertEqual(result["language"]["gate"], "UNKNOWN")
        self.assertIsNone(result["language"]["reader_total"])

        self.write_metadata(rubric_version="V2.4", language_rubric_version="L-V1.2")
        result = self.calculate()
        self.assertTrue(result["structural_errors"])
        self.assertEqual(result["language"]["reader_test"]["gate"], "UNKNOWN")
        self.assertEqual(result["language_readiness"], "UNKNOWN")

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
        self.assertNotIn("reader_test", baseline["language"])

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
        result = self.calculate()
        self.assertEqual(result["language_readiness"], "PASS")
        self.assertEqual(result["language"]["reader_test"]["gate"], "PASS")
        self.assertEqual(result["language"]["reader_test"]["required_kind"], "HUMAN")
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
