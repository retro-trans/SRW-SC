"""Account for the disc's non-video audio streams and padding."""
from inventory import *
import numpy as np
d=json.loads(Path('docs/disc.json').read_text())
out={}
with iso.open('rb') as f:
    for k,(p,size) in sorted(d.items()):
        f.seek(p)
        if k=='/DUMMY0.DAT;1':
            left=size
            while left:
                block=f.read(min(left,8<<20))
                assert block and block.count(0)==len(block)
                left-=len(block)
            out[k]=dict(zeroBytes=size)
        elif k.endswith(('.VOF;1','.STR;1')):
            frames=np.frombuffer(f.read(size),'u1').reshape(-1,16)
            flags=frames[:,1]
            assert (frames[:,0]>>4).max()<=4 and (frames[:,0]&15).max()<=12
            assert np.isin(flags,[0,1,7]).all()
            out[k]=dict(frames=len(frames),flag1=int((flags==1).sum()),flag7=int((flags==7).sum()))
print(len(out),'files checked')
Path('docs/streams.json').write_text(json.dumps(out,indent=1))
