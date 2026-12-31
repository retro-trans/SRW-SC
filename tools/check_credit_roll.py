"""Check both credit archives and compare every sampled cell with an emulator-tested image."""
import sys
from credits import groups,page
from build import *

def audit(reference):
    pos=disc['/DATA/DATA05.DAT;1'][0]
    offsets=sorted([pos+0x2e8a050,disc['/DATA/DATA00.DAT;1'][0]+0x246050])
    size=15*0x8060
    with target.open('rb') as a,reference.open('rb') as b:
        assert target.stat().st_size==reference.stat().st_size
        for end in offsets+[target.stat().st_size]:
            while a.tell()<end:
                n=min(8<<20,end-a.tell())
                assert a.read(n)==b.read(n),a.tell()
            if end==offsets[0]:
                aa=a.read(size)
                bb=b.read(size)
            elif end==offsets[1]:
                assert aa==a.read(size) and bb==b.read(size)
        a.seek(pos)
        rows=groups(a.read(0xb470))
    assert len(rows)==18
    pages=[]
    for i in range(15):
        j=i*0x8060
        assert aa[j:j+96]==bb[j:j+96]
        pages.append([page(v[j+96:j+0x8060]) for v in (aa,bb)])
    for row in rows:
        for _,i,x,y,r,b,_,_ in row:
            img,test=pages[i]
            assert np.array_equal(img[y:b,x:r],test[y:b,x:r]),(i,x,y)
    Image.fromarray(np.vstack([np.hstack([v[0] for v in pages[j:j+5]]) for j in range(0,15,5)])*17).save('work/ui/staff30.png')
    print(len(rows),'groups,',sum(map(len,rows)),'matching rectangles')
if __name__=='__main__':audit(Path(sys.argv[1]))
