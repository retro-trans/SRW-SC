"""Follow a live battle until a result or input is needed. No card is mounted."""
from pathlib import Path
from build import target
import os
target=Path(os.environ.get("SC_QA_ISO",target))
import sys,numpy as np
sys.path.insert(0,r'E:\Projects\PCSX2\pcsx2-gsrunner')
from headless import Session
out=Path('work/ui')/sys.argv[1]
out.mkdir()
state=Path('work/ui')/(sys.argv[2]+'.p2s')
def hud(im):
    a=np.array(im.convert('RGB'),dtype=int)
    def region(x,y,w,h):
        r,g,b=a[y:y+h,x:x+w].transpose(2,0,1)
        return ((b-r>50)&(b>90)).mean(),((g-r>22)&(g-b>8)).mean()
    if region(10,35,220,25)[0]>.38:return 'battle'
    if max(region(180,14,190,62)[1],region(115,390,254,50)[1])>.60:return 'event'
    if region(100,145,440,150)[1]>.70:return 'tutorial'
    return 'other'
with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',target) as g:
    g.load_state(state)
    plan=sys.argv[4:]
    seek='--scout' in plan
    if seek:
        from scout import route
        plan.remove('--scout')
    assist='--route-test' in plan
    if assist:
        import struct
        plan.remove('--route-test')
        floor=1
        if '--weaken' in plan:
            plan.remove('--weaken')
            floor=-1
        if '--zero' in plan:
            plan.remove('--zero')
            floor=0
    last='';repeats=0;quiet=0;prev=None
    clear=0
    def advance(sequence):
        for op in sequence:
            count,*keys=op.split(',')
            frame=g.step(int(count),keys)[0]
        return frame
    for i in range(int(sys.argv[3])):
        if assist and last=='battle' and not plan:
            changes=[]
            for j in range(24):
                addr=0x3141cc+0x14d0*j
                hp,maximum,en=struct.unpack('<iii',g.read_memory(addr,12))
                if not (0<hp<=maximum and 1000<=maximum<=999999 and 0<=en<=5000):continue
                dest=maximum if j<5 else (min(hp,maximum//10) if floor<0 else floor)
                if dest!=hp:
                    g.write_memory(addr,struct.pack('<i',dest))
                    changes.append((j,hp,dest))
            if changes:print('lab',i,changes,flush=True)
        if plan:
            count,*keys=plan.pop(0).split(',')
            im=g.step(int(count),keys)[0]
        elif last in ('event','tutorial'):
            g.step(5,['start'])
            im=g.step(200,[])[0]
        else:im=g.step(450,[])[0]
        im.save(out/f'{i}.png')
        kind=hud(im)
        # Return control when the camera and HUD have stopped moving.
        sample=np.array(im.convert('L').resize((80,56)),dtype=float)
        quiet=quiet+1 if not plan and kind=='battle' and prev is not None and np.abs(sample-prev).mean()<3 else 0
        prev=sample
        r,gc,b=np.array(im.convert('RGB'),dtype=int).transpose(2,0,1)
        engaged=any(((r>140)&(r-gc>30)&(gc-b>20))[5:40,a:a+22].sum()>22 for a in (222,315,404,494))
        clear=clear+1 if not plan and kind=='battle' and not engaged else 0
        if seek and clear>=9:
            radar=advance('5,circle 30 5,circle 30 5,circle 30'.split())
            radar.save(out/f'radar-{i}.png')
            plan=route(radar)
            print(i,'scout',plan,flush=True)
            if not plan:break
            quiet=clear=0
        if not seek and not assist and quiet>=3:
            print(i,'idle',flush=True)
            break
        print(i,kind,flush=True)
        repeats=repeats+1 if kind==last else 1
        last=kind
        if not plan and last!='battle' and repeats>=3:break
    g.save_state(out/'end.p2s')
    (out/'route.txt').write_text(' '.join(sys.argv))


