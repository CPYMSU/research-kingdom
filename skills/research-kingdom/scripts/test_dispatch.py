"""Synthetic native receipts only. No fixture is a review, live run or benchmark score."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dispatch
import dispatch_core as core
import dispatch_routes as routes
import discovery_records as dr
import institute_review as joint
import opportunities as op
import test_institute_review as fixtures
import test_taste_desk as desk
import theory_frontier as tf
from test_discovery import amend, answer, dispositions, identity


class DispatchTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.db = self.folder / "private.sqlite"
        self.paper = self.folder / "paper.md"
        self.paper.write_text("Synthetic source")
        self.fixture = fixtures.InstituteReviewTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def init(self, slots=3, route="quality", **kwargs):
        with core.ledger(self.db, create=True) as s:
            routes.plan(s, route, self.paper, core.budget("generic", slots), **kwargs)

    def cli(self, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = dispatch.main([str(x) for x in (args[0], self.db, *args[1:])])
        self.assertEqual(result, code, err.getvalue())
        return json.loads(out.getvalue()) if out.getvalue() else err.getvalue()

    def file(self, name, value):
        p = self.folder / name
        p.write_bytes(dr.encoded(value))
        return p

    def verify(self, s, job):
        key = job["task"]
        core.verify(s, job["ticket"], "controller", "paragraph 1", "Reading by " + key,
                    "Consequence for " + key, "confirm", Path(s["tasks"][key]["reply"]).read_text().strip()[:30])

    def worker(self, s, job, run=None, reply=None, receipt=None):
        key = job["task"]
        run = run or job["resume_run"] or job["ticket"]
        if not reply:
            reply = self.file(job["ticket"] + ".txt", {"synthetic": job["ticket"]})
        if not receipt and "reply_to" not in job:
            receipt = self.fixture.receipt(job["ticket"], run, [self.paper])
        core.start(s, job["ticket"], run)
        routes.receive(s, job["ticket"], reply, receipt, stopped=job["kind"] != "first")
        self.verify(s, job)

    def test_host_budget_and_inclusive_ceiling(self):
        self.assertEqual(core.budget(env={})["ceiling"], 1)
        self.assertEqual(core.budget("generic", total=4, busy=1)["ceiling"], 2)
        env = dict(CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS="4")
        self.assertEqual(core.budget(slots=8, env=env)["ceiling"], 4)
        self.assertEqual(core.budget("codex", total=4, env=env)["ceiling"], 3)
        self.assertEqual(core.budget("generic", slots=0)["ceiling"], 0)
        with self.assertRaises(ValueError):
            core.budget("generic", busy=-1)
        with self.assertRaises(ValueError):
            core.budget(env={"CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "bad"})
        if sys.version_info >= (3, 11):
            config = self.folder / "test.toml"
            config.write_text('private = "leave out"\n[agents]\nmax_concurrent_threads_per_session = 9\nmax_threads = 5')
            b = core.budget("codex", total=4, config=config)
            self.assertEqual(b["ceiling"], 3)
            self.assertNotIn("leave out", str(b))

    def test_runtime_headroom_and_live_host_reload(self):
        with patch.dict("os.environ", CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS="3"):
            self.cli("init", "--source", self.paper, "--route", "quality", "--host", "claude-code")
            self.assertEqual(self.cli("claim", "--available", 0)["jobs"], [])
            self.assertEqual(len(self.cli("claim", "--available", 1)["jobs"]), 1)
            with patch.dict("os.environ", CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS="1"):
                self.assertEqual(self.cli("claim")["jobs"], [])
            self.assertEqual(len(self.cli("claim")["jobs"]), 2)

    def test_refused_form_is_archived_before_fresh_session(self):
        record = self.file("review.json", {"run": "reviewer"})
        folder = op.request(record, core.agents.digest(self.paper), "paper", "NE")
        self.init(route="opportunity", record=record)
        frame = folder / "frame.json"
        with core.ledger(self.db) as s:
            job, = core.claim(s)
            amend(frame, **identity("rejected-run"), **{k: "Observation " + k for k in routes.studio.FRAME.split()})
            core.start(s, job["ticket"], "rejected-run")
            routes.receive(s, job["ticket"], frame, stopped=True)
            core.fail(s, job["ticket"], "Unsupported premise", stopped=True)
        with core.ledger(self.db) as s:
            job, = core.claim(s)
            self.fill(s, job, None)
            self.assertTrue(list(folder.glob("refused-*.json")))
        self.assertEqual(self.cli("resume")["counts"], {"VERIFIED": 1})

    def test_atomic_claim_restart_timeout_and_late_arrival(self):
        self.init()
        def reserve(_):
            with core.ledger(self.db) as s:
                return core.claim(s)
        with ThreadPoolExecutor(max_workers=5) as pool:
            jobs = sum(pool.map(reserve, range(5)), [])
        self.assertEqual(len(set(j["task"] for j in jobs)), 3)
        self.assertEqual(len(jobs), 3)
        ticket = jobs[0]["ticket"]
        self.cli("start", ticket, "native-x")
        status = self.cli("resume", "--timeout", 0)
        self.assertTrue(status["active"][jobs[0]["task"]]["reconcile"])
        self.assertEqual(self.cli("claim")["jobs"], [])
        self.cli("fail", ticket, "--reason", "Confirmed cancelled", "--stopped")
        self.cli("start", ticket, "late", code=2)
        new = self.cli("claim")["jobs"][0]
        self.cli("start", new["ticket"], "native-x", code=2)
        self.assertEqual(self.cli("check", code=1)["coverage"], "INCOMPLETE")

    def test_rollback_restores_capacity(self):
        self.init()
        with self.assertRaises(RuntimeError):
            with core.ledger(self.db) as s:
                core.claim(s)
                raise RuntimeError("interrupted")
        self.assertEqual(len(self.cli("claim")["jobs"]), 3)
        self.paper.write_text("different version")
        self.assertIn("Changed evidence", self.cli("check", code=2))

    def test_zero_backpressure_and_shrink_while_running(self):
        self.init(0)
        self.assertEqual(self.cli("claim")["jobs"], [])
        self.cli("capacity", "--host", "generic", "--total-slots", 4)
        jobs = self.cli("claim")["jobs"]
        self.cli("throttle", jobs[-1]["ticket"], "--reason", "Host at limit", "--stopped")
        self.assertEqual(self.cli("resume")["slots"], 2)
        self.assertEqual(self.cli("claim")["jobs"], [])
        self.cli("capacity", "--host", "generic", "--slots", 1)
        self.assertEqual(self.cli("claim")["jobs"], [])
        self.assertEqual(self.cli("resume")["occupied"], 2)

    def test_blocked_and_retry_no_implicit_waiver(self):
        self.init(1, route="scoped", profile="novelty", attempts=1)
        job = self.cli("claim")["jobs"][0]
        self.cli("fail", job["ticket"], "--reason", "Unusable assignment", "--stopped")
        self.assertEqual(self.cli("resume")["blocked"], [job["task"]])
        self.cli("advance", code=2)
        self.cli("retry", job["task"], "--reason", "Restored access to source")
        with core.ledger(self.db) as s:
            self.worker(s, core.claim(s)[0])
        self.cli("advance")
        self.assertEqual(self.cli("check")["coverage"], "VERIFIED")
        row = self.cli("audit")
        self.assertEqual(len(row["roles"]), 48)
        self.assertEqual(row["roles"]["H01"]["status"], "HISTORICAL")

    def test_all_routes_finish_with_one_two_three_or_more(self):
        for cap in (1, 2, 3, 4, 8, 18):
            for route in ("committee", "quality", "scoped"):
                self.db = self.folder / (route + str(cap))
                self.init(cap, route=route, profile="article", readers=2)
                with core.ledger(self.db) as s:
                    while not core.verified(s, s["stage"]):
                        jobs = core.claim(s)
                        self.assertTrue(jobs, (route, cap, s["held"]))
                        self.assertLessEqual(core.occupied(s), cap)
                        for job in reversed(jobs):
                            self.worker(s, job)
                    routes.advance(s)
                    self.assertTrue(routes.gate(s))
                    self.assertLessEqual(s["peak"], cap)

    def test_freed_lane_is_refilled_before_batch_returns(self):
        self.init()
        with core.ledger(self.db) as s:
            jobs = core.claim(s)
            self.worker(s, jobs[1])
            extra = core.claim(s)
            self.assertEqual(len(extra), 1)
            self.assertEqual(core.occupied(s), 3)
            self.assertEqual(s["tasks"][jobs[2]["task"]]["status"], "CLAIMED")

    def test_park_resume_lost_lead_and_rebuild(self):
        self.init()
        with core.ledger(self.db) as s:
            first = core.claim(s, 1)[0]
            self.worker(s, first)
            self.assertEqual(core.occupied(s), 1)
            core.reconcile(s, first["task"], "park", "Host detached, resumable")
            self.assertEqual(core.occupied(s), 0)
            core.reconcile(s, first["task"], "lost", "Host cannot resume")
            redo = core.claim(s, 1)[0]
            with self.assertRaises(ValueError):
                core.start(s, redo["ticket"], first["ticket"])
            self.worker(s, redo)
            for job in core.claim(s):
                self.worker(s, job)
            while True:
                jobs = core.claim(s)
                self.assertTrue(jobs)
                if jobs[0]["kind"] == "return":
                    break
                for job in jobs:
                    self.worker(s, job)
            self.assertEqual(jobs[0]["resume_run"], redo["ticket"])
            with self.assertRaises(ValueError):
                core.start(s, jobs[0]["ticket"], "new-lead")
            core.fail(s, jobs[0]["ticket"], "Host lost", stopped=True)
            self.assertEqual(s["tasks"][first["task"]]["status"], "PENDING")
            self.assertEqual(len([t for t in s["tasks"].values() if t["status"] == "VERIFIED"]), 5)

    def test_custom_dependencies_and_historical_exclusion(self):
        rows = [dict(id="one", role="T11", brief="Compare benchmarks", after=[]),
                dict(id="two", role="A09", brief="Test fit", after=["one"])]
        for change in (dict(role="H01"), dict(after=["two"]), dict(role="unknown")):
            with self.assertRaises(ValueError):
                self.init(route="tasks", record=self.file("tasks.json", [{**rows[0], **change}, rows[1]]))
        self.init(route="tasks", record=self.file("tasks.json", rows))
        with core.ledger(self.db) as s:
            job, = core.claim(s)
            self.assertEqual(job["task"], "one")
            self.worker(s, job)
            self.assertEqual(core.claim(s)[0]["task"], "two")

    def test_cannot_credit_exposure_self_review_copies_or_tampering(self):
        self.init()
        a, b, c = self.cli("claim")["jobs"]
        self.cli("start", a["ticket"], "a")
        self.cli("start", b["ticket"], "b")
        self.cli("start", c["ticket"], "c")
        reply = self.file("reading", {"origin": "a"})
        exposed = self.fixture.receipt("exposed", "a", [self.paper], exposure="UNKNOWN")
        self.cli("submit", a["ticket"], reply, "--receipt", exposed, code=2)
        first = self.fixture.receipt("first", "a", [self.paper])
        self.cli("submit", a["ticket"], reply, "--receipt", first)
        self.cli("advance", code=2)
        note = ["--excerpt", "origin", "--locator", "section 2", "--finding", "checked", "--effect", "open", "--disposition", "open"]
        self.cli("verify", a["ticket"], "--reviewer", "a", *note, code=2)
        self.cli("verify", a["ticket"], "--reviewer", "host", *note)
        receipt = self.fixture.receipt("second", "b", [self.paper])
        self.cli("submit", b["ticket"], reply, "--receipt", receipt, "--stopped", code=2)
        other = self.file("other", {"origin": "b"})
        self.cli("submit", b["ticket"], other, "--receipt", receipt, "--stopped")
        self.cli("verify", b["ticket"], "--reviewer", "host", *note, code=2)
        reply.write_text("Edited first reading")
        self.cli("check", code=2)

    def fill(self, s, job, candidate):
        """Use the real eight-method, six-test and independent challenge validators."""
        path = Path(job["reply_to"])
        run = job["task"]
        if "packet" in job:
            fields = {"status": "PROPOSE"} if s["phase"] in ("IDEAS", "THEORY") else {}
            answer(path.parent.parent, path.stem, run, **fields)
        elif s["phase"] == "FRAME":
            amend(path, **identity(run), **{k: "Reading of " + k for k in routes.studio.FRAME.split()})
        elif s["phase"] == "SYNTHESIS":
            fields = dict(discarded="Considered alternatives", next_step="Check the sample",
                          candidate_questions=[candidate] if candidate else [],
                          dispositions=dispositions(["M1"] if candidate else []))
            if not candidate:
                fields["no_candidate_reason"] = "A fixed fee already explains the observations"
            amend(path, **identity(run), **fields)
        elif s["phase"] == "CHALLENGE":
            choices = dr.read(path)["comparison"]
            for row in choices:
                row.update({k: "Compared evidence for " + k for k in op.DECISIONS.split()})
                row.update(verdict="INVESTIGATE", sources_checked=True, feasible=True)
                for k, v in row["tests"].items():
                    v.update(result=op.TESTS[k][1], reason="Evidence for " + k)
            amend(path, **identity(run), comparison=choices, independent_check="Considered original.",
                  screen_confirmed=True)
        elif s["phase"] == "GRADING":
            grades = dr.read(path)["grades"]
            for token, axes in grades.items():
                reply = dr.read(path.parent / "inbox" / (token + ".json"))["answer"]
                for dim, mark in axes.items():
                    mark.update({"pass": True, "excerpt": reply["choice"], "reason": "Mock grade for " + dim})
            amend(path, **identity(run), grades=grades)
        self.worker(s, job, run, path)

    def discovery(self, candidate=None):
        for phase in ("FRAME", "IDEAS", "SYNTHESIS", "TESTS", "CHALLENGE"):
            while True:
                with core.ledger(self.db) as s:
                    self.assertEqual(s["phase"], phase)
                    if core.verified(s, s["stage"]):
                        routes.advance(s)
                        break
                    jobs = core.claim(s)
                    self.assertTrue(jobs)
                    self.assertLessEqual(core.occupied(s), 3)
                    with self.assertRaises(ValueError):
                        routes.advance(s)
                    for job in jobs:
                        self.fill(s, job, candidate)

    def test_reverse_twenty_then_fresh_examiner(self):
        self.paper = routes.reverse.BANK
        folder = self.folder / "recovery"
        routes.reverse.prepare(folder)
        self.init(route="reverse", record=folder)
        with core.ledger(self.db) as s:
            self.assertEqual(len(s["stage"]), 20)
            while not core.verified(s, s["stage"]):
                for job in core.claim(s):
                    path = answer(folder, Path(job["packet"]).stem, job["task"], disposition="QUESTION")
                    self.worker(s, job, job["task"], path)
            routes.advance(s)
            examiner, = core.claim(s)
            self.assertEqual(examiner["role"], "Q03")
            path = folder / "grades.json"
            grades = dr.read(path)["grades"]
            for row in grades.values():
                for dim, cell in row.items():
                    cell.update(match=True, evidence="Synthetic comparison " + dim)
            amend(path, **identity("examiner"), grades=grades)
            self.worker(s, examiner, "examiner", path)
            routes.advance(s)
            self.assertTrue(routes.gate(s))

    def test_capacity_drop_with_live_lead_and_retry_after_parking(self):
        self.init()
        with core.ledger(self.db) as s:
            first, = core.claim(s, 1)
            self.worker(s, first)
            core.resize(s, core.budget("generic", 1))
            self.assertEqual(core.claim(s), [])
            core.reconcile(s, first["task"], "park", "Native detach acknowledged")
            for _ in range(5):
                job, = core.claim(s)
                self.worker(s, job)
            continuation, = core.claim(s)
            self.assertEqual(continuation["resume_run"], first["ticket"])
            self.worker(s, continuation)
            routes.advance(s)
            self.assertTrue(routes.gate(s))

    def test_frontier_twenty_four_then_examiner(self):
        self.paper = tf.BANK
        folder = self.folder / "calibration"
        tf.prepare(folder)
        self.init(route="frontier", record=folder)
        with core.ledger(self.db) as s:
            self.assertEqual(len(s["stage"]), 24)
            for _ in range(8):
                for job in core.claim(s):
                    self.fill(s, job, None)
            self.assertFalse((folder / "revealed.json").exists())
            routes.advance(s)
            examiner, = core.claim(s)
            self.assertEqual(examiner["role"], "Q20")
            self.fill(s, examiner, None)
            routes.advance(s)
            self.assertTrue(routes.gate(s))

    def test_desk_reject_still_requires_independent_report(self):
        self.paper.write_text(desk.TEXT)
        record = desk.rejected(self.paper)
        self.init(route="full")
        with core.ledger(self.db) as s, patch.object(desk.desk, "WHOLE", 0):
            for n, row in enumerate(record["editors"]):
                job, = core.claim(s)
                self.worker(s, job, row["run"], self.file("editor%d.json" % n, row))
                routes.advance(s, self.file("desk.json", record))
            self.assertEqual(s["decision"], "REJECT")
            self.assertFalse(routes.gate(s))
        self.discovery()
        self.assertEqual(self.cli("check")["planned_so_far"], 13)
        self.assertEqual(len(self.cli("audit")["reports"]), 1)

    def test_full_three_slots_real_seals_two_opportunities_and_restart(self):
        f = self.fixture
        self.paper = f.source
        record = desk.sent(f.source, fixtures.QUOTE)
        desk_file = self.file("desk.json", record)
        self.init(route="full")
        with core.ledger(self.db) as s:
            editor = record["editors"][0]
            self.worker(s, core.claim(s)[0], editor["run"], self.file("editor.json", editor))
            routes.advance(s, desk_file)
        self.discovery()
        f.native_plan(desk=desk_file)
        self.cli("advance", "--record", f.joint)
        seals = [f.native_seal(g, 85) for g in joint.INSTITUTES]
        mapping = {}
        for path in seals:
            seal = dr.read(path)
            g = seal["institute"]
            chain = dr.read(Path(seal["workflow"]["path"]))
            first = dr.read(Path(chain["first_read"]["path"]))
            mapping[g + ".first"] = (first["run_id"], first["reply"], first["receipt"])
            mapping[g + ".return"] = (first["run_id"], seal["report"], seal["turn_2_receipt"])
            for item in chain["specialists"]:
                mapping[g + "." + core.STAFF[item["role"]]] = (item["run_id"], item["reply"], item["receipt"])
        while True:
            with core.ledger(self.db) as s:
                if core.verified(s, s["stage"]):
                    break
                jobs = core.claim(s)
                self.assertTrue(jobs)
                self.assertLessEqual(core.occupied(s), 3)
                for job in jobs:
                    if job["kind"] == "reader":
                        self.worker(s, job)
                    else:
                        run, reply, receipt = mapping[job["task"]]
                        self.worker(s, job, run, Path(reply["path"]), Path(receipt["path"]))
        exchange = joint.check(f.joint, seals)
        exchange["prepared_at"] = joint.timestamp()
        path = self.file("exchange.json", exchange)
        op.request(path, core.agents.digest(self.paper), f.scope, exchange["composite"]["status"])
        self.cli("advance", "--record", path)
        self.cli("check", code=1)
        candidate = dict.fromkeys(op.CANDIDATE.split(), "private supporting evidence")
        candidate.update({k: "Private reasoning about " + k for k in routes.studio.SYNTHESIS.split()})
        candidate.update(methods=["M1"], setting="A plant offers queue priority to early buyers.",
                         question="How will paid reservations respond?", stripped_setting="A buyer acquires precedence.",
                         stripped_question="How does total participation change?", hypothesis="Total orders may fall",
                         mechanism="Late buyers leave the queue", predicted_difference="Orders shrink when service is rival.")
        self.discovery(candidate)
        report = self.cli("audit")
        self.assertTrue(report["coverage"])
        self.assertEqual(report["peak"], 3)
        self.assertEqual(report["counts"], {"VERIFIED": 59})  # desk + 11 + 27 + 20
        self.assertEqual(len(report["reports"]), 2)
        self.assertEqual(len(report["roles"]["Q02"]["tasks"]), 2)
        self.cli("check")
        cmd = [sys.executable, "-B", op.__file__, "deliver", path, "--dispatch-db", self.db]
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        subprocess.run([*cmd, "--also", desk_file], check=True, capture_output=True)
        (op.paths(path) / op.REPORT).write_text("edited")
        self.cli("check", code=2)
