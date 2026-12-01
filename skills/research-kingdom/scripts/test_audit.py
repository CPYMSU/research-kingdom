"""Regression checks for the scoring and evidence boundaries."""

from decimal import Decimal
import unittest

from audit import CORE_PROPOSITION, DEFENSE, DOCUMENT_CRITERIA, GRADE_MINIMA, NOVELTY, VISUAL, portfolio, review


def observation(score):
    return {"score": score, "location": "p. 2, Table 1", "reason": "Verified for this test."}


def complete_review(score):
    return {
        "review_depth": "R1",
        "criteria": {key: observation(score) for key in DOCUMENT_CRITERIA},
        "visuals": {"status": "inspected", "criteria": {key: observation(score) for key in VISUAL}},
    }


def event(status, manuscript, *, verified=True):
    return {
        "status": status,
        "manuscript_id": manuscript,
        "evidence": {"reference": f"Source: {status} for {manuscript}", "verified": verified},
    }


class ReviewTests(unittest.TestCase):
    def test_grade_uses_exact_total_and_gates_remain_independent(self):
        for grade, minimum in enumerate(GRADE_MINIMA, start=1):
            with self.subTest(minimum=minimum):
                self.assertEqual(review(complete_review(minimum))["academic"]["grade"], grade)

        record = complete_review(Decimal("94.99999999999999999999999999999"))
        record["gates"] = {"G1": {"status": "hold", "reason": "Missing source log."}}
        result = review(record)
        self.assertEqual(result["academic"]["grade"], 2)
        self.assertEqual(result["academic"]["score"], 95)
        self.assertEqual(result["academic"]["raw_score"], "94.99999999999999999999999999999")
        self.assertEqual(result["gates"]["G1"]["status"], "hold")

    def test_review_depth_and_incomplete_evidence(self):
        record = complete_review(100)
        record["review_depth"] = "R0"
        academic = review(record)["academic"]
        self.assertEqual(academic["partial_score"], 100)
        self.assertIsNone(academic["grade"])

        record["review_depth"] = "R1"
        record["criteria"]["A01"] = observation(0)
        record["visuals"]["criteria"]["V01"] = None
        result = review(record)
        self.assertIsNone(result["academic"]["criteria"]["A06"])
        self.assertIsNone(result["academic"]["score"])
        self.assertEqual(result["academic"]["assessed_weight"], 90)
        self.assertEqual(result["academic"]["weighted_points"], 65)
        self.assertEqual(result["academic"]["partial_score"], 65)
        self.assertEqual(result["visuals"]["assessed_weight"], 75)

    def test_scored_criteria_require_locations_and_visual_inspection(self):
        record = complete_review(100)
        record["visuals"]["status"] = "not_inspected"
        with self.assertRaisesRegex(ValueError, "inspected"):
            review(record)

        record["visuals"]["status"] = "inspected"
        record["criteria"]["A02"] = {"score": 81, "reason": "Missing locator."}
        with self.assertRaisesRegex(ValueError, "A02.location"):
            review(record)

    def test_defense_uses_weighted_five_point_scale(self):
        record = {
            "review_depth": "R0",
            "defense": {"criteria": {key: observation(4) for key in DEFENSE}},
        }
        self.assertEqual(review(record)["defense"]["score"], 80)
        record["defense"]["criteria"]["E01"]["score"] = Decimal("4.5")
        with self.assertRaisesRegex(ValueError, "integer"):
            review(record)

    def test_current_novelty_derives_a02_and_checks_exact_threshold(self):
        record = complete_review(100)
        record["rubric_version"] = "2.1"
        del record["criteria"]["A02"]
        record["novelty"] = {
            "criteria": {key: observation(Decimal("79.99")) for key in NOVELTY},
            "comparators": [{"reference": "Synthetic comparator", "location": "p. 2, Section 1"}],
            "minimum_score": 80,
        }
        record["defense"] = {"criteria": {key: observation(4) for key in DEFENSE}}

        result = review(record)
        self.assertEqual(result["novelty"]["score"], 80)
        self.assertEqual(result["novelty"]["raw_score"], "79.99")
        self.assertEqual(result["novelty"]["grade"], 5)
        self.assertEqual(result["novelty"]["gate"]["status"], "fail")
        self.assertEqual(result["academic"]["raw_score"], "95.998")
        self.assertEqual(result["academic"]["criteria"]["A02"]["score"], 80)
        self.assertEqual(result["defense"]["criteria"]["E06"]["score"], 4)

        record["novelty"]["criteria"]["N05"] = None
        result = review(record)
        self.assertEqual(result["novelty"]["assessed_weight"], 90)
        self.assertEqual(result["novelty"]["gate"]["status"], "hold")
        self.assertIsNone(result["academic"]["criteria"]["A02"])
        self.assertEqual(result["academic"]["assessed_weight"], 80)
        self.assertIsNone(result["academic"]["score"])

    def test_current_records_require_explicit_novelty_source_and_forbid_direct_a02(self):
        record = complete_review(90)
        self.assertEqual(review(record)["academic"]["score"], 90)
        record["rubric_version"] = "2.1"
        with self.assertRaisesRegex(ValueError, "A02"):
            review(record)
        record["criteria"].pop("A02")
        record["novelty"] = {"criteria": {"N01": observation(90)}}
        with self.assertRaisesRegex(ValueError, "novelty.comparators"):
            review(record)

    def test_v22_core_proposition_preserves_v21_scores(self):
        record = complete_review(90)
        record["rubric_version"] = "2.1"
        del record["criteria"]["A02"]
        record["novelty"] = {
            "criteria": {key: observation(84) for key in NOVELTY},
            "comparators": [{"reference": "Synthetic comparison", "location": "p. 2"}],
        }
        record["defense"] = {"criteria": {key: observation(4) for key in DEFENSE}}
        prior = review(record)
        self.assertNotIn("core_proposition", prior)
        self.assertNotIn("core_proposition_checks", prior)
        record.update({
            "rubric_version": "2.2",
            "core_proposition": "**A synthetic claim.** Methods and evidence support it within stated bounds.\n"
                                "**The result supports a narrow decision.**",
            "core_proposition_checks": {
                key: {"status": "SUFFICIENT", "location": "p. 2", "reason": ""} for key in CORE_PROPOSITION
            },
        })
        result = review(record)
        self.assertEqual(result["rubric_version"], "2.2")
        self.assertNotIn("\n", result["core_proposition"])
        self.assertEqual(result["core_proposition_checks"]["CP01"],
                         {"status": "SUFFICIENT", "location": "p. 2", "reason": None})
        for section in ("academic", "novelty", "visuals", "defense", "gates"):
            self.assertEqual(result[section], prior[section])

    def test_v22_requires_proposition_for_full_review_or_defense(self):
        record = {"rubric_version": "2.2", "review_depth": "R1"}
        with self.assertRaisesRegex(ValueError, "core_proposition"):
            review(record)
        visual_only = {**record, "scope": "visual"}
        self.assertIsNone(review(visual_only)["core_proposition"])
        with self.assertRaisesRegex(ValueError, "core_proposition"):
            review({**visual_only, "defense": {"criteria": {}}})

        record["core_proposition"] = "**Claim.**\n\n**Implication.**"
        with self.assertRaisesRegex(ValueError, "one prose paragraph"):
            review(record)
        record["core_proposition"] = "**Claim.** Implication."
        with self.assertRaisesRegex(ValueError, "bold"):
            review(record)
        record["core_proposition"] = "**Claim.** **Implication.**"
        with self.assertRaisesRegex(ValueError, "CP01 through CP06"):
            review(record)

    def test_v22_partial_checks_require_evidence_or_reason(self):
        record = {"rubric_version": "2.2", "review_depth": "R0"}
        self.assertEqual(review(record)["core_proposition_checks"], {})
        record["core_proposition_checks"] = {"CP05": {"status": "PARTIAL"}}
        with self.assertRaisesRegex(ValueError, r"CP05\.location"):
            review(record)
        record["core_proposition_checks"]["CP05"] = {"status": "NE"}
        with self.assertRaisesRegex(ValueError, r"CP05\.reason"):
            review(record)
        record["core_proposition_checks"]["CP05"]["reason"] = "Only the abstract is available."
        self.assertEqual(review(record)["core_proposition_checks"]["CP05"]["status"], "NE")
        record["core_proposition_checks"]["CP07"] = {"status": "MISSING", "reason": "Unsupported ID."}
        with self.assertRaisesRegex(ValueError, "unsupported IDs"):
            review(record)


class PortfolioTests(unittest.TestCase):
    def test_ledger_counts_unique_works_with_independent_stage_evidence(self):
        ledger = {"works": [
            {"work_id": "one", "events": [event("active_submission", "one-v1")]},
            {"work_id": "one", "events": [event("active_submission", "one-v2"), event("withdrawn", "one-v1")]},
            {"work_id": "two", "events": [event("online_first", "two-v1"), event("issue_published", "two-v1")]},
            {"work_id": "three", "events": [event("active_submission", "three-v1"), event("accepted", "three-v1", verified=False)]},
            {"work_id": "four", "events": [event("accepted", "four-v1")]},
        ]}
        result = portfolio(ledger)
        self.assertEqual(result["counts"], {
            "unique_works": 4, "active_submissions": 1, "confirmed_submissions": 3,
            "accepted": 1, "online_first": 1, "issue_published": 1, "published": 1,
            "general": 0, "minister": 0, "county_governor": 0, "pass_guardian": 0,
        })
        self.assertEqual(result["holds"][0]["reasons"], ["evidence_unverified"])

    def test_formal_appointment_requires_approval_and_unique_work(self):
        appointment = {
            "name": "General of Testing", "kind": "general", "work_id": "a", "manuscript_id": "a-v1",
            "match_verified": True, "eligibility_verified": True, "eligibility_reference": "Review A4",
        }
        ledger = {
            "works": [{"work_id": "a", "events": [event("active_submission", "a-v1")]}],
            "appointments": [appointment],
        }
        self.assertEqual(portfolio(ledger)["appointments"][0]["reasons"], ["owner_approval_missing"])
        appointment["owner_approved"] = True
        self.assertEqual(portfolio(ledger)["counts"]["general"], 1)
        ledger["appointments"].append({**appointment, "name": "Minister of Testing", "kind": "minister"})
        with self.assertRaisesRegex(ValueError, "more than one formal seat"):
            portfolio(ledger)

    def test_territorial_level_and_withdrawn_appointment(self):
        ledger = {
            "works": [{"work_id": "a", "events": [event("accepted", "a-v1"), event("withdrawn", "a-v1")]}],
            "appointments": [{
                "name": "Evidence Pass", "kind": "pass_guardian", "level": 5,
                "work_id": "a", "manuscript_id": "a-v1", "match_verified": True,
                "eligibility_verified": True, "eligibility_reference": "Review A4", "owner_approved": True,
            }],
        }
        result = portfolio(ledger)
        self.assertEqual(result["counts"]["accepted"], 1)
        self.assertEqual(result["counts"]["confirmed_submissions"], 0)
        self.assertEqual(result["counts"]["pass_guardian"], 0)
        ledger["appointments"][0]["level"] = 6
        with self.assertRaisesRegex(ValueError, "1 to 5"):
            portfolio(ledger)

    def test_key_seat_candidate_requires_fit_and_exact_overall_minimum(self):
        appointment = {
            "name": "Minister of Testing", "kind": "minister", "work_id": "study",
            "manuscript_id": "study-v2", "match_verified": True,
            "eligibility_verified": True, "eligibility_reference": "Review C3", "owner_approved": True,
            "assessment": {
                "overall_score": 90, "overall_minimum": 90, "novelty_score": Decimal("89.999"),
                "novelty_minimum": 90, "reference": "Review C3", "hard_gates_passed": True,
            },
        }
        ledger = {"works": [{"work_id": "study"}], "appointments": [appointment]}
        result = portfolio(ledger)
        self.assertEqual(result["works"][0]["submission_rank"], "acting")
        self.assertEqual(result["appointments"][0]["status"], "candidate")
        self.assertEqual(result["counts"]["minister"], 0)

        evidence = event("active_submission", "study-v2")
        ledger["works"][0]["events"] = [{"status": evidence["status"], "work_level": True,
                                        "evidence": evidence["evidence"]}]
        result = portfolio(ledger)
        self.assertEqual(result["works"][0]["submission_rank"], "formal")
        self.assertEqual(result["appointments"][0]["status"], "candidate")
        self.assertEqual(result["appointments"][0]["reasons"],
                         ["no_confirmed_manuscript_match", "novelty_below_threshold"])

        ledger["works"][0]["events"].append(evidence)
        assessment = appointment["assessment"]
        assessment["novelty_score"] = None
        self.assertEqual(portfolio(ledger)["appointments"][0]["reasons"], ["novelty_unverified"])
        assessment["overall_score"] = Decimal("89.999")
        self.assertEqual(portfolio(ledger)["appointments"][0]["status"], "hold")
        assessment["overall_score"] = 90
        assessment["hard_gates_passed"] = False
        self.assertEqual(portfolio(ledger)["appointments"][0]["status"], "hold")
        assessment["hard_gates_passed"] = True
        appointment["match_verified"] = False
        self.assertEqual(portfolio(ledger)["appointments"][0]["status"], "hold")
        appointment["match_verified"] = True
        assessment["novelty_score"] = 90
        result = portfolio(ledger)
        self.assertEqual(result["appointments"][0]["status"], "formal")
        self.assertEqual(result["counts"]["minister"], 1)

    def test_qualified_nomination_takes_priority_before_approval(self):
        candidate = {
            "name": "Minister of Testing", "kind": "minister", "work_id": "study",
            "manuscript_id": "study-v2", "match_verified": True,
            "assessment": {
                "overall_score": 95, "overall_minimum": 85, "novelty_score": 80,
                "novelty_minimum": 85, "reference": "Review C3", "hard_gates_passed": True,
            },
        }
        qualified = {
            **candidate, "work_id": "other", "manuscript_id": "other-v1",
            "eligibility_verified": True, "eligibility_reference": "Review C4",
            "assessment": {**candidate["assessment"], "overall_score": 85, "novelty_score": 85,
                           "reference": "Review C4"},
        }
        ledger = {
            "works": [{"work_id": "study"}, {"work_id": "other"}],
            "appointments": [candidate, qualified],
        }
        result = portfolio(ledger)
        self.assertEqual(result["appointments"][0]["status"], "hold")
        self.assertIn("qualified_nomination_takes_priority", result["appointments"][0]["reasons"])
        self.assertEqual(result["counts"]["minister"], 0)

        for conflicting in (
            {**candidate, "work_id": "other", "manuscript_id": "other-v1"},
            {**candidate, "name": "Minister of Verification"},
        ):
            with self.subTest(conflicting=conflicting):
                ledger["appointments"] = [candidate, conflicting]
                results = portfolio(ledger)["appointments"]
                self.assertEqual([row["status"] for row in results], ["hold", "hold"])
                for row in results:
                    self.assertIn("candidate_assignment_conflict", row["reasons"])


if __name__ == "__main__":
    unittest.main()
