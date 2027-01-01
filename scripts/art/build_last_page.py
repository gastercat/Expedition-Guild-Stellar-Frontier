#!/usr/bin/env python3
"""Draw the last page of the first expedition's journal (32x32): a sheet folded twice, a torn edge, seven lines of ink.

    python3 scripts/art/build_last_page.py
"""
import os

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../kubejs/assets/egsf/textures/item/last_page.png")
PAPER, LIGHT, SHADE, EDGE, INK, FADED = (226, 208, 170), (241, 228, 197), (196, 172, 130), (120, 92, 62), (62, 48, 44), (128, 104, 84)
TORN = [3, 4, 3, 2, 3, 4, 4, 3, 2, 3, 3, 4, 3, 2, 2, 3, 4, 3, 3, 2]            # the left side, out of the book


def main():
    image = Image.new("RGBA", (32, 32))
    cells = {}
    for y in range(3, 29):
        left = 5 + TORN[y % len(TORN)] - 2
        for x in range(left, 26):
            if y > 24 and x > 21 and (x - 21) + (y - 24) > 5:                     # a corner is gone
                continue
            cells[(x, y)] = PAPER
    for (x, y) in list(cells):
        if x == 15 or y == 15:                                                   # the folds
            cells[(x, y)] = SHADE
        elif x == 16 or y == 16:
            cells[(x, y)] = LIGHT
        elif x < 15 and y < 15:
            cells[(x, y)] = LIGHT if (x + y) % 7 == 0 else PAPER
    for row, (y, a, b) in enumerate(((6, 10, 14), (9, 9, 22), (11, 9, 18), (13, 9, 23), (18, 9, 21), (20, 9, 15), (25, 15, 20))):
        for x in range(a, b):
            if (x * 5 + row * 3) % 7 and (x, y) in cells and x not in (15, 16):
                cells[(x, y)] = INK if (x + row) % 3 else FADED
    for (x, y), c in cells.items():
        image.putpixel((x, y), c + (255,))
    for (x, y) in cells:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in cells:
                image.putpixel((x + a, y + b), EDGE + (255,))
    image.save(OUT)


main()
