"""Draws the 16x16 textures for the six 星紋 (star engravings).

Usage, from the repo root:
  python3 -I scripts/art/build_engravings.py [preview dir]

Every engraving is the same night-blue octagon plate with a metal rim; the rim
tells the class (gold: Vanguard, violet: Gunner, ice blue: Arcanist) and the
glyph in the middle tells the effect, so they can be told apart in a shop.
First version, drawn without a concept sheet: the Project Maintainer may
replace it.
"""
import os
import sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None


def rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


OUTLINE = rgb('#0B0F22')
PLATE = rgb('#1C2550')
PLATE_LIT = rgb('#2B3874')
RIMS = {
    'vanguard': (rgb('#FFE08A'), rgb('#B8772A')),
    'gunner': (rgb('#C9A6FF'), rgb('#6A3FC0')),
    'arcanist': (rgb('#D6F6FF'), rgb('#3F95C8')),
}

# 7x7 glyphs: A = main colour, B = shade, W = white highlight.
GLYPHS = {
    'engraving_bloodburn': ('vanguard', '#FF5A4A', '#A81E2C', [   # a burning drop of blood
        '...A...', '..AA...', '..AAA..', '.AAWAA.', '.AWWAB.', '.BAABB.', '..BBB..']),
    'engraving_gravity': ('vanguard', '#B983FF', '#5E35B0', [     # a vortex around a core
        '.AAAA..', 'A....A.', 'A.BB..A', 'A.BWB.A', 'A..BB.B', '.B....B', '..BBBB.']),
    'engraving_hunter': ('gunner', '#FFD84A', '#B8801A', [        # crosshair
        '...A...', '.AA.AA.', '.A...A.', 'A..W..A', '.B...B.', '.BB.BB.', '...B...']),
    'engraving_frostfield': ('gunner', '#8FE8FF', '#3D9AD8', [    # snowflake
        '...A...', '.A.A.A.', '..AAA..', 'AAAWAAA', '..BBB..', '.B.B.B.', '...B...']),
    'engraving_echo': ('arcanist', '#FFF0A0', '#4FC878', [        # healing cross in a ring
        '..BBB..', '.B.A.B.', 'B..A..B', 'BAAWAAB', 'B..A..B', '.B.A.B.', '..BBB..']),
    'engraving_triad': ('arcanist', '#FF8A5A', '#5FD3FF', [       # three stars, one per spell
        '...A...', '..AWA..', '...A...', '.......', '.B...B.', 'BWB.BWB', '.B...B.']),
}


def draw(cls, main, shade, glyph):
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = img.load()
    lit, dark = RIMS[cls]
    for y in range(16):
        for x in range(16):
            # twice the distance from the centre (7.5, 7.5), clipped corners
            dx, dy = abs(2 * x - 15), abs(2 * y - 15)
            d = dx + dy
            if d > 20 or max(dx, dy) > 15:
                continue
            if d == 20 or max(dx, dy) == 15:
                px[x, y] = OUTLINE
            elif d == 18 or max(dx, dy) == 13:
                px[x, y] = lit if x + y < 15 else dark
            else:
                px[x, y] = PLATE_LIT if x + y < 11 else PLATE
    colours = {'A': rgb(main), 'B': rgb(shade), 'W': (255, 255, 255, 255)}
    for gy, row in enumerate(glyph):
        for gx, ch in enumerate(row):
            if ch != '.':
                px[4 + gx, 4 + gy] = colours[ch]
    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sheet = Image.new('RGBA', (len(GLYPHS) * 200, 200), (139, 139, 139, 255))
    for i, (name, (cls, a, b, glyph)) in enumerate(GLYPHS.items()):
        img = draw(cls, a, b, glyph)
        img.save(os.path.join(OUT_DIR, f'{name}.png'))
        sheet.alpha_composite(img.resize((160, 160), Image.NEAREST), (i * 200 + 20, 20))
    if PREVIEW:
        os.makedirs(PREVIEW, exist_ok=True)
        sheet.save(os.path.join(PREVIEW, 'engravings_preview.png'))


if __name__ == '__main__':
    main()
