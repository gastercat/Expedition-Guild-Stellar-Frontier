"""Draws the 32x32 textures for the Boss 討伐獎章 medals.

Usage, from the repo root:
  python3 -I scripts/art/build_boss_medals.py [preview dir]

Design: GPT concept sheet, direction A (a military medal: a short navy ribbon
with a metal stripe above, a shield below with a crossed sword and staff),
picked by the Project Maintainer on 2026-12-12, who asked for an astral touch:
the shield face is a violet night sky and the staff carries a star-light orb.
Redrawn at 32x32 on 2026-12-13 to match the 星輝幣 and the 星紋.

Tiers: the metal, the ribbon stripe and the number of small stars, which sit in
the four gaps between the sword and the staff.
  boss_medal_bronze  銅討伐獎章  copper,  1 star,  uncommon
  boss_medal_silver  銀討伐獎章  silver,  2 stars, rare
  boss_medal_gold    金討伐獎章  gold,    3 stars, epic
  boss_medal_astral  紫討伐獎章  violet,  4 stars, epic (the astral pool;
                     violet is the guild rank colour #C77DFF)
The silhouette is kept apart from the coins (round) and the shelf seals (a round
badge with ribbons hanging below): ribbon on top, shield below.
"""
import os
import sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
SIZE = 32
CX = 15


def hexes(text):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in text.split()]


# outline, shaded, middle, lit, highlight
METALS = {
    'boss_medal_bronze': hexes('32140A 8A3E1E C8683A F4A878 FFD8B8'),
    'boss_medal_silver': hexes('1E2630 6E7C8C B4C0CC E4ECF2 FFFFFF'),
    'boss_medal_gold': hexes('2E1A08 B07420 E8AC38 FFD65C FFF0A8'),
    'boss_medal_astral': hexes('220C3A 7A3CB8 C77DFF E4B4FF F8E8FF'),
}
STARS = {'boss_medal_bronze': 1, 'boss_medal_silver': 2, 'boss_medal_gold': 3, 'boss_medal_astral': 4}
# The gaps, by number of stars: left to right, then top and bottom.
GAPS = {
    1: [(15, 14)],
    2: [(8, 18), (22, 18)],
    3: [(15, 14), (8, 18), (22, 18)],
    4: [(15, 14), (8, 18), (22, 18), (15, 24)],
}
RIBBON_LINE, RIBBON_DARK, RIBBON, RIBBON_LIT = hexes('050D1E 12294D 22406C 3A62A0')
FACE_EDGE, FACE_DARK, FACE, FACE_LIT = hexes('0E0E2C 1C1E48 2A2E66 3A4286')
STEEL_DARK, STEEL, STEEL_LIT = hexes('7C92AC C8D8E8 FFFFFF')
WOOD_DARK, WOOD, WOOD_LIT = hexes('8A5414 E8AC38 FFE08A')
BLUE, ICE, WHITE = hexes('7CC4F4 C4E8FF FFFFFF')

# Half width of the shield, outline included, from its first row down.
SHIELD_TOP = 9
SHIELD = [10, 11, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 11, 11, 10, 9, 8, 7, 5, 4, 2, 0]


def shield_cells():
    return {(CX + dx, SHIELD_TOP + i) for i, half in enumerate(SHIELD) for dx in range(-half, half + 1)}


def inner(cells):
    """The cells whose four neighbours are all in the set."""
    return {(x, y) for x, y in cells if {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} <= cells}


def draw_shield(px, ramp):
    layers = [shield_cells()]
    for _ in range(4):
        layers.append(inner(layers[-1]))
    for x, y in layers[0]:
        px[x, y] = ramp[0]
    for x, y in layers[1]:
        side = (x - CX) + (y - 17)
        px[x, y] = ramp[4 if side < -14 else 3 if side < -2 else 2 if side < 8 else 1]
    # the inner slope of the rim is lit from the other side
    for x, y in layers[2]:
        side = (x - CX) + (y - 17)
        px[x, y] = ramp[1 if side < 0 else 2 if side < 8 else 3]
    for x, y in layers[3]:
        px[x, y] = FACE_EDGE
    for x, y in layers[4]:
        side = (x - CX) + (y - 18)
        px[x, y] = FACE_DARK if side < -5 else FACE if side < 5 else FACE_LIT


def draw_ribbon(px, ramp):
    for y in range(0, 9):
        half = 8 if y < 5 else 8 - (y - 4)
        for dx in range(-half, half + 1):
            if y == 0 or abs(dx) == half:
                colour = RIBBON_LINE
            elif abs(dx) <= 1:
                colour = ramp[4] if dx == -1 else ramp[3] if dx == 0 else ramp[2]
            elif abs(dx) == 2:
                colour = RIBBON_DARK
            elif abs(dx) == half - 1:
                colour = ramp[2] if dx < 0 else ramp[1]
            else:
                colour = RIBBON_LIT if dx < 0 and y < 5 else RIBBON
            px[CX + dx, y] = colour
    # the clasp that holds the shield
    for dx in range(-5, 6):
        for y, colour in ((7, ramp[4] if dx < -1 else ramp[3]), (8, ramp[2] if dx < 2 else ramp[1])):
            px[CX + dx, y] = ramp[0] if abs(dx) == 5 else colour


def draw_weapons(px, ramp):
    """Crossed on pixel (15, 18), mirrored, with a dark line around both."""
    staff = {}
    for x in range(10, 19):
        staff[x, 33 - x] = WOOD_LIT if x % 4 == 1 else WOOD
        staff[x, 34 - x] = WOOD_DARK
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            staff[20 + dx, 13 + dy] = ICE if dx + dy < 1 else BLUE
    staff[20, 13] = staff[19, 12] = WHITE
    sword = {}
    for i in range(8):
        sword[10 + i, 14 + i] = STEEL_DARK
        sword[11 + i, 13 + i] = STEEL
    for i in range(-1, 8):
        sword[10 + i, 13 + i] = STEEL_LIT
    for dx, shade in ((-2, 3), (-1, 4), (0, 4), (1, 3), (2, 2)):
        sword[18 + dx, 21 - dx] = ramp[shade]
    for dx in (-1, 0, 1):
        sword[18 + dx, 22 - dx] = ramp[1]
    sword[19, 22] = WOOD_DARK
    sword[20, 23] = ramp[3]
    for cells in (staff, sword):
        for x, y in cells:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in cells and px[n] in (FACE_DARK, FACE, FACE_LIT):
                    px[n] = FACE_EDGE
        for cell, colour in cells.items():
            px[cell] = colour


def draw_star(px, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        px[x + dx, y + dy] = BLUE
    px[x, y] = WHITE


def medal(name):
    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    draw_shield(px, METALS[name])
    draw_ribbon(px, METALS[name])
    draw_weapons(px, METALS[name])
    for x, y in GAPS[STARS[name]]:
        draw_star(px, x, y)
    return img


def main():
    preview = Image.new('RGBA', (len(METALS) * 330, 370), (139, 139, 139, 255))
    for i, name in enumerate(METALS):
        img = medal(name)
        img.save(os.path.join(OUT_DIR, f'{name}.png'))
        preview.alpha_composite(img.resize((320, 320), Image.NEAREST), (i * 330 + 5, 5))
        preview.alpha_composite(img, (i * 330 + 149, 332))
    if len(sys.argv) > 1:
        preview.save(os.path.join(sys.argv[1], 'boss_medals_preview.png'))


if __name__ == '__main__':
    main()
