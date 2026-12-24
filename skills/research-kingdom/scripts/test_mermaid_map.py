"""Regression tests for atomic diagrams, role-aware links and the portable offline reader."""
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mermaid_map as mm
import mermaid_render as mr
import mind_map

EXAMPLE = mr.ASSETS / "orchard.json"
PLAN = mr.ASSETS / "orchard-mermaid.json"


class MermaidTests(unittest.TestCase):
    def setUp(self):
        self.view = mind_map.load_map(EXAMPLE)
        self.plan = mm.read_plan(PLAN)

    def draw(self):
        return mm.build(self.view, self.plan)

    def test_one_term_or_sentence_in_each_language(self):
        for s in ("Economic rent", "Стоимость замены", "替代成本", "替代选择", "L’eau"):
            self.assertEqual(mm.label(s, term=True), s)
        for s in ("Returns fall by 3.75%.", "Цена снизилась на 3,5%.",
                  "條件改變後，租金降至 1.25 元。", "投入会增加吗？"):
            self.assertEqual(mm.label(s), s)
            with self.assertRaises(ValueError):
                mm.label(s, term=True)

    def test_paragraphs_bullets_markup_and_truncated_phrases_are_rejected(self):
        for text in ("Choice. Outcome.", "Вода? Нет.", "結論。反例。", "先後\\n次序",
                     "條件\n推論", "原因\u2028反應", "Condition: response",
                     "a • b.", "one; two.", "費用；時間。", "- Revenue rises.", "1) Costs rise.",
                     "• Area", "A<br>B", "x\" ] --> z", "%%{init}", "[test]", "a，b", "",
                     "The observer checked the measurements when the field"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                mm.label(text)
        with self.assertRaises(ValueError):
            mm.label("A --> B", term=True)

    def test_complete_ordered_set_preserves_originals_and_thresholds(self):
        before = copy.deepcopy((self.view, self.plan))
        pages = self.draw()
        self.assertEqual(before, (self.view, self.plan))
        self.assertEqual(len(pages), 6)
        self.assertTrue(pages[0]["code"].startswith("mindmap\n"))
        self.assertEqual(pages[0]["targets"], dict(rk0=5, g1=1, g2=3, q1=1, q2=2, q3=3, q4=4))
        self.assertEqual(pages[-1]["status"], "conditional")
        self.assertEqual(pages[1]["status"], "supported")
        self.assertIn("less than 25%", pages[4]["code"])
        self.assertIn("more than 25%", pages[4]["code"])
        self.assertIn("Total withdrawals stay the same.", pages[4]["code"])
        for page in pages[1:]:
            self.assertTrue(page["code"].startswith("flowchart "))
            nodes = dict(re.findall(r'^  (p\d+)\["(.+)"\]$', page["code"], re.M))
            self.assertEqual(nodes, page["labels"])

    def test_missing_extra_or_repeated_plan_entries(self):
        for change in ("omit", "invent", "branch"):
            self.plan = mm.read_plan(PLAN)
            if change == "omit":
                del self.plan["pages"]["meter"]
            elif change == "invent":
                self.plan["pages"]["unknown"] = {}
            else:
                self.plan["branches"].pop()
            with self.assertRaises(ValueError):
                self.draw()
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "map.json"
            plan.write_text('{"nodes":{"a":[],"a":[]}}', encoding="utf-8-sig")
            with self.assertRaisesRegex(ValueError, "Repeated key"):
                mm.read_plan(plan)

    def test_evidence_is_never_a_causal_step(self):
        page = self.plan["pages"]["meter"]
        for edge in (["pump", "then", "read"], ["read", "then", "pump"]):
            page["links"][1] = edge
            with self.assertRaisesRegex(ValueError, "observations"):
                self.draw()

    def test_graph_errors_are_localised(self):
        for edge in (["no", "then", "time"], ["flow", "note", "flow"], ["flow", "bad", "time"],
                     ["water", "then", "time"], ["water", "note"], [[], "then", "flow"]):
            self.plan = mm.read_plan(PLAN)
            self.plan["pages"]["use"]["links"].append(edge)
            with self.assertRaisesRegex(ValueError, "use:"):
                self.draw()
        self.plan = mm.read_plan(PLAN)
        self.plan["pages"]["use"]["links"].pop()
        with self.assertRaisesRegex(ValueError, "unconnected nodes"):
            self.draw()

    def test_conditions_and_adverse_findings_cannot_disappear(self):
        for node in self.plan["pages"]["land"]["nodes"].values():
            if node[0] == "condition":
                node[0] = "step"
        with self.assertRaisesRegex(ValueError, "condition"):
            self.draw()
        self.plan = mm.read_plan(PLAN)
        data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        data["claims"][1]["status"] = "contradicted"
        self.view = mind_map.prepare(data)
        self.assertEqual(self.draw()[-1]["status"], "unresolved")
        self.plan["pages"]["meter"]["nodes"]["all"][0] = "step"
        with self.assertRaisesRegex(ValueError, "counter|conflicts"):
            self.draw()

    def test_internal_keys_cannot_become_mermaid_code(self):
        page = self.plan["pages"]["meter"]
        key = "private\nclick x href"
        page["nodes"][key] = page["nodes"].pop("crop")
        page["links"][0][0] = key
        self.assertNotIn("click", self.draw()[1]["code"])
        self.plan["branches"][0] = "Plant):::a"
        with self.assertRaises(ValueError):
            self.draw()

    def test_standalone_markdown_and_reader(self):
        self.view["source"] = "<b>File</b> [x](y)\n\x60\x60\x60"
        sheets = self.draw()
        md = mm.markdown(self.view, sheets)
        self.assertEqual(md.count("\x60\x60\x60mermaid"), len(sheets))
        self.assertNotIn("[x](y)", md)
        self.assertIn("&lt;b&gt;", md)
        fixtures = ["<svg>" + "".join(f'<g data-key="{k}"><text/></g>' for k in s["labels"]) +
                    "</svg>" for s in sheets]
        html = mr.reader(self.view, sheets, fixtures, mm.COLOURS)
        self.assertEqual(html.count('type="checkbox"'), len(sheets))
        self.assertNotIn("<script", html)
        self.assertNotIn("<b>File", html)
        self.assertIn("Trial ledger", html)
        self.assertIn('href="#sheet5"', html)
        data = re.findall(r'href="data:text/plain;charset=utf-8,([^"]+)"', html)
        self.assertEqual([unquote(v) for v in data], [s["code"] for s in sheets])
        with self.assertRaisesRegex(ValueError, "Missing overview link"):
            mr.linked("<svg/>", sheets[0]["targets"])

    def test_command_does_not_overwrite_or_require_browser(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            target = parent / "果園"
            cmd = [sys.executable, "-B", "-S", mm.__file__, EXAMPLE, PLAN, target]
            subprocess.run(cmd, capture_output=True, check=True)
            before = {p.name: p.read_bytes() for p in target.iterdir()}
            self.assertEqual(len(before), 7)
            self.assertIn("map.md", before)
            self.assertTrue(before["00.mmd"].startswith(b"mindmap"))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(before, {p.name: p.read_bytes() for p in target.iterdir()})
            trial = parent / "missing-renderer"
            failed = subprocess.run([*cmd[:-1], trial, "--bundle", parent / "missing.js"],
                                    capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(before, {p.name: p.read_bytes() for p in trial.iterdir()})

    @unittest.skipUnless(os.environ.get("RK_MERMAID_BUNDLE"), "Optional local Mermaid browser smoke test")
    def test_offline_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            sheets = self.draw()
            mr.render(self.view, sheets, folder, Path(os.environ["RK_MERMAID_BUNDLE"]),
                      mm.COLOURS, os.environ.get("RK_MERMAID_CHANNEL"))
            self.assertTrue((folder / "map.pdf").read_bytes().startswith(b"%PDF-"))
            self.assertEqual(len(list(folder.glob("*.svg"))), len(sheets))
            html = (folder / "map.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('<section id="sheet'), len(sheets))
            self.assertNotIn("<script", html)


if __name__ == "__main__":
    unittest.main()
