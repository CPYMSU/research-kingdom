"""An invented field shows that a base is checked against its sources and that a ledger is checked against the manuscript."""
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import expression_base as eb

HERE = Path(__file__).resolve().parent
TEXT = """# A shop

Prices stayed low in a street with one baker.

The baker kept the price at 2.50 because someone else might open next door. A second baker could rent the empty shop for 90 a month.

Market power was endogenously reinforced.
"""


def ready():
    sources = [{"id": f"study-{i}", "work": f"Invented study {i}, 2020", "link": f"https://example.org/{i}"} for i in range(6)]
    example = lambda i: {"source": f"study-{i % 6}", "where": "p. 1", "quote": f"Sentence number {i % 6} of an invented study."}
    terms = [{"term": f"concept {chr(97 + i)}", "says": "An exact meaning.", "earns": "A comparison of prices.", "confused": "Its neighbour.",
              "cues": [f"phrase {chr(97 + i)}"], "example": example(i)} for i in range(12)]
    terms[0].update(term="threat of entry", names=["進入威脅"], cues=["might open next door", "可能在隔壁開店"])
    terms[1].update(term="market power")
    moves = [{"id": f"move-{i}", "function": eb.FUNCTIONS[i], "does": "It separates two causes.", "weak": "Prices fell.",
              "strong": "Prices fell where a rival could enter.", "example": example(i)} for i in range(8)]
    return {"protocol": eb.PROTOCOL, "id": "shops-1", "field": "Shops", "covers": ["retail trade"], "language": "en", "sources": sources,
            "terms": terms, "moves": moves,
            "strength": [{"evidence": f"Kind {i}", "permits": ["accounts for"], "forbids": ["causes"]} for i in range(3)],
            "avoid": [{"habit": f"Habit {i}.", "why": "It hides the relation.", "instead": "State the relation."} for i in range(4)],
            "built": {"date": "2027-01-02", "builders": [{"run": "one"}, {"run": "two"}], "challenger": {"run": "three"}}}


class ExpressionBaseTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.paper = self.folder / "paper.md"
        self.paper.write_text(TEXT, encoding="utf-8")
        self.base = self.folder / "base.json"
        self.base.write_text(json.dumps(ready()), encoding="utf-8")
        (self.folder / "sources").mkdir()
        for i in range(6):
            (self.folder / "sources" / f"study-{i}.txt").write_text(f"Before. Sentence num-\nber {i} of an\ninvented study. After.", encoding="utf-8")

    def cli(self, *args, code=0):
        found = subprocess.run([sys.executable, "-B", str(HERE / "expression_base.py"), *map(str, args)], capture_output=True,
                               text=True, encoding="utf-8", check=False)
        self.assertEqual(found.returncode, code, found.stdout + found.stderr)
        return found.stdout or found.stderr

    def test_every_gap_makes_a_draft(self):
        self.assertEqual(eb.problems(ready(), self.folder / "sources"), [])
        changes = {
            "covers": lambda r: r.update(covers=[]),
            "terms needs": lambda r: r.update(terms=r["terms"][:5]),
            "fill in term": lambda r: r["terms"][2].update(earns=""),
            "listed twice": lambda r: r["terms"][3].update(term="Market power"),
            "at most 45": lambda r: r["terms"][2]["example"].update(quote="word " * 46),
            "not in the text": lambda r: r["terms"][2]["example"].update(quote="A sentence that nobody wrote."),
            "are the same": lambda r: r["moves"][0].update(strong="prices fell."),
            "six different functions": lambda r: [row.update(function="result") for row in r["moves"]],
            "forbidden verbs": lambda r: r["strength"][0].update(forbids=[]),
            "run of their own": lambda r: r["built"]["challenger"].update(run="one"),
        }
        for message, change in changes.items():
            record = ready()
            change(record)
            self.assertTrue(any(message in row for row in eb.problems(record, self.folder / "sources")), (message, eb.problems(record, self.folder / "sources")))

    def test_scan_finds_the_described_concept_and_gives_no_verdict(self):
        out = json.loads(self.cli("scan", self.paper, "--base", self.base, "--ledger", self.folder / "ledger.json"))
        self.assertIn({"term": "threat of entry", "cue": "might open next door"}, [c for row in out["read"] for c in row["may_describe"]])
        self.assertEqual(out["terms_used"]["market power"]["times"], 1)
        self.assertNotIn("score", json.dumps(out))
        self.assertTrue(eb.spotted("可能在隔壁開店", "有人可能在隔壁開店所以"))
        self.assertFalse(eb.spotted("rent", "current"))

    def entry(self, **more):
        quote = "The baker kept the price at 2.50 because someone else might open next door."
        number = next(i for i, p in enumerate((p for p in eb.manuscript_paragraphs(self.paper) if p.strip()), 1) if quote in p)
        return {"id": "X01", "paragraph": number, "quote": quote, "function": "mechanism", "relation": "A rival's cheap entry limits the price of the only baker.",
                "verdict": "NAME", "term": "threat of entry", "earned_by": "A second baker could rent the empty shop for 90 a month.",
                "reason": "The text shows what entry costs.", "rewrite": "The threat of entry kept the price of the only baker at 2.50.", "changed_numbers": "", **more}

    def check(self, entry):
        record = {**eb.ledger(self.base, self.paper), "reader": "first", "entries": [entry],
                  "concepts": [{"term": term, "work": "It explains the low price.", "home": "Section 1"} for term in ("threat of entry", "contestability")]}
        return eb.check_ledger(record, ready(), self.paper)

    def test_ledger(self):
        self.assertEqual(self.check(self.entry())["status"], "COMPLETE", self.check(self.entry()))
        for message, more in {
            "paragraph named": dict(quote="Nobody wrote this sentence."),
            "earned_by": dict(earned_by="The landlord refused every rival."),
            "does not use the term": dict(rewrite="A rival kept the price at 2.50."),
            "not in the base": dict(term="contestability"),
            "explain the numbers": dict(rewrite="The threat of entry kept the price low."),
            "in relation": dict(relation=""),
            "rewrite is longer": dict(rewrite="The threat of entry kept the price of the only baker at 2.50, and this is a truly important and general fact about markets."),
            "verdict is one": dict(verdict="GOOD"),
        }.items():
            found = self.check(self.entry(**more))["problems"]
            self.assertTrue(any(message in row for row in found), (message, found))
        new = dict(says="A market that a rival can enter and leave at no cost.", earns="Entry without sunk cost.", confused="Competition among many.", link="https://example.org/c")
        named = self.entry(term="contestability", new_term=new, rewrite="Contestability kept the price at 2.50.")
        self.assertEqual(self.check(named)["status"], "COMPLETE")
        self.assertEqual(self.check(self.entry(verdict="KEEP", rewrite="", term="", earned_by=""))["status"], "COMPLETE")

    def test_a_term_that_no_step_needs_stays_out(self):
        record = {**eb.ledger(self.base, self.paper), "reader": "first", "entries": [self.entry()],
                  "concepts": [{"term": "market power", "work": "It names the margin.", "home": "Section 1"}]}
        self.assertTrue(any("not in concepts" in row for row in eb.check_ledger(record, ready(), self.paper)["problems"]))

    def test_compare_shows_a_revision_that_became_heavy(self):
        base = ready()
        new = self.folder / "new.md"
        heavy = "The threat of entry and market power and concept c shape shop {} at 7 a day."
        new.write_text(TEXT + "".join("\n" + heavy.format(i) + "\n" for i in "abcdef"), encoding="utf-8")
        found = eb.compare(base, self.paper, new)
        self.assertEqual(len(found["crowded_sentences"]), 6)
        self.assertIn("the threat of", found["repeated_openings"])
        self.assertIn("threat of entry", found["terms_that_spread"])
        self.assertEqual(found["new_numbers"], ["7"])
        same = eb.compare(base, self.paper, self.paper)
        self.assertFalse(same["crowded_sentences"] or same["repeated_openings"] or same["lost_numbers"] or same["paragraphs"]["new_or_changed"])

    def test_a_changed_manuscript_needs_a_new_ledger(self):
        record = {**eb.ledger(self.base, self.paper), "reader": "first", "entries": [self.entry()]}
        self.paper.write_text(TEXT + "\nMore.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed"):
            eb.check_ledger(record, ready(), self.paper)

    def test_another_field_starts_from_neutral_assignments_and_merges(self):
        out = self.folder / "lakes"
        self.cli("brief", "--field", "Lake ecology", "--object", "how lakes change", "--kind", "field study", "--out", out)
        for name in ("builder-1", "builder-2", "challenger"):
            text = (out / f"{name}.md").read_text(encoding="utf-8")
            self.assertIn("Lake ecology", text)
            self.assertNotIn("econom", text.casefold())
        other = deepcopy(ready())
        other["terms"][0]["says"] = "Another meaning."
        for name, record in (("a.json", ready()), ("b.json", other)):
            (out / name).write_text(json.dumps(record), encoding="utf-8")
        self.assertEqual(json.loads(self.cli("merge", out / "a.json", out / "b.json", "--into", out / "base.json"))["to_decide"], ["threat of entry"])
        self.assertIn("DRAFT", self.cli("check", out / "base.json", code=1))

    def test_presets_are_complete_and_shown(self):
        presets = sorted(eb.FOLDER.glob("*.json"))
        self.assertTrue(presets)
        for path in presets:
            record = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(eb.problems(record), [], path.name)
            self.assertFalse([row for name in ("terms", "moves", "strength", "avoid") for row in record[name] if "also" in row])
            self.assertIn("Earned by", eb.show(record, record["terms"][0]["term"]))


if __name__ == "__main__":
    unittest.main()
