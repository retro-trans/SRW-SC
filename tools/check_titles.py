"""Check both fixed-size PS2 memory-card templates and survey residual kana strings."""
from build import *
import re
off,length=disc['/SLPS_252.96;1']
with target.open('rb') as f:
    f.seek(off)
    data=f.read(length)
def ascii_title(s):
    return ''.join(chr(ord(ch)-0xfee0) if 0xff01<=ord(ch)<=0xff5e else ' ' if ch=='\u3000' else ch for ch in s.decode('cp932'))
primary=ascii_title(data[0x4c2420:0x4c2420+46])
alternate=ascii_title(data[0x4c3ea0:0x4c3ea0+28])
assert primary=='SRW SC PS2Save Slot  00' and alternate=='SRW Scramble %s'
assert not data[0x4c3ea0+28]
hits=[]
for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]){3,}',data):
    try:s=m[0].decode('cp932')
    except UnicodeError:continue
    if re.search(r'[\u3041-\u3093\u30a1-\u30f4]{2,}',s):hits.append(m.start())
report=dict(version=version,primary=[primary[:10],primary[10:]],alternate=alternate,kana_candidates=hits)
print(report)
Path('docs/card-titles.json').write_text(json.dumps(report,indent=2))
