"""Offline checks of the rehearsal form and its handling of missing evidence."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rehearse


def answer(*ids):
    return dict(claim_as_read="Household demand varies by region.",
                ratings={k: "Cannot verify" for k in rehearse.ITEMS},
                comments=[dict(id=i, status="cannot verify", reason="Missing exhibit.", deciding_quote="")
                          for i in ids],
                new_concerns=[], unexplained_doubts=["The estimate is uncertain."],
                quotable_against_authors=["We acknowledge that our design is weak."], recommendation="insufficient evidence",
                most_useful_change="Supply the exhibit.")


class RehearsalTests(unittest.TestCase):
    def test_unseen_evidence_does_not_force_a_judgment(self):
        fields = rehearse.SCHEMA["properties"]
        response = answer("2a")
        for key, value in response["ratings"].items():
            self.assertIn(value, fields["ratings"]["properties"][key]["enum"])
        self.assertIn(response["recommendation"], fields["recommendation"]["enum"])
        self.assertEqual(set(response), set(rehearse.SCHEMA["required"]))
        self.assertIn(response["comments"][0]["status"],
                      fields["comments"]["items"]["properties"]["status"]["enum"])

    @patch("rehearse.subprocess.run", side_effect=AssertionError("offline test"))
    def test_missing_reader_and_unanswered_subitem(self, _):
        result = rehearse.summary("test", "editor", [{"error": "timeout"}, answer("2a"), answer("2a", "2b")])
        self.assertIn("| Reader 2 | Reader 3 |", result)
        self.assertIn("Reader 2 supplied no assessment", result.split("### Comment 2b")[1])
        self.assertIn("No passage supplied", result)
        self.assertNotIn("Reader 1 reports", result)
        self.assertIn("Reader 2 marks “The estimate is uncertain.”", result.split("## Doubts without an explanation")[1])
        self.assertIn("Reader 3 would quote “We acknowledge that our design is weak.”",
                      result.split("## Sentences a reviewer could quote against the authors")[1])

    def test_absent_material(self):
        self.assertIn("No reader answered", rehearse.summary("empty", "editor", [{"error": "timeout"}]))
        self.assertIn("No comment assessments", rehearse.summary("empty", "reviewer", [answer()]))


if __name__ == "__main__":
    unittest.main()
