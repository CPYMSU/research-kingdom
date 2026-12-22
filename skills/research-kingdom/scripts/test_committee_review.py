import json
import tempfile
import unittest
from pathlib import Path

from agent_review import descriptor
from committee_review import (
    BRIEF_PROTOCOL, CHAIR_PROTOCOL, LEGACY_PROTOCOL, OPINIONS_PROTOCOL, PROTOCOL, SEALED_PROTOCOL, SLOTS,
    plan, prepare_turn_2, record_revision_opinions, validate,
)


class CommitteeReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.write("paper-v1.txt", "Synthetic locked manuscript.\n\nHouseholds face a budget constraint.")
        self.protocol = self.write("protocol.md", "The income test is Confirmatory. The subgroup test is Post-hoc.")
        self.brief = self.write("author-guidance.md", "The author requests sources for quantitative claims.")
        self.proposition = self.write("core-v1.md", "Synthetic confirmed core proposition.")
        self.output = self.folder / "paper-v2.txt"
        self.record = plan(
            self.source, evidence=[self.proposition], frozen_protocols=[self.protocol], author_brief=self.brief,
            confirmed_cp=self.proposition, cp_approval="Synthetic confirmed proposition decision.",
        )
        for slot in SLOTS:
            row = self.record["runs"][slot]
            row.update(
                run_id=f"fixture-{slot}",
                reply=descriptor(self.write(f"{slot}.md", f"Synthetic {slot} interpretation.")),
            )
        self.record["consensus"].update(
            document=descriptor(self.write("consensus.md", "Synthetic integrated consultation.")),
            science="CLEAR",
            author_brief_sha256=self.record["author_brief"]["sha256"],
            author_brief_confirmation="Synthetic author decision 1 on this version of the guidance.",
            author_requirements_state="CLEAR",
        )
        self.record["chair"].update(
            run_id="fixture-chair",
            first_read=descriptor(self.write("chair-first-read.md", "Synthetic independent chair reading.")),
            prior_exposure="WITHHELD",
            first_read_inputs="MANUSCRIPT_ONLY",
        )
        self.seal()
        liaison = self.record["liaison"]
        liaison.update(
            run_id="fixture-liaison",
            reply=descriptor(self.write("liaison.md", "Synthetic check of the committee's treatment of the author's brief.")),
        )
        self.record["consensus"]["liaison"] = {"run_id": liaison["run_id"], "sha256": liaison["reply"]["sha256"]}
        chair = self.record["consensus"]["chair"]
        chair.update(
            run_id="fixture-chair", readership="Applied economists studying the fixture.",
            actors="The fixture compares households facing a budget constraint.",
            conclusion="The demand mechanism is clear in the reviewed fixture.",
            disposition="READY",
        )
        for finding in chair["findings"].values():
            finding.update(
                answer=True, basis="Grounded in the synthetic Results, paragraph 2.",
                citation={
                    "source_sha256": self.record["source"]["sha256"],
                    "paragraph": 2, "locator": "Results, paragraph 2",
                    "quote": "Households face a budget constraint.",
                },
            )
        self.bind_replies()

    def write(self, filename, text):
        path = self.folder / filename
        path.write_text(text, encoding="utf-8")
        return path

    def bind_replies(self):
        self.record["consensus"]["reviews"] = {
            slot: {"run_id": row["run_id"], "sha256": row["reply"]["sha256"]}
            for slot, row in self.record["runs"].items()
        }

    def seal(self):
        handoff = prepare_turn_2(self.record, self.folder)
        self.record["chair"]["handoff"] = descriptor(self.write("handoff.json", json.dumps(handoff)))

    def authorize(self, *, with_opinions=True):
        permission = self.write("author-message.txt", "Synthetic author permission for paper-v2.txt.")
        self.record["authorization"] = {
            "source_sha256": self.record["source"]["sha256"],
            "output_path": self.output.name,
            "evidence": descriptor(permission),
        }
        if with_opinions and self.record["protocol"] == PROTOCOL:
            self.revision_opinions = self.write(
                "revision-opinions-v1.md", "R01: Clarify the budget constraint in Results, paragraph 2.",
            )
            self.record = record_revision_opinions(self.record, self.folder, self.revision_opinions, "v1")

    def check(self, output=None):
        return validate(self.record, self.folder, output)

    def test_consultation_completes_without_write_permission_or_scientific_clearance(self):
        self.record["consensus"]["science"] = "UNRESOLVED"
        self.assertEqual(self.check(), {
            "workflow": "COMPLETE", "mode": "INDEPENDENT", "science": "UNRESOLVED",
            "write": "NOT_REQUESTED", "pending": [],
            "framework_version": "2.6",
            "chair_indicators": {f"T{i:02d}": True for i in range(1, 7)},
            "chair_disposition": "READY",
            "chair_isolation": "RECORDED", "chair_targeted_revision": [],
            "author_requirements_state": "CLEAR",
            "delivery": "UNASSESSED",
        })

    def test_current_handoff_requires_separate_author_guidance(self):
        self.assertEqual(plan(self.source)["author_brief"], {})
        del self.record["author_brief"]
        with self.assertRaisesRegex(ValueError, "author guidance before Turn 2"):
            self.seal()
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")
        self.record["author_brief"] = self.record["source"]
        with self.assertRaisesRegex(ValueError, "a separate file"):
            self.seal()

    def test_consultation_and_write_require_the_liaison_receipt(self):
        self.authorize()
        self.record["consensus"]["liaison"]["sha256"] = "unrelated reply"
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        del self.record["liaison"]
        result = self.check()
        self.assertEqual(result["workflow"], "INCOMPLETE")
        self.assertTrue(any("Assign the Author Requirements Liaison" in item for item in result["pending"]))

    def test_candidate_consultation_does_not_authorize_drafting(self):
        self.authorize()
        self.record.pop("core_proposition")
        self.seal()
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        result = self.check(self.output)
        self.assertEqual(result["write"], "BLOCKED")
        self.assertTrue(any("exact standalone core proposition" in item for item in result["pending"]))

    def test_replacing_author_proposition_approval_invalidates_handoff(self):
        self.authorize()
        self.record["core_proposition"]["approval"] = "A different confirmation reference."
        result = self.check(self.output)
        self.assertEqual(result["chair_isolation"], "PROVISIONAL")
        self.assertEqual(result["write"], "BLOCKED")

    def test_handoff_binds_the_exact_evidence_including_the_proposition(self):
        self.authorize()
        candidate = descriptor(self.write("core-v2.md", "Synthetic unapproved replacement proposition."))
        for evidence in ([candidate], []):
            with self.subTest(evidence=evidence):
                self.record["evidence"] = evidence
                result = self.check(self.output)
                self.assertEqual(result["write"], "BLOCKED")
                self.assertEqual(result["chair_isolation"], "PROVISIONAL")
                self.assertTrue(any("handoff differs" in item and "evidence" in item for item in result["pending"]))

    def test_version_four_consultation_keeps_its_original_handoff_and_roster(self):
        self.record["protocol"] = BRIEF_PROTOCOL
        del self.record["liaison"]
        del self.record["consensus"]["liaison"]
        self.seal()
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.assertEqual(self.check()["chair_isolation"], "RECORDED")

    def test_result_acknowledges_the_exact_author_guidance(self):
        consensus = self.record["consensus"]
        for receipt in (None, "unrelated guide"):
            with self.subTest(receipt=receipt):
                if receipt is None:
                    consensus.pop("author_brief_sha256", None)
                else:
                    consensus["author_brief_sha256"] = receipt
                result = self.check()
                self.assertEqual(result["workflow"], "INCOMPLETE")
                self.assertIsNone(result["author_requirements_state"])
        consensus["author_brief_sha256"] = self.record["author_brief"]["sha256"]
        consensus["author_requirements_state"] = ""
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")

    def test_changed_author_guidance_requires_resealing_the_handoff(self):
        self.authorize()
        self.brief.write_text("The author amended the citation request.", encoding="utf-8")
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        self.record["author_brief"] = descriptor(self.brief)
        self.record["consensus"]["author_brief_sha256"] = self.record["author_brief"]["sha256"]
        result = self.check(self.output)
        self.assertEqual(result["chair_isolation"], "PROVISIONAL")
        self.assertEqual(result["write"], "BLOCKED")
        self.seal()
        self.record["consensus"]["author_brief_confirmation"] = "Synthetic author decision 2 on amended guidance."
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")

    def test_open_author_requirements_allow_consultation_but_block_writing(self):
        self.record["consensus"]["author_requirements_state"] = "OPEN"
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.assertEqual(self.check()["author_requirements_state"], "OPEN")
        self.authorize()
        result = self.check(self.output)
        self.assertEqual(result["write"], "BLOCKED")
        self.assertIn("Resolve open author requirements before writing a new draft.", result["pending"])

    def test_unconfirmed_author_guidance_allows_consultation_but_blocks_writing(self):
        consensus = self.record["consensus"]
        del consensus["author_brief_confirmation"]
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.assertEqual(self.check()["author_requirements_state"], "CLEAR")
        self.authorize()
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        consensus["author_brief_confirmation"] = "Synthetic decision confirming this exact guidance."
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")
        consensus["author_brief_sha256"] = "unrelated guide"
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")

    def test_independent_runs_cannot_reuse_ids_and_role_passes_are_disclosed(self):
        self.record["runs"]["abstract"]["run_id"] = self.record["runs"]["core"]["run_id"]
        self.bind_replies()
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")
        self.record["mode"] = "ROLE_PASSES"
        result = self.check()
        self.assertEqual(result["workflow"], "COMPLETE")
        self.assertEqual(result["mode"], "ROLE_PASSES")

    def test_each_role_pass_keeps_a_separate_reply(self):
        self.record["mode"] = "ROLE_PASSES"
        self.record["runs"]["theory"]["reply"] = self.record["runs"]["model"]["reply"]
        self.bind_replies()
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")

    def test_changed_reply_requires_rebinding_consensus(self):
        replacement = self.write("new-data.md", "Synthetic replacement analysis.")
        self.record["runs"]["data"]["reply"] = descriptor(replacement)
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")
        self.bind_replies()
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.write("paper-v1.txt", "A different version.")
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")

    def test_write_check_validates_authorization_without_creating_a_file(self):
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        self.authorize()
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_text(encoding="utf-8"), "Synthetic locked manuscript.\n\nHouseholds face a budget constraint.")
        self.record["consensus"]["science"] = "UNRESOLVED"
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")

    def test_authorized_current_write_requires_versioned_opinions(self):
        self.authorize(with_opinions=False)
        result = self.check(self.output)
        self.assertEqual(result["write"], "BLOCKED")
        self.assertTrue(any("versioned reviewer revision-opinions" in item for item in result["pending"]))
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.authorize()
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")
        self.record["revision_opinions"]["source_sha256"] = "different input"
        result = self.check(self.output)
        self.assertEqual(result["write"], "BLOCKED")
        self.assertTrue(any("opinions to the locked manuscript" in item for item in result["pending"]))

    def test_opinions_file_changed_or_moved_blocks_writing(self):
        self.authorize()
        self.revision_opinions.write_text("R01 changed after it was pinned.", encoding="utf-8")
        result = self.check(self.output)
        self.assertEqual(result["write"], "BLOCKED")
        self.assertTrue(any("reviewer revision opinions: file differs" in item for item in result["pending"]))
        self.revision_opinions.rename(self.folder / "moved.md")
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")

    def test_opinions_file_cannot_reuse_the_manuscript_or_other_locked_records(self):
        self.authorize()
        manuscript_copy = self.write("manuscript-copy.txt", self.source.read_text(encoding="utf-8"))
        for document in (self.source, manuscript_copy):
            with self.subTest(document=document):
                with self.assertRaisesRegex(ValueError, "separate file from the manuscript"):
                    record_revision_opinions(self.record, self.folder, document, "v2")
        for document in (self.brief, self.proposition):
            with self.subTest(document=document):
                self.record["revision_opinions"]["document"] = descriptor(document)
                self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        self.assertFalse(self.output.exists())

    def test_pinned_version_five_without_opinions_keeps_its_write_check(self):
        self.authorize(with_opinions=False)
        self.record["protocol"] = OPINIONS_PROTOCOL
        del self.record["revision_opinions_required"]
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")

    def test_current_plan_never_waives_opinions_or_certifies_delivery(self):
        self.authorize(with_opinions=False)
        for value in (False, None):
            self.record["revision_opinions_required"] = value
            self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        del self.record["revision_opinions_required"]
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        self.assertEqual(self.check()["delivery"], "UNASSESSED")

    def test_write_check_rejects_a_different_or_existing_destination(self):
        self.authorize()
        self.assertEqual(self.check(self.folder / "other.txt")["write"], "BLOCKED")
        self.write("paper-v2.txt", "Previous output.")
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        self.record["authorization"]["output_path"] = self.source.name
        self.assertEqual(self.check(self.source)["write"], "BLOCKED")

    def test_negative_and_pending_chair_answers_do_not_block_authorized_writing(self):
        self.authorize()
        findings = self.record["consensus"]["chair"]["findings"]
        findings["T01"]["answer"] = False
        findings["T02"]["answer"] = None
        findings["T04"]["answer"] = None
        result = self.check(self.output)
        self.assertEqual(result["chair_indicators"], {
            "T01": False, "T02": None, "T03": True, "T04": None, "T05": True, "T06": True,
        })
        self.assertEqual(result["write"], "VALIDATED")

    def test_unsupported_yes_routes_to_the_chair_without_writing(self):
        self.authorize()
        findings = self.record["consensus"]["chair"]["findings"]
        findings["T01"]["citation"]["paragraph"] = 1
        findings["T02"]["citation"]["quote"] = "A fabricated quotation."
        findings["T03"]["citation"]["source_sha256"] = "different revision"
        findings["T04"]["citation"] = {}
        result = self.check(self.output)
        self.assertEqual(result["chair_targeted_revision"], ["T01", "T02", "T03", "T04"])
        self.assertTrue(all(result["chair_indicators"][key] is False for key in result["chair_targeted_revision"]))
        self.assertEqual(result["write"], "BLOCKED")
        self.assertFalse(self.output.exists())

    def test_turn_two_requires_an_isolated_and_sealed_first_read(self):
        del self.record["chair"]["handoff"]
        self.assertEqual(self.check()["chair_isolation"], "PROVISIONAL")
        self.record["chair"]["prior_exposure"] = "VISIBLE"
        with self.assertRaises(ValueError):
            self.seal()
        self.record["chair"]["prior_exposure"] = "WITHHELD"
        self.seal()
        self.assertEqual(self.check()["chair_isolation"], "RECORDED")
        note = self.write("chair-first-read.md", "Rewritten after receiving the specialist report.")
        self.record["chair"]["first_read"] = descriptor(note)
        self.assertEqual(self.check()["chair_isolation"], "PROVISIONAL")

    def test_reframe_keeps_the_sealed_protocol_even_if_a_changed_file_is_rehashed(self):
        self.authorize()
        self.record["consensus"]["chair"]["disposition"] = "REFRAME"
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")
        self.protocol.write_text("Reclassified subgroup test as Confirmatory.", encoding="utf-8")
        self.record["frozen_protocols"][0] = descriptor(self.protocol)
        result = self.check(self.output)
        self.assertEqual(result["chair_isolation"], "PROVISIONAL")
        self.assertEqual(result["write"], "BLOCKED")

    def test_new_records_require_real_chair_and_supported_boolean_findings(self):
        chair = self.record["consensus"]["chair"]
        self.record["chair"]["run_id"] = chair["run_id"] = "fixture-core"
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")
        self.record["chair"]["run_id"] = chair["run_id"] = "fixture-chair"
        chair["findings"]["T04"]["answer"] = 1
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")
        chair["findings"]["T04"].update(answer=True, basis="")
        self.assertEqual(self.check()["workflow"], "INCOMPLETE")

    def test_pinned_committee_records_keep_their_previous_output(self):
        self.record["protocol"] = SEALED_PROTOCOL
        del self.record["author_brief"]
        del self.record["consensus"]["author_brief_sha256"]
        del self.record["consensus"]["author_brief_confirmation"]
        del self.record["consensus"]["author_requirements_state"]
        old_handoff = prepare_turn_2(self.record, self.folder)
        old_handoff.pop("sealed_at")
        self.assertEqual(old_handoff, {
            "protocol": "research-kingdom/chair-turn-2/1",
            "chair_run_id": "fixture-chair",
            "source_sha256": self.record["source"]["sha256"],
            "first_read_sha256": self.record["chair"]["first_read"]["sha256"],
            "frozen_protocols": self.record["frozen_protocols"],
        })
        self.seal()
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.assertEqual(self.check()["chair_isolation"], "RECORDED")
        self.assertNotIn("author_requirements_state", self.check())
        self.authorize()
        self.assertEqual(self.check(self.output)["write"], "VALIDATED")
        self.record["protocol"] = CHAIR_PROTOCOL
        del self.record["chair"]["handoff"]
        self.assertEqual(self.check()["workflow"], "COMPLETE")
        self.assertNotIn("chair_isolation", self.check())
        self.record["protocol"] = LEGACY_PROTOCOL
        del self.record["chair"]
        del self.record["consensus"]["chair"]
        result = self.check()
        self.assertEqual(result["workflow"], "COMPLETE")
        self.assertNotIn("chair_indicators", result)
        self.assertNotIn("chair_disposition", result)


if __name__ == "__main__":
    unittest.main()
