#!/usr/bin/env python3
"""Draw kubejs/assets/egsf/textures/item/building_voucher.png (32x32).

    python3 scripts/art/build_building_voucher.py

Redrawn pixel by pixel from the Project Maintainer's GPT concept (2026-12-22):
a blue ticket with a gold frame, a timber-framed guild house and a star on the
stub. Scaling the concept down blurred the windows and the star. Needs Pillow.
"""
from PIL import Image

OUT = 'kubejs/assets/egsf/textures/item/building_voucher.png'
SIZE, TOP = 32, 7
COLORS = {'k': (2, 5, 32), 'K': (9, 10, 23), 'b': (6, 17, 97), 'B': (8, 26, 124), 'd': (3, 10, 66),
          'Y': (255, 251, 136), 'G': (255, 203, 34), 'g': (212, 138, 0), 'o': (168, 100, 0),
          'w': (245, 232, 208), 's': (220, 203, 178), 'n': (142, 84, 40), 'N': (92, 48, 18)}
HOUSE = (4, 2, [
    '......YY.........',
    '.....GooG........',
    '....YgoogY.......',
    '...YgoGGogY......',
    '..YgoGGGGogY.....',
    '.YgoggggggogY....',
    'YgowwwwwwwwogY...',
    'gowNwwNNwwNwog.G.',
    '.nswwwwwwwwsnGGGG',
    '.nnnnnnnnnnnngggg',
    '.nwNssssssNwnwwwN',
    '.nwnwwKKwwnwnwNwN',
    '.nwnwwKKwwnwnwwwN',
    '.nnnswKKwsnnnnnnn'])
STAR = (24, 6, ['..G..', '..Y..', 'GYYYG', '..Y..', '..G..'])
W, H = 32, 18


def ticket():
    rows = [['.'] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            ex, ey = min(x, W - 1 - x), min(y, H - 1 - y)
            if (ex, ey) == (0, 0) or (ex == 0 and ey == 8):      # corners and notches
                continue
            if ex == 0 or ey == 0 or (ex, ey) in ((1, 1), (1, 7), (1, 8)):
                key = 'k'
            elif ex == 1 or ey == 1 or (ex, ey) in ((2, 2), (2, 7)):
                lit = y == 1 and 12 <= x <= 18 or y == H - 2 and 12 <= x <= 18 or (ex, ey) == (2, 2)
                key = 'Y' if lit else 'g' if y == H - 2 or (ex, ey) == (2, 7) else 'G'
            elif (ex, ey) == (2, 8):
                key = 'd'
            else:
                key = 'B' if y < H // 2 else 'b'
            rows[y][x] = key
    for y in range(3, H - 2, 2):                                 # perforation
        rows[y][22] = 'G'
    for ox, oy, sprite in (HOUSE, STAR):
        for dy, line in enumerate(sprite):
            for dx, key in enumerate(line):
                if key != '.':
                    rows[oy + dy][ox + dx] = key
    return rows


if __name__ == '__main__':
    image = Image.new('RGBA', (SIZE, SIZE))
    for y, row in enumerate(ticket()):
        for x, key in enumerate(row):
            if key != '.':
                image.putpixel((x, TOP + y), COLORS[key] + (255,))
    image.save(OUT)
    print(f'wrote {OUT}')
