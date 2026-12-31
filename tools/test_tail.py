"""PC only. Test both spill paths on a disposable copy of the Mission 1 briefing state."""
import sys,json,struct
from pathlib import Path
sys.path.insert(0,r'E:\Projects\PCSX2\pcsx2-gsrunner')
from headless import Session
state=Path('work/ui')/sys.argv[1]
out=Path('work/ui')/sys.argv[2]
out.mkdir()
iso=Path((state.parent/'route.txt').read_text().splitlines()[0])
sc=json.loads(Path('docs/scenes.json').read_text())
with iso.open('rb') as f:
    def read(n):
        f.seek(2310459392+sc[n]['base'])
        return f.read(0x40000)
    src=read(11)
    active=read(84)
with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',iso) as g:
    g.load_state(state)
    ram=g.read_memory(0,0x2000000)
    base=ram.index(active[:100])
    # Use only the space for upcoming records of the current scene for test input.
    # Instead of modifying dialogue flags or addresses in the executable, select
    # the real scene 11 records via the two next entries in scene 84.
    for idx in [1,2]:
        slot=sc[84]['table']+idx*4
        addr=struct.unpack_from('<I',active,slot)[0]
        srcptr=struct.unpack_from('<I',src,sc[11]['table']+4*idx)[0]
        count,dest=struct.unpack_from('<ii',src,srcptr)
        record=src[srcptr:srcptr+64-16*count]
        if idx==2:addr+=96
        assert addr+len(record)<=struct.unpack_from('<I',active,sc[84]['table']+12)[0]
        assert 0x62bbe0<=dest and dest-count*80<=0x62ea40
        assert ram[base+addr:base+addr+len(record)]==active[addr:addr+len(record)]
        g.write_memory(base+addr,record)
        g.write_memory(base+slot,struct.pack('<I',addr))
    for i in range(6):
        g.step(5,['circle'])
        g.step(100)[0].save(out/f'{i}.png')
        for idx in [1,2]:
            srcptr=struct.unpack_from('<I',src,sc[11]['table']+4*idx)[0]
            count,dest=struct.unpack_from('<ii',src,srcptr)
            if g.read_memory(dest,8)==src[srcptr+64:srcptr+72]:
                print(i,idx,hex(dest))
    g.load_state(state)
