#!/usr/bin/env python3
"""Draw kubejs/assets/egsf/textures/item/building_voucher.png (32x32).

    python3 scripts/art/build_building_voucher.py

A dark blue ticket with a gold border and a small house on it, in the colours of
the guild flag. Needs Pillow.
"""
from PIL import Image

OUT = 'kubejs/assets/egsf/textures/item/building_voucher.png'
COLORS = {'.': (0, 0, 0, 0), 'k': (12, 14, 34, 255), 'b': (36, 48, 120, 255), 'B': (50, 66, 152, 255),
          'g': (222, 170, 52, 255), 'G': (255, 214, 96, 255), 'd': (160, 112, 30, 255), 'w': (240, 232, 208, 255)}
W, H, TOP = 32, 32, 6


def draw():
    rows = [['.'] * W for _ in range(H)]
    x0, x1, y0, y1 = 1, 30, TOP, TOP + 19
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            border = x in (x0 + 1, x1 - 1) or y in (y0 + 1, y1 - 1)
            light = y < y0 + 10
            rows[y][x] = 'k' if edge else ('G' if light else 'g') if border else ('B' if light else 'b')
    middle = (y0 + y1) // 2                       # ticket notches on both short sides
    for y, depth in ((middle - 1, 1), (middle, 2), (middle + 1, 2), (middle + 2, 1)):
        for i in range(depth):
            rows[y][x0 + i] = rows[y][x1 - i] = '.'
        rows[y][x0 + depth] = rows[y][x1 - depth] = 'k'
    for y in range(y0 + 3, y1 - 2, 2):            # perforation of the stub
        rows[y][23] = 'd'
    cx, roof = 12, y0 + 3                         # house
    for i in range(7):
        for x in range(cx - i, cx + i + 2):
            rows[roof + i][x] = 'G' if x in (cx - i, cx + i + 1) or i == 0 else 'g'
    for y in range(roof + 7, y1 - 2):
        for x in range(cx - 4, cx + 6):
            rows[y][x] = 'w'
    for y in range(y1 - 5, y1 - 2):
        for x in (cx, cx + 1):
            rows[y][x] = 'k'
    for dy, half in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):    # seal on the stub
        for x in range(26 - half, 26 + half + 1):
            rows[middle + dy][x] = 'G' if dy <= 0 else 'g'
    return rows


if __name__ == '__main__':
    image = Image.new('RGBA', (W, H))
    for y, row in enumerate(draw()):
        for x, key in enumerate(row):
            image.putpixel((x, y), COLORS[key])
    image.save(OUT)
    print(f'wrote {OUT}')
