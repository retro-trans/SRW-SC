from pathlib import Path
import sys
sys.path.insert(0,r'E:\Projects\PCSX2\pcsx2-gsrunner')
from headless import Session
from build import target
import os
target=Path(os.environ.get("SC_QA_ISO",target))
card=None
if '--route-card' in sys.argv:
    sys.argv.remove('--route-card')
    card=Path('work/emulator/route-card')
elif '--card' in sys.argv:
    sys.argv.remove('--card')
    card=Path('work/emulator/qa-card')
bios='--bios' in sys.argv
if bios:sys.argv.remove('--bios')
out=Path('work/ui')/sys.argv[1]
out.mkdir()
(out/'route.txt').write_text(sys.argv[2]+'\n'+' '.join(sys.argv[3:]))
with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',None if bios else target,storage=card) as g:
    g.load_state(Path('work/ui')/sys.argv[2])
    for i,s in enumerate(sys.argv[3:]):
        if s=='dump':
            g.save_state(out/f'{i}.p2s')
            continue
        n,*keys=s.split(',')
        left=(127,127)
        if keys and keys[0]=='analog':
            left=tuple(map(int,keys[1:3]))
            keys=keys[3:]
        g.step(int(n),keys,left=left)[0].save(out/f'{i}.png')

