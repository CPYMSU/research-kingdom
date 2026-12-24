"""Synthetic attribution cases, no private manuscript material."""
from copy import deepcopy
import unittest

import argument_review as ar
from institute_review import evidence_label, scoped_composite


def sample(first=None):
    row = dict(first_answer="Repayment rose in the observed group.", answer_location="Section 2",
               counterreading="Selection could explain the change.",
               chapter_test="Section 2 supplies the only group comparison.",
               method_test="The table alone establishes the descriptive contrast.",
               score_reason="Credit the observed contrast within the sample.",
               status="SUPPORTED", credit=[0],
               steps=[dict(origin="TEXT", necessary=True, supported=True, location="Table 1",
                           claim="Repayment rose.", warrant="Same group, later date.",
                           consequence="Supports a within-group change."),
                      dict(origin="DERIVED", necessary=False, supported=True, location="Table 1",
                           claim="A subgroup dominates the change.", warrant="Reader recomputation.",
                           consequence="Motivates a new test.")],
               abstract=dict(status="ABSENT", location="Contents open with the introduction."))
    if first:
        row["first_sha256"] = first
    return row


class AttributionTests(unittest.TestCase):
    def test_no_credit_for_reader_or_future(self):
        for origin in ("DERIVED", "PROPOSAL", "MISSING"):
            row = sample()
            row["steps"][1]["origin"] = origin
            row["credit"].append(1)
            with self.assertRaises(ValueError):
                ar.check(row, 81, evidence_label)

    def test_missing_link_holds_even_with_local_results(self):
        row = sample()
        row["steps"][1]["necessary"] = True
        with self.assertRaises(ValueError):
            ar.check(row, 82, evidence_label)
        row["status"] = "BROKEN"
        out = dict(value=62, assessed_scope="Paper", status="ASSESSED")
        ar.attach({"argument_policy": ar.POLICY}, dict(argument_review=row), out, evidence_label)
        self.assertEqual(out["scientific_check"]["status"], "HOLD")
        self.assertIsNone(scoped_composite(dict.fromkeys("abc", out), [])["grade"])
        row["status"] = "UNESTABLISHED"
        ar.check(row, 49, evidence_label)
        with self.assertRaises(ValueError):
            ar.check(row, 50, evidence_label)
        row["status"] = "UNVERIFIED"
        ar.check(row, None, evidence_label)
        with self.assertRaises(ValueError):
            ar.check(row, 30, evidence_label)

    def test_abstract_with_or_without_numbers(self):
        row = sample()
        abstract = row["abstract"]
        abstract.update(status="PRESENT", **{k: "Located qualitative finding for " + k for k in ar.FACETS})
        for mode in ("OMITTED", "REQUIRED", "ESSENTIAL", "EXCESS"):
            abstract["numbers"] = mode
            ar.check(row, 88, evidence_label)
        for key in ar.FACETS:
            bad = deepcopy(row)
            del bad["abstract"][key]
            with self.assertRaises(ValueError):
                ar.check(bad, 88, evidence_label)

    def test_whole_paragraph_inventory_and_join(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import paragraph_logic as logic
        with TemporaryDirectory() as folder:
            source = Path(folder) / "source.md"
            source.write_text("Heading\n\nFirst result.\n\nSecond inference.", encoding="utf-8")
            doc = logic.inventory(source)
            head, a, b = doc["paragraphs"]
            head.update(role="STRUCTURE", reason="Chapter heading")
            for i, p in enumerate((a, b)):
                p.update(role="EVIDENCE", chapter=str(i), why="Why compare?",
                         answer="Group change " + str(i), basis="Table 1", use="Estimate", verdict="WORKS")
            with self.assertRaises(ValueError):
                logic.check(doc, source, evidence_label)
            doc["joins"].append(dict(result="First result", next_question="Why now?",
                                     dependency="Condition", location="Ch. 2", verdict="GAP",
                                     **{"from": "0", "to": "1"}))
            self.assertTrue(logic.check(doc, source, evidence_label)["issues"])
            doc["joins"][0]["verdict"] = "WORKS"
            self.assertFalse(logic.check(doc, source, evidence_label)["issues"])
            for field, value in (("why", ""), ("answer", a["answer"]), ("id", 2)):
                bad = deepcopy(doc)
                bad["paragraphs"][-1][field] = value
                with self.assertRaises(ValueError):
                    logic.check(bad, source, evidence_label)
            doc["paragraphs"].pop()
            with self.assertRaises(ValueError):
                logic.check(doc, source, evidence_label)
            source.write_text("Revised source", encoding="utf-8")
            with self.assertRaises(ValueError):
                logic.check(doc, source, evidence_label)
