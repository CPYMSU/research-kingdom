"""Synthetic fixed-weight, source-binding and governance regressions."""
import copy
import json
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import research_capacity as cr


def row(key, score=95):
    out = dict(id=key, owner=cr.OWNERS[key], status="ASSESSED", score=score,
               reason="Synthetic evidenced judgment", locator="Section 2", review_ref="Fixture lead record", result_ids=[key + "-result"])
    if key in cr.SUBS:
        out.update(score=None, completed_result_verified=True,
                   components=[dict(id=k, status="ASSESSED", score=score, reason="Fixture", locator="Section 2") for k in cr.SUBS[key]])
    return out


def zero(r):
    r.update(status="ZERO", score=0, reason="Confirmed absence of this type of result", absence_verified=True, result_ids=[])
    r.pop("components", None)
    r.pop("completed_result_verified", None)


def pending(r, status="NE"):
    r.update(status=status, score=None, reason="Insufficient reviewed evidence")
    r.pop("components", None)
    r.pop("completed_result_verified", None)
    if status == "ABSTAIN":
        r["next_reviewer"] = "Alternate qualified reviewer"


class CapacityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "paper.txt"
        self.source.write_text("Synthetic manuscript", encoding="utf-8")
        self.record = dict(protocol=cr.PROTOCOL, profile=cr.PROFILE, work_id="W", version="v1", manuscript_id="W-v1",
                           source_sha256=cr.digest(self.source), scope="Entire manuscript", scope_kind="FULL",
                           dimensions=[row(k) for k in cr.WEIGHTS])

    def test_fixed_denominator_and_missing_empirical(self):
        self.assertEqual(cr.assess(self.record, self.source)["crs"], 95)
        zero(self.record["dimensions"][2])
        result = cr.assess(self.record, self.source)
        self.assertEqual(result["crs"], 76)
        self.assertEqual(result["dimensions"]["CR03"]["score"], 0)
        zero(self.record["dimensions"][3])
        self.assertEqual(cr.assess(self.record, self.source)["crs"], 61.75)
        self.assertIsNone(result["formal_crs"])

    def test_ne_and_abstain_do_not_increase_score(self):
        for state in ("NE", "ABSTAIN"):
            pending(self.record["dimensions"][2], state)
            result = cr.assess(self.record, self.source)
            self.assertIsNone(result["crs"])
            self.assertEqual(result["known_points"], 76)
            self.assertEqual(result["possible_upper_bound"], 96)
            self.assertEqual(result["reassign"], ["CR03"] if state == "ABSTAIN" else [])

    def test_missing_dimension_duplicate_and_na_rejected(self):
        for mutate in (lambda r: r["dimensions"].pop(), lambda r: r["dimensions"].append(copy.deepcopy(r["dimensions"][0])),
                       lambda r: r["dimensions"][0].update(status="N/A")):
            r = copy.deepcopy(self.record)
            mutate(r)
            with self.assertRaises(ValueError):
                cr.assess(r, self.source)

    def test_zero_requires_actual_absence(self):
        zero(self.record["dimensions"][2])
        self.record["dimensions"][2]["absence_verified"] = False
        with self.assertRaisesRegex(ValueError, "confirmed absence"):
            cr.assess(self.record, self.source)

    def test_subcriteria_fixed_and_no_fabricated_completed_results(self):
        r = self.record["dimensions"][2]
        r["components"][0]["score"] = 0
        self.assertEqual(cr.assess(self.record, self.source)["dimensions"]["CR03"]["exact_score"], "323/4")
        pending(r["components"][1])
        with self.assertRaisesRegex(ValueError, "unresolved component"):
            cr.assess(self.record, self.source)
        r["components"][1] = dict(id="ER02", status="ASSESSED", score=95, reason="Fixture", locator="Section 2")
        r["completed_result_verified"] = False
        with self.assertRaisesRegex(ValueError, "completed result"):
            cr.assess(self.record, self.source)

    def test_duplicate_result_ids_and_wrong_reviewer(self):
        r = self.record["dimensions"][1]
        r["result_ids"] *= 2
        with self.assertRaisesRegex(ValueError, "repeated result"):
            cr.assess(self.record, self.source)
        r["result_ids"] = ["one"]
        r["owner"] = "taste"
        with self.assertRaisesRegex(ValueError, "responsible institute"):
            cr.assess(self.record, self.source)

    def test_stale_source_and_partial_scope(self):
        self.record["scope_kind"] = "SCOPED"
        self.assertIsNone(cr.assess(self.record, self.source)["formal_crs"])
        self.source.write_text("Changed")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            cr.assess(self.record, self.source)

    def sealed_fixture(self):
        # Mock only the pre-existing institute verifier boundary; no claim of actual independent runs.
        plan = self.root / "plan.json"
        plan.write_text(json.dumps(dict(protocol="/4", **{k:self.record[k] for k in ("work_id", "version", "scope")}, source={"sha256": self.record["source_sha256"]})))
        seals = []
        for owner in set(cr.OWNERS.values()):
            judgment = self.root / (owner + "-judgment.json")
            judgment.write_text(json.dumps({"crs_rows": [r for r in self.record["dimensions"] if r["owner"] == owner]}))
            seal = self.root / (owner + "-seal.json")
            seal.write_text(json.dumps({"institute": owner, "lead_judgment": str(judgment)}))
            seals.append(seal)
        result = {"composite": {"status": "ASSESSED", "scientific_status": "PASS", "raw_score": "92", "assessed_scope": self.record["scope"]},
                  "review_execution": {"status": "INDEPENDENT_RECORDED"}}
        modules = {"institute_review": SimpleNamespace(PROTOCOL="/4", read=cr.read, check=lambda *_:result),
                   "agent_review": SimpleNamespace(quality_file=lambda path, _: (Path(path), cr.digest(path)))}
        return plan, seals, result, modules

    def test_sealed_rows_science_and_scope_gate(self):
        plan, seals, checked, modules = self.sealed_fixture()
        with patch.dict(sys.modules, modules):
            self.assertEqual(cr.assess(self.record, self.source, joint_plan=plan, seals=seals)["formal_crs"], 95)
            self.assertIsNone(cr.assess(self.record, self.source, joint_plan=plan, seals=seals[:2])["formal_crs"])
            checked["composite"]["scientific_status"] = "HOLD"
            self.assertIsNone(cr.assess(self.record, self.source, joint_plan=plan, seals=seals)["formal_crs"])
            self.record["dimensions"][0]["score"] = 99
            with self.assertRaisesRegex(ValueError, "differs from sealed"):
                cr.assess(self.record, self.source, joint_plan=plan, seals=seals)

    def test_qualification_and_exact_threshold(self):
        zero(self.record["dimensions"][2])
        r = cr.assess(self.record, self.source)
        general = dict(seat_profile="comprehensive", overall_minimum=90)
        specialist = dict(seat_profile="specialist", overall_minimum=90, dimension_minima={"CR04": 90})
        self.assertFalse(cr.qualification(r, general)["eligible"])
        r.update(status="ASSESSED", aqs={"raw_score": "92"})  # isolated synthetic policy test
        self.assertFalse(cr.qualification(r, general)["eligible"])
        self.assertTrue(cr.qualification(r, specialist)["eligible"])
        self.assertFalse(cr.qualification(r, dict(general, overall_minimum="76.0001"))["eligible"])
        self.assertTrue(cr.qualification(r, dict(general, overall_minimum=76, novelty_minimum=96))["candidate"])

    def test_strength_reports_unknown_coverage_not_zero(self):
        zero(self.record["dimensions"][2])
        r = cr.assess(self.record, self.source)
        r["status"] = "ASSESSED"
        result = cr.strength({"W": r}, {"W", "unknown-work"})
        self.assertEqual(result["CR03"]["verified_mean"], 0)
        self.assertEqual(result["CR03"]["all_work_upper_bound"], 50)
        self.assertEqual(result["CR01"]["all_work_lower_bound"], 47.5)
        self.assertEqual(result["CR01"]["verified_works"], 1)

    def test_two_score_scales_are_never_ranked_together(self):
        record = {"works": [{"work_id": "W"}, {"work_id": "X"}], "governance_protocol": cr.PROTOCOL,
                  "capacity_records": [{"record": "W", "manuscript": "paper.txt"},
                                       {"record": "X", "manuscript": "paper.txt"}]}
        reviews = {}
        for work, policy, score in (("W", None, 95), ("X", "earned-score/1", 55)):
            dimensions = [row(key, score) for key in cr.WEIGHTS]
            review = cr.assess(dict(self.record, work_id=work, dimensions=dimensions), self.source)
            reviews[work] = dict(review, status="ASSESSED", score_policy=policy)
        legacy = {"audit": SimpleNamespace(portfolio=lambda r: {"appointments": []})}
        with patch.dict(sys.modules, legacy), patch.object(cr, "read", lambda path: Path(path).name), \
                patch.object(cr, "assess", lambda work, *args, **options: reviews[work]):
            with self.assertRaisesRegex(ValueError, "different score scales"):
                cr.portfolio(record, self.root)
            reviews["W"]["score_policy"] = "earned-score/1"
            self.assertEqual(cr.portfolio(record, self.root)["capacity_ranking"], ["W", "X"])

    def test_governance_does_not_trust_old_numeric_score(self):
        # The adapter must withhold eligibility even if the submitted legacy assessment claims 100.
        old = {"works": [{"work_id": "W"}], "appointments": [{"name": "Lead", "work_id": "W", "manuscript_id": "W-v1", "assessment": {"overall_score": 100}, "qualification": {"seat_profile": "comprehensive", "overall_minimum": 90}}], "governance_protocol": cr.PROTOCOL}
        def legacy(r):
            self.assertFalse(r["appointments"][0]["assessment"]["hard_gates_passed"])
            self.assertIsNone(r["appointments"][0]["assessment"]["overall_score"])
            return {"appointments": [{"status": "hold"}]}
        with patch.dict(sys.modules, {"audit": SimpleNamespace(portfolio=legacy)}):
            result = cr.portfolio(old, self.root)
        self.assertEqual(result["capacity_ranking"], [])
        self.assertEqual(result["unresolved_capacity"], ["W"])


if __name__ == "__main__":
    unittest.main()
