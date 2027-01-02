import unittest
import tempfile
import council as c


class Council(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = c.Path(tmp.name)/'session'
        self.src = self.path.with_name('sample.txt')
        self.src.write_text('Orders rose.\nCosts fell.',encoding='utf8')

    def start(self, panel=c.default, scope='extract'):
        self.key = c.prepare(self.path,self.src,panel,scope)
        self.ids = c.load(self.path/'plan.json')['ids']
        self.scope = scope

    def stage(self, name, change=None):
        for i in (c.voters(self.ids) if name=='vote' else self.ids):
            r = {k:'synthetic' for k in c.form(name,i,self.scope)}
            r.update(id=i,session=name+i)
            if name=='read':
                r.update(line='1',quote='Orders rose.')
                if 'initial' in r:
                    r['initial']='MINOR' if self.scope=='full' else 'KEEP'
            if name=='debate':
                r['peer']=next(j for j in self.ids if j!=i)
            if name=='vote':
                r['decision']='MINOR' if self.scope=='full' else 'KEEP'
            if change:
                change(r)
            c.write(self.path/f'{i}.{name}.json',r)
        self.key=c.seal(self.path,name,self.key)

    def test_plenary(self):
        self.start('all','full')
        self.assertEqual(len(self.ids),39)
        self.assertEqual(len(set(x['name'] for x in c.seats.values())),40)
        for name in c.fields:
            self.stage(name)
        self.assertEqual(c.load(self.path/'vote.sealed.json')['tally'],{'MINOR':35})

    def test_split(self):
        self.start('R01,M01,I01,P01')
        self.stage('read')
        self.stage('debate')
        self.stage('vote',lambda r:r.update(decision='KEEP' if r['id'] in ['R01','M01'] else 'REVISE'))
        self.assertEqual(c.load(self.path/'vote.sealed.json')['simulated_advice'],'DIVIDED')

    def test_panel(self):
        for panel in ['R01,R01,M01','R01,P06,M01','I01,M01,P01','R01,M01,X04','R01,I05,M01']:
            with self.assertRaises(ValueError):
                self.start(panel)

    def test_missing(self):
        self.start()
        with self.assertRaises(FileNotFoundError):
            c.seal(self.path,'debate',self.key)

    def test_quote(self):
        self.start()
        with self.assertRaises(ValueError):
            self.stage('read',lambda r:r.update(line='2'))

    def test_reused(self):
        self.start()
        with self.assertRaises(ValueError):
            self.stage('read',lambda r:r.update(session='same'))

    def test_changed(self):
        self.start()
        self.stage('read')
        (self.path/'read.sealed.json').write_text('{}')
        with self.assertRaises((ValueError,KeyError)):
            self.stage('debate')

    def test_scope(self):
        self.start()
        self.stage('read')
        self.stage('debate')
        with self.assertRaises(ValueError):
            self.stage('vote',lambda r:r.update(decision='READY'))

    def test_source(self):
        self.start()
        (self.path/'source.txt').write_text('changed')
        with self.assertRaises(ValueError):
            self.stage('read')
