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
    sample=root/'tour.json'
    sample.write_text(json.dumps(example))
    build_atlas.refresh(sample,root)
    page=(root/'FamilyTree.html').read_text(encoding='utf8')
    before,tail=page.split('id="records" type="application/json">')
    payload,after=tail.split('</script>',1)
    data=json.loads(payload)
    data['updated']='2026-12-23T12:00:00+00:00'
    # Synthetic coordinates are restricted to the fictional tour.
    data['people'][0]['events'][0].update(lat=45.5,lon=-73.57)
    data['families'][3]['events'][0].update(place='Burlington, Vermont',lat=44.48,lon=-73.21)
    data['people'][1]['events'][0].update(place='Leeds, England',lat=53.8,lon=-1.55)
    data['people'][0]['events'][1].update(place='Cambridge, Massachusetts',lat=42.37,lon=-71.11)
    for i,(place,year,tone) in enumerate([('Montréal, Canada','1931','#184e4c'),('Boston, USA','1950','#843922')],2):
        data['media'].append(dict(id='D'+str(i),title=place+' · '+year,description='Fictional comparison card. Not historical evidence.',people=['P1'],image=True,href=specimen(place,year,tone,i-1)))
    before=before.replace("img-src 'self' file:","img-src 'self' file: data:")
    payload=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
    result=before+'id="records" type="application/json">'+payload+'</script>'+after
    (ROOT/'downloads/FamilyAtlas-Demo.html').write_text(result,encoding='utf8')
