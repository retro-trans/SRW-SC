"""Offline, read-only inspection of QA states from this PS2 build."""
import numpy as np,zipfile,struct,sys
def ram(s):
 z=zipfile.ZipFile('work/ui/'+s+'.p2s')
 i=z.getinfo('eeMemory.bin')
 if i.compress_type==93:
  import zstandard
  z.fp.seek(i.header_offset+26)
  n,m=struct.unpack('<HH',z.fp.read(4));z.fp.read(n+m)
  return zstandard.ZstdDecompressor().decompress(z.fp.read(i.compress_size),i.file_size)
 return z.read(i)

for name in sys.argv[1:]:
    data=ram(name)
    assert len(data)==32*1024*1024
    print(name,'remaining frames',struct.unpack_from('<I',data,0x30c000)[0])
    for j in range(24):
        hp,maximum,en=struct.unpack_from('<iii',data,0x3141cc+0x14d0*j)
        if 0<maximum<=999999 and 0<=hp<=maximum:
            print('slot',j,'HP',hp,'/',maximum,'EN',en)
