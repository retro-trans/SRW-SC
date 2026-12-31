"""Check the disc atlas against boot RAM and compare simulated text with PCSX2."""
from build import disc, ids, packed_font, target, u, version, font
from ofl_font import CHARS, FONTS
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path
import cv2
import json
import numpy as np
import sys


def check(folder):
    with target.open('rb') as stream:
        stream.seek(disc['/DATA/DATA00.DAT;1'][0]+0xa800)
        data = stream.read(1920*180)
    assert data == packed_font
    memory = (folder/'54.ram').read_bytes()
    # The last 30 slots can be reused by the text engine.
    assert memory[0x5d8a40:0x5d8a40+1890*180] == data[:1890*180]
    raw = np.frombuffer(data, 'u1')
    changed = set(np.nonzero((raw != u).reshape(-1,180).any(axis=1))[0])
    assert changed == {ids[c] for c in CHARS}
    tiles = np.empty((1920,18,20),np.uint8)
    tiles[:,:,::2] = raw.reshape(-1,18,10) & 15
    tiles[:,:,1::2] = raw.reshape(-1,18,10) >> 4
    assert np.array_equal(tiles,font)
    rows = json.loads(Path('work/source/rebuilt.json').read_text())
    scenes = json.loads(Path('docs/scenes.json').read_text())
    sheet = Image.new('RGB',(780,252),'#0b171e')
    draw = ImageDraw.Draw(sheet)
    face = ImageFont.truetype(str(FONTS/'SourceSans3-Semibold.ttf'),19)
    for x,label in [(15,'Simulated from disc'),(402,'PCSX2 capture')]:
        draw.text((x,7),label,font=face,fill='#ace9d5')
    for j,(i,k,path,left,top) in enumerate([
        (1,0,'53.png',92,378),
        (2,15,'upper/capture-0.png',163,10),
        (25,68,'lower/capture-0.png',92,378),
    ]):
        canvas = np.zeros((54,400),np.uint8)
        for g,x,y,_ in rows[scenes[i]['dialogue'][k]]['glyphs']:
            cell = canvas[y:y+18,x+20:x+40]
            np.maximum(cell,tiles[g],out=cell)
        mask = cv2.resize(canvas[:,20:375]*51,(355,58))
        frame = Image.open(folder/path).convert('RGB')
        area = np.asarray(frame)[top:top+72,left:left+374,0]
        _,score,_,(dx,dy) = cv2.minMaxLoc(cv2.matchTemplate(area,mask,cv2.TM_CCOEFF_NORMED))
        print(path,round(score,4))
        assert score > .8
        x,y = left+dx,top+dy
        panel = Image.new('RGB',(367,66),'#002d1d')
        panel.paste('#ecfff5',(6,4,361,62),Image.fromarray(mask))
        sheet.paste(panel,(13,38+j*71))
        sheet.paste(frame.crop((x-6,y-4,x+361,y+62)),(400,38+j*71))
    sheet.save(folder/'comparison.png')
    print(version,len(changed),'changed tiles, boot RAM verified')


if __name__ == '__main__':
    check(Path('work/ui')/sys.argv[1])
