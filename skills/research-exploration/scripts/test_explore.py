"""Tests for the exploration record. Every scan, folder and pattern here is invented."""
from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import explore


def run(*args):
    """Return the exit code and everything printed."""
    out = io.StringIO()
    with patch.object(sys, "argv", ["explore.py", *map(str, args)]), redirect_stdout(out), redirect_stderr(out):
        try:
            code = explore.main()
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue()


class Record(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name) / "scan"

    def start(self, lines="prices", frozen=True):
        explore.init(self.work, lines, "Harbour scan", "all 2024 values")
        for path in (self.work / "RULES.md", self.work / "SUMMARY.md", *self.work.glob("lines/*/PLAN.md")):
            path.write_text(path.read_text(encoding="utf-8").replace("TODO", "Done:"), encoding="utf-8")
        if frozen:
            for path in (self.work / "RULES.md", *self.work.glob("lines/*/PLAN.md")):
                explore.freeze(path, "structure only")
        return self.work / "lines" / lines.split(",")[0]

    def keep(self, line, key="C1", **changes):
        (line / "out" / f"{key}.csv").write_text("invented\n", encoding="utf-8")
        entry = dict(id=key, pattern="Cold stores soften the fall in price", verdict="keep", placebo="oysters: none",
                     robustness="same without the largest harbour", evidence=f"out/{key}.csv", next_test="2024")
        explore.add(line, **{**entry, **changes})

    def finish(self, line, key="C1"):
        for path in (line / "FINDINGS.md", line / "VERIFICATION.md", self.work / "SUMMARY.md"):
            with path.open("a", encoding="utf-8") as out:
                out.write(f"\n{key} holds in a narrower form.\n")


class Init(Record):
    def test_creates_shared_rules_and_separate_lines(self):
        self.assertEqual(explore.init(self.work, "prices, catches", "Harbour scan", "all 2024 values."), ["prices", "catches"])
        rules = (self.work / "RULES.md").read_text(encoding="utf-8")
        self.assertIn("# Harbour scan: rules for every line", rules)
        self.assertIn("all 2024 values. Nobody opens", rules)
        self.assertIn("- `lines/catches/`", rules)
        for text in ("{title}", "{hold_out}", "{lines}", "{line}"):
            for path in self.work.rglob("*.md"):
                self.assertNotIn(text, path.read_text(encoding="utf-8"))
        for name in ("PLAN.md", "DEVIATIONS.md", "scripts", "out"):
            self.assertTrue((self.work / "lines" / "prices" / name).exists())

    def test_reserved_data_must_be_decided(self):
        explore.init(self.work, "prices")
        self.assertIn("TODO Decide which years", (self.work / "RULES.md").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "TODO"):
            explore.freeze(self.work / "RULES.md")

    def test_never_writes_over_earlier_work(self):
        self.start()
        with self.assertRaises(OSError):
            explore.init(self.work, "prices")

    def test_rejects_unusable_names(self):
        for names in ("", " , ", "a,a", "Prices,prices", "a/b", "..", "a?", "a."):
            with self.subTest(names=names), self.assertRaises(ValueError):
                explore.init(self.work, names)
        self.assertFalse(self.work.exists())

    def test_names_in_any_script(self):
        explore.init(self.work, "價格,產量")
        self.assertTrue((self.work / "lines" / "價格" / "PLAN.md").is_file())

    def test_refuses_the_public_checkout(self):
        # The skill may be installed elsewhere, so the checkout is recognised by what it holds.
        checkout = Path(self.temp.name) / "public"
        (checkout / "skills" / "research-kingdom").mkdir(parents=True)
        (checkout / "skills" / "research-kingdom" / "SKILL.md").write_text("invented", encoding="utf-8")
        (checkout / ".git").mkdir()
        for work in (checkout, checkout / "scan", checkout / "notes" / "deeper" / "scan", explore.ROOT / "scan"):
            with self.subTest(work=work), self.assertRaisesRegex(ValueError, "private"):
                explore.init(work, "prices")
        self.assertFalse((checkout / "scan").exists())
        other = Path(self.temp.name) / "own-project"
        (other / ".git").mkdir(parents=True)
        self.assertEqual(explore.init(other / "scan", "prices"), ["prices"])


class Freeze(Record):
    def test_records_hash_and_keeps_a_copy(self):
        line = self.start()
        row = explore.table(line / "FREEZE.csv")[0]
        self.assertEqual(row["sha256"], explore.digest((line / "PLAN.md").read_bytes()))
        self.assertEqual(row["note"], "structure only")
        self.assertEqual((line / "frozen" / f"{row['sha256'][:12]}-PLAN.md").read_bytes(), (line / "PLAN.md").read_bytes())
        self.assertIn("unchanged", explore.freeze(line / "PLAN.md"))
        self.assertEqual(len(explore.table(line / "FREEZE.csv")), 1)

    def test_a_changed_plan_needs_a_reason(self):
        line = self.start()
        with (line / "PLAN.md").open("a", encoding="utf-8") as out:
            out.write("\nKeep if larger than 0.01.\n")
        with self.assertRaisesRegex(ValueError, "addendum"):
            explore.freeze(line / "PLAN.md")
        self.assertTrue(any("PLAN.md changed" in text for text in explore.check(self.work)))
        explore.freeze(line / "PLAN.md", amend="corrected a unit before any result")
        self.assertIn("AMENDED: corrected a unit", explore.table(line / "FREEZE.csv")[-1]["note"])
        self.assertFalse(any("changed" in text for text in explore.check(self.work)))

    def test_an_altered_copy_or_missing_plan_is_reported(self):
        line = self.start()
        next((line / "frozen").iterdir()).write_text("rewritten", encoding="utf-8")
        (line / "PLAN.md").rename(line / "OLD.md")
        text = "\n".join(explore.frozen_problems(line))
        self.assertIn("altered", text)
        self.assertIn("missing", text)

    def test_other_files_can_be_frozen(self):
        line = self.start()
        lists = line / "event_dates.bin"
        lists.write_bytes(b"\xff\xfe\x00")
        self.assertIn("frozen", explore.freeze(lists))


class Ledger(Record):
    def test_a_survivor_needs_its_support(self):
        line = self.start()
        for name in explore.SUPPORT:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                self.keep(line, **{name: " "})
        self.assertFalse((line / "ledger.csv").exists())

    def test_other_verdicts_need_a_reason(self):
        line = self.start()
        for verdict in ("park", "drop", "untestable", "aside"):
            with self.subTest(verdict=verdict), self.assertRaisesRegex(ValueError, "reason"):
                explore.add(line, id="C2", pattern="Prices rise on Fridays", verdict=verdict)
        with self.assertRaisesRegex(ValueError, "reason"):
            self.keep(line, verdict="qualify")
        with self.assertRaisesRegex(ValueError, "Verdict"):
            explore.add(line, id="C2", pattern="Prices rise on Fridays", verdict="confirmed")
        with self.assertRaisesRegex(ValueError, "PLAN.md"):
            explore.add(self.work, id="C2", pattern="Prices rise on Fridays", verdict="open")

    def test_the_last_row_counts_and_history_stays(self):
        line = self.start()
        explore.add(line, id="C1", pattern="Prices rise on Fridays", verdict="open")
        explore.add(line, id="C1", pattern="Prices rise on Fridays", verdict="drop", reason="fails in ordinary weeks")
        explore.add(line, id="C2", pattern="Captains prefer blue nets", verdict="aside", reason="no data on nets")
        counts, survivors = explore.tally(self.work)
        self.assertEqual((counts["prices"]["drop"], counts["prices"]["open"], counts["prices"]["aside"]), (1, 0, 1))
        self.assertEqual(survivors, [])
        self.assertIn("Computed: 1. Kept: 0.", explore.report(self.work))
        self.assertIn("Set aside before computing: 1.", explore.report(self.work))
        self.assertEqual(len(explore.table(line / "ledger.csv")), 3)

    def test_text_in_any_script_survives(self):
        line = self.start()
        explore.add(line, id="C1", pattern="冷庫使魚價跌得較少, 牡蠣不受影響", verdict="drop", reason="只有一個港口")
        self.assertEqual(explore.current(line)["C1"]["pattern"], "冷庫使魚價跌得較少, 牡蠣不受影響")
        self.assertTrue((line / "ledger.csv").read_bytes().startswith(b"\xef\xbb\xbf"))


class Check(Record):
    def test_a_complete_record_passes(self):
        line = self.start()
        self.keep(line)
        self.finish(line)
        self.assertEqual(explore.check(self.work), [])

    def test_a_search_that_keeps_nothing_passes(self):
        line = self.start()
        explore.add(line, id="C1", pattern="Prices rise on Fridays", verdict="drop", reason="fails in ordinary weeks")
        self.assertEqual(explore.check(self.work), [])

    def test_names_each_gap(self):
        line = self.start("prices,catches")
        self.keep(line, evidence="out/C1.csv; out/absent.csv")
        explore.add(line, id="C2", pattern="Prices rise on Fridays", verdict="open")
        text = "\n".join(explore.check(self.work))
        for part in ("out/absent.csv", "FINDINGS.md", "VERIFICATION.md", "SUMMARY.md does not mention prices/C1",
                     "C2 still has no verdict"):
            self.assertIn(part, text)

    def test_an_id_inside_another_id_is_not_a_mention(self):
        line = self.start()
        self.keep(line)
        self.finish(line, "C10")
        self.assertIn("C1 has no entry in FINDINGS.md", "\n".join(explore.check(self.work)))

    def test_results_before_the_plan(self):
        line = self.start(frozen=False)
        explore.freeze(self.work / "RULES.md")
        self.keep(line)
        self.assertIn("never frozen", "\n".join(explore.check(self.work)))
        old = 1_600_000_000
        os.utime(line / "out" / "C1.csv", (old, old))
        with patch.object(explore, "now", return_value="2099-01-01T00:00:00Z"):
            explore.freeze(line / "PLAN.md")
        text = "\n".join(explore.check(self.work))
        self.assertIn("recorded before the plan was frozen: C1", text)
        self.assertIn("out/C1.csv is older than the frozen plan", text)
        (line / "DEVIATIONS.md").write_text("C1.csv is an input copied from the archive.\n", encoding="utf-8")
        self.assertNotIn("is older", "\n".join(explore.check(self.work)))

    def test_rules_and_summary_are_required(self):
        self.start(frozen=False)
        (self.work / "SUMMARY.md").write_text("TODO\n", encoding="utf-8")
        text = "\n".join(explore.check(self.work))
        self.assertIn("RULES.md was never frozen", text)
        self.assertIn("SUMMARY.md is missing or still has TODO", text)


class CommandLine(Record):
    def test_a_whole_search(self):
        code, text = run("init", self.work, "--lines", "prices", "--hold-out", "2024")
        self.assertEqual(code, 0, text)
        line = self.work / "lines" / "prices"
        self.assertEqual(run("freeze", line / "PLAN.md")[0], 2)
        for path in (self.work / "RULES.md", line / "PLAN.md", self.work / "SUMMARY.md"):
            path.write_text(path.read_text(encoding="utf-8").replace("TODO", "Done:"), encoding="utf-8")
        self.assertEqual(run("freeze", self.work / "RULES.md", line / "PLAN.md", "--note", "structure only")[0], 0)
        for number in range(1, 21):
            code, text = run("add", line, "--id", f"C{number}", "--pattern", "An invented pattern", "--verdict", "drop",
                             "--reason", "fails in ordinary years")
            self.assertEqual(code, 0, text)
        code, text = run("check", self.work)
        self.assertEqual((code, "complete" in text), (0, True), text)
        code, text = run("tally", self.work)
        self.assertIn("Computed: 20. Kept: 0.", text)
        self.assertIn("about 1.0 of the 20", text)

    def test_problems_give_a_failing_exit_code(self):
        self.start(frozen=False)
        self.assertEqual(run("check", self.work)[0], 1)
        self.assertEqual(run("tally", Path(self.temp.name))[0], 2)


if __name__ == "__main__":
    unittest.main()
