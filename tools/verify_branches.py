"""Audit every scene's event stream, display sites and concurrent text buffers."""
from inspect_build import read_record
from build import *
from collections import Counter

def word(data,p):
    return struct.unpack_from('<I',data,p)[0]

def audit():
    scenes=json.loads(Path('docs/scenes.json').read_text())
    english=json.loads(Path('work/source/rebuilt.json').read_text())
    base=disc['/DATA/DATA05.DAT;1'][0]
    report=[]
    excluded=Counter()
    with iso.open('rb') as orig,target.open('rb') as translated:
        for i,s in enumerate(scenes):
            off=base+s['base']
            orig.seek(off)
            size=word(orig.read(4),0)
            orig.seek(off)
            before=orig.read(size)
            translated.seek(off)
            after=translated.read(size)
            table=s['table']
            nt=s['names']
            expected=bytearray(before[:table])
            if i>=5:
                new=size-16*(1+len(s['speakers'])//4)
                sites=[p for p in range(4,table,4) if word(before,p-4)==0xa80228 and word(before,p)==nt]
                assert len(sites)==2
                for p in sites:struct.pack_into('<I',expected,p,new)
                nt=new
            assert after[:table]==expected,i
            # 73 2C A8 embeds two operands followed by a scene-local target.
            # Compare the target and fall-through independently for every selector.
            dispatch=[]
            for site in range(4,table-16,4):
                if not before.startswith(b'\x73\x2c\xa8',site):continue
                assert before[site+4:site+7]==b'\x0c\x01\xa8'
                assert before[site:site+16]==after[site:site+16]
                branch=word(before,site+12)
                for addr in (branch,site+16):
                    assert 4<=addr<=table-4 and addr%4==0
                    assert before[addr:addr+4]==after[addr:addr+4]
                dispatch.append([site,before[site+3],before[site+7],
                                 word(before,site+8),branch,site+16])
            ops=s['ops']
            # Search the whole prefix again, including offsets above 64 KiB.
            # Exclude only exact data patterns, never a duration by itself.
            sites=[]
            for p in range(4,table-8,4):
                if before[p:p+2]!=bytes((115,0)) or before[p+2]>1 or before[p+3]>=len(s['dialogue']):continue
                window=struct.unpack_from('<5I',before,p-8)
                if window in [(23,104,115,66,0),(23,100,115,66,0),
                              (125,0xaa000b,115,810,0xaaa9a8)]:
                    excluded[window]+=1
                else:sites.append([p,before[p+2],before[p+3]])
            assert sites==ops,(i,sites)
            counts=Counter(k for p,side,k in ops)
            assert all(v==1 for v in counts.values())
            sides={k:side for p,side,k in ops}
            for p,side,k in ops:
                assert after[p:p+4]==bytes([115,0,side,k])
            linear=[k for p,side,k in ops]==list(range(len(s['dialogue'])))
            assert linear==s['linear']
            spans={}
            end=table
            for category,t in [('speakers',nt),('dialogue',table)]:
                for j,key in enumerate(s[category]):
                    p=word(after,t+4*j)
                    data=read_record(after,p)
                    assert data and list(map(list,data))==english[key]['glyphs'],(i,j)
                    assert english[key]['text'].strip().isascii(),(i,j)
                    if category=='speakers' or j not in sides:
                        assert word(after,p) in (0,16)
                        if category=='dialogue':
                            assert (i,j) in [(135,4),(307,0)]
                            if i==135:assert after[472:476]==bytes([115,5,0,4])
                        end=max(end,p+80*len(data)+16)
                        continue
                    count,rel=struct.unpack_from('<ii',after,p)
                    assert -count==len(data)+1
                    end=max(end,p+64-16*count)
                    dst=rel if rel>0 else p-rel
                    name=('font' if rel>0 else 'local')+str(sides[j])
                    a,b=spans.get(name,(dst,dst))
                    assert a==dst
                    spans[name]=(a,max(b,dst-80*count))
            for name,(a,b) in spans.items():
                if name.startswith('local'):assert end<=a<b<=nt,(i,end,a,b,nt)
                else:assert 0x62bbe0<=a<b<=0x62ea40
                for other,(c,d) in spans.items():
                    if other[:-1]==name[:-1] and other!=name:assert b<=c or d<=a
            report.append(dict(scene=i,sequential=linear,display=ops,buffers=spans,dispatch=dispatch,
                special=[j for j in range(len(s['dialogue'])) if j not in counts]))
    assert sorted(excluded.values())==[8,320,320]
    assert len(report)==320 and sum(len(a['display']) for a in report)==9921
    print(sum(bool(a['dispatch']) for a in report),'scenes with',
          sum(len(a['dispatch']) for a in report),'dispatch sites')
    Path(f'docs/branches-{version}.json').write_text(json.dumps(report))
    print(len(report),'scenes,',sum(not a['sequential'] for a in report),'nonsequential')
if __name__=='__main__':audit()

