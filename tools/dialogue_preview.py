"""Render selected translated records in a disposable headless laboratory scene."""
import sys
from pathlib import Path
sys.path.insert(0,r'E:\Projects\PCSX2\pcsx2-gsrunner')
from headless import Session
from build import *
from inspect_build import read_record
import expand

def prepare(run):
    import subprocess
    route=Path('docs/mission1.txt').read_text().split()[:54]
    subprocess.run([sys.executable,'tools/play.py',run,str(target),*route,'dump'],check=True)

def run(state,requests):
    scenes=json.loads(Path('docs/scenes.json').read_text())
    if requests==['longest']:
        rebuilt=json.loads(Path('work/source/rebuilt.json').read_text())
        requests=[]
        for i,scene in enumerate(scenes):
            def score(k):
                g=rebuilt[scene['dialogue'][k]]['glyphs']
                return -1 if (i,k)==(135,4) else len(g)
            requests.append(f"{i:03}."+str(max(range(len(scene['dialogue'])),key=score)))
    folder=Path('work/ui')/state
    memory=(folder/'54.ram').read_bytes()
    base=disc['/DATA/DATA05.DAT;1'][0]
    with target.open('rb') as f:
        def load(i):
            f.seek(base+scenes[i]['base'])
            n=struct.unpack('<I',f.read(4))[0]
            return struct.pack('<I',n)+f.read(n-4)
        lab=load(1)
        table=scenes[1]['table']
        sig=lab[table:table+64]
        assert memory.count(sig)==1
        ee=memory.index(sig)-table
        slot=struct.unpack_from('<I',lab,table+4)[0]
        goal=slot-struct.unpack_from('<i',lab,slot+4)[0]
        assert memory[ee+slot:ee+slot+128]==lab[slot:slot+128]
        with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',target) as g:
            for arg in requests:
                i,k=map(int,arg.split('.'))
                scene=load(i)
                pos=struct.unpack_from('<I',scene,scenes[i]['table']+k*4)[0]
                glyphs=read_record(scene,pos)
                assert glyphs and len(glyphs)<144
                buf=bytearray()
                for glyph,x,y,ctrl in glyphs:
                    packet=bytearray(80)
                    packet[16:48]=lab[slot+16:slot+48]
                    struct.pack_into('<IIII',packet,0,ctrl,glyph*180,0,0)
                    struct.pack_into('<ii',packet,48,x*16,y*8)
                    buf.extend(packet)
                payload=expand.pack(bytes(buf)+b'\xff'*4+bytes(12),slot-goal)
                assert slot+len(payload)<goal and goal+80*(len(glyphs)+1)<=len(lab)
                g.load_state(folder/'54.p2s')
                assert g.read_memory(ee+slot,64)==lab[slot:slot+64]
                # Only the next line is executed. Reload the state before every subsequent line.
                g.write_memory(ee+slot,payload)
                g.step(4,['circle'])
                g.step(18,[])
                g.step(4,['circle'])
                im=g.step(25,[])[0]
                im.save(folder/f'line-{arg}.png')
                print(arg,len(glyphs),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare(sys.argv[2])
    else:run(sys.argv[1],sys.argv[2:])

