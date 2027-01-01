"""Read-only local review. All results require human interpretation."""
import argparse
import collections
import datetime
import difflib
import hashlib
import json
import re
from graphlib import TopologicalSorter
from pathlib import Path


def compare(d):
    a, b = d['readings']
    if not d['image_id'] or not a['reader'] or not b['reader'] or a['reader'] == b['reader']:
        raise ValueError('Supply two separate reading IDs and a common image ID')
    x, y = a['text'], b['text']
    if not x.strip() or not y.strip():
        raise ValueError('Incomplete reading')
    edits = [dict(change=op, first=x[i:j], second=y[k:l], offsets=[i,k])
             for op,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes() if op!='equal']
    return dict(image=d['image_id'], differences=edits, status='inspect image' if edits else 'agreement only')


def pedigree(d):
    if d.get('consent') is not True or not d.get('scope') or not d.get('retention'):
        raise ValueError('Require consent, scope and retention')
    parents, person = d['parents'], d['subject']
    for key, values in parents.items():
        if not re.fullmatch(r'[A-Za-z][\w-]{0,31}',key) or not isinstance(values,list) or len(values)>2 or len(set(values))!=len(values) or not set(values)<=parents.keys():
            raise ValueError('Use pseudonyms and up to two distinct documented parents per person')
    order = list(TopologicalSorter(parents).static_order())
    if person not in parents:
        raise ValueError('Missing subject')
    counts = collections.Counter({person:1})
    for node in reversed(order):
        if counts[node]:
            for parent in parents[node]:
                counts[parent] += counts[node]
    x, y, edges = d.get('trio',[]), {}, d.get('segments',[])
    if edges or x:
        if len(x)!=3 or len(set(x))!=3 or not set(x)<=parents.keys():
            raise ValueError('Supply three distinct known IDs')
        for a,b,build,chrom,start,end in edges:
            if a==b or not {a,b}<=set(x) or not build or type(chrom)!=int or not 1<=chrom<=22 or not 0<=start<end:
                raise ValueError('Check autosomal pair and coordinates')
            bucket = y.setdefault((build,chrom),collections.defaultdict(list))
            bucket[tuple(sorted([a,b]))].append((start,end))
    spans = []
    for (build,chrom),pairs in y.items():
        if len(pairs)!=3:
            continue
        # Sweep half-open intervals, counting overlapping calls once per pair.
        events = collections.defaultdict(collections.Counter)
        for pair,segments in pairs.items():
            for start,end in segments:
                events[start][pair]+=1
                events[end][pair]-=1
        active=collections.Counter()
        left=None
        for point in sorted(events):
            active.update(events[point])
            if all(active[k]>0 for k in pairs):
                if left is None:
                    left=point
            elif left is not None:
                spans.append([build,chrom,left,point])
                left=None
    return dict(repeated_paths={k:v for k,v in counts.items() if v>1},three_pair_intersections=spans,
                caution='Check segment quality, phasing and alternate ancestors. No relationship assignment.')


def ged(path):
    lines = path.read_text(encoding='utf-8-sig').splitlines()
    errors, records, refs, unsourced = [], {}, [], []
    previous, current = -1, None
    if lines[:1]!=['0 HEAD'] or lines[-1:]!=['0 TRLR']:
        errors.append('Check header and trailer')
    for number,line in enumerate(lines,1):
        match=re.fullmatch(r'(\d+) (?:(@[^@ ]+@) )?([A-Za-z0-9_]+)(?: (.*))?',line)
        if not match:
            errors.append(f'Line {number}: malformed')
            continue
        level,key,tag,value=match.groups()
        level=int(level)
        if level>previous+1 or (level and key):
            errors.append(f'Line {number}: invalid nesting')
        previous=level
        if level==0:
            current=key
            if key:
                if key in records:
                    errors.append(f'Line {number}: duplicate ID')
                records[key]=[tag,[]]
            elif tag not in ('HEAD','TRLR'):
                errors.append(f'Line {number}: missing ID')
        if current:
            records[current][1].append(line)
        if value and value!='@VOID@' and re.fullmatch(r'@[^@ ]+@',value):
            refs.append((number,tag,value))
    types={'HUSB':'INDI','WIFE':'INDI','CHIL':'INDI','FAMS':'FAM','FAMC':'FAM','SOUR':'SOUR','OBJE':'OBJE'}
    for n,tag,target in refs:
        if target not in records or (tag in types and records[target][0]!=types[tag]):
            errors.append(f'Line {n}: missing or mistyped reference')
    fingerprints={}
    for key,(tag,block) in records.items():
        fingerprints[key]=hashlib.sha256('\n'.join(block).encode()).hexdigest()
        if tag in ('INDI','FAM') and not any(re.match(r'\d+ SOUR ',line) for line in block):
            unsourced.append(key)
    return dict(errors=errors,without_source_tag=unsourced,records=len(records)),fingerprints


def audit(path, before=None):
    report,new=ged(path)
    if before:
        old_report,old=ged(before)
        report.update(previous_errors=old_report['errors'],added=sorted(new.keys()-old.keys()),
                      removed=sorted(old.keys()-new.keys()),
                      changed=sorted(k for k in new.keys() & old.keys() if new[k]!=old[k]))
    return report


def calendar(d):
    year,month,day=map(int,d['julian'].split('-'))
    if not 1<=year<=9999 or not 1<=month<=12 or not 1<=day<=[31,28+int(year%4==0),31,30,31,30,31,31,30,31,30,31][month-1]:
        raise ValueError('Invalid Julian date')
    y=year-int(month<=2)
    shift=y//100-y//400-2
    result=datetime.date(year,month,1)+datetime.timedelta(days=day-1+shift)
    return dict(original=d['julian'],gregorian=result.isoformat(),days=shift)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['compare','pedigree','ged','calendar'])
    parser.add_argument('file',type=Path)
    parser.add_argument('--before',type=Path)
    args=parser.parse_args()
    try:
        if args.action=='ged':
            out=audit(args.file,args.before)
        else:
            handler={'compare':compare,'pedigree':pedigree,'calendar':calendar}[args.action]
            out=handler(json.loads(args.file.read_text(encoding='utf-8-sig')))
    except (KeyError,ValueError,TypeError,OSError,OverflowError,AttributeError):
        parser.error('Check input file, identifiers, permissions and schema')
    print(json.dumps(out,ensure_ascii=False,indent=2))
    if out.get('errors'):
        raise SystemExit(1)
