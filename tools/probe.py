from pathlib import Path
import sys
sys.path.insert(0,r'E:\Projects\PCSX2\pcsx2-gsrunner')
from headless import Session
with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',next(Path('.').glob('*.iso'))) as g:
    g.step(180)
    p=0x645b40+int(sys.argv[1],16)
    g.set_watchpoint(p,8,'read')
    try:
        stop=g.run_until_breakpoint(max_frames=550)
        print(stop)
        if stop['reason']=='watchpoint':
            print(g.disassemble(g.get_registers()['pc']-32,20))
    finally:g.clear_breakpoints()

