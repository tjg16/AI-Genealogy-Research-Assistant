"""Refresh one local FamilyTree.html from a reviewed project snapshot. Python 3.9+."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
import math
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import quote

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
MARK = '<!-- AI Genealogy Research Assistant: generated local atlas -->'
SSN = re.compile(r'(?<!\d)\d{3}[- ]?\d{2}[- ]?\d{4}(?!\d)')
TYPES = {'people', 'families', 'sources', 'media'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'Duplicate JSON key')
    return dict(pairs)


def valid_id(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]+', value),
            'Use stable alphanumeric IDs with underscores or hyphens')
    return value


def prepare(data, root):
    require(isinstance(data, dict) and set(data) <= TYPES | {'title','focus','revision','research'},
            'Expected an atlas snapshot. Check top-level fields.')
    index = {}
    for group in sorted(TYPES):
        records = data.setdefault(group, [])
        require(isinstance(records, list), 'Expected an array for ' + group)
        for row in records:
            require(isinstance(row, dict), 'Expected a record object')
            key = valid_id(row.get('id'))
            require(key not in index, 'Duplicate ID: ' + key)
            index[key] = group

    def reference(key, group):
        require(index.get(valid_id(key)) == group, 'Missing or mistyped reference: ' + str(key))

    def array(row, field):
        values = row.get(field, [])
        require(isinstance(values, list), 'Expected an array for ' + field)
        return values

    def inspect(row):
        require(isinstance(row, dict), 'Expected an object')
        for key in array(row, 'media'):
            reference(key, 'media')
        for cite in array(row, 'citations'):
            reference(cite.get('source'), 'sources')
        require(all(isinstance(n, str) for n in array(row, 'notes')), 'Expected text notes')

    require(data['people'], 'No people available. Previous atlas left intact.')
    reference(data.setdefault('focus', data['people'][0]['id']), 'people')
    for key in ('title','revision'):
        if key in data:
            require(isinstance(data[key], str), 'Expected text metadata')
    def location_fields(location):
        require(isinstance(location.get('place'),str) and location['place'].strip(), 'Missing residence')
        if 'lat' in location or 'lon' in location:
            for field, limit in [('lat',90),('lon',180)]:
                number = location.get(field)
                require(type(number) in (int,float) and abs(number)<=limit and math.isfinite(number),
                        'Invalid or incomplete coordinates')
        inspect(location)

    def climate(row):
        if 'weather' not in row:
            return
        w = row['weather']
        require(isinstance(w,dict) and w.get('kind') in ('Observation','Reconstruction','Season'),
                'Use a labeled weather source')
        require(all(isinstance(w.get(k),str) and w[k].strip() for k in ('summary','station')),
                'Supply weather context and station or region')
        require(row.get('place') and row.get('date') and w.get('citations'), 'Weather needs place, date and citation')
        inspect(w)
        require(all(c.get('page') for c in w['citations']), 'Locate weather evidence')
        if w['kind'] != 'Season':
            from datetime import date
            match = re.fullmatch(r'(\d{1,2}) ([A-Z]{3}) (\d{4})',row['date'])
            require(match and w.get('date') == row['date'], 'Weather must match an exact day')
            date(int(match[3]),'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split().index(match[2])+1,int(match[1]))
    for p in data['people']:
        require(p.get('stage','unworked') in ('unworked','extended','enriched','exhausted','audited','distilled')
                and p.get('hold','') in ('','blocked','unresolved'), 'Invalid progress fields')
        require(all(isinstance(n, str) for n in array(p, 'names')), 'Expected text names')
        for location in array(p, 'residences'):
            location_fields(location)
            climate(location)
    for fam in data['families']:
        members = []
        for slot in ('husband','wife'):
            if slot in fam:
                members.append(fam[slot])
        for child in array(fam, 'children'):
            members.append(child['person'])
        for key in members:
            reference(key, 'people')
        require(members and len(set(members)) == len(members), 'Empty family or repeated member')
    for group in TYPES:
        for row in data[group]:
            inspect(row)
            for event in array(row, 'events'):
                inspect(event)
                climate(event)
                if event.get('tag') == 'RESI' or 'lat' in event or 'lon' in event:
                    location_fields(event)
    for item in data['media']:
        for person in array(item, 'people'):
            reference(person, 'people')
    def screen(obj):
        if isinstance(obj,dict):
            require(not any(re.sub('[^a-z]','',k.lower()) in
                    ('dna','genotype','genotypes','matches','segments','kitid','sharedcm','dnamatches','rawdnadata')
                    for k in obj),'Keep match data outside the atlas')
            for val in obj.values():screen(val)
        elif isinstance(obj,list):
            for val in obj:screen(val)
    screen(data)
    research=data.get('research',{})
    require(isinstance(research,dict) and set(research)<=set(
            'queue changes conflicts assessments milestones chapters places overlays timeline gaps'.split()),'Unexpected research data')
    for key in research:
        for entry in array(research,key):
            inspect(entry)
            if key=='conflicts':array(entry,'alternatives')
            if key=='timeline':
                require(all(isinstance(entry.get(field),str) and entry[field].strip()
                            for field in ('title','text','date')), 'Timeline stories need title, text and date')
                for person in array(entry,'people'):reference(person,'people')
            if key=='gaps':
                reference(entry.get('person'),'people')
                require(isinstance(entry.get('nextRecord'),str) and entry['nextRecord'].strip(),
                        'Generation gap needs a next record to seek')
                require('parentSlot' not in entry or type(entry['parentSlot']) is int
                        and entry['parentSlot'] in (0,1), 'Parent slot must be 0 or 1')
                if 'family' in entry:reference(entry['family'],'families')
    for person in data['people']:
        for entry in array(person,'stories')+array(person,'checklist'):
            inspect(entry)
            for linked in array(entry,'people'):reference(linked,'people')
            if 'date' in entry:require(isinstance(entry['date'],str),'Expected story date text')
    for item in data['media']:
        for field in ('date','reference','imageNumber','summary','credit','transcript','translation'):
            if field in item:require(isinstance(item[field],str),'Expected media text for '+field)
        require(all(isinstance(fact,str) for fact in array(item,'keyFacts')),'Expected text key facts')
        for linked in array(item,'relatedMedia'):reference(linked,'media')
    def point(pt):
        require(isinstance(pt,list) and len(pt)==2 and all(type(n) in (int,float) and
                abs(n)<=limit for n,limit in zip(pt,[180,90])),'Expected valid longitude and latitude')
    for sheet in research.get('overlays',[]):
        require(all(type(sheet.get(k)) is int for k in ('start','end')) and sheet['start']<=sheet['end']
                and sheet.get('title') and sheet.get('source'),'Missing dated layer source')
        if 'media' in sheet:
            # Raster references use a single linked media ID.
            require(len(sheet['media'])==1,'One raster per layer')
            bounds=sheet['bounds']
            require(isinstance(bounds,list) and len(bounds)==4,'Expected four bounds')
            point(bounds[:2]);point(bounds[2:])
            require(bounds[0]<bounds[2] and bounds[1]<bounds[3],'Reversed bounds')
        for ring in array(sheet,'lines'):
            require(isinstance(ring,list) and len(ring)>=2,'Invalid map path')
            for pt in ring:point(pt)
    missing = []
    for item in data['media']:
        for field in ('href','image'):
            item.pop(field, None)
        raw = item.get('file')
        if not raw:
            missing.append(item['id'])
            continue
        require(isinstance(raw,str) and not any(c in raw for c in ':\\\r\n\x00')
                and all(x not in ('','.','..') for x in raw.split('/')), 'Unsafe relative media path')
        target = (root/raw).resolve()
        require(root in target.parents and '13_ssn_originals' not in
                [s.lower() for s in target.relative_to(root).parts], 'Restricted or external media path')
        ext = target.suffix.lower()
        item['image'] = ext in {'.png','.jpg','.jpeg','.gif','.webp','.avif'}
        allowed = item['image'] or ext in {'.pdf','.tif','.tiff','.txt','.md','.docx','.heic',
                                           '.rtf','.mp3','.mp4','.wav','.m4a','.mov','.webm','.ogg'}
        if allowed and target.is_file() and target.stat().st_size:
            item['href'] = quote(raw, safe='/')
        else:
            missing.append(item['id'])
    return missing


def boundaries(data):
    """Keep US state history and county shapes around mapped events offline."""
    import base64, gzip
    tiles = set()
    for row in data['people'] + data['families']:
        for event in row.get('events', []) + row.get('residences', []):
            if event.get('lat') is not None and event.get('lon') is not None:
                tiles.add((int(180 + event['lon']), int(90 - event['lat'])))
    if not tiles:
        return '[]'
    encoded = ''.join((ASSETS.parent / f'boundaries-{i:02}.txt').read_text().strip()
                      for i in range(8))
    raw = gzip.decompress(base64.b64decode(encoded, validate=True))
    features = json.loads(raw)
    require(len(features) == 21182, 'Incomplete US boundary data')
    def nearby(f):
        return f[0] == 'state' or any(f[4]-5 <= x <= f[6]+4 and f[5]-5 <= y <= f[7]+4
                                      for x,y in tiles)
    return json.dumps([f for f in features if nearby(f)],separators=(',',':')).replace('<',r'\u003c')


# CShapes data are retrieved from the publisher only for private noncommercial
# projects. The MIT distribution includes no CShapes geometry.
import calendar
import hashlib
from datetime import date
from urllib.request import urlopen
from http.client import HTTPException

PROVIDER = 'https://icr.ethz.ch/data/cshapes/'
DATASETS = {
    '2.0': '384b1ea90b9419f30a858d7ec237c85a22c60d1b35b5f85f215a1204f9989d42',
    'Europe': '9831764d2ad17e37bc009031829265621534de097f7b3e8d6928d1a828436279',
}
LIMIT = 32 * 1024 * 1024


def event_day(raw):
    m = re.fullmatch(r'(?:(?:(\d{1,2}) )?([A-Z]{3}) )?(\d{4})', str(raw).strip().upper())
    if not m:
        return 0
    d, month, year = m.groups()
    try:
        y = int(year)
        mo = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split().index(month)+1 if month else 12
        return int(date(y, mo, int(d) if d else calendar.monthrange(y,mo)[1]).strftime('%Y%m%d'))
    except ValueError:
        return 0


def contains(ring,x,y):
    inside = False
    a,b = ring[-1]
    for c,d in ring:
        if (b>y)!=(d>y) and x < a+(y-b)*(c-a)/(d-b):
            inside = not inside
        a,b = c,d
    return inside


def in_us(lon,lat,modern):
    x,y = 180+lon,90-lat
    for kind,_,_,_,l,t,r,b,_,_,path in modern:
        if kind!='modern' or not (l<=x<=r and t<=y<=b):
            continue
        hit = False
        for part in path.split('M')[1:]:
            vals = list(map(int,re.findall(r'-?\d+',part)))
            a,c = vals[:2]
            ring = [(a,c)]
            for dx,dy in zip(vals[2::2],vals[3::2]):
                a+=dx
                c+=dy
                ring.append((a,c))
            if contains(ring,x*1000,y*1000):
                hit = not hit
        if hit:
            return True
    return False


def acquire(root,edition,mode):
    folder = root/'BoundaryCache'
    require(not folder.is_symlink() and folder.resolve().parent==root and (not folder.exists() or folder.is_dir()),'Unsafe cache')
    name = 'CShapes-'+edition+'.geojson'
    file = folder/name
    require(not file.is_symlink(),'Unsafe cache file')
    checksum = DATASETS[edition]
    if file.exists():
        require(file.is_file() and file.stat().st_size<=LIMIT,'Invalid cache')
        raw = file.read_bytes()
        if hashlib.sha256(raw).hexdigest()==checksum:
            return json.loads(raw)['features'],'cached'
        raise ValueError('Cache checksum mismatch. Inspect or move the damaged copy before retrying.')
    require(mode=='auto','No cached edition')
    with urlopen(PROVIDER+name,timeout=25) as response:
        require(response.geturl()==PROVIDER+name,'Unexpected map source')
        raw = response.read(LIMIT+1)
    require(len(raw)<=LIMIT and hashlib.sha256(raw).hexdigest()==checksum,
            'Source changed or download incomplete. Verify edition before use.')
    features = json.loads(raw)['features']
    folder.mkdir(exist_ok=True)
    with NamedTemporaryFile('wb',dir=folder,delete=False) as tmp:
        tmp.write(raw)
    staged=Path(tmp.name)
    try:
        require(hashlib.sha256(staged.read_bytes()).hexdigest()==checksum,'Map write failed')
        if not file.exists():
            os.replace(staged,file)
    finally:
        staged.unlink(missing_ok=True)
    return features,'downloaded'


def time_span(props,edition):
    if edition=='Europe':
        return props['From']*10000+101,props['To']*10000+1231,props['Name']
    def day(prefix):
        return props[prefix+'year']*10000+props[prefix+'month']*100+props[prefix+'day']
    return day('gws'),day('gwe'),props['cntry_name']


def international(data,root,modern,mode):
    require(mode in ('auto','off','cache'),'Unknown map mode')
    stats={'mode':mode,'sources':{},'matched':0,'unmatched':0,'undated':0,'unlocated':0,'outside_coverage':0}
    jobs={}
    for row in data['people']+data['families']:
        for e in row.get('events',[])+row.get('residences',[]):
            e.pop('_border',None)
            if mode=='off' or not e.get('place'):
                continue
            if 'lat' not in e:
                stats['unlocated']+=1
                continue
            x,y=e['lon'],e['lat']
            country=re.sub('[^a-z]','',str(e.get('country','')).lower())
            if country in ('us','usa','unitedstates','unitedstatesofamerica') or (not country and in_us(x,y,modern)):
                continue
            day=event_day(e.get('date'))
            if not day:
                stats['undated']+=1
                e['_border']='Date uncertain'
                continue
            if 18860101<=day<=20191231:
                key='2.0'
            elif 18160101<=day<=20231231 and -26<=x<=65 and 33<=y<=73:
                key='Europe'
            else:
                stats['outside_coverage']+=1
                e['_border']='Outside date or region coverage'
                continue
            jobs.setdefault(key,{}).setdefault((x,y,day),[]).append(e)
    layers=[]
    for edition,points in jobs.items():
        try:
            features,status=acquire(root,edition,mode)
        except (OSError,ValueError,HTTPException) as error:
            stats['sources'][edition]=str(error) if isinstance(error,ValueError) else type(error).__name__
            for entries in points.values():
                for e in entries:
                    e['_border']='Historical download unavailable'
                stats['unmatched']+=len(entries)
            continue
        stats['sources'][edition]=status
        names={key:set() for key in points}
        for f in features:
            start,end,title=time_span(f['properties'],edition)
            dates=[p for p in points if start<=p[2]<=end]
            if not dates:
                continue
            geom=f['geometry']
            polygons=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
            lines=[]
            for polygon in polygons:
                ring=polygon[0]
                xs,ys=zip(*ring)
                l,b,r,t=min(xs),min(ys),max(xs),max(ys)
                nearby=[p for p in dates if l-6<=p[0]<=r+6 and b-5<=p[1]<=t+5]
                if not nearby:
                    continue
                for x,y,d in nearby:
                    if l<=x<=r and b<=y<=t and contains(ring,x,y) and not any(contains(h,x,y) for h in polygon[1:]):
                        names[x,y,d].add(title)
                for outline in polygon:
                    part=[]
                    for lon,lat in outline:
                        if part and abs(lon-part[-1][0])>180:
                            if len(part)>1:
                                lines.append(part)
                            part=[]
                        pt=[round(lon,4),round(lat,4)]
                        if not part or part[-1]!=pt:
                            part.append(pt)
                    if len(part)>1:
                        lines.append(part)
            if lines:
                layers.append([edition,start,end,title,lines])
        for pt,entries in points.items():
            label=' / '.join(sorted(names[pt]))
            stats['matched' if label else 'unmatched']+=len(entries)
            for e in entries:
                e['_border']=('CShapes '+edition+' · '+label if label else 'No containing outline. Check coastal or disputed location.')
        del features
    stats['layers']=len(layers)
    return layers,stats


# Research assessments stay in the source snapshot, outside the web publication.
PUBLIC_NOTE_LABEL = re.compile(
    r'^\s*(?:[-*#>]\s*)?(?:\*\*)?(?:(?:fact|edge|path|identity|relationship|evidence)\s+)?'
    r'(?:grades?|paths?|informants?)(?:\s+notes?)?(?:\*\*)?\s*[:=|]', re.I)
PUBLIC_METADATA = {
    'stagehistory', 'dependson', 'grade', 'grades', 'rating', 'factgrade', 'edgegrade', 'pathgrade', 'identitygrade',
    'relationshipgrade', 'evidencegrade', 'path', 'paths', 'pathnotes',
    'informant', 'informants', 'informantnotes', 'gradenotes',
}


def publication_data(value, field=None):
    """Copy publication data without internal assessment fields or labeled notes.

    Only labeled metadata lines are removed from prose. Ordinary historical
    mentions of a path or a record informant remain part of the account.
    Never modifies the reviewed source JSON or its evidence files.
    """
    if isinstance(value, dict):
        return {key: publication_data(item, key) for key, item in value.items()
                if re.sub('[^a-z]', '', key.lower()) not in PUBLIC_METADATA}
    if isinstance(value, list):
        return [clean for item in value
                if (clean := publication_data(item, field)) != '']
    if isinstance(value, str) and field in {'notes', 'note', 'text', 'description', 'reason', 'gaps'}:
        return '\n'.join(line for line in value.splitlines()
                         if not PUBLIC_NOTE_LABEL.match(line))
    return value


def refresh(snapshot, directory, maps='auto', edition=None):
    require(edition in (None, 'public', 'private'), 'Unknown edition')
    root = Path(directory).resolve(strict=True)
    output = root / 'FamilyTree.html'
    require(not output.is_symlink(), 'Refusing a linked output')
    if output.exists():
        with output.open(encoding='utf-8') as previous:
            require(previous.readline().strip() == MARK, 'Existing HTML is not a generated atlas')
    data = json.loads(Path(snapshot).read_text(encoding='utf-8-sig'), object_pairs_hook=unique,
                      parse_constant=lambda _: None)
    missing = prepare(data, root)
    if edition != "private":
        data = publication_data(data)
    if edition:
        data['edition'] = edition
    data['updated'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    packed = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',',':'))
    require(not SSN.search(packed), 'Possible SSN. Review snapshot before generating.')
    local = boundaries(data)
    layers,report = international(data,root,json.loads(local),maps)
    world = json.dumps(layers,separators=(',',':')).replace('<',r'\u003c')
    packed = json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    packed = packed.replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    template = (ASSETS/'atlas.html').read_text(encoding='utf-8')
    coast = (ASSETS/'land.path').read_text(encoding='utf-8').strip()
    require(re.fullmatch('[MZ0-9, -]+',coast) and template.count('%%DATA%%') == 1
            and template.count('%%LAND%%') == 1, 'Incomplete template')
    require(template.count('%%WORLD%%')==1,'Missing international map slot')
    content = MARK+'\n'+template.replace('%%JURIS%%',local).replace('%%WORLD%%',world).replace('%%LAND%%',coast).replace('%%DATA%%',packed)
    title = escape(data.get('title') or 'Family atlas')
    head = '<title>'+title+'</title>'
    if edition == 'public':
        head += '\n<meta property="og:title" content="'+title+'"><meta name="description" content="Family history: people, places and lifelines.">'
    content = content.replace('<title>Family atlas</title>', head, 1)
    with NamedTemporaryFile('w',dir=root,encoding='utf-8',delete=False) as tmp:
        staged = Path(tmp.name)
        try:
            tmp.write(content)
        except BaseException:
            staged.unlink(missing_ok=True)
            raise
    try:
        saved = staged.read_text(encoding='utf-8')
        payload = saved.split('id="records" type="application/json">',1)[1].split('</script>',1)[0]
        require(saved == content and json.loads(payload) == data, 'Snapshot did not round-trip')
        os.replace(staged, output)
    finally:
        staged.unlink(missing_ok=True)
    return {'boundaries':report,'file':output.name, 'people':len(data['people']), 'families':len(data['families']),
            'media':len(data['media']), 'unavailable_media_ids':missing, 'updated':data['updated']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('project_root',type=Path)
    parser.add_argument('--maps',choices=['auto','cache','off'],default='auto',
                        help='CShapes for noncommercial projects only. Use off for commercial work.')
    args = parser.parse_args()
    try:
        print(json.dumps(refresh(args.snapshot,args.project_root,args.maps),ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError) as exc:
        parser.error(str(exc))
