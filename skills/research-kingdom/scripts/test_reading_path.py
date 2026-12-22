"""Synthetic paragraphs only. The tests check selection, never the quality of prose."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import reading_path as rp


class ReadingPathTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "paragraphs.txt"
        self.source.write_text(
            "Contracts\nA lease expires before harvest. See the contract.\n"
            "An annual crop pays before expiry. A tree pays later.\n"
            "Returns depend on tenure. Only the holder can renew.\n"
            "Chart. Harvest dates.\n"
            "The orchard crosses the boundary. Compare the two plots.\n"
            "Units\nThe tenant moves. The trees remain.\n"
            "The next owner collects. This changes planting.\n"
            "Replacement is costly. The subsidy covers seedlings.\n"
            "Reference entry\n", encoding="utf-8")
        self.render = self.root / "pages.pdf"
        self.render.write_bytes(b"synthetic rendering A")
        self.layout = rp.layout(self.source, self.render, pages=3)
        self.layout["map_basis"] = "Two-column proof A in reading order, page 3 is the bibliography."
        for row, kind, start, end in zip(
                self.layout["units"],
                "heading prose prose prose caption prose table prose transition prose reference".split(),
                [1]*6 + [2]*4 + [3], [1]*5 + [2]*5 + [3]):
            row.update(page=start, end=end, kind=kind)

    def skim(self):
        return rp.skim(self.source, self.render, self.layout)

    def test_first_two_paragraphs_and_all_other_leads(self):
        pages = self.skim()
        self.assertEqual([(u["line"], u["role"]) for u in pages["1"]], [
            (1, "heading"), (2, "page_start"), (3, "page_start"), (4, "lead"),
            (5, "caption"), (6, "lead")])
        self.assertEqual(pages["1"][1]["text"], "A lease expires before harvest. See the contract.")
        self.assertEqual(pages["1"][3]["text"], "Returns depend on tenure.")
        self.assertEqual([u["role"] for u in pages["2"]],
                         ["continuation", "page_start", "page_start", "lead"])
        self.assertEqual(rp.prose_lines(pages["2"]), [8, 9, 10])
        self.assertEqual(pages["3"], [])
        self.layout["depth"] = 3
        self.assertIn("Only the holder", self.skim()["1"][3]["text"])

    def test_labels_initials_decimals_and_quotes(self):
        for line, expected in [
            ("Relevance of the study. Leases expire. Trees persist.", "Relevance of the study. Leases expire."),
            ("Conclusion. A shorter lease affects planting. Who gains?",
             "Conclusion. A shorter lease affects planting."),
            ("Question. Who plants? Who sells?", "Question. Who plants?"),
            ("Relevance of the research topic. Rents change. Harvest dates move.",
             "Relevance of the research topic. Rents change."),
            ("研究問題。誰能取得收益？合約決定。", "研究問題。誰能取得收益？"),
            ("“到期還能收成嗎？”要看合約。", "“到期還能收成嗎？”"),
            ("Рис. 2 показывает спад. Затем рост.", "Рис. 2 показывает спад."),
            ("Актуальность исследования. Выручка упала. Что изменилось?",
             "Актуальность исследования. Выручка упала."),
            ("Dr. J. Lee reports 3.6%. Later estimates differ.", "Dr. J. Lee reports 3.6%."),
            ("2. Lease length. Growers plant later. Rents change.", "2. Lease length. Growers plant later."),
            ("Task 1. Explain rent. Use leases.", "Task 1. Explain rent."),
            ("See Fig. 2. Next paragraph.", "See Fig. 2."),
        ]:
            with self.subTest(line=line):
                self.assertEqual(rp.first_sentence(line), expected)

    def test_explicit_manual_boundary(self):
        row = self.layout["units"][3]
        row["lead"] = "Returns"
        with self.assertRaisesRegex(ValueError, "boundary"):
            self.skim()
        row.update(lead="Returns depend on tenure. Only the holder can renew.",
                   boundary_note="The printed pull quote includes the following condition.")
        self.assertEqual(self.skim()["1"][3]["lead"], row["lead"])
        row["lead"] = "Someone else renews."
        with self.assertRaisesRegex(ValueError, "sentence"):
            self.skim()

    def test_midpage_focus_does_not_displace_other_leads(self):
        self.layout["units"][3]["attend"] = True
        first = self.skim()["1"]
        self.assertEqual(first[3]["role"], "focus")
        self.assertIn("Only the holder", first[3]["text"])
        self.assertEqual(rp.prose_lines(first), [2, 3, 4, 6])
        self.assertEqual(first[5]["role"], "lead")

    def test_unique_matches_only(self):
        common = "Repeated words appear on two pages."
        split = "The share paid to the tenant changes with contract duration. " + "A later line."*8
        page1, page2 = common+"\n"+split[:60], split[60:]+"\n"+common
        self.assertEqual(list(rp.locate([split, common, "Title", "Unmatched title long enough."],
                                        [page1, page2])), [(1, 2), (None, None), (None, None), (None, None)])

    def test_ambiguous_and_missing_maps_fail(self):
        row = self.layout["units"][3]
        for name, value in [("kind", "ignore"), ("page", None), ("line", 3), ("end", 4),
                            ("page", True), ("lead", "Not a quotation")]:
            original = row[name]
            row[name] = value
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.skim()
            row[name] = original
        self.layout["units"].pop()
        with self.assertRaisesRegex(ValueError, "Reconcile"):
            self.skim()

    def test_reflow_requires_new_reading(self):
        self.render.write_bytes(b"synthetic rendering B")
        with self.assertRaisesRegex(ValueError, "Stale"):
            self.skim()
        self.render.write_bytes(b"synthetic rendering A")
        self.source.write_text("Shorter.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Stale"):
            self.skim()

    def test_impressions_require_each_real_opener(self):
        copy = self.skim()
        notes = rp.impressions(copy)
        notes.update(reader="reviewer-A", context="familiar")
        self.assertEqual(set(notes["pages"]), {"1", "2"})
        notes["pages"]["1"].update(line=2, quote="expires before harvest",
                                    first_impression="The lease separates effort from the later return.")
        notes["pages"]["2"].update(line=8, quote="tenant moves",
                                    first_impression="A successor collects the return to planting.")
        rp.check_impressions(copy, notes)
        for key, wrong in [("line", 6), ("quote", "tenant sells"), ("first_impression", "ok"),
                           ("first_impression", notes["pages"]["1"]["first_impression"])]:
            old = notes["pages"]["2"][key]
            notes["pages"]["2"][key] = wrong
            with self.subTest(key=key), self.assertRaises(ValueError):
                rp.check_impressions(copy, notes)
            notes["pages"]["2"][key] = old
        self.layout["depth"] += 1
        with self.assertRaisesRegex(ValueError, "current skim"):
            rp.check_impressions(self.skim(), notes)
        del notes["pages"]["2"]
        with self.assertRaises(ValueError):
            rp.check_impressions(copy, notes)

    def test_offline_commands_are_non_destructive(self):
        layout, skim, notes = (self.root / x for x in ("layout", "skim", "notes"))
        rp.main(["map", str(self.source), str(self.render), str(layout), "--pages", "3"])
        self.assertIsNone(json.loads(layout.read_text())["units"][0]["page"])
        layout.write_text(json.dumps(self.layout), encoding="utf-8")
        rp.main(["skim", str(self.source), str(self.render), str(layout), str(skim)])
        rp.main(["record", str(skim), str(notes)])
        self.assertEqual(json.loads(notes.read_text())["pages"].keys(), {"1", "2"})
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            rp.main(["record", str(skim), str(notes)])


if __name__ == "__main__":
    unittest.main()
