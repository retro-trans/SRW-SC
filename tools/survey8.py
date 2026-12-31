from survey import *
def map8():
    y,x=np.indices((256,256))
    c=(x%2*4+x%8//2*16+x%16//8*2+y%2*8+y%4//2)^(((y//2^y//4)&1)*32)
    return ((y//16*8+y%16//4*2+c//8%2)*128+x//16*8+c//16*2+c//4%2)*4+c%4
index=map8()
def art8(n):
 with iso.open('rb') as f:
    p,l=d[f'/DATA/DATA0{n}.DAT;1'];f.seek(p);v=f.read(l)
 for m in re.finditer(b'\x1b\0\0\0',v):
    i=m.start()
    if i%16 or i+96>=len(v):continue
    t=struct.unpack_from('<8I',v,i)
    if t[2] not in (32,64,128,256,512,1024) or t[5]:continue
    w,h=t[6:8]
    if t[3]==19 and 0<w<=256 and 0<h<=256:
        yield i,np.frombuffer(v,np.uint8,w*h,i+96).reshape(h,w)
    elif t[3]==0 and w==128 and h==128:
        yield i,np.frombuffer(v,np.uint8,65536,i+96)[index]

if __name__=='__main__':
 import sys
 for n in map(int,sys.argv[1:]):
    seen=set();samples=[]
    for i,a in art8(n):
        if n==0 and a.shape==(256,256):continue
        sig=hash(a.tobytes())
        if sig not in seen:
            seen.add(sig);samples.append((i,a))
    print(n,len(samples))
    Path(f'work/source/eight{n}.json').write_text(json.dumps([i for i,a in samples]))
    for j in range(0,len(samples),80):
        size=192 if len(samples)<30 else 112
        cols=min(10,len(samples),1024//size)
        im=Image.new('L',(size*cols,size*((min(80,len(samples)-j)+cols-1)//cols)))
        for k,(i,a) in enumerate(samples[j:j+80]):
            tile=Image.fromarray(a)
            tile.thumbnail((size,size))
            im.paste(tile,(k%cols*size,k//cols*size))
        im.save(f'work/ui/eight{n}-{j}.png')

