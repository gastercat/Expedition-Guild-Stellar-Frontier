"""Turns the GPT sheet into the four 32x32 icons of 失竊軍械.

Usage, from the repo root:
  python3 -I scripts/art/build_stolen_arms_icons.py <sheet.png> [preview dir]

Design: GPT sheet given by the Project Maintainer on 2026-12-14 (not in the
repo): chapter 5 crate, chapter 6 crate, voucher, rare fragment, side by side
on black, 1774x887. The sheet has sparkles and glow around every item; at 32
pixels they would shrink the item and turn to noise, so they are
left out. The chapter 6 crate is told apart by its gem.

How: the item's own outline and seams are nearly as black as the sheet, so a
flood fill leaks into them. OUTLINES traces each item by hand instead.
Each texel is the mean of the
pixels it covers, pulled towards the saturated ones so it does not turn grey,
and a dark outline is drawn back on.
"""
import os
import sys
from PIL import Image, ImageDraw

TEX = 'kubejs/assets/egsf/textures/item'
LINE = (12, 12, 30, 255)
# name -> the item's outline on the sheet
OUTLINES = {
    'arms_crate_ch5': [(42, 365), (104, 300), (376, 291), (424, 310), (430, 345), (430, 500), (422, 535), (370, 604),
                       (60, 604), (60, 470), (42, 440)],
    'arms_crate_ch6': [(502, 368), (568, 294), (806, 287), (862, 312), (864, 440), (856, 548), (796, 604),
                       (528, 604), (528, 468), (502, 440)],
    'arms_voucher': [(990, 245), (1040, 234), (1120, 260), (1262, 280), (1300, 270), (1346, 296), (1346, 345), (1312, 366),
                     (1306, 420), (1264, 590), (1262, 662), (1196, 656), (1184, 610), (1166, 650), (1112, 662),
                     (1122, 604), (1000, 622), (944, 606), (944, 548), (986, 540), (1030, 330), (988, 306)],
    'rare_arms_shard': [(1530, 302), (1656, 276), (1670, 345), (1732, 406), (1690, 440), (1688, 482), (1652, 500),
                        (1645, 562), (1560, 564), (1526, 634), (1502, 562), (1432, 552), (1462, 456), (1464, 428),
                        (1510, 402), (1494, 352)],
}


def cut(sheet, name):
    """(image, set of the item's pixels)."""
    mask = Image.new('L', sheet.size, 0)
    ImageDraw.Draw(mask).polygon(OUTLINES[name], fill=255)
    box = mask.getbbox()
    img, m = sheet.crop(box).convert('RGB'), mask.crop(box).load()
    return img, {(x, y) for x in range(img.size[0]) for y in range(img.size[1]) if m[x, y]}


def shrink(img, cells, size):
    """Fits the item into size - 2 texels and puts the outline around it."""
    px = img.load()
    x0, x1 = min(x for x, _ in cells), max(x for x, _ in cells) + 1
    y0, y1 = min(y for _, y in cells), max(y for _, y in cells) + 1
    step = max(x1 - x0, y1 - y0) / (size - 2)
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
            weights = [1 + (max(c) - min(c)) / 64 + max(c) / 128 for c in inside]
            total = sum(weights)
            out[ox + i, oy + j] = tuple(round(sum(c[k] * w for c, w in zip(inside, weights)) / total) for k in range(3)) + (255,)
    icon = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for (x, y), colour in out.items():
        icon.putpixel((x, y), colour)
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in out and 0 <= n[0] < size and 0 <= n[1] < size:
                icon.putpixel(n, LINE)
    return icon


def main():
    sheet = Image.open(sys.argv[1])
    preview = Image.new('RGBA', (4 * 330, 700), (139, 139, 139, 255))
    for i, name in enumerate(OUTLINES):
        img, cells = cut(sheet, name)
        icon = shrink(img, cells, 32)
        icon.save(os.path.join(TEX, name + '.png'))
        preview.alpha_composite(icon.resize((320, 320), Image.NEAREST), (i * 330 + 5, 5))
        preview.alpha_composite(shrink(img, cells, 64).resize((320, 320), Image.NEAREST), (i * 330 + 5, 330))
        preview.alpha_composite(icon, (i * 330 + 149, 660))
    if len(sys.argv) > 2:
        preview.save(os.path.join(sys.argv[2], 'stolen_arms_icons.png'))


if __name__ == '__main__':
    main()
