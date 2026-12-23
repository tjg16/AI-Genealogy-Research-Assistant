"""Compare the fictional export to the official FamilySearch GEDCOM release tables."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/ai-genealogy-research-assistant'
sys.path.insert(0,str(SKILL/'scripts'))
import export_gedcom as writer

def check(folder):
    def table(name):
        return [line.split('\t') for line in (folder/(name+'.tsv')).read_text(encoding='utf-8-sig').splitlines() if line]
    types={(parent,tag):child for parent,tag,child in table('substructures')}
    limits=defaultdict(dict)
    for parent,child,card in table('cardinalities'):
        limits[parent][child]=card.strip('{}').split(':')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'example.ged'
        writer.export(json.loads((SKILL/'assets/example.json').read_text(encoding='utf8')),path)
        lines=path.read_text(encoding='utf-8-sig').splitlines()
    if lines[:3]!=['0 HEAD','1 GEDC','2 VERS '+writer.VERSION] or lines[-1]!='0 TRLR':
        raise ValueError('Unexpected header, version or trailer')
    nodes=[('',Counter())]
    stack=nodes.copy()
    for i,line in enumerate(lines,1):
        words=line.split()
        level=int(words[0])
        tag=words[2] if words[1].startswith('@') else words[1]
        if level>=len(stack):
            raise ValueError(f'Line {i}: skipped a level')
        stack=stack[:level+1]
        parent,counts=stack[-1]
        # CONT is a physical line continuation, not a child structure.
        if tag=='CONT':
            if not parent.endswith('/NOTE'):
                raise ValueError('Unexpected continuation in fixture')
            continue
        child=types.get((parent,tag))
        if not child:
            raise ValueError(f'Line {i}: {tag} unavailable under {parent}')
        counts[child]+=1
        stack.append((child,Counter()))
        nodes.append(stack[-1])
    for parent,counts in nodes:
        for child,(lo,hi) in limits[parent].items():
            if counts[child]<int(lo) or (hi!='M' and counts[child]>int(hi)):
                raise ValueError(f'Check count for {child} under {parent}')
    print(f'Fixture passed structure and cardinality checks for GEDCOM {writer.VERSION} ({len(lines)} lines)')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables',type=Path,help='Use previously downloaded official TSV files offline')
    args=parser.parse_args()
    if args.tables:
        check(args.tables)
    else:
        repo='FamilySearch/GEDCOM'
        tag=subprocess.check_output(['gh','api','repos/'+repo+'/releases/latest','--jq','.tag_name'],text=True).strip()
        if tag!='v'+writer.VERSION:
            raise SystemExit(f'Official release is {tag}. Review exporter and tests before publishing.')
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['gh','release','download',tag,'--repo',repo,'--dir',tmp,
                            '-p','cardinalities.tsv','-p','substructures.tsv'],check=True)
            check(Path(tmp))
