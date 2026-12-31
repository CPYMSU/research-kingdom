"""Synthetic review records. These exercise verification logic, not scholarly quality."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import institute_scores
import readiness as gate


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.votes = self.base/"votes"
        self.votes.mkdir()
        self.plan = self.base/"plan.json"
        self.graph = dict(root="T", claims=[dict(id="T", text="The fictional table lists 11 rows",
            status="supported", reason="Counted the data rows", challenge="Excluded the table header",
            evidence=[dict(family="demo", locator="Table 1")])])
        self.spec = dict(version="fictional revision", scope="Six questions", proposition="candidate",
                         agents=["one","two","three"], visuals=["T1"], files={}, arguments={"map":"supported"},
                         system=dict(object="Reminders of a clinic", claim="A helper that people trust replaces a habit.",
                                     where="paper p. 9"))
        self.source = self.base/"paper.txt"
        self.source.write_text("Fictional candidate", encoding="utf8")
        self.lock()

    def lock(self):
        graph = self.base/"support.json"
        graph.write_text(json.dumps(self.graph), encoding="utf8")
        for name, path in (("paper",self.source),("map",graph)):
            self.spec["files"][name] = dict(path=path.name,sha256=gate.digest(path.read_bytes()))
        self.plan.write_text(json.dumps(self.spec), encoding="utf8")
        self.key = gate.manifest(self.plan)[1]
        self.rows = {}
        for agent in self.spec["agents"]:
            scores = {k: dict(grade="CAN", impact="minor", where="paper p. 1",
                             finding=f"{agent} checked {k} in the synthetic file",
                             challenge="Compared the totals with the itemized rows", action="Label units")
                      for k in gate.DIMENSIONS}
            self.rows[agent] = dict(agent=agent, run=f"test/{agent}", lock=self.key,
                                    visuals=["T1"], judgments=scores)
            if "system" in self.spec:
                self.rows[agent]["system"] = dict(verdict="SYSTEM", without_object="Help removes the habit that it replaces.",
                                                  reason="Table 1 compares regions with and without the helper.",
                                                  **({"stands": []} if "object" in self.spec["system"] else {}))
        self.save()

    def save(self):
        for agent, row in self.rows.items():
            (self.votes/(agent+".json")).write_text(json.dumps(row), encoding="utf8")

    def result(self):
        self.save()
        return gate.assess(self.plan, self.votes, self.key)

    def test_minimum_unanimous_grade_and_one_veto(self):
        self.assertEqual(self.result()["status"],"PASS")
        for row in self.rows.values():
            for item in row["judgments"].values():
                item.update(grade="YES", impact="clear")
        self.assertEqual(self.result()["status"],"PASS")
        for dim in gate.DIMENSIONS:
            with self.subTest(dim=dim):
                item = self.rows["three"]["judgments"][dim]
                item.update(grade="MUST",impact="material")
                self.assertEqual(self.result()["status"],"HOLD")
                item.update(grade="YES",impact="clear")

    def test_one_reader_who_finds_only_a_phenomenon_stops_the_clearance(self):
        row = self.rows["two"]["system"]
        row["verdict"] = "HALF"
        self.assertEqual(self.result()["status"], "PASS")
        row.update(verdict="PHENOMENON", without_object="", stands=["question", "conclusion"])
        found = self.result()
        self.assertEqual((found["status"], found["system"]["two"]), ("HOLD", "PHENOMENON"))
        self.assertIn("proves no system, and this stands when the object stands alone: question, conclusion",
                      found["holds"][0])
        whole = dict(verdict="SYSTEM", without_object="A rule.", reason="Table 1.", stands=[])
        for change in (dict(without_object=""), dict(verdict="GREAT"), dict(reason=" "), dict(stands=["question"]),
                       dict(verdict="HALF", stands=["result"]), dict(verdict="PHENOMENON", stands=["title"]),
                       dict(verdict="PHENOMENON", stands=[{}]), dict(stands=None)):
            row.update({**whole, **change})
            self.assertEqual(self.result()["status"], "INCOMPLETE", change)
        row.update(whole)
        self.assertEqual(self.result()["status"], "PASS")
        del self.rows["two"]["system"]
        self.assertEqual(self.result()["status"], "INCOMPLETE")

    def test_new_plans_name_the_widest_claim_and_earlier_ones_can_still_be_checked(self):
        gate.manifest(self.plan, new=True)
        self.assertEqual(gate.PLACES, institute_scores.PLACES)
        self.spec["system"]["where"] = "map T"
        with self.assertRaisesRegex(ValueError, "locked source"):
            self.lock()
        self.spec["system"] = dict(claim="A helper that people trust replaces a habit.", where="paper p. 9")
        self.lock()
        self.assertEqual(self.result()["status"], "PASS")
        self.rows["one"]["system"].update(verdict="PHENOMENON", without_object="")
        self.assertIn("proves no system. Table 1", self.result()["holds"][0])
        with self.assertRaisesRegex(ValueError, "names the object"):
            gate.manifest(self.plan, new=True)
        del self.spec["system"]
        self.lock()
        self.assertEqual(self.result()["status"], "PASS")
        self.assertIn("earlier plan", self.result()["system"])
        with self.assertRaisesRegex(ValueError, "widest claim"):
            gate.manifest(self.plan, new=True)

    def test_missing_or_unavailable_cannot_pass(self):
        item = self.rows["two"]["judgments"]["D1"]
        for grade in ("NA","NE"):
            item.update(grade=grade,impact="unknown")
            self.assertEqual(self.result()["status"],"INCOMPLETE")
        item.update(grade="CAN",impact="material")
        self.assertNotEqual(self.result()["status"],"PASS")
        item.update(impact="minor", challenge="TBD")
        self.assertEqual(self.result()["status"],"INCOMPLETE")
        del self.rows["two"]["judgments"]["D1"]
        self.assertEqual(self.result()["status"],"INCOMPLETE")
        self.lock()
        del self.rows["one"]
        (self.votes/"one.json").unlink()
        self.assertEqual(self.result()["status"],"INCOMPLETE")

    def test_partial_visuals_repeated_votes_and_hidden_extra(self):
        self.rows["two"]["visuals"] = []
        self.assertEqual(self.result()["status"],"INCOMPLETE")
        self.lock()
        self.rows["two"]["run"] = "test/one"
        self.assertEqual(self.result()["status"],"INCOMPLETE")
        self.lock()
        self.rows["three"]["judgments"] = self.rows["two"]["judgments"]
        self.assertEqual(self.result()["status"],"INCOMPLETE")
        self.lock()
        (self.votes/"extra.json").write_text("{}")
        self.assertEqual(self.result()["status"],"INCOMPLETE")

    def test_changed_source_or_plan_and_forged_receipt(self):
        self.rows["two"]["lock"]="another round"
        self.assertEqual(self.result()["status"],"INCOMPLETE")
        self.spec["agents"].pop()
        self.plan.write_text(json.dumps(self.spec),encoding="utf8")
        with self.assertRaisesRegex(ValueError,"Changed plan"):
            self.result()
        self.source.write_text("reflow")
        with self.assertRaisesRegex(ValueError,"Source changed"):
            self.result()
        with self.assertRaisesRegex(ValueError,"Duplicate key"):
            gate.parse(b'{"D1":"MUST","D1":"YES"}')

    def test_no_verdict_enters_an_abstract(self):
        """Neither the manuscript nor a reviewer's wording may leave a test at its verdict."""
        self.source.write_text("Abstract\nWhether the second boat helps remains open.\nIntroduction\nText.", encoding="utf8")
        self.lock()  # an earlier plan is read as before
        with self.assertRaisesRegex(ValueError, "abstract reports a verdict"):
            gate.manifest(self.plan, new=True)
        self.source.write_text("Abstract\nA second boat cuts waits.\nIntroduction\nText.", encoding="utf8")
        self.lock()
        gate.manifest(self.plan, new=True)
        item = self.rows["one"]["judgments"]["D5"]
        item["action"] = 'Add "Waits elsewhere did not follow the prediction." to the abstract'
        self.assertIn("without its analysis", " ".join(self.result()["gaps"]))
        item["action"] = 'Narrow the claim to "A second boat cuts waits where arrivals are steady."'
        self.assertEqual(self.result()["status"], "PASS")

    def test_supported_minor_votes_cannot_clear_broken_argument(self):
        row=self.graph["claims"][0]
        for state in ("unresolved","contradicted","conditional"):
            row.update(status=state, assumption="If the calendar is fixed")
            self.lock()
            self.assertEqual(self.result()["status"],"HOLD")
        self.spec["arguments"]["map"]="conditional"
        self.lock()
        self.assertEqual(self.result()["status"],"PASS")


if __name__ == "__main__":
    unittest.main()
