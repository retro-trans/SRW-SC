"""Compare final timed speech with stock table pointers in a disposable scene."""
from dialogue_preview import *
def test(name,stock):
    # The states used here are specifically from 0.1.27.
    test_iso=Path(sys.argv[3]) if len(sys.argv)>3 else Path('work/output/SC-en-0.1.27.iso')
    folder=Path('work/ui')/name
    folder.mkdir()
    a=json.load(open('docs/scenes.json'))[286]
    start=disc['/DATA/DATA05.DAT;1'][0]+a['base']
    def read(src):
        with src.open('rb') as f:
            f.seek(start)
            size=struct.unpack('<I',f.read(4))[0]
            f.seek(start)
            return f.read(size)
    clean=read(iso)
    new=read(test_iso)
    t=a['table']
    assert new[:4096]==clean[:4096]
    with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',test_iso) as g:
        g.load_state(Path('work/ui/ep27b/410.p2s'))
        base=7128064
        for j in range(15):
            im=g.step(60,[])[0]
            if g.read_memory(base+t,64)==new[t:t+64]:break
        assert g.read_memory(base+t,64)==new[t:t+64]
        if stock:
            # Restore the complete original table, including the stock speaker pointers.
            g.write_memory(base+t,clean[t:])
        elif sys.argv[2]=='short':
            p=struct.unpack_from('<I',new,t+20)[0]
            old=struct.unpack_from('<I',clean,t+20)[0]
            raw=encode(clean[old:old+80],"At this rate, war will never end.",5)
            payload=expand.pack(raw,struct.unpack_from('<i',new,p+4)[0])
            assert len(payload)<=struct.unpack_from('<I',new,t+24)[0]-p
            g.write_memory(base+p,payload)
        print(j)
        for i in range(63):
            im=g.step(45,[])[0]
            im.save(folder/f'{i}.png')
if __name__=='__main__':test(sys.argv[1],sys.argv[2]=='stock')
