"""Local record reuse and compact research checks. Never contacts a website."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote_plus, urlsplit

from scripts.locked import redact
from scripts.workflow import Project
from research import evidence


def acquire(root, url, extract=None, refresh=False, show=False):
    parsed = urlsplit(url)
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username is not None:
        raise ValueError('Use a permanent record URL without credentials')
    decoded = unescape(unquote_plus(url))
    if redact(decoded) != decoded or redact(url) != url:
        raise ValueError('Use a record URL without sensitive identifiers')
    folder = root/'.record-cache'
    key = sha256(url.encode()).hexdigest()
    path = folder/(key+'.json')
    if folder.is_symlink() or path.is_symlink():
        raise ValueError('Unsafe cache path')
    hit = path.exists() and not refresh
    if hit:
        row = json.loads(path.read_text(encoding='utf8'))
        if row['url'] != url or sha256(row['extract'].encode()).hexdigest() != row['fingerprint']:
            raise ValueError('Cached extract changed. Review and refresh it.')
    elif extract is None:
        return dict(hit=False)
    else:
        text = redact(unescape(extract.read_text(encoding='utf8')))
        if not text.strip():
            raise ValueError('Empty extract')
        row = dict(url=url, dateRead=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                   fingerprint=sha256(text.encode()).hexdigest(), extract=text)
        folder.mkdir(mode=0o700,exist_ok=True)
        with NamedTemporaryFile('w',dir=folder,encoding='utf8',delete=False) as tmp:
            json.dump(row,tmp,ensure_ascii=False)
        os.replace(tmp.name,path)
    if not show:
        row.pop('extract')
    return dict(hit=hit,**row)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest='action',required=True)
    cache = commands.add_parser('acquire')
    cache.add_argument('root',type=Path)
    cache.add_argument('url')
    cache.add_argument('--extract',type=Path)
    cache.add_argument('--refresh',action='store_true')
    cache.add_argument('--show',action='store_true')
    for name in ('coverage','views','evidence-check'):
        commands.add_parser(name).add_argument('file',type=Path)
    args = cli.parse_args()
    if args.action=='acquire':
        result=acquire(args.root,args.url,args.extract,args.refresh,args.show)
    else:
        data=json.loads(args.file.read_text(encoding='utf8'))
        if args.action=='evidence-check':
            result=evidence(data)
        elif args.action=='coverage':
            result=Project(data).issues
        else:
            result={key:len(data.get(key,[])) for key in ('people','families','sources','media')}
    print(json.dumps(redact(result),ensure_ascii=False))


if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,OSError,TypeError):
        raise SystemExit('Check the record URL, input and local cache. No details displayed.')
