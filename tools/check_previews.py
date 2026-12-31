"""Check the lab preview against the glyphs actually read back from the image."""
from build import *
import sys,cv2
r=json.load(open('work/source/rebuilt.json'))
s=json.load(open('docs/scenes.json'))
rows={}
for p in sorted((Path('work/ui')/sys.argv[1]).glob('line-*.png')):
    i,k=map(int,p.stem[5:].split('.'))
    a=r[s[i]['dialogue'][k]]
    mask=np.zeros((54,400),np.uint8)
    for g,x,y,t in a['glyphs']:
        dst=mask[y:y+18,x+20:x+40]
        np.maximum(dst,font[g],out=dst)
    b=np.asarray(Image.open(p).convert('RGB'))[378:450,92:466,0].copy()
    ref=cv2.resize(mask[:,20:375],(355,58),interpolation=cv2.INTER_LINEAR)
    scores=cv2.matchTemplate(b,ref,cv2.TM_CCOEFF_NORMED)
    corr=round(float(scores.max()),4)
    rows[i]=[k,corr]
print(len(rows),sorted(rows.items(),key=lambda t:t[1][1])[:8])
Path('docs/'+sys.argv[1]+'.json').write_text(json.dumps(rows,indent=1))
assert len(rows)==320 and all(v[1]>.8 for v in rows.values())

