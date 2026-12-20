import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import local_model as lm
import offline
from semantic import key

ROOT=Path(__file__).resolve().parents[1]


class LocalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph=lm.read_graph(ROOT/'knowledge')
        cls.rows=cls.graph['rows']
        cls.case=offline.load(ROOT/'examples/local.json')

    def test_replay(self):
        with patch('semantic.ask',side_effect=AssertionError('network access')):
            m=lm.fit(self.rows)
            first=offline.discover(m,self.case)
            second=offline.discover(lm.fit(self.rows),self.case)
        self.assertEqual(key(first),key(second))
        self.assertGreater(offline.validate(first),0)
        self.assertTrue(any(n['level']>=2 for n in first['variables'].values()))
        self.assertTrue(any('review' in r and r['review']['verdict']=='uncertain' for r in first['corpus']))
        self.assertNotEqual(key(m),key(lm.fit(self.rows,107)))

    def test_block_split(self):
        for kind,value in [('domain','shop'),('variable','shop_cost'),('group','mill_labor'),('family','labor')]:
            train,test=lm.partition(self.rows,kind,value)
            self.assertFalse({r['group'] for r in train} & {r['group'] for r in test})
        model=lm.fit(train)
        self.assertNotIn('hourly_pay',model['outputs'])
        self.assertGreater(lm.score(model,test)['unknown'],0)

    def test_no_auto_confirmation(self):
        check=lm.reviewer(lm.fit(self.rows),{'v1':'staff','v2':'receipts'})
        item=dict(formula=['v1','/','v2'],inputs={'v1':dict(unit={'person':1}),
                   'v2':dict(unit={'USD':1})},unit={'person':1,'USD':-1})
        self.assertEqual(check(item,'local',None)['verdict'],'uncertain')

    def test_units_and_conflict(self):
        with TemporaryDirectory() as tmp:
            d=Path(tmp)/'k'
            shutil.copytree(ROOT/'knowledge',d)
            p=d/'negative_samples.csv'
            p.write_text(p.read_text()+(d/'relations.csv').read_text().splitlines()[1]+'\n')
            with self.assertRaises(ValueError):
                lm.read_graph(d)
            shutil.copy(ROOT/'knowledge/negative_samples.csv',d)
            p=d/'variables.csv'
            p.write_text(p.read_text().replace('surplus,USD','surplus,hour'))
            with self.assertRaises(ValueError):
                lm.read_graph(d)
