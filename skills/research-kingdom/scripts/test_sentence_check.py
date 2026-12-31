"""Regressions on invented sentences. They test the locator, never the quality of a real text."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import defensive
import sentence_check as sc


def kinds(lines, **options):
    return [item["kind"] for item in sc.scan(lines, **options)]


def quotes(lines, kind, **options):
    return [item["quote"] for item in sc.scan(lines, **options) if item["kind"] == kind]


class ScanTests(unittest.TestCase):
    def test_a_complete_passage_raises_nothing(self):
        text = ["We compare two ferry lines that share one pier. The night line carried 14% fewer passengers "
                "in 2019 than the day line because its last connecting bus leaves before the boat arrives.",
                "The Harbour Access Index (HAI) counts the hours in which a passenger can reach the pier by bus. "
                "HAI rose from 9 hours in 2018 to 14 hours in 2021, after the depot moved."]
        self.assertEqual(sc.scan(text), [])

    def test_codes_need_an_introduction_in_this_document(self):
        text = ["K1 informs the second result and K3 informs the fourth.", "K1 failed on the night line."]
        found = [i for i in sc.scan(text) if i["kind"] == "undefined-code"]
        self.assertEqual(len(found), 1, "one entry for a family of labels")
        self.assertIn("K1", found[0]["detail"])
        self.assertIn("K3", found[0]["detail"])
        self.assertEqual(found[0]["unit"], 1)
        for opening in ("K1. Passengers switch to the bus when the last boat is late.",
                        "Hypothesis 1 states that passengers switch to the bus when the last boat is late.",
                        "We expect passengers to switch to the bus when the last boat is late (K1)."):
            self.assertNotIn("undefined-code", kinds([opening, "K1 failed on the night line."]), opening)

    def test_a_source_tag_or_citation_is_no_definition(self):
        self.assertIn("undefined-code", kinds(["Night traffic fell in 40 of 67 weeks (PXRT)."]))
        self.assertIn("undefined-code", kinds(["We use PXRT (Moss and Reed, 2019) for night traffic."]))
        self.assertNotIn("undefined-code", kinds(["We use the Pier and X-Ray Traffic (PXRT) counts."]))
        self.assertNotIn("undefined-code", kinds(["We use PXRT (hourly counts at the pier gate)."]))
        self.assertNotIn("undefined-code", kinds(["We use PXRT data for night traffic."]))
        self.assertNotIn("undefined-code", kinds(["The Bureau of River and Pier Safety (BVRS) keeps the log. BVRS closed in 2021."]))
        self.assertNotIn("undefined-code", kinds(["Night boats are safer than buses (BVRS, 2021). BVRS (2019a) counts them."]))

    def test_ways_of_introducing_a_code(self):
        for text in (["Fares exclude insurance (charged at the pier, CAP). CAP rose in 2021."],
                     ["Here PXN and PXS are the calls at the north and south piers."],
                     ["Boats report through the PXRT signalling system."],
                     ["where N0 and N1 are the calls before and after the move."],
                     ["The limit is given in (K.3).", "Late calls follow from the timetable.", "x = a + b (K.3)"]):
            self.assertNotIn("undefined-code", kinds(text), text)
        self.assertIn("undefined-code", kinds(["Night traffic exceeds the limit in (K.3)."]))
        self.assertIn("undefined-code", kinds(["PXN and PXS rose after the depot moved in 2019."]))

    def test_symbols_and_the_list_of_references_are_left_out(self):
        self.assertEqual(kinds(["The stock of boats is I0=δK0 at the start, and K0 is fixed."]), [])
        works = ["References", "Moss, Ada. Night boats. Dover, NQ: Pier Press.", "Appendix A", "The depot at Dover, NQ closed in 2019."]
        found = [i["unit"] for i in sc.scan(works) if i["kind"] == "undefined-code"]
        self.assertEqual(found, [4])

    def test_locators_known_terms_and_headings_are_not_codes(self):
        text = ["GENERAL ACCOUNT OF THE PIER", "Table B.1 and Tables B.2–B.4 give the counts. See Appendix D.5 and Section 3.",
                "GDP per head in the EU-27 rose from 2018 to 2021. Chapter II covers 2022Q1.",
                "CHAPTER 1. Night boats", "This chapter describes them.",
                "Boats follow the V2.6 timetable and the K9.1 signals.",
                "Moss, A. (2019). Night boats. Pier Studies, 4(2), pp. 11–19. PXRT."]
        self.assertEqual(kinds(text), [])
        self.assertIn("undefined-code", kinds(["Traffic exceeds the limit set in (D.31)."]))
        self.assertNotIn("undefined-code", kinds(["We use PXRT for night traffic."], known={"PXRT"}))

    def test_comparisons_name_what_they_compare_with(self):
        for sentence in ("Relative volume growth was below 5% in 30 of 67 weeks.",
                         "Night departures were 68% higher around depot closures.",
                         "Night traffic rose 14%.", "The night fare then rises more."):
            self.assertEqual(kinds([sentence]), ["no-comparator"], sentence)
        for sentence in ("Night traffic grew more slowly than day traffic in 30 of 67 weeks.",
                         "Relative comfort matters less in winter (Moss, 2019).",
                         "Night departures were 68% higher than in weeks without a depot closure.",
                         "Night traffic rose 14% from 2018 to 2021.",
                         "A change in relative prices can move passengers to the bus.",
                         "The choice depends on relative waiting costs and on relative calm at the pier.",
                         "From 2018 to 2021 the depot moved twice. Night traffic rose 14%.",
                         "Night traffic rose 14% relative to the day line."):
            self.assertEqual(kinds([sentence]), [], sentence)

    def test_definite_references_need_something_to_refer_to(self):
        for sentence in ("The test required six piers.", "The night slope missed the threshold.",
                         "Neither margin varies with the fare.", "The residual was a quarter of the gain.",
                         "The ferry's ceiling must meet the depot's minimum.",
                         "Traffic was flat, excluding the top ten.", "The same cutoff applied to the day line."):
            self.assertEqual(kinds([sentence]), ["no-antecedent"], sentence)
        self.assertEqual(kinds(["這個比例說明夜班船增加了多少乘客。"]), ["no-antecedent"])
        for text in (["夜班船占全部班次的比例是三成。", "這個比例說明夜班船增加了多少乘客。"],
                     ["In the test based on calls, the night line came second."],
                     ["The benchmark price follows the day line."],
                     ["The planned test covers six piers.", *["Buses wait at the pier."] * 8, "The test began in 2019."],
                     ["We planned a test of night traffic with at least six piers. The test required more piers than replied."],
                     ["A pier passes when it has more than 40 calls a week.", "We call 40 the threshold.",
                      "The night line missed the threshold."],
                     ["Night traffic exceeds the threshold for a second boat."],
                     ["The ferry's ceiling on fares must cover the depot's minimum payment."],
                     ["Traffic was flat, excluding the top ten piers."]):
            self.assertNotIn("no-antecedent", kinds(text), text)
        far = ["The planned test covers six piers.", *["Buses wait at the pier."] * 12, "The test began in 2019."]
        self.assertIn("no-antecedent", kinds(far))

    def test_runs_of_clipped_sentences(self):
        run = "Boats leave late. Passengers take buses. Fares stay fixed. The depot moved in 2019 after a flood closed the road."
        self.assertEqual(quotes([run], "clipped-run"), ["Boats leave late. Passengers take buses. Fares stay fixed."])
        self.assertEqual(kinds(["Boats leave late. Passengers therefore take the bus, although fares stay fixed "
                                "until the depot reopens. Traffic falls."]), [])
        self.assertEqual(kinds(["Practical significance. Boats leave late. Passengers take buses."]), [])

    def test_a_catalogue_of_cases_is_listed(self):
        listed = ("The north pier opened in 2019 with 12 boats and 340 seats. The south pier followed in 2021 with 9 boats and 280 seats. "
                  "By 2024 they carried 41% and 37% of all passengers, after 44% and 21% in 2022 and 2023.")
        argued = ("A second pier pays only if it wins passengers whom the first one would lose. Where the bridge closed, nobody could be lost, "
                  "and the company kept 12 boats at one pier.")
        self.assertIn("catalogue", kinds([listed]))
        self.assertNotIn("catalogue", kinds([argued]))

    def test_counts_say_what_is_counted(self):
        self.assertEqual(kinds(["Keeping the late weeks changes the count to 41/67."]), ["bare-count"])
        self.assertEqual(kinds(["The 2021/22 season and one third (1/3) of the calls."]), [])

    def test_a_doubt_needs_its_explanation(self):
        empty = ["The change in night traffic should be interpreted with some caution.",
                 "We acknowledge that the sample of 30 piers is small.",
                 "The records cannot show whether passengers changed their habits.",
                 "Due to data limitations, we leave out the harbour line.",
                 "We now describe the estimate more cautiously.",
                 "We agree that the estimate for the night boats is uncertain.",
                 "The reviewer is right that the evidence is not strong.",
                 "In 30 lines observed from 2014 to 2019, we find no clear evidence that fares matter.",
                 "The records do not establish a relation between fares and night traffic [12,13].",
                 "The common period indicator cannot isolate the new timetable.", "This scenario cannot identify who switched.",
                 "The index does not measure waiting time.", "These two counts and the survey do not tell us why it fell.", "The interaction with rainfall is inconclusive.",
                 "The estimates change sign across specifications.", "Night traffic fell, although the magnitude is uncertain.",
                 "We treat the two channels as hypotheses.",
                 "進口額無法判斷乘客是否改變了習慣。", "該結果應謹慎解讀。"]
        for text in empty:
            self.assertIn("unexplained-doubt", kinds([text]), text)
        told = ["We agree, and we can now say why.", "We agree that the estimate is uncertain because one pier produces most of it.",
                "One more boat changes night traffic by between −5% and +12%.",
                "The estimate falls from 21% to 6% without Pier 17.",
                "The records cannot separate the two causes because nobody noted when the depot closed.",
                "The interval runs from −3% to +9%, so the direction remains uncertain.",
                "The estimates change sign because the first method counts every pier equally.", "The ferry changed its signs in May.",
                "Existing models cannot explain the queue at the pier.", "We treat the first pier as the base.",
                "The night boats adopted more cautious timetables.", "We thank the reviewers and acknowledge their support.",
                "兩種方法的權重不同。", "去掉第17號碼頭後，估計值從21%降到6%。"]
        for text in told:
            self.assertNotIn("unexplained-doubt", kinds([text]), text)

    def test_a_verdict_needs_its_analysis(self):
        bare = ["Whether the second boat shortens the queue remains open, and waits elsewhere did not follow the prediction.",
                "The results do not support the second hypothesis.", "The tests as a whole leave open whether a boat helps.",
                "Waits moved as predicted at only seven of twelve piers, which speaks against this part of the account.",
                "Elsewhere it cannot be judged.", "Влияние второго катера неясно, а очереди не следовали прогнозу.",
                "第二班船是否縮短排隊目前尚無定論，其他碼頭的等待時間也未符合預測。"]
        for text in bare:
            self.assertIn("bare-verdict", kinds([text]), text)
            self.assertTrue(defensive.gate([text], whole=True), text)
        told = ["The results do not support the second hypothesis. Arrivals doubled when the bus line opened, so that waits rose.",
                "Waits did not follow the prediction because the bus line brought twice as many passengers.",
                "The pier remains open until May.", "Above this size the channel is open.", "The office leaves the gate open at night.", "The data are open to all readers."]
        for text in told:
            self.assertNotIn("bare-verdict", kinds([text]), text)

    def test_the_abstract_carries_findings(self):
        reason = "Waits did not follow the prediction because the bus line brought more passengers."
        rows = ["Abstract", reason, "Keywords: ferries", "1. Introduction", reason]
        self.assertEqual([hit[:2] for hit in defensive.gate(rows)], [(2, "abstract")])
        self.assertEqual(defensive.gate(["Abstract. A second boat cuts waits where arrivals are steady. Demand decides what a boat is worth.",
                                         "Introduction"]), [])
        self.assertEqual([hit[1] for hit in defensive.gate(["Аннотация", "Влияние катера неясно.", "Ключевые слова: порт"])], ["abstract"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "text.md"
            for text, code in ((reason, 1), ("A second boat cuts waits.", 0)):
                path.write_text("# Abstract\n\n" + text + "\n\n# Introduction\n", encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(sc.main(["gate", str(path)]), code)

    def test_an_edit_that_adds_doubt(self):
        for old, new, words in (("Night boats cut waiting time.", "Night boats may cut waiting time.", ["may"]),
                                ("Night boats cut waiting time.", "Night boats are associated with shorter waits.", ["are associated with"]),
                                ("Night boats may cut waiting time.", "Night boats might cut waiting time.", []),
                                ("Night boats cut waiting time at 40 piers.", "Night boats cut waiting time at 41 piers.", []),
                                ("", "A second boat may run in May.", []), ("", "Our finding is preliminary.", ["preliminary"])):
            self.assertEqual(defensive.weaker(old, new), words, new)
        self.assertIsNone(defensive.closing_limit("The records cannot isolate the new boat. Waits fell by 4 minutes on all 40 piers."))
        self.assertEqual(defensive.closing_limit("Waits fell by 4 minutes. The records cannot isolate the new boat because it sailed in May."),
                         "The records cannot isolate the new boat because it sailed in May.")

    def test_the_skills_carry_the_same_search(self):
        here = Path(sc.__file__).parent / "defensive.py"
        others = [here.parents[2] / name / "scripts" / "defensive.py" for name in ("reviewer-acceptance", "surgical-revision")]
        if not all(path.exists() for path in others):
            self.skipTest("the companion Skills are not installed beside this Skill")
        for path in others:
            self.assertEqual(here.read_text(encoding="utf-8"), path.read_text(encoding="utf-8"), path)

    def test_reports_to_the_author(self):
        report = ["第 3 頁已改寫。", "《碼頭研究》第 3 頁已改寫，把夜班船與日班船分開說明。"]
        self.assertEqual(quotes(report, "bare-page", report=True), ["第 3 頁已改寫。"])
        self.assertNotIn("bare-page", kinds(report))
        mixed = ["摘要共五萬字符。", "發表資訊沿用上一版的資料。"]
        found = [i for i in sc.scan(mixed) if i["kind"] == "mixed-terms"]
        self.assertEqual(len(found), 1)
        self.assertIn("字符", found[0]["detail"])
        self.assertIn("資訊", found[0]["detail"])
        self.assertNotIn("mixed-terms", kinds(["摘要共五萬字元。", "發表資訊沿用上一版的資料。"]))

    def test_chinese_runs_and_codes(self):
        self.assertIn("clipped-run", kinds(["船晚點。乘客改搭巴士。票價不變。站場在洪水之後遷到河的另一邊。"]))
        self.assertIn("undefined-code", kinds(["夜班船未達 K1e 的要求，因此沒有增開班次。"]))
        self.assertNotIn("undefined-code", kinds(["碼頭可達指數（HAI）在夜間較低，因為末班巴士提早開出。"]))


class CompareTests(unittest.TestCase):
    def only(self, old, new):
        rows = sc.compare(old, new)
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_unchanged_and_moved_text_is_quiet(self):
        text = ["Night boats leave after the last bus.", "Fares stay fixed."]
        self.assertEqual(sc.compare(text, text), [])

    def test_deleted_paragraph_is_reported_as_whole_removal(self):
        row = self.only(["Night boats leave after the last bus.", "Fares stay fixed at every pier."],
                        ["Night boats leave after the last bus."])
        self.assertEqual(row["change"], "removed")
        self.assertEqual(row["losses"], [])

    def test_a_shorter_sentence_that_drops_its_comparator_unit_and_period(self):
        row = self.only(["Night departures rose by 14 calls a week in 2019, compared with 3 calls on the day line."],
                        ["Night departures rose by 14."])
        self.assertLessEqual({"comparator", "period"}, set(row["losses"]))
        self.assertTrue(any("day line" in phrase for phrase in row["phrases"]))

    def test_the_name_of_a_thing_can_vanish_without_any_grammar_error(self):
        row = self.only(["The index for continuing pier–hour pairs fell 3%."],
                        ["The index for continuing slots fell 3%."])
        self.assertTrue(any("pier–hour pairs" in phrase for phrase in row["phrases"]))
        self.assertTrue(any("pier–hour" in word for word in row["gone"]))
        self.assertIn("term", row["losses"])
        self.assertEqual(row["terms"], ["pier–hour pairs"])

    def test_an_observation_still_named_elsewhere_is_no_loss(self):
        old = ["We count 90 boat-days and 40 pier–hour pairs on both lines.", "The index for those pier–hour pairs fell 3%."]
        new = ["We count 90 boat-days and 40 pier-hour pairs on both lines.", "The index for those pairs fell 3%."]
        self.assertTrue(all("term" not in row["losses"] for row in sc.compare(old, new)))

    def test_an_introduction_cut_elsewhere_is_a_loss(self):
        old = ["The Harbour Access Index (HAI) counts hours with a bus.", "HAI fell on the night line in 2019."]
        rows = sc.compare(old, ["Buses reach the pier for part of the day.", "HAI fell on the night line in 2019."])
        self.assertIn("definition", rows[0]["losses"])
        self.assertIn("HAI", rows[0]["undefined"])

    def test_splitting_into_fragments_is_a_loss(self):
        row = self.only(["Passengers take the bus because the last boat leaves late and fares stay fixed."],
                        ["Passengers take buses. The boat leaves late. Fares stay fixed."])
        self.assertLessEqual({"link", "clipped"}, set(row["losses"]))
        self.assertIn("because", row["links"])

    def test_a_rewrite_may_join_its_facts_in_another_way(self):
        row = self.only(["Night fares rose because the bus stopped running, so fewer people came to the pier."],
                        ["The bus stopped running in the evening. Night fares then rose, and with the higher fare and "
                         "no bus fewer people came to the pier."])
        self.assertEqual(row["losses"], [])

    def test_a_longer_clearer_sentence_reports_no_loss(self):
        row = self.only(["Four reported."],
                        ["Only four of the ferry companies reported how many boats they own, and the planned test needed six."])
        self.assertEqual(row["losses"], [])


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def save(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def call(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = sc.main(list(args))
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue(), err.getvalue()

    def test_open_candidates_block_until_repaired_or_explained(self):
        text = self.save("final.txt", "The test required six piers.\nNight traffic fell from 2018 to 2021.\n")
        code, out, _ = self.call("scan", text, "--json")
        self.assertEqual(code, 1)
        report = json.loads(out)
        key = report["open"][0]["id"]
        for reason, expected in (("checked", 1), ("", 1), ("The heading above names the pier test planned in 2018.", 0)):
            kept = self.save("kept.json", json.dumps({key: reason}))
            self.assertEqual(self.call("scan", text, "--decisions", kept)[0], expected, reason)
        stale = self.save("kept.json", json.dumps({key: "The heading names the test.", "no-antecedent:0000000000": "Old item."}))
        code, out, _ = self.call("scan", text, "--decisions", stale)
        self.assertEqual(code, 0)
        self.assertIn("no longer", out)

    def test_word_file_and_bad_inputs(self):
        path = self.root / "final.docx"
        body = "".join(f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>" for t in
                       ("The night slope missed the threshold.", "Fares stayed fixed from 2018 to 2021."))
        with ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/'
                             f'wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>')
        code, out, _ = self.call("scan", str(path))
        self.assertEqual(code, 1)
        self.assertIn("missed the threshold", out)
        notes = "# Report\n\n- Use the `PXRT` flag, see [the list](K3.md).\n\n```sh\nrun K1 PXRT\n```\n~~~mermaid\nK3 --> PXRT\n~~~\n"
        self.assertEqual(self.call("scan", self.save("notes.md", notes))[0], 0)
        self.assertEqual(self.call("scan", self.save("empty.txt", "\n"))[0], 2)
        self.assertEqual(self.call("scan", str(self.root / "absent.txt"))[0], 2)
        self.assertEqual(self.call("scan", self.save("table.xlsx", "x"))[0], 2)

    def test_compare_command_reports_and_signals_losses(self):
        old = self.save("old.txt", "Night traffic rose 14% in 2019 compared with the day line.\nFares stay fixed.\n")
        new = self.save("new.txt", "Night traffic rose 14%.\nFares stay fixed.\n")
        code, out, _ = self.call("compare", old, new)
        self.assertEqual(code, 1)
        self.assertIn("comparator", out)
        self.assertIn("compared with the day line", out)
        self.assertEqual(self.call("compare", old, old)[0], 0)


if __name__ == "__main__":
    unittest.main()
