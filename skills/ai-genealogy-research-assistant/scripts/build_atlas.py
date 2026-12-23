"""Refresh one local FamilyTree.html from a reviewed project snapshot. Python 3.9+."""
import argparse
from datetime import datetime, timezone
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

    for p in data['people']:
        require(all(isinstance(n, str) for n in array(p, 'names')), 'Expected text names')
        for location in array(p, 'residences'):
            location_fields(location)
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
            'queue changes conflicts assessments milestones chapters places overlays'.split()),'Unexpected research data')
    for key in research:
        for entry in array(research,key):
            inspect(entry)
            if key=='conflicts':array(entry,'alternatives')
    for person in data['people']:
        for entry in array(person,'stories')+array(person,'checklist'):inspect(entry)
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


def refresh(snapshot, directory):
    root = Path(directory).resolve(strict=True)
    output = root / 'FamilyTree.html'
    require(not output.is_symlink(), 'Refusing a linked output')
    if output.exists():
        with output.open(encoding='utf-8') as previous:
            require(previous.readline().strip() == MARK, 'Existing HTML is not a generated atlas')
    data = json.loads(Path(snapshot).read_text(encoding='utf-8-sig'), object_pairs_hook=unique,
                      parse_constant=lambda _: None)
    missing = prepare(data, root)
    data['updated'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    packed = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',',':'))
    require(not SSN.search(packed), 'Possible SSN. Review snapshot before generating.')
    packed = packed.replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    template = (ASSETS/'atlas.html').read_text(encoding='utf-8')
    coast = (ASSETS/'land.path').read_text(encoding='utf-8').strip()
    require(re.fullmatch('[MZ0-9, -]+',coast) and template.count('%%DATA%%') == 1
            and template.count('%%LAND%%') == 1, 'Incomplete template')
    content = MARK+'\n'+template.replace('%%JURIS%%',boundaries(data)).replace('%%LAND%%',coast).replace('%%DATA%%',packed)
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
    return {'file':output.name, 'people':len(data['people']), 'families':len(data['families']),
            'media':len(data['media']), 'unavailable_media_ids':missing, 'updated':data['updated']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('project_root',type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(refresh(args.snapshot,args.project_root),ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError) as exc:
        parser.error(str(exc))
