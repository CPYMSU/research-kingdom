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
    entry["audit"] = {"main": {"claim": "A full boat stops the next one.", "quote": quote},
                      "theory": {"answer": "yes", "before": "A full boat brings a second one.", "teaches": "A full service can keep the next one away.",
                                 "quote": quote, "elsewhere": "A crowded clinic need not attract another doctor."},
                      "cases": [{"name": "The ferry", "task": "DECIDE", "relation": "Demand or expectation", "quote": quote}],
                      "reading": {"answer": "yes", "theory": "Queues grow and nobody adds a boat."}}
    for row, idea in zip(entry["nearest"], desk.library()):
        row.update(id=idea["id"], shares="a response of others", lacks="the way back")
    return record


def whole(source, form="thesis"):
    record = desk.card(source, form=form)
    part = record["editors"][0]["whole"]
    record["editors"][0] = {**sent(source, FIRST)["editors"][0], "whole": part}
    part["chapters"] = [{"name": name, "establishes": "A fact about the ferry.", "quote": FIRST, "level": "III", "step": "A full service can keep the next one away.", "step_quote": FIRST, "without": ""} for name in ("Queues", "Piers")]
    part["joins"] = [{"from": "Queues", "to": "Piers", "state": "DERIVED", "quote": "The ferry company bought no second boat"}]
    part["beyond"] = {"answer": "yes", "what": "A full boat stops the next one.", "quote": LAST, "rests_on": ["Queues", "Piers"]}
    if form == "thesis":
        part["defended"] = [{"quote": LAST, "rests_on": []}]
    else:
        part["change"] = {"before": "Full boats bring more boats.", "after": "They do not.", "quote": LAST}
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
        record["editors"][0]["questions"]["07"].update(answer="no", missing="Nobody decides in a star.")
        text = desk.report(self.folder / "desk.json", record, self.decide(record)).read_text(encoding="utf-8")
        self.assertIn("no person has a part", text)
        self.assertNotIn("What did these people", text)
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
                root = desk.opportunities.paths(path)
                self.assertIn("PENDING", (root / desk.opportunities.REPORT).read_text(encoding="utf-8"))
                self.assertEqual(desk.opportunities.binding(path)["decision"], "REJECT" if decision else "SEND")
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
        older = sent(self.source, FIRST)
        older["protocol"] = desk.OLDER
        with self.assertRaisesRegex(ValueError, "has no `form`"):
            self.decide(older)
        del older["form"], older["editors"][0]["audit"]
        path.write_text(json.dumps(older), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "new desk reading"):
            desk.admit(path, self.source)
        path.write_text(json.dumps(sent(self.source, FIRST)), encoding="utf-8")
        newer = self.folder / "newer.md"
        newer.write_text(TEXT + " More.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "another version"):
            desk.admit(path, newer)


    def test_a_thesis_is_read_as_one_work(self):
        self.assertEqual(self.decide(whole(self.source))["decision"], "SEND")
        self.assertEqual(self.decide(whole(self.source, "monograph"))["decision"], "SEND")
        cases = ((lambda w: w["chapters"].pop(), "at least two chapters"), (lambda w: w["chapters"][0].update(level="0"), "from I to XII"),
                 (lambda w: w["chapters"][0].update(step=""), "only describes a case"), (lambda w: w["chapters"][0].update(step_quote="Nobody wrote this"), "does not stand"),
                 (lambda w: w["joins"].clear(), "follow from an earlier one"), (lambda w: w["joins"][0].update(to="Queues", **{"from": "Piers"}), "earlier chapter"),
                 (lambda w: w["joins"][0].update(quote="Nobody wrote this passage"), "does not stand"),
                 (lambda w: w["joins"][0].update(state="ANNOUNCED"), "missing"),
                 (lambda w: w["joins"][0].update(state="ANNOUNCED", missing="No reason.", ask="Why?"), "does not prove it"),
                 (lambda w: w["beyond"].update(rests_on=["Queues"]), "belongs to that chapter"), (lambda w: w["beyond"].update(answer="no", missing="Nothing."), "needs `ask`"),
                 (lambda w: w["beyond"].update(answer="no", missing="Nothing.", ask="What do both show together?"), "nothing beyond its chapters"),
                 (lambda w: w["defended"].clear(), "statements that the thesis defends"), (lambda w: w["defended"][0].update(rests_on=["Boats"]), "names of chapters"))
        for act, error in cases:
            record = whole(self.source)
            act(record["editors"][0]["whole"])
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                self.decide(record)

    def test_every_join_needs_its_own_passage(self):
        record = whole(self.source)
        part = record["editors"][0]["whole"]
        part["chapters"].append({**part["chapters"][0], "name": "Fares"})
        with self.assertRaisesRegex(ValueError, "Fares"):
            self.decide(record)
        part["joins"].append({**part["joins"][0], "to": "Fares"})
        with self.assertRaisesRegex(ValueError, "Each join needs its own"):
            self.decide(record)
        part["joins"][1] = {"from": "Piers", "to": "Fares", "state": "MISSING", "missing": "Nothing leads there.", "ask": "Why do fares come last?"}
        self.assertEqual(self.decide(record)["decision"], "SEND")

    def test_a_collection_is_rejected_by_two(self):
        record = rejected(self.source, "COLLECTION")
        with self.assertRaisesRegex(ValueError, "belongs to a thesis or a book"):
            self.decide(record)
        record["form"] = "thesis"
        for entry in record["editors"]:
            entry["whole"] = whole(self.source)["editors"][0]["whole"]
        with self.assertRaisesRegex(ValueError, "belongs to a thesis or a book"):
            self.decide(record)
        for entry in record["editors"]:
            entry["whole"]["beyond"] = {"answer": "no", "missing": "It repeats the first chapter.", "ask": "What do both show together?"}
        result = self.decide(record)
        self.assertEqual((result["decision"], result["grounds"], result["taste_score"]), ("REJECT", ["COLLECTION"], 0))

    def test_the_report_shows_the_whole(self):
        for form, language, parts in (("thesis", "en", ("The work as a whole", "Statements for the defence", "goes further than its parts", "In 1 of 3 chapters the case", "Start here", "Why do fares come last?")),
                                      ("monograph", "zh-Hant", ("整部作品", "讀者的認識怎樣改變", "整體比各章走得更遠", "只講了例子", "先從這裡做起", "Why do fares come last?"))):
            record = whole(self.source, form)
            part = record["editors"][0]["whole"]
            part["chapters"].append({**part["chapters"][0], "name": "Fares", "step": "", "level": ""})
            part["joins"].append({"from": "Piers", "to": "Fares", "state": "MISSING", "missing": "Nothing leads there.", "ask": "Why do fares come last?"})
            record["language"] = language
            text = desk.report(self.folder / f"{form}.json", record, self.decide(record)).read_text(encoding="utf-8")
            for word in parts:
                self.assertIn(word, text)

    def test_something_remains_when_the_cases_are_forgotten(self):
        def forget(entry):
            entry["audit"]["theory"] = {"answer": "no", "before": "More demand brings more supply.", "missing": "Only common sense is left.", "ask": "Why did a full boat bring no second one?"}
        record = sent(self.source, FIRST)
        forget(record["editors"][0])
        with self.assertRaisesRegex(ValueError, "nothing remains"):
            self.decide(record)
        record = rejected(self.source, "REMAINS", [FIRST])
        with self.assertRaisesRegex(ValueError, "REMAINS needs a no"):
            self.decide(record)
        for entry in record["editors"]:
            forget(entry)
        for language, words in (("en", ("The theory has to be built again", "Why did a full boat bring no second one?")), ("zh-Hant", ("需要重新構建立論", "理論獨立性"))):
            record["language"] = language
            result = self.decide(record)
            self.assertEqual((result["decision"], result["taste_score"], result["grounds"]), ("REJECT", 0, ["REMAINS"]))
            text = desk.report(self.folder / "desk.json", record, result).read_text(encoding="utf-8")
            for word in words:
                self.assertIn(word, text)

    def test_the_audits_are_answered(self):
        cases = ((lambda a: a["main"].update(claim=""), "puts first"), (lambda a: a["main"].update(quote="Nobody wrote this passage"), "does not stand"), (lambda a: a["theory"].update(teaches="In 2015 the boats stayed away."), "figure or a year"), (lambda a: a["theory"].update(teaches=a["theory"]["before"]), "thought so before"),
                 (lambda a: a["theory"].update(elsewhere=""), "elsewhere"), (lambda a: a["theory"].update(quote="Nobody wrote this passage"), "does not stand"),
                 (lambda a: a["cases"][0].update(task="COLOUR"), "`task`"), (lambda a: a["cases"][0].update(task="NONE"), "ask"), (lambda a: a["cases"][0].update(relation=""), "relation"),
                 (lambda a: a["reading"].update(answer="no"), "missing"), (lambda a: a.pop("cases"), "cases"))
        for act, error in cases:
            record = sent(self.source, FIRST)
            act(record["editors"][0]["audit"])
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                self.decide(record)

    def test_the_report_shows_the_seven_audits(self):
        record = whole(self.source)
        record["language"] = "zh-Hant"
        part = record["editors"][0]
        part["audit"]["cases"].append({"name": "A pier", "task": "NONE", "quote": LAST, "ask": "Which step does the pier decide?"})
        part["whole"]["chapters"].insert(1, {**part["whole"]["chapters"][0], "name": "Fares"})
        part["whole"]["joins"].append({"from": "Queues", "to": "Fares", "state": "MISSING", "missing": "Nothing leads there.", "ask": "Why do fares come?"})
        text = desk.report(self.folder / "desk.json", record, self.decide(record)).read_text(encoding="utf-8")
        for word in ("論文放在首位的主張", "理論獨立性", "案例必要性", "系統完整性", "反饋完整性", "跨章推論", "知識增量", "學術閱讀體驗", "都沒有用到：Fares", "會站不住：Fares", "Which step does the pier decide?", "沒有任務"):
            self.assertIn(word, text)

    def test_a_space_after_a_name_hides_nothing(self):
        record = whole(self.source)
        part = record["editors"][0]["whole"]
        name = part["beyond"]["rests_on"][0]
        for row in part["chapters"]:
            if row["name"] == name:
                row.update(name=name + " ", step="", step_quote="")
        with self.assertRaisesRegex(ValueError, "only describes a case"):
            self.decide(record)
        record = whole(self.source)
        record["editors"][0]["whole"]["joins"][0]["from"] += " "
        self.assertEqual(self.decide(record)["decision"], "SEND")
        record["form"] = "paper"
        with self.assertRaisesRegex(ValueError, "belongs to a thesis"):
            self.decide(record)

    def test_the_form_is_named(self):
        self.assertEqual(desk.form_of(self.source, None), "paper")
        with mock.patch.object(desk.desk_whole, "LONG", 10):
            with self.assertRaisesRegex(ValueError, "--form"):
                desk.form_of(self.source, None)
            self.assertEqual(desk.form_of(self.source, "paper"), "paper")
        older = sent(self.source, FIRST)
        del older["form"]
        older["protocol"] = desk.OLDER
        del older["editors"][0]["audit"]
        self.assertEqual(self.decide(older)["decision"], "SEND")
        older["protocol"] = desk.PROTOCOL
        with self.assertRaisesRegex(ValueError, "`form`"):
            self.decide(older)

if __name__ == "__main__":
    unittest.main()
