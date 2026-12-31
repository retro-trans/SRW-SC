"""Build reviewed event tables from pipe-delimited first occurrences, one line per table."""
import json,sys
from pathlib import Path
def load(p):return json.loads(Path(p).read_text('utf8'))
s=load('docs/scenes.json')
b=load('work/source/blocks.json')
src=load('work/source/decoded.json')
gl=load('work/glossary/speakers.json')
root=Path('work/translation/en')
manifest=root/'scenes.en.json'
m={x['scene']:x for x in load(manifest)}
def sig(k):return tuple(z[1] for z in b[k]['glyphs'])
def names(i):return [gl['.'.join(map(str,sig(k)))][1] for k in s[i]['speakers']]
a,c=map(int,sys.argv[1:3])
write='save' in sys.argv
rows=load('work/source/eventbatch.json') if write else []
d={}
out={}
for i in range(85,a):
 if i not in m:continue
 for k,r in zip(s[i]['dialogue'],load(root/(m[i]['group']+'.en.json'))):d.setdefault(sig(k),r)
for i in range(a,c):
 lines=s[i]['dialogue']
 new={sig(k):src[k]['draft'].replace('\n','') for k in lines if sig(k) not in d}
 if write:
    data=rows[i-a].split('|') if rows[i-a]!='-' else []
    assert len(data)==len(new),(i,len(data),len(new))
    d.update(zip(new,data))
    group=f'sc{i:03}'
    m[i]=dict(scene=i,group=group,speakers=names(i))
    out[root/(group+'.en.json')]=[d[sig(k)] for k in lines]
 else:
    print(i,len(new),' '.join(names(i)))
    print('|'.join(new.values()) or '-')
    d.update(new)
if write:
 assert len(rows)==c-a
 out[manifest]=[m[i] for i in sorted(m)]
 for path,content in out.items():path.write_text(json.dumps(content,indent=1),'utf8')
