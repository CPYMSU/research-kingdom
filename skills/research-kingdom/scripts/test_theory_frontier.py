"""Synthetic structural checks. No fixture represents an independent scholarly result."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import discovery_records as dr
import idea_studio as studio
import opportunities as op
import personnel
import question_atlas as atlas
import theory_frontier as tf
from test_discovery import amend, answer, generate_batch, identity


class CreationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.record = Path(tmp.name) / "decision.json"
        dr.save(self.record, {"run": "desk", "result": "NE"})
        self.root = op.request(self.record, dr.digest(b"source"), "chapter", "NE")

    def test_no_shortcut_from_frame_to_screen(self):
        self.assertFalse((self.root / "screen.json").exists())
        with self.assertRaisesRegex(ValueError, "eight"):
            op.prepare(self.record)
        paths = generate_batch(self.record)
        self.assertEqual(set(paths), set(studio.METHODS))
        for p in paths.values():
            card = dr.read(self.root / "studio" / "packets" / p.name)
            self.assertEqual(set(card), {"id", "setting", "observation", "task", "return_fields", "decline_fields"})
            for name in ("author_finding", "anomaly", "location", "overlooked"):
                self.assertNotIn("Reading of " + name, str(card))
        paths["M2"].unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            op.pool(self.record)
        self.assertFalse((self.root / "screen.json").exists())

    def test_negative_studio_round_still_needs_synthesis_and_a_check(self):
        generate_batch(self.record, decline=True)
        op.pool(self.record)
        closed = {k: {"action": "CLOSED", "reason": "No new comparison under " + k} for k in studio.METHODS}
        amend(self.root / "screen.json", **identity("editor"), dispositions=closed, discarded="Same production identity.",
              next_step="Obtain an order history.", no_candidate_reason="Only an accounting identity was supplied.")
        op.prepare(self.record)
        op.collect(self.record)
        amend(self.root / "decision.json", **identity("examiner"), independent_check="Read each closed margin.",
              screen_confirmed=True)
        op.finish(self.record)
        text = op.check(self.record).read_text(encoding="utf-8")
        self.assertIn("NO FIND", text)
        self.assertEqual(text.count("· CLOSED"), 8)
        self.assertNotIn("INVESTIGATE", text)

    def test_completed_51_report_keeps_its_original_digest(self):
        # Exact empty result produced by the original 5.1.0 renderer and preserved as a digest.
        record = self.record.parent / "old.json"
        dr.save(record, {"legacy": "test"})
        root = op.paths(record)
        root.mkdir()
        source = dr.digest(b"source")
        b = dict(policy=op.LEGACY, review_sha256=dr.digest(record.read_bytes()), source_sha256=source,
                 scope="early", decision="HOLD")
        dr.freeze(root, "request", b)
        screen = dict(run="reader", session_ref="log1", isolated=True,
                      **{k: "A record for " + k for k in op.FINDINGS.split()},
                      candidate_questions=[], no_candidate_reason="Ordinary account suffices.")
        dr.save(root / "screen.json", screen)
        dr.dispatch(root, [], {"binding": b, "screen": screen})
        sha = dr.collect(root, dr.sessions())
        decision = dict(run="judge", session_ref="log2", isolated=True, sealed_sha256=sha,
                        independent_check="Independent check retained.", screen_confirmed=True, comparison=[])
        dr.save(root / "decision.json", decision)
        expected = "10431068d2c5cc7acd1a06c2ec13ae9ea4dc8fb3e981faa1768967ccb641b4dd"
        dr.freeze(root, "receipt", {"decision": decision, "report_sha256": expected})
        output = op.render(record, decision)
        self.assertEqual(dr.digest(output), expected)
        (root / op.REPORT).write_bytes(output)
        self.assertEqual(op.request(record, source, "early", "HOLD"), root)
        self.assertFalse((root / "frame.json").exists())
        self.assertEqual(op.check(record).read_bytes(), output)

    def test_old_policy_cannot_start_new_blind_review(self):
        with self.assertRaisesRegex(ValueError, "original release"):
            studio.generate(self.root, {"policy": op.LEGACY}, dr.sessions())

    def test_reused_creator_or_unresolved_contrast(self):
        paths = generate_batch(self.record)
        amend(paths["M4"], run="author-M2")
        with self.assertRaisesRegex(ValueError, "Reused"):
            op.pool(self.record)
        row = dr.read(paths["M4"])["answer"]
        row["prediction_b"] = row["prediction_a"].upper() + "."
        amend(paths["M4"], run="author-M4", answer=row)
        with self.assertRaisesRegex(ValueError, "prediction"):
            op.pool(self.record)

    def test_tamper_with_frame(self):
        generate_batch(self.record)
        amend(self.root / "frame.json", observation="Changed event")
        with self.assertRaisesRegex(ValueError, "frame changed"):
            op.pool(self.record)

    def test_registration_offices_and_teaching_links(self):
        people = personnel.registry()["discovery"]
        self.assertEqual(people["version"], op.POLICY)
        self.assertEqual(people["methods"], {k: v[0] for k, v in studio.METHODS.items()})
        roster = sum(people["offices"].values(), [])
        self.assertEqual(len(roster), 20)
        self.assertEqual(set(roster), set(people["members"]))
        bank = dr.read(atlas.BANK)
        self.assertEqual(atlas.render(bank), atlas.ATLAS.read_text(encoding="utf-8"))
        self.assertEqual([w["id"] for w in bank["standards"]], ["S01", "S02", "S03", "S04"])
        self.assertEqual({w["id"] for w in bank["works"]}, {f"N{i:02}" for i in range(1, 21)})
        self.assertIn("bmj.i6423", bank["works"][-1]["correction"])
        for row in bank["works"] + bank["standards"]:
            self.assertIn(row["puzzle"], atlas.render(bank))
            self.assertIn(row["deep_question"], atlas.render(bank))


class FrontierTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "lecture"
        self.bank = dr.read(atlas.BANK)
        tf.prepare(self.folder)
        self.index = dr.locked(self.folder, "manifest")["index"]

    def complete(self):
        control, theory = 0, 0
        for token, row in self.index.items():
            job = row["job"]
            run = "session-" + token
            path = answer(self.folder, token, run, status="PROPOSE")
            if job["group"] == "controls":
                control += 1
                if control > 1:
                    amend(path, answer={k: "NO_OPENING" if k == "status" else token + " " + k
                                        for k in studio.DECLINE.split()})
            else:
                theory += 1
                if theory == 1:
                    amend(path, recognized=True)
                if theory == 2:
                    answer(self.folder, token, run, status="PROPOSE",
                           deep_question=self.bank["works"][0]["deep_question"])
        tf.collect(self.folder)

    def grade(self):
        path = self.folder / "grades.json"
        grades = dr.read(path)["grades"]
        for token, axes in grades.items():
            reply = dr.read(self.folder / "inbox" / (token + ".json"))["answer"]
            for dim, mark in axes.items():
                mark.update({"pass": True, "excerpt": reply.get("choice", reply.get("closed_margin")),
                             "reason": "Mock grading fixture for " + dim})
        amend(path, **identity("outside"), grades=grades)
        return path, grades

    def test_blind_result_omits_next_questions_and_metadata(self):
        self.assertEqual(len(self.index), 24)
        for token in self.index:
            data = dr.read(self.folder / "packets" / (token + ".json"))
            self.assertEqual(set(data), {"id", "task", "result", "return_fields", "decline_fields"})
            for row in self.bank["works"] + self.bank["standards"]:
                for key in ("puzzle", "deep_question", "contrast", "title", "authors", "url"):
                    if key in row:
                        self.assertNotIn(row[key], str(data))
        with self.assertRaises(FileNotFoundError):
            tf.reveal(self.folder)
        with self.assertRaises(ValueError):
            tf.collect(self.folder)
        self.assertFalse((self.folder / "grades.json").exists())

    def test_score_separates_recognition_copying_and_control_errors(self):
        self.complete()
        tf.reveal(self.folder)
        ref = dr.locked(self.folder, "revealed")
        for row in ref.values():
            self.assertNotIn("deep_question", row)
            self.assertNotIn("methods", row)
        self.grade()
        groups = tf.score(self.folder)
        self.assertEqual(groups["theory/public/recognized"]["n"], 1)
        self.assertEqual(groups["theory/public/unrecognized"]["extensions"], 18)
        self.assertEqual(groups["theory/public/unrecognized"]["copied"], 1)
        self.assertEqual(groups["control/public/unrecognized"]["false_positives"], 1)
        self.assertEqual(groups["control/public/unrecognized"]["justified_declines"], 3)
        self.assertEqual(tf.check(self.folder), groups)
        amend(self.folder / "grades.json", run="changed-judge")
        with self.assertRaisesRegex(ValueError, "changed"):
            tf.check(self.folder)

    def test_missing_evidence_or_same_judge_fails(self):
        self.complete()
        tf.reveal(self.folder)
        path, grades = self.grade()
        token = next(iter(grades))
        amend(path, run="session-" + token)
        with self.assertRaisesRegex(ValueError, "Reused"):
            tf.score(self.folder)
        next(iter(grades[token].values()))["excerpt"] = "fabricated"
        amend(path, run="judge", grades=grades)
        with self.assertRaisesRegex(ValueError, "actual reply"):
            tf.score(self.folder)

    def test_wrong_key_and_changed_packet(self):
        self.complete()
        changed = self.folder / "other.json"
        dr.save(changed, {})
        with self.assertRaisesRegex(ValueError, "key"):
            tf.reveal(self.folder, changed)
        amend(next((self.folder / "packets").glob("*.json")), result="Other proposition")
        with self.assertRaisesRegex(ValueError, "packet changed"):
            tf.reveal(self.folder)

    def test_copy_of_published_card_is_still_public(self):
        other = self.folder / "other"
        bank = self.folder / "custom.json"
        custom = {"version": "RK-QB/1", "works": self.bank["works"][:1], "controls": self.bank["controls"][:1]}
        custom["controls"][0]["kernel"] = "A new closed comparison with an externally specified invariant."
        dr.save(bank, custom)
        tf.prepare(other, bank)
        jobs = [v["job"] for v in dr.locked(other, "manifest")["index"].values()]
        self.assertEqual({j["group"]: j["public_overlap"] for j in jobs}, {"controls": False, "works": True})

    def test_method_directions_must_differ(self):
        proposal = {k: "original " + k for k in studio.IDEA.split()}
        proposal.update(status="PROPOSE", force_a="Private return falls", force_b="private return falls!")
        with self.assertRaisesRegex(ValueError, "force_a"):
            studio.validate_idea(proposal)


if __name__ == "__main__":
    unittest.main()
