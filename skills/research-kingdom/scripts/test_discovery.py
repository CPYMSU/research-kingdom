"""Synthetic custody and routing tests. Replies here are fixtures, never performance claims."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import discovery_records as dr
import opportunities as op
import personnel
import idea_studio as studio
import reverse_discovery as rd


def amend(path, **changes):
    item = dr.read(path)
    item.update(changes)
    path.write_bytes(dr.encoded(item))


def identity(run):
    return {"run": run, "session_ref": "log/" + run, "isolated": True}


def answer(root, slot, run, **fields):
    path = root / "inbox" / (slot + ".json")
    data = dr.read(path)
    row = {k: run + " explains " + k for k in data["answer"]}
    if "confidence" in row:
        row["confidence"] = "medium"
    if "locator" in row:
        row.update(locator="https://example.org/one", challenger_locator="https://example.org/two")
    row.update(fields)
    amend(path, answer=row, **identity(run))
    return path


def frame(root):
    amend(root / "frame.json", **identity("frame"),
          **{k: "Reading of " + k for k in studio.FRAME.split()})


def generate_batch(record, *, decline=False):
    root = op.paths(record)
    frame(root)
    op.generate(record)
    folder = root / "studio"
    paths = {}
    for token, entry in dr.locked(folder, "manifest")["index"].items():
        method = entry["job"]["method"]
        path = answer(folder, token, "author-" + method, status="PROPOSE")
        if decline:
            amend(path, answer={k: "NO_OPENING" if k == "status" else method + " explains " + k
                                for k in studio.DECLINE.split()})
        paths[method] = path
    return paths


def dispositions(used):
    return {k: {"action": "USE" if k in used else "ARCHIVE", "reason": "Compared alternatives for " + k}
            for k in studio.METHODS}


class Discovery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.parent = Path(folder.name)
        self.record = self.parent / "desk.json"
        dr.save(self.record, {"vote": "REJECT", "taste_score": 0, "run_id": "original-reader"})
        self.source = self.parent / "manuscript.txt"
        self.source.write_bytes(b"Orders fell after delivery priority changed.")
        self.original = self.record.read_bytes()
        self.sha = dr.digest(self.source.read_bytes())
        self.root = op.request(self.record, self.sha, "abstract", "REJECT")
        self.ideas = generate_batch(self.record)
        op.pool(self.record)
        self.form = self.root / "screen.json"
        self.candidate = dict.fromkeys(op.CANDIDATE.split(), "private supporting evidence")
        self.candidate.update({k: "Private reasoning about " + k for k in studio.SYNTHESIS.split()})
        self.candidate.update(methods=["M1"], setting="A plant offers queue priority to early buyers.",
                              question="How will paid reservations respond?",
                              stripped_setting="An early participant acquires precedence.",
                              stripped_question="How does total participation change?",
                              hypothesis="Total orders may fall", mechanism="Late buyers leave the queue",
                              predicted_difference="Orders shrink only when service is rival.")
        amend(self.form, **identity("screen"), **{k: "Reading of " + k for k in op.FINDINGS.split()},
              candidate_questions=[self.candidate], dispositions=dispositions(["M1"]))

    def submit(self, overrides=None):
        op.prepare(self.record)
        manifest = dr.locked(self.root, "manifest")
        self.files = {}
        for token, info in manifest["index"].items():
            slot = info["job"]["slot"]
            self.files[slot] = answer(self.root, token, slot, **(overrides or {}).get(slot, {}))

    def decide(self):
        op.collect(self.record)
        self.decision = self.root / "decision.json"
        choices = dr.read(self.decision)["comparison"]
        for row in choices:
            row.update({k: "Compared evidence for " + k for k in op.DECISIONS.split()})
            row.update(verdict="INVESTIGATE", sources_checked=True, feasible=True)
            for k, v in row["tests"].items():
                v.update(result=op.TESTS[k][1], reason="Evidence for " + k)
        amend(self.decision, **identity("examiner"), comparison=choices, independent_check="Considered the source.",
              screen_confirmed=True)
        return choices

    def test_no_find_needs_independent_check_and_cannot_move_grade(self):
        amend(self.form, candidate_questions=[], dispositions=dispositions([]))
        with self.assertRaises(ValueError):
            op.prepare(self.record)
        amend(self.form, no_candidate_reason="The fixed fee and risk explain the entire observation.")
        self.submit()
        self.assertEqual(len(self.files), 0)
        self.decide()
        amend(self.decision, screen_confirmed=False)
        with self.assertRaises(ValueError):
            op.finish(self.record)
        amend(self.decision, screen_confirmed=True)
        op.finish(self.record)
        report = op.check(self.record, self.source)
        self.assertIn("NO FIND", report.read_text(encoding="utf-8"))
        self.assertEqual(self.original, self.record.read_bytes())
        self.assertEqual(self.root, op.request(self.record, self.sha, "abstract", "REJECT"))
        self.assertIn("NO FIND", report.read_text(encoding="utf-8"))

    def test_pending_is_not_done(self):
        with self.assertRaisesRegex(ValueError, "PENDING"):
            op.check(self.record, self.source)
        self.assertIn("PENDING", (self.root / op.REPORT).read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            op.request(self.record, self.sha, "full", "SEND")

    def test_packets_and_roles(self):
        self.submit()
        self.assertEqual(len(self.files), 9)
        self.assertEqual(len(op.TESTS), 6)
        for slot, path in self.files.items():
            card = dr.read(self.root / "packets" / path.name)
            self.assertEqual(set(card), {"id", "setting", "question", "task", "return_fields"})
            self.assertNotIn("private", str(card))
            self.assertNotIn("REJECT", str(card))
            self.assertNotIn(self.candidate["hypothesis"], str(card))
            self.assertEqual(card["setting"] == self.candidate["stripped_setting"], slot == "D5")
        registry = personnel.registry()
        roles = registry["discovery"]["members"]
        self.assertEqual({v[0] for v in op.JOBS.values()} | {v[0] for v in studio.METHODS.values()}
                         | {"Q01", "Q03", "Q19", "Q20"}, set(roles))
        self.assertFalse(registry["discovery"]["scoring_authority"])
        self.assertEqual({r["id"] for r in registry["roles"] if r["institution"] == "taste"
                          and r["agent_id"].startswith("research_discovery_")}, set(roles))

    def test_exposed_answer_and_review_run_fail(self):
        amend(self.form, run="original-reader")
        with self.assertRaisesRegex(ValueError, "Reused"):
            op.prepare(self.record)
        self.candidate["question"] += self.candidate["hypothesis"]
        amend(self.form, run="screen", candidate_questions=[self.candidate], dispositions=dispositions(["M1"]))
        with self.assertRaisesRegex(ValueError, "Answer in packet"):
            op.prepare(self.record)

    def test_session_reuse_and_missing_evidence(self):
        self.submit()
        f = self.files["D1b"]
        amend(f, run="D1a")
        with self.assertRaisesRegex(ValueError, "Reused"):
            op.collect(self.record)
        amend(f, run="D1b", isolated=False)
        with self.assertRaisesRegex(ValueError, "isolation"):
            op.collect(self.record)
        amend(f, isolated=True, answer=dr.read(self.files["D1a"])["answer"])
        with self.assertRaisesRegex(ValueError, "Duplicate answer"):
            op.collect(self.record)
        f.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            op.collect(self.record)

    def test_recheck_and_delivery(self):
        self.submit()
        self.decide()
        op.finish(self.record)
        report = op.check(self.record, self.source)
        self.assertEqual(self.original, self.record.read_bytes())
        text = report.read_text(encoding="utf-8")
        self.assertIn("INVESTIGATE", text)
        self.assertIn("Original decision — REJECT", text)
        self.assertIn("D6 · Rediscovery", text)
        program = [sys.executable, "-B", op.__file__, "deliver", str(self.record)]
        self.assertEqual(subprocess.run(program, capture_output=True).returncode, 0)
        self.source.write_bytes(b"Revision")
        with self.assertRaisesRegex(ValueError, "Source changed"):
            op.check(self.record, self.source)
        report.write_bytes(b"Changed")
        self.assertNotEqual(subprocess.run(program, capture_output=True).returncode, 0)

    def test_triviality_overrides_optimism(self):
        self.submit({name: {"prediction": self.candidate["hypothesis"], "reason": self.candidate["mechanism"],
                            "confidence": level} for name, level in (("D1a", "high"), ("D1b", "medium"))})
        choices = self.decide()
        with self.assertRaisesRegex(ValueError, "recovered"):
            op.finish(self.record)
        choices[0]["tests"]["D1"]["result"] = "obvious"
        amend(self.decision, comparison=choices)
        with self.assertRaisesRegex(ValueError, "Failed tests"):
            op.finish(self.record)
        choices[0]["verdict"] = "DROP"
        amend(self.decision, comparison=choices)
        op.finish(self.record)
        self.assertIn("DROP", op.check(self.record).read_text(encoding="utf-8"))

    def test_opposed_predictions_cannot_be_identical(self):
        self.submit({k: {"prediction": "Prices rise"} for k in ("D2a", "D2b")})
        self.decide()
        with self.assertRaisesRegex(ValueError, "Same rival"):
            op.finish(self.record)

    def test_no_investigation_without_sources_or_feasibility(self):
        self.submit()
        choices = self.decide()
        row = choices[0]
        row["feasible"] = False
        amend(self.decision, comparison=choices)
        with self.assertRaisesRegex(ValueError, "Open tests"):
            op.finish(self.record)
        row["sources_checked"] = False
        amend(self.decision, comparison=choices)
        with self.assertRaisesRegex(ValueError, "Unverified"):
            op.finish(self.record)
        row["tests"]["D6"]["result"] = "open"
        row["verdict"] = "HOLD"
        amend(self.decision, comparison=choices)
        op.finish(self.record)

    def test_amended_answer_or_hypothesis_cannot_pass(self):
        self.submit()
        self.decide()
        amend(self.files["D4a"], recognized=True)
        with self.assertRaisesRegex(ValueError, "Reply or assignment changed"):
            op.finish(self.record)
        amend(self.form, anomaly="Revised story")
        with self.assertRaisesRegex(ValueError, "Screen changed"):
            op.finish(self.record)


    def test_distinct_reviewers_and_receipts_matter_even_if_a_role_is_renamed(self):
        self.submit()
        amend(self.files["D4a"], session_ref="log/author-M3", run="new-label")
        with self.assertRaisesRegex(ValueError, "Reused session_ref"):
            op.collect(self.record)

    def test_studio_cannot_be_bypassed_or_edit_the_reading(self):
        amend(self.form, dispositions={})
        with self.assertRaisesRegex(ValueError, "each method"):
            op.prepare(self.record)
        amend(self.form, dispositions=dispositions(["M1"]), author_finding="Reassigned to the authors")
        with self.assertRaisesRegex(ValueError, "independent source"):
            op.prepare(self.record)

    def test_eight_methods_cannot_supply_their_own_blind_votes(self):
        self.submit()
        amend(self.files["D2b"], **identity("author-M5"))
        with self.assertRaisesRegex(ValueError, "Reused"):
            op.collect(self.record)

    def test_source_and_trail_are_preserved_outside_blind_cards(self):
        self.submit()
        for path in (self.root / "packets").glob("*.json"):
            self.assertNotIn("Private reasoning", path.read_text())
            self.assertNotIn("author-M", path.read_text())
        self.decide()
        op.finish(self.record)
        text = op.check(self.record).read_text(encoding="utf-8")
        self.assertIn("author-M1 explains deep_question", text)
        self.assertIn("author-M8 explains puzzle", text)
        self.assertIn(self.candidate["deep_question"], text)
        amend(self.ideas["M4"], run="another-reader")
        with self.assertRaisesRegex(ValueError, "after lock"):
            op.check(self.record)

    def test_example_question_is_quarantined(self):
        from question_atlas import BANK
        self.candidate["deep_question"] = dr.read(BANK)["standards"][1]["deep_question"]
        amend(self.form, candidate_questions=[self.candidate])
        with self.assertRaisesRegex(ValueError, "teaching question"):
            op.prepare(self.record)

    def test_archived_idea_cannot_advance_without_provenance(self):
        amend(self.form, dispositions=dispositions([]))
        with self.assertRaisesRegex(ValueError, "traceable"):
            op.prepare(self.record)

    def test_no_raw_prediction_leak(self):
        self.candidate["stripped_question"] += self.candidate["force_a"]
        amend(self.form, candidate_questions=[self.candidate])
        with self.assertRaisesRegex(ValueError, "Answer in packet"):
            op.prepare(self.record)


class ReverseCalibration(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "private"
        rd.prepare(self.root)
        self.index = dr.locked(self.root, "manifest")["index"]

    def complete(self):
        control_error = False
        for token, entry in self.index.items():
            group = entry["job"]["group"]
            decision = "QUESTION"
            if group == "control":
                if control_error:
                    decision = "ORDINARY"
                control_error = True
            file = answer(self.root, token, "run-" + token, disposition=decision)
            amend(file, recognized=group == "classic")
        rd.collect(self.root)

    def test_anonymous_balanced_benchmark(self):
        self.assertEqual(len(self.index), 20)
        bank = dr.read(rd.BANK)
        for token, entry in self.index.items():
            card = dr.read(self.root / "packets" / (token + ".json"))
            self.assertEqual(set(card), {"setting", "id", "task", "return_fields"})
            self.assertNotIn("?", card["setting"])
            for case in bank["cases"]:
                if "source" in case:
                    self.assertNotIn(case["source"].split(" (")[0].split()[-1], card["setting"])
                self.assertTrue(all(v not in str(card) for v in case["key"].values()))
        with self.assertRaises(FileNotFoundError):
            rd.reveal(self.root)
        with self.assertRaises(ValueError):
            rd.collect(self.root)

    def test_lock_before_reveal_and_complete_grading(self):
        self.complete()
        rd.reveal(self.root)
        with self.assertRaises(ValueError):
            rd.score(self.root)
        path = self.root / "grades.json"
        grades = dr.read(path)["grades"]
        for token, row in grades.items():
            for name, mark in row.items():
                mark.update(match=True, evidence="Synthetic check of " + name)
        amend(path, **identity("judge"), grades=grades)
        result = rd.score(self.root)
        groups = result["groups"]
        self.assertEqual(groups["classic_recognized"]["n"], 8)
        self.assertEqual(groups["transfer_unrecognized"]["n"], 8)
        self.assertEqual(groups["control_unrecognized"]["false_positives"], 1)
        self.assertEqual(groups["control_unrecognized"]["recovered"], 3)
        self.assertEqual(len(result["errors"]), 1)

    def test_reject_substituted_bank_or_changed_reply(self):
        self.complete()
        changed = self.root / "other.json"
        dr.save(changed, {"version": rd.POLICY, "cases": []})
        with self.assertRaisesRegex(ValueError, "Key changed"):
            rd.reveal(self.root, changed)
        amend(next((self.root / "inbox").glob("*.json")), run="changed")
        with self.assertRaisesRegex(ValueError, "after lock"):
            rd.reveal(self.root)

    def test_custom_unpublished_round(self):
        bank = dr.read(rd.BANK)
        bank["cases"] = [bank["cases"][0], bank["cases"][-1]]
        path = self.root / "external.json"
        dr.save(path, bank)
        other = self.root / "other"
        rd.prepare(other, path)
        self.assertEqual(dr.locked(other, "manifest")["private"]["origin"], "external")
        bank["cases"][0]["classic"] = "Who was right?"
        with self.assertRaisesRegex(ValueError, "question"):
            rd.validate(bank)


if __name__ == "__main__":
    unittest.main()
