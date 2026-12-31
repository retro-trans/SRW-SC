from labels import *
from PIL import ImageDraw
def quad_groups(v):
    def u(p):return struct.unpack_from('<I',v,p)[0]
    for p in range(16,len(v)-208,16):
        if u(p)!=0x2000000c or not 0<u(p-16)<100:continue
        group=[]
        for k in range(u(p-16)):
            q=p+k*208
            if u(q)!=0x2000000c:break
            a=u(q+48)&16383
            group.append((q,(a-0x1100)//128,*[struct.unpack_from('<i',v,q+i)[0]//16 for i in (80,84,176,180,96,100)]))
        if len(group)==u(p-16):yield group
if __name__=='__main__':
 d=json.load(open('docs/disc.json'))
 with iso.open('rb') as f:
    p,l=d['/DATA/DATA06.DAT;1'];f.seek(p);v=f.read(l)
    f.seek(d['/DATA/DATA00.DAT;1'][0]);data=f.read(3390*1024)
    pages=[page(data[i+96:i+96+32768]) for i in sheets(data)]
 groups=[]
 for row in quad_groups(v):
    if not any(n==5 and y>=198 or n==2 and y>=220 for q,n,x,y,r,b,l,t in row):continue
    if not 0x9500<row[0][0]<0x2e0000:continue
    groups.append(row)
 print(len(groups))
 for j in range(0,len(groups),120):
    im=Image.new('L',(1200,30*32))
    for i,row in enumerate(groups[j:j+120]):
        x0=i%4*300;y0=i//4*32
        ImageDraw.Draw(im).text((x0,y0),str(j+i)+' '+hex(row[0][0]),fill=255)
        for q,n,x,y,r,b,l,t in row:
            if n not in [2,5] or r<x or b<y or b-y>26:continue
            im.paste(Image.fromarray(pages[n][y:b,x:r]*17),(x0+95+l,y0+t))
    im.save(f'work/ui/composite{j}.png')
 Path('work/source/quad.json').write_text(json.dumps(groups))
