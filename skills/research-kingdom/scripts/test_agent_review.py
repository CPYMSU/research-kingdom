"""Synthetic checks of the dispatch contract. Fixtures contain no real Agent work."""

import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_review import (
    EVALUATION_POLICY, INTERPRETATION_ONLY, MK_NARRATIVE, PROFILES, QIDS, ROLES, SEVEN_DIMENSION_EVALUATION_POLICY,
    SIX_DIMENSION_EVALUATION_POLICY, descriptor, plan, validate,
)
from audit import review


class AgentRecords(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name)

    def save(self, path, data):
        file = self.p / path
        file.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf8")
        return descriptor(file)

    def fixture(self, profile="article", readers=2, narrative_profile=None, *, legacy=True,
                interpretation_only=False):
        result = plan(profile, readers, narrative_profile, legacy=legacy, interpretation_only=interpretation_only)
        result["coordinator_run"] = "synthetic-coordinator"
        source = self.save("subject.txt", "Fictional test document, section 1.")
        result["sources"] = [source]
        if profile == "comparison":
            result["sources"].append(self.save("earlier.txt", "An earlier fixture."))
        if "core_proposition" in result:
            result["core_proposition"] = {
                "source": self.save(
                    "confirmed.md",
                    "# Approved claim\n\n## Exact proposition\n\n"
                    "A fixture claim. With its reasoning. A fixture implication.\n\n"
                    "## Revision basis\n\nA different claim. With its reasoning. A fixture implication.",
                ),
                "approval": "Synthetic author approval of the locked proposition.",
            }
            if "core_proposition_status" in result:
                result["core_proposition_status"] = "APPROVED"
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
                if name == "taste_committee":
                    row["initial_reply"] = self.save("initial.txt", "Initial fixture reading of sec. 1.")
                    row["prior_exposure"] = "WITHHELD"
        if "final_review" in result:
            final = result["final_review"]
            final.update(source_sha256=source["sha256"], council_run_id=result["runs"]["council"]["run_id"])
            for group in ("checks", "claim_balance", "narrative_checks"):
                for row in final.get(group, {}).values():
                    row.update(status="PASS", locator="sec. 1", reason="Fixture finding in sec. 1.")
            if narrative_profile:
                final["boundaries_ledger"] = self.save(
                    "ledger.json",
                    {
                        "source_sha256": source["sha256"],
                        "claims": [
                            {
                                "status": "CONDITIONAL",
                                "claim": "The synthetic result applies to the trial.",
                                "locator": "sec. 1",
                                "boundary": "The trial covers the test fixture only.",
                            }
                        ],
                    },
                )
        return result

    def test_routes_and_bundled_roles(self):
        skill = Path(__file__).resolve().parents[1]
        bundled = skill / "assets" / "examples"
        checkout_examples = skill.parents[1] / "examples"
        rules = skill.parents[1] / "AGENTS.md"
        if rules.is_file() and checkout_examples.is_dir():
            bundled_rules = skill / "references" / "review-rules.md"
            bundled_text = bundled_rules.read_text(encoding="utf8")
            self.assertEqual(
                rules.read_text(encoding="utf8")
                .replace("](skills/research-kingdom/references/", "](")
                .replace("[order of work](skills/research-kingdom/SKILL.md#order-of-work)", "order of work"),
                bundled_text,
            )
            for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", bundled_text):
                if "://" not in target:
                    self.assertTrue((bundled_rules.parent / target).exists(), target)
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
        r = plan("article", legacy=True)
        self.assertEqual(validate(r, self.p)["workflow"], "INCOMPLETE")
        self.assertEqual(validate(r, self.p)["reader_gate"], "UNKNOWN")

    def test_plans_use_current_policy_and_pinned_previous_plans_still_validate(self):
        record = self.fixture("article", 0, legacy=False)
        self.assertEqual(record["evaluation_policy"], EVALUATION_POLICY)
        record.pop("framework_version")
        record.pop("core_proposition")
        for policy in (SIX_DIMENSION_EVALUATION_POLICY, SEVEN_DIMENSION_EVALUATION_POLICY):
            with self.subTest(policy=policy):
                record["evaluation_policy"] = policy
                report = validate(record, self.p)
                self.assertEqual(report["workflow"], "COMPLETE")
                self.assertEqual(report["evaluation_policy"], policy)

    def test_pinned_full_review_preserves_its_proposition_requirement(self):
        record = self.fixture("article", 0, legacy=False)
        self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "READY")
        proposition = record.pop("core_proposition")
        preflight = validate(record, self.p, inputs_only=True)
        self.assertEqual(preflight["dispatch"], "PENDING")
        self.assertIn("author's approval", " ".join(preflight["pending"]))
        self.assertEqual(validate(record, self.p)["workflow"], "INCOMPLETE")
        record["core_proposition"] = proposition
        Path(proposition["source"]["path"]).write_text("Different claim.", encoding="utf8")
        self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "PENDING")

    def test_new_full_paper_plans_allow_candidate_or_absent_propositions(self):
        source = self.save("current.txt", "Synthetic evidence and conclusion.")
        candidate = self.save("candidate.md", "Unapproved proposition about this evidence.")
        for candidate_path, status in ((None, "ABSENT"), (Path(candidate["path"]), "CANDIDATE")):
            with self.subTest(status=status):
                record = plan("article", candidate_cp=candidate_path)
                record.update(sources=[source], coordinator_run="actual-fixture-coordinator")
                self.assertEqual(record["review_mode"], INTERPRETATION_ONLY)
                self.assertEqual(record["core_proposition_status"], status)
                self.assertNotIn("approval", record["core_proposition"])
                self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "READY")
                if candidate_path:
                    record["core_proposition"]["approval"] = "Invented approval"
                    self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "PENDING")

    def test_approved_references_in_new_plans_remain_separate_and_locked(self):
        source = self.save("current.txt", "Synthetic evidence and conclusion.")
        approved = self.save("approved.md", "An approved proposition.")
        record = plan("article", confirmed_cp=Path(approved["path"]), cp_approval="fixture-author-ref")
        record.update(sources=[source], coordinator_run="actual-fixture-coordinator")
        self.assertEqual(record["core_proposition_status"], "APPROVED")
        self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "READY")
        Path(approved["path"]).write_text("A replacement.", encoding="utf-8")
        self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "PENDING")

    def test_scoped_review_can_dispatch_without_a_full_paper_proposition(self):
        record = self.fixture("methods", 0, legacy=False)
        self.assertEqual(validate(record, self.p, inputs_only=True)["dispatch"], "READY")
        self.assertEqual(validate(record, self.p)["workflow"], "COMPLETE")

    def test_interpretations_complete_without_a_weighted_academic_score(self):
        record = self.fixture("article", 0, legacy=False, interpretation_only=True)
        self.assertEqual(record["review_mode"], INTERPRETATION_ONLY)
        self.assertEqual(validate(record, self.p)["workflow"], "COMPLETE")
        self.save("interpretations.json", record)
        with self.assertRaisesRegex(ValueError, "institute lead's judgment"):
            review({"framework_version": "2.6", "rubric_version": "2.5", "review_depth": "R1"},
                   agent_record=self.p / "interpretations.json")
        with self.assertRaisesRegex(ValueError, "current review plan"):
            plan("article", legacy=True, interpretation_only=True)

    def test_pinned_weighted_grade_requires_dispatch_of_the_same_paper_and_proposition(self):
        plan_record = self.fixture("article", 0, legacy=False)
        agent_record = self.p / "article.json"
        agent_record.write_text(json.dumps(plan_record), encoding="utf8")
        criterion = {"score": 80, "location": "sec. 1", "reason": "Fixture support."}
        scoring_record = {
            "framework_version": "2.6",
            "rubric_version": "2.5",
            "review_depth": "R1",
            "sha256": plan_record["sources"][0]["sha256"],
            "core_proposition_sha256": plan_record["core_proposition"]["source"]["sha256"],
            "core_proposition": "**A fixture claim.** With its reasoning. **A fixture implication.**",
            "core_proposition_checks": {
                f"CP{i:02d}": {"status": "SUFFICIENT", "location": "sec. 1"} for i in range(1, 7)
            },
            "criteria": {name: criterion for name in ("A01", "A03", "A04", "A05")},
            "novelty": {"criteria": {f"N{i:02d}": criterion for i in range(1, 6)},
                        "comparators": [{"reference": "Fixture source", "location": "sec. 1"}]},
            "visuals": {"status": "inspected", "criteria": {f"V{i:02d}": criterion for i in range(1, 6)}},
        }
        self.assertIsNone(review(scoring_record)["academic"]["grade"])
        assessed = review(scoring_record, agent_record=agent_record)
        self.assertEqual(assessed["dispatch_verification"]["status"], "COMPLETE")
        self.assertEqual(assessed["academic"]["score"], 80)
        approved_text = scoring_record["core_proposition"]
        scoring_record["core_proposition"] = "**A different claim.** With its reasoning. **A fixture implication.**"
        self.assertIn("author-approved proposition paragraph",
                      review(scoring_record, agent_record=agent_record)["dispatch_verification"]["reason"])
        scoring_record["core_proposition"] = approved_text
        pinned = {**plan_record, "evaluation_policy": None}
        agent_record.write_text(json.dumps(pinned), encoding="utf8")
        self.assertIn("evaluation policy",
                      review(scoring_record, agent_record=agent_record)["dispatch_verification"]["reason"])
        agent_record.write_text(json.dumps(plan_record), encoding="utf8")
        scoring_record["core_proposition_sha256"] = "a different version"
        self.assertIsNone(review(scoring_record, agent_record=agent_record)["academic"]["score"])
        scoring_record.pop("framework_version")
        self.assertEqual(review(scoring_record)["academic"]["score"], 80)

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
            plan("article", 0, legacy=True)
        with self.assertRaises(ValueError):
            plan("passage", 1)
        r = self.fixture("passage", 0)
        self.assertIsNone(validate(r, self.p)["reader_gate"])

    def test_current_evaluation_uses_optional_reader_evidence(self):
        self.assertNotIn("reader-1", plan("article")["runs"])
        record = self.fixture("article", 0, legacy=False)
        result = validate(record, self.p)
        self.assertEqual(result["workflow"], "COMPLETE")
        self.assertNotIn("reader_gate", result)
        self.assertEqual(result["delivery"], "UNASSESSED")
        self.assertNotIn("final_gate", result)
        self.assertNotIn("final_review", record)
        with self.assertRaises(ValueError):
            validate(record, self.p, require_final=True)
        record = self.fixture("article", 1, legacy=False)
        record["runs"]["reader-1"]["grades"]["Q1"]["score"] = 0
        result = validate(record, self.p)
        self.assertEqual(result["readers"]["reader-1"]["total"], 10)
        self.assertNotIn("reader_gate", result)

    def test_committee_keeps_the_initial_note_separate_from_its_final_judgment(self):
        record = self.fixture("scholarly-taste", 0)
        self.assertEqual(validate(record, self.p)["workflow"], "COMPLETE")
        committee = record["runs"]["taste_committee"]
        committee["initial_reply"] = committee["reply"]
        self.assertEqual(validate(record, self.p)["workflow"], "INCOMPLETE")

    def test_final_review_requires_current_council_and_reader(self):
        record = self.fixture()
        self.assertEqual(validate(record, self.p, require_final=True)["final_gate"], "PASS")
        record["runs"]["reader-1"]["grades"]["Q1"]["score"] = 1
        result = validate(record, self.p)
        self.assertEqual(result["final_gate"], "FAIL")
        self.assertEqual(result["final_checks"]["comprehension"], "FAIL")
        record["runs"]["reader-1"]["fresh_context"] = False
        self.assertEqual(validate(record, self.p)["final_gate"], "UNKNOWN")
        record = self.fixture()
        record["final_review"]["council_run_id"] = "unrelated-run"
        self.assertEqual(validate(record, self.p)["final_gate"], "UNKNOWN")
        record = self.fixture()
        record["final_review"]["source_sha256"] = "previous-draft"
        self.assertEqual(validate(record, self.p)["final_gate"], "UNKNOWN")

    def test_existing_records_keep_their_original_workflow(self):
        record = self.fixture()
        del record["final_review"]
        original = validate(record, self.p)
        self.assertNotIn("final_gate", original)
        self.assertEqual(original["workflow"], "COMPLETE")
        required = validate(record, self.p, require_final=True)
        self.assertEqual(required["final_gate"], "UNKNOWN")
        self.assertEqual(required["workflow"], "INCOMPLETE")

    def test_equal_treatment_of_opposite_claim_defects(self):
        for direction in ("overclaiming", "underclaiming"):
            with self.subTest(direction=direction):
                record = self.fixture()
                record["final_review"]["claim_balance"][direction].update(
                    status="FAIL", next_action="Match the central claim to the evidence."
                )
                result = validate(record, self.p)
                self.assertEqual(result["reader_gate"], "PASS")
                self.assertEqual(result["claim_balance"][direction], "FAIL")
                self.assertEqual(result["final_gate"], "FAIL")

    def test_mk_profile_requires_anchors_and_ledger_for_this_draft(self):
        general = self.fixture()
        self.assertEqual(
            validate(general, self.p, require_narrative=MK_NARRATIVE)["final_gate"], "UNKNOWN"
        )
        strict = self.fixture(narrative_profile=MK_NARRATIVE)
        self.assertEqual(
            validate(strict, self.p, require_narrative=MK_NARRATIVE)["final_gate"], "PASS"
        )
        strict["final_review"]["narrative_checks"]["discussion"].update(
            status="FAIL", next_action="Close the paragraph on a supported implication."
        )
        self.assertEqual(validate(strict, self.p)["final_gate"], "FAIL")
        strict = self.fixture(narrative_profile=MK_NARRATIVE)
        ledger_path = self.p / "ledger.json"
        ledger = json.loads(ledger_path.read_text(encoding="utf8"))
        ledger["source_sha256"] = "previous-draft"
        strict["final_review"]["boundaries_ledger"] = self.save(ledger_path.name, ledger)
        self.assertEqual(validate(strict, self.p)["final_gate"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
