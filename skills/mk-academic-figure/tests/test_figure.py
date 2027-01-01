import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import figure as f


class Review(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.csv = ROOT/"examples/estimates.csv"
        self.spec = self.csv.with_suffix(".json")
        self.c = f.read(self.spec)
        self.run = self.dir/"run"

    def test_bad_source(self):
        for field, value in (("source_sha256", "bad"), ("sample", "other"),
                             ("unit", "pp"), ("n", 42), ("direction", "lower"),
                             ("interval", "includes"), ("level", "causal")):
            spec = self.dir/field
            f.write(spec, dict(self.c, **{field: value}))
            with self.subTest(field=field), self.assertRaises(ValueError):
                f.build(self.csv, spec, self.run)

    def test_interval(self):
        for token in ("nan", "8"):
            p = self.dir/token
            p.write_text(self.csv.read_text().replace("4,1,7", "4,"+token+",7"))
            with self.assertRaises(ValueError):
                f.estimates(p, dict(self.c, source_sha256=f.sha(p)))

    def test_packets(self):
        f.build(self.csv, self.spec, self.run)
        lock = f.sha(self.run/"lock.json")
        p = self.dir/"clean"
        f.packet(self.run, lock, p)
        names = ["view.png", "definitions.txt"]
        self.assertEqual(set(x.name for x in p.iterdir()), set(names))
        self.assertNotIn(self.c["claim"], (p/names[1]).read_text())
        row = dict(finding="test", evidence="point", population="plants",
                   contrast="baseline", limits="fixture", rival="composition",
                   isolated=True, leakage=False, binding=[f.sha(p/n) for n in names],
                   focal="Output", level="description", interval="excludes", direction="higher")
        a = self.dir/"a"
        f.write(a, dict(row, session="a"))
        for i, change in enumerate(({}, {"leakage": True}, {"isolated": False},
                                    {"direction": "lower"}, {"level": "causal"},
                                    {"interval": "includes"}, {"focal": "Employment"},
                                    {"binding": []}, {"session": "a"})):
            b = self.dir/str(i)
            f.write(b, {**row, "session": "b", **change})
            out = b.with_suffix(".json")
            if i >= 7:
                with self.assertRaises(ValueError):
                    f.compare(self.run, lock, [a, b], out)
            else:
                self.assertEqual(f.compare(self.run, lock, [a, b], out), bool(change))
                self.assertNotEqual(f.read(out)["status"], "approved")
        with self.assertRaises(ValueError):
            f.compare(self.run, lock, [a], self.dir/"single")
        (self.run/"contract.json").write_text("{}")
        with self.assertRaises(ValueError):
            f.verify(self.run, lock)

    def test_compute(self):
        path = self.dir/"states.csv"
        path.write_text("exporter,importer,hs6,year,direction\nA,B,010101,2020,1\n")
        m = dict(status="ok", required_missing=[], eligible=1, rows=1, excluded={},
                 counts={"-1": 0, "0": 0, "1": 1}, states_sha256=f.sha(path))
        f.write(self.dir/"manifest.json", m)
        self.assertEqual(f.compute(self.dir)[1][-1][1], 1)
        path.write_text("")
        with self.assertRaises(ValueError):
            f.compute(self.dir)

    def test_external(self):
        from PIL import Image
        png = self.dir/"preview.png"
        Image.new("RGBA", (20, 20), (255, 0, 0, 0)).save(png)
        spec = self.dir/"custom.json"
        f.write(spec, dict(self.c, source_sha256=f.sha(png),
                           evidence_sha256=f.sha(self.csv), editable_sha256=f.sha(self.spec)))
        with self.assertRaises(ValueError):
            f.build(png, spec, self.run, external=True, evidence=png, editable=self.spec)
        f.build(png, spec, self.run, external=True, evidence=self.csv, editable=self.spec)
        with Image.open(self.run/"figure.png") as im:
            self.assertEqual(im.getpixel((0, 0)), (255, 255, 255))
