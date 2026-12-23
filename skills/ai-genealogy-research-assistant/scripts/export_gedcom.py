"""Write a scoped FamilySearch GEDCOM 7.0.18 file from reviewed JSON. Python 3.9+."""
import argparse
import datetime
import json
import re
from collections import defaultdict
from graphlib import TopologicalSorter
from pathlib import Path

VERSION = '7.0.18'
MONTHS = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
TYPES = {'people': 'INDI', 'families': 'FAM', 'sources': 'SOUR', 'media': 'OBJE'}
COMMON = {'id', 'notes', 'events', 'citations', 'media'}
BAD = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff\ufffe\uffff]')
SSN = re.compile(r'(?<!\d)\d{3}[- ]?\d{2}[- ]?\d{4}(?!\d)')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def fields(obj, allowed, required=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys() <= set(allowed),
            'Unknown or missing fields. Allowed: ' + ', '.join(sorted(allowed)))


def items(obj, key):
    value = obj.get(key, [])
    require(isinstance(value, list), key + ' must be an array')
    return value


def string(value, multiline=False):
    require(isinstance(value, str) and value.strip() and not BAD.search(value),
            'Invalid or blank text field')
    require(not SSN.search(value), 'Possible SSN. Review the input before exporting.')
    require(multiline or not re.search(r'[\r\n]', value), 'Unexpected line break')
    return value


def identifier(value):
    require(re.fullmatch('[A-Z][A-Z0-9_]*', string(value)) and value != 'VOID',
            'Use unique uppercase record IDs with letters, numbers and underscores')
    return value


def date_span(value):
    match = re.fullmatch(r'(?:(?:([1-9]|[12][0-9]|3[01]) )?([A-Z]{3}) )?([1-9][0-9]{0,3})', value)
    require(match, 'Expected Gregorian year, MON YYYY or D MON YYYY')
    day, month, year = match.groups()
    year = int(year)
    require(not month or month in MONTHS, 'Invalid month')
    mon = MONTHS.index(month) + 1 if month else 1
    start = datetime.date(year, mon, int(day or 1))
    if day:
        return start, start
    if not month or mon == 12:
        return start, datetime.date(year, 12, 31)
    return start, datetime.date(year, mon + 1, 1) - datetime.timedelta(days=1)


def date(value):
    value = string(value)
    for prefix, sep in [('BET ', ' AND '), ('FROM ', ' TO ')]:
        if value.startswith(prefix) and sep in value:
            left, right = value[len(prefix):].split(sep, 1)
            require(date_span(left)[0] <= date_span(right)[1], 'Reversed date interval')
            return value
    date_span(re.sub(r'^(ABT|CAL|EST|BEF|AFT|FROM|TO) ', '', value))
    return value


def validate_links(data):
    fields(data, TYPES, ['people'])
    require(items(data, 'people'), 'No individuals supplied')
    seen, people = set(), set()
    for key in TYPES:
        for obj in items(data, key):
            require(isinstance(obj, dict), 'Expected a record object')
            key_id = identifier(obj.get('id'))
            require(key_id not in seen, 'Duplicate record ID')
            seen.add(key_id)
            if key == 'people':
                people.add(key_id)
    links = defaultdict(list)
    graph = TopologicalSorter()
    for family in items(data, 'families'):
        fields(family, COMMON | {'husband', 'wife', 'children'}, ['id'])
        members = set()
        for role in ('husband', 'wife'):
            if role in family:
                person = identifier(family[role])
                require(person in people and person not in members, 'Invalid or repeated partner')
                links[person].append(('FAMS', family['id'], None))
                members.add(person)
        parents = tuple(members)
        for child in items(family, 'children'):
            fields(child, ['person', 'pedigree'], ['person'])
            person = identifier(child['person'])
            require(person in people and person not in members, 'Invalid or repeated child')
            members.add(person)
            kind = child.get('pedigree')
            if 'pedigree' in child:
                require(kind in ('BIRTH', 'ADOPTED', 'FOSTER', 'SEALING'), 'Invalid pedigree')
            if kind in (None, 'BIRTH'):
                graph.add(person, *parents)
            links[person].append(('FAMC', family['id'], kind))
        require(members, 'Empty family')
    graph.prepare()
    return links


def render(data, directory):
    links = validate_links(data)
    lines = ['0 HEAD', '1 GEDC', '2 VERS ' + VERSION, '1 SOUR AI-Genealogy-Research-Assistant']
    sources = {r['id'] for r in items(data, 'sources')}
    media = {r['id'] for r in items(data, 'media')}

    def text(level, tag, value, multiline=False):
        parts = string(value, multiline).replace('\r\n', '\n').replace('\r', '\n').split('\n')
        for i, part in enumerate(parts):
            prefix = f'{level+1} CONT' if i else f'{level} {tag}'
            if part.startswith('@'):
                part = '@' + part
            lines.append(prefix + (' ' + part if part else ''))

    def evidence(obj, level):
        for note in items(obj, 'notes'):
            text(level, 'NOTE', note, True)
        for citation in items(obj, 'citations'):
            fields(citation, ['source', 'page'], ['source'])
            ref = identifier(citation['source'])
            require(ref in sources, 'Unknown source')
            lines.append(f'{level} SOUR @{ref}@')
            if 'page' in citation:
                text(level + 1, 'PAGE', citation['page'])
        for ref in items(obj, 'media'):
            require(identifier(ref) in media, 'Unknown media')
            lines.append(f'{level} OBJE @{ref}@')

    def events(obj, allowed):
        for event in items(obj, 'events'):
            fields(event, ['tag', 'date', 'place', 'notes', 'citations', 'media'], ['tag'])
            tag = string(event['tag'])
            require(tag in allowed.split(), 'Unsupported event tag')
            lines.append('1 ' + tag + ('' if 'date' in event or 'place' in event else ' Y'))
            if 'date' in event:
                text(2, 'DATE', date(event['date']))
            if 'place' in event:
                text(2, 'PLAC', event['place'])
            evidence(event, 2)

    for category, tag in TYPES.items():
        for obj in items(data, category):
            key = obj['id']
            lines.append(f'0 @{key}@ {tag}')
            if tag == 'INDI':
                fields(obj, COMMON | {'names', 'sex'})
                for name in items(obj, 'names'):
                    require(string(name).count('/') in (0, 2), 'Unpaired surname delimiters')
                    text(1, 'NAME', name)
                if 'sex' in obj:
                    require(obj['sex'] in ('M', 'F', 'X', 'U'), 'Invalid sex code')
                    text(1, 'SEX', obj['sex'])
                events(obj, 'BIRT DEAT BURI CREM BAPM CHR CENS EMIG IMMI NATU GRAD RETI')
                for relation, family, kind in links[key]:
                    lines.append(f'1 {relation} @{family}@')
                    if kind:
                        text(2, 'PEDI', kind)
                evidence(obj, 1)
            elif tag == 'FAM':
                for role, label in [('husband', 'HUSB'), ('wife', 'WIFE')]:
                    if role in obj:
                        lines.append(f'1 {label} @{obj[role]}@')
                for child in items(obj, 'children'):
                    lines.append('1 CHIL @' + child['person'] + '@')
                events(obj, 'MARR DIV ANUL CENS ENGA MARB MARL MARC DIVF')
                evidence(obj, 1)
            elif tag == 'SOUR':
                fields(obj, ['id', 'title', 'author', 'publication', 'notes', 'media'], ['title'])
                for field, label in [('title', 'TITL'), ('author', 'AUTH'), ('publication', 'PUBL')]:
                    if field in obj:
                        text(1, label, obj[field], True)
                evidence(obj, 1)
            else:
                fields(obj, ['id', 'file', 'mime', 'title', 'notes', 'citations'], ['file', 'mime'])
                path = string(obj['file'])
                require(re.fullmatch(r'[A-Za-z0-9._/-]+', path) and
                        not any(p in ('', '.', '..') for p in path.split('/')), 'Unsafe media path')
                dest = (directory / path).resolve()
                require(directory.resolve() in dest.parents and dest.is_file() and dest.stat().st_size,
                        'Missing, empty or external media file')
                require(re.fullmatch(r'[a-z0-9]+/[a-z0-9.+-]+', string(obj['mime'])), 'Invalid MIME type')
                text(1, 'FILE', path)
                text(2, 'FORM', obj['mime'])
                if 'title' in obj:
                    text(2, 'TITL', obj['title'])
                evidence(obj, 1)
    lines.append('0 TRLR')
    return ('\n'.join(lines) + '\n').encode('utf-8-sig')


def check_output(raw):
    """Check the emitted subset, including the type of every pointer and reverse edge."""
    lines = raw.decode('utf-8-sig').splitlines()
    require(lines[:3] == ['0 HEAD', '1 GEDC', '2 VERS ' + VERSION] and
            lines[-1] == '0 TRLR', 'Bad frame')
    records, refs, forward, reverse = {}, [], set(), set()
    previous = 0
    for line in lines[1:-1]:
        level, rest = line.split(' ', 1)
        level = int(level)
        require(level <= previous + 1, 'Skipped level')
        previous = level
        if not level:
            xref, tag = rest.split(' ')
            require(tag in TYPES.values() and xref not in records, 'Invalid record')
            records[xref] = tag
        else:
            tag, _, value = rest.partition(' ')
            if re.fullmatch(r'@[A-Z][A-Z0-9_]*@', value):
                refs.append((value, {'FAMC':'FAM', 'FAMS':'FAM', 'CHIL':'INDI', 'HUSB':'INDI',
                                    'WIFE':'INDI', 'OBJE':'OBJE', 'SOUR':'SOUR'}[tag]))
                if tag in ('FAMC', 'FAMS'):
                    reverse.add((value, xref, tag))
                if tag in ('HUSB', 'WIFE', 'CHIL'):
                    forward.add((xref, value, 'FAMC' if tag == 'CHIL' else 'FAMS'))
    require(all(records.get(key) == tag for key, tag in refs), 'Unresolved or mistyped reference')
    require(forward == reverse, 'Nonreciprocal family')
    return {tag: list(records.values()).count(tag) for tag in TYPES.values()}


def unique_object(pairs):
    require(len(dict(pairs)) == len(pairs), 'Duplicate JSON key')
    return dict(pairs)


def export(data, target):
    require(target.suffix.lower() == '.ged', 'Choose a new .ged path')
    raw = render(data, target.parent)
    counts = check_output(raw)
    require(counts == {tag: len(items(data, key)) for key, tag in TYPES.items()}, 'Record count mismatch')
    with target.open('xb') as out:
        out.write(raw)
    saved = target.read_bytes()
    require(saved == raw and check_output(saved) == counts, 'Output verification failed')
    return counts


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    try:
        project = json.loads(args.input.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object)
        print('GEDCOM', VERSION, 'saved and internally checked:', export(project, args.output))
    except (ValueError, OSError, TypeError, KeyError) as error:
        cli.error(str(error))
