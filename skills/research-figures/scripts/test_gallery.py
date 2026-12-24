"""The figures of the fictional paper have to pass every check that the Skill asks for."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import numpy as np
    import figstyle as fs
    import gallery
except ImportError as missing:
    fs, reason = None, f"needs numpy and matplotlib: {missing}"
else:
    reason = ""


@unittest.skipUnless(fs, reason)
class Gallery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = Path(cls.folder.name)
        cls.data = gallery.invent_data()
        cls.facts = fs.Facts(json.loads(json.dumps(gallery.analyse(cls.data))))

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_the_facts_agree_with_each_other(self):
        f = self.facts
        for when in ("before", "during"):
            table = np.array(f[f"flows.{when}"])
            self.assertAlmostEqual(table.sum(), f[f"sacks.{when}"])
            np.testing.assert_allclose(table.sum(axis=1), f[f"routes.{when}"])
            np.testing.assert_allclose(table.sum(axis=0), f[f"groups.{when}"])
        self.assertAlmostEqual(f["sacks.before"] + sum(f["sacks.change"].values()), f["sacks.during"])
        self.assertTrue(f["model.low"] < f["slopes.price.est"] < f["model.high"])

    def test_captions_open_with_a_sentence_and_have_no_typed_numbers(self):
        for number, (_, caption, alt) in gallery.CAPTIONS.items():
            with self.subTest(figure=number):
                self.assertEqual(self.facts.typed(caption), [])
                self.assertNotIn("{", self.facts.fill(caption))
                self.assertRegex(caption, r"^[A-Z][^.]{20,}\.")
                self.assertGreater(len(alt), 40)

    def test_every_town_has_its_dot(self):
        drawn = []
        with patch.object(fs, "save", lambda fig, *_, **__: drawn.append(fig)):
            gallery.figure3(self.data, self.facts, None)
        dots = [line for line in drawn[0].axes[0].lines if line.get_marker() == "o"]
        self.assertEqual((len(dots), fs.cut_off(drawn[0].axes[0])), (self.facts["towns"], 0))
        fs.plt.close(drawn[0])

    @unittest.skipUnless(fs and fs.PAGE["font"] != "DejaVu Sans", "needs a font with the widths of Arial")
    def test_every_figure_passes_its_own_check(self):
        with redirect_stdout(io.StringIO()):
            gallery.draw(self.out, sheet=True, workers=4)
        for number, (name, *_) in gallery.CAPTIONS.items():
            with self.subTest(figure=number):
                record = json.loads((self.out / f"{name}.json").read_text(encoding="utf-8"))
                self.assertEqual(record["problems"], [])
                self.assertLessEqual(record["width_in"], 6.5)
                self.assertLessEqual(record["height_in"], fs.TALL)
                self.assertEqual(sorted(record["files"]), [f"{name}.{kind}" for kind in ("pdf", "png", "svg")])
        sheet = (255 * fs.plt.imread(self.out / "gallery.png")[..., :3]).round().astype(int).reshape(-1, 3)
        for colour in (gallery.PASS, gallery.MILLS, gallery.BARGES, fs.INK, fs.SHADE):
            wanted = [round(255 * v) for v in fs.mcolors.to_rgb(colour)]
            self.assertGreater((np.abs(sheet - wanted) <= 3).all(axis=1).sum(), 300, f"{colour} is not in the overview")
        self.assertFalse(re.search(r"\{[a-z]", (self.out / "captions.md").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
