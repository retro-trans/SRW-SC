"""Show additional title rows in isolated QA memory without writing saves."""
from dialogue_preview import *
import sys
out=Path('work/ui')/sys.argv[1]
out.mkdir()
count=int(sys.argv[2])
assert 4<=count<=5
with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',target) as g:
    g.load_state(Path('work/ui')/('postclear'+version.split('.')[-1])/'17.p2s')
    assert g.read_memory(0x2d25b0,8)==struct.pack('<II',1,3)
    g.write_memory(0x2d25b4,struct.pack('<I',count))
    for i in range(count-2):
        g.step(5,['down'])
        im=g.step(55,[])[0]
        im.save(out/f'{i+2}.png')
        g.save_state(out/f'{i+2}.p2s')
