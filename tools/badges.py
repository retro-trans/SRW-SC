"""Redraw multi-sprite labels using an English alphabet in the same texture page."""
from composite import *
import re
def quad(v,p,x,y,w,h,left,top,width,height,style=None):
    raw=v[p:p+208]
    assert raw[:4]==bytes.fromhex('0c000020'),hex(p)
    buf=bytearray(raw)
    if style is not None:buf[32:80]=style
    for k in range(4):
        struct.pack_into('<ii',buf,80+k*32,(x+w*(k%2))*16,(y+h*(k//2))*16)
        struct.pack_into('<ii',buf,96+k*32,(left+width*(k%2))*16,(top+height*(k//2))*16)
    return p,raw,bytes(buf)
def badges(v,label):
    labels=json.loads(Path('work/translation/en/badges.en.json').read_text())
    starts=json.loads(Path('docs/badges.json').read_text())
    groups={row[0][0]:row for row in quad_groups(v)}
    extra=['MECHASAURUS','HYAKU','SHIKI','DARK','BA','GUNDAM','EVA','ZU','EN','EMY','GUARD','SWORDIAN','DAGGER','GETTER','RANGE','STEREO','MONO','MOVE']
    letters=sorted(set(''.join(labels).upper())-{' '})
    tiles={}
    used=[0]*4
    for s in sorted(extra+letters,key=lambda s:-len(s)):
        width=round(font(64).getlength(s)*.156)+2
        j=used.index(min(used))
        x,y=used[j]+1,200+j*14
        used[j]+=width+1
        assert x+width<=256,(s,used)
        label(5,x,y,width,13,s)
        tiles[s]=(x,y,width)
    def tokenize(line):
        while line:
            a=next((t for t in extra if line.startswith(t)),line[0])
            line=line[len(a):]
            yield a
    for i,(start,line) in enumerate(zip(starts,labels,strict=True)):
        row=groups[start]
        if i==76:row=[r for r in row if r[1]==5 and r[3]>=200]
        elif i<18:row=row[1:]
        elif i<76:row=[r for r in row if r[1] in (2,5) or r[1]==1 and r[3]==189]
        shadow=[p for p,*_ in row if v[p+32]==161]
        light=[p for p,*_ in row if v[p+32]!=161]
        assert light and shadow,(i,line)
        def style(p):
            a=bytearray(v[p+32:p+80]);a[16:20]=bytes.fromhex('80134121')
            if p==light[0]:a[20:24]=bytes.fromhex('860a0320' if 18<=i<76 else '660a0320')
            else:a[20:24]=bytes.fromhex('660a0320')
            return a
        fg,bg=style(light[0]),style(shadow[0])
        words=list(tokenize(line.upper()))
        num=sum(c!=' ' for c in words)
        assert num<=len(row),(i,num,line,len(row))
        drawshadow=num<=min(len(shadow),len(light))
        total=sum(4 if c==' ' else tiles[c][2]-1 for c in words)
        center=66 if i<18 else (0 if i<76 else (100 if i==76 else 57))
        top=6 if i<76 else (49 if i==76 else 0)
        startx=center-total//2
        shapes=[]
        for c in words:
            if c==' ':startx+=4;continue
            x,y,w=tiles[c]
            shapes.append((x,y,w,startx))
            startx+=w-1
        args=[]
        for off,sty in ([(1,bg),(0,fg)] if drawshadow else [(0,fg)]):
            for x,y,w,left in shapes:args.append((x,y,w,13,left+off,top+off,w,13,sty))
        for j,(p,*_) in enumerate(row):
            yield quad(v,p,*(args[j] if j<len(args) else (0,0,0,0,0,0,0,0)))
    for start in [0x24b9c0,0x24cd50]:
        for i in range(16):
            p=start+i*208
            if i%4==0:
                x,y,w=tiles['STEREO' if i<8 else 'MONO']
                yield quad(v,p,x,y,w,13,210+65*(i//8)+int(i%8==0),5,38,14)
            else:yield quad(v,p,0,0,0,0,0,0,0,0)


    for delta in (0,0x2b0e10-0x1131e0):
        for p in [0x111230,0x111cc0,0x112820,0x1129c0,0x112b60,0x112c30,0x1132b0,0x113380,0x113450,0x1135f0,0x1136c0,0x113790]:
            yield quad(v,p+delta,0,0,0,0,0,0,0,0)
        for p in [0x1128f0,0x112a90]:
            yield quad(v,p+delta,158,38,68,12,24,24 if p==0x1128f0 else 22,64,14)
        for p in [0x1131e0,0x113520]:
            yield quad(v,p+delta,158,52,68,14,23,6 if p==0x1131e0 else 4,74,14)
    for p in [0x2523c0,0x252630,0x2527d0]:
        yield quad(v,p,0,0,0,0,0,0,0,0)
    for p,x,w,left in [(0x2522f0,124,28,243),(0x252560,170,30,211)]:
        yield quad(v,p,x,2,w,14,left,-13,41 if p!=0x252560 else 30,14)

    x,y,w=tiles['MOVE']
    yield quad(v,0x252700,x,y,w,13,165,-13,41,14)

