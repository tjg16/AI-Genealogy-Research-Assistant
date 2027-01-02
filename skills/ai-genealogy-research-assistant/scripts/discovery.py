"""Route a question locally. Only search and check with --online send requests."""
import argparse
import datetime
import json
import re
import sqlite3
import rate_limit
import urllib.parse as url
import urllib.request as http
from pathlib import Path
from urllib.error import HTTPError

CATALOG = Path(__file__).resolve().parents[1] / 'assets/sources.json'


def route(rows, area, kind, year=None, county='', *, skip=(), single=False):
    area = area.upper()
    if not re.fullmatch('[A-Z]{2}(-[A-Z0-9]{1,4})?', area):
        raise ValueError('Use country or subdivision codes such as US-FL')
    if not any(kind in r['types'] for r in rows):
        raise ValueError('Unknown record type. Use list for available types.')
    county = re.sub(r' county$', '', county.strip().casefold())
    def eligible(r):
        if r['id'] in skip or kind not in r['types']:
            return False
        if not any(a == '*' or area == a or area.startswith(a+'-') for a in r['areas']):
            return False
        if r['county'] and (county or single) and county != r['county'].casefold():
            return False
        if single and (r['access'] in ('subscription', 'mixed') or (r['years'] and year is None)):
            return False
        return year is None or not r['years'] or any(
            start <= year <= end for start, end in [r['years'], *r.get('additional_years', [])])
    def priority(r):
        spans = [r['years'], *r.get('additional_years', [])]
        width = min((end-start for start,end in spans if year is None or start <= year <= end),
                    default=float('inf')) if r['years'] else float('inf')
        # Prefer direct newspaper holdings. Preserve catalog order for equivalent archives.
        direct = kind in ('newspaper','obituary') and 'newspaper' in r['types'] and (
            r['method'] in ('images','manual','api'))
        return (r['access'] in ('subscription', 'mixed'), bool(r['county'] and not county),
                not bool(r['county']), not direct, area not in r['areas'], '*' in r['areas'],
                width, r['method'] == 'directory', '' if direct else r['id'])
    matches = sorted(filter(eligible, rows), key=priority)
    if single:
        matches = matches[:1]
    return [dict(r, confirm_county=bool(r['county'] and not county)) for r in matches]


class AccessChallenge(ValueError):
    pass


class NoRedirect(http.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(address, probe=False):
    req = http.Request(address, method='HEAD' if probe else 'GET',
                       headers={'User-Agent': 'GenealogyResearchAssistant/5.5 (catalog lookup)'})
    with http.build_opener(NoRedirect).open(req, timeout=12) as response:
        if response.status != 200:
            raise ValueError('Unexpected status')
        if probe:
            return response.status
        raw = response.read(4000001)
        if len(raw) > 4000000:
            raise ValueError('Response too large')
        sample = raw[:65536].lstrip().lower()
        if sample.startswith(b'<'):
            if any(word in sample for word in (b'captcha', b'verify you are human', b'just a moment')):
                raise AccessChallenge('captcha')
            if b'type="password"' in sample or b"type='password'" in sample:
                raise AccessChallenge('login')
        return json.loads(raw)


def lookup(row, query=None, page=1, online=False):
    key = row['id']
    address = row['url']
    if query is not None:
        if not query.strip() or len(query) > 250 or not 1 <= page <= 100:
            raise ValueError('Supply a short public query and page 1–100')
        if key == 'ca':
            params = dict(q=query, fo='json', c=10, sp=page, at='results,pagination')
        elif key == 'ia':
            params = {'q': '('+query+') AND mediatype:texts', 'fl[]': ['identifier','title'],
                      'output': 'json', 'rows': 10, 'page': page}
        else:
            raise ValueError('Use the browser for this collection')
        address += '?' + url.urlencode(params, doseq=True)
    if not online:
        return dict(status='offline plan', url=address)
    if row.get('method') == 'manual':
        return dict(id=key, status='manual', reason='Review access in the authorized browser')
    host = url.urlsplit(address).hostname
    work = 'check:'+key if query is None else f'search:{key}:{page}:'+' '.join(query.split())
    reservation = rate_limit.reserve(host, work)
    if reservation['status'] != 'reserved':
        return dict(reservation, id=key, page=page)
    outcome, retry = 'interrupted', None
    try:
        result = fetch(key, address, query, page)
        outcome = 'ok'
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        code = getattr(exc,'code',None)
        retry = (getattr(exc,'headers',None) or {}).get('Retry-After')
        if isinstance(exc, HTTPError):
            exc.close()
        outcome = {401:'login',403:'403',429:'429',503:'503',408:'timeout',504:'timeout'}.get(code,'failed')
        if isinstance(exc, AccessChallenge):
            outcome = str(exc)
        if isinstance(getattr(exc,'reason',exc), TimeoutError):
            outcome = 'timeout'
        result = dict(id=key, status='unavailable', page=page, reason=type(exc).__name__, http=code)
    finally:
        state = rate_limit.finish(host,reservation['token'],outcome,retry)
    return dict(result, rate=state)


def fetch(key, address, query, page):
    result = dict(id=key, checked=datetime.datetime.now(datetime.timezone.utc).isoformat(), url=address)
    data = request(address, query is None)
    if query is None:
        return dict(result, status='homepage responded', http=data)
    if key == 'ca':
        records, total = data['results'], data['pagination']['total']
    else:
        records, total = data['response']['docs'], data['response']['numFound']
    if not isinstance(records, list) or type(total) is not int or total < len(records):
        raise ValueError('Unexpected result shape')
    hits = []
    for item in records[:10]:
        link = item['url'] if key == 'ca' else 'https://archive.org/details/'+url.quote(item['identifier'],safe='')
        if url.urlsplit(link).hostname not in {'www.loc.gov','loc.gov','archive.org'} or not link.startswith('https://'):
            raise ValueError('Unexpected locator')
        hits.append(dict(title=item.get('title'), url=link))
    return dict(result, page=page, total=total, leads=hits,
                status='inspect originals' if hits else 'unverified zero' if not total else 'empty page')


def main():
    rows = json.loads(CATALOG.read_text(encoding='utf8'))
    sources = {r['id']:r for r in rows}
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('list')
    plan = sub.add_parser('route')
    plan.add_argument('area')
    plan.add_argument('kind')
    plan.add_argument('--year',type=int)
    plan.add_argument('--county',default='')
    plan.add_argument('--all', action='store_true', help='Show all possible leads for offline review')
    plan.add_argument('--skip', action='append', choices=sorted(sources), default=[],
                      help='Exclude a previously covered source ID. Repeat for more IDs.')
    for action in ['check','search']:
        tool = sub.add_parser(action)
        tool.add_argument('id', choices=sorted(sources) if action=='check' else ['ca','ia'])
        tool.add_argument('--online', action='store_true', help='Send only public, authorized terms')
        if action == 'search':
            tool.add_argument('query')
            tool.add_argument('--page',type=int,default=1)
    args = parser.parse_args()
    try:
        if args.action == 'list':
            out = dict(types=sorted({k for r in rows for k in r['types']}), collections=rows)
        elif args.action == 'route':
            out = route(rows,args.area,args.kind,args.year,args.county,skip=args.skip,single=not args.all)
        else:
            out = lookup(sources[args.id],getattr(args,'query',None),getattr(args,'page',1),args.online)
    except (ValueError, OSError, sqlite3.Error, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(out,ensure_ascii=False,indent=2))
    if isinstance(out,dict) and out.get('status') in {'unavailable','busy','held','cooldown','duplicate','manual'}:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
