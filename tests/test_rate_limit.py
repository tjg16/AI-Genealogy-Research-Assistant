import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from email.utils import formatdate
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

SCRIPTS = Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant/scripts'
sys.path.insert(0,str(SCRIPTS))
import discovery
import rate_limit as rate


class RateLimits(unittest.TestCase):
    rows = {r['id']:r for r in json.loads(discovery.CATALOG.read_text())}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, LOCALAPPDATA=tmp.name, XDG_STATE_HOME=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        clock = patch('rate_limit.time.time',return_value=1700000000)
        self.now = clock.start()
        self.addCleanup(clock.stop)

    def cli(self,*args,code=0):
        p=subprocess.run([sys.executable,str(SCRIPTS/'rate_limit.py'),*args],
                         text=True,capture_output=True)
        self.assertEqual(p.returncode,code,p.stderr)
        return json.loads(p.stdout) if p.stdout else None

    def test_catalog_and_defaults(self):
        for row in self.rows.values():
            host = rate.provider(urlsplit(row['url']).hostname)
            self.assertEqual(rate.reserve(host)['status'],'ready')
        self.assertEqual(rate.defaults('archives.gov'),(10,100))
        self.assertEqual(rate.defaults('familysearch.org'),(15,80))
        self.assertEqual(rate.defaults('ancestry.com'),(20,60))
        self.assertEqual(rate.defaults('newspaperfinder.com'),(15,80))
        self.assertEqual(rate.defaults('example.org'),(20,50))
        self.assertEqual(rate.provider('www.floridamemory.com'),rate.provider('floridamemory.com'))

    def test_atomic_and_independent(self):
        with ThreadPoolExecutor(8) as pool:
            results=list(pool.map(lambda i:rate.reserve('catalog.archives.gov',str(i)),range(8)))
        self.assertEqual(sum(r['status']=='reserved' for r in results),1)
        self.assertEqual(rate.reserve('1950census.archives.gov','test')['status'],'busy')
        self.assertEqual(rate.reserve('archive.org','test')['status'],'reserved')
        with self.assertRaises(ValueError):
            rate.finish('archives.gov','wrong','ok')

    def test_cross_process_browser(self):
        self.cli('limits','fs','30','2')
        self.cli('limits','fs','1','1000',code=2)
        self.assertEqual(self.cli('status','full')['hourly'],2)
        ticket=self.cli('start','fs','Q1-P2')
        self.assertEqual(self.cli('start','full','Q2',code=2)['status'],'busy')
        self.cli('finish','fs',ticket['token'],'captcha')
        self.assertEqual(self.cli('checkpoint','fs','Q1-P2')['status'],'captcha')
        self.assertEqual(self.cli('status','full')['status'],'held')
        self.cli('resume','fs',code=2)
        self.assertEqual(self.cli('resume','fs','--access-confirmed')['status'],'cooldown')

    def test_hour_boundary_and_spacing(self):
        self.cli('limits','fs','15','2')
        for i in range(2):
            ticket=rate.reserve('familysearch.org',str(i))
            self.now.return_value+=20
            rate.finish('familysearch.org',ticket['token'],'ok')
            self.now.return_value+=14
            self.assertEqual(rate.reserve('familysearch.org')['status'],'cooldown')
            self.now.return_value+=1
        self.now.return_value=1700003599
        self.assertEqual(rate.reserve('familysearch.org')['status'],'cooldown')
        self.now.return_value+=1
        self.assertEqual(rate.reserve('familysearch.org')['status'],'ready')

    @patch('discovery.request')
    def test_duplicates_expiry_and_page(self,request):
        request.return_value={'results':[],'pagination':{'total':0}}
        def search(page):
            return discovery.lookup(self.rows['ca'],'fictional township',page,True)['status']
        self.assertEqual(search(1),'unverified zero')
        self.assertEqual(search(2),'cooldown')
        self.now.return_value+=15
        self.assertEqual(search(1),'duplicate')
        self.assertEqual(search(2),'unverified zero')
        self.now.return_value+=86400
        self.assertEqual(search(1),'unverified zero')
        self.assertEqual(request.call_count,3)
        self.assertNotIn(b'fictional township',rate.database().read_bytes())

    @patch('discovery.request')
    def test_retry_after(self,request):
        for code,header,seconds in [(429,'3600',3600),(429,'bad',1800),(503,'2',900),
                                    (503,formatdate(self.now.return_value+10000,usegmt=True),3700)]:
            request.side_effect=HTTPError('https://archive.org',code,'wait',{'Retry-After':header},None)
            result=discovery.lookup(self.rows['ia'],'fictional',online=True)
            self.assertEqual(result['rate']['retry'],rate.stamp(self.now.return_value+seconds))
            self.assertEqual(discovery.lookup(self.rows['ia'],online=True)['status'],'cooldown')
            self.now.return_value+=seconds
        self.assertEqual(request.call_count,4)

    @patch('discovery.request')
    def test_timeout_and_holds(self,request):
        for seconds in (120,240,480):
            request.side_effect=URLError(TimeoutError())
            result=discovery.lookup(self.rows['ia'],online=True)
            self.assertEqual(result['rate']['retry'],rate.stamp(self.now.return_value+seconds))
            self.now.return_value+=seconds
        request.side_effect=HTTPError('https://archive.org',403,'restricted',{},None)
        self.assertEqual(discovery.lookup(self.rows['ia'],online=True)['rate']['status'],'held')
        self.now.return_value+=86400
        self.assertEqual(discovery.lookup(self.rows['ia'],online=True)['status'],'held')
        self.assertEqual(request.call_count,4)

    @patch('discovery.request')
    def test_offline_and_shared_browser(self,request):
        discovery.lookup(self.rows['ca'],'fictional')
        self.assertFalse(rate.database().exists())
        ticket=rate.reserve('loc.gov','browser:Q2')
        self.assertEqual(discovery.lookup(self.rows['ca'],'fictional',online=True)['status'],'busy')
        rate.finish('loc.gov',ticket['token'],'interrupted')
        self.assertEqual(discovery.lookup(self.rows['ca'],online=True)['status'],'cooldown')
        request.assert_not_called()

    @patch('discovery.http.build_opener')
    def test_challenge_page(self,opener):
        response=opener.return_value.open.return_value.__enter__.return_value
        response.status=200
        response.read.return_value=b'<html>Verify you are human</html>'
        result=discovery.lookup(self.rows['ia'],'fictional',online=True)
        self.assertEqual(result['rate']['outcome'],'captcha')
        self.assertEqual(discovery.lookup(self.rows['ia'],online=True)['status'],'held')
        opener.return_value.open.assert_called_once()
