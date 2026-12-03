"""Check V1.1 role coverage and the information visible at dispatch."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_review import descriptor, plan, quality_plan
from committee_review import plan as committee_plan
from personnel import COMPANION, dispatch_card, identity_card, registry


class PersonnelTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "manuscript.txt"
        self.source.write_text("Synthetic manuscript for dispatch tests.", encoding="utf-8")
        self.evidence = Path(folder.name) / "evidence.txt"
        self.evidence.write_text("Synthetic evidence.", encoding="utf-8")

    def test_registry_preserves_technical_roles_and_separates_archives(self):
        roles = registry()["roles"]
        self.assertEqual(len(roles), 29)
        for key in ("id", "agent_id", "english_name"):
            self.assertEqual(len({role[key] for role in roles}), len(roles))
        local = [role for role in roles if role["repo"] == "research-kingdom"]
        bundled = Path(__file__).resolve().parents[1] / "agents"
        self.assertEqual({path.stem for path in bundled.glob("research_*.toml")},
                         {role["agent_id"] for role in local})
        for role in roles:
            if role["status"] == "historical":
                with self.assertRaisesRegex(ValueError, "historical"):
                    identity_card(role["agent_id"], role["repo"])
            card = identity_card(role["agent_id"], role["repo"], historical=True)
            self.assertEqual(card["staff_id"], "staff:" + role["id"])
        alias = identity_card("discipline-calibration-council", COMPANION)
        self.assertEqual(alias["corresponding_role"], "research_council")
        self.assertIn("calibration-only", alias["alias_scope"])
        self.assertEqual(identity_card("core-proposition-reviewer", COMPANION)["staff_id"], "staff:AC01")

    def test_first_read_dispatch_preserves_isolation(self):
        committee = committee_plan(self.source, [self.evidence], author_brief=self.evidence)
        chair = dispatch_card(committee, "chair")
        self.assertEqual(chair["phase"], "manuscript-only first reading")
        self.assertEqual(chair["inputs"], {"sources": [descriptor(self.source)]})
        self.assertNotIn("example_reference", chair)
        theory = dispatch_card(committee, "theory")
        self.assertIn("Leonard Liang", theory["identity_card"]["display_name"])
        self.assertIn("subjective beliefs", theory["identity_card"]["specialist_responsibility"])
        self.assertEqual(theory["inputs"]["evidence"], [descriptor(self.evidence)])
        liaison = dispatch_card(committee, "liaison")
        self.assertEqual(liaison["identity_card"]["staff_id"], "staff:T09")
        quality = quality_plan([self.source], "v1", "results", sources=[self.evidence])
        lead = dispatch_card(quality, "lead")
        self.assertEqual(lead["inputs"], {"sources": [descriptor(self.source)]})
        self.assertNotIn("example_reference", lead)
        self.assertEqual(dispatch_card(quality, "concepts")["inputs"]["related_sources"],
                         [descriptor(self.evidence)])

    def test_blind_reader_never_receives_answer_key(self):
        academic = plan("article", readers=1, confirmed_cp=self.evidence, cp_approval="Fixture only")
        academic.update(sources=[descriptor(self.source)], questions=descriptor(self.evidence),
                        key={"path": "answer-key.json", "sha256": "fixture"})
        reader = dispatch_card(academic, "reader-1")
        self.assertEqual(set(reader["inputs"]), {"sources", "questions"})
        self.assertNotIn("example_reference", reader)
        self.assertEqual(dispatch_card(academic, "methods")["inputs"]["core_proposition"],
                         descriptor(self.evidence))
        academic["runs"]["methods"]["identity_card"]["technical_role"] = "research_council"
        with self.assertRaisesRegex(ValueError, "identity"):
            dispatch_card(academic, "methods")

    def test_scored_academic_council_has_manuscript_only_dispatch(self):
        academic = plan("article", confirmed_cp=self.evidence, cp_approval="Fixture only",
                        interpretation_only=True)
        academic["sources"] = [descriptor(self.source), descriptor(self.evidence)]
        initial = dispatch_card(academic, "council", first_read=True)
        self.assertEqual(initial["phase"], "manuscript-only first reading")
        self.assertEqual(initial["inputs"], {"sources": [descriptor(self.source)]})
        self.assertNotIn("example_reference", initial)
        self.assertEqual(initial["task"]["authority"], "READ_ONLY")
        synthesis = dispatch_card(academic, "council")
        self.assertEqual(synthesis["phase"], "academic synthesis")
        self.assertEqual(synthesis["inputs"]["sources"], academic["sources"])
        self.assertEqual(synthesis["inputs"]["core_proposition"], descriptor(self.evidence))
        with self.assertRaisesRegex(ValueError, "academic council"):
            dispatch_card(academic, "methods", first_read=True)

    def test_post_read_card_has_role_example_without_evidence_packet(self):
        committee = committee_plan(self.source, [self.evidence], author_brief=self.evidence)
        initial = dispatch_card(committee, "chair")
        reference = dispatch_card(committee, "chair", example_after_first_read=True)
        self.assertEqual(reference["phase"], "post-read worked example")
        self.assertEqual(reference["inputs"], {})
        self.assertEqual(reference["example_reference"]["heading"], "research_creative_chair")
        self.assertEqual(reference["identity_card"], initial["identity_card"])
        self.assertEqual(initial["identity_card"], committee["chair"]["identity_card"])

    def test_all_bundled_roles_include_identity_and_worked_examples(self):
        skill = Path(__file__).resolve().parents[1]
        examples = (skill / "references" / "role-examples.md").read_text(encoding="utf-8")
        for role in registry()["roles"]:
            if role["repo"] != "research-kingdom":
                continue
            agent = role["agent_id"]
            guide = (skill / "agents" / f"{agent}.toml").read_text(encoding="utf-8")
            self.assertIn(role["display_name"], guide)
            self.assertIn(role["office_en"], guide)
            self.assertIn(f"references/role-examples.md#{agent}", guide)
            self.assertIn(f"\n## {agent}\n", examples)


if __name__ == "__main__":
    unittest.main()
