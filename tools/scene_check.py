from build import *
for p in sorted(Path('work/translation/en').glob('sc[0-9]*.en.json')):
    for i,row in enumerate(json.loads(p.read_text())):
        guide=p.name=='sc135.en.json' and i==4
        lines=['']
        for w in row.split():
            cand=(lines[-1]+' '+w).strip()
            if layout(cand)[1]>(430 if guide else 352):lines.append(w)
            else:lines[-1]=cand
        if len(lines)>(12 if guide else 3):print(p.stem,i,lines)
