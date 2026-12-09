"""Builds the Ch6 dragonsteel infusion item textures (16x16).

- dragonbone_dust.png: a small pile of bone-white dust.
- dragonsteel_blank_<element>.png: a forged plate with a scale inlay, one
  palette per element (fire red, ice blue, lightning purple).
- incomplete_dragonsteel_blank_<element>.png: the same plate, duller and
  without the inlay, used as the Sequenced Assembly transitional item.

Usage, from the repo root:
  python3 -I scripts/art/build_dragonsteel_blanks.py

Edit this file and re-run it; do not hand-edit the generated files."""
from PIL import Image

TEXTURES = 'kubejs/assets/egsf/textures/item'
OUTLINE = (34, 30, 36, 255)

# dark, mid, light, highlight
ELEMENTS = {
    'fire':      [(92, 22, 18), (160, 40, 28), (214, 78, 40), (250, 160, 80)],
    'ice':       [(30, 60, 110), (60, 112, 170), (120, 176, 220), (214, 240, 255)],
    'lightning': [(52, 26, 92), (98, 52, 160), (150, 100, 220), (230, 210, 255)],
}
STEEL = [(70, 72, 80), (110, 114, 124), (156, 160, 170), (210, 214, 222)]
BONE = [(150, 128, 98), (196, 176, 140), (226, 212, 180), (246, 238, 220)]


def rgba(c):
    return (c[0], c[1], c[2], 255)


def plate(steel, inlay):
    """A rhombus-like plate: rows of (x0, x1) from y=3 to y=12."""
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = img.load()
    rows = {y: (2 + max(0, 6 - y), 13 - max(0, y - 9)) for y in range(3, 13)}
    for y, (x0, x1) in rows.items():
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (3, 12)
            if edge:
                px[x, y] = OUTLINE
            elif y <= 5 or x == x0 + 1:
                px[x, y] = rgba(steel[3] if y == 4 else steel[2])
            elif y >= 10 or x == x1 - 1:
                px[x, y] = rgba(steel[0])
            else:
                px[x, y] = rgba(steel[1])
    if inlay:
        # a diamond scale set into the middle of the plate
        for (x, y), shade in {
            (7, 6): 3, (8, 6): 2,
            (6, 7): 2, (7, 7): 2, (8, 7): 1, (9, 7): 1,
            (6, 8): 1, (7, 8): 1, (8, 8): 1, (9, 8): 0,
            (7, 9): 0, (8, 9): 0,
        }.items():
            px[x, y] = rgba(inlay[shade])
    return img


def dust():
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = img.load()
    pile = {
        13: range(3, 13), 12: range(4, 12), 11: range(5, 11),
        10: range(6, 10), 9: range(7, 9),
    }
    for y, xs in pile.items():
        for x in xs:
            shade = 3 if (x + y) % 5 == 0 else 2 if y < 11 else 1
            px[x, y] = rgba(BONE[shade])
        px[xs[0] - 1, y] = OUTLINE
        px[xs[-1] + 1, y] = OUTLINE
    for x in range(2, 14):
        px[x, 14] = OUTLINE
    for x in (7, 8):
        px[x, 8] = OUTLINE
    for x, y in ((3, 9), (12, 8), (10, 6)):  # loose grains
        px[x, y] = rgba(BONE[2])
    return img


def main():
    dust().save(f'{TEXTURES}/dragonbone_dust.png')
    for name, pal in ELEMENTS.items():
        # the finished blank takes on the element's colour; the incomplete
        # one is still mostly bare steel
        tinted = [tuple((s * 2 + e) // 3 for s, e in zip(sc, ec)) for sc, ec in zip(STEEL, pal)]
        plate(tinted, pal).save(f'{TEXTURES}/dragonsteel_blank_{name}.png')
        plate(STEEL, None).save(f'{TEXTURES}/incomplete_dragonsteel_blank_{name}.png')
    print('wrote', 1 + 2 * len(ELEMENTS), 'textures to', TEXTURES)


if __name__ == '__main__':
    main()
