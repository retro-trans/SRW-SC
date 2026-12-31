"""Try the observed Hard flag in a disposable ending. No memory card."""
from dialogue_preview import *
def preview(name,src):
    out=Path("work/ui")/name
    out.mkdir()
    with Session(Path.home()/'Documents/PCSX2/bios/scph39001.bin',target) as g:
        g.load_state(Path("work/ui")/(src+".p2s"))
        assert g.read_memory(0x30c214,4)==bytes(4)
        g.write_memory(0x30c214,struct.pack("<I",1))
        for i,op in enumerate(sys.argv[3:]):
            if op=='dump':
                g.save_state(out/f'{i}.p2s')
                continue
            n,*keys=op.split(',')
            g.step(int(n),keys)[0].save(out/f'{i}.png')
if __name__=='__main__':preview(*sys.argv[1:3])
