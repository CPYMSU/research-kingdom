"""Synthetic regression cases for ELQA, not calibration against a publisher."""
import csv
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from english_quality_audit import UNIT_FIELDS, WEIGHTS, audit, digest, grade, score_counts
from english_rules import ERROR_FIELDS, RULE_VERSION, scan_units


class EnglishQualityTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.folder / "source.txt"
        self.manuscript = self.folder / "original.txt"

    def csv(self, name, fields, rows):
        with (self.folder / name).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def fixture(self, sentences, scope="FULL"):
        text = "\n".join(sentences)
        self.source.write_bytes(text.encode())
        self.manuscript.write_bytes(text.encode())
        self.meta = {"protocol": "ELQA-V1.0", "rule_version": RULE_VERSION, "work_id": "synthetic",
                     "manuscript_version": "v1", "scope": scope, "scope_description": "Test text",
                     "manuscript_sha256": digest(self.manuscript), "source_sha256": digest(self.source),
                     "language_variant": "US", "reviewer": "fixture", "review_date": "2026-01-01",
                     "model_backend": "synthetic fixture", "model_execution": "LOCAL_MODEL",
                     "inventory_verified": True, "extraction_verified": True}
        self.units = []
        cursor = 0
        for i, sentence in enumerate(sentences):
            self.units.append(dict(unit_id=f"S{i+1}", start=str(cursor), end=str(cursor+len(sentence)),
                                   locator=f"Sentence {i+1}", text=sentence, kind="INCLUDE", reason="",
                                   review_status="REVIEWED", model_run_id="synthetic-test-run"))
            cursor += len(sentence)+1
        self.errors = []
        return self

    def error(self, start, end, code="GR01", severity="P1", **kwargs):
        row = dict.fromkeys(ERROR_FIELDS, "") | dict(error_id=f"E{len(self.errors)+1}", unit_id="S1",
                  start=str(start), end=str(end), original=self.units[0]["text"][start:end],
                  code=code, severity=severity, status="CONFIRMED", origin="MODEL",
                  reason="Synthetic issue", reviewer="fixture", meaning="PRESERVED", replacement="x") | kwargs
        self.errors.append(row)
        return row

    def run_audit(self):
        (self.folder / "review.json").write_text(json.dumps(self.meta), encoding="utf-8")
        self.csv("sentences.csv", UNIT_FIELDS, self.units)
        self.csv("errors.csv", ERROR_FIELDS, self.errors)
        return audit(self.folder, self.manuscript)

    def test_perfect_inventory(self):
        result = self.fixture(["The results are clear."]).run_audit()
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["grade"], "S+")
        self.assertEqual(result["internal_language_readiness"], "MEETS_INTERNAL_TARGET")

    def test_weights_and_length_normalization(self):
        totals = dict(zip(WEIGHTS, [14, 24, 10, 8]))
        _, total = score_counts(8000, totals)
        self.assertEqual(total, Fraction(1847, 20))  # 92.35; exact rational
        self.assertEqual(score_counts(16000, {c: n*2 for c,n in totals.items()})[1], total)
        self.assertEqual(grade(Fraction(94999, 1000)), "A")
        self.assertEqual(score_counts(1, {c: 6 for c in WEIGHTS})[1], 0)

    def test_omitted_text_and_stale_version(self):
        self.fixture(["First sentence.", "Second sentence."])
        self.units.pop()
        with self.assertRaisesRegex(ValueError, "Uninventoried"):
            self.run_audit()
        self.fixture(["First sentence."])
        self.manuscript.write_text("Changed text.")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.run_audit()

    def test_pending_and_scoped(self):
        self.fixture(["The result is clear."])
        self.units[0]["review_status"] = "PENDING"
        self.assertIsNone(self.run_audit()["score"])
        result = self.fixture(["The result is clear."], "SCOPED").run_audit()
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["score_scope"], "SCOPED")
        self.assertEqual(result["internal_language_readiness"], "HOLD")

    def test_rule_candidates_must_be_adjudicated(self):
        self.fixture(["We show that that estimate is stable."])
        self.assertIsNone(self.run_audit()["score"])
        self.errors = scan_units(self.units)
        self.assertEqual(len(self.errors), 1)
        self.assertIsNone(self.run_audit()["score"])
        self.errors[0].update(status="DISMISSED", reviewer="fixture", reason="Two grammatical uses of that")
        self.assertEqual(self.run_audit()["score"], 100)

    def test_duplicate_and_optional_not_charged(self):
        self.fixture(["The results shows that the estimate is stable."])
        primary = self.error(12, 17)
        self.error(12, 17, code="VO02", severity="", status="DUPLICATE", duplicate_of=primary["error_id"])
        self.error(32, 38, code="RD01", severity="P0", status="OPTIONAL")
        result = self.run_audit()
        self.assertEqual(result["weighted_errors"], dict(zip(WEIGHTS, [1,0,0,0])))
        self.errors[1].update(status="CONFIRMED", severity="P1", duplicate_of="")
        with self.assertRaisesRegex(ValueError, "overlapping"):
            self.run_audit()

    def test_p3_and_meaning_override_high_score(self):
        text = "Association " + "word "*2000 + "ends."
        self.fixture([text])
        # Repeated-word candidates in this synthetic long sentence are deliberately dismissed.
        self.errors = scan_units(self.units)
        for row in self.errors:
            row.update(status="DISMISSED", reviewer="fixture")
        self.error(0, 11, severity="P3", meaning="REQUIRES_REVIEW")
        result = self.run_audit()
        self.assertGreater(result["score"], 95)
        self.assertEqual(result["internal_language_readiness"], "REVISE")
        self.assertEqual(len(result["meaning_review_open"]), 1)

    def test_no_penalty_for_technical_terms(self):
        result = self.fixture(["The heteroskedasticity-robust estimator uses a difference-in-differences design."]).run_audit()
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["rule_candidates"], 0)

    def test_exclusion_reason_and_context_pass(self):
        self.fixture(["The result holds.", "x = 1"])
        self.units[1].update(kind="EXCLUDE", reason="Bare formula", review_status="NA", model_run_id="")
        self.assertEqual(self.run_audit()["included_words"], 3)
        self.meta["model_execution"] = "HUMAN_CONTEXT_REVIEW"
        self.assertIsNone(self.run_audit()["score"])
        self.units[1]["reason"] = ""
        with self.assertRaisesRegex(ValueError, "exclusion needs"):
            self.run_audit()


if __name__ == "__main__":
    unittest.main()
