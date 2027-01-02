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
from tools import build
import discovery as d
import review
import research
import check_update


class Directory(unittest.TestCase):
    rows = json.loads(d.CATALOG.read_text(encoding='utf8'))
    by_id = {row['id']:row for row in rows}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = patch('rate_limit.database',return_value=Path(tmp.name)/'rates.db')
        db.start()
        self.addCleanup(db.stop)
        clock = patch('rate_limit.time.time',return_value=1700000000)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def ids(self,*args):
        return [r['id'] for r in d.route(self.rows,*args)]

    def test_reachable(self):
        for r in self.rows:
            with self.subTest(source=r['id']):
                area=r['areas'][0]
                self.assertIn(r['id'],self.ids('US' if area=='*' else area,r['types'][0]))
                self.assertIn(r['alternative'],self.by_id)
                self.assertTrue(r['url'].startswith('https://'))

    def test_unique_source_addresses(self):
        keys = [build.source_key(r['url']) for r in self.rows]
        self.assertEqual(len(keys),len(set(keys)))
        self.assertEqual(keys.count(build.source_key('https://www.nyheritage.org/')),1)
        self.assertIn('nyheritage',self.ids('US-NY','photo'))
        self.assertNotIn('nyheritage',self.ids('US-FL','photo'))
        self.assertNotEqual(build.source_key('https://example.org/?id=1'),
                            build.source_key('https://example.org/?id=2'))
        duplicate = ('one|A|www.example.org/path/?id=1|US|*|book|catalog|two\n'
                     'two|B|example.org/path?utm_id=x&id=1#top|US|*|book|catalog|one\n')
        with patch.object(build,'read',return_value=duplicate):
            with self.assertRaisesRegex(ValueError,'Duplicate source URL'):
                build.directory()

    @patch('discovery.request')
    def test_one_offline_suggestion(self,request):
        def pick(*args,**kwargs):
            return [r['id'] for r in d.route(self.rows,*args,single=True,**kwargs)]
        self.assertEqual(pick('US-FL','military',1918),['flwwi'])
        self.assertEqual(pick('US-FL','census',1945),['f45'])
        self.assertNotIn('f45',pick('US-FL','census',1945,skip=['f45']))
        self.assertEqual(pick('US-FL','census',1895,'Nassau'),['f95'])
        self.assertNotIn('f95',pick('US-FL','census',1895))
        self.assertEqual(pick('US','letters'),[])
        self.assertEqual(pick('US','letters',1864),['cwletters'])
        self.assertEqual(pick('US-NY','newspaper-title'),['newspaperfinder'])
        self.assertNotIn('newspaperfinder',self.ids('US-NY','census'))
        self.assertEqual(d.route([self.by_id['news']],'US','newspaper',single=True),[])
        request.assert_not_called()

    def test_disjoint_muster_dates(self):
        self.assertEqual(self.ids('US-FL','military').count('flmuster'),1)
        for year in (1835,1842,1856,1858):
            self.assertIn('flmuster',self.ids('US-FL','military',year))
        for year in (1834,1843,1855,1859):
            self.assertNotIn('flmuster',self.ids('US-FL','military',year))

    @patch('discovery.request')
    def test_regional_newspapers(self,request):
        for area,year,key in [('US-FL',1945,'flpapers'),('US-AL',1865,'alcwnews'),
                              ('US-OK',1940,'oknews'),('US-SC',1880,'scnews'),
                              ('US-PA',1900,'panews'),('US-NY',1900,'nysnews'),
                              ('CA-ON',1900,'canadiana'),('US-PR',1890,'dloc'),
                              ('PR',1890,'dloc'),('JM',1920,'dloc')]:
            with self.subTest(area=area):
                for kind in ('newspaper','obituary'):
                    self.assertEqual(self.ids(area,kind,year)[0],key)
                self.assertNotIn(key,self.ids(area,'census',year))
                self.assertNotIn(key,self.ids('JP','newspaper',year))
        self.assertNotIn('alcwnews',self.ids('US-AL','newspaper',1878))
        self.assertNotIn('alcwnews',self.ids('US-AL','newspaper',1860))
        self.assertNotIn('oknews',self.ids('US-OK','newspaper',1843))
        self.assertNotIn('scnews',self.ids('US-SC','newspaper',1814))
        self.assertIn('fulton',self.ids('US-NY','newspaper',1900))
        self.assertNotIn('fulton',self.ids('US-PA','newspaper',1900))
        self.assertEqual(d.route(self.rows,'US-FL','newspaper',1945,skip=['flpapers'],single=True)[0]['id'],'ca')
        request.assert_not_called()

    def test_newspaper_clues_are_required(self):
        special={r['id'] for r in self.rows if r['id'].startswith('hunt')}
        special.update(['cathnews','newspaperfinder'])
        for area in ('US','US-FL','US-PR','CA','AU','GB','JM'):
            for kind in ('newspaper','obituary','military','church','family'):
                self.assertFalse(special.intersection(self.ids(area,kind,1938)))
        self.assertEqual(self.ids('US-FL','newspaper-title'),['newspaperfinder'])
        self.assertEqual(self.ids('US-FL','newspaper-gap'),['hunt'])
        self.assertEqual(self.ids('US-PR','newspaper-gap')[0],'huntcarib')
        self.assertEqual(self.ids('JM','newspaper-gap'),['huntcarib'])
        self.assertFalse(self.ids('JP','newspaper-gap'))
        self.assertEqual(self.ids('US','newspaper-catholic'),['cathnews','huntcatholic'])
        self.assertEqual(self.ids('CA','newspaper-catholic'),['huntcatholic'])
        self.assertEqual(self.ids('CA','newspaper-student'),['huntcanstudent'])
        self.assertEqual(self.ids('US','newspaper-student'),['huntstudent'])
        self.assertEqual(self.ids('US','newspaper-ccc',1938),['huntccc'])
        self.assertFalse(self.ids('US','newspaper-ccc',1950))
        self.assertFalse(self.ids('US','newspaper-incarceration',1920))
        self.assertEqual(self.ids('US','newspaper-german'),['huntgerman'])
        self.assertFalse(self.ids('DE','newspaper-german'))

    @patch('discovery.request')
    def test_manual_newspapers_are_not_probed(self,request):
        for key in ('nysnews','panews','fulton','cathnews'):
            self.assertEqual(d.lookup(self.by_id[key],online=True)['status'],'manual')
        request.assert_not_called()

    def test_county(self):
        self.assertNotIn('f95',self.ids('US-FL','census',1895,'Escambia'))
        self.assertIn('f95',self.ids('US-FL','census',1895,'Nassau County'))
        self.assertTrue(next(r for r in d.route(self.rows,'US-FL','census',1895) if r['id']=='f95')['confirm_county'])

    def test_south_carolina_and_puerto_rico(self):
        self.assertIn('scdah',self.ids('US-SC','probate',1820))
        self.assertNotIn('scdah',self.ids('US-NC','probate',1820))
        for area in ('PR','US-PR'):
            self.assertIn('prhdc',self.ids(area,'church'))
            self.assertIn('pr1872',self.ids(area,'census',1872))
            self.assertNotIn('pr1872',self.ids(area,'census',1873))
            self.assertIn('prlares',self.ids(area,'land',1848,'Lares'))
            self.assertNotIn('prlares',self.ids(area,'land',1848,'Ponce'))
        self.assertNotIn('prhdc',self.ids('US-SC','church'))

    def test_uf_and_state_library_routes(self):
        self.assertIn('ufgen',self.ids('US-FL','civil'))
        self.assertIn('alachua',self.ids('US-FL','land',1900,'Alachua'))
        self.assertNotIn('alachua',self.ids('US-FL','land',1900,'Escambia'))
        for year,key in [(1842,'flmuster'),(1856,'flmuster'),(1918,'flwwi')]:
            self.assertIn(key,self.ids('US-FL','military',year))
            self.assertNotIn(key,self.ids('US-FL','military',1850))
        self.assertIn('nyport',self.ids('US-NY','immigration',1900))
        self.assertNotIn('nyport',self.ids('US-FL','immigration',1900))
        self.assertIn('padigital',self.ids('US-PA','newspaper'))
        self.assertNotIn('padigital',self.ids('US-FL','newspaper'))
        self.assertIn('pa',self.ids('US-PA','civil'))

    def test_state_and_territory_directory(self):
        codes = ('AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD '
                 'MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC '
                 'SD TN TX UT VT VA WA WV WI WY DC AS GU MP PR VI').split()
        areas = {area for row in self.rows for area in row['areas']}
        self.assertFalse({'US-'+code for code in codes} - areas)
        self.assertIn('wynews',self.ids('US-WY','newspaper'))
        self.assertNotIn('wynews',self.ids('US-CO','newspaper'))
        self.assertIn('cgl',self.ids('VI','immigration'))
        self.assertIn('cgl',self.ids('US-VI','immigration'))

    def test_oklahoma_family_sources(self):
        self.assertIn('okprairie',self.ids('US-OK','family'))
        self.assertIn('okyearbooks',self.ids('US-OK','family',1930))
        self.assertNotIn('okyearbooks',self.ids('US-OK','family',1880))
        self.assertNotIn('okprairie',self.ids('US-TX','family'))
        self.assertEqual(self.by_id['okcards']['alternative'],'okfiles')

    def test_southern_historical_collection(self):
        for area in ('US-NC','US-AL','US-FL','US-SC','US-VA'):
            self.assertEqual(self.ids(area,'manuscript').count('uncshc'),1)
        self.assertNotIn('uncshc',self.ids('US-OR','manuscript'))

    def test_nc_digital_collections(self):
        for kind in ('family','marriage','manuscript','pension','military','immigration'):
            self.assertIn('ncdigital',self.ids('US-NC',kind))
        self.assertNotIn('ncdigital',self.ids('US-SC','family'))

    def test_civil_war_letters(self):
        for area in ('US','US-PA','US-AL'):
            for kind in ('military','manuscript','letters'):
                self.assertIn('cwletters',self.ids(area,kind,1863))
        self.assertNotIn('cwletters',self.ids('US','military',1918))
        self.assertNotIn('cwletters',self.ids('CA','manuscript',1863))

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
        self.clock.return_value += 60
        get.return_value=200
        self.assertEqual(d.lookup(self.by_id['ca'],online=True)['http'],200)

    @patch('discovery.request')
    def test_zeros(self,get):
        get.return_value={'response':dict(numFound=0,docs=[])}
        self.assertEqual(d.lookup(self.by_id['ia'],'X',online=True)['status'],'unverified zero')
        for failure in [{},TimeoutError(),ValueError()]:
            self.clock.return_value += 3600
            get.side_effect=[failure]
            self.assertEqual(d.lookup(self.by_id['ia'],'Y',online=True)['status'],'unavailable')

    def test_installer_and_zip(self):
        z=ROOT/'downloads'/(SKILL.name+'.zip')
        files,_=check_update.unpack_package(z.read_bytes(),(ROOT/'VERSION').read_text().strip())
        self.assertIn('assets/sources.json',files)
        with tempfile.TemporaryDirectory() as tmp, ZipFile(z) as package:
            package.extractall(tmp)
            output=subprocess.check_output([sys.executable,'scripts/discovery.py','route','US-FL','census','--year','1945'],cwd=Path(tmp)/SKILL.name)
            self.assertEqual([r['id'] for r in json.loads(output)],['f45'])
            other=subprocess.check_output([sys.executable,'scripts/discovery.py','route','US-FL',
                                           'census','--year','1945','--all','--skip','f45'],
                                          cwd=Path(tmp)/SKILL.name)
            self.assertGreater(len(json.loads(other)),1)
            self.assertNotIn('f45',[r['id'] for r in json.loads(other)])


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
