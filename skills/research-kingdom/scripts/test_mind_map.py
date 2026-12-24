import copy
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mind_map as mm

EXAMPLE = Path(mm.__file__).resolve().parents[1] / "assets" / "mind-map" / "orchard.json"


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.tags, self.words = [], [], set(), []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)
            if key == "href":
                self.links.append(value)

    def handle_data(self, data):
        self.words.append(data)


class MapTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.spec = self.data["mind_map"]
        self.root, self.meter, self.use, self.land, self.demand = self.data["claims"]

    def test_offline_anchors_visible_titles_and_editable_parity(self):
        snap = copy.deepcopy(self.data)
        view = mm.prepare(self.data)
        self.assertEqual(self.data, snap)
        page = Page(mm.render_html(view))
        self.assertFalse(page.tags & {"script", "img", "link", "iframe", "form"})
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertIn("#overview", page.links)
        self.assertTrue(all(a.startswith("#") and a[1:] in page.ids for a in page.links))
        tree = ET.fromstring(mm.render_mm(view))
        self.assertEqual(tree.tag, "map")
        xml_labels = [node.get("TEXT") for node in tree.iter("node")]
        ids = {node.get("ID") for node in tree.iter("node") if node.get("ID")}
        self.assertEqual(ids, {"ID_" + num for num in view["order"].values()})
        links = [n.get("LINK") for n in tree.iter("node") if n.get("LINK")]
        self.assertEqual(links, ["#ID_03"])
        self.assertIn(self.spec["lead"], page.words)
        self.assertIn(self.spec["lead"], xml_labels)
        for item in self.data["claims"]:
            num = view["order"][item["id"]]
            self.assertIn("n" + num, page.ids)
            if item is not self.root:
                folded = tree.find(f'.//node[@ID="ID_{num}"]')
                self.assertIn(item["question"], folded.get("TEXT"))
            for part in ("text", "reason", "assumption", "challenge"):
                if part in item:
                    self.assertIn(item[part], page.words)
                    self.assertIn(item[part], " ".join(xml_labels))
            for v in item.get("mechanism", {}).values():
                self.assertIn(v, page.words)
                self.assertIn(v, xml_labels)

    def test_require_complete_explanation(self):
        for part in mm.PARTS:
            data = copy.deepcopy(self.data)
            del data["claims"][2]["mechanism"][part]
            with self.assertRaisesRegex(ValueError, "comparison, change and response"):
                mm.prepare(data)
        del self.land["mechanism"]
        with self.assertRaisesRegex(ValueError, "mechanism needs"):
            mm.prepare(self.data)

    def test_missing_root_question_unknown_kind_and_invalid_locale(self):
        for name, value in [("question", " "), ("kind", "causal proof")]:
            original = self.root[name]
            self.root[name] = value
            with self.assertRaises(ValueError):
                mm.prepare(self.data)
            self.root[name] = original
        self.spec["language"] = "invented"
        with self.assertRaisesRegex(ValueError, "language"):
            mm.prepare(self.data)

    def test_no_lost_repeated_or_unidentified_branches(self):
        self.spec["branches"][0].pop("bridge")
        for ids in ([], ["meter"], ["meter", "use", "decision"], ["use", "meter", "use"],
                    ["new", "meter"], ["land", "use", "meter"]):
            self.spec["branches"][0]["claims"] = ids
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                mm.prepare(self.data)

    def test_bridges_never_supply_evidence_or_change_status(self):
        initial = mm.prepare(self.data)
        self.spec["branches"][1]["bridge"] = {"to": "decision", "reason": "Revisit the saving."}
        self.spec["branches"].reverse()
        updated = mm.prepare(self.data)
        self.assertEqual(initial["root"], updated["root"])
        page = Page(mm.render_html(updated))
        self.assertIn("#n00", page.links)
        self.assertIn("Revisit the saving.", page.words)
        self.assertNotIn("→ 00", "".join(page.words))
        for target in ("absent", "land"):
            self.spec["branches"][0]["bridge"]["to"] = target
            with self.assertRaisesRegex(ValueError, "bridge"):
                mm.prepare(self.data)

    def test_inherited_conditions_conflicts_and_alternatives(self):
        self.root.update(status="supported")
        self.root.pop("assumption")
        self.assertEqual(mm.prepare(self.data)["root"]["status"], "conditional")
        self.meter["status"] = "contradicted"
        view = mm.prepare(self.data)
        self.assertEqual(view["root"]["status"], "unresolved")
        page = Page(mm.render_html(view))
        self.assertIn("Contradicted", page.words)
        self.assertIn("Open question", page.words)
        self.root["requires"].append(["use", "meter"])
        self.assertEqual(mm.dependencies(mm.prepare(self.data)["root"], view, str),
                         "04 or (02 and 01)")
        self.meter.update(status="supported", requires=[["decision"]], challenge="Rival account")
        with self.assertRaisesRegex(ValueError, "Circular"):
            mm.prepare(self.data)

    def test_plain_text_only_in_all_languages(self):
        self.root["question"] = '<html><img src="https://example.invalid"/> & Ω'
        self.use["text"] = '</span><script>code()</script> "試驗"'
        self.spec["branches"][0]["bridge"]["reason"] = '<a href="outside">bad</a>'
        for lang in mm.LANGS:
            self.spec["language"] = lang
            view = mm.prepare(self.data)
            html = mm.render_html(view)
            self.assertIn(f'lang="{lang}"', html)
            self.assertIn("default-src 'none'", html)
            parsed = Page(html)
            self.assertFalse(parsed.tags & {"script", "img"})
            self.assertNotIn("outside", parsed.links)
            self.assertIn(self.use["text"], parsed.words)
            self.assertIn(view["labels"]["reply"], parsed.words)
            tree = ET.fromstring(mm.render_mm(view))
            self.assertFalse(any(node.get("TEXT").lower().startswith("<html") for node in tree.iter("node")))
            self.assertIn(self.use["text"], [node.get("TEXT") for node in tree.iter("node")])
        self.land["reason"] = "before\x00after"
        with self.assertRaisesRegex(ValueError, "control"):
            mm.prepare(self.data)

    def test_cli_new_files_only_bom_and_unicode(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            source = folder / "sources.json"
            source.write_text(json.dumps(self.data), encoding="utf-8-sig")
            html, editable = folder / "地圖.html", folder / "Карта.mm"
            cmd = [sys.executable, "-B", mm.__file__, source, html, "--mm", editable]
            env = {**os.environ, "PYTHONIOENCODING": "ascii"}
            first = subprocess.run(cmd, env=env, capture_output=True, check=True)
            self.assertIn("地圖", first.stdout.decode("utf-8"))
            self.assertEqual(html.read_text(encoding="utf-8"), mm.render_html(mm.load_map(source)))
            self.assertEqual(editable.read_bytes(), mm.render_mm(mm.load_map(source)))
            cmd[4] = folder / "another.html"
            second = subprocess.run(cmd, env=env, capture_output=True)
            self.assertEqual(second.returncode, 2)
            self.assertFalse(cmd[4].exists())
            self.assertIn(b"new path", second.stderr)
            source.write_text('{"root": 1, "root": 2}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate JSON"):
                mm.load_map(source)


if __name__ == "__main__":
    unittest.main()
