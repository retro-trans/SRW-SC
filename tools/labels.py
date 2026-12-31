"""Encode English bitmap text into 4 bpp PS2 character sheets."""
from texture import *
from PIL import ImageFont
from ofl_font import FONTS
from functools import lru_cache
import struct
@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONTS / 'SourceSans3-Bold.ttf'),size)
def raster(text,w,h):
    f=font(64)
    box=f.getbbox(text)
    a=Image.new('L',(box[2]-box[0],box[3]-box[1]))
    from PIL import ImageDraw
    ImageDraw.Draw(a).text((-box[0],-box[1]),text,fill=255,font=f)
    ht=h-2
    wid=min(w-2,round(a.width*ht/a.height))
    dst=np.zeros((h,w),np.uint8)
    dst[1:-1,(w-wid)//2:(w+wid)//2]=np.rint(np.asarray(a.resize((wid,ht),Image.Resampling.LANCZOS))/17)
    return dst
# Results words share one type size even though the texture cells differ.
# Each row uses the same baseline offset from the row origin.
RESULTS = {
    'Clear': (2,66,68,22),
    'Time': (2,120,60,18),
    'Enemy': (198,142,52,20),
    'Losses': (64,120,60,18),
    'Ally': (72,66,44,22),
    'Damage Taken': (2,44,140,20),
}

def result_word(text,w,h):
    from PIL import ImageDraw
    # 19px em vertically, 16px horizontally to fit the 52px Enemy cell.
    ink=Image.new('L',(w*19,h*16))
    ImageDraw.Draw(ink).text((19,14*16),text,anchor='ls',font=font(19*16),fill=255)
    a,b,c,d=ink.getbbox()
    assert a>0 and b>0 and c<ink.width and d<ink.height,text
    return np.rint(np.asarray(ink.resize((w,h),Image.Resampling.LANCZOS))/17).astype(np.uint8)

def pack(a):
    flat=np.empty(65536,np.uint8)
    flat[perm()]=a
    raw=(flat[::2]+16*flat[1::2]).tobytes()
    assert np.array_equal(page(raw),a)
    return raw
def graphic_changes(iso,disc):
    def read(n):
        p,l=disc[f'/DATA/DATA0{n}.DAT;1']
        with iso.open('rb') as f:
            f.seek(p)
            return p,f.read(l)
    base,raw=read(0)
    offsets=list(sheets(raw))
    root=Path('work/translation/en')
    pages={}
    def label(i,x,y,w,h,text):
        p=offsets[i]+96
        if i not in pages:pages[i]=page(raw[p:p+32768])
        if i==22 and text in RESULTS:
            assert RESULTS[text]==(x,y,w,h)
            pages[i][y:y+h,x:x+w]=result_word(text,w,h)
        else:
            pages[i][y:y+h,x:x+w]=raster(text,w,h) if text else 0
    for row in json.loads((root/'art.en.json').read_text()):label(*row)
    roster=json.loads((root/'roster.en.json').read_text())
    pos,deploy=read(3)
    for i in range(19):
        sheet,x,y,w,h,text=roster[str(i)]
        label(sheet,x,y,w,h,text)
        p=0x61000+struct.unpack_from('<I',deploy,0x19e130+i*4)[0]
        count=struct.unpack_from('<I',deploy,p)[0]
        assert 1<=count<=5
        for j in range(count):
            t=p+16+208*j
            old=deploy[t:t+208]
            assert old[:4]==bytes.fromhex('0c000020')
            buf=bytearray(old)
            buf[48:64]=deploy[0x19e190+48:0x19e190+64]
            if sheet==9:buf[49]=19
            for k in range(4):
                dx=(k%2)*w if not j else 0
                dy=(k//2)*h if not j else 0
                struct.pack_into('<ii',buf,80+32*k,16*(x+dx),16*(y+dy))
                struct.pack_into('<ii',buf,96+32*k,16*dx,16*dy)
            yield pos+t,old,bytes(buf)
    pos,battle=read(6)
    for t,u,x,w in [(0x207aa0,175,18,42),(0x208940,175,16,42),(0x208bc0,1,18,43),(0x209990,1,16,43),
                    (0x207b70,196,59,0),(0x208a10,196,57,0),(0x208af0,23,59,0),(0x209a60,23,57,0)]:
        old=battle[t:t+208]
        assert struct.unpack_from('<I',old,80)[0]==16*u
        buf=bytearray(old)
        for k in range(4):
            struct.pack_into('<I',buf,80+32*k,16*(u+k%2*w))
            struct.pack_into('<I',buf,96+32*k,16*(x+k%2*(61 if w else 0)))
        yield pos+t,old,bytes(buf)
    from badges import badges,quad
    yield from ((pos+t,old,new) for t,old,new in badges(battle,label))
    # Special attack counter originally reused the last part of the Kills label.
    for t in (0x111090,0x112000,0x2aecc0,0x2afc30,0x241fc0,0x2424b0,0x242300,0x2427f0):
        x,y=struct.unpack_from('<ii',battle,t+96)
        if t in (0x241fc0,0x2424b0):
            coords=(195,84,27,14,x//16-16,y//16,34,14)
        elif t in (0x242300,0x2427f0):
            coords=(0,)*8
        else:
            coords=(168,84,27,14,x//16+8,y//16,36,14)
        _,old,new=quad(battle,t,*coords)
        yield pos+t,old,new
    pages[5][186:199,143:255]=np.rint(pages[5][186:199,143:255]/3).astype(np.uint8)
    pages[5][200:]=np.rint(pages[5][200:]/3).astype(np.uint8)
    for t in (0x1a3a20,0x1a3af0,0x1a3f00,0x1a3fd0):
        x,y=struct.unpack_from('<ii',deploy,t+96)
        coords=(2,104,42,18,x//16,y//16,42,18) if t<0x1a3f00 else (0,)*8
        _,old,new=quad(deploy,t,*coords)
        yield disc['/DATA/DATA03.DAT;1'][0]+t,old,new
    # Shared Japanese characters in Attack / Deploy and Evade / EN Regen
    for t,coords in [(0x16fc10,(0,)*8),(0x16fb40,(128,218,40,18,44,102,40,18)),
                     (0x16f660,(0,)*8),(0x16f730,(194,238,20,16,505,56,34,16)),
                     (0x171880,(22,238,38,16,285,56,36,16)),(0x171950,(0,)*8)]:
        _,old,new=quad(deploy,t,*coords)
        yield disc['/DATA/DATA03.DAT;1'][0]+t,old,new
    # Team headings and small assignment markers use separate texture regions.
    names=[(124,2,96,24,55),(46,104,42,18,60),(2,124,62,16,60),
           (132,104,44,18,60),(178,104,42,18,54)]
    def teamquad(t,coords):
        _,old,new=quad(deploy,t,*coords)
        return disc['/DATA/DATA03.DAT;1'][0]+t,old,new
    for i,(x,y,w,h,width) in enumerate(names):
        starts=[(0x117010,0x1195d0),(0x117290,0x11b180),(0x1176b0,0x11cd30),
                (0x117a00,0x11e740),(0x117d50,0x120560)][i]
        for idx,start in enumerate(starts):
            top=12+(44*i if idx else 0)
            yield teamquad(start,(x,y,w,h,6,top,width,18))
            for j in range(1,[2,4,3,3,2][i]):
                t=start+208*j
                if i==2 and not idx and j==2:t=0x117920
                yield teamquad(t,(0,)*8)
    for t in (0x118170,0x122040):
        top=struct.unpack_from('<i',deploy,t+100)[0]//16
        yield teamquad(t,(44,72,42,18,8,top,58,18))
        yield teamquad(t+208,(0,)*8)
    for i,(x,y,w) in enumerate([(90,104,13),(103,104,13),(116,104,14),(222,104,16),(238,104,16),(88,72,20)]):
        yield teamquad(0x1264e0+i*432,(x,y,w,18,1,2,17,18))
    # Moving rows and settled rows have origins two pixels apart horizontally
    # and three vertically. Position fragments from the first word's advance.
    # Row origins follow the stepped border. Compensate for the origin and
    # first-letter bearing so the visible text starts at screen x=107.
    inset={0x220a10:0,0x222950:0,0x220e60:4,0x2234c0:4,
           0x2212c0:8,0x221390:8,0x221470:8,0x223740:8,0x223810:8,
           0x2217f0:9,0x2218c0:9,0x223ea0:9,0x223f70:9,
           0x222180:5,0x222250:5,0x224600:5,0x2246d0:5}
    for moving,rows in [
        (True,[(0x220a10,'Clear'),(0x220e60,'Time'),(0x2212c0,'Enemy'),
               (0x221390,'Losses','Enemy'),(0x221470,'Enemy'),
               (0x2217f0,'Ally'),(0x2218c0,'Damage Taken','Ally'),
               (0x222180,'Ally'),(0x222250,'Losses','Ally')]),
        (False,[(0x222950,'Clear'),(0x2234c0,'Time'),(0x223740,'Enemy'),
                (0x223810,'Losses','Enemy'),(0x223ea0,'Damage Taken','Ally'),
                (0x223f70,'Ally'),(0x224600,'Ally'),(0x2246d0,'Losses','Ally')])
    ]:
        for t,word,*prefix in rows:
            x,y,w,h=RESULTS[word]
            left,top=(16,-7) if moving else (18,-4)
            left+=inset[t]
            if prefix:left+=round(font(304).getlength(prefix[0]+' ')/19)+2
            yield teamquad(t,(x,y,w,h,left,top,w,h))
    # Time prefix used to share space with Enemy. Hide it without sampling the word.
    for t in (0x220d90,0x220f40,0x2233f0):
        _,old,new=quad(deploy,t,0,0,0,0,0,0,0,0)
        yield disc['/DATA/DATA03.DAT;1'][0]+t,old,new
    for i,a in pages.items():
        p=offsets[i]+96
        old=raw[p:p+32768]
        assert pack(page(old))==old
        yield base+p,old,pack(a)
        Image.fromarray(a*17).save(f'work/ui/english-{i}.png')


