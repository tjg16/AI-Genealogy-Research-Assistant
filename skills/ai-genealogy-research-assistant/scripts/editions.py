"""Local media review, revision-safe correction overlays and static atlas editions."""
from copy import deepcopy
from datetime import date
from hashlib import sha256
from pathlib import Path
import json
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from .build_atlas import refresh, require, valid_id
from .publication import scan
from .locked import lock, password, redact
from .workflow import folded, page, year


def suggestions(data):
    """Rank filename/title cues only. Never infer identity from facial appearance."""
    linked = set()
    def walk(obj):
        if isinstance(obj, dict):
            for k,v in obj.items():
                if k in ('media','relatedMedia') and isinstance(v,list):
                    linked.update(x for x in v if isinstance(x,str))
                walk(v)
        elif isinstance(obj,list):
            for item in obj:
                walk(item)
    walk(data)
    result = []
    for m in data.get('media',[]):
        if m.get('people') or m['id'] in linked:
            continue
        label = m.get('title','')+' '+Path(m.get('file','')).stem
        words = {folded(w) for w in re.findall(r'[^\W_]+',label)}
        years = set(re.findall(r'(?<!\d)\d{4}(?!\d)',label+' '+m.get('date','')))
        matches = []
        for p in data['people']:
            tokens = {folded(w) for n in p.get('names',[]) for w in re.findall(r'[^\W_]+',n) if len(w)>1}
            common = sorted(tokens & words)
            if not common:
                continue
            dates = sorted(years & {str(year(e)) for e in p.get('events',[])})
            matches.append(dict(person=p['id'],nameTerms=common,eventYears=dates))
        matches.sort(key=lambda r:(-len(r['nameTerms']),-len(r['eventYears']),r['person']))
        result.append(dict(media=m['id'],candidates=matches[:5],total=len(matches)))
    return result


def identity(row,group):
    if group=='people':
        return [row.get('names'),[e.get('date') for e in row.get('events',[]) if e.get('tag')=='BIRT']]
    return [row.get('file'),row.get('title')]


def participant_keys(data,group,field,value):
    if group!='media' or field!='people':
        return {}
    lookup={p['id']:p for p in data['people']}
    return {k:identity(lookup[k],'people') if k in lookup else None for k in value}


def correction(data,req):
    """Bind an edit to a field and the old identity, independent of array order."""
    group, field = req['group'], req['field']
    allowed = {'people':('residences','events','stories','names'),
               'media':('people','title','date','credit')}
    require(field in allowed.get(group,()),'Unsupported correction')
    row = next((r for r in data[group] if r['id']==req['id']),None)
    require(row and any(identity(row,group)), 'No matching record')
    require(row.get(field)!=req['value'] and req['value'], 'Use a nonempty changed value')
    require(isinstance(req['reason'],str) and req['reason'].strip(), 'Give the reason and locator')
    return dict(group=group,id=row['id'],field=field,before=row.get(field),after=req['value'],
                identity=identity(row,group),reason=req['reason'],
                participants=participant_keys(data,group,field,req['value']))


def replay(data,items):
    result = {}
    skipped = []
    for edit in items:
        group, key, field = edit['group'],edit['id'],edit['field']
        row = next((r for r in data.get(group,[]) if r['id']==key),None)
        reason = None
        if not row:
            reason = 'Missing ID'
        elif participant_keys(data,group,field,edit['after']) != edit['participants']:
            reason = 'Linked person changed'
        elif row.get(field)==edit['after']:
            reason = 'Already present'
        elif identity(row,group)!=edit['identity'] or row.get(field)!=edit['before']:
            reason = 'Identity or field changed'
        if reason:
            skipped.append(dict(id=key,field=field,reason=reason))
            continue
        require(correction(data,dict(group=group,id=key,field=field,value=edit['after'],
                                     reason=edit['reason']))==edit,'Unexpected stored correction')
        copy = result.setdefault(key,dict(group=group,id=key,op='replace',record=deepcopy(row)))
        copy['record'][field] = edit['after']
    return list(result.values()), skipped


def public_copy(data, req):
    """Rebuild by allowlist so unreviewed notes and unknown fields cannot flow through."""
    ids = req['people']
    require(isinstance(ids,list) and ids and len(ids)==len(set(ids)), 'Select distinct people')
    selected = [p for p in data['people'] if p['id'] in ids]
    require(len(selected)==len(ids),'Unknown selection')
    excluded = [n for p in data['people'] if p['id'] not in ids for n in p.get('names',[]) if n.strip()]
    mapping = {p['id']:f'P{i}' for i,p in enumerate(selected,1)}
    out = dict(title='Family history',people=[],families=[],media=[],sources=[])
    def events(rows):
        keep = []
        for e in rows:
            if e.get('tag','RESI') not in ('BIRT','DEAT','BURI','MARR','RESI','BAPM','EMIG','IMMI'):
                continue
            item = {k:e[k] for k in ('tag','place','date') if isinstance(e.get(k),str)}
            if e.get('place') and 'lat' in e and 'lon' in e:
                item.update(lat=round(e['lat'],2),lon=round(e['lon'],2))
            keep.append(item)
        return keep
    for p in selected:
        deaths = [e for e in p.get('events',[]) if e.get('tag')=='DEAT']
        years = {year(e) for e in deaths}
        require(p.get('names') and deaths and len(years)==1 and None not in years
                and 0 < year(deaths[0]) <= date.today().year
                and all(e.get('grade') not in ('Disproved','Unproved','Possible') for e in deaths)
                and not p.get('placeholder') and not p.get('living')
                and any(e.get('citations') for e in deaths), 'Review death evidence and eligibility')
        detailed = {e['date'] for e in deaths if ' ' in e['date']}
        require(len(detailed)<=1, 'Conflicting death dates')
        if detailed:
            day,month,y = detailed.pop().split()
            require(date(int(y),'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split().index(month)+1,
                         int(day)) <= date.today(), 'Future death date')
        out['people'].append(dict(id=mapping[p['id']], names=[p['names'][0]],
                                  events=events(p.get('events',[])), residences=events(p.get('residences',[]))))
    for f in data.get('families',[]):
        row = {k:mapping[f[k]] for k in ('husband','wife') if f.get(k) in mapping}
        if not row:
            continue
        children = [dict(person=mapping[c['person']], **({'pedigree':c['pedigree']} if c.get('pedigree')
                    in ('BIRTH','ADOPTED','FOSTER','SEALING') else {}))
                    for c in f.get('children',[]) if c['person'] in mapping]
        if len(row)+len(children)<2:
            continue
        if len(row)==2:
            row['events']=events(f.get('events',[]))
        row.update(id='F'+str(len(out['families'])+1),children=children)
        out['families'].append(row)
    return out, excluded


def website(data,root,req):
    """Create a fresh folder and ZIP locally. No uploads or remote map requests."""
    edition = req.get('edition','private')
    require(edition in ('public','private'), 'Choose public or private')
    name = valid_id(req['output'])
    destination = root/name
    require(not destination.exists() and not destination.is_symlink(), 'Choose a new output name')
    public = edition=='public'
    require(not public or not req.get('media'), 'Public edition excludes files')
    title = req.get('title')
    require(title is None or isinstance(title,str) and 0 < len(title.strip()) <= 80 and title.isprintable(),
            'Use a short plain-text title')
    copy,excluded = public_copy(data,req) if public else (deepcopy(data),[])
    if title:
        copy['title'] = title.strip()
    denied = req.get('excludeNames',[])
    require(isinstance(denied,list) and all(isinstance(n,str) for n in denied),'Invalid exclusion list')
    with TemporaryDirectory(dir=root) as temp:
        staged = Path(temp)/'edition'
        site = staged/'site'
        site.mkdir(parents=True)
        chosen = req.get('media')
        automatic = chosen is None
        allowed = ('.jpg','.jpeg','.png','.webp','.gif','.pdf','.mp3','.mp4','.avif','.txt','.md')
        if automatic:
            chosen = [a['id'] for a in copy.get('media',[]) if a.get('file')
                      and Path(a['file']).suffix.lower() in allowed
                      and '13_ssn_originals' not in a['file'].lower().split('/')
                      and a['id'] not in req.get('excludeMedia',[])]
        require(isinstance(chosen,list) and set(chosen)<=set(m['id'] for m in copy.get('media',[])),
                'Choose known media IDs')
        count=0
        for item in copy.get('media',[]):
            path = item.pop('file',None)
            if item['id'] not in chosen:
                continue
            require(path and not Path(path).is_absolute(),'Missing relative file')
            base = root.parent if root.name=='10_StructuredData' else root
            source=base/path
            if automatic and not source.exists():
                continue
            require(source.is_file() and not source.is_symlink() and base in source.resolve().parents
                    and not any(d.casefold()=='13_ssn_originals' for d in source.resolve().parts),
                    'Missing or restricted media')
            suffix=source.suffix.lower()
            require(suffix in allowed, 'Unsupported site media')
            (site/'media').mkdir(exist_ok=True)
            count+=1
            item['file']=f'media/artifact-{count}{suffix}'
            raw = source.read_bytes()
            if suffix in ('.txt','.md'):
                raw = redact(raw.decode('utf8')).encode()
            (site/item['file']).write_bytes(raw)
        copy = redact(copy)
        snapshot = Path(temp)/'input.json'
        snapshot.write_text(json.dumps(copy), encoding='utf-8')
        refresh(snapshot,site,'off',edition)
        (site/'FamilyTree.html').rename(site/'index.html')
        report = scan(site,excluded+denied)
        require(not public or not report['reviewRequired'], 'Privacy check flagged the public copy. Review selection and labels.')
        family=req.get('familyName')
        if not family:
            focus=next((p for p in copy['people'] if p['id']==copy.get('focus')),copy['people'][0])
            parts=focus.get('names',[''])[0].split('/')
            family=parts[1].strip() if len(parts)>2 else 'Family'
        require(isinstance(family,str) and family.strip() and len(family)<=80,'Invalid family name')
        site.rename(Path(temp)/'preview')
        preview=Path(temp)/'preview'
        site.mkdir()
        lock((preview/'index.html').read_text(encoding='utf8'), site/'index.html',
             family, password(), (preview/'media').glob('*'))
        package=staged/'site.zip'
        with ZipFile(package,'w',ZIP_DEFLATED) as z:
            for f in sorted(site.rglob('*')):
                if f.is_file():
                    z.write(f,f.relative_to(site).as_posix())
        with ZipFile(package) as z:
            require(z.testzip() is None and 'index.html' in z.namelist(),'Site ZIP verification failed')
        staged.rename(destination)
    return dict(edition=edition,folder=name+'/site',archive=name+'/site.zip',people=len(copy['people']),
                media=count,scan=report,manualReview=True,published=False)


def run(root,req,checkpoint):
    from .casework import read, audit, patch, encode, replace
    data = read(root/'Atlas.json', website=req['action']=='website')
    if req['action']=='website':
        for item in data.get('media',[]):
            if '13_ssn_originals' in str(item.get('file','')).lower().split('/'):
                item.pop('file',None)
    audit(data,root)
    action=req['action']
    if action=='workshop':
        return page(suggestions(data),req)
    if action=='website':
        return website(data,root,req)
    path = root/'Corrections.json'
    require(not path.is_symlink(),'Linked correction file')
    previous = path.read_bytes() if path.exists() else None
    edits = read(path)['items'] if previous is not None else []
    if action=='remember':
        edit=correction(data,req)
        require(not any((r['group'],r['id'],r['field'])==(edit['group'],edit['id'],edit['field'])
                        for r in edits),'Field already tracked. Review existing correction.')
        changes,_=replay(data,[edit])
        trial=deepcopy(data)
        trial[edit['group']]=[changes[0]['record'] if r['id']==edit['id'] else r for r in data[edit['group']]]
        audit(trial,root)
        digest=sha256(encode(edit)).hexdigest()
        if 'approved' not in req:
            return dict(proposed=digest,edit=edit)
        require(req['approved']==digest,'Correction preview changed')
        replace(path,encode(dict(items=edits+[edit])),previous)
        return dict(saved=edit['id'],field=edit['field'])
    changes, skips = replay(data,edits)
    if not changes:
        return dict(changed=[],skipped=skips)
    result=patch(root,dict(req,changes=changes,action='apply' if 'approved' in req else 'preview'),checkpoint)
    return dict(result,skipped=skips)
