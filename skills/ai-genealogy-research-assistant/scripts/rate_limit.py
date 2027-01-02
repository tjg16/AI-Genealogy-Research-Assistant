"""Shared, local reservations for research requests. This helper never uses the network."""
import argparse
import hashlib
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

CATALOG = Path(__file__).resolve().parents[1] / 'assets/sources.json'
ALIASES = {
    '1950census.archives.gov': 'archives.gov', 'catalog.archives.gov': 'archives.gov',
    'digital.archives.alabama.gov': 'archives.alabama.gov',
    'digitalprairieok.net': 'digitalprairie.ok.gov', 'archivesindex.sc.gov': 'scdah.sc.gov',
}
SUBSCRIPTIONS = {'ancestry.com', 'fold3.com', 'newspapers.com', 'archion.de',
                 'myheritage.com', 'findmypast.com', 'genealogybank.com'}
NEWSPAPERS = {'loc.gov', 'newspaperfinder.com', 'virginiachronicle.com', 'wyomingnewspapers.org',
              'gahistoricnewspapers.galileo.usg.edu', 'paperspast.natlib.govt.nz',
              'newspapers.uflib.ufl.edu', 'gateway.okhistory.org', 'historicnewspapers.sc.edu',
              'nyshistoricnewspapers.org', 'panewsarchive.psu.edu', 'thecatholicnewsarchive.org',
              'fultonhistory.com'}
OUTCOMES = ('ok', 'failed', 'timeout', '429', '503', '403', 'captcha', 'login', 'interrupted')


def provider(host):
    host = host.lower().rstrip('.').removeprefix('www.')
    if not re.fullmatch(r'(?:[a-z0-9-]+\.)+[a-z]{2,}', host):
        raise ValueError('Use a source ID or public hostname only')
    for domain in SUBSCRIPTIONS | {'familysearch.org', 'archive.org', 'loc.gov', 'archives.gov'}:
        if host.endswith('.' + domain):
            return domain
    return ALIASES.get(host, host)


def defaults(host):
    if host == 'familysearch.org' or host in NEWSPAPERS:
        return 15, 80
    if host in SUBSCRIPTIONS:
        return 20, 60
    if host.endswith(('.gov', '.gov.uk', '.gov.au', '.govt.nz')) or host == 'floridamemory.com':
        return 10, 100
    return 20, 50


def database():
    base = os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state'
    return Path(base)/'ai-genealogy-research-assistant'/'requests'/'limits.sqlite3'


def stamp(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def retry_after(value, now):
    value = str(value or '').strip()
    try:
        if re.fullmatch('[0-9]+', value):
            return now + int(value)
        date = parsedate_to_datetime(value)
        return date.timestamp() if date.tzinfo else 0
    except (TypeError, ValueError, OverflowError, OSError):
        return 0


@contextmanager
def transaction(host):
    path = database()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('''CREATE TABLE IF NOT EXISTS providers (
                host TEXT PRIMARY KEY, salt TEXT, spacing INTEGER, hourly INTEGER,
                until REAL DEFAULT 0, hold TEXT, failures INTEGER DEFAULT 0)''')
            db.execute('''CREATE TABLE IF NOT EXISTS requests (
                token TEXT PRIMARY KEY, host TEXT, fingerprint TEXT, started REAL,
                ended REAL, outcome TEXT)''')
            # Preserve active reservations and cooldowns from 5.3 installations.
            if 'target' not in {col['name'] for col in db.execute('PRAGMA table_info(requests)')}:
                db.execute('ALTER TABLE requests ADD COLUMN target TEXT')
            db.execute('CREATE UNIQUE INDEX IF NOT EXISTS active ON requests(host) WHERE ended IS NULL')
            db.execute('CREATE INDEX IF NOT EXISTS recent ON requests(host,started)')
            db.execute('INSERT OR IGNORE INTO providers(host,salt) VALUES (?,?)',
                       (host, secrets.token_hex(16)))
            now = time.time()
            db.execute('DELETE FROM requests WHERE ended <= ?', (now-86400,))
            row = db.execute('SELECT * FROM providers WHERE host=?', (host,)).fetchone()
            yield db, row, now
    finally:
        db.close()


def reserve(host, work=None, *, target=None):
    """Return status only when work is omitted. Commit the reservation before doing I/O."""
    host = provider(host)
    with transaction(host) as (db, row, now):
        spacing, hourly = defaults(host)
        spacing = row['spacing'] or spacing
        hourly = row['hourly'] or hourly
        recent = db.execute('''SELECT started,ended,token FROM requests WHERE host=?
            AND (ended IS NULL OR ended>?) ORDER BY started DESC''', (host, now-3600)).fetchall()
        starts = [r['started'] for r in recent if r['started'] > now-3600]
        result = dict(provider=host, spacing=spacing, hourly=hourly, used=len(starts))
        active = next((r for r in recent if r['ended'] is None), None)
        if active:
            return dict(result, status='busy', active=active['token'], started=stamp(active['started']))
        if row['hold']:
            return dict(result, status='held', reason=row['hold'])
        until = max(row['until'], recent[0]['ended'] + spacing if recent else 0,
                    starts[hourly-1]+3600 if len(starts) >= hourly else 0)
        if until > now:
            return dict(result, status='cooldown', retry=stamp(until),
                        reason='provider' if row['until'] > now else 'pacing')
        if work is None:
            return dict(result, status='ready')
        if not work.strip() or work == 'browser:':
            raise ValueError('Supply a stable, non-sensitive work key')
        fingerprint = hashlib.sha256((row['salt']+work).encode()).hexdigest()
        target_id = hashlib.sha256((row['salt']+target).encode()).hexdigest() if target else None
        prior = db.execute("""SELECT ended FROM requests WHERE host=? AND (fingerprint=? OR target=?)
                            AND outcome='ok' ORDER BY ended DESC LIMIT 1""",
                           (host, fingerprint, target_id)).fetchone()
        if prior:
            return dict(result, status='duplicate', completed=stamp(prior['ended']),
                        retry=stamp(prior['ended']+86400))
        token = secrets.token_hex(16)
        db.execute('INSERT INTO requests(token,host,fingerprint,started,target) VALUES (?,?,?,?,?)',
                   (token,host,fingerprint,now,target_id))
        return dict(result, status='reserved', token=token, used_after=len(starts)+1)


def checkpoint(host, key):
    """Look up the most recent attempt using the same opaque browser work key."""
    host = provider(host)
    with transaction(host) as (db, row, _now):
        fingerprint = hashlib.sha256((row['salt']+'browser:'+key.strip()).encode()).hexdigest()
        last = db.execute("""SELECT started,ended,outcome FROM requests WHERE host=? AND fingerprint=?
                          ORDER BY started DESC LIMIT 1""", (host,fingerprint)).fetchone()
        if not last:
            return dict(provider=host,status='unknown')
        return dict(provider=host,status=last['outcome'] or 'busy',started=stamp(last['started']),
                    ended=stamp(last['ended']) if last['ended'] else None)


def finish(host, token, outcome, retry=None):
    host = provider(host)
    if outcome not in OUTCOMES:
        raise ValueError('Unknown outcome')
    with transaction(host) as (db, row, now):
        changed = db.execute('''UPDATE requests SET ended=?, outcome=?
            WHERE host=? AND token=? AND ended IS NULL''', (now,outcome,host,token))
        if not changed.rowcount:
            raise ValueError('No matching active request')
        failures = 0 if outcome == 'ok' else min(row['failures']+1, 6)
        delay = {'429': 1800, '503': 900, 'interrupted': 900}.get(outcome, 0)
        if outcome in ('timeout', 'failed'):
            delay = min(3600, 120 * 2**(failures-1))
        hold = outcome if outcome in ('403','captcha','login') else None
        until = max(row['until'], now+delay, retry_after(retry, now))
        # Validate before committing so an invalid timestamp leaves the reservation intact.
        result = dict(provider=host, outcome=outcome, status='held' if hold else 'recorded')
        if until > now:
            result['retry'] = stamp(until)
        db.execute('UPDATE providers SET failures=?, until=?, hold=? WHERE host=?',
                   (failures,until,hold,host))
        return result


def main():
    sources = {r['id']:urlsplit(r['url']).hostname for r in json.loads(CATALOG.read_text(encoding='utf8'))}
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('status','start','finish','limits','resume','checkpoint'):
        cmd = commands.add_parser(action)
        cmd.add_argument('source', help='Source ID or public hostname')
        if action in ('start','checkpoint'):
            cmd.add_argument('key', help='Opaque task and page ID. Never enter names or credentials.')
        if action == 'finish':
            cmd.add_argument('token')
            cmd.add_argument('outcome', choices=OUTCOMES)
            cmd.add_argument('--retry-after', help='Seconds or HTTP date')
        if action == 'limits':
            cmd.add_argument('seconds', type=int)
            cmd.add_argument('hourly', type=int)
        if action == 'resume':
            cmd.add_argument('--access-confirmed', action='store_true', required=True)
    args = parser.parse_args()
    try:
        host = provider(sources.get(args.source,args.source))
        if args.action == 'checkpoint':
            result = checkpoint(host,args.key)
        elif args.action == 'finish':
            result = finish(host,args.token,args.outcome,args.retry_after)
        else:
            if args.action == 'limits':
                spacing, hourly = defaults(host)
                if args.seconds < spacing or not 1 <= args.hourly <= hourly:
                    raise ValueError(f'Use at least {spacing} seconds and 1 to {hourly} per hour')
                with transaction(host) as (db, _, _now):
                    db.execute('UPDATE providers SET spacing=?, hourly=? WHERE host=?',
                               (args.seconds,args.hourly,host))
            if args.action == 'resume':
                with transaction(host) as (db, _, _now):
                    db.execute('UPDATE providers SET hold=NULL WHERE host=?', (host,))
            result = reserve(host, 'browser:'+args.key.strip() if args.action=='start' else None)
    except (ValueError, OSError, sqlite3.Error, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result,indent=2))
    if args.action == 'start' and result['status'] != 'reserved':
        raise SystemExit(2)


if __name__ == '__main__':
    main()
