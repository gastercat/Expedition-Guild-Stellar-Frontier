"""Draws the 32x32 textures for the three rare 星紋: 彼岸, 齊射, 月蝕.

Usage, from the repo root:
  python3 -I scripts/art/build_rare_engravings.py [preview dir]

They share the gold rim of engraving_triad.png (build_engravings.py), with four
gems set into it, so a rare one is told apart at a glance. The picture inside is
drawn here pixel by pixel.
"""
import math
import os
import sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
SIZE = 32
INNER = 10.6


def hexes(text):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in text.split()]


# background edge, background middle, dark, mid, light, white
PALETTES = {
    'higan': hexes('16050f 3a0a1c 7a0f22 d4213a ff6b72 fff0ee'),
    'volley': hexes('050d1f 0c2346 1d4f8f 3a9be0 8fe0ff f4fdff'),
    'eclipse': hexes('0d0820 23124a 4b2a94 8f5cf0 cdb0ff fbf7ff'),
}


def frame(name):
    img = Image.open(os.path.join(OUT_DIR, 'engraving_triad.png')).convert('RGBA')
    px = img.load()
    colours = PALETTES[name]
    for y in range(SIZE):
        for x in range(SIZE):
            distance = math.hypot(x - 15.5, y - 15.5)
            if distance <= INNER:
                px[x, y] = colours[1] if distance < 7.5 else colours[0]
    for cx, cy in ((15, 2), (15, 28), (2, 15), (28, 15)):
        for dx in range(-1, 3):
            for dy in range(-1, 3):
                corner = dx in (-1, 2) and dy in (-1, 2)
                if not corner:
                    px[cx + dx, cy + dy] = colours[2]
        px[cx, cy] = colours[5]
        px[cx + 1, cy] = px[cx, cy + 1] = colours[4]
        px[cx + 1, cy + 1] = colours[3]
    return img


def line(px, a, b, colour):
    steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    for i in range(steps + 1):
        px[round(a[0] + (b[0] - a[0]) * i / steps), round(a[1] + (b[1] - a[1]) * i / steps)] = colour


def higan(px, c):
    """A blade stuck in the ground inside a ring of spider lily petals."""
    for i in range(10):
        angle = math.pi * (1.02 + i * 0.107)
        for r in range(3, 10):
            x = 15.5 + math.cos(angle) * r
            y = 22 + math.sin(angle) * r * 0.95
            px[round(x), round(y)] = c[3] if r < 8 else c[4]
    line(px, (15, 9), (15, 23), c[5])
    line(px, (16, 8), (16, 23), c[4])
    line(px, (14, 11), (14, 22), c[2])
    line(px, (17, 10), (17, 22), c[2])
    line(px, (12, 11), (19, 11), c[4])
    line(px, (15, 6), (15, 10), c[2])
    line(px, (16, 6), (16, 10), c[3])
    line(px, (9, 23), (22, 23), c[3])
    line(px, (11, 24), (20, 24), c[2])


def volley(px, c):
    """Three muskets firing to the right, with a bolt below."""
    for x, y in ((8, 9), (6, 14), (8, 19)):
        line(px, (x, y), (x + 11, y), c[4])
        line(px, (x + 1, y + 1), (x + 8, y + 1), c[3])
        line(px, (x - 1, y + 1), (x + 1, y + 2), c[2])
        line(px, (x, y + 1), (x + 2, y + 1), c[2])
        mx = x + 14
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            px[mx + dx, y + dy] = c[5]
        px[mx + 2, y] = c[4]
        px[mx + 1, y - 1] = px[mx + 1, y + 1] = c[3]
    for a, b in (((17, 21), (14, 24)), ((14, 24), (17, 24)), ((17, 24), (15, 26))):
        line(px, a, b, c[5])


def eclipse(px, c):
    """A crescent moon over a burst."""
    for y in range(5, 27):
        for x in range(5, 27):
            outer = math.hypot(x - 14.8, y - 14.2)
            inner = math.hypot(x - 18.4, y - 12.4)
            if outer <= 8.2 and inner > 6.6:
                px[x, y] = c[5] if outer > 6.2 and x < 14 else c[4] if inner > 8 else c[3]
    for dx, dy, colour in ((0, 0, 5), (-1, 0, 4), (1, 0, 4), (0, -1, 4), (0, 1, 4), (-2, 0, 3), (2, 0, 3), (0, -2, 3), (0, 2, 3)):
        px[19 + dx, 13 + dy] = c[colour]
    for x, y in ((22, 8), (23, 18), (9, 24), (21, 22)):
        px[x, y] = c[4]


def main():
    preview = Image.new('RGBA', (3 * 330, 370), (120, 120, 120, 255))
    for i, draw in enumerate((higan, volley, eclipse)):
        name = draw.__name__
        img = frame(name)
        draw(img.load(), PALETTES[name])
        img.save(os.path.join(OUT_DIR, f'engraving_{name}.png'))
        preview.alpha_composite(img.resize((320, 320), Image.NEAREST), (i * 330, 5))
        preview.alpha_composite(img, (i * 330 + 144, 332))
    if len(sys.argv) > 1:
        preview.save(os.path.join(sys.argv[1], 'rare_engravings_preview.png'))


if __name__ == '__main__':
    main()
