from pathlib import Path
import re,json
def normalize(t):
    t=re.sub(r'\bEva(s?)\b',r'EVA\1',t)
    t=t.replace("the Sheath","Sheath").replace("The Sheath","Sheath")
    return re.sub(r'(?:Special )?Lieutenant Zechs','Colonel Zechs',t)
for p in Path('work/translation/en').glob('sc[0-9]*.en.json'):
    original=json.loads(p.read_text())
    updated=list(map(normalize,original))
    if updated!=original:p.write_text(json.dumps(updated,indent=1))
