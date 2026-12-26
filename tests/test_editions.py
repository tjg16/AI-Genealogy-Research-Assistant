"""Public and private editions use only synthetic records in a fresh project."""
from pathlib import Path
import json
from locked_fixture import unlock
from unittest.mock import patch
from base64 import b64decode
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'skills/ai-genealogy-research-assistant'
sys.path.insert(0,str(SKILL))
import research
from scripts import casework


class Editions(unittest.TestCase):
    def setUp(self):
        env=patch.dict('os.environ',ATLAS_SITE_PASSWORD='Fixture-Test-Only')
        env.start()
        self.addCleanup(env.stop)
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.path=self.root/'Atlas.json'
        self.data=json.loads((SKILL/'assets/atlas-example.json').read_text())
        self.cite=[dict(source='S1',page='Register 2')]
        self.person=self.data['people'][0]
        self.person['events'][1]['citations']=self.cite
        self.person['notes']=['Do not show this text']
        self.data['media'].append(dict(id='Z1',title='Clara Vale 1914',file='portrait.jpg'))
        (self.root/'portrait.jpg').write_bytes(b'fictional portrait')
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.data))

    def run_case(self,action,**details):
        req=self.root/'request.json'
        req.write_text(json.dumps(dict(action=action,**details)))
        return casework.run(req,research.queue,research.checkpoint)

    def test_public_copy(self):
        before=self.path.read_bytes()
        result=self.run_case('website',edition='public',output='Example',people=['P1'])
        self.assertFalse(result['published'])
        self.assertEqual(result['people'],1)
        self.assertEqual(before,self.path.read_bytes())
        with ZipFile(self.root/result['archive']) as z:
            self.assertEqual(z.namelist(),['boundaries.js','index.html'])
            html=z.read('index.html').decode()
            self.assertNotIn('Clara',html)
            html,_=unlock(html)
            self.assertIn('Clara',html)
            for private in ('June /Lake/','Do not show','portrait.jpg','Sketchbook','Register 2'):
                self.assertNotIn(private,html)
        with self.assertRaises(ValueError):
            self.run_case('website',edition='private',output='Example')

    def test_public_presentation(self):
        result=self.run_case('website',edition='public',output='Example',people=['P1'],title='The Vale <Family>')
        html=(self.root/result['folder']/'index.html').read_text()
        html,_=unlock(html)
        self.assertIn('<title>The Vale &lt;Family&gt;</title>',html)
        payload=json.loads(html.split('id="records" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(payload['edition'],'public')
        for title in ('',' ','x'*81,'two\nlines',5):
            with self.assertRaises(ValueError):
                self.run_case('website',edition='public',output='Bad',people=['P1'],title=title)
        with self.assertRaises(ValueError):
            self.run_case('website',edition='public',output='Bad',people=['P1'],title='From Noah Lake')
        self.assertFalse((self.root/'Bad').exists())

    @unittest.skipUnless(shutil.which('node'),'Optional Node.js renderer test')
    def test_public_navigation(self):
        self.data['people'][3]['events'][1]['citations']=self.cite
        self.save()
        result=self.run_case('website',edition='public',output='Example',people=['P1','P4'])
        preview=self.root/'preview.html'
        preview.write_text(unlock((self.root/result['folder']/'index.html').read_text())[0])
        subprocess.run(['node',str(Path(__file__).with_name('public_views.cjs')),
                        str(preview)],check=True)

    def test_private_package(self):
        result=self.run_case('website',edition='private',output='Family',media=['Z1'])
        with ZipFile(self.root/result['archive']) as z:
            self.assertEqual(z.namelist(),['boundaries.js','index.html'])
            html=z.read('index.html').decode()
            self.assertNotIn('Do not show',html)
            html,assets=unlock(html)
            self.assertEqual(b64decode(assets['media/artifact-1.jpg'][1]),b'fictional portrait')
            self.assertIn('media/artifact-1.jpg',html)
            self.assertIn('Do not show',html)
        self.assertTrue(result['manualReview'])

    def test_default_locked(self):
        self.person['notes']=['Example '+'0'*9]
        self.person['grade']='reviewed'
        self.data['media'].append(dict(id='SKIP',file='13_SSN_Originals/a.jpg'))
        self.save()
        result=self.run_case('website',output='Full')
        html,files=unlock((self.root/result['folder']/'index.html').read_text())
        self.assertEqual(len(files),1)
        self.assertIn('[SSN redacted]',html)
        self.assertIn('June /Lake/',html)
        self.assertIn('reviewed',html)
        self.assertNotIn('13_SSN_Originals',html)

    def test_privacy_stops(self):
        for args in [dict(people=['P9']),dict(people=['P2']),dict(people=['P1'],media=['Z1']),
                     dict(people=['P1'],excludeNames=['Clara Vale'])]:
            with self.assertRaises(ValueError):
                self.run_case('website',edition='public',output='Public',**args)
            self.assertFalse((self.root/'Public').exists())

    def test_public_death_conflicts(self):
        for dates in (['2999'],['1997','1998'],['2 MAR 1997','3 MAR 1997']):
            self.person['events']=[dict(tag='DEAT',date=d,citations=self.cite) for d in dates]
            self.save()
            with self.assertRaises(ValueError):
                self.run_case('website',edition='public',output='Blocked',people=['P1'])
        for flag in ('Unproved','Possible','Disproved'):
            self.person['events']=[dict(tag='DEAT',date='1997',grade=flag,citations=self.cite)]
            self.save()
            with self.assertRaises(ValueError):
                self.run_case('website',edition='public',output='Blocked',people=['P1'])

    def test_media_escape(self):
        (self.root/'portrait.jpg').unlink()
        (self.root/'portrait.jpg').symlink_to(self.path)
        with self.assertRaises(ValueError):
            self.run_case('website',edition='private',output='Family',media=['Z1'])
        with self.assertRaises(ValueError):
            self.run_case('website',edition='public',output='../escape',people=['P1'])

    def test_workshop(self):
        report=self.run_case('workshop')
        self.assertEqual(report['total'],1)
        self.assertEqual(report['items'][0]['candidates'][0]['person'],'P1')
        self.assertNotIn('people',json.loads(self.path.read_text())['media'][-1])

    def remember(self):
        req=dict(group='media',id='Z1',field='people',value=['P1'],reason='Reviewed caption in box 3')
        proposal=self.run_case('remember',**req)
        self.assertFalse((self.root/'Corrections.json').exists())
        self.run_case('remember',approved=proposal['proposed'],**req)

    def test_overlay(self):
        self.remember()
        self.data['media'].reverse()
        self.save()
        req=dict(base=self.run_case('audit')['base'],revision='new',reason='Apply checked caption')
        before=self.path.read_bytes()
        preview=self.run_case('replay',**req)
        self.assertEqual(before,self.path.read_bytes())
        self.run_case('replay',approved=preview['proposed'],**req)
        self.assertEqual(json.loads(self.path.read_text())['media'][0]['people'],['P1'])
        self.assertEqual(self.run_case('replay')['skipped'][0]['reason'],'Already present')

    def test_identity_drift(self):
        self.remember()
        self.data['media'][-1]['title']='Different scan'
        self.save()
        self.assertFalse(self.run_case('replay')['changed'])
        self.data['media'].pop()
        self.save()
        self.assertEqual(self.run_case('replay')['skipped'][0]['reason'],'Missing ID')

    def test_reused_person_id(self):
        self.remember()
        self.person['names']=['Another /Vale/']
        self.save()
        result=self.run_case('replay')
        self.assertFalse(result['changed'])
        self.assertEqual(result['skipped'][0]['reason'],'Linked person changed')

    def test_weather_context(self):
        e=self.person['residences'][0]
        w=dict(kind='Observation',station='Fictional station',date='1 MAR 1931',
               summary='Snow recorded',citations=self.cite)
        e['weather']=w
        self.save()
        with self.assertRaises(ValueError):
            self.run_case('audit')
        e['date']=w['date']
        self.save()
        self.run_case('audit')
        w['kind']='Reconstruction'
        self.save()
        self.run_case('audit')
        w['citations']=[]
        self.save()
        with self.assertRaises(ValueError):
            self.run_case('audit')
