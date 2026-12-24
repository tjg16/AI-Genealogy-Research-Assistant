"""Fictional, offline end-to-end cases."""
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SLUG = 'ai-genealogy-research-assistant'
sys.path.insert(0, str(ROOT / 'skills' / SLUG))
import research
from scripts import casework as c


class Cases(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.request = self.root/'request.json'
        self.journal = self.root/'Casework.json'
        self.atlas = self.root/'Atlas.json'
        self.search = dict(kind='search', id='S1', portal='A', collection='Register',
                           query='Vale', scope='1890', method='index', strategy='surname',
                           minutes=5, question='Q1', result='zero')
        self.task = dict(task='T1', access='free', **self.search)

    def call(self, action, **kw):
        self.request.write_text(json.dumps(dict(action=action, **kw)))
        return c.run(self.request, research.queue, research.checkpoint)

    def log(self, *rows):
        return self.call('log', entries=list(rows))

    def test_queue_repeats_stats(self):
        self.log(self.search, dict(self.search,id='S2',scope='1891'))
        for key in ('method','revision','scope','portal'):
            q = self.call('queue', tasks=[dict(self.task,query=' VALE '),dict(self.task,task='T2',**{key:'new'})])
            self.assertEqual(q['repeat'][0]['prior'],'S1')
            self.assertEqual(len(q['ready']),1)
        s = self.call('stats')['Q1']['surname']
        self.assertEqual(s['minutes'],10)
        self.assertIn('next',s)

    def test_incomplete_and_failed_batch(self):
        self.log(dict(self.search,result='partial'))
        self.assertTrue(self.call('queue',tasks=[self.task])['ready'])
        before = self.journal.read_bytes()
        with self.assertRaises(ValueError):
            self.log(dict(self.search,id='S2'), self.search)
        self.assertEqual(before,self.journal.read_bytes())

    def test_negative_evidence(self):
        case = dict(self.search, negative=True, complete=True, pages='1-40', survival='catalog',
                    expectation='all residents required',variants='Vale, Vail',gaps='none')
        for change in [dict(method='ocr'),dict(method='visual',complete=False),
                       dict(method='visual',gaps='missing page'),dict(method='visual',result='partial')]:
            with self.assertRaises(ValueError):
                self.log(dict(case,**change))
        self.log(dict(case,method='visual'))

    def test_anchors(self):
        anchors = [dict(year=y,frame=f,locator='folio '+str(f)) for y,f in [(1810,200),(1820,300)]]
        self.log(dict(id='M',kind='film',key='DGS-A',series='court',anchors=anchors))
        self.assertEqual(self.call('frame',key='DGS-A',year=1813)['frame'],230)
        self.assertTrue(self.call('frame',key='DGS-A',year=1820)['verify'])
        with self.assertRaises(ValueError):
            self.call('frame',key='DGS-A',year=1800)
        with self.assertRaises(ValueError):
            c.estimate([anchors[0],dict(anchors[1],year=1790)],1800)

    def test_namesake_and_reopen(self):
        e = dict(id='X',kind='exclude',question='Q1',candidate='P2',status='excluded',
                 reason='Distinct spouses',citation='page 7',share=True)
        self.log(e)
        a = dict(self.task,candidate='P2')
        self.assertTrue(self.call('queue',tasks=[a])['blocked'])
        self.assertTrue(self.call('queue',tasks=[dict(a,question='Q2')])['ready'])
        self.log(dict(e,id='Y',status='reopened',reason='Correction',share=False))
        self.assertTrue(self.call('queue',tasks=[a])['ready'])
        with self.assertRaises(ValueError):
            self.call('brief',field='question',value='Q1')

    def test_predictions(self):
        h = dict(id='H1',kind='hypothesis',key='A',question='Q',claim='first',rival='second',
                 test='estate',expected='names Ada',status='open')
        self.log(h,dict(h,id='H2',key='B',claim='second',rival='first',expected='names Ben'),
                 dict(h,id='H3',key='C',test='baptism'))
        self.assertEqual(self.call('tests',question='Q')[0]['outcomes'],2)
        with self.assertRaises(ValueError):
            self.log(dict(h,id='H4',status='supported'))
        self.log(dict(h,id='H4',status='supported',observation='Ada',citation='p 1'))
        self.assertEqual(self.call('tests',question='Q')[0]['outcomes'],1)

    def test_repository(self):
        site = dict(id='A1',kind='portal',key='A',status='cooldown')
        future = (datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()
        self.log(dict(site,retry=future))
        self.assertTrue(self.call('queue',tasks=[self.task])['blocked'])
        self.log(dict(site,id='A2',status='available'))
        self.assertTrue(self.call('queue',tasks=[self.task])['ready'])

    def test_leases_and_writer(self):
        lease = self.call('claim',task='T1')
        with self.assertRaises(ValueError):
            self.call('claim',task='T1')
        self.assertTrue(self.call('queue',tasks=[self.task])['blocked'])
        with self.assertRaises(ValueError):
            self.call('release',task='T1',token='incorrect')
        self.call('log',task='T1',token=lease['token'],entries=[self.search])
        self.assertFalse(self.call('status')['claims'])
        with c.writer(self.root), self.assertRaises(ValueError):
            self.call('claim',task='T1')

    def test_brief(self):
        fact = dict(id='E1',kind='fact',person='P1',surname='Vale',location='West',question='Q',
                    grade='Possible',summary='Reported parent',citation='folio 17',share=True)
        self.log(fact,dict(fact,id='E2',share=False,summary='omit me'))
        for field in ('person','surname','location','question'):
            text = self.call('brief',field=field,value=fact[field])
            self.assertIn('folio 17',text)
            self.assertNotIn('omit me',text)
        for extras in [dict(password='secret'),dict(summary='000-00-0000'),dict(citation='https://example.org/?token=test')]:
            with self.assertRaises(ValueError):
                self.log(dict(fact,id='E3',**extras))

    def setup_patch(self):
        self.atlas.write_text(json.dumps(dict(people=[dict(id='P1',names=['Alice'])])))
        return dict(base=self.call('audit')['base'],revision='r2',reason='Register p. 2',
                    changes=[dict(group='people',id='P1',op='replace',record=dict(id='P1',names=['Alix']))])

    def test_atomic_patch(self):
        args = self.setup_patch()
        before = self.atlas.read_bytes()
        approved = self.call('preview',**args)['proposed']
        self.assertEqual(before,self.atlas.read_bytes())
        with self.assertRaises(ValueError):
            self.call('apply',approved='no',**args)
        self.call('apply',approved=approved,**args)
        self.assertEqual(research.digest(self.atlas),approved)
        with self.assertRaises(ValueError):
            self.call('apply',approved=approved,**args)
        research.checkpoint(self.atlas,args['base'])
        self.assertEqual(before,self.atlas.read_bytes())

    def test_rollback(self):
        args = self.setup_patch()
        before = self.atlas.read_bytes()
        approved = self.call('preview',**args)['proposed']
        with patch.object(c,'audit',side_effect=[[],[],ValueError('postcheck')]), self.assertRaises(ValueError):
            self.call('apply',approved=approved,**args)
        self.assertEqual(before,self.atlas.read_bytes())

    def test_tree_failures(self):
        args = self.setup_patch()
        for person in [dict(citations=[dict(source='missing')]),
                       dict(events=[dict(tag='BIRT',date='1901'),dict(tag='DEAT',date='1900')])]:
            args['changes'][0]['record'] = dict(id='P1',**person)
            with self.assertRaises(ValueError):
                self.call('preview',**args)
        data = dict(people=[dict(id='A'),dict(id='B')],families=[
            dict(id='F',husband='A',children=[dict(person='B')]),
            dict(id='G',husband='B',children=[dict(person='A')])])
        with self.assertRaises(ValueError):
            c.audit(data,self.root)

    def test_packaged_cli(self):
        with ZipFile(ROOT/'downloads'/(SLUG+'.zip')) as archive:
            archive.extractall(self.root)
        self.request.write_text('{"action":"status"}')
        output = subprocess.check_output([sys.executable,str(self.root/SLUG/'research.py'),
                                          'case',str(self.request)],cwd=self.root)
        self.assertEqual(json.loads(output)['claims'],{})

    def test_overdue_cooldown_and_expired_lease(self):
        self.log(dict(kind='portal',id='A1',key='A',status='cooldown',
                      retry=(datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat()))
        lease = self.call('claim',task='T1',minutes=1)
        self.assertTrue(lease['token'].isalpha())
        later = datetime.now(timezone.utc)+timedelta(hours=1)
        state = c.read(self.journal)
        self.assertFalse(c.active(state,later))
        q = c.review(state,[self.task],later,research.queue)
        self.assertEqual(q['blocked'][0]['hold'],'Recheck access')

    def test_free_task_survives_unavailable_route(self):
        q = self.call('queue',tasks=[dict(self.task,task='T2',access='fee'),self.task])
        self.assertEqual(q['ready'][0]['task'],'T1')
        with self.assertRaises(ValueError):
            self.call('queue',tasks=[self.task,self.task])

    def test_reviewed_examples(self):
        import re
        text = (ROOT/'modules/CASEWORK.md').read_text()
        actions = [json.loads(x) for x in re.findall(r'```json\n(.*?)\n```',text,re.S)]
        self.call(**actions[0])
        self.assertTrue(self.call(**actions[1])['repeat'])
        self.call(**actions[2])
        self.assertEqual(self.call('frame',key='Film1-A',year=1813)['frame'],230)
        self.atlas.write_bytes((ROOT/'skills'/SLUG/'assets/atlas-example.json').read_bytes())
        actions[3]['base'] = self.call('audit')['base']
        self.assertEqual(self.call(**actions[3])['changed'],['S20'])
