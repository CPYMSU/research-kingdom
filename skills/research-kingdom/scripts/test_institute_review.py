"""Synthetic records exercise the read-only handoff across all three workflows."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import agent_review as academic
import committee_review as taste
import institute_review as joint


class InstituteReviewTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.source = self.file("paper.md", "The fixture compares borrowers with distinct credit terms.")
        self.cp = self.file("cp.md", "Credit terms shape choices. Different choices affect repayment.")
        self.evidence = self.file("evidence.md", "Fixture result for borrowers with distinct credit terms.")
        self.approval = "Synthetic author decision approving cp.md."
        self.version = "v1"
        self.scope = "Entire synthetic article"
        self.joint = self.file("joint.json", joint.plan(self.source, self.version, self.scope, self.cp,
                                                      self.approval, [self.evidence]))

    def file(self, name, data):
        path = self.folder / name
        text = json.dumps(data) if isinstance(data, dict) else data
        path.write_text(text, encoding="utf-8")
        return path

    def make_academic(self):
        draft = academic.plan("article", confirmed_cp=self.cp, cp_approval=self.approval)
        draft.update(coordinator_run="assessment-coordinator", sources=[
            academic.descriptor(self.source), academic.descriptor(self.evidence),
        ])
        for slot, row in draft["runs"].items():
            reply = self.file(f"academic-{slot}.md", f"Academic {slot}: see paper, paragraph 1.")
            row.update(run_id=f"academic-{slot}", source_sha256=draft["sources"][0]["sha256"],
                       reply=academic.descriptor(reply), locator="paragraph 1")
        mark = {"score": 82.5, "location": "paper.md, paragraph 1", "reason": "Synthetic mark."}
        marks = self.file("marks.json", {
            "framework_version": "2.6", "rubric_version": "2.5", "review_depth": "R1", "scope": "full_document",
            "sha256": draft["sources"][0]["sha256"], "core_proposition_sha256": academic.digest(self.cp),
            "core_proposition": "**Credit terms shape choices.** **Different choices affect repayment.**",
            "core_proposition_checks": {
                f"CP{number:02}": {"status": "SUFFICIENT", "location": "paper.md, paragraph 1"}
                for number in range(1, 7)
            },
            "criteria": {name: mark for name in ("A01", "A03", "A04", "A05")},
            "novelty": {"criteria": {f"N{number:02}": mark for number in range(1, 6)},
                        "comparators": [{"reference": "Synthetic prior work", "location": "paragraph 1"}]},
            "visuals": {"status": "inspected", "criteria": {f"V{number:02}": mark for number in range(1, 6)}},
        })
        return self.file("academic.json", draft), self.folder / "academic-council.md", marks

    def make_taste(self):
        brief = self.file("brief.md", "Synthetic author briefing.")
        draft = taste.plan(self.source, [self.evidence], author_brief=brief, confirmed_cp=self.cp,
                           cp_approval=self.approval)
        for slot, row in draft["runs"].items():
            reply = self.file(f"taste-{slot}.md", f"Taste {slot}: original interpretation.")
            row.update(run_id=f"taste-{slot}", reply=academic.descriptor(reply))
        report = self.file("taste-chair.md", "Chair: the fixture introduces its mechanism too late. Taste score 73.")
        chair, liaison, consensus = (draft[key] for key in ("chair", "liaison", "consensus"))
        chair.update(run_id="taste-chair", prior_exposure="WITHHELD", first_read_inputs="MANUSCRIPT_ONLY",
                     first_read=academic.descriptor(self.file("taste-first.md", "Unexposed Chair reading.")))
        chair["handoff"] = academic.descriptor(self.file("taste-handoff.json", taste.prepare_turn_2(draft, self.folder)))
        liaison.update(run_id="taste-liaison", reply=academic.descriptor(self.file("liaison.md", "Author informed.")))
        consensus.update(
            document=academic.descriptor(report),
            reviews={slot: {"run_id": row["run_id"], "sha256": row["reply"]["sha256"]}
                     for slot, row in draft["runs"].items()},
            author_brief_sha256=draft["author_brief"]["sha256"],
            author_requirements_state="OPEN",
            liaison={"run_id": liaison["run_id"], "sha256": liaison["reply"]["sha256"]},
        )
        consensus["chair"].update(run_id=chair["run_id"], readership="Specialists in the synthetic field.",
                                  actors="Borrowers", conclusion="The mechanisms require earlier exposition.",
                                  disposition="TARGETED REVISION")
        for mark in consensus["chair"]["findings"].values():
            mark.update(answer=False, basis="Synthetic fixture, paragraph 1.")
        return self.file("taste.json", draft), report

    def make_output(self, lead="output-lead", include_cp=True, mode="INDEPENDENT"):
        sources = [self.evidence, self.cp] if include_cp else [self.evidence]
        draft = academic.quality_plan([self.source], self.version, self.scope, sources, mode=mode)
        academic.quality_seal(draft, self.folder, lead, self.file("output-first.md", "Unexposed output reading."), True)
        replies = [
            (slot, f"output-{slot}", self.file(f"output-{slot}.md", f"Output {slot}: original observation."))
            for slot in academic.QUALITY_SLOTS[:-1]
        ]
        academic.quality_finish(draft, self.folder, replies, True, None)
        report = self.file("output-lead.md", "Output lead: an informative comparison. Output quality score 90.")
        academic.quality_finish(draft, self.folder, [("lead", lead, report)], False, report)
        return self.file("output.json", draft), report

    def seal(self, institute, workflow, report, assessment=None, value=None, provisional=False, ne=False):
        return self.file(
            f"{institute}.seal.json",
            joint.seal(self.joint, institute, workflow, report, "Paragraph 1 supports the fixture judgment.",
                       self.scope, assessment, value, provisional, ne),
        )

    def cli(self, *args, exit_code=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(Path(joint.__file__)), *map(str, args)],
            cwd=self.folder, capture_output=True, text=True, encoding="utf8", check=False,
        )
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def test_three_scores_remain_distinct_and_sealed_through_exchange(self):
        academic_seal = self.seal("academic", *self.make_academic())
        taste_seal = self.seal("taste", *self.make_taste(), value=73, provisional=True)
        output_seal = self.seal("output", *self.make_output(), value=90)
        args = (self.joint, "--seal", academic_seal, "--seal", taste_seal, "--seal", output_seal)
        exchange_file = self.folder / "exchange.json"
        exchange = self.cli("prepare-exchange", *args, "--out", exchange_file)
        score = exchange["scores"]
        self.assertEqual(set(score), {"academic_score", "taste_score", "output_quality_score"})
        self.assertEqual([score[key]["value"] for key in score], [82.5, 73, 90])
        self.assertEqual(score["academic_score"]["grade"], 4)
        self.assertEqual(score["taste_score"]["status"], "PROVISIONAL")
        self.assertEqual(self.cli("check", *args, "--exchange", exchange_file)["status"], "EXCHANGE_VERIFIED")
        modified = joint.read(taste_seal)
        modified.update(holistic_score=100)
        modified["judgment"]["value"] = 100
        self.file(taste_seal.name, modified)
        self.assertIn("differ from the retained exchange", self.cli("check", *args, "--exchange", exchange_file,
                                                                  exit_code=2))

    def test_requires_actual_distinct_review_records_before_exchange(self):
        academic_seal = self.seal("academic", *self.make_academic())
        result = self.cli("check", self.joint, "--seal", academic_seal, exit_code=1)
        self.assertEqual(result["pending_institutes"], ["taste", "output"])
        self.assertIsNone(result["scores"]["taste_score"]["value"])
        with self.assertRaisesRegex(ValueError, "shared supporting evidence"):
            self.seal("output", *self.make_output(include_cp=False), ne=True)
        output_seal = self.seal("output", *self.make_output(lead="academic-question"), ne=True)
        with self.assertRaisesRegex(ValueError, "distinct runs and original reports"):
            joint.check(self.joint, [academic_seal, output_seal])

    def test_review_requires_a_locked_source_and_retained_original_report(self):
        output, report = self.make_output()
        with self.assertRaisesRegex(ValueError, "original report"):
            self.seal("output", output, self.file("substitute.md", "Other report."), value=80)
        seal = self.seal("output", output, report, ne=True)
        result = joint.check(self.joint, [seal])
        self.assertEqual(result["scores"]["output_quality_score"]["status"], "NE")
        self.file(self.source.name, "A different draft.")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            joint.check(self.joint, [seal])


if __name__ == "__main__":
    unittest.main()
