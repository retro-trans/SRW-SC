"""Fixed-size native captions. Coordinates are the original GS texture strips."""
from labels import *
def panel(a,line,rects,height,fg=0,bg=14):
    w=sum(x[2] for x in rects)
    mask=raster(line,w-14,height).astype(float)/15
    ink=np.rint(bg+(fg-bg)*mask).astype(np.uint8)
    if fg==2:
        ramp=np.array([14,0,11,10,1,8,5,7,4,9,3,6,2])
        ink=ramp[np.rint(mask*12).astype(int)]
    h=rects[0][3]
    pixels=np.full((h,w),bg,np.uint8)
    pixels[(h-height)//2:(h-height)//2+height,7:-7]=ink
    i=0
    for x,y,n,_,offset in rects:
        a[y:y+h-offset,x:x+n]=pixels[offset:,i:i+n]
        if i>0:a[y:y+h-offset,x-1]=pixels[offset:,i-1]
        if i+n<w and x+n<256:a[y:y+h-offset,x+n]=pixels[offset:,i+n]
        i+=n
    return pixels
def banner_changes(iso,disc):
    root=Path('work/translation/en')
    data=json.loads((root/'banners.en.json').read_text())
    sheet=Image.new('L',(1168,82*((len(data)+1)//2)))
    with iso.open('rb') as f:
        for j,(k,(refs,line,*chapter)) in enumerate(data.items()):
            i=int(k)
            first=None
            for p in refs:
                pos=disc['/DATA/DATA05.DAT;1'][0]+p
                f.seek(pos)
                header=struct.unpack('<24I',f.read(96))
                assert header[0]==27 and header[2:4]==(256,20) and header[6]==256
                h=header[7]
                old=f.read(128*h)
                if first is None:first=old
                assert first==old
                raw=np.frombuffer(old,np.uint8)
                a=np.stack([raw%16,raw//16],1).reshape(h,256)
                if chapter:
                    assert h==252
                    a[:168]=14
                    a[168:,:94]=14
                    a[168:,94:188]=14
                    px=panel(a,line,[(2,2,252,80,0),(6,88,248,80,2),(6,170,84,80,2)],48)
                    panel(a,chapter[0],[(96,170,90,38,0),(96,212,90,38,0)],28)
                else:
                    assert h in (224,232)
                    battle=43<=i<=73 or i==81
                    fg=2 if i in (45,51,61) else (max(6,int(a[:110].min())) if battle else 0)
                    if i==59:fg=8
                    bg=15 if i==81 else 14
                    a[:112]=bg
                    a[112:166,:82]=bg
                    px=panel(a,line,[(2,2,252,52,0),(2,58,250,52,0),(4,114,78,52,0)],38 if battle else 34,fg,bg)
                    if i in (45,51,61):
                        a[168:,:136]=bg
                        panel(a,'Emergency Objective' if i==45 else 'Prevent Defeat',[(2,170,122,16,0),(2,190,122,16,0),(2,214,130,16,0)],15,2)
                sheet.paste(Image.fromarray((15-px)*17),(584*(j%2),82*(j//2)))
                new=(a[:,::2]+16*a[:,1::2]).tobytes()
                assert len(old)==len(new)
                yield pos+96,old,new
    sheet.save('work/ui/english-banners.png')

    start,end,fail=json.loads((root/'flags.en.json').read_text())
    with iso.open('rb') as f:
        for ref,w,rows in [(0x31d5c0,250,[(0,60,244,start),(60,120,240,end),(120,186,246,start),(186,250,246,end)]),
                           (0x32c030,250,[(0,70,240,fail),(70,126,212,fail)])]:
            pos=disc['/DATA/DATA00.DAT;1'][0]+ref
            f.seek(pos)
            header=struct.unpack('<24I',f.read(96))
            assert header[3]==20 and header[6]==w
            old=f.read(w*header[7]//2)
            raw=np.frombuffer(old,np.uint8)
            a=np.stack([raw%16,raw//16],1).reshape(-1,w)
            for y,h,width,text in rows:
                a[y:h]=0
                a[y+8:h-8,8:width-4]=raster(text,width-12,h-y-16)
            yield pos+96,old,(a[:,::2]+16*a[:,1::2]).tobytes()
