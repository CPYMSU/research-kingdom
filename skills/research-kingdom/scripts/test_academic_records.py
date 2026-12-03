import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import academic_records as records


class AcademicRecordsTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name) / "work"
        self.index = self.work / records.DIRECTORY / "INDEX.json"
        self.init = records.init(self.work, "SYNTHETIC-WORK", "economics")
        self.data = records.read_index(self.index)
        self.fields = {field["id"]: field for field in self.data["fields"]}

    def save(self):
        self.index.write_text(json.dumps(self.data), encoding="utf-8")

    def pin(self, key, path, status="confirmed"):
        self.fields[key].update(
            status=status,
            active={
                "path": str(path),
                "version": "v001",
                "sha256": records.file_hash(self.work / path),
                "source": "Synthetic project, evidence record 1",
                "approval": "Synthetic author decision 1",
            },
        )

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = records.main(args)
        return code, json.loads(output.getvalue())

    def test_init_creates_all_fields_and_retains_existing_work(self):
        self.assertEqual(len(self.init["created"]), 23)
        title = self.index.parent / "01_TITLE.md"
        title.write_text("# Existing project record\n", encoding="utf-8")
        self.assertEqual(records.init(self.work, "SYNTHETIC-WORK", "changed")["created"], [])
        self.assertEqual(title.read_text(encoding="utf-8"), "# Existing project record\n")
        self.assertEqual(records.read_index(self.index)["profile"], "economics")
        with self.assertRaisesRegex(ValueError, "different work ID"):
            records.init(self.work, "OTHER")

    def test_unknown_and_candidate_are_auditable_and_na_explains_scope(self):
        self.fields["RESEARCH_AIM"]["status"] = "candidate"
        self.fields["DEFENCE_PROVISIONS"]["status"] = "not_applicable"
        self.save()
        code, result = self.cli("check", str(self.work))
        self.assertEqual(code, 1)
        self.assertEqual(result["field_statuses"]["RESEARCH_AIM"], "candidate")
        self.assertIn("DEFENCE_PROVISIONS: record the reason this field is not applicable",
                      result["issues"])
        self.fields["DEFENCE_PROVISIONS"]["reason"] = "Journal paper without a formal defence"
        self.save()
        code, result = self.cli("check", str(self.work))
        self.assertEqual(code, 0)
        self.assertEqual(result["field_statuses"]["RESEARCH_OBJECT"], "unverified")
        self.assertEqual(records.read_index(self.index), self.data)

    def test_cp_pin_checks_author_reference_and_standalone_file(self):
        self.pin("CORE_PROPOSITION", Path(records.DIRECTORY) / "11_CORE_PROPOSITION.md",
                 status="verified")
        self.save()
        _, _, checked = records.inspect(self.work)
        self.assertTrue(any("author-confirmed" in issue for issue in checked["issues"]))
        self.assertTrue(any("standalone" in issue for issue in checked["issues"]))
        self.assertTrue(any("template" in issue for issue in checked["issues"]))
        (self.work / "CORE_PROPOSITION.v001.md").write_text("Approved text.", encoding="utf-8")
        (self.work / "CORE_PROPOSITION.v002.md").write_text("A candidate.", encoding="utf-8")
        self.pin("CORE_PROPOSITION", "CORE_PROPOSITION.v001.md")
        self.fields["CORE_PROPOSITION"]["active"].pop("approval")
        self.save()
        self.assertTrue(any("approval" in issue for issue in records.inspect(self.work)[2]["issues"]))
        self.fields["CORE_PROPOSITION"]["active"]["approval"] = "Synthetic author choice, item 1"
        self.save()
        self.assertTrue(records.inspect(self.work)[2]["valid"])
        self.assertEqual(records.read_index(self.index), self.data)

    def test_material_changes_reach_only_dependent_fields_and_locators(self):
        (self.work / "aim-v001.md").write_text("Approved aim.", encoding="utf-8")
        self.pin("RESEARCH_AIM", "aim-v001.md")
        for kind in ("dissertation", "autoreferat", "presentation", "manuscript"):
            path = f"{kind}.md"
            (self.work / path).write_text("Synthetic evidence-bearing artifact.", encoding="utf-8")
            self.data["deliverables"].append({
                "kind": kind,
                "path": path,
                "version": "v007",
                "sha256": records.file_hash(self.work / path),
                "fields": {"RESEARCH_AIM": ["Intro, paragraph 2"], "LITERATURE_GAP": ["Page 8"]},
            })
        self.fields["DEFENCE_PROVISIONS"].update(status="not_applicable", reason="No formal defence")
        self.fields["RESEARCH_PROBLEM"]["depends_on"].append("RESEARCH_AIM")
        self.save()
        (self.work / "aim-v001.md").write_text("Unapproved changed wording.", encoding="utf-8")
        (self.work / "presentation.md").write_text("Changed slide deck.", encoding="utf-8")
        code, result = self.cli("impact", str(self.work))
        self.assertEqual(code, 0)
        self.assertEqual(result["changed_fields"], ["RESEARCH_AIM"])
        self.assertEqual(result["stale_deliverables"], ["presentation.md"])
        self.assertIn("RESEARCH_SUBJECT", result["possibly_affected_fields"])
        self.assertIn("CONCLUSION", result["possibly_affected_fields"])
        self.assertNotIn("LITERATURE_GAP", result["possibly_affected_fields"])
        self.assertNotIn("DEFENCE_PROVISIONS", result["possibly_affected_fields"])
        self.assertEqual(
            [(item["kind"], item["version"], item["fields"])
             for item in result["affected_deliverables"]],
            [(kind, "v007", {"RESEARCH_AIM": ["Intro, paragraph 2"]})
             for kind in ("dissertation", "autoreferat", "presentation", "manuscript")],
        )
        self.assertEqual(records.read_index(self.index), self.data)

    def test_active_file_can_be_referenced_from_an_authorized_root(self):
        external = self.work.parent / "authorized-sources"
        external.mkdir()
        path = external / "published-title.md"
        path.write_text("Registered title.", encoding="utf-8")
        self.pin("TITLE", path, status="verified")
        self.save()
        with self.assertRaisesRegex(ValueError, "outside the selected work"):
            records.inspect(self.work)
        self.assertTrue(records.inspect(self.work, [external])[2]["valid"])
        path.unlink()
        self.assertEqual(records.inspect(self.work, [external])[2]["stale_fields"], ["TITLE"])


if __name__ == "__main__":
    unittest.main()
