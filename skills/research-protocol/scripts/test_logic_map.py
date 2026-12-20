from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import os
import json

import logic_map as lm
import semantic


def example(name):
    return json.loads((Path(__file__).resolve().parents[1]/'examples'/(name+'.json')).read_text())


class ResearchTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = lm.build(example('firm'),'fixture',None)

    def test_recursive(self):
        d = self.data
        self.assertEqual(d['variables']['u']['level'],1)
        self.assertEqual(d['variables']['m']['level'],2)
        self.assertTrue(d['enumeration_complete'])
        self.assertEqual(d['smallest_found'],3)
        ids = {frozenset(s['variables']):i for i,s in enumerate(d['states'])}
        path = ['RCPQpc','RCQpc','CQpc','Qpc','Qpu','Qpm']
        for a,b in zip(path,path[1:]):
            self.assertIn((ids[frozenset(a)],ids[frozenset(b)]),d['transitions'])
        self.assertNotIn(frozenset('m'),ids)

    def test_all_recovery_witnesses(self):
        d = self.data
        for s in d['states']:
            have = set(s['variables'])
            for i in s['recovery']:
                z,a,op,b = d['relations'][i]
                self.assertTrue({a,b} <= have)
                x,y = [d['variables'][j]['expr'] for j in (a,b)]
                f = dict(lm.OPS,half_sum=lambda x,y:(x+y)/2,half_diff=lambda x,y:(x-y)/2)
                self.assertEqual(lm.sp.cancel(f[op](x,y)-d['variables'][z]['expr']),0)
                have.add(z)
            self.assertTrue(set(d['seed']) <= have)

    def test_joint(self):
        edges = [['T','M','+','X'],['B','X','-','M']]
        lm.paired_inverses(edges)
        self.assertTrue({'X','M'} <= lm.closure(['T','B'],edges)[0])
        self.assertEqual(lm.closure(['T'],edges)[0],{'T'})

    def test_zero_and_units(self):
        a = dict(expr=lm.sp.Symbol('a',real=True),unit={'person':1})
        b = dict(expr=lm.sp.Symbol('b',real=True),unit={'USD':1})
        for op in ('+', '-', '/'):
            with self.assertRaises(ValueError):
                lm.evaluate(a,op,b)

    def test_blind_uncertainty(self):
        cfg = example('blind')
        def uncertain(payload, mode, cache):
            self.assertEqual(set(payload),{'formula','inputs','context','unit'})
            return {'verdict':'uncertain'}
        d = lm.build(cfg,'api',None,uncertain)
        self.assertEqual(len(d['variables']),3)
        self.assertEqual(d['stop'],'no additions')

    def test_budget(self):
        cfg = example('firm')
        cfg.update(budget=1,state_budget=1)
        d = lm.build(cfg,'fixture',None)
        self.assertFalse(d['enumeration_complete'])
        self.assertIsNone(d['smallest_found'])
        self.assertEqual(d['stop'],'budget')

    def test_response(self):
        for obj in ({},dict(verdict='valid'),dict(verdict='yes')):
            with self.assertRaises(ValueError):
                semantic.checked(obj)

    @mock.patch.dict(os.environ, LOGIC_MODEL='test', LOGIC_API_URL='https://example.org/chat',
                     LOGIC_API_KEY='dummy')
    def test_cache(self):
        answer = dict(verdict='valid', name='test',definition='definition',conditions='matched',
                      basis='identity',counterexample='incompatible populations')
        with TemporaryDirectory() as folder, mock.patch('semantic.ask',return_value=answer) as call:
            for scope in ('same','same','different'):
                self.assertEqual(semantic.review({'context':scope},'api',folder),answer)
            self.assertEqual(call.call_count,2)

    @mock.patch.dict(os.environ, LOGIC_MODEL='fake', LOGIC_API_URL='https://example.org/chat',
                     LOGIC_API_KEY='dummy')
    def test_http_contract_and_recursion(self):
        import io
        def reply(req, timeout):
            body = json.loads(req.data)
            payload = json.loads(body['messages'][1]['content'])
            self.assertNotIn('identities',payload)
            self.assertNotIn('dummy',str(body))
            a,op,b = payload['formula']
            good = (a,op,b)==('v1','-','v2') or (a.startswith('gen') and b=='v1' and op=='/')
            answer = dict(verdict='valid' if good else 'uncertain', name='example',definition='synthetic',
                          conditions='one scope',basis='test',counterexample='wrong period')
            return io.BytesIO(json.dumps({'choices':[{'message':{'content':json.dumps(answer)}}]}).encode())
        with TemporaryDirectory() as folder, mock.patch('semantic.request.build_opener') as opener:
            opener.return_value.open.side_effect = reply
            data = lm.build(example('blind'),'api',folder)
            self.assertEqual(max(x['level'] for x in data['variables'].values()),2)
            count = opener.return_value.open.call_count
            lm.build(example('blind'),'api',folder)
            self.assertEqual(opener.return_value.open.call_count,count)

    def test_no_insecure_url(self):
        with self.assertRaises(ValueError):
            semantic.ask({},'http://example.org','fake')
