"""Read the orange edge marker on a Scout radar capture and suggest a route."""
import numpy as np
from PIL import Image
import cv2,sys
from pathlib import Path

def route(im):
    r,g,b=np.array(im.convert("RGB"),dtype=float).transpose(2,0,1)
    mask=(r>90)&(g<r*.77)&(r>b*1.65)&(g>20)
    mask[:70]=mask[410:]=False
    mask[338:,520:]=False
    mask[201:274,284:360]=False
    mask=cv2.dilate(mask.astype('uint8'),np.ones((3,3),np.uint8))
    n,_,stats,centroids=cv2.connectedComponentsWithStats(mask)
    choices=[]
    for (x,y,w,h,size),(u,v) in zip(stats[1:],centroids[1:]):
        if size<19 or w>50 or h>36:continue
        dx,dy=u-320,(v-242)*2
        dist=np.hypot(dx,dy)
        if dist<135:continue
        choices.append((size,dx,dy,dist))
    if not choices:return []
    _,dx,dy,d=max(choices)
    vec=[(abs(dx),'right' if dx>0 else 'left'),(abs(dy),'down' if dy>0 else 'up')]
    (a,major),(b,minor)=sorted(vec,reverse=True)
    parts=[]
    if b/d>.12:parts.append(f'{round(148*b/a)},{major},{minor}')
    if (a-b)/d>.12:parts.append(f'{round(148*(a-b)/a)},{major}')
    return parts+['5,circle','50']
if __name__=='__main__':
    for arg in sys.argv[1:]:
        print(arg,*route(Image.open(Path('work/ui')/(arg+'.png'))))



