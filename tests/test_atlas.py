from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'skills/ai-genealogy-research-assistant'
sys.path.insert(0,str(SKILL / 'scripts'))
import build_atlas


class Atlas(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / 'input.json'
        self.output = self.root / 'FamilyTree.html'
        self.data = json.loads((SKILL/'assets/atlas-example.json').read_text(encoding='utf-8'))

    def refresh(self):
        self.source.write_text(json.dumps(self.data),encoding='utf-8')
        return build_atlas.refresh(self.source,self.root,'off')

    def test_refresh_and_invalid_update(self):
        self.assertEqual(self.refresh()['people'],9)
        self.data['people'][0]['names'][0]='New /Name/'
        self.refresh()
        result=self.output.read_bytes()
        self.assertIn(b'New /Name/',result)
        self.assertNotIn(b'Clara /Vale/',result)
        self.data['families'][0]['wife']='MISSING'
        with self.assertRaises(ValueError):
            self.refresh()
        self.assertEqual(self.output.read_bytes(),result)

    def test_unrelated_page(self):
        self.output.write_text('Existing family page')
        with self.assertRaises(ValueError):
            self.refresh()
        self.assertEqual(self.output.read_text(),'Existing family page')

    def test_reject_unreviewed_paths_and_coordinates(self):
        for path in ('../x','/tmp/x','https://example.org/x','13_SSN_Originals/x'):
            self.data['media'][0]['file']=path
            with self.assertRaises(ValueError):
                self.refresh()
        self.data['media'][0].pop('file')
        self.data['people'][0]['residences'][0]['lat']=92
        with self.assertRaises(ValueError):
            self.refresh()
        self.data['people'][0]['residences'][0]['lat']=0
        self.data['title']='000-00-0000'
        with self.assertRaises(ValueError):
            self.refresh()

    def test_empty_links_and_escaping(self):
        self.data={'people':[{'id':'A','notes':['</script><em>unsafe</em>'],
                              'residences':[{'place':'Unknown coordinates'}]}]}
        self.refresh()
        self.assertNotIn('<em>unsafe</em>',self.output.read_text(encoding='utf-8'))

    @unittest.skipUnless(shutil.which('node'),'Optional Node.js renderer test')
    def test_navigation(self):
        for i,filename in enumerate(['Portrait One.jpg','Family Register.pdf']):
            (self.root/filename).write_bytes(b'path resolution test')
            self.data['media'].append(dict(id='M'+str(i),file=filename,people=['P1','P2'],
                                           description='<em>unsafe</em>'))
        self.assertEqual(self.refresh()['unavailable_media_ids'],['D1'])
        subprocess.run(['node',str(Path(__file__).with_name('atlas_views.cjs')),str(self.output)],check=True)

    def test_mapped_person_and_family_events(self):
        birth=self.data['people'][0]['events'][0]
        marriage=self.data['families'][-1]['events'][0]
        birth.update(lat=45.5,lon=-73.57)
        marriage.update(place='Burlington',lat=44.48,lon=-73.21)
        self.refresh()
        self.assertIn('Burlington',self.output.read_text())
        for event in [birth,marriage]:
            original=event.pop('lon')
            with self.assertRaises(ValueError):
                self.refresh()
            event['lon']=original

    def test_no_match_payload(self):
        self.data['people'][0]['dna']={'kit':'X'}
        with self.assertRaises(ValueError):self.refresh()

    def test_boundaries_and_claims(self):
        layer=dict(title='Example',source='Test',start=1900,end=1901,lines=[[[1,1],[1,2]]])
        self.data['research']=dict(overlays=[layer],assessments=[dict(claim='Sample',citations=[dict(source='S1')])])
        self.refresh()
        layer['lines'][0][0][1]=91
        with self.assertRaises(ValueError):self.refresh()
