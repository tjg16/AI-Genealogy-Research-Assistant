"""Bounded, local screening of an explicitly staged publication directory."""
import argparse
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import unquote
from zipfile import ZipFile, BadZipFile

PATTERNS = {
    'private path': r'(?i)(?:/(?:users|home)/|[a-z]:[\\/]users[\\/])[^\s/\\]+',
    'working file': r'(?i)(?:13_ssn_originals|Casework\.json|ProjectState\.json|SessionHandoff\.md|NeedsAttention\.md|\.history/)',
    'email': r'(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b',
    'credential': r'(?i)(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[a-z0-9]{24,}|github_pat_[a-z0-9_]{30,}|(?:token|password|api_key|access_token|signature)\s*=\s*[\w-]{12,}|bearer\s+[\w.-]{16,})',
    'identifier': r'(?<!\w)\d{3}[- ]\d\d[- ]\d{4}(?!\w)|(?<![\w.])\d{9}(?![\w.])',
    'merge residue': r'(?m)^(?:<{7} |>{7} )',
}
LIMIT = 16*1024*1024


def scan(folder, private=(), release=False):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('Select an ordinary staged folder')
    names = [' '.join(n.replace('/','').casefold().split()) for n in private if n.strip()]
    findings = []
    count = 0

    def inspect(name, raw, location):
        nonlocal count
        count += 1
        flags = set()
        try:
            text = raw.decode('utf-8-sig') if raw is not None else ''
        except UnicodeDecodeError:
            text = ''
            flags.add('manual review')
        if raw is None or '\x00' in text:
            flags.add('manual review')
        decoded = unquote(unescape(name+'\n'+text))
        for label, pattern in PATTERNS.items():
            sample = decoded
            if label == 'identifier' and name.endswith('.html'):
                # Long integer sequences in SVG paths can resemble space-separated identifiers.
                sample = re.sub(r'"M[0-9MmLlHhVvZz .,\-]{80,}"', '""', decoded)
            if re.search(pattern, sample):
                flags.add(label)
        if names:
            normalized = ' '.join(decoded.replace('/','').casefold().split())
            if any(n in normalized for n in names):
                flags.add('restricted name')
        if flags:
            findings.append(dict(item=location,flags=sorted(flags)))

    def visit(path, location):
        for i, item in enumerate(sorted(path.iterdir()),1):
            label = location+str(i)
            if item.is_symlink():
                inspect(item.name,None,label)
            elif item.is_dir():
                inspect(item.name,b'',label)
                visit(item,label+'.')
            elif not item.is_file() or item.stat().st_size>LIMIT:
                inspect(item.name,None,label)
            elif item.suffix.lower()=='.zip':
                inspect(item.name,b'',label)
                try:
                    with ZipFile(item) as z:
                        if sum(m.file_size for m in z.infolist())>4*LIMIT:
                            inspect(item.name,None,label)
                            continue
                        for j, member in enumerate(z.infolist(),1):
                            raw = z.read(member) if member.file_size<=LIMIT and not member.flag_bits&1 else None
                            inspect(member.filename,raw,label+'#'+str(j))
                except (BadZipFile, RuntimeError, NotImplementedError):
                    inspect(item.name,None,label)
            else:
                inspect(item.name,item.read_bytes(),label)
    visit(folder,'')
    # Toolkit instructions intentionally name working files. A family publication must not.
    if release:
        for f in findings:
            f['flags'] = [k for k in f['flags'] if k!='working file']
        findings = [f for f in findings if f['flags']]
    return dict(checked=count,findings=findings,reviewRequired=bool(findings) or count==0)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--toolkit-release',action='store_true')
    args = parser.parse_args()
    report = scan(args.folder,release=args.toolkit_release)
    print(json.dumps(report))
    raise SystemExit(int(report['reviewRequired']))
