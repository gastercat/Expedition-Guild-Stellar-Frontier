"""Draws the 16x16 textures for the 星輝幣 coins.

Usage, from the repo root:
  python3 -I scripts/art/build_star_coin.py [preview dir]

Design: GPT concept sheet, variant 1 (a gold coin, navy face, one large
four-pointed star), picked by the Project Maintainer on 2026-12-10. GPT's
"16x16" preview is not a true pixel grid, so the coin is redrawn here with
GPT's palette instead of being sampled.

Denominations (decided 2026-12-10, only the base coin exists so far): the rim
colour and the number of small star dots mark the value, and match the item
rarity colour of the name.
  star_coin          gold rim,   1 dot, uncommon (yellow)  = 1
  (planned) x10      ice-platinum rim, 2 dots, rare (aqua)  = 10
  (planned) x100     astral violet rim, 3 dots, epic (purple) = 100
To add one, add a RIMS entry and a COINS entry; the dots are placed in DOTS
order."""
import os, sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None

OUTLINE = (0x4A, 0x2E, 0x12, 255)
FACE_EDGE = (0x0A, 0x1A, 0x33, 255)
FACE = (0x22, 0x40, 0x6C, 255)
STAR = (0xC4, 0xE8, 0xFF, 255)
WHITE = (0xFF, 0xFF, 0xFF, 255)

# rim: (lit top-left, middle, shaded bottom-right)
RIMS = {
    'gold': ((0xFF, 0xD6, 0x5C, 255), (0xE8, 0xAC, 0x38, 255), (0xB0, 0x74, 0x20, 255)),
}
# file name -> (rim, number of small dots)
COINS = {
    'star_coin': ('gold', 1),
}
# small sparkle positions, in the order dots are added
DOTS = [(10, 4), (4, 10), (10, 10)]

# O outline, L/M/D rim (lit, middle, shaded), e face edge, f face
SHAPE = [
    "....OOOOOOOO....",
    "..OOLLLLLLLMOO..",
    ".OLLLLMMMMMMMDO.",
    ".OLLMeeeeeeMMDO.",
    "OLLMeffffffeMDDO",
    "OLMeffffffffeMDO",
    "OLMeffffffffeMDO",
    "OLMeffffffffeDDO",
    "OLMeffffffffeDDO",
    "OMMeffffffffeDDO",
    "OMMeffffffffeDDO",
    "OMMMeffffffeDDDO",
    ".OMMDeeeeeeDDDO.",
    ".OMDDDDDDDDDDDO.",
    "..OODDDDDDDDOO..",
    "....OOOOOOOO....",
]


def draw(rim, dots):
    light, mid, dark = RIMS[rim]
    colours = {'O': OUTLINE, 'L': light, 'M': mid, 'D': dark, 'e': FACE_EDGE, 'f': FACE}
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(SHAPE):
        assert len(row) == 16, row
        for x, ch in enumerate(row):
            if ch in colours:
                px[x, y] = colours[ch]
    # large four-pointed star centred on pixel (7, 7), half a pixel up-left of
    # the coin centre (the light comes from the top left): a white core,
    # a diamond, and thin tips reaching three pixels out (four looks like a
    # crosshair)
    for y in range(16):
        for x in range(16):
            dist = abs(x - 7) + abs(y - 7)
            if dist <= 1:
                px[x, y] = WHITE
            elif dist <= 2 or (dist == 3 and (x == 7 or y == 7)):
                px[x, y] = STAR
    for x, y in DOTS[:dots]:
        px[x, y] = WHITE
    return img


for name, (rim, dots) in COINS.items():
    img = draw(rim, dots)
    out = os.path.join(OUT_DIR, f'{name}.png')
    img.save(out)
    if PREVIEW:
        img.resize((256, 256), Image.NEAREST).save(os.path.join(PREVIEW, f'{name}_preview.png'))
    print('wrote', out)
