import hashlib
import os
import subprocess
from pathlib import Path
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guide


class GuideTests(unittest.TestCase):
    def test_compact_entry_and_resolvable_routes(self):
        # Keep the common entry small enough to use without loading specialist manuals.
        root = guide.ROOT
        # Count Windows line endings, so that every checkout gives the same answer.
        entry = guide.entry(root).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.assertLess(len(entry), 8000)
        tasks = guide.routes()
        self.assertEqual(set(tasks), {"thesis", "weave", "monograph", "argument", "claim", "reply", "revision", "writing", "assessment", "readiness",
                         "language", "english", "fields", "journal", "quality", "study", "hosting", "public-reviews",
                         "mechanism", "mind-map", "explore", "figures", "compute", "synthesis", "expression", "discovery", "frontier", "cases", "dispatch"})
        self.assertEqual(tasks["synthesis"][1], ["references/synthesis.md"])
        for form in ("thesis", "monograph"):
            self.assertIn("references/narrative-benchmarks.md", tasks[form][1])
        self.assertEqual(tasks["reply"][1], ["references/reviewer-responses.md", "https://github.com/CPYMSU/research-kingdom/tree/main/skills/reviewer-acceptance"])
        self.assertIn("references/revision-scope.md", tasks["revision"][1])
        for name, (summary, paths) in tasks.items():
            self.assertTrue(paths, name)
            for link in paths:
                if "://" not in link:
                    self.assertTrue((root/link.split("#")[0]).is_file(), link)
        for name in ["orchestration", "question-discovery", "question-atlas", "theory-frontier", "assessment-work", "writing-work", "agent-handoff", "claim-support",
                     "revision-scope", "reviewer-responses", "revision-opinions", "readiness",
                     "public-peer-review", "referee-objections", "mechanism", "mind-map"]:
            path = guide.guide_path(name+".md")
            for ref in re.findall(r"\]\(([^)#]+)", path.read_text(encoding="utf8")):
                if "://" not in ref:
                    self.assertTrue((path.parent/ref).exists(), f"{name}: {ref}")

    def test_a_carried_copy_names_its_entry_page_differently(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"ENTRY.md").write_text("- `claim` Trace [premises](references/claim-support.md).\n", encoding="utf8")
            self.assertEqual(list(guide.routes(root)), ["claim"])
            (root/"SKILL.md").write_text("- `reply` Read [the page](references/reviewer-responses.md).\n", encoding="utf8")
            self.assertEqual(list(guide.routes(root)), ["reply"])

    def test_redirected_legacy_console(self):
        result = subprocess.run([sys.executable, "-B", str(guide.ROOT/"scripts/guide.py"), "route", "reply"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                env={**os.environ, "PYTHONIOENCODING": "cp1252"}, check=True)
        self.assertIn("審稿人", result.stdout.decode("utf8"))

    def test_windows_line_endings(self):
        raw = subprocess.check_output([sys.executable, "-B", str(guide.ROOT/"scripts/guide.py"),
                                       "read", "review-rules.md", "--section", "Work order"])
        self.assertNotIn(b"\r\r\n", raw)

    def test_all_reference_chunks_lossless(self):
        for path in (guide.ROOT/"references").rglob("*.md"):
            text = path.read_bytes().decode("utf-8-sig")
            chunks = list(guide.parts(text.splitlines(keepends=True)))
            self.assertEqual("".join(chunks), text, path.name)
            self.assertTrue(all(len(s.encode()) <= guide.LIMIT for s in chunks))
        text = "請完整保留\n" + "描述🙂" * 3800
        self.assertEqual("".join(guide.parts(text.splitlines(True))), text)

    def test_section_boundary_fences_and_stale_source(self):
        lines = "# Manual\n## Selected\n~~~md\n## Hidden\n~~~\n### A\ntext\n## End\n".splitlines(True)
        self.assertEqual(guide.section(lines, "Selected"), lines[1:-1])
        with self.assertRaises(ValueError):
            guide.section(lines, "Hidden")
        with self.assertRaises(ValueError):
            guide.section(lines + ["## Selected\n"], "selected")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/"references").mkdir()
            path = root/"references/x.md"
            path.write_text("# X\n" + "b" * 8000, encoding="utf8")
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertIn("NEXT", guide.read_part("x.md", "read", root=root))
            self.assertIn("END", guide.read_part("x.md", "read", part=2, sha=sha, root=root))
            path.write_text("changed")
            with self.assertRaises(ValueError):
                guide.read_part("x.md", "read", part=2, sha=sha, root=root)
        with self.assertRaises(ValueError):
            guide.guide_path("../SKILL.md")


if __name__ == "__main__":
    unittest.main()
