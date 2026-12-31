"""Name-only pass. Keep the original Japanese glyphs byte-exact on expansion."""
from pathlib import Path
import json,struct
from expand import pack
def load_names(spec,blocks):
    terms=json.loads(Path('work/glossary/speakers.json').read_text('utf8'))
    return [terms['.'.join(str(q[1]) for q in blocks[k]['glyphs'])][1] for k in spec['speakers']]

def relocate(old,x,blocks,encode):
    names=load_names(x,blocks)
    table=x['table']
    original=x['names']
    ptr=lambda p:struct.unpack_from('<I',old,p)[0]
    start=ptr(table)
    names_at=len(old)-(1+len(names)//4)*16
    pattern=bytes.fromhex('2802a800')+struct.pack('<I',original)
    import re
    refs=[m.start()+4 for m in re.finditer(re.escape(pattern),old[:table])]
    assert len(refs)==2
    end=x['speakers'][-1]
    assert int(end[7:],16)-x['base']+80*len(blocks[end]['glyphs'])+16==len(old)
    labels=[encode(old[start:start+80],s,i) for i,s in enumerate(names)]
    slots=[set() for _ in x['dialogue']]
    for _,side,idx in x['ops']:slots[idx].add(side)
    records=[]
    for i,key in enumerate(x['dialogue']):
        p=ptr(table+4*i)
        assert p+x['base']==int(key[7:],16)
        raw=old[p:p+80*len(blocks[key]['glyphs'])+16]
        assert raw[-16:]==b'\xff'*4+bytes(12)
        records.append(raw)
    # Use original records for ambiguous playback paths and shared duplicates.
    need=start+sum(map(len,set(records)))+sum(map(len,set(labels)))-names_at
    best=None
    for mask in (0,1,2,3):
        compressed={r for i,r in enumerate(records) if len(slots[i])==1 and mask&(1<<next(iter(slots[i])))}
        # Equal text with varying playback slots cannot share one work address.
        for i,r in enumerate(records):
            if r in compressed and (len(slots[i])!=1 or any(q==r and slots[j]!=slots[i] for j,q in enumerate(records))):
                compressed.discard(r)
        length=[max((len(r)+64 for i,r in enumerate(records) if r in compressed and slots[i]=={slot}),default=0) for slot in (0,1)]
        extra=need-sum(len(r)-len(pack(r,0)) for r in compressed)
        for external in range(4):
            tail=sum(n for i,n in enumerate(length) if external&(1<<i))
            remaining=extra+sum(length)-tail
            cost=(max(0,remaining),tail,len(compressed),remaining)
            if tail<=0x62ea40-0x62bbe0 and (best is None or cost<best[0]):best=(cost,compressed,length,external)
        if best[0][:3]==(0,0,0):break
    cost,compressed,length,external=best
    if cost[0]:return None,cost[0]
    scene=bytearray(old)
    put=lambda p,w:struct.pack_into('<I',scene,p,w)
    for pos in refs:put(pos,names_at)
    scene[names_at:]=bytes(len(old)-names_at)
    scratch=names_at
    tail=0x62bbe0
    dest={}
    for slot,n in enumerate(length):
        if external&(1<<slot):
            dest[slot]=tail
            tail+=n
        else:
            scratch-=n
            dest[slot]=-scratch
    cur=start
    for t,rows in [(table,records),(names_at,labels)]:
        pool={}
        for i,raw in enumerate(rows):
            if raw not in pool:
                pool[raw]=cur
                data=raw
                if t==table and raw in compressed:
                    addr=dest[next(iter(slots[i]))]
                    data=pack(raw,addr if addr>0 else addr+cur)
                assert cur+len(data)<=scratch
                scene[cur:cur+len(data)]=data
                cur+=len(data)
            put(t+4*i,pool[raw])
    return bytes(scene),dict(table=names_at,labels=names,count=len(compressed),tail=tail-0x62bbe0)
