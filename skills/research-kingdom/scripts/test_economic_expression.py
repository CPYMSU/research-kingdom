"""Synthetic protocol checks. No claims about rater calibration."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import economic_blind as blind
import economic_expression as er
import institute_dispatch as dispatch
import institute_review as joint
import taste_desk as desk
import test_english_quality_audit as english
import test_institute_review as institutes
import test_taste_desk as editors


def answers(keys, quote):
    return {k: dict(location="Opening", quote=quote, answer="Transfer depends on the seller's remaining customers.",
                    reason=f"Test {k} against a fixed-cost explanation.") for k in keys}


class ExpressionTests(unittest.TestCase):
    def setUp(self):
        app = english.EnglishQualityTests()
        app.setUp()
        self.addCleanup(app.doCleanups)
        self.app = app
        self.folder = app.folder
        self.quote = "Orders moved to a new seller."
        self.ending = "A return now pays less."
        self.result = app.fixture([self.quote, self.ending]).run_audit()
        self.card = er.card(self.folder, self.result)
        self.card["reviewer"] = "fixture"
        for k, row in self.card["items"].items():
            row.update(unit="S1", quote=self.quote, met=True, reason=f"fixture {k}")

        self.card["items"]["EW16"].update(trial_cut="new", loss="identity of the successor")
        for key in ("EW18", "EW19", "EW20"):
            self.card["items"][key].update(unit="S2", quote=self.ending, prior_unit="S1",
                                          prior_quote=self.quote, change="volume to incentives")

    def test_cut_and_progression_need_actual_passages(self):
        self.card["items"]["EW20"]["prior_unit"] = "S2"
        with self.assertRaisesRegex(ValueError, "earlier"):
            self.evaluate()
        self.card["items"]["EW20"]["prior_unit"] = "S1"
        self.card["items"]["EW16"]["trial_cut"] = "invisible text"
        with self.assertRaisesRegex(ValueError, "cut"):
            self.evaluate()

    def evaluate(self):
        return er.evaluate(self.folder, self.result, self.card)

    def test_weights_and_pending(self):
        self.assertEqual(self.evaluate()["economic_english"], 100)
        for i, loss in enumerate((15, 7.5, 7.5, 10, 10)):
            for j, (code, row) in enumerate(self.card["items"].items()):
                row.update(met=i != j//4, finding=code if i == j//4 else "")
            self.assertEqual(self.evaluate()["economic_english"], 100-loss)
            self.assertEqual(self.evaluate()["score"], 80)
        self.card["items"]["EW01"]["met"] = None
        self.assertIsNone(self.evaluate()["economic_english"])
        self.result["exact_score"] = None
        self.card["items"]["EW01"]["met"] = True
        self.assertIsNone(self.evaluate()["score"])

    def test_ownership_scope_and_evidence(self):
        self.card["items"]["EW01"].update(met=False, finding="term")
        self.card["items"]["EW02"].update(met=False, finding=" TERM ")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.evaluate()
        self.card["items"]["EW02"].update(finding="separate", quote="invented passage")
        with self.assertRaisesRegex(ValueError, "outside"):
            self.evaluate()
        self.result["scope"] = "SCOPED"
        with self.assertRaisesRegex(ValueError, "inventory"):
            self.evaluate()

    def test_term_already_charged_to_elqa(self):
        self.app.error(0, 6, "VO03")
        self.result = self.app.run_audit()
        self.assertEqual(self.evaluate()["economic_english"], 90)
        self.card["items"]["EW01"].update(met=False, finding=self.app.errors[0]["error_id"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.evaluate()

    def test_cli(self):
        cli = [sys.executable, str(Path(__file__).with_name("english_quality_audit.py")), str(self.folder),
               "--manuscript", str(self.app.manuscript)]
        path = self.folder/"eres.json"
        raw = json.loads(subprocess.check_output(cli))
        self.assertNotIn("economic_expression", raw)
        subprocess.check_output(cli+["--economic-card", str(path)])
        out = json.loads(subprocess.check_output(cli+["--economics", str(path)]))
        self.assertEqual(out.pop("economic_expression")["status"], "NE")
        self.assertEqual(out, raw)

    def test_packets_and_commitment(self):
        root = self.folder/"blind"
        spec = {k: dict(location="§1", masked=True, key="secret answer", blocks=["One","Two","Three"],
                        text="An example", lesson="Private reading", original="First passage", short="First")
                for k in er.TESTS}
        blind.prepare(spec, root, self.app.source)
        for name, row in self.card["blind"].items():
            packet = blind.read(root/(name+".json"))
            self.assertNotIn("secret answer", str(packet))
            self.assertNotIn("Private reading", str(packet))
            reply = dict(id=packet["id"], reader="R"+name, run=name, receipt="fixture",
                         answer="reading", independent=True, recognized=False, withheld=True)
            if name == "transfer":
                blind.write(root/"before.json", reply)
                blind.reveal(root, root/"before.json")
                reply.update(answer="revised", commitment=blind.digest(root/"before.json"))
            blind.write(root/(name+".reply.json"), reply)
            row.update(status="MIXED", reader=reply["reader"], run=name, reason="analysis", rule="r",
                       boundary="b", sequence="321", dependencies="d", deleted="a", lost="scope",
                       before="reading", after="revised", rival="cost", recognized=False, independent=True, withheld=True)
        self.assertEqual(self.evaluate()["economic_english"], 100)
        self.card["blind"]["case"]["recognized"] = True
        with self.assertRaisesRegex(ValueError, "exposed"):
            self.evaluate()
        self.card["blind"]["case"]["recognized"] = False
        (root/"before.json").write_text("{}", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "commitment"):
            self.evaluate()

    def test_desk_and_institute_seals(self):
        app = institutes.InstituteReviewTests()
        app.setUp()
        self.addCleanup(app.doCleanups)
        app.source.write_text(editors.TEXT+"\n\n"+app.source.read_text(), encoding="utf8")
        record = editors.sent(app.source, editors.FIRST)
        app.field["id"] = "economics"
        with self.assertRaisesRegex(ValueError, "economics"):
            app.native_plan(desk=app.file("desk.json", record))
        record["expression_policy"] = er.POLICY
        editor = record["editors"][0]
        editor.update(economics=answers(er.DESK, editors.FIRST), expression_tags=["DILUTION"])
        self.assertEqual(desk.check(record, app.folder)["decision"], "SEND")
        del editor["economics"]["puzzle"]
        with self.assertRaisesRegex(ValueError, "puzzle"):
            desk.check(record, app.folder)
        editor["economics"] = answers(er.DESK, editors.FIRST)
        plan = app.native_plan(desk=app.file("desk.json", record))
        self.assertEqual(plan["expression_policy"], er.POLICY)
        for role in er.LENSES:
            self.assertNotIn("economic_expression", str(dispatch.first_card(plan, role)))
            self.assertIn("economic_expression", dispatch.review_instruction(plan, role))
            data = app.native_inputs(role, 80)
            with self.assertRaisesRegex(ValueError, "ERES"):
                app.native_seal(role, 80, inputs=data)
            row = joint.read(data[-1])
            app.file(data[-1].name, dict(row, economic_expression=answers(er.LENSES[role], institutes.QUOTE)))
            app.native_seal(role, 80, inputs=data)


if __name__ == "__main__":
    unittest.main()
