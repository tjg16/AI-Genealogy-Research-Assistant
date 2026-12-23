import unittest, tempfile, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant'))
import research as r

class Research(unittest.TestCase):
    def test_free_first(self):
        a=dict(collection='Archive',query='A',scope='1900',question='Q',access='free')
        b=dict(a,collection='Image',access='subscription',entitled=True,reason='missing pages',impact=10)
        tasks=[a,b,dict(a,access='fee',collection='Office')]
        out=r.queue(dict(tasks=tasks))
        self.assertEqual([x['collection'] for x in out['ready']],['Archive'])
        self.assertEqual(len(out['blocked']),1)
        self.assertEqual(len(out['deferred']),1)
        self.assertEqual(r.queue(dict(tasks=tasks,history=[dict(a,result='zero')]))['ready'][0]['collection'],'Image')
    def test_dna(self):
        data=dict(matches=[dict(id='M1',cm=300,shared=['M2'],ancestor_ids=['A']),dict(id='M2',cm=140,ancestor_ids=['A']),dict(id='M3',cm=100,shared=['M2']),dict(id='M4',cm=800)])
        with self.assertRaises(ValueError):r.dna(data)
        out=r.dna(dict(data,consent=True,scope='fictional',retention='none'))
        self.assertEqual(out['overlap'],['M2'])
        self.assertEqual(out['groups'][0]['candidates'],{'A':2})
        self.assertEqual(out['unassigned'],['M4'])
        self.assertIn('2C',out['matches']['M1']['possibilities'])
    def test_custody(self):
        for y,county in [(1910,'Walton'),(1920,'Okaloosa')]:
            out=r.jurisdiction(dict(date=str(y)+'-12-31',lat=30.76,lon=-86.57))
            self.assertEqual({a['name'] for a in out['candidates']},{county,'Florida'})
    def test_undo(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'Atlas.json'
            p.write_text('{"people":[]}')
            out=r.migrate(p)
            self.assertIn('research',r.load(p))
            self.assertFalse(r.migrate(p)['changed'])
            r.checkpoint(p,out['previous'])
            self.assertEqual(r.load(p),{'people':[]})
    def test_checksums(self):
        with tempfile.TemporaryDirectory() as t:
            for f in ['A','B']:(Path(t)/f).write_text('same')
            self.assertEqual(len(r.media(Path(t).resolve())['sha256']),1)
    def test_evidence(self):
        result=r.evidence(dict(claims=[dict(id='A',evidence=[dict(id=i,original='X') for i in 'AB'])]))[0]
        self.assertEqual(result['known_origins'],1)
        self.assertEqual(len(result['review']),5)
    def test_geojson(self):
        p=dict(title='Example',source='Test',start=1900,end=1900)
        g=dict(type='Polygon',coordinates=[[[0,0],[1,1],[1,0],[0,0]]])
        self.assertEqual(len(r.overlay(dict(features=[dict(properties=p,geometry=g)]))[0]['lines']),1)

    def test_variants(self):
        self.assertIn('Smyth',r.variants(dict(surname='Smith',index=['Smyth'])))
