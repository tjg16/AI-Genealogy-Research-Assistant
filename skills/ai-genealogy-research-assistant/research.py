"""Local research utilities. No network calls. See the field guide for input schemas."""
import argparse, base64, collections, datetime, gzip, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as file:
        for chunk in iter(lambda:file.read(65536),b''):
            h.update(chunk)
    return h.hexdigest()

def clean(s):
    return ' '.join(str(s).casefold().split())

def queue(d):
    tiers=['government','public','free','subscription','fee']
    prior={tuple(clean(x.get(k,'')) for k in ('collection','query','scope','revision'))
           for x in d.get('history',[]) if x.get('result') in ('searched','zero','found')}
    pending=[]
    out={'ready':[], 'deferred':[], 'repeat':[], 'blocked':[]}
    for a in d['tasks']:
        key=tuple(clean(a.get(k,'')) for k in ('collection','query','scope','revision'))
        tier=tiers.index(a['access'])
        if key in prior:
            out['repeat'].append(a); continue
        if a.get('blocked') or tier==4 or (tier==3 and not a.get('entitled')):
            out['blocked'].append(a); continue
        score=3*a.get('impact',1)+2*a.get('discrimination',1)+a.get('unlocks',0)-a.get('effort',1)
        pending.append((tier,score,dict(a,score=score)))
    free={a['question'] for t,s,a in pending if t<3}
    for t,s,a in sorted(pending,key=lambda x:(x[0]>=3,-x[1],x[0])):
        if t==3 and (a['question'] in free or not a.get('reason')):
            out['deferred'].append(a)
        else:
            out['ready'].append(a)
    return out

# Selected empirical ranges only, Shared cM Project 4.0 via DNA Painter.
CM={'grandparent or grandchild':(984,2462),'great-grandparent or great-grandchild':(485,1486),
    'great-aunt or great-uncle':(330,1467),'1C2R':(33,471),'parent or child':(2376,3720),'sibling':(1613,3488),'half sibling':(1160,2436),
    'aunt/uncle or niece/nephew':(1201,2282),'1C':(396,1397),'half 1C':(156,979),
    '1C1R':(102,980),'2C':(41,592),'half 2C':(10,325),'2C1R':(14,353),
    '3C':(0,234),'4C':(0,139),'5C':(0,117)}

def dna(d):
    require(d.get('consent') is True and d.get('scope') and d.get('retention'),
            'Require explicit authorization, purpose and retention terms')
    m={a['id']:a for a in d['matches']}
    require(len(m)==len(d['matches']) and m,'Check duplicate or empty match list')
    edges={i:set() for i in m}
    for i,a in m.items():
        require(re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,31}',i) and type(a['cm']) in (int,float)
                and 0<a['cm']<=7500,'Check pseudonyms and cM')
        for j in a.get('shared',[]):
            require(j in m and i!=j,'Check shared match IDs')
            edges[i].add(j);edges[j].add(i)
    pool=[i for i in sorted(m,key=lambda i:-m[i]['cm']) if 90<=m[i]['cm']<=400 and not m[i].get('exclude')]
    assigned=set()
    groups=[]
    for i in pool:
        if i in assigned: continue
        members=({i}|edges[i])&set(pool)
        assigned.update(members)
        counts=collections.Counter(k for j in members for k in set(m[j].get('ancestor_ids',[])))
        groups.append(dict(seed=i,members=sorted(members),candidates={k:n for k,n in counts.items() if n>=2},
                           anchors=sorted(j for j in members if m[j].get('anchor'))))
    return dict(reference='https://dnapainter.com/tools/sharedcmv4',method='https://www.danaleeds.com/which-matches/',
        warning='Selected overlapping ranges only. Direct shared-match groups and recurring ancestors are leads, never proof. No segment triangulation.',
        groups=groups,unassigned=sorted(set(m)-assigned),
        overlap=[j for j in pool if sum(j in g['members'] for g in groups)>1],
        matches={i:dict(cm=a['cm'],possibilities=[k for k,(lo,hi) in CM.items() if lo<=a['cm']<=hi],
                        documentary_leads=a.get('citations',[])) for i,a in m.items()})

def jurisdiction(d):
    lat,lon=d['lat'],d['lon']
    date=datetime.date.fromisoformat(d['date'])
    require(-90<=lat<=90 and -180<=lon<=180 and 16290304<=int(date.strftime('%Y%m%d'))<=20001231,'Outside historical range')
    day=int(date.strftime('%Y%m%d'))
    raw=''.join(p.read_text().strip() for p in sorted(HERE.glob('boundaries-*.txt')))
    x,y=(180+lon)*1000,(90-lat)*1000
    matches=[]
    for kind,name,start,end,l,t,r,b,_,__,path in json.loads(gzip.decompress(base64.b64decode(raw))):
        if not(start<=day<=end and l<=x/1000<=r and t<=y/1000<=b):continue
        inside=False
        for part in path.split('M')[1:]:
            v=list(map(int,re.findall(r'-?\d+',part)))
            a,c=v[:2]
            for u,w in list(zip(v[2::2],v[3::2]))+[(-sum(v[2::2]),-sum(v[3::2]))]:
                if (c>y)!=(c+w>y) and x<a+(y-c)*u/w:inside=not inside
                a+=u;c+=w
        if inside:matches.append(dict(kind=kind,name=name,start=start,end=end))
    return dict(date=str(date),candidates=matches,source='Newberry AHCB Gen01',
                caution='Generalized shapes. Check neighbors, date, custody and source map before assigning jurisdiction.')

def evidence(d):
    out=[]
    for a in d['claims']:
        origins=collections.defaultdict(list)
        for item in a['evidence']:
            origins[item.get('original') or '?'].append(item['id'])
        gaps=[k for k in ('search','citations','correlation','conflicts_resolved','argument') if not a.get(k)]
        out.append(dict(id=a['id'],origin_groups=dict(origins),known_origins=len(set(origins)-{'?'}),
                        review=gaps,conflict=a.get('alternatives',[]) if not a.get('conflicts_resolved') else [],
                        decision='Review required' if gaps else 'Ready for human review'))
    return out

def media(root):
    from collections import defaultdict
    groups=defaultdict(list)
    hashes={}
    try:
        from PIL import Image,ImageOps
    except ImportError:
        Image=None
    invalid=[]
    signatures={'.jpg':(b'\xff\xd8\xff',),'.png':(b'\x89PNG\r\n\x1a\n',),
                '.tif':(b'II*\0',b'MM\0*'),'.webp':(b'RIFF',),'.gif':(b'GIF87a',b'GIF89a'),'.pdf':(b'%PDF-',)}
    signatures.update({'.jpeg':signatures['.jpg'],'.tiff':signatures['.tif']})
    similar=[]
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or not p.is_file() or '13_ssn_originals' in [x.lower() for x in p.parts] or root not in p.resolve().parents:continue
        key=str(p.relative_to(root))
        h=digest(p)
        groups[h].append(key)
        ext=p.suffix.lower()
        if ext not in signatures:continue
        with p.open('rb') as stream:header=stream.read(12)
        if not header.startswith(signatures[ext]) or (ext=='.webp' and header[8:]!=b'WEBP'):
            invalid.append(key)
            continue
        if Image and ext!='.pdf':
            try:
                with Image.open(p) as im:
                    g=ImageOps.exif_transpose(im).convert('L').resize((9,8))
                    bits=sum((g.getpixel((i,j))>g.getpixel((i+1,j)))<<(8*j+i) for i in range(8) for j in range(8))
            except (OSError,ValueError,Image.DecompressionBombError):
                invalid.append(key)
                continue
            for other,(old,sha) in hashes.items():
                if sha!=h and bin(bits^old).count('1')<=5:similar.append([other,key])
            hashes[key]=(bits,h)
    return dict(invalid_media=invalid,sha256=dict(groups),near_duplicates=similar,visual_review='dHash candidates' if Image else 'Skipped, Pillow unavailable')

def checkpoint(path,restore=None):
    path=path.absolute()
    require(not path.is_symlink() and path.is_file() and path.suffix.lower() in ('.json','.md','.ged','.html','.csv'),
            'Select a single regular project data file')
    folder=path.parent/'.history'
    require(not folder.is_symlink(),'Linked history')
    folder.mkdir(exist_ok=True,mode=0o700)
    current=digest(path)
    target=folder/(current+'.bak')
    require(not target.is_symlink(),'Linked backup')
    if not target.exists():
        with target.open('xb') as f, path.open('rb') as src:shutil.copyfileobj(src,f)
    require(digest(target)==current,'Backup mismatch')
    log=folder/'changes.jsonl'
    require(not log.is_symlink(),'Linked log')
    def entries():
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    if restore:
        require(any(e['file']==path.name and e['hash']==restore for e in entries()) and re.fullmatch('[0-9a-f]{64}',restore),'Unknown revision')
        old=folder/(restore+'.bak')
        require(not old.is_symlink() and digest(old)==restore,'Damaged backup')
    with log.open('a') as f:
        f.write(json.dumps(dict(file=path.name,hash=current,restore=restore,time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
    if restore:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f,old.open('rb') as src:
            shutil.copyfileobj(src,f)
        require(digest(path)==current and digest(Path(f.name))==restore,'Concurrent edit or copy failure')
        os.replace(f.name,path)
    return dict(saved=current,active=digest(path))

def variants(d):
    """Order query candidates only. Never assign these as names."""
    import unicodedata
    def plain(s):
        return ''.join(ch for ch in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(ch))
    def sound(s):
        letters=re.sub('[^a-z]','',plain(s))
        if not letters:return ''
        codes={c:str(k) for k,a in enumerate(['','bfpv','cgjkqsxz','dt','l','mn','r']) for c in a}
        digits=''
        prev=codes.get(letters[0])
        for c in letters[1:]:
            if c in 'hw':continue
            n=codes.get(c)
            if n and n!=prev:digits+=n
            prev=n
        return (letters[0].upper()+digits+'000')[:4]
    result={}
    for n in [d['surname']]+d.get('aliases',[]):
        require(isinstance(n,str) and n.strip(),'Supply surname forms')
        result[n]='supplied'
        word=plain(n)
        result.setdefault(word,'diacritic search')
        for a,b in [('rn','m'),('m','rn'),('ie','y'),('y','ie'),('ph','f'),('f','ph'),('ck','k'),('sch','sh')]:
            if a in word:result.setdefault(word.replace(a,b,1),'spelling or OCR lead')
        code=sound(n)
        if code:
            for candidate in d.get('index',[]):
                if sound(candidate)==code:result.setdefault(candidate,'English Soundex lead '+code)
    return result

def overlay(d):
    """Normalize reviewed WGS84 GeoJSON into dated lines for the atlas."""
    result=[]
    def paths(g):
        c=g['coordinates']
        k=g['type']
        if k=='LineString':return [c]
        if k in ('MultiLineString','Polygon'):return c
        if k=='MultiPolygon':return [r for poly in c for r in poly]
        raise ValueError('Use geographic polygons or lines')
    for feature in d['features']:
        p=feature['properties']
        lines=paths(feature['geometry'])
        require(p['source'] and p['title'] and type(p['start'])==type(p['end'])==int and
                p['start']<=p['end'],'Provide provenance and inclusive years')
        for line in lines:
            require(len(line)>1 and all(len(pt)==2 and -180<=pt[0]<=180 and -90<=pt[1]<=90 for pt in line),
                    'Use WGS84 longitude and latitude')
        result.append(dict(title=p['title'],source=p['source'],start=p['start'],end=p['end'],lines=lines))
    return result

def migrate(path):
    data=load(path)
    require(isinstance(data,dict) and isinstance(data.get('people'),list) and isinstance(data.get('research',{}),dict) and
            data.get('research',{}).keys()<=set('queue changes conflicts assessments milestones chapters places overlays'.split()),
            'Expected compatible Atlas.json')
    changed=False
    for k in 'queue changes conflicts assessments milestones chapters places overlays'.split():
        if k not in data.setdefault('research',{}):
            changed=True
            data['research'][k]=[]
    if not changed:return {'changed':False}
    before=checkpoint(path)
    with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as tmp:
        json.dump(data,tmp,ensure_ascii=False,indent=2,allow_nan=False)
    require(load(tmp.name)==data and digest(path)==before['active'],'Snapshot changed. Review before retrying.')
    os.replace(tmp.name,path)
    return dict(changed=True,previous=before['active'])

if __name__=='__main__':
    import sys
    if sys.argv[1:2] == ['restore-photo']:
        from scripts.photos import main
        main(sys.argv[2:])
        raise SystemExit(0)
    parser=argparse.ArgumentParser(description=__doc__,epilog='Family photographs: research.py restore-photo --help')
    parser.add_argument('action',choices=['case','queue','dna','jurisdiction','evidence','media','checkpoint','restore','ocr','overlay','migrate','variants'])
    parser.add_argument('path',type=Path)
    parser.add_argument('revision',nargs='?')
    args=parser.parse_args()
    p=args.path
    try:
        require('13_ssn_originals' not in [s.lower() for s in p.resolve().parts],'Restricted path')
        if args.action=='case':
            from scripts import casework
            result=casework.run(p,queue,checkpoint)
            if isinstance(result,str):
                print(result,end='')
                raise SystemExit(0)
        elif args.action=='migrate':result=migrate(p)
        elif args.action=='media':
            require(p.is_dir() and not p.is_symlink(),'Choose a media directory')
            result=media(p.resolve())
        elif args.action=='ocr':
            result={'draft':subprocess.run(['tesseract',str(p.resolve()),'stdout'],check=True,capture_output=True,text=True).stdout}
        elif args.action in ('checkpoint','restore'):
            require(args.action!='restore' or args.revision,'Supply a revision hash')
            result=checkpoint(p,args.revision if args.action=='restore' else None)
        else:result={'variants':variants,'overlay':overlay,'queue':queue,'dna':dna,'jurisdiction':jurisdiction,'evidence':evidence}[args.action](load(p))
        if args.action == 'case':
            print(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False))
        else:
            print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    except (KeyError,ValueError,TypeError,IndexError,AttributeError,OSError,subprocess.SubprocessError) as exc:
        parser.error(str(exc) if args.action!='dna' else 'Check consent, purpose, retention and pseudonymous match data.')
