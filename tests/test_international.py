import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import io

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant/scripts'))
import build_atlas as atlas

def feature(name,first,last):
    ring=[[6,47],[9,47],[9,50],[6,50],[6,47]]
    return dict(properties=dict(cntry_name=name,gwsyear=first,gwsmonth=1,gwsday=1,
                gweyear=last,gwemonth=12,gweday=31),geometry=dict(type='Polygon',coordinates=[ring]))

class AutomaticBoundaries(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.file=self.root/'case.json'
        self.site=dict(place='Example',date='1910',lat=48.58,lon=7.75)
        self.data=dict(people=[dict(id='A',residences=[self.site])],
            families=[dict(id='F',husband='A',events=[dict(self.site,tag='MARR',date='1925')])],
            research=dict(overlays=[dict(title='Manual',source='Test',start=1900,end=1930,lines=[[[6,48],[7,49]]])]))
        self.raw=json.dumps(dict(features=[feature('First',1900,1918),feature('Second',1919,1930)])).encode()
        patcher=patch.dict(atlas.DATASETS,{'2.0':hashlib.sha256(self.raw).hexdigest()})
        patcher.start()
        self.addCleanup(patcher.stop)
    def build(self,mode='auto'):
        self.file.write_text(json.dumps(self.data))
        result=atlas.refresh(self.file,self.root,mode)
        self.assertEqual(json.loads(self.file.read_text()),self.data)
        return result['boundaries'],(self.root/'FamilyTree.html').read_text()
    @patch('build_atlas.urlopen')
    def test_once_then_offline(self,fetch):
        url=atlas.PROVIDER+'CShapes-2.0.geojson'
        response=io.BytesIO(self.raw)
        response.geturl=lambda:url
        fetch.return_value=response
        stats,html=self.build()
        self.assertEqual(stats['matched'],2)
        self.assertIn('CShapes 2.0 · First',html)
        self.assertIn('CShapes 2.0 · Second',html)
        self.assertIn('"title":"Manual"',html)
        self.assertEqual(self.build('cache')[0]['sources']['2.0'],'cached')
        fetch.assert_called_once_with(url,timeout=25)
    @patch('build_atlas.urlopen')
    def test_off(self,fetch):
        stats,html=self.build('off')
        self.assertEqual(stats['layers'],0)
        self.assertNotIn('"_border"',html)
        fetch.assert_not_called()
    @patch('build_atlas.urlopen')
    def test_fail_closed(self,fetch):
        fetch.side_effect=OSError('offline')
        stats,html=self.build()
        self.assertEqual(stats['unmatched'],2)
        self.assertIn('Historical download unavailable',html)
        folder=self.root/'BoundaryCache'
        folder.mkdir(exist_ok=True)
        (folder/'CShapes-2.0.geojson').write_bytes(b'invalid')
        self.assertIn('checksum mismatch',self.build()[0]['sources']['2.0'])
        self.assertEqual(fetch.call_count,1)
    @patch('build_atlas.urlopen')
    def test_uncertain_and_unsupported(self,fetch):
        self.site['date']='ABT 1905'
        self.data['families'][0]['events'][0]['date']='1700'
        result,_=self.build()
        self.assertEqual((result['undated'],result['outside_coverage']),(1,1))
        fetch.assert_not_called()
    def test_end_of_period(self):
        self.assertEqual(atlas.event_day('FEB 1900'),19000228)
        self.assertEqual(atlas.event_day('29 FEB 1900'),0)
        self.assertEqual(atlas.event_day('1940'),19401231)
        self.assertEqual(atlas.event_day('8 MAY 1945'),19450508)
    @patch('build_atlas.urlopen')
    def test_us_only(self,fetch):
        self.data['families']=[]
        self.site.update(lat=30.76,lon=-86.57)
        self.assertFalse(self.build()[0]['sources'])
        fetch.assert_not_called()
