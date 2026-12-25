"""Synthetic integration checks for the research workflow and safe distribution."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/ai-genealogy-research-assistant'
sys.path.insert(0,str(SKILL))
import research
from scripts import casework, publication, workflow, build_atlas


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.atlas = self.root/'Atlas.json'
        self.tree = json.loads((SKILL/'assets/atlas-example.json').read_text())
        self.clara = self.tree['people'][0]
        self.clara['stage'] = 'audited'
        self.tree['people'][1].update(stage='enriched',hold='blocked')
        self.tree['sources'][0]['originality']='original'
        self.tree['sources'].append(dict(id='S2',title='Index',originality='derivative'))
        self.clara['residences'][0]['citations'].append(dict(source='S2'))
        self.save()

    def save(self):
        self.atlas.write_text(json.dumps(self.tree))

    def run_case(self,action,**kwargs):
        path = self.root/'request.json'
        path.write_text(json.dumps(dict(action=action,**kwargs)))
        return casework.run(path,research.queue,research.checkpoint)

    def test_scope(self):
        self.assertEqual(self.run_case('frontier',depth=2)['total'],0)
        f=self.run_case('frontier',limit=1)
        self.assertEqual((f['total'],f['nextOffset']),(4,1))
        self.assertEqual(self.run_case('frontier',offset=1)['items'][0]['person'],'P5')
        with self.assertRaises(ValueError):
            self.run_case('frontier',person='missing')
        self.tree['people'][3]['placeholder']=True
        self.save()
        last = self.run_case('frontier')['items'][-1]
        self.assertEqual((last['slots'],last['hold']),(['husband'],'blocked'))

    def test_shared_ancestor(self):
        self.tree['families'][2]['husband']='P4'
        self.save()
        self.assertEqual(self.run_case('frontier')['total'],3)

    def test_rewind(self):
        args=dict(person='P1',depth=1,stage='enrich',reason='New census',revision='r2',
                  base=self.run_case('audit')['base'])
        original=self.atlas.read_bytes()
        plan=self.run_case('rewind',**args)
        self.assertEqual(plan['changed'],['P1'])
        self.assertEqual(original,self.atlas.read_bytes())
        self.run_case('rewind',**args,approved=plan['proposed'])
        data=json.loads(self.atlas.read_text())
        self.assertEqual(data['people'][1],self.tree['people'][1])
        self.assertEqual(data['people'][0]['stage'],'extended')
        self.assertEqual(data['people'][0]['events'],self.clara['events'])
        self.assertNotIn('stageHistory',build_atlas.publication_data(data)['people'][0])
        with self.assertRaises(ValueError):
            self.run_case('rewind',**args,approved=plan['proposed'])

    def test_advance(self):
        args=dict(person='P1',depth=0,reason='Reviewed draft',revision='r2',base=self.run_case('audit')['base'])
        with self.assertRaises(ValueError):
            self.run_case('advance',stage='audit',**args)
        out=self.run_case('advance',stage='distill',**args)
        self.run_case('advance',stage='distill',approved=out['proposed'],**args)
        self.assertEqual(self.run_case('packet')['stage'],'distilled')

    def test_guard_and_upgrades(self):
        self.clara.update(parents=['P7'],grade='Proved',dependsOn=['unknown'])
        self.tree['people'][1]['events'][0]['date']='1911'
        self.tree['people'][2]['names']=['Clára Vale']
        self.save()
        issues=str(self.run_case('guards',limit=100))
        for part in ('Missing direct','Missing locator','Reciprocal','parental age','similar names','dependency','unsupported'):
            self.assertIn(part,issues)
        row=self.run_case('upgrades')['items'][0]
        self.assertEqual(row['originals'],['S1'])
        self.assertEqual(row['derivatives'],['S2'])

    def test_dependencies(self):
        self.tree['people'][2]['stories']=[dict(text='Family story',dependsOn=['P1'])]
        self.save()
        impact=self.run_case('impact',id='S1')
        self.assertIn('P3',[r['owner'] for r in impact['links']['items']])
        self.assertIn('P2',impact['reviewRelatives'])
        self.assertIn('GEDCOM',impact['rebuild'])

    def test_reviewable_biography(self):
        self.clara['events'][0]['grade']='Disproved'
        self.clara['events'][0]['citations']=[dict(source='S1',page='7')]
        self.save()
        report=self.run_case('distill')
        self.assertIn('Montréal',report['draft'][0])
        self.assertEqual(len(report['sources']),1)
        self.assertNotIn('1914',str(report['draft']))
        self.assertNotIn('Boston',str(report['draft']))

    def test_batch_and_offline(self):
        batches=self.run_case('plan',mode='offline')['items']
        self.assertTrue(all(a['offline'] and a['action'] in ('audit','distill') for a in batches))
        self.assertTrue(any(len(a['people'])>1 for a in batches))
        self.assertNotIn('P2',[p for a in batches for p in a['people']])
        self.assertIn('distill',[a['action'] for a in batches])
        self.assertNotIn('extend',[a['action'] for a in self.run_case('plan',mode='cleanup')['items']])

    def test_packet(self):
        p=self.run_case('packet',limit=1)
        self.assertEqual(p['sources'],['S1','S2'])
        self.assertNotIn('notebook',json.dumps(p))
        self.assertLess(len(json.dumps(p)),len(self.atlas.read_bytes())//3)

    def test_publication(self):
        folder=self.root/'Publication'
        folder.mkdir()
        self.assertTrue(publication.scan(folder)['reviewRequired'])
        (folder/'book.html').write_text('Fictional story')
        self.assertFalse(self.run_case('publication')['reviewRequired'])
        with ZipFile(folder/'test.zip','w') as z:
            z.writestr('secret.txt','Private Vale | 000-00-0000 | user@example.invalid')
        report=self.run_case('publication',excludeNames=['Private Vale'])
        self.assertTrue(report['reviewRequired'])
        self.assertIn('restricted name',str(report))
        self.assertIn('identifier',str(report))
        self.assertNotIn('secret.txt',str(report))
        self.assertNotIn('example.invalid',str(report))
        self.assertNotIn('Private Vale',str(report))

    def test_media_and_map(self):
        (self.root/'a.html').write_text('"M'+'123 45 6789 '*20+'"')
        self.assertFalse(publication.scan(self.root)['reviewRequired'])
        (self.root/'a.html').write_text('<div>000 00 0000</div>')
        self.assertTrue(publication.scan(self.root)['reviewRequired'])
        (self.root/'a.html').write_bytes(bytes([255]))
        self.assertIn('manual review',str(publication.scan(self.root)))

    def test_new_stage_validation(self):
        self.clara['stage']='proved'
        self.save()
        with self.assertRaises(ValueError):
            self.run_case('audit')
