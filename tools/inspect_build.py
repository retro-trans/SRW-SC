"""Read the patched ISO directly, validate pointers and rebuild all displayed glyphs."""
from build import *
from collections import Counter
from itertools import groupby
def read_record(data,p,columns=None):
    assert p%16==0 and 0<=p<len(data)
    first,relative=struct.unpack_from('<ii',data,p)
    compact=first<-1
    dest=p-relative if compact else p
    if compact:
        if relative>0:
            assert relative%16==0 and 0x62bbe0<=relative<relative+(-first)*80<=0x62ea40
        else:
            assert p<dest<len(data) and dest%16==0
            assert dest+(-first)*80<=len(data)
        assert data[p+32:p+48]==sig
        p+=64
    entries=[]
    while True:
        t,g=struct.unpack_from('<iI',data,p)
        if t==-1:break
        assert t in (0,16) and g%180==0 and g//180<1891
        x,y=struct.unpack_from('<ii',data,p+(8 if compact else 48))
        if not compact:
            assert data[p+32:p+48]==sig
            if columns is None:
                assert struct.unpack_from('<ii',data,p+64)==(x+288,y+144)
            else:
                x2,y2=struct.unpack_from('<ii',data,p+64)
                left,right=columns[len(entries)]
                assert y2==y+144 and left-288<=x<x2<=right+288 and 80<=x2-x<=288
                a,b=metric(g//180)
                assert left-1<=x+a*(x2-x)/18 and x+b*(x2-x)/18<=right+1
        assert y%144==0 and (columns is not None or x%8==0)
        entries.append((g//180,x//16,y//8,t))
        p+=16 if compact else 80
    if compact:assert len(entries)==-first-1
    return entries
def verify_records():
    scenes=json.loads(Path('docs/scenes.json').read_text())
    originals=json.loads(Path('work/source/blocks.json').read_text())
    inserted=json.loads(Path('docs/inserted.json').read_text())
    directory=Path('work/translation/en')
    batches=json.loads((directory/'scenes.en.json').read_text())
    actual={}
    tables=json.loads(Path('docs/tables.json').read_text())
    terms=json.loads((directory/'tables.en.json').read_text())
    index={key:(scenes[int(n)],info) for n,info in json.loads(Path('docs/name_pass.json').read_text()).items() if isinstance(info,dict) for key in scenes[int(n)]['speakers']}
    checked=set()
    with target.open('rb') as f:
        for key,i,fp,loc in inserted:
            archive=key[:6]
            source=int(key[7:],16)
            assert originals[key]['sha256']==fp
            if key in tables:
                start,table,group=tables[key]
                line=terms[group][i]
            elif archive=='DATA02':
                start,table,group=next(x for x in [(0x160000,0x16de00,'options'),(0xe6000,0x105bc0,'card'),(0xbf800,0xce410,'card')] if source>=x[0])
                table-=start
                loc-=start
                line=json.loads((directory/(group+'.en.json')).read_text())[str(i)]
            elif archive=='DATA03':
                start=0x61000
                table,group=next(x for x in [(0xfeff0,'confirm'),(0xfa730,'prompts'),(0xe1520,'deploy')] if source>=x[0])
                table-=start
                loc-=start
                line=json.loads((directory/(group+'.en.json')).read_text())[str(i)]
            elif key in index:
                scene,info=index[key]
                start=scene['base']
                group='speakers'
                table=info['table']
                line=info['labels'][i]
            else:
                batch=next(b for b in batches if any(key in scenes[b['scene']][k] for k in ['dialogue','speakers']))
                scene=scenes[batch['scene']]
                start=scene['base']
                group=batch['group']
                if key in scene['speakers']:
                    line=batch['speakers'][i]
                    table=scene['names']
                else:
                    line=json.loads((directory/(group+'.en.json')).read_text())[i]
                    table=scene['table']
            f.seek(disc['/DATA/'+archive+'.DAT;1'][0]+start)
            data=f.read(int.from_bytes(f.read(4),'little')-4)
            data=struct.pack('<I',len(data)+4)+data
            if key in index and start not in checked:
                assert data[:scene['table']].count(bytes.fromhex('2802a800')+struct.pack('<I',table))==2
                for j,src in enumerate(scene['dialogue']):
                    offset=struct.unpack_from('<I',data,scene['table']+4*j)[0]
                    packet=read_record(data,offset)
                    expected=[(g,x//16,y//8,t) for t,g,x,y in originals[src]['glyphs']]
                    assert packet==expected,src
                checked.add(start)
            if archive=='DATA05' and key not in tables and key not in index and batch['scene']>=5 and key in scene['speakers']:
                table=len(data)-16*(1+len(scene['speakers'])//4)
                assert data[:scene['table']].count(bytes.fromhex('2802a800')+struct.pack('<I',table))==2
            assert struct.unpack_from('<I',data,table+i*4)[0]==loc
            columns=None
            if group=='stats' and i in (0,1):
                ranges=([(0,16),(41,57),(82,98),(123,139),(164,180),(205,229),(255,271)] if i==0
                        else [(0,37),(90,127),(180,217)])
                columns=[(a*16,b*16) for word,(a,b) in zip(line.split(),ranges,strict=True) for c in word]
            limit={'moves':208,'ally':166,'enemy':166,'attack':213,'pilot':288}.get(group)
            if group=='viewer':limit=178 if i<77 else 170 if 85<=i<89 or i>=127 else None
            if limit and layout(line)[1]+2>limit:
                columns=[(0,limit*16)]*len(layout(line)[0])
            glyphs=read_record(data,loc,columns)
            assert [g for g,x,y,t in glyphs]==[g for g,x in layout(line.replace('\n',' '))[0]],key
            for token in (257,258,259,260,261,262,263,264,280,281,282,283,284,285,286,287,269,270,271,272,273,274,278,279,1569,1570,1571,1572):
                assert sum(e[1]==token for e in originals[key]['glyphs'])==sum(g==token for g,x,y,t in glyphs),(key,token,line)
            for y,grp in groupby(glyphs,key=lambda v:v[2]):
                row=list(grp)
                assert row[0][3]==(16 if y else 0) and all(t==0 for g,x,y,t in row[1:])
            actual[key]=dict(group=group,index=i,text=line,glyphs=glyphs)
    print(Counter(x['group'] for x in actual.values()))
    Path('work/source/rebuilt.json').write_text(json.dumps(actual,indent=1))
    todo=sorted(set(originals)-set(actual))
    retained={}
    with iso.open('rb') as clean,target.open('rb') as rebuilt:
        for k in todo:
            a=k[:6]
            assert a in ('DATA03','DATA06'),k
            pos=disc['/DATA/'+a+'.DAT;1'][0]+int(k[7:],16)
            size=80*len(originals[k]['glyphs'])+16
            clean.seek(pos)
            rebuilt.seek(pos)
            raw=clean.read(size)
            assert len(raw)==size and raw==rebuilt.read(size),k
            retained[k]='deployment symbols and grades' if a=='DATA03' else 'audio identifiers and numeric labels'
    assert len(retained)==395 and len(actual)==len(inserted)==15664
    Path('docs/retained.json').write_text(json.dumps(retained,indent=1))
    todo=sorted(set(todo)-set(retained))
    Path('docs/pending.json').write_text(json.dumps(todo,indent=1))
    return actual
def simulate(rows):
    # Native screenshots supply the measured background, box and icon positions.
    im=Image.open('work/ui/check010/16.png').convert('RGB')
    blank=im.copy()
    for left,top,right,bottom in [(165,74,470,95)]+[(116,y,306,y+23) for y in (142,176,210,244,278)]:
        blank.paste(im.crop((right,top,right+1,bottom)).resize((right-left,bottom-top)),(left,top))
    # Replace button labels too, so the preview uses no prior-build letters.
    positions={0:[(167,74)],14:[(365,315)],15:[(401,349)]}
    for i in range(1,6):
        y=143+(i-1)*34
        positions[i]=[(117,y)]
        for index,x in [(10,375),(11,487)]:
            if i==5:index,x=index+2,x-18
            positions.setdefault(index,[]).append((x-18,y))
            lo,hi=(x-22,x+58) if i==5 else (x-26,x+26)
            blank.paste(im.crop((hi,y,hi+1,y+21)).resize((hi-lo,21)),(lo,y))
    for y in (315,349):
        blank.paste(im.crop((489,y,490,y+21)).resize((132,21)),(358,y))
    for v in rows.values():
        if v['group']!='options':continue
        i=v['index']
        color=(235,245,255) if i in (0,1,10,12,14,15) else (70,145,193)
        for left,top in positions[i]:
            for g,x,y,t in v['glyphs']:
                mask=Image.fromarray(font[g]*51)
                blank.paste(color,(left+x,top+y),mask)
    blank.save('work/ui/options-sim.png')
if __name__=='__main__':
    actual=verify_records()
    if Path("work/ui/check010/16.png").is_file():
        simulate(actual)
    import sys
    if len(sys.argv)>1:
        for k,v in actual.items():
            if sys.argv[1] in k or sys.argv[1].lower() in v['text'].lower():print(k,v['text'])


