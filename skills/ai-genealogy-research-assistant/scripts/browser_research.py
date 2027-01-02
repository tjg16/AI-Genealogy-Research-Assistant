"""Pace a bounded set of independent public browser visits. Read a JSON array from stdin."""
import argparse
from datetime import datetime
import json
import math
import re
import sqlite3
import sys
import time
from urllib.parse import parse_qsl, urlsplit

import rate_limit as rate


def plan(tasks):
    sources = {r['id']:r['url'] for r in json.loads(rate.CATALOG.read_text(encoding='utf8'))}
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 20:
        raise ValueError('Supply 1 to 20 independent visits')
    visits = {}
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {'key','source'}:
            raise ValueError('Each visit needs just key and source')
        key, source = task['key'], task['source']
        if not isinstance(key,str) or not re.fullmatch('[A-Za-z0-9_-]{1,80}', key) or key in visits:
            raise ValueError('Use unique opaque task keys')
        if not isinstance(source,str) or re.search(r'[\s\\\x00-\x1f]', source):
            raise ValueError('Use a catalog ID or a public HTTPS URL')
        address = sources.get(source,source)
        parts = urlsplit(address)
        if (parts.scheme != 'https' or not parts.hostname or parts.netloc.lower() != parts.hostname
                or any(re.search(r'token|auth|secret|session|password|signature|api[_-]?key|cookie', k, re.I)
                       for k,_ in parse_qsl(parts.query,keep_blank_values=True))):
            raise ValueError('Only public HTTPS pages without credentials, ports or session parameters')
        host = rate.provider(parts.hostname)
        visits[key] = (host, address)
    return visits


def classify(status, text, password=False, challenge=False):
    if status in (429,503):
        return str(status)
    sample = ' '.join(text.lower().split())[:2000]
    if challenge or any(s in sample for s in ('verify you are human','verify you are a human',
                                              'complete the captcha','checking your browser')):
        return 'captcha'
    if status == 401 or password or any(s in sample for s in
                                       ('session has expired','sign in to continue','login required')):
        return 'login'
    if status == 403 or 'access denied' in sample:
        return '403'
    if 'too many requests' in sample or 'rate limit exceeded' in sample:
        return '429'
    if status in (408,504):
        return 'timeout'
    return 'ok' if 200 <= status < 300 and text.strip() else 'failed'


def inspect_page(page, status):
    text = page.locator('body').inner_text(timeout=4000)
    outcome = classify(status, text, page.locator('input[type=password]:visible').count(),
                       page.locator('iframe[src*="captcha"], .g-recaptcha, .h-captcha').count())
    return outcome, text


def visit(browser, address, read=False):
    """Render one public GET. Block automatic redirects, popups and extra page traffic."""
    from playwright.sync_api import Error, TimeoutError as BrowserTimeout
    context = browser.new_context(java_script_enabled=False, service_workers='block', accept_downloads=False)
    seen = {}
    try:
        page = context.new_page()

        def intercept(route):
            req = route.request
            if seen or req.resource_type != 'document' or req.method != 'GET' or req.frame != page.main_frame:
                route.abort()
                return
            seen['started'] = True
            try:
                response = route.fetch(max_redirects=0, max_retries=0, timeout=25000)
                seen.update(http=response.status, retry=response.headers.get('retry-after'))
                if 300 <= response.status < 400:
                    route.fulfill(status=200, body='Redirect requires review')
                else:
                    route.fulfill(response=response)
            except Error as exc:
                seen['error'] = 'timeout' if 'timeout' in str(exc).lower() else 'failed'
                route.abort()

        context.route('**/*',intercept)
        page.goto(address,wait_until='domcontentloaded',timeout=30000)
        if 'error' in seen or 'http' not in seen:
            return dict(outcome=seen.get('error','failed'))
        status = seen['http']
        outcome, text = inspect_page(page, status)
        result = dict(outcome=outcome, http=status, retry=seen['retry'])
        if read and outcome == 'ok':
            result.update(title=page.title(), text=text[:16000], truncated=len(text)>16000)
        return result
    except Error as exc:
        status = seen.get('http',0)
        fallback = 'timeout' if isinstance(exc,BrowserTimeout) else 'failed'
        return dict(outcome=classify(status,'') if status >= 400 else seen.get('error',fallback),
                    http=status, retry=seen.get('retry'))
    finally:
        context.close()


def page_action(page, key, action, wait=60):
    """Pace one same-provider action in a host's already authorized Playwright tab.

    The callback must perform just one action and wait for its visible result.
    Use separate reservations for other providers. Never automate authentication.
    """
    from playwright.sync_api import Error, TimeoutError as BrowserTimeout
    visits = plan([{'key':key,'source':page.url}])
    host = visits[key][0]

    def perform(_):
        signals = []

        def observe(response):
            if response.request.resource_type not in ('document','fetch','xhr'):
                return
            domain = urlsplit(response.url).hostname
            if domain and (domain == host or domain.endswith('.'+host) or
                           rate.ALIASES.get(domain) == host):
                signals.append((response.status,response.headers.get('retry-after')))

        page.on('response',observe)
        try:
            previous, _text = inspect_page(page, 200)
            if previous in ('login','captcha','403','429'):
                return dict(outcome=previous)
            action(page)
            if rate.provider(urlsplit(page.url).hostname or '') != host:
                outcome = 'failed'
            else:
                outcome, _text = inspect_page(page, 200)
        except (BrowserTimeout,TimeoutError):
            outcome = 'timeout'
        except (Error,ValueError):
            outcome = 'failed'
        finally:
            page.remove_listener('response',observe)
        if signals:
            # Keep any manual hold and the longest applicable server delay.
            now = time.time()
            until = max(rate.retry_after(header,now) for _,header in signals)
            for status,_ in signals:
                if status in (429,503):
                    until = max(until,now+(1800 if status == 429 else 900))
            for code in (403,401,429,503,408,504):
                if any(status == code for status,_ in signals):
                    if outcome not in ('captcha','login'):
                        outcome = classify(code,'')
                    break
            else:
                if outcome=='ok' and any(status >= 400 for status,_ in signals):
                    outcome = 'failed'
            return dict(outcome=outcome,retry=max(0,math.ceil(until-now)))
        return dict(outcome=outcome)

    # Different searches can share a single page URL. Deduplicate by action key.
    return next(run(visits,perform,wait,by_address=False))


def run(visits, navigate, wait=60, *, by_address=True):
    """Yield each checkpoint immediately. Only ordinary pacing can delay a pending visit."""
    if not 0 <= wait <= 300:
        raise ValueError('Use a wait between 0 and 300 seconds')
    manual = {rate.provider(urlsplit(row['url']).hostname)
              for row in json.loads(rate.CATALOG.read_text(encoding='utf8'))
              if row['method'] == 'manual'}
    pending = visits.copy()
    blocked = set()
    while pending:
        delays = {}
        for key,(host,address) in list(pending.items()):
            if host in manual:
                del pending[key]
                yield dict(key=key,provider=host,status='manual')
                continue
            if host in blocked:
                del pending[key]
                yield dict(key=key,provider=host,status='deferred')
                continue
            slot = rate.reserve(host,'browser:'+key,target=address.split('#')[0] if by_address else None)
            if slot['status']=='cooldown' and slot['reason']=='pacing':
                delays[key] = slot
                continue
            del pending[key]
            if slot['status'] != 'reserved':
                slot.pop('active',None)
                yield dict(key=key,**slot)
                continue
            response = dict(outcome='interrupted')
            try:
                response = navigate(address)
            except TimeoutError:
                response = dict(outcome='timeout')
            finally:
                state = rate.finish(host,slot['token'],response['outcome'],response.get('retry'))
            if response['outcome'] != 'ok':
                blocked.add(host)
            yield dict(key=key,**state,**{k:response[k] for k in ('http','title','text','truncated') if k in response})
        if not delays:
            break
        delay = max(0, min(datetime.fromisoformat(s['retry']).timestamp() for s in delays.values())-time.time())
        if delay > wait:
            for key,slot in delays.items():
                yield dict(key=key,**slot)
            break
        time.sleep(delay)
        wait -= delay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--online',action='store_true',help='Run authorized public browser visits')
    parser.add_argument('--read',action='store_true',help='Return bounded public page text to stdout')
    parser.add_argument('--wait',type=int,default=60,help='Total seconds for ordinary pacing, 0 to 300')
    parser.add_argument('--chrome',action='store_true',help='Use installed Chrome instead of Playwright Chromium')
    args = parser.parse_args()
    if not 0 <= args.wait <= 300:
        parser.error('Use a wait between 0 and 300 seconds')
    try:
        visits = plan(json.load(sys.stdin))
        if not args.online:
            for key,(host,_) in visits.items():
                print(json.dumps(dict(key=key,provider=host,status='offline plan')))
            return
        try:
            from playwright.sync_api import sync_playwright, Error
        except ImportError:
            parser.error('Playwright is unavailable. Use the browser fallback in AUTOMATION.md.')
        incomplete = False
        try:
            with sync_playwright() as driver:
                browser = driver.chromium.launch(headless=False, channel='chrome' if args.chrome else None)
                for item in run(visits,lambda address:visit(browser,address,args.read),args.wait):
                    print(json.dumps(item),flush=True)
                    if item.get('outcome') != 'ok' and item['status'] != 'duplicate':
                        incomplete = True
                browser.close()
        except Error:
            parser.error('Browser unavailable or closed. Check local checkpoints and use the browser fallback.')
        if incomplete:
            raise SystemExit(2)
    except (ValueError, OSError, OverflowError, sqlite3.Error):
        parser.error('Invalid plan or local state error. Check input and reservations before continuing.')


if __name__ == '__main__':
    main()
