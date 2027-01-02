import json
from collections import Counter
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]/'gallery'
sys.path.insert(0, str(ROOT))
import engine


def fixture(key):
    return json.loads((ROOT/'data'/f'{key}.json').read_text())


class GalleryTests(unittest.TestCase):
    def test_inventory(self):
        rows = engine.CASES
        self.assertEqual(Counter(r['journal'] for r in rows.values()),
                         {j: 5 for j in ('AER','QJE','Econometrica','JPE','ReStud')})
        papers = json.loads((ROOT/'sources.json').read_text())
        readme = (ROOT/'README.md').read_text(encoding='utf-8')
        for key, row in rows.items():
            self.assertIn(papers[row['source']]['url'], readme)
            self.assertTrue(row['figure'] and row['guard'])
            for folder, ext in [('data','json'),('plots','py'),('previews','png')]:
                rel = f'{folder}/{key}.{ext}'
                self.assertTrue((ROOT/rel).is_file())
                self.assertIn(rel, readme)
            with Image.open(ROOT/'previews'/f'{key}.png') as im:
                self.assertGreater(im.width, 1000)
                im.verify()
            self.assertIs(fixture(key)['synthetic'], True)

    def test_all_renders(self):
        with TemporaryDirectory() as tmp:
            for key in engine.CASES:
                with self.subTest(case=key):
                    engine.render(key, fixture(key), Path(tmp), ('png',))
                    with Image.open(Path(tmp)/f'{key}.png') as im:
                        self.assertGreater(im.convert('L').getextrema()[1] -
                                           im.convert('L').getextrema()[0], 100)

    def test_real_data_and_neutral(self):
        d = fixture('event_study')
        d.update(synthetic=False, source='test export')
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                engine.render(d['id'], d, Path(tmp))
            d['panels'][0]['series'][0]['y'][0] += .1
            engine.render(d['id'], d, Path(tmp), ('png',), neutral=True)
            with self.assertRaises(FileExistsError):
                engine.render(d['id'], d, Path(tmp), ('png',))

    def test_invalid_data(self):
        for case, field, value in [('event_study','lo',[100]*14),('rank','fit',[]),
                                    ('forest','y',[2]*6),('aligned','y',[float('nan')]*13)]:
            d = fixture(case)
            d['panels'][0]['series'][0][field] = value
            with self.subTest(case=case), TemporaryDirectory() as tmp, self.assertRaises(ValueError):
                engine.render(case, d, Path(tmp))
        d = fixture('boundary')
        d['panels'][0]['matrix'][0][1] = .3
        with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            engine.render('boundary', d, Path(tmp))
        d = fixture('iv_pair')
        d['panels'][0]['series'] *= 2
        with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            engine.render('iv_pair', d, Path(tmp))
