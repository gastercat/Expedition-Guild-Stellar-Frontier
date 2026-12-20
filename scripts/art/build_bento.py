"""Draws the dragon hunt lunch box (egsf:dragon_hunt_bento), 32x32.

  python3 scripts/art/build_bento.py [preview.png]

A lacquered box in the guild's night blue with a gold rim, seen from above:
a baked potato and bread, smoked bacon, cabbage and tomatoes from the guild's own field.
"""
import sys
from PIL import Image

OUT = 'kubejs/assets/egsf/textures/item/dragon_hunt_bento.png'
PALETTE = {
    '.': None, 'k': (16, 14, 34), 'n': (34, 34, 78), 'N': (52, 56, 116), 'g': (170, 106, 34), 'G': (240, 182, 72), 'Y': (255, 232, 150),
    'i': (24, 22, 48), 'p': (198, 136, 70), 'P': (132, 80, 40), 'w': (240, 206, 146), 'W': (214, 170, 106), 'b': (126, 44, 34), 'B': (190, 78, 52), 'f': (240, 184, 140),
    'c': (58, 118, 48), 'C': (112, 178, 74), 'L': (186, 224, 130), 't': (150, 30, 30), 'T': (216, 58, 44), 'h': (255, 168, 140)}
SIZE = 32


def draw():
    px = [['.'] * SIZE for _ in range(SIZE)]

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[y][x] = c

    # the box: outline, gold rim, dark inside, and its front side below
    rect(2, 5, 29, 27, 'k')
    for x, y in ((2, 5), (29, 5), (2, 27), (29, 27)):
        px[y][x] = '.'
    rect(3, 6, 28, 22, 'g')
    rect(3, 6, 28, 6, 'Y')
    rect(3, 7, 3, 21, 'G')
    rect(4, 7, 27, 21, 'i')
    rect(3, 23, 28, 26, 'n')
    rect(3, 23, 28, 23, 'N')
    # the guild's star on the front
    for x, y, c in ((15, 24, 'G'), (16, 24, 'G'), (14, 25, 'G'), (15, 25, 'Y'), (16, 25, 'Y'), (17, 25, 'G'), (15, 26, 'g'), (16, 26, 'g')):
        px[y][x] = c
    # a baked potato, split open, above two slices of bread
    for y, (x0, x1) in zip(range(8, 14), ((7, 12), (6, 13), (5, 14), (5, 14), (6, 13), (7, 12))):
        rect(x0, y, x1, y, 'p' if y < 12 else 'P')
    rect(8, 10, 12, 10, 'Y')
    rect(7, 11, 11, 11, 'G')
    for n, x0 in enumerate((5, 10)):
        rect(x0, 15, x0 + 4, 20, 'w')
        rect(x0, 15, x0 + 4, 15, 'p')
        rect(x0 + 4, 15, x0 + 4, 20, 'P')
        rect(x0, 20, x0 + 4, 20, 'P')
        px[17][x0 + 1 + n] = px[18][x0 + 2 - n] = 'W'
    # bacon, top right: wavy strips
    for n, y0 in enumerate((8, 11)):
        for x in range(16, 27):
            y = y0 + (1 if (x // 3 + n) % 2 else 0)
            px[y][x], px[y + 1][x] = 'B', 'f' if (x + n) % 4 else 'B'
            px[y + 2][x] = 'b'
    # cabbage under the tomatoes
    for x in range(16, 27):
        top = 15 + (x * 7 % 3 == 0)
        for y in range(top, 21):
            px[y][x] = 'L' if y == top else 'C' if (x + y) % 3 else 'c'
    for cx, cy in ((18, 18), (24, 18)):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) < 4:
                    px[cy + dy][cx + dx] = 't' if dy == 2 or dx == 2 else 'T'
        px[cy - 1][cx - 1] = 'h'
        px[cy - 2][cx] = 'c'
    rect(15, 7, 15, 21, 'g')                # the divider
    return px


def main():
    img = Image.new('RGBA', (SIZE, SIZE))
    for y, row in enumerate(draw()):
        for x, c in enumerate(row):
            if PALETTE[c]:
                img.putpixel((x, y), (*PALETTE[c], 255))
    img.save(OUT)
    if len(sys.argv) > 1:
        paper = Image.new('RGBA', (32 * 14 + 80, 32 * 14), (139, 139, 139, 255))
        paper.alpha_composite(img.resize((448, 448), Image.NEAREST))
        paper.alpha_composite(img, (464, 200))
        paper.save(sys.argv[1])


if __name__ == '__main__':
    main()
