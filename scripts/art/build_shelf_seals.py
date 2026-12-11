"""Draws the 16x16 textures for the 公會書架印記 (guild shelf seals).

Usage, from the repo root:
  python3 -I scripts/art/build_shelf_seals.py [preview dir]

Design: GPT concept sheet from the Project Maintainer, 2026-12-11. Every seal
has the same silhouette (a round wax seal with a white four-pointed star, the
same star as 星輝幣, and two ribbons below) and only the palette and the small
marks around the star change. GPT's sheet is not a true pixel grid, so the
seals are redrawn here with colours picked from it.

  shelf_seal_tidefire     熔潮印記  red / blue split wax, flame + wave marks  (Ch3)
  shelf_seal_blazecrystal 熾晶印記  orange wax, cyan crystal in the star      (Ch4)
  shelf_seal_abyss        深淵印記  navy wax, sculk-cyan echo arcs            (Ch5)
  shelf_seal_end          終界印記  violet wax, end-stone gold streak, eye    (postgame)
"""
import math, os, sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None

CX, CY = 7, 6          # centre of the seal (and the star)
R_OUT = 6.4            # outer edge of the wax
R_RIM = 5.2            # lit rim ring is between R_RIM and the edge
R_FIELD = 3.7          # dark inner field
STAR = (0xC8, 0xE6, 0xFF, 255)
WHITE = (0xFF, 0xFF, 0xFF, 255)


def rgb(h, a=255):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


# Each palette: outline, rim lit, rim shaded, wax body, field,
# left ribbon, right ribbon, ribbon shade, and the marks (dx, dy, colour)
# drawn around the star. dx/dy are relative to the centre.
SEALS = {
    'shelf_seal_tidefire': {
        # wax is split: x < CX is the red half, x >= CX the blue half
        'split': {'rim_lit': rgb('#FE645F'), 'rim_dark': rgb('#8A0E1E'), 'wax': rgb('#B81628')},
        'outline': rgb('#2A0A10'), 'rim_lit': rgb('#5AA8FF'), 'rim_dark': rgb('#012A6E'),
        'wax': rgb('#0A4AB0'), 'field': rgb('#0F2247'),
        'rib_l': rgb('#E96337'), 'rib_r': rgb('#8CDDFD'), 'rib_shade': rgb('#7A2A18'), 'rib_shade_r': rgb('#2A6AAA'),
        'marks': [(-2, -2, rgb('#F98610')), (-2, 2, rgb('#FFC040')), (2, -2, rgb('#8CDDFD')), (2, 2, rgb('#5AA8FF'))],
        'core': WHITE,
    },
    'shelf_seal_blazecrystal': {
        'outline': rgb('#3A1A04'), 'rim_lit': rgb('#FFD060'), 'rim_dark': rgb('#B05004'),
        'wax': rgb('#FD9610'), 'field': rgb('#D46106'),
        'rib_l': rgb('#63C3EC'), 'rib_r': rgb('#63C3EC'), 'rib_shade': rgb('#1E6A9A'), 'rib_shade_r': rgb('#1E6A9A'),
        'marks': [(-2, -2, rgb('#9CF0FF')), (2, -2, rgb('#9CF0FF')), (-2, 2, rgb('#9CF0FF')), (2, 2, rgb('#9CF0FF'))],
        'core': rgb('#30D8F5'),
    },
    'shelf_seal_abyss': {
        'outline': rgb('#05080F'), 'rim_lit': rgb('#4A5AB0'), 'rim_dark': rgb('#141A3A'),
        'wax': rgb('#22285A'), 'field': rgb('#0A1428'),
        'rib_l': rgb('#AB5EF3'), 'rib_r': rgb('#AB5EF3'), 'rib_shade': rgb('#5A2A9A'), 'rib_shade_r': rgb('#5A2A9A'),
        # echo arcs: the four diagonal spots plus the field edge between the star arms
        'marks': [(-2, -2, rgb('#3CD8D0')), (2, -2, rgb('#3CD8D0')), (-2, 2, rgb('#3CD8D0')), (2, 2, rgb('#3CD8D0')),
                  (-3, -1, rgb('#1E8A90')), (3, -1, rgb('#1E8A90')), (-3, 1, rgb('#1E8A90')), (3, 1, rgb('#1E8A90')),
                  (-1, -3, rgb('#1E8A90')), (1, -3, rgb('#1E8A90')), (-1, 3, rgb('#1E8A90')), (1, 3, rgb('#1E8A90'))],
        'core': WHITE,
    },
    'shelf_seal_end': {
        'outline': rgb('#1C0822'), 'rim_lit': rgb('#C88AF0'), 'rim_dark': rgb('#4A1A7A'),
        'wax': rgb('#8E44C8'), 'field': rgb('#462572'),
        'rib_l': rgb('#38275C'), 'rib_r': rgb('#38275C'), 'rib_shade': rgb('#E8D08A'), 'rib_shade_r': rgb('#E8D08A'),
        'marks': [(-2, -2, rgb('#E8D08A')), (-2, 2, rgb('#E8D08A')), (2, -2, rgb('#E8D08A')), (3, 1, rgb('#7CE8B0'))],
        'core': WHITE,
        'streak': rgb('#E8D08A'),   # end-stone gold on the upper-right rim
    },
}

# Ribbons hang from under the seal. L/R are the ribbon colour, S its shaded edge.
RIBBONS = [
    "....LL....RR....",
    "...LLS....SRR...",
    "..LLS......SRR..",
    "..L.S......S.R..",
]
RIBBON_TOP = 12


def inside(x, y):
    return math.hypot(x - CX, y - CY) <= R_OUT


def draw(p):
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = img.load()
    # ribbons first, the seal is drawn over their tops
    for row, line in enumerate(RIBBONS):
        y = RIBBON_TOP + row
        for x, ch in enumerate(line):
            if ch == 'L':
                px[x, y] = p['rib_l']
            elif ch == 'R':
                px[x, y] = p['rib_r']
            elif ch == 'S':
                px[x, y] = p['rib_shade'] if x < CX else p['rib_shade_r']
    for y in range(16):
        for x in range(16):
            if not inside(x, y):
                continue
            d = math.hypot(x - CX, y - CY)
            half = p.get('split') if (p.get('split') and x < CX) else p
            if d > R_RIM:
                lit = (x - CX) + (y - CY) < 0      # light from the top-left
                px[x, y] = half['rim_lit'] if lit else half['rim_dark']
            elif d > R_FIELD:
                px[x, y] = half['wax']
            else:
                px[x, y] = p['field']
    if 'streak' in p:
        for x, y in [(10, 1), (11, 2), (12, 3)]:
            px[x, y] = p['streak']
    # outline: transparent pixels next to the seal or a ribbon
    filled = {(x, y) for y in range(16) for x in range(16) if px[x, y][3]}
    for y in range(16):
        for x in range(16):
            if (x, y) in filled:
                continue
            if any((x + dx, y + dy) in filled for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = p['outline']
    # marks, then the star on top
    for dx, dy, c in p['marks']:
        px[CX + dx, CY + dy] = c
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = math.hypot(dx, dy)
            on_axis = dx == 0 or dy == 0
            # same rule as the 星輝幣 star: 3x3 white core, body to distance 2,
            # and 3-pixel tips on the axes, so it reads as a star, not a cross
            if d <= 2 or (on_axis and d <= 3):
                px[CX + dx, CY + dy] = WHITE if d <= 1 else STAR
    px[CX, CY] = p['core']
    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if PREVIEW:
        os.makedirs(PREVIEW, exist_ok=True)
    sheet = Image.new('RGBA', (16 * len(SEALS) * 16 + 16 * (len(SEALS) - 1) * 4, 256), (255, 255, 255, 255))
    for i, (name, p) in enumerate(SEALS.items()):
        img = draw(p)
        out = os.path.join(OUT_DIR, f'{name}.png')
        img.save(out)
        print('wrote', out)
        if PREVIEW:
            big = img.resize((256, 256), Image.NEAREST)
            sheet.alpha_composite(big, (i * (256 + 64), 0))
    if PREVIEW:
        sheet.save(os.path.join(PREVIEW, 'shelf_seals_preview.png'))
        print('preview', os.path.join(PREVIEW, 'shelf_seals_preview.png'))


if __name__ == '__main__':
    main()
