from texture import *
import re,collections,struct
d=json.load(open('docs/disc.json'))
def art(n):
 with iso.open('rb') as f:
    p,l=d[f'/DATA/DATA0{n}.DAT;1'];f.seek(p);v=f.read(l)
 for m in re.finditer(b'\x1b\0\0\0',v):
    i=m.start()
    if i%16 or i+96>=len(v):continue
    t=struct.unpack_from('<8I',v,i)
    if t[2] not in (32,64,128,256,512,1024) or t[5]:continue
    w,h=t[6:8]
    if t[3]==20 and 0<w<=256 and 0<h<=256:
        a=np.frombuffer(v,np.uint8,w*h//2,i+96)
        yield i,np.stack([a%16,a//16],1).reshape(h,w)
    elif t[3]==0 and w==128 and h==64:
        yield i,page(v[i+96:i+96+32768])
if __name__=='__main__':
 import sys
 for n in map(int,sys.argv[1:]):
    seen=set();samples=[]
    for i,a in art(n):
        if n==0 and a.shape==(256,256):continue
        sig=hash(a.tobytes())
        if sig not in seen:
            seen.add(sig);samples.append((i,a))
    print(n,len(samples))
    Path(f'work/source/art{n}.json').write_text(json.dumps([i for i,a in samples]))
    for j in range(0,len(samples),80):
        size=192 if len(samples)<30 else 112
        cols=min(10,len(samples),1024//size)
        im=Image.new('L',(size*cols,size*((min(80,len(samples)-j)+cols-1)//cols)))
        for k,(i,a) in enumerate(samples[j:j+80]):
            tile=Image.fromarray(a*17)
            tile.thumbnail((size,size))
            im.paste(tile,(k%cols*size,k//cols*size))
        im.save(f'work/ui/art{n}-{j}.png')
