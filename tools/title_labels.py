"""Localize the opening legal notices and the inset on the title frame."""
from labels import *
def title_changes(iso,disc):
    start=disc['/DATA/DATA02.DAT;1'][0]
    with iso.open('rb') as f:
        f.seek(start)
        raw=f.read(0x260000)
    for n,p in [(3,0x244970),(4,0x24c9d0)]:
        old=raw[p+96:p+96+32768]
        a=page(old)
        if n==4:
            for x,y,w,h,line in json.loads(Path('work/translation/en/legal.en.json').read_text()):
                a[y:y+h,x:x+w]=raster(line,w,h) if line else 0
        else:
            mask=raster('SUPER ROBOT WARS',182,12)
            ribbon=np.rint(10*(1-mask/15)).astype(np.uint8)
            for y in range(12):
                pad=10-y//2
                ribbon[y,:pad]=a[225+y,2:2+pad]
                ribbon[y,-pad:]=a[225+y,184-pad:184]
            a[225:237,2:184]=ribbon
        yield start+p+96,old,pack(a)

