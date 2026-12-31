from labels import *
def groups(v):
    def u(p):return struct.unpack_from('<I',v,p)[0]
    def xy(p):return struct.unpack_from('<i',v,p)[0]//16
    out=[]
    for p in range(0,0xb470,16):
        if u(p)==0x2000000c:
            if not out or out[-1][-1][0]+208!=p:out.append([])
            out[-1].append((p,((u(p+48)&16383)-0x2e40)//128,*[xy(p+i) for i in (80,84,176,180,96,100)]))
    return out
if __name__=='__main__':
    from PIL import ImageDraw
    d=json.load(open('docs/disc.json'))
    import sys
    source=Path(sys.argv[1]) if len(sys.argv)>1 else iso
    with source.open('rb') as f:
        f.seek(d['/DATA/DATA05.DAT;1'][0]);v=f.read(0xb470)
        f.seek(d['/DATA/DATA05.DAT;1'][0]+0x2e8a050)
        pages=[]
        for i in range(15):
            f.read(96)
            pages.append(page(f.read(32768)))
    g=groups(v)
    print(len(g))
    for j in range(0,len(g),6):
        im=Image.new('L',(1920,1800))
        for i,row in enumerate(g[j:j+6]):
            x0=(i%3)*640
            y0=i//3*900-min(r[-1] for r in row)+24
            ImageDraw.Draw(im).text((x0,i//3*900),str(i+j),fill=255)
            for p,n,l,t,r,b,x,y in row:
                im.paste(Image.fromarray(pages[n][t:b,l:r]*17),(x+x0,y+y0))
        im.save(f'work/ui/{source.stem}-credits{j}.png')

def credit_changes(iso,disc):
    pos=disc['/DATA/DATA05.DAT;1'][0]
    with iso.open('rb') as f:
        f.seek(pos)
        v=f.read(0xb470)
        ref=pos+0x2e8a050
        f.seek(ref)
        original=f.read(15*0x8060)
        other=disc['/DATA/DATA00.DAT;1'][0]+0x246050
        f.seek(other)
        assert f.read(len(original))==original
    # Move company suffixes after their names in English. Keep original packet sizes.
    for row in groups(v):
        for j,(p,n,x,y,r,b,left,top) in enumerate(row):
            if p not in (0x9970,0x9be0,0xa0c0,0xa400,0xaeb0,0xb120):continue
            assert n==1 and x==154 and y in (100,124)
            q,_,u,_,end,_,other_left,other_top=row[j+1]
            assert q==p+208 and abs(other_top-top)<=2
            width=end-u
            start=(640-width-(r-x))//2
            for ptr,dx in [(p,start+width-left),(q,start-other_left)]:
                before=v[ptr:ptr+208]
                after=bytearray(before)
                for off in (96,128,160,192):
                    old_x=struct.unpack_from('<i',before,off)[0]
                    struct.pack_into('<i',after,off,old_x+16*dx)
                yield pos+ptr,before,bytes(after)
    pages=[page(original[i*0x8060+96:(i+1)*0x8060]) for i in range(15)]
    rows=json.loads(Path('work/translation/en/credits.en.json').read_text())
    used=set()
    for row in groups(v):
        for p,n,x,y,r,b,_,_ in row:
            k=f'{n}:{x}.{y}'
            if k not in rows:continue
            used.add(k)
            if rows[k]:pages[n][y:b,x:r]=raster(rows[k],r-x,b-y)
            else:pages[n][y:b,x:r]=0
    assert used==rows.keys(),rows.keys()-used
    def label(n,x,y,w,h,s):
        pages[n][y:y+h,x:x+w]=raster(s,w,h)
    label(14,2,218,72,18,'Sound')
    label(14,74,218,72,18,'Arrange')
    label(0,132,206,123,20,'Development Lead')
    label(1,154,26,100,20,'Audio Director')
    # The three affiliations share a rectangle beside the sales staff.
    for j,company in enumerate(['Heavenly Garden','Toho Eizo Bijutsu','Sotsu Agency']):
        label(2,2,176+26*j,236,26,'('+company+')')
    # Shared cast cells. Keep repeated voices aligned with their role.
    def cast(n,x,y,w,h,stride,*names):
        for i,name in enumerate(names):
            label(n,x,y+i*stride,w,h,name)
    cast(0,2,2,126,22,26,'Hiroya Ishimaru','Hidekatsu Shibata','Haruko Kitahama')
    cast(0,130,2,124,24,26,'Keiichi Noda','Kenichi Ogata')
    cast(0,130,54,124,22,26,'Norio Wakamoto')
    cast(0,130,78,104,24,26,'Akira Kamiya')
    cast(0,130,104,124,24,26,'Kenji Utsumi')
    cast(0,130,130,124,24,26,'Hikaru Midorikawa','Takehito Koyasu')
    cast(0,2,78,126,22,28,'Toru Furuya','Shuichi Ikeda','Nobuo Tobita','Kazuki Yao','Bin Shimada','Yoshiko Sakakibara')
    cast(1,154,2,100,22,26,'Osamu Ichikawa')
    cast(1,2,110,150,20,26,'Yuji Mitsuya')
    cast(1,2,2,150,22,28,'Megumi Ogata','Yuko Miyamura','Megumi Hayashibara','Kotono Mitsuishi')
    cast(1,2,132,150,22,28,'Nobuyuki Hiyama','Kikuko Inoue','Sho Hayami')
    cast(2,2,2,126,22,27,'Tetsu Inada','Tomokazu Sugita','Kazuya Kaichi')
    staff=json.loads(Path('work/translation/en/staff.en.json').read_text())
    for n,x,y,w,h,stride,names in staff:
        assert x+w<=256 and y+stride*(len(names)-1)+h<=256
        cast(n,x,y,w,h,stride,*names)
    # Last kana of the unused director heading occupied its own narrow tile.
    pages[11][234:254,210:228]=0
    for i,a in enumerate(pages):
        old=original[i*0x8060+96:(i+1)*0x8060]
        new=pack(a)
        if old==new:continue
        for base in (ref,other):
            yield base+i*0x8060+96,old,new
