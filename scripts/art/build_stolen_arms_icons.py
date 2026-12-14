"""Draws the four 32x32 icons of 失竊軍械: two crates, the voucher, the fragment.

Usage, from the repo root:
  python3 -I scripts/art/build_stolen_arms_icons.py [preview dir]

Palette: dark steel and brass like the guild's other gear. Chapter 5 glows
ember orange, chapter 6 lightning blue, the rare fragment violet.
"""
import os
import sys
from PIL import Image, ImageDraw

TEX = 'kubejs/assets/egsf/textures/item'
LINE = (16, 14, 26)
STEEL = [(38, 40, 56), (56, 60, 82), (80, 86, 112), (112, 120, 148)]
BRASS = [(96, 62, 28), (158, 108, 44), (214, 164, 72), (250, 220, 140)]
EMBER = [(150, 44, 20), (236, 104, 36), (255, 206, 110)]
STORM = [(38, 70, 170), (70, 150, 255), (190, 240, 255)]
VIOLET = [(74, 34, 130), (150, 84, 230), (232, 200, 255)]


def canvas():
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def star(d, cx, cy, r, glow):
    """The guild's four-point star."""
    for i in range(r + 1):
        w = max(0, (r - i) // 2)
        d.line([(cx - w, cy - i), (cx + w, cy - i)], fill=glow[1])
        d.line([(cx - w, cy + i), (cx + w, cy + i)], fill=glow[1])
        d.line([(cx - i, cy - w), (cx - i, cy + w)], fill=glow[1])
        d.line([(cx + i, cy - w), (cx + i, cy + w)], fill=glow[1])
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=glow[2])


def crate(glow):
    img, d = canvas()
    d.rectangle([2, 7, 29, 27], fill=LINE)                 # outline
    d.rectangle([3, 8, 28, 13], fill=STEEL[2])             # lid
    d.line([(3, 8), (28, 8)], fill=STEEL[3])
    d.line([(3, 13), (28, 13)], fill=STEEL[1])
    d.line([(3, 14), (28, 14)], fill=glow[1])              # the light inside leaks at the seam
    d.line([(3, 15), (28, 15)], fill=glow[0])
    d.rectangle([3, 16, 28, 26], fill=STEEL[1])            # body
    d.line([(3, 26), (28, 26)], fill=STEEL[0])
    for y in (19, 23):
        d.line([(8, y), (23, y)], fill=STEEL[0])
    for x in (5, 24):                                      # brass straps
        d.rectangle([x, 8, x + 2, 26], fill=BRASS[1])
        d.line([(x, 8), (x, 26)], fill=BRASS[2])
        d.line([(x + 2, 8), (x + 2, 26)], fill=BRASS[0])
        for y in (10, 18, 24):
            d.point((x + 1, y), fill=BRASS[3])
    d.rectangle([12, 4, 19, 7], outline=LINE, fill=None)   # handle
    d.line([(13, 5), (18, 5)], fill=BRASS[2])
    d.ellipse([10, 11, 21, 22], fill=LINE)                 # seal
    d.ellipse([11, 12, 20, 21], fill=BRASS[1])
    d.ellipse([12, 13, 19, 20], fill=STEEL[0])
    star(d, 15, 16, 3, glow)
    return img


def voucher():
    img, d = canvas()
    paper, shade, ink = (236, 220, 180), (200, 176, 128), (110, 84, 54)
    d.rectangle([4, 5, 27, 26], fill=LINE)
    d.rectangle([5, 6, 26, 25], fill=paper)
    d.line([(5, 25), (26, 25)], fill=shade)
    d.line([(26, 6), (26, 25)], fill=shade)
    for y in (9, 15, 21):                                  # punched edges
        d.point([(4, y), (27, y), (4, y + 1), (27, y + 1)], fill=(0, 0, 0, 0))
        d.point([(5, y), (26, y), (5, y + 1), (26, y + 1)], fill=LINE)
    d.rectangle([8, 8, 23, 9], fill=BRASS[1])
    for y, x in ((12, 20), (14, 17), (16, 14)):
        d.line([(8, y), (x, y)], fill=ink)
    d.ellipse([15, 14, 25, 24], fill=(96, 22, 26))         # wax seal
    d.ellipse([16, 15, 24, 23], fill=(176, 42, 40))
    star(d, 20, 19, 3, [(176, 42, 40), (240, 130, 90), (255, 226, 170)])
    return img


def fragment():
    img, d = canvas()
    shape = [(9, 3), (21, 5), (27, 13), (22, 17), (25, 23), (16, 29), (12, 22), (5, 20), (8, 12)]
    d.polygon(shape, fill=STEEL[1], outline=LINE)
    d.polygon([(10, 5), (20, 6), (16, 13), (9, 12)], fill=STEEL[2])
    d.line([(10, 5), (19, 6)], fill=STEEL[3])
    d.polygon([(12, 22), (16, 27), (23, 22), (18, 18)], fill=STEEL[0])
    d.line([(8, 12), (12, 14), (14, 18), (19, 18), (22, 17)], fill=BRASS[2])
    d.line([(8, 13), (12, 15), (14, 19)], fill=BRASS[0])
    for a, b in (((20, 7), (17, 12)), ((17, 12), (19, 15)), ((13, 20), (16, 25))):
        d.line([a, b], fill=VIOLET[1])
        d.point([a, b], fill=VIOLET[2])
    star(d, 16, 14, 4, VIOLET)
    return img


def main():
    icons = {'arms_crate_ch5': crate(EMBER), 'arms_crate_ch6': crate(STORM),
             'arms_voucher': voucher(), 'rare_arms_shard': fragment()}
    for name, img in icons.items():
        img.save(os.path.join(TEX, name + '.png'))
    if len(sys.argv) > 1:
        view = Image.new('RGBA', (4 * 264, 264), (139, 139, 139, 255))
        for i, img in enumerate(icons.values()):
            view.alpha_composite(img.resize((256, 256), Image.NEAREST), (i * 264 + 4, 4))
        view.save(os.path.join(sys.argv[1], 'stolen_arms_icons.png'))


if __name__ == '__main__':
    main()
