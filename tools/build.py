from inventory import *
from PIL import Image,ImageDraw
import numpy as np,string
from functools import lru_cache
version='0.1.33'
import os
target=Path(os.environ.get('SC_OUTPUT','work/output'))/f'SC-en-{version}.iso'
disc=json.loads(Path('docs/disc.json').read_text())
dat=disc['/DATA/DATA02.DAT;1'][0]
with iso.open('rb') as f:
    f.seek(disc['/DATA/DATA00.DAT;1'][0]+0xa800)
    u=np.frombuffer(f.read(1920*180),'u1')
font=np.stack([u%16,u//16],1).reshape(-1,18,20)
ids=dict(zip(string.ascii_uppercase+string.ascii_lowercase,range(189,241)))
ids.update(zip(string.digits,range(1,11)))
ids.update({'/':242,'+':13,'*':250,'[':282,']':283,'(':145,')':146,'?':125,'.':254,'@':257,'~':258,chr(39):246,'!':62,'#':259,'^':260,'-':243,',':247,':':252})
ids.update(dict(zip('{}%=<>$&|;_!',(273,274,11,251,1569,1570,269,270,271,272,278,62))))
ids.update({'^':260,'~':258,'?':125,'\\':279,'`':1571,'"':1572})
ids.update({'<':1569,'>':1570,'\u00a5':290})
from ofl_font import replace_latin
packed_font=replace_latin(font,ids)
@lru_cache(None)
def metric(g):
    cols=np.nonzero(font[g])[1]
    return int(cols.min()),int(cols.max()+1)
def layout(line):
    import re
    line=re.sub(r'\{(2[6-8]\d)\}',lambda m:chr(0xe000+int(m[1])),line)
    x=0
    chars=[]
    for ch in line.replace('@','@~').replace('#','#^'):
        if ch==' ':
            x+=6
            continue
        g=ord(ch)-0xe000 if ord(ch)>=0xe000 else ids[ch]
        a,b=metric(g)
        chars.append((g,x-a))
        x+=b-a+(0 if ch in '@#' else 1)
    return chars,x-2
def encode(template,text,idx,center=None,columns=None,limit=None):
    if limit:
        assert not columns and center is None and '\n' not in text
        scale=min(1,limit/(layout(text)[1]+2))
        raw=bytearray(encode(template,text,idx))
        for pos in range(0,len(raw)-16,80):
            for field in (48,64):
                x=struct.unpack_from('<i',raw,pos+field)[0]
                struct.pack_into('<i',raw,pos+field,round(scale*x))
        return bytes(raw)
    if columns:
        # The engine overlays level numbers at fixed positions on both rows.
        out=bytearray()
        for word,(origin,limit) in zip(text.split(),columns,strict=True):
            scale=min(1,limit/(layout(word)[1]+2))
            raw=bytearray(encode(template,word,idx)[:-16])
            for pos in range(0,len(raw),80):
                for field in (48,64):
                    x=struct.unpack_from('<i',raw,pos+field)[0]
                    struct.pack_into('<i',raw,pos+field,origin*16+round(scale*x))
            out.extend(raw)
        return bytes(out)+b'\xff'*4+bytes(12)
    out=bytearray()
    for y,line in enumerate(text.split('\n')):
        chars,width=layout(line)
        if width>438: raise ValueError((idx,line,width))
        for j,(g,x) in enumerate(chars):
            cmd=bytearray(template)
            struct.pack_into('<II',cmd,0,16 if y and not j else 0,g*180)
            x=round((x+(center-width)/2 if center is not None else x)*16)
            struct.pack_into('<ii',cmd,48,x,y*144)
            struct.pack_into('<ii',cmd,64,x+288,y*144+144)
            out.extend(cmd)
    return bytes(out)+b'\xff'*4+bytes(12)
def preview(data,base,table,rows,name):
    canvas=Image.new('L',(560,len(rows)*64))
    draw=ImageDraw.Draw(canvas)
    for n,i in enumerate(rows):
        p=base+struct.unpack_from('<I',data,table+i*4)[0]
        draw.text((2,n*64),str(i),255)
        while data[p:p+4]!=b'\xff'*4:
            g=struct.unpack_from('<I',data,p+4)[0]//180
            x,y=struct.unpack_from('<ii',data,p+48)
            tile=Image.fromarray(font[g]*50)
            canvas.paste(255,(50+x//16,n*64+y//8),tile)
            p+=80
    canvas.save('work/ui/'+name+'.png')
def patch():
    yield disc["/DATA/DATA00.DAT;1"][0]+0xa800,u.tobytes(),packed_font
    # Save browser title. Keep the 20-byte wrap and the two slot digits in place.
    # The alternate icon.sys format string uses a 13-character prefix.
    alt_off=disc['/SLPS_252.96;1'][0]+0x4c3ea0
    alt_old=bytes.fromhex('8358815b8370815b838d837b8362836791e590ed838a8341838b257300')
    alt_new=''.join(chr(ord(c)+0xfee0) if c!=' ' else chr(0x3000) for c in 'SRW Scramble ').encode('cp932')+b'%s\0'
    with iso.open('rb') as f:
        f.seek(alt_off)
        assert len(alt_new)==len(alt_old) and f.read(len(alt_old))==alt_old
    card_title_off=disc['/SLPS_252.96;1'][0]+0x4c2420
    with iso.open('rb') as f:
        f.seek(card_title_off)
        raw=f.read(46)
    assert raw.hex()=='8358815b8370815b838d837b8362836791e590ed8358834e838983938375838b8352837d8393835f815b824f824f'
    text='SRW SC PS2'+'Save Slot  '
    full=''.join(chr(ord(c)+0xfee0) if c!=' ' else chr(0x3000) for c in text).encode('cp932')
    assert len(full)==42
    card_template=raw
    card_title=full+raw[42:]

    blocks=json.loads(Path('work/source/blocks.json').read_text())
    with iso.open('rb') as f:
        f.seek(dat)
        data=bytearray(f.read(3489792))
    changes=[]
    for group,base,start,table,count,end,centers in [
        ('card',p,q,q-256,63,q+0x102b0,{50:54,51:36,52:54}) for p,q in [(0xbf800,0xce510),(0xe6000,0x105cc0)]
    ]+[('options',0x160000,0x16de50,0x16de00,17,0x16f770,{0:306,10:36,11:54,12:72,13:72,14:126,15:54})]:
        rows={int(i):s for i,s in json.loads(Path(f'work/translation/en/{group}.en.json').read_text()).items()}
        old=bytes(data[table:end])
        assert set(rows)=={i for i in range(count) if struct.unpack_from('<I',data,table+i*4)[0]}
        pool={}
        cursor=start
        for i,text in rows.items():
            p=base+struct.unpack_from('<I',old,i*4)[0]
            key=f'DATA02-{p:08x}'
            v=blocks[key]
            assert hashlib.sha256(old[p-table:p-table+80*len(v['glyphs'])]).hexdigest()==v['sha256']
            blob=encode(old[start-table:start-table+80],text,i,centers.get(i))
            if blob not in pool:
                pool[blob]=cursor
                assert cursor+len(blob)<=end
                data[cursor:cursor+len(blob)]=blob
                cursor+=len(blob)
            struct.pack_into('<I',data,table+i*4,pool[blob]-base)
            changes.append([key,i,v['sha256'],pool[blob]])
        print(hex(start),end-cursor,'bytes spare')
        preview(data,base,table,rows,group+'-preview')
        yield dat+table,old,bytes(data[table:end])
    offset=disc['/DATA/DATA03.DAT;1'][0]
    with iso.open('rb') as f:
        f.seek(offset)
        data=bytearray(f.read(2416640))
    base=0x61000
    for group,table,start,end in [('deploy',0xe1520,0xe15d0,0xe7e40),('prompts',0xfa730,0xfa760,0xfeff0),('confirm',0xfeff0,0xff000,0xff1b0)]:
        old=bytes(data[table:end])
        rows={int(i):v for i,v in json.loads(Path(f'work/translation/en/{group}.en.json').read_text()).items()}
        ptr=start
        for i,line in rows.items():
            src=struct.unpack_from('<I',old,4*i)[0]+base
            key=f'DATA03-{src:08x}'
            record=blocks[key]
            blob=encode(old[start-table:start-table+80],line,i,(36 if not i else 54) if group=='confirm' else None)
            assert ptr+len(blob)<=end
            struct.pack_into('<I',data,table+4*i,ptr-base)
            data[ptr:ptr+len(blob)]=blob
            changes.append([key,i,record['sha256'],ptr])
            ptr+=len(blob)
        preview(data,base,table,rows,group+'-preview')
        yield offset+table,old,bytes(data[table:end])
    from tables import resources
    yield from resources(iso,disc,blocks,encode,changes)
    from credits import credit_changes
    from title_labels import title_changes
    yield from title_changes(iso,disc)
    yield from credit_changes(iso,disc)
    from banners import banner_changes
    yield from banner_changes(iso,disc)
    from labels import graphic_changes
    yield from graphic_changes(iso,disc)
    from expand import hook,pack
    with iso.open('rb') as f:
        pos,size=disc['/SLPS_252.96;1']
        f.seek(pos)
        elf=f.read(size)
        hooked=bytearray(hook(elf))
        assert hooked[card_title_off-pos:card_title_off-pos+46]==card_template
        hooked[card_title_off-pos:card_title_off-pos+46]=card_title
        assert hooked[alt_off-pos:alt_off-pos+len(alt_old)]==alt_old
        hooked[alt_off-pos:alt_off-pos+len(alt_old)]=alt_new
        yield pos,elf,bytes(hooked)
    scenes=json.loads(Path('docs/scenes.json').read_text())
    batches=json.loads(Path('work/translation/en/scenes.en.json').read_text())
    for batch in batches:
        group,names=batch['group'],batch['speakers']
        spec=scenes[batch['scene']]
        base,table,name_table=spec['base'],spec['table'],spec['names']
        assert len(spec['speakers'])==len(names)
        with iso.open('rb') as f:
            pos=disc['/DATA/DATA05.DAT;1'][0]+base
            f.seek(pos)
            size=int.from_bytes(f.read(4),'little')
            f.seek(pos)
            old=f.read(size)
        scene=bytearray(old)
        lines=json.loads(Path(f'work/translation/en/{group}.en.json').read_text())
        slots={i:slot for _,slot,i in spec['ops']}
        unmapped=set(range(len(lines)))-slots.keys()
        assert (not unmapped or batch['scene'] in (135,307)) and max(slots,default=-1)<len(lines)
        start=struct.unpack_from('<I',old,table)[0]
        cursor=start
        records=[]
        refs_by_slot={}
        for i,line in enumerate(lines):
            guide=batch['scene']==135 and i==4
            if '\n' not in line:
                wrapped=['']
                for word in line.split():
                    candidate=(wrapped[-1]+' '+word).strip()
                    if layout(candidate)[1]>(430 if guide else 352):wrapped.append(word)
                    else:wrapped[-1]=candidate
                line='\n'.join(wrapped)
            assert len(line.splitlines())<=(12 if guide else 3),(i,line)
            assert max(layout(row)[1] for row in line.splitlines())<=(438 if guide else 356)
            raw=encode(old[start:start+80],line,i,540 if guide else None)
            records.append(raw)
            k=(slots.get(i),raw)
            if k not in refs_by_slot:
                refs_by_slot[k]=cursor
                cursor+=len(raw) if i in unmapped else len(pack(raw,0))
        # Speaker names remain independently resident.
        original_names=name_table

        if batch['scene']>=5:

            name_table=size-16*(1+len(names)//4)
            refs=[j for j in range(4,table,4) if old[j-4:j+4]==bytes.fromhex('2802a800')+struct.pack('<I',original_names)]
            assert len(refs)==2
            for j in refs:struct.pack_into('<I',scene,j,name_table)
            scene[name_table:]=bytes(size-name_table)
        ptr=cursor
        for i,name in enumerate(names):
            blob=encode(old[start:start+80],name,i)
            struct.pack_into('<I',scene,name_table+i*4,ptr)
            scene[ptr:ptr+len(blob)]=blob
            ptr+=len(blob)
        # Use the original table first. Only overflow may use the trailing
        # blank and box glyphs above tile 1890 of the permanent font.
        assert set(slots.values())<={0,1}
        assert len({(slot,i) for _,slot,i in spec['ops']})+len(unmapped)==len(records)
        name_end=ptr
        lengths={slot:max((len(raw)+64 for i,raw in enumerate(records) if slots.get(i)==slot),default=0) for slot in (0,1)}
        absolute={}
        dest={}
        spill=0x62bbe0
        for slot in sorted(lengths,key=lengths.get,reverse=True):
            n=lengths[slot]
            if ptr+n<=name_table:
                dest[slot]=ptr
                ptr+=n
            else:
                absolute[slot]=spill
                spill+=n
        assert spill<=0x62ea40 and ptr<=name_table,(group,spill-0x62ea40,ptr-name_table)
        if absolute:print(group,'font tail',absolute,lengths)
        cursor=start
        for i,raw in enumerate(records):
            slot=slots.get(i)
            recordptr=refs_by_slot[slot,raw]
            struct.pack_into('<I',scene,table+i*4,recordptr)
            if recordptr<cursor:continue
            assert recordptr==cursor
            blob=raw if slot is None else pack(raw,absolute[slot] if slot in absolute else cursor-dest[slot])
            scene[cursor:cursor+len(blob)]=blob
            cursor+=len(blob)
        assert cursor==name_end-sum(len(encode(old[start:start+80],name,i)) for i,name in enumerate(names))
        for t,n in [(table,len(lines)),(name_table,len(names))]:
            for i in range(n):
                src=struct.unpack_from('<I',old,(original_names if t==name_table else t)+i*4)[0]
                key=f'DATA05-{base+src:08x}'
                changes.append([key,i,blocks[key]['sha256'],struct.unpack_from('<I',scene,t+i*4)[0]])
        yield pos,old,bytes(scene)
    from characters import relocate
    stats={}
    done={b['scene'] for b in batches}
    with iso.open('rb') as f:
        for n,x in enumerate(scenes):
            if n in done:continue
            pos=disc['/DATA/DATA05.DAT;1'][0]+x['base']
            f.seek(pos)
            size=int.from_bytes(f.read(4),'little')
            f.seek(pos)
            old=f.read(size)
            new,info=relocate(old,x,blocks,encode)
            stats[n]=info
            if new is None:
                print('name shortfall',n,info)
                continue
            for i,key in enumerate(x['speakers']):
                dest=struct.unpack_from('<I',new,info['table']+4*i)[0]
                changes.append([key,i,blocks[key]['sha256'],dest])
            yield pos,old,new
    Path('docs/name_pass.json').write_text(json.dumps(stats,indent=1))
    Path('docs/inserted.json').write_text(json.dumps(changes,indent=1))
if __name__=='__main__':
    import sys
    changes=list(patch())
    if 'write' in sys.argv:
        with iso.open('rb') as f,target.open('wb') as out:
            digest=hashlib.sha256()
            while b:=f.read(8<<20):
                digest.update(b)
                out.write(b)
            assert digest.hexdigest()==sha
            for off,old,new in changes:
                out.seek(off)
                out.write(new)
        with target.open('rb') as f:
            for off,old,new in changes:
                f.seek(off)
                assert f.read(len(new))==new
        print(target)










