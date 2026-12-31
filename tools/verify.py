"""Validate all modifications against the clean image and round-trip xdelta."""
from build import *
import subprocess,sys,tempfile
def verify():
    changes=sorted(patch())
    src=hashlib.sha256()
    out=hashlib.sha256()
    with iso.open('rb') as a,target.open('rb') as b:
        for off,old,new in changes+[(iso.stat().st_size,b'',b'')]:
            assert len(old)==len(new) and a.tell()<=off
            while a.tell()<off:
                chunk=a.read(min(8<<20,off-a.tell()))
                assert chunk and chunk==b.read(len(chunk))
                src.update(chunk)
                out.update(chunk)
            assert a.read(len(old))==old and b.read(len(new))==new
            src.update(old)
            out.update(new)
        assert not b.read(1)
    assert src.hexdigest()==sha
    records=json.loads(Path('docs/inserted.json').read_text())
    assert len(set(x[0] for x in records))==len(records)
    manifest={'build':version,'input':sha,'output':out.hexdigest(),'records':len(records)}
    if len(sys.argv)>1:
        exe=sys.argv[1]
        delta=target.with_suffix('.xdelta')
        subprocess.run([exe,'-f','-e','-D','-A','-S','none','-s',iso,target,delta],check=True)
        with tempfile.TemporaryDirectory(dir='work/source') as tmp:
            test=Path(tmp)/'clean-test.iso'
            subprocess.run([exe,'-d','-s',iso,delta,test],check=True)
            with test.open('rb') as f:
                assert hashlib.file_digest(f,'sha256').digest()==out.digest()
        manifest['delta']=hashlib.sha256(delta.read_bytes()).hexdigest()
        manifest['bytes']=delta.stat().st_size
    print(manifest)
    Path('docs/verified.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':verify()
