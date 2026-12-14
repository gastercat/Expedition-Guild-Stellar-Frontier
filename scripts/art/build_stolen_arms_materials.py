"""Turns the GPT sheet into the two 32x32 boss materials of 失竊軍械.

Usage, from the repo root:
  python3 -I scripts/art/build_stolen_arms_materials.py <sheet> [preview dir]

Design: GPT sheet given by the Project Maintainer on 2026-12-14 (not in the
repo), 1774x887: soulfire_ember (Tyros) left, prowler_feeder (the
Prowler) right. The feeder came out in soulfire blue, like the ember. It builds
the lava powered MG3, so relight() turns its blue to lava and its bone trim to
brass, keeping each texel's brightness.

Background: transparent; only the biggest opaque piece stays, so the loose
sparks are left out. The sheet is drawn on a coarse grid, so each
texel takes the most common colour of the pixels it covers, not their mean.
"""
import colorsys
import os
import sys
from collections import Counter, deque
from PIL import Image

TEX = 'kubejs/assets/egsf/textures/item'
HALVES = {'soulfire_ember': (0, 0, 887, 887), 'prowler_feeder': (887, 0, 1774, 887)}


def hexes(text):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in text.split()]


LAVA = hexes('4A1010 8E1E14 D2401A FF7A22 FFB84A FFEBA8')
BRASS = hexes('3E2612 6E451E A87032 D9A24A F0C878 FFE9B4')


def pick(ramp, light):
    return ramp[min(len(ramp) - 1, int(light * len(ramp)))]


def relight(colour):
    """Cool and bright is soulfire, warm or neutral and bright is trim."""
    r, g, b = colour[:3]
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if g - r > 16 or (b - r > 14 and v > 0.6):
        return pick(LAVA, (r * 0.55 + g * 0.45) / 255 * 0.95)
    if min(r, g, b) > 236:                        # the white heart of the window
        return LAVA[5]
    if v > 0.36 and r > b - 14 and (r > b + 8 or v > 0.5):
        return pick(BRASS, v * 0.8)
    return colour


def cut(sheet, box):
    img = sheet.crop(box)
    w, h = img.size
    px = img.load()
    left, best = {(x, y) for x in range(w) for y in range(h) if px[x, y][3] > 128}, set()
    while left:
        start = left.pop()
        piece, queue = {start}, deque([start])
        while queue:
            x, y = queue.popleft()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in left:
                    left.remove(n)
                    piece.add(n)
                    queue.append(n)
        best = max(best, piece, key=len)
    return px, best


def shrink(px, cells, size=32):
    x0, x1 = min(x for x, _ in cells), max(x for x, _ in cells) + 1
    y0, y1 = min(y for _, y in cells), max(y for _, y in cells) + 1
    step = max(x1 - x0, y1 - y0) / size
    cols, rows = round((x1 - x0) / step), round((y1 - y0) / step)
    ox, oy = (size - cols) // 2, (size - rows) // 2
    out = {}
    for i in range(cols):
        for j in range(rows):
            box = [(x, y) for x in range(int(x0 + i * step), int(x0 + (i + 1) * step))
                   for y in range(int(y0 + j * step), int(y0 + (j + 1) * step))]
            inside = [px[p] for p in box if p in cells]
            if not box or len(inside) < len(box) * 0.5:
                continue
            common = Counter(tuple(c // 24 for c in p[:3]) for p in inside).most_common(1)[0][0]
            same = [p for p in inside if tuple(c // 24 for c in p[:3]) == common]
            out[ox + i, oy + j] = tuple(round(sum(p[k] for p in same) / len(same)) for k in range(3))
    return out


def main():
    sheet = Image.open(sys.argv[1]).convert('RGBA')
    view = Image.new('RGBA', (2 * 330, 370), (139, 139, 139, 255))
    for i, (name, box) in enumerate(HALVES.items()):
        cells = shrink(*cut(sheet, box))
        img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        for p, colour in cells.items():
            img.putpixel(p, (relight(colour) if name == 'prowler_feeder' else colour) + (255,))
        img.save(os.path.join(TEX, name + '.png'))
        view.alpha_composite(img.resize((320, 320), Image.NEAREST), (i * 330 + 5, 5))
        view.alpha_composite(img, (i * 330 + 149, 332))
    if len(sys.argv) > 2:
        view.save(os.path.join(sys.argv[2], 'materials.png'))


if __name__ == '__main__':
    main()
