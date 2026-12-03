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
                                                      self.approval, [self.evidence], protocol=joint.LEGACY_PROTOCOL))

    def file(self, name, data):
        path = self.folder / name
        text = json.dumps(data) if isinstance(data, dict) else data
        path.write_text(text, encoding="utf-8")
        return path

    def make_academic(self, *, interpretation_only=False):
        draft = academic.plan("article", confirmed_cp=self.cp, cp_approval=self.approval,
                              interpretation_only=interpretation_only)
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
        report = self.file("taste-chair.md", "Chair: the fixture introduces its mechanism too late.")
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
        report = self.file("output-lead.md", "Output lead: an informative comparison.")
        academic.quality_finish(draft, self.folder, [("lead", lead, report)], False, report)
        return self.file("output.json", draft), report

    def seal(self, institute, workflow, report, assessment=None, value=None, provisional=False, ne=False,
             *, judgment=None):
        return self.file(
            f"{institute}.seal.json",
            joint.seal(self.joint, institute, workflow, report, "Paragraph 1 supports the fixture judgment.",
                       self.scope, assessment, value, provisional, ne, judgment=judgment),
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
        self.assertNotIn("composite", exchange)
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

    def comparison_record(self):
        return {
            "field": "Household finance",
            "design": "Administrative panel with a quasi-experimental comparison",
            "claim_scope": "Repayment response under a specified adjustment to credit terms",
            "required_evidence": [
                {"id": "design", "claim": "Credit terms change repayment",
                 "requirement": "Document the source of comparable variation in credit terms."},
                {"id": "sample", "claim": "The response applies to the registered borrower sample",
                 "requirement": "Provide traceable repayment measurements and sample coverage."},
            ],
        }

    def current_plan(self, protocol=joint.PROTOCOL):
        self.joint = self.file("current.json", joint.plan(
            self.source, self.version, self.scope, self.cp, self.approval, [self.evidence],
            protocol=protocol, comparison=self.comparison_record() if protocol == joint.PROTOCOL else None,
        ))
        self.assertEqual(joint.read(self.joint)["protocol"], protocol)

    def current_inputs(self, institute, value, *, science="PASS"):
        if institute == "academic":
            workflow, report, _ = self.make_academic(interpretation_only=True)
            plan = joint.read(workflow)
            lead = plan["runs"]["council"]["run_id"]
            first = academic.descriptor(self.file("council-first.md", "Independent account of the fixture."))
        elif institute == "taste":
            workflow, report = self.make_taste()
            chair = joint.read(workflow)["chair"]
            lead, first = chair["run_id"], chair["first_read"]
        else:
            workflow, report = self.make_output()
            reading = joint.read(workflow)["lead_first"]
            lead, first = reading["run_id"], reading["reply"]
        judgment = {
            "protocol": joint.LEAD_JUDGMENT_PROTOCOL,
            "lead_run_id": lead,
            "source_sha256": academic.digest(self.source),
            "report_sha256": academic.digest(report),
            "first_read_scope": "MANUSCRIPT_ONLY",
            "first_read": first,
            "score": value,
            "comparators": [
                {"kind": "closest", "reference": "Synthetic close work", "locator": "Section 2",
                 "finding": "The benchmark holds repayment terms fixed.",
                 "comparison": "The fixture varies terms with repayment otherwise fixed."},
                {"kind": "benchmark", "reference": "Synthetic exemplary work", "locator": "Section 3",
                 "finding": "The benchmark tests repayment after an external shock.",
                 "comparison": "The fixture does not test the shock mechanism."},
            ] if value is not None else [],
        }
        if institute == "academic" or science != "PASS":
            judgment["scientific_check"] = {
                "status": science, "location": "Paragraph 1", "reason": "Scientific judgment for the fixture.",
            }
        if joint.read(self.joint)["protocol"] == joint.PROTOCOL:
            for comparison in judgment["comparators"]:
                comparison["fit"] = "MATCHED" if comparison["kind"] == "closest" else "PARTIAL"
                comparison["fit_reason"] = "The closest study uses the same design on borrower records."
            if institute == "academic":
                judgment["evidence_checks"] = [
                    {"id": row["id"], "status": "SUPPORTED", "location": "Paragraph 1",
                     "reason": "The fixture documents the relevant sample and design."}
                    for row in self.comparison_record()["required_evidence"]
                ]
        return workflow, report, self.file(f"lead-{institute}.json", judgment)

    def current_seal(self, institute, value, *, science="PASS", provisional=False):
        workflow, report, judgment = self.current_inputs(institute, value, science=science)
        return self.seal(institute, workflow, report, value=value, judgment=judgment,
                         ne=value is None, provisional=provisional)

    def test_current_complete_three_institute_equally_weighted_judgments(self):
        self.current_plan()
        academic_workflow, academic_report, academic_judgment = self.current_inputs("academic", 88)
        academic_seal = self.folder / "academic.seal.json"
        self.cli("seal", self.joint, "academic", "--workflow", academic_workflow, "--report", academic_report,
                 "--judgment", academic_judgment, "--score", 88, "--basis", "Fixture judgment, paragraph 1.",
                 "--coverage", self.scope, "--isolated", "--out", academic_seal)
        seals = [academic_seal, self.current_seal("taste", 94), self.current_seal("output", 83)]
        args = (self.joint, *(arg for seal in seals for arg in ("--seal", seal)))
        exchange = self.folder / "current-exchange.json"
        result = self.cli("prepare-exchange", *args, "--out", exchange)
        self.assertEqual(result["protocol"], joint.EXCHANGE_PROTOCOL)
        self.assertEqual(result["comparison_basis"], self.comparison_record())
        self.assertEqual(result["comparison_limit"], "MATCHED_RESEARCH_DESIGN_ONLY")
        checks = result["scores"]["academic_score"]["evidence_checks"]
        self.assertEqual([item["id"] for item in checks], ["design", "sample"])
        self.assertEqual([entry["value"] for entry in result["scores"].values()], [88, 94, 83])
        self.assertTrue(all(entry["lead_name"] for entry in result["scores"].values()))
        self.assertEqual(result["composite"], {
            "status": "ASSESSED", "value": 88.33, "raw_score": "265/3", "grade": 3, "scientific_status": "PASS",
        })
        self.assertEqual(self.cli("check", *args, "--exchange", exchange)["status"], "EXCHANGE_VERIFIED")

    def test_cli_plan_requires_and_locks_a_substantive_comparison_basis(self):
        record = self.comparison_record()
        basis = self.file("basis.json", record)
        path = self.folder / "cli-plan.json"
        args = ("plan", "--source", self.source, "--version", self.version, "--scope", self.scope,
                "--confirmed-cp", self.cp, "--cp-approval", self.approval, "--out", path)
        self.assertIn("--comparison-basis", self.cli(*args, exit_code=2))
        for changes, error in (
                ({"field": "N/A"}, "substantive value"),
                ({"required_evidence": []}, "at least one"),
                ({"required_evidence": record["required_evidence"] * 2}, "unique")):
            with self.subTest(changes=changes):
                self.file(basis.name, {**record, **changes})
                self.assertIn(error, self.cli(*args, "--comparison-basis", basis, exit_code=2))
        self.file(basis.name, record)
        plan = self.cli(*args, "--comparison-basis", basis)
        self.assertEqual(plan["comparison_basis"], record)
        self.current_plan()
        seal = self.current_seal("academic", 88)
        registered = joint.read(self.joint)
        registered["comparison_basis"]["claim_scope"] = "A different claim"
        self.file(self.joint.name, registered)
        with self.assertRaisesRegex(ValueError, "exact joint plan"):
            joint.check(self.joint, [seal])

    def test_unavailable_required_evidence_cannot_disappear_into_the_mean(self):
        self.current_plan()
        for status in ("MISSING", "UNVERIFIED"):
            with self.subTest(status=status):
                workflow, report, path = self.current_inputs("academic", 100, science="HOLD")
                judgment = joint.read(path)
                judgment["evidence_checks"][1].update(
                    status=status, reason="The complete borrower records were unavailable.",
                )
                self.file(path.name, judgment)
                with self.assertRaisesRegex(ValueError, "provisional score or NE"):
                    self.seal("academic", workflow, report, value=100, judgment=path)
                judgment["scientific_check"]["status"] = "PASS"
                self.file(path.name, judgment)
                with self.assertRaisesRegex(ValueError, "scientific HOLD or FAIL"):
                    self.seal("academic", workflow, report, value=100, provisional=True, judgment=path)
                judgment.update(score=None, comparators=[])
                judgment["scientific_check"]["status"] = "HOLD"
                self.file(path.name, judgment)
                seals = [self.seal("academic", workflow, report, ne=True, judgment=path),
                         self.current_seal("taste", 94), self.current_seal("output", 83)]
                result = joint.check(self.joint, seals)
                self.assertEqual(result["scores"]["academic_score"]["evidence_checks"][1]["status"], status)
                self.assertEqual(result["composite"]["status"], "INCOMPLETE")
                self.assertEqual(result["composite"]["scientific_status"], "HOLD")
                self.assertIsNone(result["composite"]["value"])
                self.assertIsNone(result["composite"]["grade"])

    def test_required_evidence_checks_cannot_be_skipped_or_labeled_inapplicable(self):
        self.current_plan()
        workflow, report, path = self.current_inputs("academic", 88)
        judgment = joint.read(path)
        checks = judgment["evidence_checks"]
        for rows, error in (
                (checks[:1], "exactly one"),
                (checks[:1] * 2, "exactly one"),
                ([checks[0], {**checks[1], "status": "N/A"}], "must be one of"),
                ([checks[0], {**checks[1], "location": "TBD"}], "substantive value")):
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, error):
                self.file(path.name, {**judgment, "evidence_checks": rows})
                self.seal("academic", workflow, report, value=88, judgment=path)

    def test_contradicted_required_evidence_holds_grade(self):
        self.current_plan()
        workflow, report, path = self.current_inputs("academic", 88, science="HOLD")
        judgment = joint.read(path)
        judgment["evidence_checks"][0].update(
            status="CONTRADICTED", reason="The stated comparison includes borrowers already in arrears.",
        )
        self.file(path.name, judgment)
        with self.assertRaisesRegex(ValueError, "scientific FAIL"):
            self.seal("academic", workflow, report, value=88, judgment=path)
        judgment["scientific_check"]["status"] = "FAIL"
        self.file(path.name, judgment)
        seals = [self.seal("academic", workflow, report, value=88, judgment=path),
                 self.current_seal("taste", 94), self.current_seal("output", 83)]
        result = joint.check(self.joint, seals)["composite"]
        self.assertEqual(result["status"], "DIAGNOSTIC")
        self.assertEqual(result["value"], 88.33)
        self.assertIsNone(result["grade"])

    def test_partial_comparators_only_support_a_provisional_score(self):
        self.current_plan()
        workflow, report, path = self.current_inputs("taste", 94)
        judgment = joint.read(path)
        judgment["comparators"][0].update(
            fit="PARTIAL", fit_reason="The field matches, but the contribution is descriptive.",
        )
        judgment["comparators"][1].update(
            fit="MATCHED", fit_reason="The benchmark uses the same credit-term comparison.",
        )
        self.file(path.name, judgment)
        with self.assertRaisesRegex(ValueError, "matched closest comparator"):
            self.seal("taste", workflow, report, value=94, judgment=path)
        seal = self.seal("taste", workflow, report, value=94, judgment=path, provisional=True)
        self.assertEqual(joint.check(self.joint, [seal])["scores"]["taste_score"]["status"], "PROVISIONAL")

    def test_prior_holistic_replay_retains_original_records(self):
        self.current_plan(joint.HOLISTIC_PROTOCOL)
        seals = [self.current_seal(kind, score) for kind, score in zip(joint.INSTITUTES, (88, 94, 83))]
        args = (self.joint, *(arg for seal in seals for arg in ("--seal", seal)))
        exchange = self.folder / "previous-exchange.json"
        result = self.cli("prepare-exchange", *args, "--out", exchange)
        self.assertEqual(joint.read(seals[0])["protocol"], "research-kingdom/institute-report-seal/2")
        self.assertEqual(result["protocol"], "research-kingdom/institute-exchange/2")
        self.assertNotIn("comparison_basis", result)
        self.assertNotIn("comparison_limit", result)
        self.assertNotIn("evidence_checks", result["scores"]["academic_score"])
        self.assertNotIn("fit", result["scores"]["academic_score"]["comparators"][0])
        self.assertEqual(result["composite"]["value"], 88.33)
        self.assertEqual(self.cli("check", *args, "--exchange", exchange)["status"], "EXCHANGE_VERIFIED")

    def test_current_missing_ne_and_provisional_never_yield_composite(self):
        self.current_plan()
        academic_seal = self.current_seal("academic", 88)
        taste_seal = self.current_seal("taste", 94)
        partial = joint.check(self.joint, [academic_seal, taste_seal])["composite"]
        self.assertEqual(partial["status"], "PENDING")
        self.assertIsNone(partial["value"])
        for value, provisional in ((None, False), (83, True)):
            with self.subTest(value=value):
                output_seal = self.current_seal("output", value, provisional=provisional)
                incomplete = joint.check(self.joint, [academic_seal, taste_seal, output_seal])["composite"]
                self.assertEqual(incomplete["status"], "INCOMPLETE")
                self.assertIsNone(incomplete["value"])
                self.assertIsNone(incomplete["grade"])

    def test_current_scientific_fail_or_hold_keeps_mean_diagnostic(self):
        self.current_plan()
        for institute, status in (("academic", "FAIL"), ("output", "FAIL"), ("academic", "HOLD")):
            with self.subTest(institute=institute, status=status):
                seals = [self.current_seal(kind, score, science=status if kind == institute else "PASS")
                         for kind, score in zip(joint.INSTITUTES, (88, 94, 83))]
                composite = joint.check(self.joint, seals)["composite"]
                self.assertEqual(composite["status"], "DIAGNOSTIC")
                self.assertEqual(composite["scientific_status"], status)
                self.assertEqual(composite["value"], 88.33)
                self.assertIsNone(composite["grade"])

    def test_current_judgment_binds_lead_score_first_read_and_original_material(self):
        self.current_plan()
        workflow, report, path = self.current_inputs("taste", 94)
        original = joint.read(path)
        changes = {
            "lead_run_id": ("taste-specialist", "actual lead run"),
            "report_sha256": ("0" * 64, "original report"),
            "source_sha256": ("0" * 64, "locked manuscript"),
            "first_read": (academic.descriptor(self.file("other.md", "Different reading.")), "sealed first reading"),
            "first_read_scope": ("WITH_SPECIALIST_REPORTS", "manuscript-only"),
            "score": (92, "score recorded by the lead"),
            "comparators": ([], "exemplary benchmark"),
        }
        for field, (value, message) in changes.items():
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                self.file(path.name, {**original, field: value})
                self.seal("taste", workflow, report, value=94, judgment=path)

    def test_current_uses_interpretations_and_rejects_weighted_assessment(self):
        self.current_plan()
        workflow, report, marks = self.make_academic()
        with self.assertRaisesRegex(ValueError, "historical protocol"):
            self.seal("academic", workflow, report, assessment=marks)
        _, _, judgment = self.current_inputs("academic", 88)
        self.make_academic()  # Restore the ordinary assessment plan at the same path.
        with self.assertRaisesRegex(ValueError, "interpretation-only"):
            self.seal("academic", workflow, report, value=88, judgment=judgment)


if __name__ == "__main__":
    unittest.main()
