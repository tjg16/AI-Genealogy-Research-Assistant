"""Read-only Atlas analysis and reviewable research stage proposals."""
from collections import defaultdict, deque
import re
import unicodedata

from .build_atlas import require, valid_id

STAGES = ('unworked', 'extended', 'enriched', 'exhausted', 'audited', 'distilled')
ACTIONS = ('extend', 'enrich', 'exhaust', 'audit', 'distill')
PAUSED = ('blocked', 'unresolved')


def folded(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if c.isalnum())


def year(event):
    found = re.fullmatch(r'(?:\d{1,2} [A-Z]{3} )?(\d{4})', event.get('date', ''))
    return int(found[1]) if found else None


def stage(p):
    value = p.get('stage', 'unworked')
    require(value in STAGES, 'Invalid research stage')
    require(p.get('hold', '') in ('', *PAUSED), 'Invalid research hold')
    return value


def facts(row):
    for field in ('events', 'residences', 'stories', 'children'):
        for index, fact in enumerate(row.get(field, [])):
            yield f'{field}/{index}', fact


def references(node, path=''):
    """Find structured links, preserving paths for human review."""
    if isinstance(node, list):
        for n, item in enumerate(node):
            yield from references(item, f'{path}/{n}')
    elif isinstance(node, dict):
        for key, value in node.items():
            here = path+'/'+key
            if key in ('source','person','family','husband','wife','focus') and isinstance(value,str):
                yield value, here
            elif key in ('media','people','relatedMedia','dependsOn') and isinstance(value,list):
                for n, item in enumerate(value):
                    if isinstance(item,str):
                        yield item, f'{here}/{n}'
                    else:
                        yield from references(item, f'{here}/{n}')
            else:
                yield from references(value, here)


class Project:
    def __init__(self, data):
        self.data = data
        self.people = {p['id']:p for p in data['people']}
        self.sources = {s['id']:s for s in data.get('sources', [])}
        self.family_ids = {f['id'] for f in data.get('families',[])}
        self.records = {}
        self.parents = defaultdict(list)
        self.families = defaultdict(list)
        self.uses = defaultdict(list)
        self.issues = []
        self.upgrades = []
        for group in ('people','families','sources','media'):
            for row in data.get(group, []):
                key = row['id']
                self.records[key] = row
                for target, path in references(row):
                    self.uses[target].append((key,path))
        for target, path in references(data.get('research', {})):
            self.uses[target].append(('research',path))
        for family in data.get('families', []):
            pair = [family[k] for k in ('husband','wife') if k in family]
            members = pair + [c['person'] for c in family.get('children',[])]
            for member in members:
                self.families[member].append(family['id'])
            for child in family.get('children', []):
                if child.get('pedigree','BIRTH') == 'BIRTH':
                    self.parents[child['person']].append(family)
        self.check()
        # Compare optional imported reciprocal lists without storing a second family graph.
        for key,p in self.people.items():
            for field in ('parents','partners','children'):
                if field not in p:
                    continue
                actual = set()
                for fid in self.families[key]:
                    fam = self.records[fid]
                    adults = {fam[r] for r in ('husband','wife') if r in fam}
                    children = {c['person'] for c in fam.get('children',[])}
                    if key in children and field=='parents':
                        actual.update(adults)
                    elif key in adults and field=='partners':
                        actual.update(adults-{key})
                    elif key in adults and field=='children':
                        actual.update(children)
                if set(p[field]) != actual:
                    self.flag(key,field,'Reciprocal list differs from family records')

    def flag(self, who, field, issue):
        self.issues.append(dict(record=who, field=field, issue=issue))

    def check(self):
        names = defaultdict(list)
        births, deaths = {}, {}
        for key, row in self.records.items():
            if key in self.people:
                stage(row)
                for name in row.get('names',[])[:1]:
                    names[folded(name)].append(key)
                if len(self.parents[key]) > 1:
                    self.flag(key,'parents','Competing birth families')
                for event in row.get('events',[]):
                    if year(event) and event.get('tag') in ('BIRT','DEAT'):
                        store = births if event['tag']=='BIRT' else deaths
                        if key in store and store[key] != year(event):
                            self.flag(key,event['tag'],'Conflicting years')
                        store[key] = year(event)
                if not self.uses[key] and not self.families[key] and len(self.people)>1:
                    self.flag(key,'family','Unlinked person')
            linked = False
            for field, fact in [('record',row), *facts(row)]:
                cites = fact.get('citations',[])
                if not cites and key in self.family_ids and field.startswith(('events/','children/')):
                    cites = row.get('citations',[])
                linked |= bool(cites)
                if not cites and field != 'record':
                    self.flag(key,field,'Missing direct citation')
                if fact.get('grade') == 'Proved' and not cites:
                    self.flag(key,field,'Review unsupported proof')
                kinds = defaultdict(list)
                for cite in cites:
                    src = cite['source']
                    require(src in self.sources,'Unknown citation source')
                    if not cite.get('page') and not cite.get('locator'):
                        self.flag(key,field,'Missing locator for '+src)
                    kinds[self.sources[src].get('originality','unknown')].append(src)
                if kinds['derivative']:
                    self.upgrades.append(dict(record=key,field=field,derivatives=kinds['derivative'],
                                              originals=kinds['original'],review='Compare details' if kinds['original']
                                              else 'Seek underlying original'))
            if key in self.people and not linked:
                self.flag(key,'sources','No direct source links')
        for name, ids in names.items():
            if name and len(ids)>1:
                self.flag(ids[0],'names','Check similar names '+', '.join(ids[1:]))
        for child, families in self.parents.items():
            for f in families:
                for role in ('husband','wife'):
                    parent = f.get(role)
                    if child in births and parent in births and not 12 <= births[child]-births[parent] <= 85:
                        self.flag(child,f['id'],'Review parental age for '+parent)
                    if child in births and parent in deaths and deaths[parent]+1 < births[child]:
                        self.flag(child,f['id'],'Review parent death for '+parent)
        for target, uses in self.uses.items():
            for key,path in uses:
                if '/dependsOn/' in path and target not in self.records:
                    self.flag(key,path,'Missing dependency '+target)

    def walk(self, start, depth):
        require(start in self.people and type(depth) is int and 0 <= depth <= 32, 'Invalid focus or depth')
        queue = deque([(start,0)])
        seen = set()
        while queue:
            key,level = queue.popleft()
            if key in seen:
                continue
            seen.add(key)
            yield key,level
            if level < depth:
                for family in self.parents[key]:
                    for slot in ('husband','wife'):
                        if family.get(slot) and not self.people[family[slot]].get('placeholder'):
                            queue.append((family[slot],level+1))

    def frontier(self, scope, depth):
        out = []
        for key,level in scope:
            if level >= depth:
                continue
            links = self.parents[key]
            missing = [slot for slot in ('husband','wife') if not any(
                f.get(slot) and not self.people[f[slot]].get('placeholder') for f in links)]
            if missing or len(links)>1:
                gaps = [g['nextRecord'] for g in self.data.get('research',{}).get('gaps',[])
                        if g.get('person') == key]
                out.append(dict(person=key,generation=level,slots=missing,hold=self.people[key].get('hold',''),
                                next='Resolve competing families' if len(links)>1 else
                                (gaps or ['Find a birth, baptism or probate record naming parents'])[0]))
        return sorted(out,key=lambda r:(bool(r['hold']),r['generation'],-len(r['slots'])))

    def impact(self, key):
        require(key in self.records, 'Unknown record')
        pending = deque([key])
        visited = {key}
        result = []
        while pending:
            current = pending.popleft()
            for owner,path in self.uses[current]:
                result.append(dict(via=current,owner=owner,path=path))
                if owner not in visited and owner in self.records:
                    visited.add(owner)
                    pending.append(owner)
        affected = visited & self.people.keys()
        relatives = set()
        for pid in affected:
            for fid in self.families[pid]:
                relatives.update(t for t,_ in references(self.records[fid]) if t in self.people)
        return dict(links=result,reviewRelatives=sorted(relatives-affected),
                    rebuild=['atlas','timelines','briefs','GEDCOM'] if result or affected else [])

    def plan(self, scope, depth, mode):
        require(mode in ('all','cleanup','offline',*ACTIONS),'Unknown work mode')
        batches = defaultdict(list)
        open_ends = {r['person'] for r in self.frontier(scope,depth)}
        for key,level in scope:
            p = self.people[key]
            if p.get('hold') or p.get('placeholder'):
                continue
            i = STAGES.index(stage(p))
            if mode in ACTIONS:
                action = mode
            elif mode == 'cleanup':
                action = 'audit' if i<4 else 'distill'
            elif mode == 'offline':
                action = 'distill' if i==4 else 'audit'
            else:
                if i == len(ACTIONS):
                    continue
                action = ACTIONS[i]
            if action == 'extend' and key not in open_ends:
                if mode == 'extend':
                    continue
                action = 'enrich'
            if action=='distill' and i<4:
                continue
            if i==5 and mode in ('offline','cleanup') and not any(a['record']==key for a in self.issues):
                continue
            family = self.parents[key][0]['id'] if self.parents[key] else next(iter(self.families[key]),key)
            batches[(action,family)].append(key)
        return [dict(action=a,unit=f,people=members,offline=mode=='offline') for (a,f),members in batches.items()]

    def biography(self, key):
        person = self.people[key]
        name = (person.get('names') or [key])[0].replace('/','')
        notes, lines = [], []
        labels = {'BIRT':'was born','DEAT':'died','BURI':'was buried','RESI':'lived','BAPM':'was baptized'}
        for field,e in sorted(facts(person),key=lambda x: year(x[1]) or 99999):
            verb = 'lived' if field.startswith('residences/') else labels.get(e.get('tag'))
            if not verb or not e.get('citations') or e.get('grade') in ('Disproved','Unproved'):
                continue
            refs = []
            for cite in e['citations']:
                source = self.sources[cite['source']]
                locator = cite.get('page') or cite.get('locator')
                if not locator:
                    continue
                note = ' · '.join([source['id'], source.get('title','Untitled'), locator])
                if note not in notes:
                    notes.append(note)
                refs.append('[%d]' % (notes.index(note)+1))
            if refs:
                place = ' in '+e['place'] if e.get('place') else ''
                date = ' ('+e['date']+')' if e.get('date') else ''
                prefix = 'The cited record reports that ' if e.get('grade') != 'Proved' else ''
                lines.append(f"{prefix}{name} {verb}{place}{date}. {''.join(refs)} ({e.get('grade','Review needed')})")
        return dict(person=key,draft=lines,sources=notes,review=[i for i in self.issues if i['record']==key],
                    status='Draft for review')

    def changes(self, req, scope):
        rewind = req['action']=='rewind'
        goal = req['stage']
        require(goal in ACTIONS, 'Choose an action')
        changes = []
        for key,_ in scope:
            person = self.people[key]
            current = STAGES.index(stage(person))
            idx = ACTIONS.index(goal)
            if person.get('hold') or person.get('placeholder'):
                continue
            if rewind and current<=idx:
                continue
            if not rewind:
                require(current==idx, 'Complete or document the prior stage first')
            new = dict(person, stage=STAGES[idx if rewind else idx+1])
            new['stageHistory'] = person.get('stageHistory',[])+[
                dict(previous=stage(person),stage=new['stage'],reason=req['reason'],revision=req['revision'])]
            changes.append(dict(op='replace',group='people',id=key,record=new))
        return changes


def page(values, req):
    offset, limit = req.get('offset',0), req.get('limit',10)
    require(type(offset) is int and offset>=0 and type(limit) is int and 1<=limit<=100,'Invalid page')
    return dict(total=len(values),items=values[offset:offset+limit],
                nextOffset=offset+limit if offset+limit<len(values) else None)


def dispatch(project, req):
    action = req['action']
    if action=='impact':
        result = project.impact(req['id'])
        result['links'] = page(result['links'],req)
        return result
    focus = req.get('person',project.data.get('focus',next(iter(project.people))))
    depth = req.get('depth',6)
    if action == 'distill':
        return project.biography(focus)
    scope = list(project.walk(focus,depth))
    if action == 'frontier':
        return page(project.frontier(scope,depth),req)
    if action == 'plan':
        return page(project.plan(scope,depth,req.get('mode','all')),req)
    if action == 'packet':
        p = project.people[focus]
        return dict(person=focus,name=(p.get('names') or [focus])[0],stage=stage(p),hold=p.get('hold'),
                    families=project.families[focus],
                    issues=page([i for i in project.issues if i['record']==focus],req),
                    sources=sorted({k for k,_ in references(p) if k in project.sources}),
                    next=project.frontier([(focus,0)],1))
    if action in ('advance','rewind'):
        require('person' in req and 'depth' in req, 'Specify person and depth')
        require(action=='rewind' or depth==0, 'Advance one person at a time')
        changes = project.changes(req,scope)
        return dict(changes=changes,skipped=len(scope)-len(changes))
    items = project.upgrades if action=='upgrades' else project.issues
    if 'person' in req:
        ids = {key for key,_ in scope}
        ids.update(fid for key in list(ids) for fid in project.families[key])
        items = [i for i in items if i['record'] in ids]
    return page(items,req)
