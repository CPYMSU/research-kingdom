#!/usr/bin/env python3
"""Self-test for check_reply.py. Run: python test_check_reply.py"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent
PAPER = """# Vouchers as a Driver of Attendance

Abstract

Vouchers go with higher attendance in 40 districts. Most of the size of the estimate comes from District 17, which changed its records in the year when the vouchers began. A comparison of districts that changed their records in the same year would separate the two causes.

4.1. Results

The estimate falls from +12.0% to +1.3% without District 17.

Table 3. Estimates by sample
"""
REPORT = "1. The claim is too strong.\n\n2. The mechanisms are untested.\n"
CASES = [
    # name, reply, expected fragments, fragments that must not appear
    ("good letter", """Comment 1

The claim is too strong.

Response 1

We agree. The abstract now gives a narrower claim, and the estimate falls from +12.0% to +1.3% without one district (Table 3).

> "Most of the size of the estimate comes from District 17, which changed its records"

Response 2

The claim about attendance does not depend on the mechanisms. Section 5 now names the comparison that would separate them.
""", ["0 to fix, 0 to look at"], []),
    ("invented quotation, missing table, unknown number", """Response 1

We agree. The effect without District 17 is now +4.7% in Section 4.1, and new Table 9 reports it.

> "The programme had a large and lasting effect on every district"

Response 2

We sincerely thank the reviewer for this insightful comment. The paper has been revised in many places.
""", ["quotes text that is not in the paper", "refers to Table 9", "numbers not found in the paper or appendix: +4.7%", "Response 2 opens with thanks", "Response 2 gives no location"], []),
    ("answers on the heading line", """**Response** We agree. Section 4.1 now reports the estimate without District 17.

**Reviewer 1 / Comments 2 and 3**

The mechanisms are untested.

**Response** We disagree in part. Section 5 already calls them hypotheses.
""", ["2 responses"], ["No response blocks", "opens with thanks"]),
    ("answers directly under the comments", """**Comment 1.** *The claim is too strong.*

We agree in part. The abstract now gives the estimate without District 17 (+1.3%, Section 4.1).

**Comment 2. Mechanisms**

*The mechanisms are untested, and the paper cannot show them.*

The claim about attendance rests on Table 3 and does not depend on the mechanisms.

Comment 1 asks about the same table.

Sincerely,

We cannot establish anything.
""", ["2 responses, 1: ", "0 to fix, 0 to look at"], ["No response blocks", "states a doubt", "closes on a limit"]),
    ("a comment repeated above its answer", """Comment 1

The claim is too strong.

We agree in part. The abstract now gives the estimate without District 17 (+1.3%, Section 4.1).

Comment 2

The mechanisms are untested.

The claim about attendance rests on Table 3 and does not depend on the mechanisms.
""", ["2 responses, 1: ", "0 to fix, 0 to look at"], ["No response blocks"]),
    ("answers that open with the claim", """Response 1

The paper is about attendance, which the registers record every day (Section 4.1).

Response 2

The mechanisms belong to a different question. Table 3 gives the estimate for attendance.
""", ["2 responses", "0 to fix, 0 to look at"], ["where you stand"]),
    ("an answer that never comes to the point", """Response 1

Attendance matters to parents. Many districts have written about it, and Section 4.1 is long.

Response 2

Yes. Section 5 now calls them hypotheses.
""", ["Response 1: the first two sentences do not say where you stand"], ["Response 2: the first two"]),
    ("numbered answers", """1. We agree. The abstract now states the narrower claim.
2. Yes. Section 5 now calls them hypotheses.
""", ["2 responses"], ["No response blocks"]),
    ("missing answer and internal talk", """Response 1

We agree. Section 4.1 has changed, and our simulated reviewers were satisfied with the new text.
""", ["The report numbers 2 comments and the reply has 1 responses", "simulated reviewers"], []),
    ("contested term", "Response 1\n\nWe agree. The abstract has changed.\n\nResponse 2\n\nWe agree. Section 5 has changed.\n",
     ["Contested term “driver” still stands in the title"], []),
    ("doubts without an explanation", """Response 1

We agree. We acknowledge that the estimate is uncertain and now describe it more cautiously in Section 4.1.

Response 2

We agree. The estimate falls from +12.0% to +1.3% without District 17, so Section 4.1 now gives both values.
""", ["Response 1 states a doubt without explaining it", "1 sentences of the previous version also state a doubt", "The paper states a doubt without explaining it: “The records cannot show who used a voucher.”"],
     ["Response 2 states a doubt", "“Our data cannot show whether"]),
]
OLD = "# Vouchers\n\nOur data cannot show whether parents knew about the vouchers.\n"

# The same facts, argued for the authors and led by the report
READ = """# Vouchers Raise School Attendance

Abstract

Vouchers raise school attendance by 12% in 41 districts. Schools that changed their records without vouchers show no rise, so record keeping does not explain the result. Districts that plan new vouchers can expect more children in class.

4.1. Results

The estimate is +12.0% (Table 2). Attendance changed by -0.4% in schools with new records and no vouchers.

Table 2. Main estimates

5. Conclusions

Vouchers raise attendance. The finding holds without any single district.
"""
LED = (READ.replace("# Vouchers Raise", "# Vouchers May Raise").replace("Vouchers raise school attendance by 12%", "Vouchers might raise school attendance by 12%")
       .replace("Vouchers raise attendance.", "Vouchers are associated with attendance. We found no change in choir membership (+0.01)."))
COMMENTS = "1. The rise may come from better records.\n\n2. The paper says nothing about choir membership.\n\n3. Section 3 counts 40 districts and Table 2 counts 41.\n"
ARGUED_REPLY = """Response 1

Better records would raise attendance in every school that changed its records. Schools with new records and no vouchers show -0.4% (Section 4.1), against +12.0% with vouchers. The finding stands.

Response 2

The paper measures attendance and makes no claim about life outside the classroom. Its claim rests on Table 2 and is unchanged.

Response 3

Table 2 counts 41 districts and Section 3 said 40. We have corrected Section 3. The estimates in Table 2 always used the 41 districts, so the result is unchanged.
"""
LED_REPLY = """Response 1

We agree. Our data cannot rule out better records, and Section 4.1 now says so.

Response 2

We agree. We looked at choir membership (+0.01) and report it in Section 5. The survey does not measure school life.

Response 3

We agree. Section 3 is corrected, and we present the finding as suggestive.
"""
STANCE = [
    # name, reply, paper, left out, expected fragments, fragments that must not appear
    ("argued for the authors", ARGUED_REPLY, READ, "choir membership; +0.01", ["0 to fix, 0 to look at"], []),
    ("led by the report", LED_REPLY, LED, "choir membership; +0.01",
     ["The title became weaker (may)", "The abstract became weaker (might)", "The conclusion became weaker (are associated with)",
      "Before: “Vouchers raise attendance.”", "All 3 responses open by agreeing", "none says which claim stands",
      "Response 2 closes on a limit", "“choir membership” was to be left out and still appears in the reply",
      "“choir membership” was to be left out and still appears in the manuscript", "“+0.01” was to be left out"], []),
    ("a comment may name what the authors leave out", "Comment 2\n\nThe paper says nothing about choir membership.\n\n" + ARGUED_REPLY, READ,
     "choir membership", ["0 to fix"], ["was to be left out"]),
    ("a result the reviewer has already read", ARGUED_REPLY, READ, "without any single district; -0.40",
     ["The reviewer has already read “without any single district”", "“without any single district” was to be left out and still appears in the manuscript"],
     ["“-0.40”"]),
    ("a correction is no retreat", ARGUED_REPLY, READ.replace("41 districts. Schools", "41 districts between 2012 and 2019. Schools"), "", ["0 to fix, 0 to look at"], ["became weaker"]),
    ("a claim kept and doubted", ARGUED_REPLY, READ.replace("Vouchers raise school attendance by 12% in 41 districts.", "In our panel we estimate that classes with vouchers were fuller, although the magnitude is uncertain."), "",
     ["The abstract became weaker (uncertain)", "The abstract has no sentence close to “Vouchers raise school attendance by 12% in 41 districts.” any more."], []),
    ("a concluding section with parts", ARGUED_REPLY, READ.replace("5. Conclusions\n", "5. Discussion, Conclusions and Policy\n\n5.1. What follows\n") + "\nReferences\n\nThe size of the effect is uncertain.\n", "", [], ["became weaker"]),
    ("a doubt under a Markdown subheading", ARGUED_REPLY, READ.replace("5. Conclusions\n", "## Conclusions\n\n### What follows\n") + "\nThe finding is preliminary.\n\n## References\n\nThe sign is unknown.\n", "",
     ["The conclusion became weaker (preliminary)"], ["“The sign is unknown.” Name the finding"]),
    ("a doubt in the last part", ARGUED_REPLY, READ.replace("5. Conclusions\n", "5. Discussion, Conclusions and Policy\n\n5.1. What follows\n") + "\nVouchers may be too weak to matter, and the finding is preliminary.\n", "",
     ["The conclusion became weaker (preliminary)"], []),
    ("a list of changes instead of the paper", ARGUED_REPLY, "# Changes\n\n## Abstract (replace)\n\n" + READ.split("Abstract\n\n")[1].split("\n\n")[0] + "\n\n## Section 4.1 (replace)\n\n" + READ.split("4.1. Results\n\n")[1].split("5. Conclusions")[0], "",
     ["No conclusion was found in the manuscript", "0 to fix, 2 to look at"], ["The abstract has no sentence", "No abstract was found", "The conclusion has no sentence"]),
    ("a claim that quietly disappears", ARGUED_REPLY, READ.replace("# Vouchers Raise School Attendance", "# Vouchers and Schools in 41 Districts").replace(" The finding holds without any single district.", ""), "",
     ["The title changed: “Vouchers and Schools in 41 Districts” Before: “Vouchers Raise School Attendance”", "The conclusion has no sentence close to “The finding holds without any single district.” any more."], []),
]


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / "report.md").write_text(REPORT, encoding="utf-8")
        for name, reply, want, avoid in CASES:
            (d / "reply.md").write_text(reply, encoding="utf-8")
            terms = "driver" if name == "contested term" else ""
            earlier = []
            (d / "paper.md").write_text(PAPER, encoding="utf-8")
            if name.startswith("doubts"):  # one sentence the reviewer has read, one new
                (d / "old.md").write_text(OLD, encoding="utf-8")
                (d / "paper.md").write_text(PAPER + "\n" + OLD + "\nThe records cannot show who used a voucher.\n", encoding="utf-8")
                earlier = ["--previous", str(d / "old.md")]
            r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "check_reply.py"), "--report", str(d / "report.md"), "--reply", str(d / "reply.md"),
                                "--manuscript", str(d / "paper.md"), "--terms", terms, *earlier], capture_output=True, text=True, encoding="utf-8")
            miss = [w for w in want if w not in r.stdout] + [f"unexpected: {w}" for w in avoid if w in r.stdout]
            bad += bool(miss); print("ok  " if not miss else "FAIL", name, miss or "")
            if miss:
                print(r.stdout, r.stderr)
        (d / "report.md").write_text(COMMENTS, encoding="utf-8"); (d / "old.md").write_text(READ, encoding="utf-8")
        for name, reply, paper, left_out, want, avoid in STANCE:
            (d / "reply.md").write_text(reply, encoding="utf-8"); (d / "paper.md").write_text(paper, encoding="utf-8")
            r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "check_reply.py"), "--report", str(d / "report.md"), "--reply", str(d / "reply.md"),
                                "--manuscript", str(d / "paper.md"), "--previous", str(d / "old.md"), "--left-out", left_out], capture_output=True, text=True, encoding="utf-8")
            miss = [w for w in want if w not in r.stdout] + [f"unexpected: {w}" for w in avoid if w in r.stdout]
            bad += bool(miss); print("ok  " if not miss else "FAIL", name, miss or "")
            if miss:
                print(r.stdout, r.stderr)
    total = len(CASES) + len(STANCE)
    print(f"{total - bad} of {total} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
