import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/ai-genealogy-research-assistant'
sys.path[:0] = [str(SKILL), str(SKILL/'scripts')]
import discovery as d
import review
import research
import check_update


class Directory(unittest.TestCase):
    rows = json.loads(d.CATALOG.read_text(encoding='utf8'))
    by_id = {row['id']:row for row in rows}

    def ids(self,*args):
        return [r['id'] for r in d.route(self.rows,*args)]

    def test_reachable(self):
        for r in self.rows:
            with self.subTest(source=r['id']):
                area=r['areas'][0]
                self.assertIn(r['id'],self.ids('US' if area=='*' else area,r['types'][0]))
                self.assertIn(r['alternative'],self.by_id)
                self.assertTrue(r['url'].startswith('https://'))

    def test_county(self):
        self.assertNotIn('f95',self.ids('US-FL','census',1895,'Escambia'))
        self.assertIn('f95',self.ids('US-FL','census',1895,'Nassau County'))
        self.assertTrue(next(r for r in d.route(self.rows,'US-FL','census',1895) if r['id']=='f95')['confirm_county'])

    def test_year_and_scope(self):
        self.assertEqual(self.ids('us-fl','census',1945)[0],'f45')
        self.assertNotIn('f35',self.ids('US-FL','census',1945))
        self.assertIn('a66',self.ids('US-AL','census',1866))
        self.assertIn('ed',self.ids('US-AL','census',1950))
        self.assertNotIn('ed',self.ids('CA-QC','census',1950))
        self.assertIn('griff',self.ids('GB-NIR','land',1852))
        self.assertIn('it',self.ids('IT','civil',1900))
        self.assertIn('banq',self.ids('CA-QC','civil',1900))
        self.assertEqual(self.ids('US-GA','newspaper',1930)[-1],'news')

    @patch('discovery.request')
    def test_offline(self,get):
        self.assertIn('A+%26+B',d.lookup(self.by_id['ca'],'A & B')['url'])
        self.assertEqual(d.lookup(self.by_id['ia'])['status'],'offline plan')
        with self.assertRaises(ValueError):
            d.lookup(self.by_id['anc'],'X',online=True)
        get.assert_not_called()

    @patch('discovery.request')
    def test_catalogs(self,get):
        get.return_value={'results':[dict(title='A',url='https://www.loc.gov/item/a/')],'pagination':{'total':11}}
        self.assertEqual(d.lookup(self.by_id['ca'],'X',2,True)['leads'][0]['title'],'A')
        self.assertIn('sp=2',get.call_args[0][0])
        get.return_value={'response':dict(numFound=1,docs=[dict(identifier='test')])}
        self.assertEqual(d.lookup(self.by_id['ia'],'X',online=True)['leads'][0]['url'],'https://archive.org/details/test')
        get.return_value=200
        self.assertEqual(d.lookup(self.by_id['ca'],online=True)['http'],200)

    @patch('discovery.request')
    def test_zeros(self,get):
        get.return_value={'response':dict(numFound=0,docs=[])}
        self.assertEqual(d.lookup(self.by_id['ia'],'X',online=True)['status'],'unverified zero')
        for failure in [{},TimeoutError(),ValueError()]:
            get.side_effect=[failure]
            self.assertEqual(d.lookup(self.by_id['ia'],'X',online=True)['status'],'unavailable')

    def test_installer_and_zip(self):
        z=ROOT/'downloads'/(SKILL.name+'.zip')
        files,_=check_update.unpack_package(z.read_bytes(),(ROOT/'VERSION').read_text().strip())
        self.assertIn('assets/sources.json',files)
        with tempfile.TemporaryDirectory() as tmp, ZipFile(z) as package:
            package.extractall(tmp)
            output=subprocess.check_output([sys.executable,'scripts/discovery.py','route','US-FL','census','--year','1945'],cwd=Path(tmp)/SKILL.name)
            self.assertEqual(json.loads(output)[0]['id'],'f45')


class Checks(unittest.TestCase):
    def test_readings(self):
        data=dict(image_id='X',readings=[dict(reader='A',text='Vale'),dict(reader='B',text='Vole')])
        self.assertEqual(review.compare(data)['differences'][0]['first'],'a')
        data['readings'][1]['reader']='A'
        with self.assertRaises(ValueError):
            review.compare(data)

    def test_calendar(self):
        self.assertEqual(review.calendar(dict(julian='1752-09-02'))['gregorian'],'1752-09-13')
        self.assertEqual(review.calendar(dict(julian='1900-02-29'))['gregorian'],'1900-03-13')
        with self.assertRaises(ValueError):
            review.calendar(dict(julian='1801-02-29'))

    def test_pedigree(self):
        data=dict(subject='A',parents={'A':['B','C'],'B':['D'],'C':['D'],'D':[]})
        with self.assertRaises(ValueError):
            review.pedigree(data)
        data.update(consent=True,scope='test',retention='none',trio=list('ABC'),
                    segments=[['A','B','b1',1,1,8],['B','C','b1',1,2,9],['A','C','b2',1,3,10]])
        self.assertEqual(review.pedigree(data)['repeated_paths'],{'D':2})
        self.assertFalse(review.pedigree(data)['three_pair_intersections'])
        data['segments'][2][2]='b1'
        self.assertEqual(review.pedigree(data)['three_pair_intersections'],[['b1',1,3,8]])
        data['parents']['D']=['A']
        with self.assertRaises(ValueError):
            review.pedigree(data)

    def test_ged(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'a.ged',Path(tmp)/'b.ged'
            a.write_text('0 HEAD\n0 @A@ INDI\n0 @R@ SOUR\n0 TRLR\n')
            b.write_text('0 HEAD\n0 @A@ INDI\n1 SOUR @B@\n0 @B@ SOUR\n0 TRLR\n')
            report=review.audit(b,a)
            self.assertFalse(report['errors'])
            self.assertEqual((report['added'],report['removed'],report['changed']),(['@B@'],['@R@'],['@A@']))
            b.write_text('0 HEAD\n0 @A@ INDI\n2 FAMC @F@\n0 @A@ INDI\n0 TRLR\n')
            self.assertEqual(len(review.audit(b)['errors']),3)

    def test_media(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            (root/'scan.jpg').write_text('<html>Login</html>')
            (root/'copy.pdf').write_text('<html>Login</html>')
            report=research.media(root)
            self.assertEqual(report['invalid_media'],['copy.pdf','scan.jpg'])
            self.assertEqual(len(report['sha256']),1)
