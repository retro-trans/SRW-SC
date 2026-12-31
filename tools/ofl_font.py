"""Rasterize Source Sans 3 into the game's 20 x 18 low-nibble-first tiles."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
import string

FONTS = Path(__file__).resolve().parent / 'fonts' / 'source-sans-3'
CHARS = string.ascii_letters + string.digits + "/+()?.'!-,:%"


def replace_latin(tiles, ids):
    face = ImageFont.truetype(str(FONTS / 'SourceSans3-Semibold.ttf'), 144)
    for char in CHARS:
        tile = tiles[ids[char]]
        cols = np.nonzero(tile)[1]
        left, right = int(cols.min()), int(cols.max()) + 1
        canvas = Image.new('L', (192, 144))
        ImageDraw.Draw(canvas).text((12,112), char, font=face, fill=255, anchor='ls')
        a, top, b, bottom = canvas.getbbox()
        assert top > 0 and bottom < 144 and a and b < 192, char
        # Keep a common baseline and fit inside the original horizontal budget.
        width = min(right-left, round((b-a)*1.28/8))
        x = (left+right-width)//2
        ink = canvas.crop((a,0,b,144)).resize((width,18),Image.Resampling.LANCZOS)
        tile[:] = 0
        tile[:,x:x+width] = np.rint(np.asarray(ink)/51)
        assert tile.max() >= 4 and not tile[:,[0,19]].any(), char
    return (tiles[:,:,::2] | (tiles[:,:,1::2] << 4)).tobytes()
