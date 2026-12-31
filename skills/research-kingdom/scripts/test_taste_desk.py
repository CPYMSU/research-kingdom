"""Synthetic records of the Taste desk."""
import contextlib
import copy
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import taste_desk as desk

TEXT = ("Passengers rose by a half after the bridge closed. The ferry company bought no second boat.\n\n"
        "We therefore recommend a subsidy for new piers.")
FIRST, LAST = "Passengers rose by a half after the bridge closed", "We therefore recommend a subsidy for new piers"


def sent(source, quote):
    record = desk.card(source)
    entry = record["editors"][0]
    entry.update(run="editor-1", model="model-a", idea="Losing a rival can make investment less worthwhile.", decision="SEND")
    entry["chain"]["change"] = quote
    for row, idea in zip(entry["nearest"], desk.library()):
        row.update(id=idea["id"], shares="a response of others", lacks="the way back")
    return record


def rejected(source, ground="BROKEN", quotes=(FIRST, LAST)):
    record = sent(source, FIRST)
    record["editors"][0].update(decision="REJECT", faults=[{
        "ground": ground, "quotes": list(quotes), "step": "It does not follow that a company with more passengers needs help.",
        "searched": "the whole manuscript", "opens": "Ask when more passengers make a second boat worthless."}])
    second = copy.deepcopy(record["editors"][0])
    second.update(run="editor-2", model="model-b")
    record["editors"].append(second)
    return record


class DeskTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.source = self.folder / "paper.md"
        self.source.write_text(TEXT, encoding="utf-8")

    def decide(self, record):
        return desk.check(record, self.folder)

    def test_the_library_is_complete(self):
        ideas = desk.library()
        self.assertGreaterEqual(len(ideas), 50)
        self.assertEqual(len({row["id"] for row in ideas}), len(ideas))
        for row in ideas:
            self.assertEqual(set(row), {"id", "work", "link", "expected", "idea"})
            self.assertTrue(all(value.strip() for value in row.values()) and row["link"].startswith("https://"), row["id"])

    def test_one_editor_sends_and_two_reject(self):
        self.assertEqual(self.decide(sent(self.source, FIRST))["decision"], "SEND")
        result = self.decide(rejected(self.source))
        self.assertEqual((result["decision"], result["taste_score"], result["grade"]), ("REJECT", 0, None))
        self.assertEqual(result["faults"][0]["quotes"], [FIRST, LAST])
        alone = rejected(self.source)
        alone["editors"].pop()
        with self.assertRaisesRegex(ValueError, "second editor"):
            self.decide(alone)
        alone = rejected(self.source)
        alone["editors"][1]["run"] = "editor-1"
        with self.assertRaisesRegex(ValueError, "run of its own"):
            self.decide(alone)

    def test_a_disagreement_sends_the_work_on(self):
        other = rejected(self.source)
        other["editors"][1]["faults"][0].update(ground="PHENOMENON", quotes=[FIRST])
        self.assertEqual(self.decide(other)["decision"], "SEND")
        other = rejected(self.source)
        other["editors"][1].update(decision="SEND", faults=[])
        self.assertEqual(self.decide(other), {"decision": "SEND", "taste_score": None, "agreed": False})

    def test_a_fault_names_its_exact_place(self):
        for change, error in (
                ({"quotes": [FIRST]}, "2 quoted"), ({"quotes": [FIRST, FIRST]}, "2 quoted"),
                ({"quotes": [FIRST, "A passage that nobody wrote"]}, "does not stand"),
                ({"step": " "}, "step"), ({"searched": ""}, "searched"), ({"opens": ""}, "opens"), ({"ground": "DULL"}, "grounds")):
            with self.subTest(change=change):
                record = rejected(self.source)
                record["editors"][0]["faults"][0].update(change)
                with self.assertRaisesRegex(ValueError, error):
                    self.decide(record)

    def test_three_neighbours_and_a_whole_chain(self):
        record = sent(self.source, FIRST)
        record["editors"][0]["nearest"][1]["id"] = "unknown-1900"
        with self.assertRaisesRegex(ValueError, "three different works"):
            self.decide(record)
        record = sent(self.source, FIRST)
        del record["editors"][0]["chain"]["whole"]
        with self.assertRaisesRegex(ValueError, "five steps"):
            self.decide(record)
        with self.assertRaisesRegex(ValueError, "does not stand"):
            self.decide(sent(self.source, "A passage that nobody wrote"))

    def test_a_rejected_or_changed_work_gets_no_review(self):
        path = self.folder / "desk.json"
        path.write_text(json.dumps(rejected(self.source)), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "No review follows"):
            desk.admit(path, self.source)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(desk.main(["check", str(path)]), 1)
        self.assertIn("Taste score 0", out.getvalue())
        path.write_text(json.dumps(sent(self.source, FIRST)), encoding="utf-8")
        self.assertIn("sha256", desk.admit(path, self.source))
        newer = self.folder / "newer.md"
        newer.write_text(TEXT + " More.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "another version"):
            desk.admit(path, newer)


if __name__ == "__main__":
    unittest.main()
