"""Maintainer only. Run with pyshp 3.2 and Shapely 2.2. See MAP-NOTICE.md."""
import base64, gzip, json, sys
from pathlib import Path
import shapefile
from shapely.geometry import Polygon

def features(source, kind):
    with shapefile.Reader(source, **({} if kind=='modern' else {'encoding':'latin1'})) as reader:
        for feature in reader.iterShapeRecords():
            row,geom = feature.record,feature.shape
            if kind=='modern':
                name,start,end=row.NAMELSAD,0,0
            else:
                name,start,end=row.NAME,row.START_N,row.END_N
                if kind=='county':
                    name=name.title()
            parts=list(geom.parts)+[len(geom.points)]
            rings=[]
            for first,last in zip(parts,parts[1:]):
                ring=[(round(1000*(180+x)),round(1000*(90-y))) for x,y in geom.points[first:last]]
                if len(set(ring))>=3:
                    rings.append(Polygon(ring))
            if not rings:
                continue
            point=max(rings,key=lambda r:r.area).representative_point()
            path=''
            for poly in rings:
                coords=list(poly.exterior.coords)
                x,y=map(int,coords[0])
                path+=f'M{x} {y}l'
                steps=[]
                for a,b in coords[1:-1]:
                    a,b=int(a),int(b)
                    if (x,y)!=(a,b):
                        steps.extend([str(a-x),str(b-y)])
                        x,y=a,b
                path+=' '.join(steps)+'Z'
            l,b,r,t=geom.bbox
            yield [kind,name,start,end,round(l+180,3),round(90-t,3),round(r+180,3),round(90-b,3),point.x/1000,point.y/1000,path]

if __name__=='__main__':
    assert len(sys.argv)==4, 'Pass Newberry county .shp, states ZIP and Census county ZIP'
    rows=[r for src,kind in zip(sys.argv[1:],['county','state','modern']) for r in features(src,kind)]
    raw=json.dumps(rows,separators=(',',':')).encode()
    packed=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
    folder=Path('skills/ai-genealogy-research-assistant')
    for old in folder.glob('boundaries-*.txt'):
        old.unlink()
    for i in range(0,len(packed),480000):
        (folder/f'boundaries-{i//480000:02}.txt').write_text(packed[i:i+480000]+'\n')
    print(len(rows),len(raw),len(packed))
