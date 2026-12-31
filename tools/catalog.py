"""Index sequential DATA05 dialogue tables and retain raw tokens for review."""
from inventory import *
import sys
blocks=json.loads(Path('work/source/blocks.json').read_text())
chars=''.join(Path('tools/glyphs.txt').read_text('utf8').splitlines())
assert len(chars)==1891
def decode(v):
    return ''.join(('\n' if t==16 else '')+(f'<{g}>' if 257<=g<=287 else chars[g]) for t,g,x,y in v['glyphs'])
def catalog():
    disc=json.loads(Path('docs/disc.json').read_text())
    with iso.open('rb') as f:
        f.seek(disc['/DATA/DATA05.DAT;1'][0])
        buf=f.read(0xce00000)
    groups=[]
    end=0
    for k,v in blocks.items():
        if not k.startswith('DATA05'):continue
        p=int(k[7:],16)
        if end!=p:groups.append([])
        groups[-1].append(k)
        end=p+len(v['glyphs'])*80+16
    scenes=[]
    for group,names in zip(groups,groups[1:]):
        start=int(group[0][7:],16)
        table=start-((len(group)+4)//4)*16
        base=start-struct.unpack_from('<I',buf,table)[0]
        if base%2048 or base<0 or base>=table:continue
        if not all(struct.unpack_from('<I',buf,table+i*4)[0]+base==int(k[7:],16) for i,k in enumerate(group)):continue
        nxt=int(names[0][7:],16)
        nt=nxt-((len(names)+4)//4)*16
        if nt>=base+struct.unpack_from('<I',buf,base)[0]:continue
        if not all(struct.unpack_from('<I',buf,nt+i*4)[0]+base==int(k[7:],16) for i,k in enumerate(names)):continue
        ops=[(j-base,buf[j+2],buf[j+3]) for j in range(base,min(base+0x10000,table),4) if buf[j:j+2]==b's\0' and buf[j+4:j+8] not in (bytes([66,0,0,0]),bytes([42,3,0,0])) and buf[j+2]<2 and buf[j+3]<len(group)]
        if not ops: continue
        scenes.append(dict(base=base,table=table-base,names=nt-base,dialogue=group,speakers=names,ops=ops,linear=[o[2] for o in ops]==list(range(len(group)))))
    Path('docs/scenes.json').write_text(json.dumps(scenes,indent=1))
    print(len(scenes),'pairs',sum(x['linear'] for x in scenes),'linear',sum(len(x['dialogue']) for x in scenes),'dialogue runs')
    for scene in scenes[:8]:print(hex(scene['base']),len(scene['dialogue']),[decode(blocks[k]) for k in scene['speakers']][:8])
    for k,v in blocks.items(): v['draft']=decode(v)
    Path('work/source/decoded.json').write_text(json.dumps(blocks,ensure_ascii=False),'utf8')
if __name__=='__main__':
    if len(sys.argv)==1:catalog()
    else:
        for k,v in blocks.items():
            if sys.argv[1] in k or sys.argv[1] in decode(v): print(k,decode(v))


