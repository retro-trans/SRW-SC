from pathlib import Path
import sys
sys.path.insert(0,r'E:\Projects\PCSX2\pcsx2-gsrunner')
from headless import Session
card=None
if '--route-card' in sys.argv:
    sys.argv.remove('--route-card')
    card=Path('work/emulator/route-card')
elif '--card' in sys.argv:
    sys.argv.remove('--card')
    card=Path('work/emulator/qa-card')
out=Path('work/ui')/sys.argv[1]
out.mkdir()
iso=Path(sys.argv[2]).resolve()
if sys.argv[2]=='bios':iso=None
elif iso.is_dir():iso=next(iso.glob('*.iso'))
print(iso)
(out/'route.txt').write_text(str(iso)+'\n'+' '.join(sys.argv[3:]))
with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',iso,storage=card) as g:
    for i,s in enumerate(sys.argv[3:]):
        if s=='dump':
            (out/f'{i}.ram').write_bytes(g.read_memory(0,0x2000000))
            g.save_state(out/f'{i}.p2s')
            continue
        n,*keys=s.split(',')
        im=g.step(int(n),keys)[0]
        if im: im.save(out/f'{i}.png')

