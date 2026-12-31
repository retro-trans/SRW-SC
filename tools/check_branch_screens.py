"""Tie PCSX2 sample scores to the complete read-back inventory and check the separate briefing."""
from build import *
import cv2,sys
scenes=json.loads(Path('docs/scenes.json').read_text())
readback=json.loads(Path('work/source/rebuilt.json').read_text())
samples={}
for side in ['upper','lower']:
    data=json.loads((Path('work/ui')/sys.argv[1]/side/'results.json').read_text())
    assert not samples.keys() & data.keys()
    samples.update({arg:[f'{side}/{index}',score] for arg,(index,score) in data.items()})
seen={}
for i,s in enumerate(scenes):
    sides={k:side for p,side,k in s["ops"]}
    for j,key in enumerate(s['dialogue']):
        data=readback[key]['glyphs']
        arg=f'{i:03}.{j}'
        if (i,j)==(135,4):
            box=np.zeros((126,540),np.uint8)
            for glyph,x,y,_ in data:
                dest=box[y:y+18,x:x+20]
                np.maximum(dest,font[glyph],out=dest)
            frame=cv2.imread(str(Path('work/ui')/sys.argv[2]/'30.png'))[:,:,2]
            scores=cv2.matchTemplate(frame,cv2.resize(box,(540,136)),cv2.TM_CCOEFF_NORMED)
            samples[arg]=['guide',round(float(scores.max()),4)]
        index,score=samples[arg]
        if index!="guide":assert index.split("/")[0]==["upper","lower"][sides.get(j,1)]
        assert seen.setdefault(index,data)==data
assert len(samples)==9923 and len({tuple(map(tuple,v)) for v in seen.values()})==5603
print(len(samples),len(seen),samples['135.4'],sorted(samples.items(),key=lambda x:x[1][1])[:6])
assert all(v[1]>.8 for v in samples.values())
Path(f'docs/branch-screens-{version}.json').write_text(json.dumps(samples,sort_keys=True))
