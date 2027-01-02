"""Synthetic records exercise the read-only handoff across all three workflows."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import timedelta, datetime, timezone

import agent_review as academic
import committee_review as taste
import institute_dispatch as dispatch
import institute_review as joint
import institute_scores as scores
from test_argument_review import sample
from test_benchmark import ready
from test_institute_scores import sample as earned
from test_taste_desk import FIRST, LAST, advise, sent, whole

QUOTE = "compares borrowers with distinct credit terms"


def view(institute, quote=QUOTE):
    return {"view": f"For {institute} the fixture shows how terms and repayment move together.",
            "stands": {"what": "The comparison is stated plainly.", "quote": quote},
            "advice": advise(quote, f"Show for {institute} who chose the credit terms.")}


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
        self.field = ready()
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

    def current_plan(self, protocol=joint.SCOPED_PROTOCOL):
        self.joint = self.file("current.json", joint.plan(
            self.source, self.version, self.scope, self.cp, self.approval, [self.evidence],
            protocol=protocol, comparison=self.comparison_record() if protocol == joint.SCOPED_PROTOCOL else None,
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
        if joint.read(self.joint)["protocol"] == joint.SCOPED_PROTOCOL:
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
        self.assertEqual(result["protocol"], joint.EXCHANGE_PROTOCOLS[joint.SCOPED_PROTOCOL])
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

    def test_a_thesis_brings_the_audit_of_its_chapters(self):
        text = json.dumps(whole(self.source)).replace("The ferry company bought no second boat", "compares borrowers")
        desk = self.file("desk.json", json.loads(text.replace(FIRST, QUOTE).replace(LAST, QUOTE)))
        out = self.cli("plan", "--work-id", "Fixture-credit", "--source", self.source, "--version", self.version, "--scope", self.scope,
                       "--confirmed-cp", self.cp, "--cp-approval", self.approval, "--desk", desk, "--comparison-basis",
                       self.file("basis.json", self.comparison_record()), "--benchmark", self.file("benchmark.json", self.field), "--out", self.folder / "whole.json")
        self.assertTrue(out["thesis"])

    def test_cli_plan_requires_and_locks_a_substantive_comparison_basis(self):
        record = self.comparison_record()
        basis = self.file("basis.json", record)
        path = self.folder / "cli-plan.json"
        args = ("plan", "--work-id", "Fixture-credit", "--source", self.source,
                "--version", self.version, "--scope", self.scope,
                "--confirmed-cp", self.cp, "--cp-approval", self.approval, "--out", path)
        self.assertIn("--comparison-basis", self.cli(*args, exit_code=2))
        self.assertIn("Let the Taste desk read", self.cli(*args, "--comparison-basis", basis, exit_code=2))
        args += ("--desk", self.file("desk.json", sent(self.source, QUOTE)))
        self.assertIn("Name the benchmark of this field", self.cli(*args, "--comparison-basis", basis, exit_code=2))
        args += ("--benchmark", self.file("benchmark.json", self.field))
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
        self.assertIn("sha256", plan["desk"])
        self.assertEqual((plan["benchmark"]["id"], plan["benchmark"]["status"]), ("fixture-household-1", "READY"))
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
        self.assertFalse(joint.opportunities.paths(exchange).exists())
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

    def native_plan(self, **proposition):
        self.joint = self.file("native.json", joint.plan(
            self.source, self.version, self.scope, evidence=[self.evidence], comparison=self.comparison_record(),
            work_id="fixture-credit", discipline="Household finance",
            field_benchmark=self.file("benchmark.json", self.field), **proposition,
        ))
        return joint.read(self.joint)

    def receipt(self, label, run_id, inputs, *, exposure="WITHHELD", when=None):
        now = when or datetime.now(timezone.utc)
        instruction = self.file(f"{label}-instruction.txt", f"Synthetic host assignment {label}.")
        return self.file(f"{label}-receipt.json", {
            "host": "Test synthetic host", "run_id": run_id, "exposure": exposure,
            "dispatched_at": (now - timedelta(microseconds=1)).isoformat(), "returned_at": now.isoformat(),
            "inputs": [academic.descriptor(path) for path in inputs],
            "input_record": academic.descriptor(instruction),
        })

    def native_first(self, institute, *, exposure="WITHHELD"):
        record = joint.read(self.joint)
        card = self.file(f"{institute}-card.json", dispatch.first_card(record, institute))
        raw = self.file(f"{institute}-independent.md", f"Independent first reading from {institute}.")
        event = self.receipt(f"{institute}-first", f"{institute}-native", [self.source], exposure=exposure)
        seal = self.file(f"{institute}-first.json", dispatch.seal_first(
            record, institute, academic.digest(self.joint), card, event, raw, self.folder,
        ))
        return seal, raw

    def native_inputs(self, institute, value, *, scope=None, science="PASS", complete=True, exposure="WITHHELD"):
        record = joint.read(self.joint)
        first, initial = self.native_first(institute, exposure=exposure)
        roles = dispatch.REQUIRED[institute]
        if not complete:
            roles = roles[:-1]
        rows = []
        for role in roles:
            event = self.receipt(role, role, [self.source, self.evidence])
            raw = self.file(f"{role}-independent.md", f"Original interpretation from {role}, paragraph 1.")
            rows.append((role, event, raw))
        handoff = self.file(f"{institute}-turn-2.json", dispatch.prepare_handoff(
            record, institute, academic.digest(self.joint), first, rows, self.folder,
        ))
        received = datetime.fromisoformat(joint.read(handoff)["prepared_at"]) + timedelta(microseconds=2)
        second = self.receipt(f"{institute}-turn-2", f"{institute}-native", [handoff], when=received)
        report = self.file(f"{institute}-final.md", f"{institute}'s synthesis and source comparisons.")
        judgments = {
            "protocol": joint.LEAD_JUDGMENT_PROTOCOL,
            "lead_run_id": f"{institute}-native",
            "source_sha256": academic.digest(self.source),
            "report_sha256": academic.digest(report),
            "first_read_scope": "MANUSCRIPT_ONLY",
            "first_read": academic.descriptor(initial),
            "assessed_scope": scope or self.scope,
            "score": value,
            "comparators": [{
                "kind": "both", "reference": "Source paper on household finance", "locator": "Sections 2–3",
                "finding": "The original design studies exogenous repayment terms.",
                "comparison": "This fixture evaluates a different term adjustment with the same evidence design.",
                "justification": "The study is closest in design and exemplary in how it checks the comparison.",
                "fit": "MATCHED", "fit_reason": "Same repayment response and borrower design.",
                "reading_scope": "Full original argument and identification tables in Sections 2–3.",
            }] if value is not None else [],
        }
        if institute == "academic" or science != "PASS":
            judgments["scientific_check"] = {"status": science, "location": "Paragraph 1",
                                             "reason": "Scientific judgment for this fixture."}
        if institute == "academic":
            judgments["evidence_checks"] = [
                {"id": row["id"], "status": "SUPPORTED", "location": "Paragraph 1",
                 "reason": "The fixture records the design and the relevant borrowing sample."}
                for row in record["comparison_basis"]["required_evidence"]
            ]
        if "argument_policy" in record:
            judgments["argument_review"] = sample(academic.digest(initial))
        if "opinions" in record:
            judgments["opinion"] = view(institute)
        if "score_policy" in record and value is not None:
            judgments["score_review"] = earned(institute, value, QUOTE, science, record["score_policy"])
        return handoff, second, report, self.file(f"{institute}-judgment.json", judgments)

    def native_seal(self, institute, value, *, scope=None, provisional=False, inputs=None, **kwargs):
        handoff, receipt, report, judgment = inputs or self.native_inputs(institute, value, scope=scope, **kwargs)
        return self.file(f"{institute}-native-seal.json", joint.seal(
            self.joint, institute, handoff, report, "Judgment and original evidence at paragraph 1.",
            "Entire paper and the registered companion material.", None, value, provisional, value is None,
            judgment=judgment, turn_2_receipt=receipt, assessed_scope=scope or self.scope,
        ))

    def test_argument_is_required_and_verified_on_native_seals(self):
        self.native_plan()
        inputs = self.native_inputs("taste", 85)
        data = joint.read(inputs[-1])
        row = data.pop("argument_review")
        for value in (None, {**row, "first_sha256": "f" * 64}, {**row, "credit": [1]}):
            self.file(inputs[-1].name, dict(data, argument_review=value))
            with self.assertRaisesRegex(ValueError, "argument_review"):
                self.native_seal("taste", 85, inputs=inputs)

    def test_scores_are_earned_on_native_seals(self):
        self.native_plan()
        inputs = self.native_inputs("taste", 80)
        data = joint.read(inputs[-1])
        row = data["score_review"]
        reader = dict(row["own_check"], sure=True, matches=True)
        swapped = dict(row["tests"], question=row["tests"]["idea"], idea=row["tests"]["question"])
        for value, message in ((None, "supply the record"), (dict(row, challenge=None), "supply challenge"),
                               (dict(row, own_check=reader, tests=swapped), "idea 3 is a no"),
                               (earned("taste", 80), "not in the locked manuscript"),
                               (earned("taste", 45, QUOTE), "add up to 44")):
            self.file(inputs[-1].name, dict(data, score_review=value))
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, "score_review.*" + message):
                self.native_seal("taste", 80, inputs=inputs)
        self.native_seal("taste", 80)

    def test_every_institute_owes_its_own_opinion_and_advice(self):
        self.native_plan()
        for value in (80, None):
            inputs = self.native_inputs("taste", value)
            data = joint.read(inputs[-1])
            for change, message in ((None, "needs `opinion`"), (dict(view("taste"), advice=[]), "pieces of advice"),
                                    (dict(view("taste"), stands={"what": "Nothing.", "quote": "Nobody wrote this passage"}), "does not stand")):
                self.file(inputs[-1].name, dict(data, opinion=change))
                with self.subTest(value=value, message=message), self.assertRaisesRegex(ValueError, message):
                    self.native_seal("taste", value, inputs=inputs)
        self.assertIn("references/independent-opinions.md", dispatch.review_instruction(joint.read(self.joint), "output"))
        seals = [self.native_seal(institute, 80) for institute in joint.INSTITUTES]
        out = self.folder / "exchange.json"
        self.cli("prepare-exchange", self.joint, *(part for seal in seals for part in ("--seal", seal)), "--out", out)
        text = out.with_suffix(".opinions.md").read_text(encoding="utf-8")
        for institute in joint.INSTITUTES:
            self.assertIn(f"Show for {institute} who chose", text)
        self.assertIn("Raised by more than one institute", text)
        same = {name: view("taste") for name in ("academic", "taste")}
        with self.assertRaisesRegex(ValueError, "writes its own opinion"):
            joint.opinion.own(same)

    def test_thesis_taste_needs_paragraph_review(self):
        self.native_plan(thesis=True)
        with self.assertRaisesRegex(ValueError, "paragraph_logic"):
            self.native_seal("taste", 82)
        inputs = self.native_inputs("taste", 80)
        record = joint.read(inputs[-1])
        ledger = joint.paragraph_logic.inventory(self.source)
        for p in ledger["paragraphs"]:
            p.update(role="METHOD", chapter="One", why="Which terms?", answer=p["opening"],
                     basis="Original terms", use="Identify borrowers", verdict="WORKS")
        record["paragraph_logic"] = academic.descriptor(self.file("ledger.json", ledger))
        self.file(inputs[-1].name, record)
        self.native_seal("taste", 80, inputs=inputs)

    def test_prior_plan_retains_seal_behavior(self):
        plan = self.native_plan()
        del plan["argument_policy"], plan["score_policy"], plan["benchmark"], plan["opinions"]
        self.file(self.joint.name, plan)
        self.native_seal("taste", 85)

    def test_a_plan_of_the_earlier_policy_is_replayed_without_the_system_gate(self):
        plan = self.native_plan()
        plan["score_policy"] = scores.EARLIER
        del plan["benchmark"]
        self.file(self.joint.name, plan)
        seals = [self.native_seal(institute, value) for institute, value in zip(joint.INSTITUTES, (88, 94, 83))]
        result = joint.check(self.joint, seals)
        self.assertEqual((result["composite"]["status"], result["composite"]["grade"]), ("ASSESSED", 3))
        self.assertNotIn("system_standard", result)
        self.assertNotIn("benchmark", result)
        self.assertIn("economy", result["scores"]["taste_score"]["score_review"]["tests"])

    def test_a_work_that_proves_no_system_receives_no_grade(self):
        for policy, value, mean, meaning in ((scores.POLICY, 45, 72.0, "even if it touches one"),
                                             (scores.ENDING, 48, 73.0, "stops at its phenomenon")):
            with self.subTest(policy=policy):
                plan = self.native_plan()
                plan["score_policy"] = policy
                self.file(self.joint.name, plan)
                seals = [self.native_seal(institute, number) for institute, number in zip(joint.INSTITUTES, (88, value, 83))]
                result = joint.check(self.joint, seals)
                self.assertEqual(result["composite"]["status"], "FILTERED")
                self.assertEqual(result["composite"]["value"], mean)
                self.assertIsNone(result["composite"]["grade"])
                self.assertEqual(result["system_standard"]["verdict"], "PHENOMENON")
                self.assertIn(meaning, result["system_standard"]["meaning"])
                self.assertEqual(result["system_standard"]["ends_at"], QUOTE)
                self.assertNotIn("say_with_it", result["system_standard"])
                self.assertEqual("stands" in result["system_standard"], policy == scores.POLICY)

    def test_a_founding_method_is_filtered_and_its_influence_is_said_with_it(self):
        def results(verdict, step):
            return {"taste": {"score_review": {"system": {"verdict": verdict}, "influence": {"ten_years": 1}}},
                    "advancement": {"score_review": {"influence": {"ten_years": step}}}}
        self.assertIn("same opening", joint.system_view(results("PHENOMENON", 4))["say_with_it"])
        self.assertNotIn("say_with_it", joint.system_view(results("PHENOMENON", 3)))
        self.assertNotIn("say_with_it", joint.system_view(results("SYSTEM", 5)))

    def test_a_field_needs_its_benchmark_before_anybody_scores(self):
        with self.assertRaisesRegex(ValueError, "Name the benchmark of this field"):
            joint.plan(self.source, self.version, self.scope, evidence=[self.evidence], comparison=self.comparison_record(),
                       work_id="fixture-credit")
        self.field["traps"] = []
        self.native_plan()
        with self.assertRaisesRegex(ValueError, "finished benchmark of the field"):
            self.native_seal("taste", 80)
        self.native_seal("taste", 80, provisional=True)
        self.field = ready()
        self.native_plan()
        seal = self.native_seal("taste", 80)
        handoff = joint.read(self.folder / "taste-turn-2.json")
        self.assertEqual(handoff["benchmark"]["id"], "fixture-household-1")
        self.assertNotIn("benchmark", joint.read(self.folder / "taste-card.json"))
        self.file("benchmark.json", {**self.field, "proof": self.field["proof"][:4]})
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            joint.check(self.joint, [seal])

    def test_native_no_proposition_or_author_brief_can_complete(self):
        plan = self.native_plan()
        self.assertEqual(plan["core_proposition_status"], "ABSENT")
        self.assertEqual(plan["core_proposition"], {})
        for institute in joint.INSTITUTES:
            card = self.cli("first-read-card", self.joint, institute)
            self.assertEqual(card["inputs"], {"sources": [plan["source"]]})
            self.assertEqual(card["discipline"], "Household finance")
            self.assertNotIn("comparison_basis", card)
        seals = [self.native_seal(institute, score) for institute, score in zip(joint.INSTITUTES, (88, 94, 83))]
        args = (self.joint, *(arg for seal in seals for arg in ("--seal", seal)))
        exchange = self.folder / "native-exchange.json"
        result = self.cli("prepare-exchange", *args, "--out", exchange)
        self.assertEqual(result["review_execution"]["status"], "INDEPENDENT_RECORDED")
        root = joint.opportunities.paths(exchange)
        self.assertTrue((root / "research-opportunities.md").exists())
        self.assertEqual(joint.opportunities.binding(exchange)["source_sha256"], plan["source"]["sha256"])
        self.assertEqual(result["composite"]["value"], 88.33)
        self.assertEqual(result["composite"]["grade"], 3)
        self.assertEqual(self.cli("check", *args, "--exchange", exchange)["status"], "EXCHANGE_VERIFIED")
        self.assertEqual(self.native_plan(candidate_cp=self.cp)["core_proposition_status"], "CANDIDATE")
        self.assertEqual(self.native_plan(cp=self.cp, approval=self.approval)["core_proposition_status"], "APPROVED")

    def test_native_first_dispatch_card_and_actual_inputs_exclude_author_and_peer_material(self):
        plan = self.native_plan(cp=self.cp, approval=self.approval)
        card = self.file("first-card.json", dispatch.first_card(plan, "academic"))
        raw = self.file("first-response.md", "Original reading of the manuscript alone.")
        event = self.receipt("first", "native-first", [self.source, self.cp])
        out = self.folder / "sealed-first.json"
        args = ("seal-first-read", self.joint, "academic", "--card", card,
                "--receipt", event, "--reply", raw, "--out", out)
        self.assertIn("only the locked manuscript", self.cli(*args, exit_code=2))
        self.receipt("first", "native-first", [self.source])
        original = joint.read(card)
        self.file(card.name, {**original, "peer_score": 95})
        self.assertIn("neutral task", self.cli(*args, exit_code=2))
        self.file(card.name, original)
        self.assertEqual(self.cli(*args)["run_id"], "native-first")
        second = self.cli("prepare-turn-2", self.joint, "academic", "--first-read", out,
                          "--out", self.folder / "handoff.json")
        self.assertEqual(second["core_proposition"], plan["core_proposition"])
        self.assertIn("CANDIDATE as author-record status only", second["review_instruction"])
        self.assertIn("Never withhold, defer or", second["review_instruction"])

    def test_native_turn2_needs_same_run_and_exact_raw_specialist_material(self):
        self.native_plan()
        inputs = self.native_inputs("taste", 90)
        handoff, event, *_ = inputs
        second_receipt = joint.read(event)
        for change, expected in (
                ({"run_id": "different-native"}, "same native lead"),
                ({"dispatched_at": "2025-12-04T00:00:00+00:00"}, "before reading"),
                ({"inputs": [academic.descriptor(self.source)]}, "exact retained handoff")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, expected):
                self.file(event.name, {**second_receipt, **change})
                self.native_seal("taste", 90, inputs=inputs)
        self.file(event.name, second_receipt)
        raw = Path(joint.read(handoff)["specialists"][0]["reply"]["path"])
        raw.write_text("Changed interpretation.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differs from recorded SHA-256"):
            self.native_seal("taste", 90, inputs=inputs)

    def test_native_missing_scope_ne_and_diagnostic_are_distinct_from_execution(self):
        self.native_plan()
        academic_seal = self.native_seal("academic", 86)
        taste_seal = self.native_seal("taste", 90)
        partial = joint.check(self.joint, [academic_seal, taste_seal])
        self.assertEqual(partial["review_execution"]["status"], "PARTIAL")
        self.assertIsNone(partial["composite"]["value"])
        for scope, value, state in ((self.scope, None, "INCOMPLETE"),
                                    ("Methods appendix", 83, "SCOPE_MISMATCH"),
                                    (self.scope, 83, "PROVISIONAL")):
            with self.subTest(scope=scope, value=value):
                output = self.native_seal("output", value, scope=scope, provisional=value is not None, complete=False)
                result = joint.check(self.joint, [academic_seal, taste_seal, output])
                self.assertEqual(result["composite"]["status"], state)
                self.assertIsNone(result["composite"]["grade"])
                self.assertEqual(result["composite"]["value"], 86.33 if state == "PROVISIONAL" else None)
        with self.assertRaisesRegex(ValueError, "add up to 25"):
            self.native_seal("output", 83, science="FAIL")
        output = self.native_seal("output", 25, science="FAIL")
        diagnosis = joint.check(self.joint, [academic_seal, taste_seal, output])
        self.assertEqual(diagnosis["review_execution"]["status"], "INDEPENDENT_RECORDED")
        self.assertEqual(diagnosis["composite"]["status"], "DIAGNOSTIC")
        self.assertEqual(diagnosis["composite"]["value"], 67.0)
        self.assertIsNone(diagnosis["composite"]["grade"])
        self.assertEqual(set(diagnosis["expected_influence"]), {key for _, key in joint.INSTITUTES.values()})
        self.assertEqual(sorted(row["number"] for row in diagnosis["expected_influence"].values()), [0, 62, 62])

    def test_native_role_perspectives_have_a_temporary_mean_and_no_formal_grade(self):
        self.native_plan()
        perspectives = [
            {"institute": institute, "score": value, "assessed_scope": self.scope,
             "basis": "Evidence-based synthetic judgment.", "coverage": "Complete rule fixture."}
            for institute, value in zip(joint.INSTITUTES, (86, 90, 83))
        ]
        for perspective in perspectives:
            perspective["argument_review"] = sample()
            perspective["opinion"] = view(perspective["institute"])
            perspective["score_review"] = earned(perspective["institute"], perspective["score"], QUOTE)
        perspectives[0]["scientific_check"] = {"status": "PASS", "location": "Paragraph 1",
                                               "reason": "The stated repayment claim is supported."}
        checks = [{"id": row["id"], "status": "SUPPORTED", "location": "Paragraph 1",
                   "reason": "The comparison and sample are documented."}
                  for row in self.comparison_record()["required_evidence"]]
        perspectives[0]["evidence_checks"] = checks
        path = self.file("role-perspectives.json", {"plan_sha256": academic.digest(self.joint),
                                                    "perspectives": perspectives})
        result = joint.role_perspectives(self.joint, path)
        self.assertEqual(result["review_execution"]["status"], "ROLE_PERSPECTIVES")
        self.assertEqual(result["composite"]["status"], "PROVISIONAL")
        self.assertEqual(result["composite"]["value"], 86.33)
        self.assertIsNone(result["composite"]["grade"])
        self.assertTrue(all(row["meaning"] and row["sign"] for row in result["expected_influence"].values()))


if __name__ == "__main__":
    unittest.main()
