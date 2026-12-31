"""Repack native text pools. Table pointers are relative to the owning script."""
import json,struct
from pathlib import Path
from expand import pack
from build import layout
groups=[
(3,0x61000,[(0x96580,'ally',71),(0xa2560,'attack',33),(0xa7d30,'details',27),(0xd21d0,'items',32),(0xd4bc0,'ally',54),(0xdd530,'pilot',19),(0xe98a0,'map',27),(0xedb60,'itemhelp',21),(0xf9190,'bases',24),(0x100980,'short',27)]),
(3,0x1d8000,[(0x1ead10,'ally',71),(0x1f6d80,'enemy',71)]),
(6,0x55000,[(0x60f80,'details',27)]),
(6,0xc7000,[(0xc9f80,'ally',71),(0xd5ff0,'enemy',71),(0xdfe80,'titles',27),(0xe2fd0,'map',27),(0xe7310,'mission',26)]),
(6,0x1aa000,[(0x1d8fc0,'ally',71),(0x1e5030,'enemy',71),(0x1ee7b0,'items',32),(0x1f2630,'attack',33)]),
(6,0x264c30,[(0x267bb0,'ally',71),(0x273c20,'enemy',71),(0x27dab0,'titles',27),(0x280c00,'map',27),(0x284f40,'mission',26)])]
extra={
 0x43000:[(0x50240,'main',4)],
 0xb8000:[(0xb86f0,'chapter',31)],
 0xbf800:[(0xc85a0,'chapter',31)],
 0xe6000:[(0xffd50,'chapter',31)],
 0x14f800:[(0x15e800,'replay',2)],
 0xc000:[(0xd650,'range',4)],
 0x2c8000:[(0x2d26f0,'sound',6),(0x2d54e0,'voices',32),(0x2fbdf0,'music',38)],
 0x55000:[(0x8b4c0,'help',41),(0xc3300,'controls',5)],
 0x61000:[(0x66400,'moves',176),(0xe0150,'stats',6),(0xe7e60,'kits',10),(0xff3d0,'levels',22)],
 0x1aa000:[(0x1b7c90,'moves',176),(0x1ed480,'tactics',14),(0x1f10d0,'charge',6),(0x1f7da0,'hud',88)],
 0x1d8000:[(0x1ff1f0,'results',72)],
 0xc7000:[(0xde4c0,'rating',4),(0xdf3c0,'orders',10),(0xe7240,'count',1)],
 0x264c30:[(0x27c0f0,'rating',4),(0x27cff0,'orders',10),(0x284e70,'count',1)],
 0x1f000:[(0x81fe0,'viewer',277)],
 0x114800:[(0x115f30,'alert',282)]}
groups.extend([(2,a,[]) for a in (0x43000,0xb8000,0xbf800,0xe6000,0x14f800)])
groups.extend([(5,0xc000,[]),(6,0x2c8000,[]),(4,0x1f000,[]),(6,0x114800,[])])
for base,start,i,n in [
 (0x721c000,0x7256ee0,0,2),(0x7ace000,0x7b08ee0,2,1),(0x7b0c800,0x7b476f0,3,3),
 (0x7b51000,0x7b8bee0,6,1),(0x7e5b800,0x7e966e0,7,2),(0x9b11000,0x9b4f160,9,2),
 (0x9b54000,0x9b8eed0,11,1),(0x9b93000,0x9bcded0,12,1),(0x9bd1000,0x9c0bed0,13,1),
 (0x9c0e000,0x9c48ee0,14,2),(0x9c50000,0x9c8aed0,16,1),(0x9c8e800,0x9ccc960,17,2),
 (0x9cd2000,0x9d10160,19,2),(0x9d56000,0x9d94160,21,2),(0x9d9c000,0x9dda170,23,1),
 (0xa4b0800,0xa4eb720,24,1)]:
    groups.append((5,base,[]))
    extra[base]=[(start,'guide'+str(i),n)]
def resources(iso,disc,blocks,encode,changes):
    terms=json.loads(Path('work/translation/en/tables.en.json').read_text())
    manifest={}
    with iso.open('rb') as f:
        for archive,base,tables in groups:
            offset=disc[f'/DATA/DATA0{archive}.DAT;1'][0]+base
            f.seek(offset)
            size=int.from_bytes(f.read(4),'little')
            f.seek(offset)
            old=f.read(size)
            new=bytearray(old)
            free=[]
            pool={}
            indices=[]
            spans=[]
            for start,group,n in extra.get(base,[]):
                keys=sorted(k for k in blocks if k.startswith(f'DATA0{archive}-') and int(k[7:],16)>=start)[:n]
                assert len(terms[group])==len(keys)==n
                end=-1
                for i,key in enumerate(keys):
                    ptr=int(key[7:],16)-base
                    if ptr!=end:
                        bound=ptr
                        free.append([ptr,ptr])
                    # Find the owning relative pointer immediately before the pool.
                    needle=struct.pack('<I',ptr)
                    addr=old.rfind(needle,max(0,bound-0x7000),bound)
                    while addr>=0 and addr%4:addr=old.rfind(needle,max(0,bound-0x7000),addr)
                    assert addr>=0,(key,hex(bound))
                    text=terms[group][i]
                    if group.startswith('guide'):
                        text='\n'*max(0,(13-len(text.splitlines()))//2)+text
                    columns=None
                    if group=='stats' and i<2:
                        columns=([(x,16 if x!=205 else 24) for x in [0,41,82,123,164,205,255]]
                                 if i==0 else [(x,37) for x in (0,90,180)])
                    raw=encode(old[ptr:ptr+80],text,i,540 if group.startswith('guide') else None,columns,
                               208 if group=='moves' else 178 if group=='viewer' and i<77 else
                               170 if group=='viewer' and (85<=i<89 or i>=127) else None)
                    # Ten tracks can be visible at once. Use 13 buffers, including wraparound.
                    music=i if group=='music' else i-89 if group=='viewer' and 89<=i<127 else None
                    k=(1+music%13 if music is not None else 0,raw)
                    if group=='viewer' and 127<=i<182 and len(text.replace(' ',''))>=7 and layout(text)[1]+2<=170:
                        k=(14+i%4,raw)
                    pool[k]=None
                    indices.append((addr,key,i,group,addr-4*i,k))
                    end=ptr+80*len(blocks[key]['glyphs'])+16
                    assert old[end-16:end]==b'\xff'*4+bytes(12)
                    free[-1][1]=end
                    spans.append((addr,addr+4))
            spans.extend(map(tuple,free))
            for start,group,n in tables:
                start-=base
                table=start-16*(n//4+1)
                ptr=start
                for i,text in enumerate(terms[group][:n]):
                    addr=table+4*i
                    assert struct.unpack_from('<I',old,addr)[0]==ptr,(group,i,hex(ptr))
                    key=f'DATA0{archive}-{ptr+base:08x}'
                    info=blocks[key]
                    cmd=old[ptr:ptr+80]
                    raw=encode(cmd,text,i,234 if group=='map' else None,limit={'pilot':288,'ally':166,'enemy':166,'attack':213}.get(group))
                    compact=group=='mission'
                    pool[compact,raw]=None
                    indices.append((addr,key,i,group,table,(compact,raw)))
                    ptr+=80*len(info['glyphs'])+16
                    assert old[ptr-16:ptr]==b'\xff'*4+bytes(12)
                free.append([start,ptr])
            sizes={k:len(pack(k[1],0)) if k[0] else len(k[1]) for k in pool}
            space={}
            for lane,raw in pool:
                if lane:space[lane]=max(space.get(lane,0),len(raw)+64)
            scratch=sum(space.values())
            if base==0x1f000:
                starts={}
                for lane,size in sorted(space.items(),key=lambda it:-it[1]):
                    area=max((a for a in free if a[1]-a[0]>=size),key=lambda a:a[1])
                    area[1]-=size
                    starts[lane]=area[1]
                dest=min(starts.values())
            elif scratch:
                area=max((a for a in free if a[1]-a[0]>=scratch),key=lambda a:a[1])
                area[1]-=scratch
                dest=area[1]
                starts={}
                cursor=dest
                for lane in sorted(space):
                    starts[lane]=cursor
                    cursor+=space[lane]
            spare=sum(b-a for a,b in free)-sum(sizes.values())
            print(hex(base),'table bytes left',spare)
            assert spare>=0
            for k in sorted(pool,key=lambda k:(bool(k[0]),sizes[k]),reverse=True):
                size=sizes[k]
                area=min((a for a in free if a[1]-a[0]>=size and (not k[0] or a[0]<dest)),key=lambda a:a[1]-a[0])
                pos=area[0]
                area[0]+=size
                pool[k]=pos
                if k[0]:
                    assert pos<dest
                    new[pos:pos+size]=pack(k[1],pos-starts[k[0]])
                else:new[pos:pos+size]=k[1]
            for addr,key,i,group,table,k in indices:
                struct.pack_into('<I',new,addr,pool[k])
                changes.append([key,i,blocks[key]['sha256'],pool[k]])
                manifest[key]=[base,table,group]
            for start,group,n in tables:
                a=start-base-16*(n//4+1)
                b=start-base+sum(80*len(blocks[rec[1]]['glyphs'])+16 for rec in indices if rec[4]==a)
                spans.append((a,b))
            prev=0
            for a,b in sorted(spans):
                assert a>=prev and b<=len(old),(hex(a+base),hex(b+base),hex(prev+base))
                yield offset+a,old[a:b],bytes(new[a:b])
                prev=b
    Path('docs/tables.json').write_text(json.dumps(manifest,indent=1))




