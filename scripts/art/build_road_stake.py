#!/usr/bin/env python3
"""Draw kubejs/assets/egsf/textures/item/road_stake.png (32x32).

    python3 scripts/art/build_road_stake.py

A wooden surveyor's stake with an iron tip, a gold ring and the guild's blue
and gold pennant, redrawn by hand from the GPT concept picture (Project
Maintainer, 2026-12-22). Needs Pillow.
"""
from PIL import Image

OUT = 'kubejs/assets/egsf/textures/item/road_stake.png'
SIZE = 32
LINE = (36, 20, 30)
WOOD = ((232, 158, 94), (178, 112, 56), (136, 80, 36), (92, 48, 20))
IRON = ((238, 240, 244), (164, 170, 184), (112, 116, 132), (112, 116, 132))
GOLD = ((255, 208, 26), (255, 250, 214), (240, 170, 10), (176, 108, 8))
TRIM = ((255, 212, 30), (255, 190, 8))
BLUE = ((40, 74, 190), (20, 52, 158), (6, 28, 112))
GRAIN = {8, 11, 12, 15, 19}


def draw():
    px = {}
    for x in range(8, 25):                               # pennant
        top = 2 + (x - 8) // 3
        bottom = min(x - 5, 30 - x)       # runs into the pole
        for y in range(top, bottom + 1):
            edge = y == top or (y == bottom and x - 5 < 30 - x)
            shade = 0 if y <= top + 2 else 1 if y <= top + 4 else 2
            px[(x, y)] = TRIM[(x + y) % 2] if edge else BLUE[shade]
    for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
        px[(17 + dx, 8 + dy)] = (255, 226, 70)                   # guild star
    for i in range(25):                                   # pole, bottom left to top right
        x, y = 3 + i, 28 - i
        light, mid, dark, deep = IRON if i < 6 else GOLD if i in (20, 21) else WOOD
        px[(x, y)] = deep if i in GRAIN else mid
        if i:
            px[(x, y - 1)] = light
            px[(x + 1, y)] = deep if i + 1 in GRAIN else dark
    for x, y in ((23, 6), (25, 8)):                       # the ring stands out from the pole
        px[(x, y)] = GOLD[2]
    for x, y in list(px):                                 # outline
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px.setdefault((x + dx, y + dy), LINE)
    return px


if __name__ == '__main__':
    image = Image.new('RGBA', (SIZE, SIZE))
    for (x, y), color in draw().items():
        if 0 <= x < SIZE and 0 <= y < SIZE:
            image.putpixel((x, y), color + (255,))
    image.save(OUT)
    print(f'wrote {OUT}')
