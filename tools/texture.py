from inventory import *
import numpy as np
from PIL import Image
def perm(w=256,h=256):
    y,x=np.indices((h,w))
    b=x//32%4*2+y//16%2+(y//32%2)*4
    b+=x//64%2*4+y//64%2*16
    ox=(b&1)+(b>>1&2)+(b>>2&4)
    oy=(b>>1&1)+(b>>2&2)
    c=(x%2*8+x%8//2*32+x%32//8*2+y%2*16+y%4//2)^(((y//2^y//4)&1)*64)
    return ((y//128*32+oy*8+y%16//4*2+c//16%2)*(w//2)+x//128*64+ox*8+c//32*2+c//8%2)*8+c%8
def page(raw):
    a=np.frombuffer(raw,np.uint8)
    return np.stack([a%16,a//16],1).ravel()[perm()]
def sheets(v):
    import re
    for m in re.finditer(rb'\x1b\0\0\0....\x80\0\0\0\0{12}\x80\0\0\0',v,re.S):
        p=m.start()
        if p%16==0 and v[p+28:p+32]==b'@\0\0\0': yield p
if __name__=='__main__':
    disc=json.loads(Path('docs/disc.json').read_text())
    with iso.open('rb') as f:
        f.seek(disc['/DATA/DATA00.DAT;1'][0]);v=f.read(3390*1024)
    ps=list(sheets(v));print([hex(p) for p in ps])
    im=Image.new('L',(256*5,256*((len(ps)+4)//5)))
    for i,p in enumerate(ps):im.paste(Image.fromarray(page(v[p+96:p+96+32768])*17),(i%5*256,i//5*256))
    im.save('work/ui/atlas.png')

