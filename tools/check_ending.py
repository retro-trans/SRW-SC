"""Match rebuilt English lines to actual final-scene screen captures."""
from build import *
import cv2
s=json.load(open('docs/scenes.json'))
r=json.load(open('work/source/rebuilt.json'))
import sys
radio="--radio" in sys.argv
if radio:sys.argv.remove("--radio")
ids_to_check=[0] if radio else [284,285,286]
clips=(["timing29"] if radio else []) or sys.argv[1:] or ['final29','final29c']
captures=[]
for n in clips:
    for p in sorted((Path('work/ui')/n).glob('*.png'),key=lambda p:int(p.stem) if p.stem.isdigit() else -1):
        if not p.stem.isdigit():continue
        im=cv2.imread(str(p))[:,:,2]
        for x,y in [(175,16),(104,384)]:
            captures.append((n+'/'+p.stem,x,im[y-5:y+65,x-6:x+362].copy()))
masks={}
for i in ids_to_check:
    for j,k in enumerate(s[i]['dialogue']):
        mask=np.zeros((54,400),np.uint8)
        for g,x,y,t in r[k]['glyphs']:
            dst=mask[y:y+18,x+20:x+40]
            np.maximum(dst,font[g],out=dst)
        masks[k]=cv2.resize(mask[:,20:375],(355,58))
def norm(mat):
    data=np.asarray(mat,dtype=np.float32).reshape(len(mat),-1)
    data-=data.mean(1,keepdims=True)
    return data/np.maximum(1,np.linalg.norm(data,axis=1,keepdims=True))
# Match each occurrence in display order. Repeated ellipses need distinct frames.
keys=list(masks)
side_ids=[side for i in ids_to_check for _,side,j in s[i]['ops']]
assert len(side_ids)==len(keys)
frames=len(captures)//2
scores=np.zeros((len(keys),frames),np.float32)
for side,x0 in enumerate([6,5]):
    rows=[a[7:65,x0:x0+355] for n,x,a in captures[side::2]]
    for short in (False,True):
        ids=[j for j,k in enumerate(keys) if side_ids[j]==side and (len(r[k]['glyphs'])<=3)==short]
        if not ids: continue
        h,w=(20,44) if short else (58,355)
        scores[ids]=norm([masks[keys[j]][:h,:w] for j in ids])@norm([a[:h,:w] for a in rows]).T
dp=scores.copy()
for j in range(1,len(keys)):
    dp[j,1:]+=np.maximum.accumulate(dp[j-1,:-1])
    dp[j,0]=-1e6
best={}
end=frames
for j in reversed(range(len(keys))):
    end=int(dp[j,:end].argmax())
    best[keys[j]]=[round(float(scores[j,end]),4),['upper','lower'][side_ids[j]],captures[end*2][0]]
print(len(best),min(v[0] for v in best.values()))
for i in ids_to_check:
    print(i,[(j,best[k]) for j,k in enumerate(s[i]['dialogue']) if best[k][0]<.8])
Path('docs/radio-matches.json' if radio else 'docs/ending-matches.json').write_text(json.dumps({k:best[k] for k in keys},indent=1))
