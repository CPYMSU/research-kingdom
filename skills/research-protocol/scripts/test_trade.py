import csv
import json
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase,mock
import blind_study as bs
import project
import trade_panel as tp


class TradePanel(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.codes=self.base/'codes'
        self.codes.write_text('001\n002\n003\n')
        self.raw=self.base/'raw.csv'
        self.raw.write_text('t,i,j,k,v,q\n2001,1,2,10101,10,2\n2001,1,3,10101,7,NA\n2001,3,2,10101,4,1\n2001,0,1,10101,999,1\n')

    def test_global(self):
        out=self.base/'db'
        meta=tp.panel([self.raw],out,'baci','2001','H0',self.codes)
        self.assertEqual(meta['counts']['outside_coverage'],1)
        db=sqlite3.connect(out/'edges.sqlite')
        self.addCleanup(db.close)
        self.assertEqual(db.execute("SELECT k,v,q,ov,dv,oc,dc FROM network WHERE i='001' AND j='002'").fetchone(),
                         ('010101',10000,2000,17000,14000,2,2))
        self.assertIsNone(db.execute("SELECT q FROM edge WHERE j='003'").fetchone()[0])

    def test_duplicates(self):
        out=self.base/'dup'
        with self.assertRaises(sqlite3.IntegrityError):
            tp.panel([self.raw,self.raw],out,'baci','2001','H0',self.codes)
        self.assertFalse((out/'audit.json').exists())

    def test_directions(self):
        r=dict(period='202301',classificationCode='H6',aggrLevel='6',flowCode='M',reporterCode='2',
               partnerCode='1',motCode='0',partner2Code='0',customsCode='C00',cmdCode='010101',
               primaryValue='350',netWgt='2')
        stats=tp.Counter()
        def take(source):
            return tp.convert(r,source,'202301','H6',{'001','002'},stats)
        self.assertEqual(take('M')[:5],('001','002','010101',350,2))
        self.assertIsNone(take('X'))
        r['flowCode']='X'
        self.assertEqual(take('X')[:2],('002','001'))
        r['partner2Code']='3'
        self.assertIsNone(take('X'))
        r['classificationCode']='H4'
        with self.assertRaises(ValueError):
            take('X')

    def test_trade_blind_replay(self):
        root=self.base/'project'
        project.start(root,'trade-map')
        for name in ('PROTOCOL','KEY','ENDPOINTS','SPLITS','SOURCES'):
            (root/(name+'.md')).write_text('PRIVATE_SENTINEL')
        project.inspect(root,True)
        bs.prepare(root)
        with mock.patch('semantic.ask',side_effect=AssertionError('network')):
            for arm in bs.STAGES:
                bs.local_run(root,arm)
                folder=root/'blind'/arm
                m=bs.read(folder/'map.json')
                self.assertTrue(m['states'])
                self.assertEqual(m['config']['identities'],[])
                exposed=json.dumps([m['config'],m['roles'],m['corpus'],bs.read(folder/'weights.json')]).lower()
                for word in ('private_sentinel','china','russia','baci','comtrade','dependence','asymmetr'):
                    self.assertNotIn(word,exposed)
        for name in ('ADJUDICATION','SELECTION'):
            (root/(name+'.md')).write_text('test')
        bs.freeze(root,'candidates')
        with self.assertRaises(ValueError):
            bs.freeze(root,'external')
        for name in ('PRIMARY_RESULTS','TRANSFER'):
            (root/(name+'.md')).write_text('test')
        bs.freeze(root,'external')

class EventTests(TestCase):
    def test_adjustment(self):
        from trade_events import events
        def series(swap):
            for year,f,m,x in [(1,100,100,200),(2,100,100,200),(3,100,100,200),
                               (4,70,115,185),(5,85,160,200)]:
                yield dict(year=year,flow=f,other_in=x if swap else m,
                           other_out=m if swap else x,complete='1')
        a=list(events(series(False)))
        b=list(events(series(True)))
        self.assertEqual(a[0][-4:],[.5,-.5,1,0])
        self.assertEqual(a[1][-4:],[2,0,2,.5])
        self.assertEqual(a[1][-2],-b[1][-2])
        self.assertEqual(a[2][-5:],[0,'','','',''])
        broken=list(series(False))
        broken[2]['complete']='0'
        self.assertEqual(list(events(broken)),[])
