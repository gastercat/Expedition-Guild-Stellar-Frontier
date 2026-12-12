"""Cuts the 32x32 textures for the six 星紋 (star engravings) from a concept sheet.

Usage, from the repo root:
  python3 -I scripts/art/build_engravings.py <concept sheet> [preview dir]

Design: GPT concept sheet from the Project Maintainer (2026-12-12), one round
medallion per effect, left to right in the order of NAMES, on a transparent
background. The sheet is not in the repo. Its pixels are uneven (14-17 px
each), so every medallion is sampled on a 32x32 grid; at 16x16 the heart and
the arrows turn to mush.

One change from the sheet: the four arrows of 引力 pointed outwards, but the
effect pulls mobs in, so each arrow is turned around in place.
"""
import os
import sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
SIZE = 32
COLOURS = 24
NAMES = ['bloodburn', 'gravity', 'hunter', 'frostfield', 'echo', 'triad']
# Centre of an arrow from the medallion's centre, and half its box, as a share
# of the medallion's width.
ARROW_OFFSET = 0.165
ARROW_HALF = 0.1


def spans(flags, gap=3, shortest=50):
    """Runs of True as (start, end), joining holes of up to gap."""
    found = []
    for i, on in enumerate(flags):
        if not on:
            continue
        if found and i - found[-1][1] <= gap:
            found[-1][1] = i
        else:
            found.append([i, i])
    return [(a, b) for a, b in found if b - a >= shortest]


def medallions(sheet):
    solid = sheet.getchannel('A').point(lambda a: 255 if a > 128 else 0)
    w, h = solid.size
    px = solid.load()
    columns = spans([sum(px[x, y] > 0 for y in range(h)) > 5 for x in range(w)])
    rows = spans([sum(px[x, y] > 0 for x in range(w)) > 5 for y in range(h)])
    assert len(columns) == len(NAMES) and len(rows) == 1, (columns, rows)
    top, bottom = rows[0]
    for left, right in columns:
        half = max(right - left, bottom - top) // 2 + 1
        cx, cy = (left + right) // 2, (top + bottom) // 2
        yield sheet.crop((cx - half, cy - half, cx + half, cy + half))


def turn_arrows(img):
    w = img.width
    half = round(w * ARROW_HALF)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = round(w / 2 + sx * w * ARROW_OFFSET)
            cy = round(w / 2 + sy * w * ARROW_OFFSET)
            box = (cx - half, cy - half, cx + half, cy + half)
            img.paste(img.crop(box).transpose(Image.ROTATE_180), box)
    return img


def shrink(img):
    small = img.resize((SIZE, SIZE), Image.BOX)
    alpha = small.getchannel('A').point(lambda a: 255 if a > 127 else 0)
    flat = small.convert('RGB').quantize(COLOURS, dither=Image.Dither.NONE).convert('RGBA')
    flat.putalpha(alpha)
    clean = Image.new('RGBA', flat.size, (0, 0, 0, 0))
    clean.paste(flat, (0, 0), alpha)
    return clean


def main():
    sheet = Image.open(sys.argv[1]).convert('RGBA')
    preview_dir = sys.argv[2] if len(sys.argv) > 2 else None
    preview = Image.new('RGBA', (len(NAMES) * 200, 250), (139, 139, 139, 255))
    for i, (name, img) in enumerate(zip(NAMES, medallions(sheet))):
        if name == 'gravity':
            img = turn_arrows(img)
        icon = shrink(img)
        icon.save(os.path.join(OUT_DIR, f'engraving_{name}.png'))
        preview.alpha_composite(icon.resize((192, 192), Image.NEAREST), (i * 200 + 4, 4))
        preview.alpha_composite(icon, (i * 200 + 84, 208))
    if preview_dir:
        preview.save(os.path.join(preview_dir, 'engravings_preview.png'))


if __name__ == '__main__':
    main()
