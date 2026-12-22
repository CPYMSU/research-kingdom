import tempfile
import unittest
from pathlib import Path
from author_review import plan, check


class Coverage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.a, self.b = (Path(temp.name) / name for name in ('source', 'final'))

    def pair(self, a, b):
        self.a.write_text(a, encoding='utf-8')
        self.b.write_text(b, encoding='utf-8')
        return plan(self.a, self.b)

    def reviewed(self):
        report = plan(self.a, self.b)
        for row in report['items'].values():
            row.update(decision=row['allowed'][0], basis='Table 2, unchanged sample scope')
        return report

    def test_inherited(self):
        s = 'Here is the revised paragraph.\n審稿人認為不能證明。\n缺乏數據。\nНельзя исключить эффект.'
        p = self.pair(s, s)
        self.assertEqual(set(p['items']) - {'whole argument and rendered copy'},
                         {'dialogue F1','review F2','inference F2','access F3','inference F4'})
        with self.assertRaises(ValueError):
            check(p, p)

    def test_silent_loss(self):
        p = self.pair('Result\nIdle capacity permits expansion.\nEnd', 'Result\nEnd')
        self.assertIn('delete S2+1 F2+0', p['items'])
        r = self.reviewed()
        del r['items']['delete S2+1 F2+0']
        with self.assertRaises(ValueError):
            check(p, r)

    def test_strength_change(self):
        p = self.pair('X may raise Y.', 'X raises Y.')
        self.assertIn('replace S1+1 F1+1', p['items'])
        r = self.reviewed()
        r['items']['replace S1+1 F1+1'].update(allowed=['skip'], decision='skip')
        with self.assertRaises(ValueError):
            check(p, r)

    def test_necessary_limit(self):
        s = 'We cannot rule out a 5% loss because the interval spans −7% to 2%.'
        p = self.pair(s, s)
        r = self.reviewed()
        r['items']['inference F1'].update(decision='necessary', basis='CI includes −5%')
        check(p, r)
        r['items']['inference F1']['basis'] = ' '
        with self.assertRaises(ValueError):
            check(p, r)

    def test_new_version(self):
        p = self.pair('X', 'X\nWe thank the reviewer.')
        self.assertIn('insert S2+0 F2+1', p['items'])
        r = self.reviewed()
        with self.assertRaises(ValueError):
            check(self.pair('X', 'X\nWe thank the reviewer again.'), r)
        with self.assertRaises(ValueError):
            check(self.pair('Y', 'X\nWe thank the reviewer.'), r)

    def test_empty(self):
        with self.assertRaises(ValueError):
            self.pair('X', ' ')

    def test_no_cue_still_needs_a_real_basis(self):
        p = self.pair('The reservoir fills.', 'The reservoir fills.')
        r = self.reviewed()
        for text in ('—', '原樣', 'checked in context.', 'Verified!'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                r['items']['whole argument and rendered copy']['basis'] = text
                check(p, r)


if __name__ == '__main__':
    unittest.main()
