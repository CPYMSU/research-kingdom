import tempfile
import unittest
from pathlib import Path

from agent_review import descriptor
from committee_review import SLOTS, plan, validate


class CommitteeReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.write("paper-v1.txt", "Synthetic locked manuscript.")
        self.output = self.folder / "paper-v2.txt"
        self.record = plan(self.source)
        for slot in SLOTS:
            row = self.record["runs"][slot]
            row.update(
                run_id=f"fixture-{slot}",
                reply=descriptor(self.write(f"{slot}.md", f"Synthetic {slot} interpretation.")),
            )
        self.record["consensus"].update(
            document=descriptor(self.write("consensus.md", "Synthetic integrated consultation.")),
            science="CLEAR",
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

    def authorize(self):
        permission = self.write("author-message.txt", "Synthetic author permission for paper-v2.txt.")
        self.record["authorization"] = {
            "source_sha256": self.record["source"]["sha256"],
            "output_path": self.output.name,
            "evidence": descriptor(permission),
        }

    def check(self, output=None):
        return validate(self.record, self.folder, output)

    def test_consultation_completes_without_write_permission_or_scientific_clearance(self):
        self.record["consensus"]["science"] = "UNRESOLVED"
        self.assertEqual(self.check(), {
            "workflow": "COMPLETE", "mode": "INDEPENDENT", "science": "UNRESOLVED",
            "write": "NOT_REQUESTED", "pending": [],
        })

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
        self.assertEqual(self.source.read_text(encoding="utf-8"), "Synthetic locked manuscript.")
        self.record["consensus"]["science"] = "UNRESOLVED"
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")

    def test_write_check_rejects_a_different_or_existing_destination(self):
        self.authorize()
        self.assertEqual(self.check(self.folder / "other.txt")["write"], "BLOCKED")
        self.write("paper-v2.txt", "Previous output.")
        self.assertEqual(self.check(self.output)["write"], "BLOCKED")
        self.record["authorization"]["output_path"] = self.source.name
        self.assertEqual(self.check(self.source)["write"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
