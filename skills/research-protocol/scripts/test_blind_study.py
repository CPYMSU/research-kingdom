import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import blind_study as bs
import project


class BlindTests(TestCase):
    def setUp(self):
        t = TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name).resolve() / 'study'
        project.start(self.root, 'logic-map')
        self.assertIn('NBER-CES', (self.root/'PROTOCOL.md').read_text(encoding='utf8'))
        for name in ('KEY.md','ENDPOINTS.md','SOURCES.md','SPLITS.md','PROTOCOL.md'):
            (self.root/name).write_text('SECRET_CANARY',encoding='utf8')
        design = bs.read(self.root/'DESIGN.json')
        for spec in design.values():
            spec.update(fields=['ship','price','time'],budget=12)
        (self.root/'DESIGN.json').write_text(json.dumps(design),encoding='utf8')
        project.inspect(self.root,True)
        bs.prepare(self.root)

    def test_injection(self):
        d = bs.read(self.root/'DESIGN.json')['A']
        for patch in [dict(context='SECRET_CANARY'),dict(fields=['time','SECRET_CANARY']),
                      dict(identities=[['secret']]),dict(seed='leak')]:
            with self.assertRaises(ValueError):
                bs.packet({**d,**patch})

    def test_offline(self):
        with mock.patch('semantic.ask') as ask:
            bs.run(self.root,'A')
            ask.assert_not_called()
        q = bs.read(self.root/'blind/A/pending.json')
        self.assertTrue(q)
        self.assertNotIn('SECRET_CANARY',json.dumps(q))
        with self.assertRaises(FileNotFoundError):
            bs.freeze(self.root,'candidates')

    def test_tamper(self):
        (self.root/'blind/A/packet.json').write_text('{}')
        with self.assertRaises(ValueError):
            bs.verify(self.root)

    def test_change_key(self):
        (self.root/'KEY.md').write_text('changed')
        with self.assertRaises(ValueError):
            bs.verify(self.root)

    @mock.patch.dict(os.environ,LOGIC_API_URL='https://example.org/chat',LOGIC_MODEL='test')
    def test_phases(self):
        def fake(payload,url,model):
            body = json.dumps(payload)
            for text in ('SECRET_CANARY','NBER','BLS','SPLITS','ENDPOINTS','KEY.md'):
                self.assertNotIn(text,body)
            self.assertEqual(set(payload),{'formula','inputs','context','unit'})
            return dict(verdict='uncertain',name='mock',definition='mock',basis='mock',
                        conditions='mock',counterexample='mock')
        with self.assertRaises(ValueError):
            bs.run(self.root,'A',True)
        with self.assertRaises(FileNotFoundError):
            bs.freeze(self.root,'candidates')
        with mock.patch('semantic.ask',side_effect=AssertionError('network')):
            for k in ('A','B'):
                bs.local_run(self.root,k)
        with self.assertRaises(ValueError):
            bs.freeze(self.root,'candidates')
        for name in ('ADJUDICATION','SELECTION','N_RESULTS','TRANSFER'):
            (self.root/(name+'.md')).write_text('test manifest')
        with self.assertRaises(ValueError):
            bs.freeze(self.root,'external')
        bs.freeze(self.root,'candidates')
        with mock.patch('semantic.ask',side_effect=fake) as ask:
            bs.run(self.root,'A',True)
            n = ask.call_count
            self.assertGreater(n,0)
            bs.run(self.root,'B',True)
            self.assertGreater(ask.call_count,n)
        bs.freeze(self.root,'external')
        (self.root/'blind/B/map.json').write_text('{}'.format(
            json.dumps({**bs.read(self.root/'blind/B/map.json'),'altered':1})))
        with self.assertRaises(ValueError):
            bs.freeze(self.root,'external')
