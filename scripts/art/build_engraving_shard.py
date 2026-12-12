"""Breaks a piece off a 星紋 medallion for the 32x32 星紋碎片 texture.

Usage, from the repo root:
  python3 -I scripts/art/build_engraving_shard.py [preview dir]

Takes 迴響 (engraving_echo.png, from build_engravings.py), cuts out the upper
left along a jagged break, recolours it by brightness to star silver so it
belongs to no class, and draws the broken edge and the outline.
"""
import os
import sys
from PIL import Image, ImageDraw

TEX = 'kubejs/assets/egsf/textures/item'
SIZE = 32
SCALE = 8
OUTLINE = (14, 12, 30, 255)
EDGE = (244, 240, 255, 255)
# Dark to light.
RAMP = [(30, 26, 58), (58, 54, 104), (104, 104, 160), (156, 162, 208), (204, 212, 240), (250, 250, 255)]
# The break, on the medallion's own grid.
PIECE = [(0, 0), (23, 0), (20, 7), (23, 11), (18, 16), (20, 20), (14, 20), (11, 25), (7, 22), (0, 25)]


def silver(pixel):
    r, g, b, _ = pixel
    light = (0.30 * r + 0.55 * g + 0.15 * b) / 255
    return RAMP[min(len(RAMP) - 1, int(light * len(RAMP) * 1.1))] + (255,)


def main():
    src = Image.open(os.path.join(TEX, 'engraving_echo.png')).convert('RGBA')
    mask = Image.new('L', (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).polygon(PIECE, fill=255)
    cells = {(x, y): silver(src.getpixel((x, y))) for x in range(SIZE) for y in range(SIZE)
             if mask.getpixel((x, y)) and src.getpixel((x, y))[3]}
    # A lit edge where the medallion went on but the piece does not.
    for x, y in list(cells):
        for n in ((x + 1, y), (x, y + 1)):
            if n not in cells and 0 <= n[0] < SIZE and 0 <= n[1] < SIZE and src.getpixel(n)[3]:
                cells[(x, y)] = EDGE
    for x, y in list(cells):
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            cells.setdefault(n, OUTLINE)
    xs, ys = [x for x, _ in cells], [y for _, y in cells]
    dx = (SIZE - (max(xs) - min(xs) + 1)) // 2 - min(xs)
    dy = (SIZE - (max(ys) - min(ys) + 1)) // 2 - min(ys)
    icon = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    for (x, y), colour in cells.items():
        icon.putpixel((x + dx, y + dy), colour)
    icon.save(os.path.join(TEX, 'engraving_shard.png'))
    if len(sys.argv) > 1:
        view = Image.new('RGBA', (SIZE * SCALE * 2, SIZE * SCALE), (139, 139, 139, 255))
        for i, img in enumerate((icon, src)):
            view.alpha_composite(img.resize((SIZE * SCALE,) * 2, Image.NEAREST), (i * SIZE * SCALE, 0))
        view.save(os.path.join(sys.argv[1], 'shard_preview.png'))


if __name__ == '__main__':
    main()
