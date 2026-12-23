"""Handoff regressions on fictional work. Assertions concern records and scope."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest

import academic_records as records
import delivery_review as dr
import reading_path as rp


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name)
        self.history = self.p / "rounds"
        self.lines = [
            "Reservoir rules and allocation between farms",
            "Rain falls in winter.",
            "Which crops grow?",
            "We examine how priority rules change the allocation of stored water in drought.",
            "Under priority rights the senior farm can delay a release.",
            "If delay is feasible, a downstream crop with an earlier deadline can fail."]
        self.save("old.txt", self.lines)
        self.save("new.txt", self.lines)
        self.spec = dict(work_id="Reservoir", artifact_id="story", kind="manuscript", version="1",
                         scope="scoped", assignment="Check the framing of water allocation.",
                         coordinator_run="coordinator", editor_runs=["writer"],
                         baseline="old.txt", source="old.txt", final="new.txt", artifact="new.txt",
                         reviews=[], findings={}, fields={"TITLE": [1], "RELEVANCE": [2],
                         "RESEARCH_PROBLEM": [3], "RESEARCH_AIM": [4]}, excluded={})
        self.scope = self.p / "scope.json"
        self.counter = 0

    def save(self, name, lines):
        (self.p / name).write_text("\n".join(lines), encoding="utf-8")

    def dump(self, name, data):
        (self.p / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def whole(self):
        self.spec["scope"] = "whole"
        self.spec["fields"].update(SCIENTIFIC_RESULTS=[5], CONCLUSION=[6])
        self.spec["excluded"] = {k: "Outside this synthetic short report"
                                 for k in dr.standard_questions() if k not in self.spec["fields"]}

    def review(self):
        self.counter += 1
        self.dump(self.scope, self.spec)
        return dr.Review(self.history, self.scope)

    def anchor(self, n):
        return dict(line=n, quote=self.lines[n-1])

    def reader(self, stage, row, packet):
        name = f"{self.counter}-{stage}.json"
        self.dump(name, dict(packet_id=packet["packet_id"],
                             answers=[dict(answer=f"Synthetic reading {n} addresses {q}",
                                           recoverable=True, **self.anchor(1))
                                      for n, q in enumerate(packet["questions"])],
                             **({"unclear": []} if "unclear" in packet else {})))
        row.update(reply=name, reply_sha256=records.file_hash(self.p / name), fresh=True,
                   packet_only=True, run_id=f"reader-{stage}-{self.counter}", comparison="Reconcile the seasonal timing.")

    def fill(self, review):
        # Schema fixtures, never an assessment of the source.
        form = copy.deepcopy(review.plan)
        for group in form["comparisons"].values():
            for item in group["items"].values():
                item.update(decision=item["allowed"][0], basis="Compared drought timing in the synthetic sources.")
        for key, row in form["fields"].items():
            if review.fields[key]:
                row["evidence"] = self.anchor(review.fields[key][0])
            row.update(verdict="fulfilled", effect_on_argument=f"The function of {key} in the test.")
            for q in row["answers"]:
                row["answers"][q] = f"Synthetic evidence for {key} and {q}"
        for stage, packet in review.packets.items():
            self.reader(stage, form["readers"][stage], packet)
        for row in form["pages"].values():
            row["leads"] = dict.fromkeys(row["leads"], "support")
            row["after_reading"] = "The drought shifts the date at which release matters."
        if "craft" in form:
            form["craft"].update(entry=self.anchor(2), payoff=self.anchor(6),
                disciplinary_relationship="Time limits change the value of a right to draw water.",
                what_the_work_adds="A senior farm can delay the release past the next farm's planting season.",
                editorial_choice="Give the crop deadline before the description of winter rain.")
        for label in form["synthesis"]:
            if label == "baseline_evidence":
                form["synthesis"][label] = self.anchor(1)
            elif label != "gaps":
                form["synthesis"][label] = f"Evidence for the test's {label}."
        for key, item in form["decisions"].items():
            item.update(decision="deferred", owner="duty editor", basis=f"The timing of {key} is disputed.",
                        next_step="Compare the deadlines for the two plots.")
        return form

    def test_silent_original_failure_and_blind_reader(self):
        r = self.review()
        self.assertEqual(set(r.plan["comparisons"]["source"]["items"]), {"whole argument and rendered copy"})
        opening = r.packets["opening"]
        self.assertEqual([s["line"] for s in opening["text"]], [1, 2, 3])
        self.assertNotIn("priority", json.dumps(opening))
        self.assertNotIn("writer", json.dumps(opening))
        a = self.fill(r)
        reader = a["readers"]["opening"]
        reply = dr.read(self.p / reader["reply"])
        reply["answers"][3] = dict(answer="The crops question leaves the allocation conflict unstated.",
                                   recoverable=False, **self.anchor(3))
        self.dump(reader["reply"], reply)
        reader["reply_sha256"] = records.file_hash(self.p / reader["reply"])
        with self.assertRaisesRegex(ValueError, "Unreported gap"):
            r.verify(a)
        a["new_findings"]["drought"] = dict(impact="Readers lack the time conflict.", **self.anchor(3))
        a["decisions"]["drought"] = dict(decision="open", owner="introduction editor",
                                        next_step="Restore the conflict between irrigation dates.",
                                        basis="Winter rain does not link the claims to entitlement.")
        reader.update(gaps=["drought"])
        a["fields"]["RESEARCH_PROBLEM"].update(gaps=["drought"], verdict="gap")
        self.assertEqual(r.verify(a)["delivery"], "CANDIDATE")
        a["decisions"]["drought"].update(decision="resolved", evidence=self.anchor(3))
        with self.assertRaisesRegex(ValueError, "new gap"):
            r.verify(a)

    def test_isolation_and_quotes(self):
        self.whole()
        r = self.review()
        a = self.fill(r)
        self.assertEqual(r.verify(a)["delivery"], "FOR_CHAIR_REVIEW")
        for field, bad in [("run_id", "writer"), ("run_id", " Coordinator "), ("run_id", "reader-opening-1"),
                           ("fresh", False), ("packet_only", False), ("reply_sha256", "old")]:
            b = copy.deepcopy(a)
            b["readers"]["whole"][field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                r.verify(b)
        reader = a["readers"]["opening"]
        reply = dr.read(self.p / reader["reply"])
        for case in ("outside", "missing", "duplicate", "stale", "empty", "misquote"):
            data = copy.deepcopy(reply)
            if case == "outside":
                data["answers"][1].update(self.anchor(4))
            elif case == "missing":
                data["answers"].pop()
            elif case == "duplicate":
                data["answers"][1] = data["answers"][0]
            elif case == "stale":
                data["packet_id"] = "other draft"
            elif case == "empty":
                data["answers"][0]["answer"] = "—"
            else:
                data["answers"][0]["quote"] = "Nonexistent storage rule"
            self.dump(reader["reply"], data)
            reader["reply_sha256"] = records.file_hash(self.p / reader["reply"])
            with self.subTest(case=case), self.assertRaises(ValueError):
                r.verify(a)

    def test_functions_checked_independently_of_identical_text(self):
        r = self.review()
        a = self.fill(r)
        self.assertEqual(r.verify(a)["delivery"], "SCOPED_ONLY")
        for case in ("omission", "wrong", "blank", "stock", "duplicate", "missing", "gap"):
            b = copy.deepcopy(a)
            field = b["fields"]["RELEVANCE"]
            first, second = list(field["answers"])[:2]
            if case == "omission":
                del b["fields"]["RELEVANCE"]
            elif case == "wrong":
                field["evidence"] = self.anchor(4)
            elif case == "blank":
                field["answers"][first] = " "
            elif case == "stock":
                field["answers"][first] = "已核對。"
            elif case == "duplicate":
                field["answers"][first] = field["answers"][second].upper()+"!"
            elif case == "missing":
                del field["answers"][first]
            else:
                field.update(gaps=["hidden"])
            with self.subTest(case=case), self.assertRaises(ValueError):
                r.verify(b)

    def test_absence_and_reader_unavailable_stay_visible(self):
        self.spec["fields"]["RELEVANCE"] = []
        self.save("prior.txt", ["[RK:R1] Absent account of the stakes."])
        self.spec["reviews"] = ["prior.txt"]
        r = self.review()
        a = self.fill(r)
        with self.assertRaisesRegex(ValueError, "Unlocated"):
            r.verify(a)
        a["fields"]["RELEVANCE"].update(verdict="gap", gaps=["R1"])
        a["readers"]["opening"] = dict(unavailable="No independent run in this host.",
                                       comparison="Stakes cannot be reconstructed from a blank.", gaps=[])
        self.assertIn("opening", r.verify(a)["pending_readers"])
        a["readers"]["opening"].update(gaps=["R1"])
        self.assertEqual(r.verify(a)["delivery"], "CANDIDATE")

    def test_scope_and_version_index(self):
        self.whole()
        self.assertEqual(len(dr.template()["fields"]), 22)
        key = next(iter(self.spec["excluded"]))
        del self.spec["excluded"][key]
        with self.assertRaisesRegex(ValueError, "Excluded"):
            self.review()
        self.spec["excluded"][key] = "Requires no institutional declaration in this genre."
        index = dr.read(records.ASSETS / "INDEX.json")
        index.update(work_id=self.spec["work_id"], deliverables=[dict(kind="manuscript", version="1",
                     sha256=records.file_hash(self.p / "new.txt"), fields={"HYPOTHESES": ["Appendix"]})])
        self.dump("index.json", index)
        self.spec["index"] = "index.json"
        with self.assertRaisesRegex(ValueError, "Mapped fields"):
            self.review()
        self.spec["fields"]["HYPOTHESES"] = [4]
        del self.spec["excluded"]["HYPOTHESES"]
        self.review()
        self.spec["version"] = "2"
        with self.assertRaisesRegex(ValueError, "Pin this artifact"):
            self.review()
        del self.spec["fields"]["RESEARCH_PROBLEM"]
        with self.assertRaisesRegex(ValueError, "opening functions"):
            self.review()

    def test_aim_leak_and_duplicate_keys(self):
        self.spec["fields"]["RESEARCH_AIM"] = [2, 4]
        with self.assertRaisesRegex(ValueError, "Separate opening"):
            self.review()
        self.spec["fields"].update(RESEARCH_AIM=[4], ABSTRACT_EXPRESSION=[2])
        with self.assertRaisesRegex(ValueError, "Separate opening"):
            self.review()
        self.scope.write_text('{"stage":1,"stage":2}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            dr.read(self.scope)

    def test_opening_cannot_be_avoided_by_splitting_fields(self):
        del self.spec["fields"]["RELEVANCE"]
        with self.assertRaisesRegex(ValueError, "opening functions"):
            self.review()

    def test_generic_synthesis_cannot_stand_in_for_multiple_judgments(self):
        r = self.review()
        a = self.fill(r)
        a["synthesis"]["stakes"] = a["synthesis"]["whole_question"]
        with self.assertRaisesRegex(ValueError, "synthesis judgments"):
            r.verify(a)

    def test_pending_reader_can_return_on_the_same_unchanged_draft(self):
        r = self.review()
        a = self.fill(r)
        a["readers"]["opening"] = dict(unavailable="No separate reader in the first round.",
                                       comparison="Opening question remains untested.", gaps=[])
        self.assertEqual(r.seal(a)["delivery"], "CANDIDATE")
        self.spec["source"] = "new.txt"
        mapped = self.spec["fields"]
        self.spec["fields"] = {"TITLE": [1]}
        r = self.review()
        self.assertIn("opening", r.seal(self.fill(r))["pending_readers"])
        self.spec["fields"] = mapped
        r = self.review()
        result = r.seal(self.fill(r))
        self.assertEqual(result["pending_readers"], {})
        self.assertEqual(result["delivery"], "SCOPED_ONLY")

    def test_same_report_in_moved_folder_and_changed_report(self):
        self.save("legacy.txt", ["Lack of an earlier release date."])
        self.save("source.txt", ["[RK:W1] The crops may have distinct irrigation windows."])
        self.spec.update(reviews=["source.txt"], findings={"old": dict(source="legacy.txt", line=1,
                         quote="release date", impact="Water allocation lacks a time benchmark.")})
        r = self.review()
        r.seal(self.fill(r))
        self.spec.update(source="new.txt", reviews=[str(self.p / "source.txt")])
        self.spec["findings"]["old"]["source"] = str(self.p / "legacy.txt")
        self.assertEqual(set(self.review().issues), {"old", "W1"})
        self.save("source.txt", ["[RK:W1] A new study of greenhouse energy."])
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            self.review()

    def test_older_author_baseline_survives_two_identical_versions(self):
        self.save("first.txt", [*self.lines, "A delayed release cancels the downstream harvest."])
        self.spec["baseline"] = "first.txt"
        self.save("critique.txt", ["[RK:T] The downstream implication disappeared."])
        self.spec["reviews"] = ["critique.txt"]
        r = self.review()
        a = self.fill(r)
        items = a["comparisons"]["baseline"]["items"]
        key = next(k for k in items if k.startswith("delete"))
        items[key].update(decision="gap", gaps=["T"])
        self.assertEqual(r.verify(a)["delivery"], "CANDIDATE")
        items[key]["gaps"] = []
        with self.assertRaisesRegex(ValueError, "unresolved comparison"):
            r.verify(a)
        del items[key]
        with self.assertRaisesRegex(ValueError, "coverage"):
            r.verify(a)

    def test_original_report_beyond_adopted_items(self):
        self.save("full.txt", ["Original consultation", "[RK:W] Who decides when to release?",
                               "The timing of water is missing from the relevance paragraph."])
        self.spec.update(reviews=["full.txt"])
        r = self.review()
        a = self.fill(r)
        work = a["unmarked"]["full.txt"]
        self.assertEqual(set(work), {"1", "3"})
        work["1"].update(treatment="context", basis="The first line is the consultation heading.")
        with self.assertRaisesRegex(ValueError, "line 3"):
            r.verify(a)
        work["3"].update(treatment="linked", basis="The timing decision is part of the earlier objection.")
        with self.assertRaisesRegex(ValueError, "substantive"):
            r.verify(a)
        work["3"]["ids"] = ["W"]
        self.assertEqual(r.verify(a)["delivery"], "CANDIDATE")

    def test_original_data_can_refute_an_objection(self):
        self.save("data.txt", ["The downstream farm has the earlier deadline.", "Original series."])
        self.save("prior.txt", ["[RK:D] The upstream deadline comes first."])
        self.spec.update(reviews=["prior.txt"])
        r = self.review()
        a = self.fill(r)
        a["decisions"]["D"].update(decision="refuted", evidence=self.anchor(6), checked_by="coordinator",
                  support=dict(source="data.txt", line=1, quote="downstream farm has the earlier deadline"),
                  basis="The release log identifies the downstream crop as the earlier one.")
        self.assertEqual(r.seal(a)["delivery"], "SCOPED_ONLY")
        self.assertIn("D", dr.current(self.history, self.scope)["support"])
        self.save("data.txt", ["The downstream farm has the earlier deadline.", "Replacement series."])
        with self.assertRaisesRegex(ValueError, "Changed evidence"):
            dr.current(self.history, self.scope)

    def test_reader_isolation_survives_rounds(self):
        r = self.review()
        r.seal(self.fill(r))
        self.spec.update(source="new.txt", editor_runs=[], coordinator_run="coordinator2")
        r = self.review()
        a = self.fill(r)
        for run in ("writer", "coordinator", "reader-opening-1"):
            a["readers"]["opening"]["run_id"] = run
            with self.subTest(run=run), self.assertRaisesRegex(ValueError, "fresh isolated"):
                r.verify(a)

    def test_tagged_and_legacy_items_pin_their_sources(self):
        self.save("note.txt", ["The farms have distinct deadlines.", "Initial evidence."])
        self.save("log.txt", ["p2 [RK:R1] Senior farms may divert too late."])
        self.spec.update(reviews=["log.txt"], findings={"legacy": dict(source="note.txt", line=1,
                         quote="distinct deadlines", impact="The downstream timing is missing.")})
        r = self.review()
        a = self.fill(r)
        self.assertEqual(set(a["decisions"]), {"legacy", "R1"})
        b = copy.deepcopy(a)
        del b["decisions"]["legacy"]
        with self.assertRaisesRegex(ValueError, "ledger"):
            r.verify(b)
        a["decisions"]["legacy"].update(decision="refuted", evidence=self.anchor(6), checked_by="coordinator",
                                         basis="The earlier deadline is explicit in the last line.")
        r.seal(a)
        self.save("note.txt", ["The farms have distinct deadlines.", "Revised evidence."])
        with self.assertRaisesRegex(ValueError, "Changed source"):
            dr.current(self.history, self.scope)

    def test_out_of_scope_survives_new_round(self):
        self.save("log.txt", ["[RK:W] Crop example leaves the allocation problem implicit."])
        self.spec["reviews"] = ["log.txt"]
        r = self.review()
        a = self.fill(r)
        a["decisions"]["W"]["decision"] = "out_of_scope"
        self.assertEqual(r.seal(a)["delivery"], "CANDIDATE")
        self.spec.update(source="new.txt", reviews=[], version="2")
        r = self.review()
        a = self.fill(r)
        self.assertEqual(set(a["decisions"]), {"W"})
        a["decisions"]["W"].update(decision="resolved", evidence=self.anchor(2), checked_by="coordinator")
        with self.assertRaisesRegex(ValueError, "unchanged"):
            r.verify(a)
        self.lines[1] = "A late release preserves upstream options but can end the downstream crop."
        self.save("fixed.txt", self.lines)
        self.spec.update(final="fixed.txt", artifact="fixed.txt")
        r = self.review()
        a = self.fill(r)
        a["decisions"]["W"].update(decision="resolved", basis="Outside scope.", evidence=self.anchor(2),
                                    checked_by="coordinator")
        with self.assertRaisesRegex(ValueError, "Scope"):
            r.verify(a)
        a["decisions"]["W"].update(basis="The two farms' timing conflict is explicit in the revised line.")
        self.assertEqual(r.seal(a)["delivery"], "SCOPED_ONLY")
        self.assertEqual(dr.current(self.history, self.scope)["open"], {})
        with self.assertRaisesRegex(ValueError, "continue"):
            self.review()
        self.spec.update(source="fixed.txt", baseline="new.txt")
        self.save("new.txt", ["Historical draft edited."])
        with self.assertRaisesRegex(ValueError, "baseline"):
            self.review()

    def test_an_edit_closes_nothing_until_someone_else_checks_it(self):
        self.save("log.txt", ["[RK:W] Readers cannot tell what the release rule decides."])
        self.spec.update(reviews=["log.txt"])
        r = self.review()
        a = self.fill(r)
        r.seal(a)
        self.lines[1] = "Rain falls in winter, so the date of each release decides which farm can plant."
        self.save("fixed.txt", self.lines)
        self.spec.update(source="new.txt", final="fixed.txt", artifact="fixed.txt", reviews=[],
                         editor_runs=["second editor"], coordinator_run="coordinator2")
        r = self.review()
        a = self.fill(r)
        a["decisions"]["W"].update(decision="resolved", evidence=self.anchor(2),
                                    basis="The revised line says the release date decides who can plant.")
        for run in ("", None, "Second Editor ", "writer"):  # 'writer' edited the first round
            a["decisions"]["W"]["checked_by"] = run
            with self.subTest(run=run), self.assertRaisesRegex(ValueError, "checked_by"):
                r.verify(a)
        a["decisions"]["W"]["checked_by"] = "checker"
        self.assertEqual(r.verify(a)["delivery"], "SCOPED_ONLY")

    def test_wording_only_the_author_can_change_stays_open_until_they_answer(self):
        self.save("log.txt", ["[RK:A] The approved title hides which farm decides."])
        self.save("author.txt", ["Keep the title as it is.", "Change the second line if you like."])
        self.spec["reviews"] = ["log.txt"]
        r = self.review()
        a = self.fill(r)
        row = a["decisions"]["A"]
        row.update(decision="ask_author", owner="the author", basis="The title is approved wording.",
                   next_step="Ask whether 'Senior farms and the timing of water' may replace the title.")
        with self.assertRaisesRegex(ValueError, "exact line"):
            r.verify(a)
        row["evidence"] = self.anchor(1)
        result = r.verify(a)
        self.assertEqual((result["delivery"], set(result["open"])), ("CANDIDATE", {"A"}))
        row.update(decision="kept_by_author", basis="The author read the proposed title and kept the original.")
        with self.assertRaisesRegex(ValueError, "author's own words"):
            r.verify(a)
        row["support"] = dict(source="author.txt", line=1, quote="Keep the title as it is.")
        self.assertEqual(r.seal(a)["delivery"], "SCOPED_ONLY")
        self.save("author.txt", ["Keep the title as it is.", "Change nothing."])
        with self.assertRaisesRegex(ValueError, "Changed evidence"):
            dr.current(self.history, self.scope)

    def test_flagged_sentences_are_repaired_explained_or_left_open(self):
        self.lines[4] = "The test required six farms."
        self.save("old.txt", self.lines)
        self.save("new.txt", self.lines)
        self.assertEqual(self.review().plan["sentences"], {}, "a scoped round covers changed paragraphs")
        self.save("old.txt", [*self.lines[:4], "Six farms were needed.", self.lines[5]])
        r = self.review()
        a = self.fill(r)
        key, = a["sentences"]
        self.assertEqual(a["sentences"][key]["line"], 5)
        for answer in ("", "已核對", "checked"):
            a["sentences"][key]["reason"] = answer
            with self.subTest(answer=answer), self.assertRaisesRegex(ValueError, "line 5"):
                r.verify(a)
        a["sentences"][key]["gaps"] = ["test"]
        with self.assertRaisesRegex(ValueError, "open finding"):
            r.verify(a)
        a["new_findings"]["test"] = dict(impact="Readers cannot tell which test needed six farms.", **self.anchor(5))
        a["decisions"]["test"] = dict(decision="open", owner="editor", basis="No earlier line mentions a test.",
                                      next_step="Name the comparison that needs six farms.")
        self.assertEqual(r.verify(a)["delivery"], "CANDIDATE")
        del a["new_findings"]["test"], a["decisions"]["test"]
        a["sentences"][key].update(gaps=[], reason="The table heading above this line names the storage test.")
        self.assertEqual(r.seal(a)["delivery"], "SCOPED_ONLY")
        self.spec.update(source="new.txt", version="2")
        self.whole()
        again = self.review().plan["sentences"][key]
        self.assertIn("storage test", again["reason"], "an unchanged sentence keeps its explanation")

    def test_sentences_the_independent_reader_could_not_use(self):
        self.whole()
        r = self.review()
        self.assertIn("without asking the author", r.packets["whole"]["unclear"])
        self.assertNotIn("unclear", r.packets["opening"])
        a = self.fill(r)
        row = a["readers"]["whole"]
        reply = dr.read(self.p / row["reply"])

        def answer(**changes):
            data = {**reply, **changes}
            self.dump(row["reply"], data)
            row["reply_sha256"] = records.file_hash(self.p / row["reply"])

        without = {k: v for k, v in reply.items() if k != "unclear"}
        reply = without
        answer()
        with self.assertRaisesRegex(ValueError, "needs the list"):
            r.verify(a)
        crops = dict(self.anchor(3), missing="Whose crops, and what depends on them?")
        answer(unclear=[crops])
        with self.assertRaisesRegex(ValueError, "each of the 1 sentences"):
            r.verify(a)
        row["unclear"] = [dict(gaps=[], evidence=self.anchor(3))]
        with self.assertRaisesRegex(ValueError, "supplies what was missing"):
            r.verify(a)
        row["unclear"][0]["evidence"] = self.anchor(4)  # this document does say it, one line later
        self.assertEqual(r.verify(a)["delivery"], "FOR_CHAIR_REVIEW")
        row["unclear"][0] = dict(gaps=["crops"], evidence={"line": None, "quote": ""})
        with self.assertRaisesRegex(ValueError, "open finding IDs"):
            r.verify(a)
        a["new_findings"]["crops"] = dict(self.anchor(3), impact="A reader cannot tell whose crops are meant.")
        a["decisions"]["crops"] = dict(dr.new_action(), decision="open", basis="The reader asked whose crops are meant.",
                                       next_step="Name the farm in line 3.", owner="writer")
        result = r.verify(a)
        self.assertEqual((result["delivery"], list(result["open"])), ("CANDIDATE", ["crops"]))
        answer(unclear=[dict(crops, quote="Which boats sail?")])
        with self.assertRaisesRegex(ValueError, "quote missing"):
            r.verify(a)

    def test_known_terms_and_slides(self):
        self.lines[4] = "Under PXR the senior farm can delay a release. Rain stops. Crops wait. Farms lose."
        self.save("new.txt", self.lines)
        kinds = lambda: sorted(k.partition(":")[0] for k in self.review().plan["sentences"])
        self.assertEqual(kinds(), ["clipped-run", "undefined-code"])
        self.spec["known_terms"] = ["PXR"]
        self.assertEqual(kinds(), ["clipped-run"])
        self.spec["kind"] = "presentation"
        self.assertEqual(kinds(), [])
        self.spec["known_terms"] = "PXR"
        with self.assertRaisesRegex(ValueError, "known terms"):
            self.review()

    def test_what_an_edit_dropped_needs_an_answer(self):
        self.save("old.txt", [*self.lines[:4],
                  "Under priority rights the senior farm can delay a release longer than a junior farm because it draws first.",
                  self.lines[5]])
        r = self.review()
        items = r.plan["comparisons"]["source"]["items"]
        key, = [k for k in items if k.startswith("lost ")]
        self.assertIn("comparator", key)
        self.assertIn("link", key)
        self.assertTrue(any("junior farm" in words for words in items[key]["words"]))
        a = self.fill(r)
        a["comparisons"]["source"]["items"][key]["basis"] = "ok"
        with self.assertRaisesRegex(ValueError, "Missing basis"):
            r.verify(a)
        a["comparisons"]["source"]["items"][key].update(decision="stated-nearby", basis="Line 4 names the junior farm.")
        r.verify(a)
        self.save("old.txt", self.lines)
        self.assertFalse(any(k.startswith("lost ") for k in self.review().plan["comparisons"]["source"]["items"]))

    def test_changed_sources_or_reader_reply_invalidate_handoff(self):
        r = self.review()
        a = self.fill(r)
        r.seal(a)
        self.assertEqual(dr.current(self.history, self.scope)["round"], 1)
        self.save("new.txt", ["Substituted delivery."])
        with self.assertRaisesRegex(ValueError, "changed after review"):
            dr.current(self.history, self.scope)
        self.save("new.txt", self.lines)
        self.save(a["readers"]["opening"]["reply"], ["Replaced reply."])
        with self.assertRaisesRegex(ValueError, "Changed reader"):
            dr.current(self.history, self.scope)
        receipt = self.history / "round-000001.json"
        envelope = dr.read(receipt)
        envelope["record"]["delivery"] = "FINAL"
        self.dump(receipt, envelope)
        with self.assertRaisesRegex(ValueError, "Altered"):
            dr.current(self.history, self.scope)

    def paginated(self):
        self.whole()
        self.spec.update(artifact="proof.pdf")
        self.save("proof.pdf", ["A rendering used by a manual mapper."])
        with self.assertRaisesRegex(ValueError, "page map"):
            self.review()
        self.spec.update(layout="layout.json", impressions="initial.json")
        layout = rp.layout(self.p / "new.txt", self.p / "proof.pdf", 1)
        layout.update(map_basis="Page one read in the typeset copy.")
        for unit in layout["units"]:
            unit.update(page=1, end=1)
        layout["units"][0]["kind"] = "heading"
        self.dump("layout.json", layout)
        first = rp.impressions(rp.skim(self.p / "new.txt", self.p / "proof.pdf", layout))
        first.update(reader="prior-editor", context="familiar")
        first["pages"]["1"].update(first_impression="The first two sentences describe agronomy.",
                                    **self.anchor(2))
        self.dump("initial.json", first)
        return self.review()

    def test_word_map_is_bound_to_the_reviewed_artifact(self):
        self.paginated()
        self.save("editable.docx", ["A revised source with different formatting."])
        self.spec.update(artifact="editable.docx", render="proof.pdf")
        layout = dr.read(self.p / "layout.json")
        layout["docx_sha256"] = "0"*64
        self.dump("layout.json", layout)
        with self.assertRaisesRegex(ValueError, "Stale Word"):
            self.review()

    def test_scholarly_entrance_uses_the_literal_lead_and_real_contribution(self):
        self.lines[1] += " Which farm is paid first?"
        self.save("new.txt", self.lines)
        r = self.paginated()
        a = self.fill(r)
        row = a["craft"]
        row["entry"] = self.anchor(1)
        with self.assertRaisesRegex(ValueError, "entrance"):
            r.verify(a)
        row["entry"] = {"line": 2, "quote": "Which farm is paid first?"}
        with self.assertRaisesRegex(ValueError, "actual lead"):
            r.verify(a)
        row["entry"]["quote"] = "Rain falls in winter."
        row["payoff"]["quote"] = "Farmers can trade timing rights."
        with self.assertRaisesRegex(ValueError, "quote missing"):
            r.verify(a)
        row["payoff"] = self.anchor(6)
        r.verify(a)
        row["what_the_work_adds"] = row["disciplinary_relationship"]
        with self.assertRaisesRegex(ValueError, "Distinguish"):
            r.verify(a)

    def test_missing_payoff_needs_an_open_finding(self):
        r = self.paginated()
        a = self.fill(r)
        a["craft"]["payoff"] = dict(line=None, quote="")
        with self.assertRaisesRegex(ValueError, "missing contribution"):
            r.verify(a)
        a["new_findings"]["lost"] = dict(impact="The rainfall comparison lacks a timing rule.", **self.anchor(2))
        a["decisions"]["lost"] = dict(decision="open", owner="editor",
                basis="The reader needs the dates of the competing claims.",
                next_step="Compare the two planting dates in the final table.")
        a["craft"]["gaps"] = ["lost"]
        self.assertEqual(r.verify(a)["delivery"], "CANDIDATE")

    def test_reflow_and_overlooked_lead(self):
        r = self.paginated()
        a = self.fill(r)
        a["pages"]["1"]["leads"]["3"] = "repair"
        with self.assertRaisesRegex(ValueError, "repair"):
            r.verify(a)
        del a["pages"]["1"]["leads"]["3"]
        with self.assertRaisesRegex(ValueError, "Leads"):
            r.verify(a)
        a["pages"]["1"]["leads"]["3"] = "context"
        a["readers"]["whole"]["run_id"] = "prior-editor"
        with self.assertRaisesRegex(ValueError, "isolated reader"):
            r.verify(a)
        a["readers"]["whole"]["run_id"] = "whole-reader"
        r.seal(a)
        self.save("proof.pdf", ["A reflow may change the opening."])
        with self.assertRaisesRegex(ValueError, "artifact"):
            dr.current(self.history, self.scope)
        with self.assertRaisesRegex(ValueError, "Stale inventory"):
            self.review()

    def test_cli_status_and_exclusive_outputs(self):
        def call(*args):
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = dr.main([str(a) for a in args])
            return code, json.loads(stdout.getvalue())
        self.save("prior.txt", ["[RK:R] One seasonal example has displaced the question."])
        self.spec.update(reviews=["prior.txt"])
        r = self.review()
        plan = self.p / "plan.json"
        packet = self.p / "question.json"
        self.assertEqual(call("plan", self.history, self.scope, plan)[1]["delivery"], "PENDING")
        self.assertEqual(dr.read(plan), r.plan)
        self.assertEqual(call("packet", self.history, self.scope, "opening", packet)[0], 0)
        self.assertEqual(dr.read(packet), r.packets["opening"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            call("plan", self.history, self.scope, plan)
        self.assertEqual(exc.exception.code, 2)
        self.dump(plan, self.fill(r))
        for action in ("check", "seal"):
            code, result = call(action, self.history, self.scope, plan)
            self.assertEqual((code, result["delivery"]), (1, "CANDIDATE"))
            self.assertEqual(self.history.exists(), action == "seal")
        self.assertEqual(call("status", self.history, self.scope)[0], 1)


if __name__ == "__main__":
    unittest.main()
