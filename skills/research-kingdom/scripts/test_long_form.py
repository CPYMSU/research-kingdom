import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import long_form as lf

# Keynes, The General Theory (1936). The sentences are his own.
ELEVEN = "The scale of investment depends on the relation between the rate of interest and the schedule of the marginal efficiency of capital."
TWELVE = "We devote our intelligences to anticipating what average opinion expects the average opinion to be."
THIRTEEN = "The rate of interest is the reward for parting with liquidity for a specified period."
BOOK = "To complete our theory, therefore, we need to know what determines the rate of interest. In this chapter we shall consider in more detail some of the factors which determine the prospective yield of an asset. We can gather together the threads of our argument."


def join(a, b, question, quote, written):
    return {"from": a, "to": b, "leaves": "what sets the yield and the rate", "first": "it follows from technique", "second": "it follows from opinion", "question": question,
            "carries": "the marginal efficiency of capital", "means_from": "the yield that investors expect.", "means_to": "the same.", "needed": True, "back": "the schedule now moves with opinion", "effect": "DEEPENS",
            "status": "WRITTEN", "answer": "opinion decides", "quote": quote, "written": written, "work": {name: "" for name in lf.WORK}}


class LongFormTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        for name, text in (("A", ELEVEN), ("B", TWELVE), ("C", THIRTEEN), ("book", BOOK)):
            (self.folder / f"{name}.md").write_text(text, encoding="utf-8")

    def record(self, form="monograph", language="en"):
        row = lf.card(form, [(name, self.folder / f"{name}.md") for name in "ABC"], self.folder / "book.md", language)
        row["puzzle"] = "Why can a rich country leave willing people without work?"
        for study, quote, alone in zip(row["studies"], (ELEVEN, TWELVE, THIRTEEN), ("where the yield comes from", "what limits investment", "what investors expect")):
            study.update(finding=quote[:-1], quote=quote, evidence=[study["id"] + " argument"], alone=alone, without="one of the forces", kind="DERIVED", under="a given money wage")
        row["system"] = [{"from": "expectations", "to": "investment", "says": "they set the yield", "study": "B", "quote": TWELVE, "ask": ""},
                         {"from": "interest", "to": "investment", "says": "it sets the limit", "study": "A", "quote": ELEVEN, "ask": ""},
                         {"from": "expectations", "to": "interest", "says": "fear raises the wish for money", "study": "C", "quote": THIRTEEN, "ask": ""},
                         {"from": "investment", "to": "expectations", "says": "results are carried into the future", "study": "", "quote": "", "ask": "How do results change what investors expect?"}]
        row["joins"] = [join("A", "B", "What determines the prospective yield?", TWELVE, "some of the factors which determine the prospective yield of an asset"),
                        join("A", "C", "What determines the rate of interest?", THIRTEEN, "we need to know what determines the rate of interest")]
        row["whole"].update(proposition="An economy can rest below full employment although nobody wants it.", gain="why nothing corrects it", rival="wages are too rigid", against="what falling wages do to demand", tested="the argument was worked through for falling wages",
                            steps=[{"studies": ["A", "B"], "says": "opinion moves investment"}, {"studies": ["C"], "says": "interest does not make up for it"}, {"studies": [], "says": "so demand can stay short"}],
                            status="WRITTEN", written="gather together the threads of our argument")
        for level, entry in row["levels"].items():
            entry.update(answer="no", missing="not shown")
        for level, studies in (("I", ["A", "B"]), ("III", ["A"]), ("V", ["B"]), ("VI", ["B"]), ("VII", ["B"])):
            row["levels"][level].update(answer="yes", studies=studies, quote=ELEVEN if "A" in studies and level != "I" else TWELVE, **{"from": "the level before"})
        row["levels"]["I"].update(studies=["B"])
        for level, quote in (("I", "We devote our intelligences"), ("V", "anticipating what average opinion expects"), ("VI", "to anticipating"), ("VII", TWELVE)):
            row["levels"][level]["quote"] = quote
        row["changes"] = [{"quote": "gather together the threads", "why": "the circle is open", "to": "that results change what investors expect"}]
        row["readers"] = {"next": [{"from": "A", "to": to, "asked": "What sets it?", "same": True} for to in "BC"], "order": ["A", "C", "B"]}
        for number, entry in enumerate(row["five"]):
            entry.update(answer="" if number else "demand was short", ask="What follows today?")
        if form == "thesis":
            row["provisions"] = [{"claim": "Opinion moves investment.", "studies": ["A", "B"], "stage": "ACHIEVED"}]
        else:
            row["reader"] = [{"after": "B", "before": "Investors judge the yield.", "now": "Investors judge each other."}]
        return row

    def refuses(self, row, words):
        with self.assertRaisesRegex(ValueError, words):
            lf.check(row, self.folder)

    def test_a_derived_whole_climbs_higher_than_its_parts(self):
        for form in lf.FORMS:
            row = self.record(form)
            found = lf.check(row, self.folder)
            self.assertEqual(found["decision"], "WHOLE")
            self.assertEqual((found["top"], found["alone"]), (7, 1))
            self.assertEqual(found["free"], [("B", "C")])
            for language in lf.WORDS:
                text = lf.render({**row, "language": language}, found)
                self.assertNotIn("{", text.replace('{"', ""))
                self.assertIn("-.->", text)

    def test_a_stapled_book_does_not_pass(self):
        row = self.record()
        for entry in row["joins"]:
            entry.update(first="also interesting", second="also interesting")
        self.refuses(row, "two different explanations")
        row = self.record()
        row["whole"]["proposition"] = row["studies"][0]["finding"]
        self.refuses(row, "proposition of its own")
        row = self.record()
        row["whole"]["steps"] = [{"studies": ["A"], "says": "it follows"}]
        self.refuses(row, "fewer than two")
        row = self.record()
        row["system"] = [{**row["system"][0], "from": "a", "to": "b"}, {**row["system"][1], "from": "c", "to": "d"}]
        found = lf.check(row, self.folder)
        self.assertEqual((found["blocks"], found["idle"], found["halfcircle"]), (2, ["C"], []))
        self.assertIn("more than one work", lf.render(row, found))

    def test_one_sentence_cannot_prove_everything(self):
        row = self.record()
        row["joins"][0]["written"] = row["joins"][1]["written"]
        self.refuses(row, "same sentence")
        row = self.record()
        row["levels"]["V"]["quote"] = row["levels"]["VII"]["quote"]
        self.refuses(row, "same sentence")

    def test_only_fresh_readers_close_the_whole(self):
        for change in (lambda row: row.update(readers={"next": [], "order": []}), lambda row: row["readers"].update(order=["B", "A", "C"]),
                       lambda row: row["readers"]["next"][0].update(same=False), lambda row: row["readers"]["next"].pop()):
            row = self.record()
            change(row)
            self.assertEqual(lf.check(row, self.folder)["decision"], "READ")

    def test_words_that_nobody_wrote_are_refused(self):
        for change in (lambda row: row["studies"][0].update(quote="an invented sentence"), lambda row: row["joins"][0].update(quote="an invented sentence"),
                       lambda row: row["joins"][0].update(written="an invented sentence"), lambda row: row["system"][0].update(quote="an invented sentence"),
                       lambda row: row["levels"]["V"].update(quote="an invented sentence")):
            row = self.record()
            change(row)
            self.refuses(row, "does not stand in the source")

    def test_an_exploratory_or_failed_finding_opens_questions_only(self):
        for kind in ("EXPLORATORY", "FAILED"):
            row = self.record()
            row["studies"][1]["kind"] = kind
            self.refuses(row, "cannot carry a step")
        row = self.record()
        row["studies"][1]["under"] = ""
        self.refuses(row, "under")

    def test_open_work_is_ranked_by_what_rests_on_it(self):
        row = self.record()
        row["joins"][1]["from"] = "B"
        row["readers"] = {}
        work = {name: "what do they expect?" for name in lf.WORK}
        for entry in row["joins"]:
            entry.update(status="OPEN", work=work)
        found = lf.check(row, self.folder)
        self.assertEqual(found["decision"], "RESEARCH")
        self.assertEqual([(count, entry["to"]) for count, entry in found["waiting"]], [(3, "B"), (2, "C")])
        self.assertEqual(found["falls"]["A"], ["B", "C", "whole"])
        self.assertIn("From A to B. 3 later", lf.render(row, found))
        row["joins"][0]["work"] = {**work, "wrong": ""}
        self.refuses(row, "wrong")

    def test_a_side_branch_does_not_hold_up_the_whole(self):
        row = self.record()
        work = {name: "what do they expect?" for name in lf.WORK}
        row["joins"][0].update(status="OPEN", work=work, needed=False)
        found = lf.check(row, self.folder)
        self.assertEqual((found["waiting"][0][0], found["falls"]["A"], found["loose"]), (0, ["C", "whole"], []))
        self.assertEqual(found["free"], [("B", "C")])
        self.assertIn("This is a side branch. No later step", lf.render(row, found))
        row["whole"].update(status="OPEN", work=work)
        self.assertIn("This is the last step", lf.render(row, lf.check(row, self.folder)))
        row["joins"].pop(0)
        row["readers"]["next"].pop(0)
        found = lf.check(row, self.folder)
        self.assertEqual(found["loose"], ["B"])
        self.assertIn("No join leads to or from B", lf.render(row, found))
        row["joins"][0]["needed"] = "yes"
        self.refuses(row, "needed")

    def test_reasoning_that_is_only_ready_still_has_to_be_written(self):
        row = self.record()
        row["joins"][0]["status"] = "READY"
        found = lf.check(row, self.folder)
        self.assertEqual(found["decision"], "WRITE")
        self.assertIn("have to change", lf.render(row, found))
        row["changes"] = []
        self.refuses(row, "has to change")
        row = self.record()
        row["manuscript"] = None
        self.refuses(row, "no manuscript")

    def test_circles_evidence_and_readers(self):
        row = self.record()
        found = lf.check(row, self.folder)
        self.assertEqual(found["circle"], [])
        self.assertEqual(found["halfcircle"][0], found["halfcircle"][-1])
        row["system"][3].update(study="B", quote=TWELVE)
        row["studies"][1]["evidence"] = ["The same argument"]
        row["studies"][2]["evidence"] = ["the same argument"]
        row["readers"] = {"next": [{"from": "A", "to": "B", "asked": "Who sets the yield?", "same": True}], "order": ["B", "A", "C"]}
        found = lf.check(row, self.folder)
        self.assertEqual(len(found["circle"]), 3)
        self.assertEqual(found["shared"], [("The same argument", ["B", "C"])])
        self.assertEqual(found["readers"]["wrong"], [("B", "A")])
        self.assertIn("one witness", lf.render(row, found))

    def test_a_study_that_nothing_needs(self):
        row = self.record()
        row["joins"].pop()
        row["whole"]["steps"][1]["studies"] = ["B"]
        self.refuses(row, "disagree")
        row["studies"][2]["without"] = ""
        row["readers"]["next"].pop()
        self.assertIn("**nothing in the final proposition**", lf.render(row, lf.check(row, self.folder)))

    def mapped(self, form="thesis"):
        row = self.record(form, "zh-Hant")
        primary = "krugman-d" if form == "thesis" else "friedman-b"
        item = lf.narrative.template(form, 3, primary, "north-b")
        row["narrative"] = item
        item.update(why="two scales", difference="investment is endogenous")
        for chapter, name, sentence in zip(item["chapters"], "ABC", BOOK.split(". ")):
            chapter.update(title=name, task="explain", gain="premise", remove="lose one comparison",
                           studies=[name], passage=sentence)
        for link, key in zip(item["links"], (primary, "north-b")):
            link.update(question="why " + key, kind="parallel", step=1, example=key,
                        test="compare", reread="limited", limit="different population")
        if form == "thesis":
            item["closing"].update(defence=row["provisions"][0]["claim"], objection="rival", reply="test")
        else:
            item["closing"].update(initial="always", revised="only sometimes", new_case="another region")
        return row

    def test_corpus_and_both_forms(self):
        atlas = lf.narrative.catalogue()
        self.assertGreaterEqual(len(atlas), 24)
        self.assertGreaterEqual(sum(len(x["steps"])-1 for x in atlas.values() if x["scope"]=="text"), 168)
        for form in lf.FORMS:
            row = self.mapped(form)
            result = lf.check(row, self.folder)
            self.assertEqual(result["decision"], "WHOLE")
            self.assertIn("north-b · 1 → 2", lf.render(row, result))
            row["narrative"]["links"].pop()
            self.refuses(row, "adjacent")

    def test_source_scope(self):
        for key in ("buchanan-d", "simon-d", "sen-d", "north-d", "unknown"):
            with self.assertRaisesRegex(ValueError, "cannot establish"):
                lf.narrative.template("thesis", 3, key, "north-b")
        with self.assertRaisesRegex(ValueError, "same form"):
            lf.narrative.template("monograph", 3, "nash-d", "north-b")

    def test_chapter_order_and_evidence(self):
        row = self.mapped()
        item = row["narrative"]
        item["chapters"].reverse()
        self.refuses(row, "chapter order")
        item["chapters"].reverse()
        item["links"][0]["step"] = 3
        self.refuses(row, "transition")
        item["links"][0]["step"] = 1
        item["closing"]["defence"] = "Invented"
        self.refuses(row, "defence")
        row = self.mapped("monograph")
        row["narrative"]["closing"]["initial"] = "only sometimes"
        self.refuses(row, "judgment")

    def test_map_handles_distant_returns_and_plans(self):
        row = self.mapped("monograph")
        item = row["narrative"]
        item["links"].append(dict(item["links"][1], start=1, kind="return", question="What changed?"))
        self.assertIn("1 → 3 · return", lf.render(row, lf.check(row, self.folder)))
        with self.assertRaisesRegex(ValueError, "absent"):
            lf.narrative.audit(row, None)
        for chapter in item["chapters"]:
            chapter["passage"] = ""
        self.assertEqual(len(lf.narrative.audit(row, None)), 2)
        item["chapters"][0]["studies"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "Unknown study"):
            lf.narrative.audit(row, None)

    def test_optional_map_and_strict_check(self):
        out = self.folder / "map.json"
        self.assertEqual(lf.main(["card", "thesis", "--study", f"A={self.folder / 'A.md'}",
                                 "--out", str(out), "--chapters", "4", "--primary", "nash-d",
                                 "--contrast", "north-b"]), 0)
        self.assertEqual(len(json.loads(out.read_text(encoding="utf8"))["narrative"]["links"]), 3)
        out.write_text(json.dumps(self.record()), encoding="utf8")
        self.assertEqual(lf.main(["check", str(out), "--require-map"]), 2)
        out.write_text(json.dumps(self.mapped()), encoding="utf8")
        self.assertEqual(lf.main(["check", str(out), "--require-map"]), 0)

    def test_command_line(self):
        out = self.folder / "plan.json"
        self.assertEqual(lf.main(["card", "thesis", "--study", f"A={self.folder / 'A.md'}", "--study", f"B={self.folder / 'B.md'}", "--out", str(out)]), 0)
        self.assertEqual(lf.main(["check", str(out)]), 2)
        out.write_text(json.dumps(copy.deepcopy(self.record(language="zh-Hant"))), encoding="utf-8")
        self.assertEqual(lf.main(["check", str(out)]), 0)
        self.assertIn("只有整部作品才能證明的命題", out.with_suffix(".report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
