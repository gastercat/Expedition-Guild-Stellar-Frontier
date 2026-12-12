"""Draws the 32x32 textures for the 星輝幣 coins.

Usage, from the repo root:
  python3 -I scripts/art/build_star_coin.py [preview dir]

Design: the GPT concept sheet of 2026-12-10, three coins side by side. The
first version used only the left one, at 16x16. On 2026-12-13 the Project
Maintainer asked for a redraw without the 16x16 limit, in the style of the 星紋
(build_engravings.py). Sampling the sheet the way that script does left the
stars cream and the small sparkles grey, so the coins are drawn here with the
sheet's palette.

Denominations: each has its own face, left to right on the sheet, and its own
rim colour, which matches the item rarity colour of the name.
  star_coin           星輝幣      star, 2 sparkles, gold rim,           uncommon = 1
  star_coin_platinum  白金星輝幣  star in a broken orbit, ice-platinum, rare     = 10
  star_coin_astral    星界星輝幣  eight-ray star, astral violet,        epic     = 100

The coin is 31 pixels wide around pixel (15, 15), so that the star has a true
middle pixel and one-pixel tips; the last row and column stay empty.
"""
import math
import os
import sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
SIZE = 32
C = 15
COIN, RIM, FACE = 15.4, 14.2, 10.7


def hexes(text):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for c in text.split()]


# outline, shaded, middle, lit, highlight
RIMS = {
    'star_coin': hexes('2E1A08 B07420 E8AC38 FFD65C FFF0A8'),
    'star_coin_platinum': hexes('1A2638 7090B4 AECBE2 DCEFFA FFFFFF'),
    'star_coin_astral': hexes('1C0C3A 6438B0 A06CF0 C79CFF EEDCFF'),
}
# face: shadow under the rim, dark, navy, lit navy
NIGHT = hexes('050D1E 0A1A33 12294D 22406C')
GLOW, BLUE, ICE, WHITE = hexes('2F6BA8 7CC4F4 C4E8FF FFFFFF')


def coin(ramp):
    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - C, y - C
            r = math.hypot(dx, dy)
            if r > COIN:
                continue
            # 1 towards the light (top left), -1 away from it
            light = -(dx + dy) / (r * math.sqrt(2)) if r else 0
            if r > RIM:
                px[x, y] = ramp[0]
            elif r > FACE:
                # a raised rim: the inner slope is lit from the other side
                if r < FACE + 1:
                    light = -light * 0.8
                px[x, y] = ramp[4 if light > 0.93 else 3 if light > 0.3 else 2 if light > -0.45 else 1]
            elif r > FACE - 1.2:
                px[x, y] = NIGHT[0 if light > -0.2 else 1]
            else:
                px[x, y] = NIGHT[3 if dx + dy > 7 else 2 if dx + dy > -5 else 1]
    return img


def put(px, dx, dy, colour):
    px[C + dx, C + dy] = colour


def star(px, reach, body):
    """Four thin rays around a diamond: white inside, ice, then a blue glow."""
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            a, b = sorted((abs(dx), abs(dy)))
            if a + b <= body - 2 or (a == 0 and b <= reach - 3):
                put(px, dx, dy, WHITE)
            elif a + b <= body or (a == 0 and b <= reach - 1) or (a == 1 and b <= body):
                put(px, dx, dy, ICE)
            elif a == 0:
                put(px, dx, dy, BLUE)
            elif a + b <= body + 1 or (a == 1 and b <= body + 1):
                put(px, dx, dy, GLOW)


def sparkle(px, dx, dy, arms=BLUE):
    put(px, dx, dy, WHITE)
    for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        put(px, dx + ax, dy + ay, arms)


def star_coin(px):
    star(px, 8, 4)
    sparkle(px, 5, -5, ICE)
    sparkle(px, -5, 5, ICE)


def star_coin_platinum(px):
    for dy in range(-9, 10):
        for dx in range(-9, 10):
            if 7.5 <= math.hypot(dx, dy) < 8.5 and min(abs(dx), abs(dy)) >= 3:
                put(px, dx, dy, ICE if dx + dy < 0 else BLUE)
    star(px, 6, 4)
    for dx, dy in ((0, -8), (0, 8), (-8, 0), (8, 0)):
        put(px, dx, dy, WHITE)


def star_coin_astral(px):
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i, colour in ((3, ICE), (4, ICE), (5, BLUE), (6, GLOW)):
                put(px, sx * i, sy * i, colour)
            for a, b in ((3, 4), (4, 3)):
                put(px, sx * a, sy * b, GLOW)
    star(px, 9, 4)


def main():
    preview = Image.new('RGBA', (len(RIMS) * 330, 370), (139, 139, 139, 255))
    for i, draw in enumerate((star_coin, star_coin_platinum, star_coin_astral)):
        name = draw.__name__
        img = coin(RIMS[name])
        draw(img.load())
        img.save(os.path.join(OUT_DIR, f'{name}.png'))
        preview.alpha_composite(img.resize((320, 320), Image.NEAREST), (i * 330 + 5, 5))
        preview.alpha_composite(img, (i * 330 + 149, 332))
    if len(sys.argv) > 1:
        preview.save(os.path.join(sys.argv[1], 'star_coins_preview.png'))


if __name__ == '__main__':
    main()
