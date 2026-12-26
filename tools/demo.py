"""Build the offline, fictional tour only. No user data or project paths as input."""
import base64
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills/ai-genealogy-research-assistant'
sys.path.insert(0,str(SKILL/'scripts'))
import build_atlas
from locked import lock

def specimen(place, year, tone, serial):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="920" height="610" viewBox="0 0 920 610">
    <rect width="920" height="610" fill="#faf1db"/>
    <rect x="23" y="23" width="874" height="564" stroke="{tone}" stroke-width="3" fill="none"/>
    <g fill="{tone}" font-family="Georgia,serif">
    <text x="66" y="98" font-size="27" letter-spacing="4">VALE  /  RESIDENCE INDEX</text>
    <text x="850" y="99" text-anchor="end" font-size="29">№ {serial}</text>
    <path stroke="{tone}" d="M65 132H855M65 316H855M65 438H855"/>
    <text x="66" y="260" font-size="88">Clara Vale</text>
    <text x="68" y="397" font-size="47">{place}</text>
    <text x="850" y="397" font-size="47" text-anchor="end">{year}</text>
    <text x="66" y="533" font-size="22" letter-spacing="3">FICTIONAL EXHIBIT · CREATED FOR THIS DEMO</text>
    </g></svg>"""
    return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()

with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    example=json.loads((SKILL/'assets/atlas-example.json').read_text())
    example['people'][3]['residences']=[dict(place='Crestview area, Florida',lat=30.76,lon=-86.57,date=y) for y in ('1910','1920')]
    cite=[dict(source='S1',page='Page 4')]
    example['research']=dict(
        queue=[dict(question='When did Clara move?',collection='Public city directories',access='free',reason='Narrow the 1931–1950 gap before checking subscription images.')],
        changes=[dict(date='2026-12-23',person='Clara Vale',field='1931 residence',before='Unlocated',after='Montréal',reason='Matched the household entry.',citations=cite)],
        conflicts=[dict(question='Which year was the sketchbook started?',alternatives=['1931 household note','1932 inventory description'],next='Compare the flyleaf with the inventory. Keep both dates open.')],
        assessments=[dict(claim='Clara lived in Montréal in 1931',rating='Probable',reason='A household entry places her there.',gaps='Seek a second independent record.',citations=cite)],
        chapters=[dict(title='A household in Montréal',text='Clara and Marion were recorded in the same city. The surviving entry offers a starting point for tracing the household across the next two decades.',citations=cite)],
        places=[dict(title='Crestview area, Florida',text='Compare the 1910 and 1920 entries at the same coordinates. The county changes in 1915. Check both the predecessor and successor counties for records. Source · Newberry Atlas of Historical County Boundaries.')])
    example['research']['gaps']=[dict(person='P4',nextRecord='A birth or baptism entry naming Jasper’s parents',collection='Identify the original register for the documented birthplace',reason='His parents are not supplied in the fictional tree.')]
    example['research']['timeline']=[dict(title='A home recorded in Montréal',date='1931',text='Clara appears in the household register in Montréal. The entry gives a place to begin comparing her family’s records across the next two decades.',people=['P1'],citations=cite)]
    example['people'][0]['checklist']=[dict(record='1931 household register',status='Citation only',citations=cite),dict(record='Sketchbook',status='Pending'),dict(record='City directories',status='Searching')]
    example['people'][0]['stories']=[dict(title='A gap in the notebooks',text='The register places Clara in Montréal in 1931. A later card names Boston. Neither entry gives a travel date.',citations=cite)]
    for a in example['people']:
        for e in a.get('residences',[]):
            e['precision']='Town estimate'
            e['country']={'Boston, USA':'United States','Montréal, Canada':'Canada','York, England':'United Kingdom','Lyon, France':'France','Crestview area, Florida':'United States'}.get(e['place'],'')
    for person,stage in zip(example['people'],('audited','enriched','distilled','extended','exhausted')):
        person['stage']=stage
    example['people'][4]['hold']='unresolved'
    example['people'][0]['residences'][0]['weather']=dict(kind='Season',station='Fictional district almanac',
        summary='Illustrative local climate only. No daily observation survives in this example.',citations=cite)
    example['research']['places'].append(dict(title='Montréal, Canada',period='1931',
        text='The fictional Vale register places Clara and Marion in the same city. The addresses need further review.',citations=cite))
    example['people'][0]['events'].append(dict(tag='OCCU',value='Illustrator',date='1938'))
    # Fuller synthetic lives, so shared timelines, places and the calendar have something to show.
    folk={p['id']:p for p in example['people']}
    for key,birth,place,lat,lon,trade in (
            ('P2','14 DEC 1882','Leeds, England',53.8,-1.55,('Bookbinder','1901')),
            ('P3','2 SEP 1888','Montréal, Canada',45.5,-73.57,('Teacher','1909')),
            ('P4','9 DEC 1852','York, England',53.96,-1.08,('Bookbinder','1881')),
            ('P5','1856','Whitby, England',54.49,-0.61,None),
            ('P6','30 APR 1854','Lyon, France',45.76,4.84,('Silk weaver','1875')),
            ('P7','ABT 1860','Québec, Canada',46.81,-71.21,None),
            ('P8','21 JUN 1911','Halifax, Canada',44.65,-63.57,('Ship’s carpenter','1936')),
            ('P9','6 DEC 1944','Boston, USA',42.36,-71.06,None)):
        folk[key]['events'][0].update(date=birth,place=place,lat=lat,lon=lon)
        if key in ('P2','P4','P8'):
            folk[key]['events'][0]['citations']=[dict(source='S1',page='Births, page '+key[1:])]
        if trade:
            folk[key]['events'].append(dict(tag='OCCU',value=trade[0],date=trade[1]))
    folk['P2']['events'].append(dict(tag='IMMI',date='1907',place='Montréal, Canada',lat=45.5,lon=-73.57,citations=cite))
    folk['P6']['events'].append(dict(tag='IMMI',date='1883',place='Montréal, Canada',lat=45.5,lon=-73.57))
    unions={f['id']:f for f in example['families']}
    unions['F1']['events']=[dict(tag='MARR',date='8 JUN 1911',place='Montréal, Canada',lat=45.5,lon=-73.57,citations=cite)]
    unions['F2']['events']=[dict(tag='MARR',date='1879',place='York, England',lat=53.96,lon=-1.08)]
    unions['F3']['events']=[dict(tag='MARR',date='17 MAY 1885',place='Montréal, Canada',lat=45.5,lon=-73.57)]
    unions['F4']['events'][0]['date']='12 OCT 1940'
    sample=root/'tour.json'
    sample.write_text(json.dumps(example))
    build_atlas.refresh(sample,root,'off')
    page=(root/'FamilyTree.html').read_text(encoding='utf8')
    before,tail=page.split('id="records" type="application/json">')
    payload,after=tail.split('</script>',1)
    data=json.loads(payload)
    data['updated']='2026-12-25T12:00:00+00:00'
    # Synthetic coordinates are restricted to the fictional tour.
    data['people'][0]['events'][0].update(lat=45.5,lon=-73.57)
    data['families'][3]['events'][0].update(place='Burlington, Vermont',lat=44.48,lon=-73.21)
    data['people'][0]['events'][1].update(place='Cambridge, Massachusetts',lat=42.37,lon=-71.11)
    for i,(place,year,tone) in enumerate([('Montréal, Canada','1931','#184e4c'),('Boston, USA','1950','#843922')],2):
        data['media'].append(dict(id='D'+str(i),title=place+' · '+year,description='Fictional comparison card. Not historical evidence.',people=['P1'],image=True,transcript=place+" · "+year+" · Fictional comparison card",href=specimen(place,year,tone,i-1)))
    for i,year in enumerate(['1931','1950'],2):
        artifact=next(item for item in data['media'] if item['id']=='D'+str(i))
        artifact.update(transcript='Clara Vale, '+year+', '+('Montréal' if year=='1931' else 'Boston'),date=year,reference='Fictional Vale residence index',imageNumber=str(i-1),summary='A synthetic residence card used to demonstrate record reading and comparison. It is not historical evidence.',credit='Created for this fictional demonstration',keyFacts=['Name shown: Clara Vale','Recorded year: '+year],translation='Place names appear as supplied in the fictional record.',relatedMedia=['D'+str(5-i)],citations=cite)
    data['people'][0]['residences'][0]['media']=['D2']
    data['people'][0]['residences'][1]['media']=['D3']
    data['research']['timeline'][0]['media']=['D2']
    before=before.replace("img-src 'self' file:","img-src 'self' file: data:")
    payload=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
    result=before+'id="records" type="application/json">'+payload+'</script>'+after
    lock(result, ROOT/'downloads/FamilyAtlas-Demo.html', 'Vale', 'Vale-Demo-Test-2026')
