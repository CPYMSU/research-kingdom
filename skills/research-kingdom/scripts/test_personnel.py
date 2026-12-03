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
        theory = dispatch_card(committee, "theory")
        self.assertIn("Leonard Liang", theory["identity_card"]["display_name"])
        self.assertIn("subjective beliefs", theory["identity_card"]["specialist_responsibility"])
        self.assertEqual(theory["inputs"]["evidence"], [descriptor(self.evidence)])
        liaison = dispatch_card(committee, "liaison")
        self.assertEqual(liaison["identity_card"]["staff_id"], "staff:T09")
        quality = quality_plan([self.source], "v1", "results", sources=[self.evidence])
        lead = dispatch_card(quality, "lead")
        self.assertEqual(lead["inputs"], {"sources": [descriptor(self.source)]})
        self.assertEqual(dispatch_card(quality, "concepts")["inputs"]["related_sources"],
                         [descriptor(self.evidence)])

    def test_blind_reader_never_receives_answer_key(self):
        academic = plan("article", readers=1, confirmed_cp=self.evidence, cp_approval="Fixture only")
        academic.update(sources=[descriptor(self.source)], questions=descriptor(self.evidence),
                        key={"path": "answer-key.json", "sha256": "fixture"})
        reader = dispatch_card(academic, "reader-1")
        self.assertEqual(set(reader["inputs"]), {"sources", "questions"})
        self.assertEqual(dispatch_card(academic, "methods")["inputs"]["core_proposition"],
                         descriptor(self.evidence))
        academic["runs"]["methods"]["identity_card"]["technical_role"] = "research_council"
        with self.assertRaisesRegex(ValueError, "identity"):
            dispatch_card(academic, "methods")


if __name__ == "__main__":
    unittest.main()
