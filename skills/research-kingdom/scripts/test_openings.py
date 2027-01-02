"""The library of openings is complete, and its page counts what the library holds."""
import contextlib
import io
import re
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

import openings

PAGE = (openings.LIBRARY.parent / "openings.md").read_text(encoding="utf-8")


class OpeningTests(unittest.TestCase):
    def test_every_entry_can_be_followed(self):
        rows = openings.library()
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        for row in rows:
            self.assertTrue(all(row[key] for key in ("author", "work", "year", "where", "first_sentence", "steps", "avoid")), row["id"])
            self.assertIn(row["kind"], openings.KINDS)
            self.assertRegex(row["link"], r"^https?://")
            self.assertLessEqual(len(row["first_sentence"].split()), 45, row["id"])

    def test_the_page_counts_the_library(self):
        rows = openings.library()
        kinds = Counter(row["kind"] for row in rows)
        self.assertIn(f"the openings of {len(rows)} of their works", PAGE)
        self.assertIn(f"{kinds['dissertation']} dissertations, {kinds['article']} articles, {kinds['book']} books and {kinds['lecture']} prize lectures", PAGE)
        table = re.findall(r"^\| [^|]+ \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", PAGE, re.M)
        self.assertEqual([sum(map(int, column)) for column in zip(*table)], [kinds[key] for key in openings.KINDS])

    def test_the_command_narrows_the_choice(self):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["openings.py", "--kind", "dissertation", "--list"]), contextlib.redirect_stdout(out):
            openings.main()
        self.assertEqual(len(out.getvalue().strip().splitlines()), sum(row["kind"] == "dissertation" for row in openings.library()))


if __name__ == "__main__":
    unittest.main()
