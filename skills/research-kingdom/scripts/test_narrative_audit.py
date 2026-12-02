"""Synthetic records for the W-V1.0 review contract."""

import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from narrative_audit import GATE_FIELDS, GATES, ISSUE_FIELDS, LEDGER_FIELDS, VERSION, audit_narrative


class NarrativeAuditTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        draft = self.folder / "draft.txt"
        draft.write_text("Synthetic manuscript for W conditions.", encoding="utf-8")
        self.manuscript = hashlib.sha256(draft.read_bytes()).hexdigest()
        self.meta = {
            "sha256": self.manuscript,
            "manuscript_path": draft.name,
            "review_scope": "full_document",
            "full_scope_verified": "PASS",
            "inventory_verified": "PASS",
            "reader_run_id": "isolated-reader",
            "narrative": {
                "version": VERSION,
                "mode": "REVIEW_ONLY",
                "manuscript_sha256": self.manuscript,
                "ledger_manuscript_sha256": self.manuscript,
                "ledger_version": "fixture-1",
                "auditor_run": "methods-audit",
                "auditor_date": "2026-01-03",
                "gatekeeper_run": "council-evaluation",
                "gatekeeper_independent": "PASS",
            },
        }
        self.ledger = [{
            "ledger_id": "CB-01", "branch_ids": "B01", "cp_ids": "CP01|CP03", "role": "FACT",
            "importance": "REQUIRED", "importance_basis": "This contrast is the core result.",
            "source_ids": "E01|CL01", "source_location": "Table 1 and test protocol Appendix B.",
            "evidence_type": "D", "verification": "VERIFIED", "depth": "R2",
            "exact_result": "Participation rose from 3 to 5 and independent participation fell from 4 to 2.",
            "conditions": "Paired bench trial and supplemental exploratory indicator.",
            "upper_bound": "Observed participation only. Cause and forecast were outside the design.",
            "minimum_informative_claim": "Report both directions and the exploratory nature of the indicator.",
            "local_qualifier": "State the exploratory indicator beside its reported value.",
            "required_locations": "abstract|discussion",
        }]
        self.gates = [self.gate(gate_id, "section") for gate_id in GATES[:-1]]
        self.gates.extend([self.gate("W06", location) for location in ("abstract", "discussion")])
        self.issues = []
        self.write("cp_map", ("branch_id",), [{"branch_id": "B01"}])
        self.write("evidence", ("evidence_id",), [{"evidence_id": "E01"}])
        self.write("claims", ("claim_id",), [{"claim_id": "CL01"}])
        self.write(
            "sentences", ("sentence_id", "original_text"),
            [{"sentence_id": "S01", "original_text": "Participation rose."},
             {"sentence_id": "S02", "original_text": "Independence fell."},
             {"sentence_id": "S03", "original_text": "Both can happen together."}],
        )
        self.lock_ledger()

    def write(self, name, fields, rows):
        path = self.folder / f"{name}.csv"
        with path.open("w", newline="", encoding="utf-8") as output:
            writer = csv.DictWriter(output, fields)
            writer.writeheader()
            writer.writerows(rows)
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def lock_ledger(self):
        self.meta["narrative"].update(
            ledger_sha256=self.write("claims_boundaries_ledger", LEDGER_FIELDS, self.ledger),
            ledger_rows=len(self.ledger),
        )

    def gate(self, gate_id, location):
        row = {
            "gate_id": gate_id,
            "unit_id": f"{gate_id}-{location}",
            "ledger_ids": "CB-01",
            "required_location": location,
            "actual_sentence_ids": "S01|S02|S03",
            "status": "PASS",
            "basis": "The paired contrast and exploratory qualification are visible in the inspected text.",
            "reviewer": "Independent fixture reviewer",
            "date": "2026-01-04",
        }
        if gate_id == "W06":
            row.update(lower_bound="PASS", upper_bound="PASS")
        if gate_id == "W03":
            row.update(evidence_sentence_ids="S01", mechanism_sentence_ids="S02", implication_sentence_ids="S03")
        return row

    def audit(self):
        self.write("narrative_gates", GATE_FIELDS, self.gates)
        self.write(
            "issues", (*ISSUE_FIELDS, "direction", "related_gates", "expected_location", "ledger_id"),
            self.issues,
        )
        return audit_narrative(self.folder, self.meta)

    def open_issue(self, gate_id, location, direction):
        self.issues.append({
            "issue_id": "I-01", "dimension": "W", "code": gate_id, "severity": "P0", "status": "OPEN",
            "direction": direction, "related_gates": gate_id,
            "verification": "Compared the locked evidence against the designated manuscript section.",
            "reviewer": "Fixture reviewer", "date": "2026-01-04",
            "expected_location": location, "ledger_id": "CB-01",
        })

    def test_pass_can_keep_short_connected_sentences_and_move_the_claim(self):
        self.gates[-1]["basis"] = "Moved to two adjacent paragraphs with the same scope and implication."
        result = self.audit()
        self.assertEqual(result["gate"], "PASS")
        self.assertEqual(result["coverage"], {
            "required_claims": 1, "required_locations": 2, "reviewed_locations": 2, "passed_locations": 2,
        })

    def test_confirmed_omission_can_fail_without_a_sentence(self):
        self.open_issue("W06", "abstract", "UNDER")
        self.gates[-2].update(
            status="FAIL", lower_bound="FAIL", actual_sentence_ids="", issue_id="I-01",
            basis="The abstract omits the essential 4 to 2 decline reported in Table 1.",
        )
        self.gates[4]["basis"] = ""
        result = self.audit()
        self.assertEqual(result["gate"], "FAIL")
        self.assertEqual(result["checks"]["W06"], "FAIL")
        self.assertEqual(result["checks"]["W05"], "UNKNOWN")
        self.assertEqual(result["coverage"]["reviewed_locations"], 2)

    def test_missing_exploratory_qualifier_has_the_same_consequence(self):
        self.open_issue("W06", "discussion", "OVER")
        self.gates[-1].update(
            status="FAIL", lower_bound="FAIL", upper_bound="FAIL", issue_id="I-01",
            basis="S03 presents the exploratory finding as a confirmed population result.",
        )
        self.assertEqual(self.audit()["gate"], "FAIL")

    def test_unreviewed_placements_and_missing_structural_gate_hold_pass(self):
        self.gates.pop(-1)
        self.gates.pop(0)
        self.open_issue("W06", "discussion", "UNDER")
        self.issues[0]["verification"] = ""
        result = self.audit()
        self.assertEqual(result["gate"], "UNKNOWN")
        self.assertEqual(result["checks"]["W01"], "UNKNOWN")
        self.assertEqual(result["checks"]["W06"], "UNKNOWN")
        self.assertEqual(result["coverage"]["reviewed_locations"], 1)

    def test_discussion_scope_and_manuscript_hash_are_checked(self):
        self.gates[2]["implication_sentence_ids"] = ""
        self.assertEqual(self.audit()["checks"]["W03"], "UNKNOWN")
        self.gates[2]["implication_sentence_ids"] = "S03"
        (self.folder / "draft.txt").write_text("Different manuscript version.", encoding="utf-8")
        self.assertEqual(self.audit()["gate"], "UNKNOWN")

    def test_confident_judgments_cannot_cover_a_different_hash_or_reader(self):
        self.meta["narrative"]["manuscript_sha256"] = "b" * 64
        self.assertEqual(self.audit()["gate"], "UNKNOWN")
        self.meta["narrative"]["manuscript_sha256"] = self.manuscript
        self.meta["narrative"]["gatekeeper_run"] = self.meta["reader_run_id"]
        self.assertEqual(self.audit()["gate"], "UNKNOWN")
        self.meta["narrative"]["gatekeeper_run"] = "independent-gatekeeper"
        self.folder.joinpath("claims_boundaries_ledger.csv").write_text("", encoding="utf-8")
        self.assertEqual(self.audit()["gate"], "UNKNOWN")
        self.assertTrue(any("locked SHA-256" in message for message in self.audit()["pending"]))

    def test_retained_negative_results_can_pass(self):
        self.ledger.append({
            **self.ledger[0],
            "ledger_id": "CB-02",
            "role": "COUNTEREVIDENCE",
            "verification": "REFUTED",
            "exact_result": "The preregistered comparison did not support the anticipated increase.",
            "minimum_informative_claim": "Report the unsupported preregistered hypothesis.",
            "required_locations": "discussion",
        })
        self.lock_ledger()
        self.gates.append({
            **self.gate("W06", "discussion"), "unit_id": "W06-discussion-negative",
            "ledger_ids": "CB-02", "basis": "S03 preserves the documented failure of the original prediction.",
        })
        self.assertEqual(self.audit()["gate"], "PASS")

    def test_revision_requires_distinct_writer_and_approved_version_mapping(self):
        self.meta["narrative"].update(
            mode="REVISION", writer_run="distinct-writer", ledger_manuscript_sha256="b" * 64,
        )
        self.assertEqual(self.audit()["gate"], "UNKNOWN")
        revisions_sha256 = self.write(
            "revisions", ("revision_id", "old_ids", "new_ids", "reason"),
            [{"revision_id": "R-01", "old_ids": "old-S01", "new_ids": "S01",
              "reason": "Moved the central result to the abstract."}],
        )
        self.meta["narrative"].update(
            revisions_sha256=revisions_sha256, ledger_approved_sha256=self.meta["narrative"]["ledger_sha256"],
        )
        self.assertEqual(self.audit()["gate"], "PASS")
        self.meta["narrative"]["writer_run"] = self.meta["narrative"]["gatekeeper_run"]
        self.assertEqual(self.audit()["gate"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
