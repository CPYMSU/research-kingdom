"""The two views of a text without its cases."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import read_theory as view

TEXT = """# Who waits

Buyers who can wait pass their loss on (Author, 2016). Russia shows it, because Russia bought fewer cars. Nobody had planned this.

In 2015 sales fell by 35.2%. The sellers in Harbin waited as well. Waiting made the next offer worse.
"""


class ViewTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "thesis.md"
        self.path.write_text(TEXT, encoding="utf-8")

    def test_the_line_shows_what_leads(self):
        text = view.line(self.path)
        self.assertIn("## Who waits  [1 of 2 paragraphs open with a figure or a year]", text)
        self.assertIn("- In 2015 sales fell by 35.2%.\n- (end) Waiting made the next offer worse.", text)

    def test_pages_and_contents_are_no_headings(self):
        long = "Buyers who can wait pass their loss on to those who sell them goods that last, and " * 2
        self.path.write_text(f"Who waits 12\n\n# Who waits\n\nxii\n\n47\n\n{long.strip()}\n\nnobody had planned this.\n", encoding="utf-8")
        text = view.line(self.path)
        self.assertEqual(text.count("##"), 1)
        self.assertIn("## Who waits  [0 of 1", text)
        self.assertIn("and nobody had planned this.", text)

    def test_a_heading_may_stand_directly_on_its_text(self):
        self.path.write_text("# Trade\nSellers lose their choice when buyers can wait. In 2015 Russia sold more oil.\n", encoding="utf-8")
        self.assertIn("## Trade  [1 of 2", view.cover(self.path))
        self.path.write_text("# Trade\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "No paragraph"):
            view.line(self.path)

    def test_quotations_notes_and_lists(self):
        note = "(Source: " + "monthly customs records of both countries and their ports, " * 2 + "2019)"
        self.path.write_text(f"# H\n\n他說：「等待的人才會離開。」\n\nThe owner said, “Nobody waits.”\n\n{note}\n\n## B\n\n## C\n\n- Buyers leave.\n\n**Firms wait.** They lose buyers.\n", encoding="utf-8")
        text = view.line(self.path)
        self.assertEqual([row for row in text.splitlines() if row.startswith("##")][1:], ["## B", "## C  [0 of 2 paragraphs open with a figure or a year]"])
        self.assertIn("- 他說：「等待的人才會離開。」", text)
        self.assertIn("- Firms wait.", text)
        self.assertIn("Firms wait. They lose buyers.", view.cover(self.path, standing=True))
        self.path.write_text("The industry adjusts because the US acts. It helps us.\n", encoding="utf-8")
        self.assertIn("The industry adjusts because the ▇ acts. It helps us.", view.cover(self.path, hide=["US"]))

    def test_a_chinese_text_with_one_paragraph_in_each_line(self):
        path = self.path.with_suffix(".txt")
        path.write_text("誰在等待\n班次減少以後，留下的人等得更久。\n誰離開\n離開的人不再回來。\n", encoding="utf-8")
        self.assertEqual(view.line(path).count("\n- ") , 2)

    def test_the_cover_hides_names_and_figures(self):
        text = view.cover(self.path, hide=["cars"])
        self.assertIn("Buyers who can wait pass their loss on. ▇ shows it, because ▇ bought fewer ▇.", text)
        self.assertIn("In ▇ sales fell by ▇", text)
        self.assertNotRegex(text, "Harbin|2015|35|Author|Russia")
        self.assertIn("3 of 6 sentences stand", text)
        alone = view.cover(self.path, standing=True)
        self.assertIn("Waiting made the next offer worse.", alone)
        self.assertNotIn("sales fell", alone)
        self.assertIn("Harbin", view.cover(self.path, keep=["Harbin"]))

    def test_chinese_names_are_given(self):
        self.path.write_text("# 誰在等待\n\n能夠等待的買方把損失轉給賣方。俄羅斯在2015年少買了汽車。\n", encoding="utf-8")
        text = view.cover(self.path, hide=["俄羅斯"])
        self.assertIn("能夠等待的買方把損失轉給賣方。 ▇在▇年少買了汽車。", text)
        self.assertIn("1 of 2 sentences", text)


if __name__ == "__main__":
    unittest.main()
