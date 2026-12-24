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

We agree. Section 5 labels the mechanisms as hypotheses and the policy advice that relied on them is gone.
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
    print(f"{len(CASES) - bad} of {len(CASES)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
