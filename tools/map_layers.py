"""Rebuild the inline atlas geography using local Natural Earth GeoJSON files.
Run python3 tools/map_layers.py DIRECTORY with ne_*.geojson from natural-earth-vector.
The release already includes the rendered geometry. Research needs no network.
"""
import json
from pathlib import Path
import sys

target=Path(__file__).resolve().parents[1]/'skills/ai-genealogy-research-assistant/assets/atlas.html'
def features(key):
    path=Path(sys.argv[1])/('ne_'+key+'.geojson')
    return json.loads(path.read_text(encoding='utf8'))['features']

def segments(a):
    if isinstance(a[0][0],(float,int)):
        yield a
    else:
        for part in a:
            yield from segments(part)

def reduce_line(a,tolerance):
    # Douglas-Peucker simplification in geographic degrees.
    if len(a)<3:
        return a
    x,y=a[0][:2]
    dx,dy=a[-1][0]-x,a[-1][1]-y
    length=dx*dx+dy*dy or 1
    best,index=tolerance**2,None
    for i,pt in enumerate(a[1:-1],1):
        u,v=pt[0]-x,pt[1]-y
        t=max(0,min(1,(u*dx+v*dy)/length))
        d=(u-t*dx)**2+(v-t*dy)**2
        if d>best:
            best,index=d,i
    if index is None:
        return [a[0],a[-1]]
    return reduce_line(a[:index+1],tolerance)[:-1]+reduce_line(a[index:],tolerance)

def paths(key,tol):
    output=[]
    for f in features(key):
        for line in segments(f['geometry']['coordinates']):
            points=[(round((180+p[0])*100),round((90-p[1])*100)) for p in reduce_line(line,tol)]
            closed=points[0]==points[-1]
            if closed and len(points)<4:
                continue
            x,y=points[0]
            commands=['M%d %dl'%(x,y)]
            for u,v in points[1:]:
                commands.append('%d %d'%(u-x,v-y))
                x,y=u,v
            output.append(' '.join(commands)+('Z' if closed else ''))
    return ''.join(output)

data=dict(coast=paths('50m_land',.085),national=paths('50m_admin_0_boundary_lines_land',.06),
          divisions=paths('50m_admin_1_states_provinces_lines',.055),lakes=paths('50m_lakes',.035))
labels=[]
for f in sorted(features('110m_admin_0_countries'),key=lambda x:x['properties']['LABELRANK']):
    p=f['properties']
    labels.append([p['NAME'],round(p['LABEL_X'],2),round(p['LABEL_Y'],2),p['LABELRANK']])
data['countries']=labels
data['regions']=[[p['name'],round(p['longitude'],2),round(p['latitude'],2)] for p in
                 (f['properties'] for f in features('50m_admin_1_states_provinces')) if p['name']]
data['cities']=[[p['name'],round(p['longitude'],2),round(p['latitude'],2)] for p in
                (f['properties'] for f in features('110m_populated_places_simple'))]
s=target.read_text(encoding='utf8')
i=s.index('const geography=')+len('const geography=')
j=s.index('; // end geography',i)
target.write_text(s[:i]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+s[j:],encoding='utf8')
print({k:len(v) for k,v in data.items()})
