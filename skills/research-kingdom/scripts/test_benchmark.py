"""An invented benchmark shows what a field needs before anybody scores a work of it."""

import json
import re
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import benchmark

HERE = Path(__file__).resolve().parent
GENERAL = json.loads((benchmark.FOLDER / "general.json").read_text(encoding="utf-8"))


def ready():
    """Return a complete record. Its works come from the general ruler, and the rest is invented."""
    record = deepcopy(GENERAL)
    record.update(id="fixture-household-1", field="Household finance", covers=["household finance", "consumer credit"])
    for row in record["works"]:
        row.update(attack="Invented objection to the entry.", answer="Invented answer from the sources.")
    record["ordinary"] = [{"work": "An invented survey of borrowers, 2020", "link": "https://example.org/survey",
                           "missing": "It counts late payments and never asks what lenders do about them."}]
    record["built"] = {"date": "2026-12-31", "brief": "Field: household finance. Kind of work: field experiment.",
                       "builders": [{"role": "research_discipline", "run": "first", "model": "A"},
                                    {"role": "research_originality", "run": "second", "model": "B"}],
                       "challenger": {"run": "third", "model": "A"}}
    return record


class BenchmarkTests(unittest.TestCase):
    def cli(self, *args, code=0):
        found = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "benchmark.py"), *map(str, args)],
                               capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(found.returncode, code, found.stdout + found.stderr)
        return found.stdout or found.stderr

    def test_a_complete_record_is_ready_and_every_gap_makes_it_a_draft(self):
        self.assertEqual(benchmark.problems(ready()), [])
        self.assertEqual(benchmark.status(ready()), "READY")
        changes = {
            "covers": lambda r: r.update(covers=[]),
            "system needs": lambda r: r["system"].update({"return": "..."}),
            "works needs at least 6": lambda r: r.update(works=r["works"][:5]),
            "proof needs at least 4": lambda r: r.update(proof=r["proof"][:3]),
            "ordinary needs": lambda r: r.update(ordinary=[]),
            "traps needs": lambda r: r.update(traps=r["traps"][:1]),
            "id of its own": lambda r: r["works"][1].update(id=r["works"][0]["id"]),
            "one of the forms": lambda r: r["works"][0].update(form="famous"),
            "fill in before": lambda r: r["works"][0].update(system=""),
            "independent source": lambda r: r["works"][0].update(shown_by=r["works"][0]["link"]),
            "challenger's objection": lambda r: r["works"][0].update(attack=""),
            "different forms": lambda r: [row.update(form="theory") for row in r["works"]],
            "a case that failed": lambda r: r["proof"][0].update(failed=""),
            "step that separates": lambda r: r["ordinary"][0].update(missing=""),
            "what it lacks": lambda r: r["traps"][0].update(lacks=""),
            "run of their own": lambda r: r["built"]["challenger"].update(run="first"),
            "neutral brief": lambda r: r["built"].update(brief=""),
            "why it stays out": lambda r: r.update(left_out=[{"work": "An invented famous work, 1990", "why": ""}]),
        }
        for message, change in changes.items():
            with self.subTest(message=message):
                record = ready()
                change(record)
                self.assertEqual(benchmark.status(record), "DRAFT")
                self.assertTrue(any(message in line for line in benchmark.problems(record)), benchmark.problems(record))

    def test_the_general_ruler_never_carries_a_formal_score(self):
        self.assertEqual(benchmark.status({**ready(), "id": "general"}), "GENERAL")
        self.assertEqual(benchmark.describe(benchmark.locate("general"))["status"], "GENERAL")

    def test_the_general_benchmark_says_the_same_as_the_ruler(self):
        page = (HERE.parent / "references" / "ruler.md").read_text(encoding="utf-8")
        page = re.sub(r"\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", page)
        self.assertEqual(len(GENERAL["works"]), 13)
        for row in GENERAL["works"]:
            for name in ("work", *benchmark.WORK):
                with self.subTest(work=row["id"], name=name):
                    self.assertIn(row[name], page)

    def test_every_benchmark_of_a_field_in_the_skill_is_ready(self):
        found = [path for path in benchmark.FOLDER.glob("*.json") if path.stem != "general"]
        self.assertTrue(found)
        page = (HERE.parent / "references" / "benchmark.md").read_text(encoding="utf-8")
        for path in found:
            with self.subTest(path=path.name):
                record = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(benchmark.problems(record), [])
                self.assertEqual(record["id"], path.stem)
                self.assertIn(f"(benchmarks/{path.name})", page)

    def test_a_locked_benchmark_cannot_change(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "field.json"
            path.write_text(json.dumps(ready()), encoding="utf-8")
            entry = benchmark.describe(path)
            benchmark.verify(entry, Path(folder))
            with self.assertRaisesRegex(ValueError, "differs from the one"):
                benchmark.verify({**entry, "status": "DRAFT"}, Path(folder))
            path.write_text(json.dumps({**ready(), "proof": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                benchmark.verify(entry, Path(folder))
        general = {row["id"] for row in GENERAL["works"]}
        self.assertEqual(benchmark.works({"works": ["lake-1"]}), {"field": {"lake-1"}, "all": {"lake-1", *general}})

    def test_builders_receive_the_same_neutral_task(self):
        with TemporaryDirectory() as folder:
            out = Path(folder) / "brief"
            self.cli("brief", "--field", "Lake ecology", "--object", "how lakes change", "--kind", "field study", "--out", out)
            first, second = ((out / f"builder-{number}.md").read_text(encoding="utf-8") for number in (1, 2))
            for text in (first, second):
                self.assertIn("Lake ecology", text)
                self.assertIn("You do not know which one", text)
                self.assertIn('"shown_by"', text)
            self.assertNotEqual(first, second)
            self.assertIn("Bring down whatever does not deserve its place", (out / "challenger.md").read_text(encoding="utf-8"))
            draft = json.loads((out / "benchmark.json").read_text(encoding="utf-8"))
            self.assertEqual(benchmark.status(draft), "DRAFT")
            self.cli("brief", "--field", "Lake ecology", "--object", "x", "--kind", "y", "--out", out, code=2)

    def test_the_commands_answer(self):
        listed = json.loads(self.cli("list"))
        self.assertIn("general", [row["id"] for row in listed])
        self.assertIn("snow-1855", self.cli("show", "general"))
        self.assertIn("Proposed and left out", self.cli("show", "economics"))
        self.assertIn("benchmark.py brief", self.cli("check", "astrology", code=2))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "field.json"
            path.write_text(json.dumps(ready()), encoding="utf-8")
            self.assertEqual(json.loads(self.cli("check", path))["status"], "READY")
            path.write_text(json.dumps({**ready(), "traps": []}), encoding="utf-8")
            self.assertEqual(json.loads(self.cli("check", path, code=1))["missing"], ["traps needs at least 2 entries"])


if __name__ == "__main__":
    unittest.main()
