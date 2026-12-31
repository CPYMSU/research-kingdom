"""Synthetic records of the Taste desk."""
import contextlib
import copy
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

import taste_desk as desk

TEXT = ("Passengers rose by a half after the bridge closed. The ferry company bought no second boat.\n\n"
        "We therefore recommend a subsidy for new piers.")
FIRST, LAST = "Passengers rose by a half after the bridge closed", "We therefore recommend a subsidy for new piers"


def advise(quote, do="Compare orders of boats before and after the bridge closed."):
    return [{"kind": "RESEARCH", "where": "Paragraph 1", "quote": quote, "problem": "Nobody is seen to decide.",
             "why": "The reader cannot tell a choice from an accident.", "do": do, "done": "The dates of the orders stand in the text."}]


def climb(entry, quote, top, gaps=(2,), beside=()):
    """Let the work contain the levels up to `top` without the `gaps`. Levels in `beside` do not grow out of the others."""
    for place, level in enumerate(desk.LEVELS, 1):
        entry["levels"][level] = {"answer": "yes", "quote": quote, "from": "" if place in (1, *beside) else "It answers the last one."} \
            if place <= top and place not in gaps else {"answer": "no", "missing": "The work does not ask.", "ask": f"What would show level {level} of the ferry?"}
    end = desk.chain(entry["levels"])
    entry["stop"] = {"level": desk.LEVELS[end - 1] if end else "", "reason": "COMPLETE" if end == 12 else "EVIDENCE",
                     "why": "It brings no evidence on the next level.", "quote": quote}
    lacks = [level for level in desk.LEVELS if entry["levels"][level]["answer"] == "no"]
    entry["next"] = {"level": lacks[-1], "question": "When does the second boat lose its worth?", "evidence": "Orders of boats by date.",
                     "right": "Orders end before the queue does.", "wrong": "Orders follow the queue, so nobody looked ahead.",
                     "changes": "Why a full boat can stop the next one."} if lacks else {}


def sent(source, quote):
    record = desk.card(source)
    entry = record["editors"][0]
    entry.update(run="editor-1", model="model-a", idea="New capacity can draw in new use until it is full.", decision="SEND")
    entry["strength"] = {"what": "The jump in passengers is recorded.", "quote": quote}
    entry["five"] = [{"answer": "The bridge closed." if n == 0 else "", "quote": quote if n == 0 else "", "ask": f"What does the ferry show for question {n + 1}?"}
                     for n in range(5)]
    climb(entry, quote, 7)
    entry["advice"] = advise(quote)
    for number, row in entry["questions"].items():
        row.update({"answer": "yes", "quote": quote} if number not in ("04", "07") else {"answer": "no", "missing": "No record."})
    for row, idea in zip(entry["nearest"], desk.library()):
        row.update(id=idea["id"], shares="a response of others", lacks="the way back")
    return record


def rejected(source, ground="BROKEN", quotes=(FIRST, LAST)):
    record = sent(source, FIRST)
    record["editors"][0].update(decision="REJECT", faults=[{
        "ground": ground, "quotes": list(quotes), "step": "It does not follow that a company with more passengers needs help.",
        "searched": "the whole manuscript", "opens": "Ask when more passengers make a second boat worthless."}])
    second = copy.deepcopy(record["editors"][0])
    second.update(run="editor-2", model="model-b", advice=advise(FIRST, "Ask the owner why no boat was bought."))
    record["editors"].append(second)
    return record


class DeskTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.source = self.folder / "paper.md"
        self.source.write_text(TEXT, encoding="utf-8")
        short = mock.patch.object(desk, "WHOLE", 0)
        short.start()
        self.addCleanup(short.stop)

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

    def test_an_abstract_is_never_rejected(self):
        with mock.patch.object(desk, "WHOLE", 8000), self.assertRaisesRegex(ValueError, "whole manuscript"):
            self.decide(rejected(self.source))

    def test_a_disagreement_sends_the_work_on(self):
        other = rejected(self.source)
        other["editors"][1]["faults"][0].update(ground="PHENOMENON", quotes=[FIRST])
        self.assertEqual(self.decide(other)["decision"], "SEND")
        other = rejected(self.source)
        other["editors"][1].update(decision="SEND", faults=[])
        self.assertEqual(self.decide(other), {"decision": "SEND", "taste_score": None, "agreed": False, "open": ["04", "07"], "lead": 0,
                          "contains": ["I", "III", "IV", "V", "VI", "VII"],
                          "stop": {"level": "VII", "reason": "EVIDENCE", "why": "It brings no evidence on the next level."}})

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

    def test_every_link_needs_a_yes(self):
        def answer(record, numbers):
            for entry in record["editors"]:
                for number in numbers:
                    entry["questions"][number] = {"answer": "no", "quote": "", "missing": "Nobody decides."}
            return record
        with self.assertRaisesRegex(ValueError, "no yes for Judgment"):
            self.decide(answer(sent(self.source, FIRST), ("03", "04", "05")))
        with self.assertRaisesRegex(ValueError, "no yes for Evidence"):
            self.decide(answer(sent(self.source, FIRST), ("08",)))
        record = answer(sent(self.source, FIRST), ("03", "04", "05"))
        record["editors"][0]["outside"] = "The subject is a star."
        self.assertEqual(self.decide(record)["decision"], "SEND")
        result = self.decide(answer(rejected(self.source, "ORIGIN", [FIRST]), ("03", "04", "05")))
        self.assertEqual((result["grounds"], result["cut"]), (["ORIGIN"], ["Judgment"]))
        with self.assertRaisesRegex(ValueError, "ends before level V"):
            self.decide(rejected(self.source, "ORIGIN", [FIRST]))

    def test_a_mechanism_that_only_the_model_shows(self):
        record = rejected(self.source, "EVIDENCE", [FIRST])
        with self.assertRaisesRegex(ValueError, "question 08"):
            self.decide(record)
        for entry in record["editors"]:
            entry["questions"]["08"] = {"answer": "no", "quote": "", "missing": "Only the model shows it."}
        result = self.decide(record)
        self.assertEqual((result["grounds"], result["stop"]["level"]), (["EVIDENCE"], "VII"))

    def test_a_yes_needs_a_passage_and_a_no_its_reason(self):
        for row, error in (({"answer": "yes", "quote": "A passage that nobody wrote"}, "does not stand"),
                           ({"answer": "no", "missing": " "}, "missing"), ({"answer": ""}, "yes or no")):
            record = sent(self.source, FIRST)
            record["editors"][0]["questions"]["04"] = row
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, error):
                self.decide(record)
        record = sent(self.source, FIRST)
        del record["editors"][0]["questions"]["08"]
        with self.assertRaisesRegex(ValueError, "eight questions"):
            self.decide(record)

    def test_the_chain_of_levels(self):
        def ends(*shape, **more):
            entry = {"levels": {}, "stop": {}}
            climb(entry, FIRST, *shape, **more)
            return entry["stop"]["level"]
        self.assertEqual(ends(12, gaps=()), "XII")
        self.assertEqual(ends(8), "VIII")
        self.assertEqual(ends(12, gaps=(5, 6)), "IV")
        self.assertEqual(ends(12, gaps=(1,)), "")
        self.assertEqual(ends(12, gaps=(2,), beside=(9,)), "VIII")

    def test_the_stop_is_checked(self):
        for change, error in (({"level": "XII"}, "chain ends at VII"), ({"reason": "COMPLETE"}, "belongs to XII"),
                              ({"why": ""}, "why"), ({"quote": "Nobody wrote this passage"}, "does not stand")):
            record = sent(self.source, FIRST)
            record["editors"][0]["stop"].update(change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                self.decide(record)

    def test_a_work_without_people_is_not_sent_on(self):
        record = sent(self.source, FIRST)
        climb(record["editors"][0], FIRST, 4)
        with self.assertRaisesRegex(ValueError, "before level V"):
            self.decide(record)
        record["editors"][0]["outside"] = "The subject is a star."
        self.assertEqual(self.decide(record)["stop"]["level"], "IV")
        record = rejected(self.source, "ORIGIN", [FIRST])
        for entry in record["editors"]:
            climb(entry, FIRST, 4)
        result = self.decide(record)
        self.assertEqual((result["decision"], result["stop"]["level"], result["contains"]), ("REJECT", "IV", ["I", "III", "IV"]))

    def test_three_neighbours(self):
        record = sent(self.source, FIRST)
        record["editors"][0]["nearest"][1]["id"] = "unknown-1900"
        with self.assertRaisesRegex(ValueError, "three different works"):
            self.decide(record)

    def test_every_reading_ends_in_a_complete_report(self):
        for record, decision in ((sent(self.source, FIRST), 0), (rejected(self.source), 1)):
            for language, parts in (("en", ("The next step", "The road from there", "Five questions", "The twelve levels", "The eight questions", "nearest great")),
                                    ("zh-Hant", ("下一步研究", "再往上走的路", "五個問題", "十二個研究層次", "八個學術准入問題", "最接近的三個"))):
                record["language"] = language
                path = self.folder / f"desk-{decision}-{language}.json"
                path.write_text(json.dumps(record), encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(desk.main(["check", str(path)]), decision)
                self.assertIn("report:", out.getvalue())
                text = path.with_suffix(".report.md").read_text(encoding="utf-8")
                for part in (*parts, FIRST, "When does the second boat lose its worth?", "Orders end before the queue does."):
                    self.assertIn(part, text)
                self.assertEqual("It does not follow that" in text, bool(decision))
                self.assertIn("Compare orders of boats", text)
                self.assertEqual("Ask the owner why" in text, bool(decision))
                self.assertEqual(("Editor 2: " in text or "編輯 2: " in text), bool(decision))
                self.assertNotIn(str(self.folder), text)

    def test_a_reading_that_leads_nobody_on_is_refused(self):
        def change(name, value):
            def act(entry):
                entry[name] = value
            return act
        cases = ((change("strength", {"what": "", "quote": FIRST}), "strength"),
                 (lambda e: e["levels"]["IX"].update(ask="Study the forces."), "question mark"),
                 (lambda e: e["levels"]["IX"].update(ask="What happened?"), "about this work"),
                 (lambda e: e["levels"]["IX"].update(ask=e["levels"]["X"]["ask"]), "twice"),
                 (lambda e: e["five"].pop(), "five questions"), (lambda e: e["five"][4].update(ask=""), "needs `ask`"),
                 (lambda e: e["advice"].clear(), "pieces of advice"), (lambda e: e["advice"][0].update(quote="Nobody wrote this passage"), "does not stand"),
                 (lambda e: e["advice"][0].update(kind="MAYBE"), "TEXT when"),
                 (lambda e: e["next"].update(level="I"), "does not contain yet"), (lambda e: e["next"].update(wrong=""), "needs `wrong`"))
        for act, error in cases:
            record = sent(self.source, FIRST)
            act(record["editors"][0])
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                self.decide(record)

    def test_two_editors_advise_on_their_own(self):
        record = rejected(self.source)
        record["editors"][1]["advice"] = record["editors"][0]["advice"]
        with self.assertRaisesRegex(ValueError, "same advice"):
            self.decide(record)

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
