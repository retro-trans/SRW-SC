from pathlib import Path
import re,struct,json,hashlib,collections
import pycdlib
iso=next(Path('.').glob('*.iso'))
sha='bb89a0b141801649dffacb0d0936d2e06761644591187bd068224dd213b69789'
sig=bytes.fromhex('401a4121 06480720 06000000 00000000')
def scan():
    with iso.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha: raise ValueError('Wrong source')
    for folder in ('work/source','work/output','work/ui'):
        Path(folder).mkdir(parents=True,exist_ok=True)
    cd=pycdlib.PyCdlib()
    cd.open(str(iso))
    files={}
    blocks={}
    counts={}
    with iso.open('rb') as f:
        for parent,_,names in cd.walk(iso_path='/'):
            for name in names:
                path=parent.rstrip('/')+'/'+name
                r=cd.get_record(iso_path=path)
                start=r.extent_location()*2048
                files[path]=[start,r.data_length]
                if not path.startswith('/DATA/'):continue
                f.seek(start)
                b=f.read(r.data_length)
                hits=list(re.finditer(sig,b))
                counts[name]=len(hits)
                for h in hits:
                    p=h.start()-32
                    if b[p-48:p-32]==sig:continue
                    j=p
                    glyphs=[]
                    while b[j+32:j+48]==sig:
                        t,w=struct.unpack_from('<II',b,j)
                        glyphs.append([t,w//180,*struct.unpack_from('<ii',b,j+48)])
                        j+=80
                    blocks[f'{name[:6]}-{p:08x}']={'end':b[j:j+4].hex(),'glyphs':glyphs,'sha256':hashlib.sha256(b[p:j]).hexdigest()}
    cd.close()
    Path('docs/disc.json').write_text(json.dumps(files,indent=1))
    Path('work/source/blocks.json').write_text(json.dumps(blocks))
    for name,total in counts.items():
        rows=[v for k,v in blocks.items() if k.startswith(name[:6])]
        print(name,total,len(rows),collections.Counter(v['end'] for v in rows).most_common(4))
    Path('docs/inventory.json').write_text(json.dumps({'source':sha,'signature_hits':counts,'runs':len(blocks)},indent=2))
if __name__=='__main__':scan()
