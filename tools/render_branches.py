"""Exercise all distinct disc layouts in a disposable live PCSX2 dialogue window."""
from dialogue_preview import *
import cv2
from collections import defaultdict

def mask(data):
    a=np.zeros((54,400),np.uint8)
    for g,x,y,t in data:
        dest=a[y:y+18,x+20:x+40]
        np.maximum(dest,font[g],out=dest)
    return cv2.resize(a[:,20:375],(355,58))

def correlation(frame,data,upper=False):
    ref=mask(data)
    y0,x0=(10,163) if upper else (378,92)
    area=np.asarray(frame)[y0:y0+72,x0:x0+374,0].copy()
    if len(data)<=4 or (len(data)<=6 and all(g in (62,125,254) for g,x,y,t in data)):
        ref=ref[:20,:60]
        area=area[:34,:79]
    return round(float(cv2.matchTemplate(area,ref,cv2.TM_CCOEFF_NORMED).max()),4)

def render(state,limit,upper):
    folder=Path('work/ui')/state
    out=folder/('upper' if upper else 'lower')
    out.mkdir(exist_ok=True)
    scenes=json.loads(Path('docs/scenes.json').read_text())
    base=disc['/DATA/DATA05.DAT;1'][0]
    variants=defaultdict(list)
    with target.open('rb') as f:
        for i,s in enumerate(scenes):
            f.seek(base+s['base'])
            scene=f.read(struct.unpack('<I',f.read(4))[0]-4)
            scene=struct.pack('<I',len(scene)+4)+scene
            if i==1:lab=scene
            sides={k:side for p,side,k in s['ops']}
            for k,key in enumerate(s['dialogue']):
                if (i,k)==(135,4) or sides.get(k,1)!=int(not upper):continue
                pos=struct.unpack_from('<I',scene,s['table']+k*4)[0]
                variants[tuple(read_record(scene,pos))].append(f'{i:03}.{k}')
    memory=(folder/'54.ram').read_bytes()
    table=scenes[1]['table']
    sig=lab[table:table+64]
    assert memory.count(sig)==1
    ee=memory.index(sig)-table
    slot=struct.unpack_from('<I',lab,table+(12 if upper else 4))[0]
    goal=slot-struct.unpack_from('<i',lab,slot+4)[0]
    count=max(map(len,variants))
    uv={}
    def packets(data):
        buf=bytearray()
        for glyph,x,y,ctrl in list(data)+[(0,0,0,0)]*(count-len(data)):
            packet=bytearray(80)
            packet[16:48]=lab[slot+16:slot+48]
            struct.pack_into('<IIII',packet,0,ctrl,glyph*180,0,0)
            struct.pack_into('<ii',packet,48,x*16,y*8)
            if uv:packet[24:32]=uv[glyph]
            packet[48+12]=1
            struct.pack_into('<ii',packet,64,x*16+288,y*8+144)
            packet[64+12]=1
            buf.extend(packet)
        return bytes(buf)+b'\xff'*4+bytes(12)
    items=sorted(variants,key=len,reverse=True)
    with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',target) as g:
        g.load_state(folder/'54.p2s')
        alphabet=sorted({0}|{v[0] for data in items for v in data})
        seed=[(g,(j%28)*12,(j//28)*18,0) for j,g in enumerate(alphabet)]
        assert len(seed)<=count
        payload=expand.pack(packets(seed),slot-goal)
        assert slot+len(payload)<goal and goal+80*(count+1)<=len(lab)
        if upper:
            for _ in range(2):
                g.step(4,['circle'])
                g.step(18,[])
                g.step(4,['circle'])
                g.step(60,[])
        g.write_memory(ee+slot,payload)
        g.step(4,['circle'])
        g.step(18,[])
        g.step(4,['circle'])
        im=g.step(600 if upper else 25,[])[0]
        im.save(out/'first.png')
        live=g.read_memory(ee+goal,80*count)
        for j,glyph in enumerate(alphabet):
            uv[glyph]=live[80*j+24:80*j+32]
        assert len(set(uv.values()))==len(alphabet)
        print(len(items),count,len(uv),flush=True)
        results={}
        if '--replace-first' in sys.argv:
            results=json.loads((out/'results.json').read_text())
            assert len(results)==sum(map(len,variants.values()))
            assert all(results[arg][0]==j for j,data in enumerate(items) for arg in variants[data])
        for j,data in enumerate(items[:limit]):
            g.write_memory(ee+goal,packets(data))
            im=g.step(3,[])[0]
            score=correlation(im,data,upper)
            if score<.8 or j%100==0 or limit<=20:
                im.save(out/f'capture-{j}.png')
                print(j,variants[data][0],score,flush=True)
            for arg in variants[data]:results[arg]=[j,score]
            if j%100==0 or j+1==min(limit,len(items)):
                (out/'results.json').write_text(json.dumps(results))
            if j>=6 and max(v[1] for v in list(results.values())[-5:])<.6:raise ValueError(j)
if __name__=='__main__':render(sys.argv[1],int(sys.argv[2]),'--upper' in sys.argv)


