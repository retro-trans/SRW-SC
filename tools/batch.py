"""Import numbered scene drafts without copying source script into versioned files."""
import json,sys
from pathlib import Path
root=Path('work/translation/en')
spec=json.loads(Path('docs/scenes.json').read_text())
file=root/'scenes.en.json'
batches={b['scene']:b for b in json.loads(file.read_text())}
for n,part in enumerate(Path('work/source/batch.txt').read_text('utf8').strip().split('\n\n'),int(sys.argv[1])):
    names,*rows=part.splitlines()
    names=names.split('|')
    assert len(names)==len(spec[n]['speakers']),(n,names)
    assert len(rows)==len(spec[n]['dialogue']),(n,len(rows),len(spec[n]['dialogue']))
    group=f'sc{n:03}'
    assert n not in batches or batches[n]['group']==group
    batches[n]=dict(scene=n,group=group,speakers=names)
    (root/(group+'.en.json')).write_text(json.dumps(rows,indent=1))
file.write_text(json.dumps([batches[i] for i in sorted(batches)],indent=1))
