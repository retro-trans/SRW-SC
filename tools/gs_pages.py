import sys,zipfile,zstandard
sys.path.insert(0,'tools')
from texture import *
def gs(path):
 z=zipfile.ZipFile('work/ui/'+path+'.p2s')
 e=z.getinfo('GS.bin');f=z.fp;f.seek(e.header_offset+26);a,b=struct.unpack('<HH',f.read(4));f.read(a+b)
 return zstandard.ZstdDecompressor().decompress(f.read(e.compress_size),max_output_size=e.file_size)
def get32(v):
 y,x=np.indices((64,128))
 b=(x//8%2)+(x//16%2)*4+(x//32%2)*16+(y//8%2)*2+(y//16%2)*8
 idx=(x//64+y//32*2)*2048+b*64+(y%8//2)*16+x%8//2*4+y%2*2+x%2
 return np.frombuffer(v,np.uint32)[idx].tobytes()
def dump(name):
 v=gs(name)[0x1a9:0x4001a9]
 canvas=Image.new('L',(1024,1536))
 for n in range(96):
    buf=get32(v[(32+n)*32768:(33+n)*32768])
    a=page(buf)
    canvas.paste(Image.fromarray(a*17).resize((128,128)),(n%8*128,n//8*128))
 canvas.save('work/ui/'+name+'gs.png')
if __name__=='__main__':
 for path in sys.argv[1:]:dump(path)
