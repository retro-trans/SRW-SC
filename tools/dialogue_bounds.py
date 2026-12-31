"""Measure rendered ink in each decoded dialogue packet."""
from build import *
from collections import Counter
scenes=json.load(open('docs/scenes.json'))
rebuilt=json.load(open('work/source/rebuilt.json'))
stats=Counter()
out={}
for i,s in enumerate(scenes):
    for j,k in enumerate(s['dialogue']):
        record=rebuilt[k]
        byrow={}
        for g,x,y,t in record['glyphs']:
            left,right=metric(g)
            a,b=byrow.get(y,(1000,-1000))
            byrow[y]=(min(a,x+left),max(b,x+right))
        guide=(i,j)==(135,4)
        limit=540 if guide else 353
        assert list(byrow)==list(range(0,18*len(byrow),18)),k
        assert 1<=len(byrow)<=(12 if guide else 3),k
        assert all(0<=l<r<=limit for l,r in byrow.values()),(i,j,k,byrow)
        stats[len(byrow)]+=1
        out[k]=[i,j,list(byrow.values())]
assert len(out)==9923
print(stats)
Path('docs/dialogue-bounds.json').write_text(json.dumps(out))

