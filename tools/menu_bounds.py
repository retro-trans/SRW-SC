"""Measure the final GS ink rectangles in the narrow briefing and battle columns."""
from build import *
from collections import Counter


manifest=json.loads(Path('docs/tables.json').read_text())
records=json.loads(Path('docs/inserted.json').read_text())
terms=json.loads(Path('work/translation/en/tables.en.json').read_text())
limits={'moves':208,'pilot':288,'attack':213,'ally':166,'enemy':166,'short':354,'itemhelp':354,'mission':449,'bases':116,'viewer_units':178,'viewer_moves':170,'viewer_music':190,'music':190,'voices':190}
out={}
counts=Counter()
with target.open('rb') as f:
    for key,index,fp,loc in records:
        if key not in manifest:continue
        base,table,group=manifest[key]
        if group=='viewer':
            if index<77:group='viewer_units'
            elif 89<=index<127:group='viewer_music'
            elif index>=127 or 85<=index<89:group='viewer_moves'
        if group not in limits:continue
        off=disc['/DATA/'+key[:6]+'.DAT;1'][0]+base
        f.seek(off+table+4*index)
        assert int.from_bytes(f.read(4),'little')==loc
        f.seek(off+loc)
        data=f.read(16384)
        rows={}
        compact=struct.unpack_from('<i',data)[0]<-1
        pos=64 if compact else 0
        while True:
            t,g=struct.unpack_from('<iI',data,pos)
            if t==-1:break
            x,y=struct.unpack_from('<ii',data,pos+(8 if compact else 48))
            w=288 if compact else struct.unpack_from('<i',data,pos+64)[0]-x
            a,b=metric(g//180)
            left,right=rows.get(y,(1000,-1000))
            rows[y]=min(left,(x+a*w/18)/16),max(right,(x+b*w/18)/16)
            pos+=16 if compact else 80
        assert rows and all(-.1<=l<r<=limits[group]+.1 for l,r in rows.values()),(key,group,index,rows)
        counts[group]+=1
        out[key]=[group,index,[[round(x,2) for x in row] for row in rows.values()]]
assert counts.keys()==limits.keys()
print(counts)
Path('docs/menu-bounds.json').write_text(json.dumps(dict(version=version,limits=limits,records=out)))
