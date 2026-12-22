#!/usr/bin/env python3
"""Draw kubejs/assets/egsf/textures/item/road_stake.png (32x32).

    python3 scripts/art/build_road_stake.py

A wooden surveyor's stake with an iron tip and the guild's blue and gold
pennant, held diagonally like a vanilla tool. Needs Pillow.
"""
from PIL import Image

OUT = 'kubejs/assets/egsf/textures/item/road_stake.png'
SIZE = 32
LINE = (24, 16, 20)


def draw():
    px = {}
    for i in range(23):                                   # pole, bottom left to top right
        x, y = 4 + i, 27 - i
        iron = i < 5
        light, mid, dark = ((226, 230, 236), (170, 178, 190), (112, 120, 136)) if iron else \
                           ((206, 156, 92), (166, 116, 62), (116, 76, 40))
        px[(x, y - 1)] = light
        px[(x, y)] = mid
        px[(x + 1, y)] = dark
    px[(3, 28)] = (170, 178, 190)
    for i in range(12):                                   # pennant hanging left of the pole
        for j in range(9 - abs(i - 4) if i > 4 else 9):
            x, y = 23 - i, 6 + j - i // 3
            if (x, y) in px or x + y > 28:
                continue
            edge = j == 0 or i == 11 or j >= (9 - abs(i - 4) if i > 4 else 9) - 1
            px[(x, y)] = (255, 203, 34) if edge else (36, 58, 150) if j < 5 else (22, 36, 112)
    for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):    # guild star
        px[(18 + dx, 8 + dy)] = (255, 251, 136)
    for (x, y) in list(px):                               # outline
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
