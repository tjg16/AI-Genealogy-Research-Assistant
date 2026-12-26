"""Offline, project-local research journal and reviewed Atlas changes. Python 3.9+."""
from collections import defaultdict
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone, timedelta
from graphlib import TopologicalSorter
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import tempfile

from . import workflow
from .build_atlas import prepare, require, unique, valid_id, SSN


def encode(value):
    text = json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)
    # Hashes can contain runs of nine digits. Only exempt exact digest fields.
    checked = re.sub(r'"(?:base|approved|digest)": "[a-f0-9]{64}"', '', text)
    require(not SSN.search(checked), 'Possible sensitive identifier. Review input privately.')
    return (text + '\n').encode()


def read(path, *, website=False):
    require(path.is_file() and not path.is_symlink(), 'Expected a regular JSON file')
    data = json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)
    require(isinstance(data, dict), 'Expected JSON object')
    if website:
        from .locked import redact
        data = redact(data)
    encode(data)
    return data


def required(row, keys):
    for key in keys.split():
        require(isinstance(row.get(key), str) and row[key].strip(), 'Missing text field ' + key)


def norm(value):
    return ' '.join(value.casefold().split())


def timestamp(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    require(t.tzinfo is not None, 'Include the time zone')
    return t.astimezone(timezone.utc)


@contextmanager
def writer(root):
    lock = root / '.case-writer'
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError:
        raise ValueError('Writer busy. Check the active session before recovering a stale lock.')
    try:
        yield
    finally:
        lock.rmdir()


def replace(path, payload, before):
    """Stage and verify on the same volume. Reject stale revisions before replacement."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        stage = Path(stream.name)
        try:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            stage.unlink(missing_ok=True)
            raise
    try:
        require(stage.read_bytes() == payload, 'Staging mismatch')
        require(not path.is_symlink() and (path.read_bytes() if path.exists() else None) == before,
                'Concurrent change. Reload before retrying.')
        os.replace(stage, path)
    finally:
        stage.unlink(missing_ok=True)


def signature(row):
    return tuple(norm(row.get(k, '')) for k in
                 ('portal', 'collection', 'query', 'scope', 'method', 'revision'))


def validate_search(row):
    required(row, 'portal collection query scope method result strategy')
    require(row['result'] in ('found', 'zero', 'partial', 'blocked'), 'Unknown search result')
    require(type(row.get('minutes')) is int and row['minutes'] >= 0, 'Specify minutes')
    if row['result'] == 'found':
        required(row, 'citation')
    valid_id(row['portal'])
    if row.get('negative'):
        require(row['result'] == 'zero' and row['method'] == 'visual'
                and row.get('complete') is True, 'Screening cannot establish exhaustive absence')
        required(row, 'pages survival expectation variants gaps')
        require(row['gaps'] == 'none', 'Resolve coverage gaps before negative review')


def estimate(anchors, year):
    require(type(year) is int and isinstance(anchors, list) and anchors, 'Need year and anchors')
    for a in anchors:
        required(a, 'locator')
        require(all(type(a[k]) is int and a[k] > 0 for k in ('frame', 'year')), 'Invalid anchor')
    points = sorted((a['frame'], a['year']) for a in anchors)
    for (f, y), (g, z) in zip(points, points[1:]):
        require(g > f and z > y, 'Split unordered runs or repeated years into separate ranges')
    for f, y in points:
        if year == y:
            return dict(frame=f, method='anchor', verify=True)
    for (f, y), (g, z) in zip(points, points[1:]):
        if y < year < z:
            return dict(frame=round(f+(g-f)*(year-y)/(z-y)), bracket=[f, g],
                        method='estimate', verify=True)
    raise ValueError('No bracketing anchors. Inspect another dated page.')


def active(state, now):
    return {k: v for k, v in state['claims'].items() if timestamp(v['until']) > now}


def latest(rows, kind):
    return {r['key']: r for r in rows if r['kind'] == kind}


def review(state, tasks, now, rank):
    rows = state['entries']
    portals = latest(rows, 'portal')
    exclusions = latest(rows, 'exclude')
    claims = active(state, now)
    seen = {signature(r): r['id'] for r in rows
            if r['kind'] == 'search' and r['result'] in ('found', 'zero')}
    planned = []
    task_ids = set()
    for item in tasks:
        required(item, 'task question collection query scope method portal access')
        key = valid_id(item['task'])
        require(key not in task_ids, 'Repeated task ID')
        task_ids.add(key)
        a = dict(item)
        a.pop('prior', None)
        if a['access'] == 'fee' or (a['access'] == 'subscription' and not a.get('entitled')):
            a['blocked'] = True
        site = portals.get(a['portal'])
        if site and site['status'] != 'available':
            due = site.get('retry') and timestamp(site['retry']) <= now
            a.update(blocked=True, hold='Recheck access' if due else site['status'])
        if a['task'] in claims:
            a.update(blocked=True, hold='Claimed until '+claims[a['task']]['until'])
        for e in exclusions.values():
            if (e['question'] == a['question'] and e['candidate'] == a.get('candidate')
                    and e['status'] == 'excluded'):
                a.update(blocked=True, hold='Excluded by '+e['id'])
        key = signature(a)
        if key in seen and not a.get('blocked'):
            a['prior'] = seen[key]
        elif not a.get('blocked'):
            seen[key] = a['task']
        planned.append(a)
    result = rank({'tasks': [a for a in planned if 'prior' not in a]})
    result['repeat'] = [a for a in planned if 'prior' in a]
    return result


def stats(rows):
    totals = {}
    for row in rows:
        if row['kind'] != 'search':
            continue
        group = totals.setdefault(row['question'], {})
        s = group.setdefault(row['strategy'], dict(attempts=0, minutes=0, hits=0, blocked=0, misses=0))
        s['attempts'] += 1
        s['minutes'] += row['minutes']
        s['hits'] += row['result'] == 'found'
        s['blocked'] += row['result'] == 'blocked'
        s['misses'] += row['result'] == 'zero'
        if s['misses'] >= 2 and not s['hits']:
            s['next'] = 'Try a different record series or an associate before repeating.'
    return totals


def record(state, item, now):
    row = deepcopy(item)
    entries = state['entries']
    required(row, 'id kind')
    valid_id(row['id'])
    require(all(r['id'] != row['id'] for r in entries), 'Duplicate entry')
    kind = row['kind']
    common = 'id kind question person surname location share next'
    allowed = {
        'portal': 'key status retry',
        'film': 'key series anchors',
        'search': 'portal collection query scope method result strategy minutes citation pages survival expectation variants gaps complete negative revision',
        'exclude': 'candidate reason citation status',
        'hypothesis': 'key claim rival test expected status citation observation',
        'fact': 'summary citation grade'}
    require(kind in allowed and set(row) <= set((common+' '+allowed[kind]).split()), 'Unexpected journal field')
    require(not re.search(r'(?i)(?:[?&](?:access_token|token|sessionid|signature|password)=|bearer +)', json.dumps(row)),
            'Remove session or credential details')
    for name, value in row.items():
        if name not in ('anchors','minutes','share','negative','complete'):
            required(row, name)
        elif name in ('share','negative','complete'):
            require(type(value) is bool, 'Use true or false')

    if kind == 'portal':
        required(row, 'key status')
        valid_id(row['key'])
        require(row['status'] in ('available', 'login', 'restricted', 'cooldown', 'offline'),
                'Unknown access state')
        if row.get('retry') or row['status'] == 'cooldown':
            require(timestamp(row['retry']) > now, 'Supply future retry time')
    elif kind == 'film':
        required(row, 'key series')
        require(all(set(a) == {'year','frame','locator'} for a in row['anchors']), 'Unexpected anchor field')
        estimate(row['anchors'], row['anchors'][0]['year'])
    else:
        required(row, 'question')
        if kind == 'search':
            validate_search(row)
        elif kind == 'exclude':
            required(row, 'candidate reason citation status')
            row['key'] = json.dumps([row['question'], row['candidate']])
            require(row['status'] in ('excluded','reopened'), 'Unknown identity decision')
        elif kind == 'hypothesis':
            required(row, 'key claim rival test expected status')
            require(row['status'] in ('open','supported','weakened','unresolved'), 'Unknown verdict')
            old = latest(entries, kind).get(row['key'])
            if old:
                require(old['question'] == row['question'], 'Hypothesis changed questions')
            if row['status'] != 'open':
                required(row, 'citation observation')
        elif kind == 'fact':
            required(row, 'summary citation grade')
        else:
            raise ValueError('Unknown entry kind')
    row['logged'] = now.isoformat()
    entries.append(row)
    return row['id']


def brief(rows, field, value):
    require(field in ('person','surname','location','question') and norm(value), 'Choose a brief scope')
    selected = [r for r in rows if r.get('share') is True and
                r['kind'] in ('fact','search','hypothesis','exclude') and
                norm(r.get(field, '')) == norm(value)]
    current = {r['id'] for k in ('hypothesis','exclude') for r in latest(rows, k).values()}
    selected = [r for r in selected if r['kind'] in ('fact','search') or r['id'] in current]
    require(selected, 'No matching entries reviewed for sharing')
    lines = ['# Research brief', '', 'Reviewed extracts only. Verify originals before changing the tree.',
             'Only the selected records are represented. A search miss alone cannot disprove a claim.']
    sections = {
        'fact': ('Findings and relationships', 'grade summary citation'),
        'search': ('Search coverage', 'collection scope method pages result citation gaps'),
        'exclude': ('Identity decisions', 'candidate status reason citation'),
        'hypothesis': ('Rival explanations and tests', 'claim rival test expected observation citation status')}
    for kind, (title, fields) in sections.items():
        matches = [r for r in selected if r['kind'] == kind]
        if matches:
            lines.extend(['', '## '+title])
        for r in matches:
            summary = ' | '.join(' '.join(r[k].split()) for k in
                                 ('id question '+fields+' next').split() if r.get(k))
            lines.append('- '+summary)
    output = '\n'.join(lines)+'\n'
    require(not SSN.search(output), 'Review possible identifier before sharing')
    return output


def audit(data, root):
    missing = prepare(deepcopy(data), root)
    graph = TopologicalSorter()
    for family in data.get('families', []):
        parents = [family[k] for k in ('husband','wife') if k in family]
        for child in family.get('children', []):
            if child.get('pedigree', 'BIRTH') == 'BIRTH':
                graph.add(child['person'], *parents)
    graph.prepare()
    for person in data['people']:
        dates = defaultdict(list)
        for event in person.get('events', []):
            match = re.fullmatch(r'(?:\d{1,2} [A-Z]{3} )?(\d{4})', event.get('date', ''))
            if match:
                dates[event['tag']].append(int(match[1]))
        if dates['BIRT'] and dates['DEAT']:
            require(max(dates['BIRT']) <= min(dates['DEAT']), 'Death precedes birth')
    return missing


def patch(root, request, checkpoint):
    target = root / 'Atlas.json'
    require(not target.is_symlink(), 'Linked atlas')
    before = target.read_bytes()
    base = hashlib.sha256(before).hexdigest()
    data = read(target)
    missing = audit(data, root)
    project = workflow.Project(data)
    if request['action'] == 'audit':
        return dict(base=base, missingMedia=missing, review=workflow.page(project.issues,request))
    require(base == request['base'], 'Stale tree revision')
    if request['action'] in ('advance','rewind'):
        required(request,'reason revision')
        proposal = workflow.dispatch(project, request)
        if not proposal['changes']:
            return dict(base=base,changed=[],skipped=proposal['skipped'])
        request = dict(request, changes=proposal['changes'], action='apply' if request.get('approved') else 'preview')
    required(request, 'reason')
    require(isinstance(request['changes'], list) and request['changes'], 'Empty patch')
    touched = set()
    for edit in request['changes']:
        group = edit['group']
        require(group in ('people','families','sources','media'), 'Invalid group')
        key = valid_id(edit['id'])
        require(key not in touched and edit['record']['id'] == key, 'Duplicate or changed ID')
        touched.add(key)
        rows = data.setdefault(group, [])
        index = next((i for i, row in enumerate(rows) if row['id'] == key), None)
        if edit['op'] == 'add':
            require(index is None, 'ID already present')
            rows.append(edit['record'])
        else:
            require(edit['op'] == 'replace' and index is not None, 'Missing replacement target')
            rows[index] = edit['record']
    require(request['revision'] != data.get('revision'), 'Use a fresh revision')
    data['revision'] = request['revision']
    required(request, 'revision')
    payload = encode(data)
    missing = audit(data, root)
    after = hashlib.sha256(payload).hexdigest()
    reviewed = workflow.Project(data)
    prior = {tuple(i.items()) for i in project.issues}
    issues = [i for i in reviewed.issues if tuple(i.items()) not in prior]
    affected = {link['owner'] for key in touched if key in project.records
                for link in project.impact(key)['links']}
    result = dict(base=base, proposed=after, changed=sorted(touched), missingMedia=missing,
                  newFindings=workflow.page(issues,request),reviewRelated=sorted(affected-touched))
    if request['action'] == 'apply':
        require(request.get('approved') == after, 'Review the exact preview digest first')
        require(checkpoint(target)['saved'] == base, 'Snapshot changed before backup')
        replace(target, payload, before)
        try:
            require(target.read_bytes() == payload, 'Commit verification failed')
            audit(read(target), root)
        except Exception:
            replace(target, before, payload)
            raise
        result['committed'] = True
    return result


def run(path, rank, checkpoint):
    """The request, journal and working snapshot live in one private data directory."""
    root = path.resolve().parent
    require('13_ssn_originals' not in [s.casefold() for s in root.parts], 'Restricted path')
    req = read(path)
    action = req['action']
    journal = root / 'Casework.json'
    require(path.resolve() not in (journal, root / 'Atlas.json'), 'Use a separate request')
    if action in ('website','workshop','remember','replay'):
        from . import editions
        with writer(root):
            return editions.run(root,req,checkpoint)
    if action=='publication':
        from .publication import scan
        private = req.get('excludeNames', [])
        require(isinstance(private,list) and all(isinstance(n,str) and n.strip() for n in private),
                'Check exclusion list')
        return scan(root/'Publication',private)
    if action in ('frontier','plan','guards','impact','packet','upgrades','distill'):
        data = read(root/'Atlas.json')
        audit(data,root)
        return workflow.dispatch(workflow.Project(data),req)
    if action in ('audit','preview','apply','advance','rewind'):
        with writer(root):
            return patch(root, req, checkpoint)
    with writer(root):
        require(not journal.is_symlink(), 'Linked journal')
        old = journal.read_bytes() if journal.exists() else None
        state = read(journal) if old is not None else dict(schema=1, entries=[], claims={})
        require(state['schema'] == 1, 'Unknown journal schema')
        now = datetime.now(timezone.utc)
        rows = state['entries']
        if action == 'queue':
            return review(state, req['tasks'], now, rank)
        if action == 'stats':
            return stats(rows)
        if action == 'brief':
            return brief(rows, req['field'], req['value'])
        if action == 'frame':
            film = latest(rows, 'film')[req['key']]
            return estimate(film['anchors'], req['year'])
        if action == 'tests':
            open_tests = [r for r in latest(rows, 'hypothesis').values()
                          if r['status'] in ('open','unresolved') and r['question'] == req['question']]
            by_test = defaultdict(list)
            for r in open_tests:
                by_test[r['test']].append(r)
            options = [dict(test=test, predictions={r['key']: r['expected'] for r in group},
                            outcomes=len({norm(r['expected']) for r in group}))
                       for test, group in by_test.items()]
            return sorted(options, key=lambda item: -item['outcomes'])
        if action == 'status':
            return dict(claims={k:v['until'] for k,v in active(state,now).items()},
                        portals=latest(rows,'portal'), identities=list(latest(rows,'exclude').values()),
                        hypotheses=list(latest(rows,'hypothesis').values()))
        if action == 'claim':
            key = valid_id(req['task'])
            require(key not in active(state, now), 'Task already held')
            minutes = req.get('minutes', 60)
            require(type(minutes) is int and 1 <= minutes <= 480, 'Use 1 to 480 minutes')
            expiry = now + timedelta(minutes=minutes)
            # Keep random lease values distinct from numeric identifiers.
            token = ''.join(secrets.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(40))
            state['claims'][key] = dict(until=expiry.isoformat(), digest=hashlib.sha256(token.encode()).hexdigest())
            result = dict(task=key, token=token, until=expiry.isoformat())
        elif action in ('release','log'):
            if action == 'release' or 'task' in req:
                key = valid_id(req['task'])
                held = active(state, now).get(key)
                require(held and secrets.compare_digest(held['digest'], hashlib.sha256(req['token'].encode()).hexdigest()),
                        'Missing, expired or incorrect task lease')
                del state['claims'][key]
            if action == 'log':
                require(isinstance(req['entries'], list) and req['entries'], 'Empty batch')
                result = {'saved': [record(state, r, now) for r in req['entries']]}
            else:
                result = {'released': key}
        else:
            raise ValueError('Unknown case action')
        replace(journal, encode(state), old)
        return result
