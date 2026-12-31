"""Consolidate the post-rebuild inventory without exporting source dialogue."""
import json
from pathlib import Path
from collections import Counter

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

verified=read('docs/verified.json')
inventory=read('docs/inventory.json')
actual=read('work/source/rebuilt.json')
retained=read('docs/retained.json')
scenes=read('docs/scenes.json')
assert verified['input']==inventory['source']
assert set(actual)=={r[0] for r in read('docs/inserted.json')}
assert not read('docs/pending.json') and not set(actual).intersection(retained)
assert len(actual)==verified['records'] and len(actual)+len(retained)==inventory['runs']
assert all(v['text'].strip() and v['glyphs'] for v in actual.values())
seen=set()
entries=[]
for i,a in enumerate(scenes):
    ids=a['dialogue']+a['speakers']
    assert len(ids)==len(set(ids)) and not seen.intersection(ids)
    seen.update(ids)
    assert set(ids)<=actual.keys()
    entries.append(dict(scene=i,archiveOffset=hex(a['base']),dialogue=len(a['dialogue']),
                        speakers=len(a['speakers']),groups=sorted({actual[k]['group'] for k in ids}),
                        dialogueIDs=a['dialogue'],speakerIDs=a['speakers']))
assert len(seen)==9923+3052
summary=dict(build=verified['build'],image=verified['output'],rebuilt=len(actual),retained=len(retained),
             dialogue=sum(row['dialogue'] for row in entries),
             speakers=sum(row['speakers'] for row in entries),
             otherRebuilt=len(actual)-len(seen),archives=Counter(k[:6] for k in actual),
             uniqueTextureSamples={f'DATA0{i}':{key:len(read(f'work/source/{key}{i}.json'))
                 for key in ['art','eight']} for i in [0,1,2,3,4,5,6,9]})
print(summary)
summary['scenes']=entries
Path('docs/record-coverage.json').write_text(json.dumps(summary,indent=1)+'\n',encoding='utf8')
