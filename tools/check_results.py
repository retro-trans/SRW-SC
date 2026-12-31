"""Check moving and settled bonus labels directly from the patched disc."""
from build import disc, target
from texture import sheets, page
from PIL import Image
import numpy as np
import struct
import sys
import cv2

rows=[
    ([0x220a10],[0x222950]),
    ([0x220e60],[0x2234c0]),
    ([0x2212c0,0x221390],[0x223740,0x223810]),
    ([0x2217f0,0x2218c0],[0x223f70,0x223ea0]),
    ([0x222180,0x222250],[0x224600,0x2246d0])
]
with target.open('rb') as f:
    f.seek(disc['/DATA/DATA00.DAT;1'][0])
    raw=f.read(3390*1024)
    start=list(sheets(raw))[22]+96
    atlas=page(raw[start:start+32768])
    f.seek(disc['/DATA/DATA03.DAT;1'][0])
    data=f.read(0x225000)

def draw(packets,origin):
    pixels=np.zeros((22,180),np.uint8)
    for offset in packets:
        def point(p):
            x,y=struct.unpack_from('<ii',data,offset+p)
            assert x%16==y%16==0
            return x//16,y//16
        u,v=point(80)
        x,y=point(96)
        r,b=point(176)
        right,bottom=point(192)
        assert (right-x,bottom-y)==(r-u,b-v)
        assert y==origin[1]
        left=x-origin[0]
        assert left>=0
        cell=pixels[:b-v,left:left+r-u]
        ink=atlas[v:b,u:r]
        assert ink.any() and not (cell*ink).any()
        np.maximum(cell,ink,out=cell)
    return pixels*17

frame=Image.open(sys.argv[1]).convert('RGB')
# Verify screen coordinates separately from mask similarity. A translated
# template can score perfectly even if the renderer staggers the rows.
edges=[]
vertical=[]
for row,(moving,settled) in enumerate(rows):
    shift=[0,4,8,9,5][row]
    ref=draw(settled,(18+shift,-4))
    assert np.array_equal(ref,draw(moving,(16+shift,-7)))
    if row==2:assert np.array_equal(draw([0x221470],(16+shift,-7)),draw(moving[:1],(16+shift,-7)))
    y=72+47*row
    width=int(np.nonzero(ref)[1].max())+2
    ref=ref[:,:width]
    area=np.asarray(frame)[y-20:y+20,92:117+width,0]
    _,score,_,loc=cv2.minMaxLoc(cv2.matchTemplate(area,cv2.resize(ref,(width,24)),cv2.TM_CCOEFF_NORMED))
    label=np.asarray(frame)[y-15:y+17,94:255,0]
    points=np.asarray(frame)[y-15:y+17,490:620,0]
    edge=94+int(np.nonzero(label>100)[1].min())
    edges.append(edge)
    # Ignore descenders when measuring the cap line against the score.
    cap_top=int(np.nonzero(label>100)[0].min())
    digits=np.nonzero(points>150)[0]
    delta=cap_top+6-(int(digits.min())+int(digits.max()))/2
    print(row,round(score,4),'left',edge,'vertical difference',delta)
    vertical.append(delta)
    assert score>.8
assert max(edges)-min(edges)<=1 and all(abs(x-107)<=1 for x in edges),edges
assert all(abs(d)<=2 for d in vertical),vertical
