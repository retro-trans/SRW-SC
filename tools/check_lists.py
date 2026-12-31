"""Check list windows and decoded packet lifetimes in the rebuilt menu archives."""
from build import *
from itertools import combinations
terms=json.load(open('work/translation/en/tables.en.json'))
groups=json.load(open('docs/tables.json'))
rows=json.load(open('docs/inserted.json'))
out={}
with target.open('rb') as f:
    for name in ['viewer','music']:
        packets={}
        sources=[]
        for key,i,_,ptr in rows:
            if key not in groups or groups[key][2]!=name:continue
            base,table,_=groups[key]
            offset=disc['/DATA/'+key[:6]+'.DAT;1'][0]+base
            f.seek(offset)
            size=int.from_bytes(f.read(4),'little')
            f.seek(offset+table+i*4)
            assert int.from_bytes(f.read(4),'little')==ptr
            f.seek(offset+ptr)
            first,delta=struct.unpack('<ii',f.read(8))
            length=len(layout(terms[name][i])[0])
            if first<-1:
                assert -first==length+1 and delta<0
                start=ptr-delta
                end=start+80*(length+1)
                sources.append((ptr,ptr+80+length*16))
                assert end<=size
                packets[i]=(start,end)
            else:
                sources.append((ptr,ptr+16+length*80))
        def separate(a,b):return a[1]<=b[0] or b[1]<=a[0]
        for v in packets.values():
            assert all(separate(v,p) for p in sources)
        def check(ids):
            for a,b in combinations(ids,2):
                if a in packets and b in packets:assert separate(packets[a],packets[b]),(a,b)
        first=89 if name=='viewer' else 0
        for j in range(38):
            ids=[first+(j+k)%38 for k in range(10)]
            assert all(i in packets for i in ids)
            check(ids)
        if name=='viewer':
            for j in range(127,182):check(range(j,j+4))
        out[name]=packets
        print(name,len(packets),'compact rows')
assert terms['viewer'][89:127]==terms['music']
Path('docs/list-buffers.json').write_text(json.dumps(out,indent=1))
