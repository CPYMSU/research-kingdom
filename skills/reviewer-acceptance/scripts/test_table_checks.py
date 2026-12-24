"""Synthetic reply checks, including a decoy number in another sample."""
import csv
import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_reply
from table_checks import FIELDS, check_one, known, numbers, table_warnings


PAPER = """# Table 2. School-clustered estimates

| Outcome | Estimate | SE | p | Schools |
| --- | ---: | ---: | ---: | ---: |
| Rural | +1.20 | 0.50 | 0.020 | 24 |
| Urban | +0.90 | 0.55 | 0.110 | 30 |
| Rural minus urban | +0.30 | 0.74 | 0.690 | 54 |

Table 3. Pilot
| Outcome | Estimate |
| --- | --- |
| Rural minus urban | −0.30 |
"""
APP = """Table S1. Follow-up
Group | Share | p
--- | --- | ---
Linked | 5.30% | <0.01
"""
REPLY = "We report a rural minus urban difference of +0.30 days in Table 2."
ROW = dict(zip(FIELDS, ["1", "paper", "Table 2", "Rural minus urban", "Estimate", "difference of +0.30 days"]))


def compare(text=REPLY, paper=PAPER, app=APP, **changes):
    check_one({**ROW, **changes}, [("1", text)], {"paper": paper, "appendix": app})


class TableChecks(unittest.TestCase):
    def test_wrong_table_even_when_number_in_appendix_or_another_table(self):
        self.assertEqual(list(table_warnings(REPLY, PAPER, APP)), [])
        bad = REPLY.replace("+", "−")
        self.assertEqual(len(list(table_warnings(bad, PAPER, APP))), 1)
        with self.assertRaisesRegex(ValueError, "differs"):
            compare(bad, claim="difference of −0.30 days")

    def test_same_table_wrong_row_or_column(self):
        compare()
        for args in (dict(row="Urban"), dict(column="SE"), dict(column="p")):
            with self.subTest(args=args), self.assertRaisesRegex(ValueError, "differs"):
                compare(**args)

    def test_ambiguous_sources_do_not_pass(self):
        for paper in (PAPER + "\n" + PAPER, PAPER.replace("| Rural |", "| Rural minus urban |"),
                      PAPER.replace("| SE |", "| Estimate |"), PAPER.replace("| ---: |", "| missing |"),
                      PAPER.replace("0.30", "0.30 (0.74)"), PAPER.replace("0.30", "0.30**")):
            with self.subTest(paper=paper[:40]), self.assertRaises(ValueError):
                compare(paper=paper)

    def test_wrong_binding(self):
        for args in (dict(source="draft"), dict(source="appendix"), dict(response="2"),
                     dict(table="Table 3"), dict(claim="difference of 0.45 days"),
                     dict(text=REPLY + " " + REPLY), dict(text="> " + REPLY),
                     dict(text=REPLY + " See Table 3.")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                compare(**args)

    def test_unit_relation_and_sign_are_part_of_the_number(self):
        args = dict(source="appendix", table="Table S1", row="Linked")
        compare("Table S1 gives p < .010.", claim="p < .010", column="p", **args)
        compare("Table S1 gives 5.3%.", claim="gives 5.3%", column="Share", **args)
        for col, sample in (("Share", "5.30"), ("Share", "−5.3%"), ("p", "= 0.01"), ("p", "≤0.01")):
            with self.subTest(sample=sample), self.assertRaisesRegex(ValueError, "differs"):
                compare(f"Table S1 gives {sample}.", claim=f"gives {sample}", column=col, **args)

    def test_fragment_cannot_clip_a_number(self):
        for sample in ("−0.30", "0.30%", "< 0.30", "0.305", "10.30"):
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                compare(f"Table 2 shows {sample}.", claim="0.30")

    def test_typography_cannot_hide_a_mismatch(self):
        for token in ("–0.30", "− 0.30", "－0.30", "＜0.30", "0.30％", "0.30–0.45"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                compare(f"Table 2 reports {token} days.", claim=f"reports {token} days")
        compare("Table 2 reports − 0.30 days.", paper=PAPER.replace("+0.30", "–0.30"),
                claim="reports -0.30 days")

    def test_subtable_is_a_separate_location(self):
        for caption in ("Table 2.1", "Table 2(a)", "Table 2a", "Table 20"):
            with self.subTest(label=caption):
                with self.assertRaises(ValueError):
                    compare(text=REPLY.replace("Table 2", caption))
                with self.assertRaises(ValueError):
                    compare(paper=PAPER.replace("Table 2", caption))
                compare(text=REPLY.replace("Table 2", caption), table=caption,
                        paper=PAPER.replace("Table 2", caption))

    def test_counts_and_rounding(self):
        compare("Table 2 covers 54 schools.", claim="54 schools", column="Schools")
        with self.assertRaisesRegex(ValueError, "differs"):
            compare("Table 2 covers 45 schools.", claim="45 schools", column="Schools")
        self.assertTrue(known(next(numbers("1.2"))[1], {next(numbers("1.23"))[1]}))
        with self.assertRaises(ValueError):
            compare(paper=PAPER.replace("0.30", "0.301"))

    def test_loose_scan(self):
        for left, right, expected in (("−0.3", "+0.3", False), ("0.30%", "0.30", False),
                                      ("p < 0.01", "p = .01", False), ("p ≤ .02", "p <= 0.020", True),
                                      ("0.05", "0.050", True), ("-0.5%", "−0.50%", True)):
            with self.subTest(left=left):
                self.assertEqual(known(next(numbers(left))[1], {next(numbers(right))[1]}), expected)

    def run_checker(self, reply, rows=None, fields=FIELDS):
        with tempfile.TemporaryDirectory() as tmp:
            index = Path(tmp) / "cells.csv"
            with index.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(fields)
                writer.writerows(rows or [])
            args = ["check_reply.py", "--cells", str(index)]
            for name, txt in (("reply", reply), ("manuscript", PAPER), ("appendix", APP),
                              ("report", "1. Compare the two groups.\n2. Discuss the term.")):
                path = Path(tmp) / (name + ".md")
                path.write_text(txt, encoding="utf-8")
                args += ["--" + name, str(path)]
            with patch.object(sys, "argv", args), redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
                return check_reply.main(), out.getvalue()

    def test_cli_bom_duplicate_and_missing_ids(self):
        first = "Response 1\n" + REPLY
        second = "Response 2\nWe agree. Section 3 now specifies the term of follow-up."
        good = first + "\n" + second
        status, _ = self.run_checker(good, [list(ROW.values())])
        self.assertEqual(status, 0)
        status, message = self.run_checker(first + "\n" + first, [list(ROW.values())])
        self.assertEqual(status, 1)
        self.assertIn("matching response label, found 2", message)
        self.assertIn("coverage of comment labels 2", message)
        wrong = {**ROW, "row": "Urban"}
        status, message = self.run_checker(good, [list(ROW.values()), list(wrong.values())])
        self.assertEqual(status, 1)
        self.assertIn("1 matched, 1 unresolved", message)

    def test_cli_requires_evidence(self):
        for fields in (FIELDS, ["what", "value"]):
            with self.subTest(fields=fields), self.assertRaises(SystemExit) as exc:
                self.run_checker(REPLY, [], fields=fields)
            self.assertEqual(exc.exception.code, 2)
        status, _ = self.run_checker("Response 1\n" + REPLY, [["1", "paper"]])
        self.assertEqual(status, 1)


if __name__ == "__main__":
    unittest.main()
