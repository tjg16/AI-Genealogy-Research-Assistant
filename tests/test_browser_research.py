import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant/scripts'
sys.path.insert(0,str(SCRIPTS))
import browser_research as br
import rate_limit as rate


def plan(*sources):
    return br.plan([dict(key=f'Q{i}',source=s) for i,s in enumerate(sources)])


class BrowserTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ,LOCALAPPDATA=tmp.name,XDG_STATE_HOME=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def test_offline_without_dependencies(self):
        result=subprocess.run([sys.executable,'-S',str(SCRIPTS/'browser_research.py')],
                              input='[{"key":"Q1","source":"fs"}]',text=True,capture_output=True,check=True)
        self.assertEqual(json.loads(result.stdout)['status'],'offline plan')
        self.assertFalse(rate.database().exists())
        for bad in ('http://example.org','https://user@host.org/','https://example.org/?token=x',
                    'https://example.org:4444/','file:///path','https://foo.org\\@example.org'):
            with self.assertRaises(ValueError):
                plan('fs',bad)
        for row in json.loads(rate.CATALOG.read_text()):
            self.assertEqual(plan(row['id'])['Q0'][0],rate.provider(br.urlsplit(row['url']).hostname))

    def test_manual_newspapers_do_not_open_or_consume_slots(self):
        visits=plan('panews','https://nyshistoricnewspapers.org/search','cathnews','fulton')
        results=list(br.run(visits,lambda _:self.fail('manual site opened')))
        self.assertEqual([r['status'] for r in results],['manual']*4)
        self.assertFalse(rate.database().exists())

    def test_newspaper_directories_share_one_provider(self):
        results=list(br.run(plan('hunt','huntlabor','huntblack'),lambda _:dict(outcome='ok'),wait=0))
        self.assertEqual([r['status'] for r in results],['recorded','cooldown','cooldown'])
        self.assertEqual(rate.reserve('www.theancestorhunt.com')['used'],1)

    def test_ready_provider_first_then_resume(self):
        now=[1700000000.]
        with patch('rate_limit.time.time',side_effect=lambda:now[0]),patch('browser_research.time.sleep') as sleep:
            sleep.side_effect=lambda delay:now.__setitem__(0,now[0]+delay)
            def navigate(address):
                host=br.urlsplit(address).hostname
                self.assertEqual(rate.reserve(host)['status'],'busy')
                return dict(outcome='ok')
            result=list(br.run(plan('fs','full','ia'),navigate))
            self.assertEqual([r['key'] for r in result],['Q0','Q2','Q1'])
            sleep.assert_called_once_with(15)
            self.assertEqual(rate.checkpoint('familysearch.org','Q1')['status'],'ok')
            now[0]+=30
            again=br.plan([dict(key='another',source='fs')])
            self.assertEqual(list(br.run(again,lambda _:self.fail()))[0]['status'],'duplicate')

    def test_timeout_and_budget(self):
        results=list(br.run(plan('ca','dir'),lambda _:dict(outcome='ok'),wait=0))
        self.assertEqual(results[1]['status'],'cooldown')
        def slow(_):
            raise TimeoutError()
        self.assertEqual(list(br.run(plan('ia'),slow))[0]['outcome'],'timeout')
        self.assertEqual(rate.reserve('archive.org')['reason'],'provider')

    def test_server_signals_do_not_retry(self):
        with patch('browser_research.time.sleep') as sleep:
            results=list(br.run(plan('fs','full','ia'),lambda _:dict(outcome='429',retry='4000')))
            self.assertEqual(results[1]['status'],'deferred')
            self.assertGreaterEqual(br.datetime.fromisoformat(results[0]['retry']).timestamp()-br.time.time(),3990)
            self.assertEqual(list(br.run(plan('fs'),lambda _:self.fail()))[0]['reason'],'provider')
            sleep.assert_not_called()

    def test_handoff_and_interrupt(self):
        results=list(br.run(plan('fs','full','ia'),lambda _:dict(outcome='captcha')))
        self.assertEqual([r['status'] for r in results],['held','deferred','held'])
        self.assertEqual(rate.reserve('familysearch.org')['reason'],'captcha')
        def stop(_):
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            list(br.run(plan('ca'),stop))
        self.assertEqual(rate.checkpoint('loc.gov','Q0')['status'],'interrupted')

    def test_existing_database(self):
        path=rate.database()
        path.parent.mkdir(parents=True)
        db=sqlite3.connect(path)
        db.execute('CREATE TABLE requests(token TEXT PRIMARY KEY,host TEXT,fingerprint TEXT,started REAL,ended REAL,outcome TEXT)')
        db.execute("INSERT INTO requests VALUES('token','loc.gov','fingerprint',1,NULL,NULL)")
        db.commit()
        db.close()
        result=list(br.run(plan('ca'),lambda _:self.fail()))[0]
        self.assertEqual(result['status'],'busy')
        self.assertNotIn('active',result)
        rate.finish('loc.gov','token','interrupted')

    def test_private_inputs_and_detection(self):
        result=list(br.run(plan('https://example.org/fictional-page?q=fictional-query'),lambda _:dict(outcome='login')))
        self.assertNotIn('fictional',str(result))
        self.assertNotIn(b'fictional',rate.database().read_bytes())
        for code,body,expected in [(200,'Too many requests','429'),(401,'','login'),(200,'Verify you are human','captcha'),
                                   (403,'','403'),(503,'','503'),(200,'','failed'),(200,'Example','ok')]:
            self.assertEqual(br.classify(code,body),expected)

    @unittest.skipUnless(os.environ.get('GENEALOGY_BROWSER_TEST')=='1','optional local Chromium smoke test')
    def test_local_browser(self):
        from playwright.sync_api import sync_playwright
        paths=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):
                pass
            def do_GET(self):
                paths.append(self.path)
                self.send_response({'/retry':429,'/redirect':302}.get(self.path,200))
                self.send_header('Content-Type','text/html')
                if self.path=='/redirect':
                    self.send_header('Location','/unexpected')
                if self.path=='/retry':
                    self.send_header('Retry-After','7200')
                self.end_headers()
                self.wfile.write(b'<input type=password>' if self.path=='/login' else
                                 b'<title>Fixture</title>Example<img src="/unexpected">')
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.shutdown)
        with sync_playwright() as driver:
            browser=driver.chromium.launch(channel='chrome',headless=True)
            try:
                page=browser.new_page()
                def fake_site(route):
                    if route.request.url.endswith('/next'):
                        route.fulfill(status=429,headers={'Retry-After':'4800'},body='Slow down')
                    else:
                        route.fulfill(content_type='text/html',body='<a href="/next">Next</a>')
                page.route('**/*',fake_site)
                page.goto('https://archive.example/start')
                def click(tab):
                    self.assertEqual(rate.reserve('archive.example')['status'],'busy')
                    tab.get_by_text('Next').click()
                    tab.wait_for_url('**/next',timeout=3000)
                result=br.page_action(page,'SITE1',click)
                self.assertEqual(result['outcome'],'429')
                self.assertGreater(br.datetime.fromisoformat(result['retry']).timestamp()-br.time.time(),4790)
                self.assertEqual(br.page_action(page,'SITE2',lambda _:self.fail())['status'],'cooldown')
                page.close()
                login=browser.new_page()
                login.route('**/*',lambda route:route.fulfill(content_type='text/html',body='<input type=password>'))
                login.goto('https://login.example/start')
                result=br.page_action(login,'LOGIN',lambda _:self.fail('No action on a login screen'))
                self.assertEqual(result['outcome'],'login')
                self.assertEqual(result['status'],'held')
                login.close()
                for path,expected in [('/read','ok'),('/retry','429'),('/redirect','failed'),('/login','login')]:
                    result=br.visit(browser,f'http://127.0.0.1:{server.server_port}'+path,True)
                    self.assertEqual(result['outcome'],expected,result)
                    if path=='/read':
                        self.assertIn('Example',result['text'])
                    if path=='/retry':
                        self.assertEqual(result['retry'],'7200')
            finally:
                browser.close()
        self.assertEqual(paths,['/read','/retry','/redirect','/login'])
