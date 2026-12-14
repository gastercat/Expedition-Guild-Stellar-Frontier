"""Draws the two 32x32 boss materials of 失竊軍械.

Usage, from the repo root:
  python3 -I scripts/art/build_stolen_arms_materials.py [preview dir]

soulfire_ember: a charred lump split open over blue soulfire (Tyros).
prowler_feeder: a brass and steel feed unit with a lava window (the Prowler).
Colours follow the art briefs of the two guns they build.
"""
import math
import os
import sys
from PIL import Image

TEX = 'kubejs/assets/egsf/textures/item'
LINE = (12, 12, 22)


def hexes(text):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in text.split()]


CHAR = hexes('16141C 24222B 383543 56535F')
SOUL = hexes('0F5C73 1FA0BC 2FD3E6 A8F6FF FFFFFF')
STEEL = hexes('1C2028 2A2E38 4C5362 7C8698')
BRASS = hexes('6A4320 A06C30 D9A24A F8DC98')
LAVA = hexes('7A1A12 D2401A FF8A2C FFE08A')


def outline(cells):
    for x, y in list(cells):
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            cells.setdefault(n, LINE)


def ember():
    cells = {}
    for x in range(32):
        for y in range(32):
            a = math.atan2(y - 18, x - 16)
            edge = 10.2 + 1.3 * math.sin(a * 3 + 0.6) + 0.8 * math.sin(a * 7 + 2)
            r = math.hypot(x - 16, (y - 18) * 1.08)
            if r < edge:
                light = (16 - x + 18 - y) / 12 + 0.5 * math.sin(x * 1.7) * math.cos(y * 1.3)
                cells[x, y] = CHAR[3 if light > 1.1 else 2 if light > 0.2 else 1 if light > -0.9 else 0]
    # the split, widest in the middle, and two side cracks
    for y in range(9, 28):
        cx = 16 + round(2.2 * math.sin(y * 0.55))
        w = max(0, round(3.2 - abs(y - 18) * 0.42))
        for dx in range(-w, w + 1):
            if (cx + dx, y) in cells:
                cells[cx + dx, y] = SOUL[min(4, 1 + (w - abs(dx)) + (1 if abs(y - 18) < 3 else 0))]
    for x, y in ((11, 16), (10, 15), (9, 15), (12, 17), (21, 20), (22, 21), (23, 21), (20, 19)):
        if (x, y) in cells:
            cells[x, y] = SOUL[1]
    # a tongue of soulfire above it
    for y, half, dx in ((8, 2, 0), (7, 2, 0), (6, 2, 1), (5, 1, 1), (4, 1, 2), (3, 0, 2), (2, 0, 2)):
        for d in range(-half, half + 1):
            cells[16 + dx + d, y] = SOUL[3 if d == 0 and y > 4 else 2 if abs(d) < 2 else 1]
    outline(cells)
    return cells


def gear(cells, cx, cy, r, teeth):
    for x in range(32):
        for y in range(32):
            dx, dy = x - cx, y - cy
            d, a = math.hypot(dx, dy), math.atan2(dy, dx)
            if d <= r + (1.6 if math.cos(a * teeth) > 0.2 else 0):
                shade = 3 if dx + dy < -r * 0.7 else 2 if dx + dy < r * 0.5 else 1
                cells[x, y] = BRASS[shade] if d > r * 0.45 else STEEL[0] if d > r * 0.22 else BRASS[3]


def feeder():
    cells = {}
    for x in range(4, 28):
        for y in range(10, 25):
            cells[x, y] = STEEL[3 if y == 10 else 2 if y < 13 else 1 if y < 23 else 0]
    for x in (4, 5, 26, 27):
        for y in range(10, 25):
            cells[x, y] = BRASS[2 if x in (4, 26) else 1]
    for x in range(8, 18):                       # lava window
        for y in range(14, 21):
            rim = x in (8, 17) or y in (14, 20)
            heat = math.sin(x * 1.1 + y * 0.7) + math.cos(y * 1.6 - x * 0.4)
            cells[x, y] = BRASS[1] if rim else LAVA[3 if heat > 1.1 else 2 if heat > 0.1 else 1 if heat > -0.9 else 0]
    for x, y in ((6, 12), (24, 12), (6, 22), (24, 22)):
        cells[x, y] = BRASS[3]
    for i in range(5):                           # the belt leaving at the top
        x = 7 + i * 3
        for y in range(5 + (i % 2), 10):
            cells[x, y] = BRASS[3 if y < 7 else 2]
            cells[x + 1, y] = BRASS[1]
    gear(cells, 22, 19, 5, 8)
    outline(cells)
    return cells


def main():
    view = Image.new('RGBA', (2 * 330, 330), (139, 139, 139, 255))
    for i, (name, cells) in enumerate((('soulfire_ember', ember()), ('prowler_feeder', feeder()))):
        img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        for (x, y), colour in cells.items():
            if 0 <= x < 32 and 0 <= y < 32:
                img.putpixel((x, y), colour + (255,))
        img.save(os.path.join(TEX, name + '.png'))
        view.alpha_composite(img.resize((320, 320), Image.NEAREST), (i * 330 + 5, 5))
    if len(sys.argv) > 1:
        view.save(os.path.join(sys.argv[1], 'materials.png'))


if __name__ == '__main__':
    main()
