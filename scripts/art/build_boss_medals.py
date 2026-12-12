"""Draws the 16x16 textures for the Boss 討伐獎章 medals.

Usage, from the repo root:
  python3 -I scripts/art/build_boss_medals.py [preview dir]

Design: GPT concept sheet, direction A (a military medal: a short navy
ribbon with a metal stripe above, a shield below with a crossed sword and
staff), picked by the Project Maintainer on 2026-12-12, who asked for an
astral touch. GPT's "16x16" preview is not a true pixel grid, so the medal
is redrawn here with its palette instead of being sampled.

The astral touch: the shield face is a violet-tinted night sky instead of
plain navy, the staff carries a star-light orb, and small star dots twinkle
on the face. Like the 星輝幣 coins (scripts/art/build_star_coin.py), the
number of dots marks the tier, and the metal matches the item rarity:
  boss_medal_bronze  銅討伐獎章  copper,  1 dot, uncommon
  boss_medal_silver  銀討伐獎章  silver,  2 dots, rare
  boss_medal_gold    金討伐獎章  gold,    3 dots, epic
  boss_medal_astral  紫討伐獎章  violet,  4 dots, epic (2026-12-12, the
                     astral pool; violet is the guild rank colour #C77DFF)
The silhouette is kept apart from the coins (round) and the shelf seals
(a round badge with ribbons hanging below): ribbon on top, shield below."""
import os, sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None

OUTLINE = (0x4A, 0x2E, 0x12, 255)
RIBBON = (0x22, 0x40, 0x6C, 255)
RIBBON_DARK = (0x0A, 0x1A, 0x33, 255)
FACE = (0x26, 0x2A, 0x5E, 255)        # night sky with a little violet
FACE_LIT = (0x34, 0x3C, 0x78, 255)    # upper-left of the face
STAR = (0xC4, 0xE8, 0xFF, 255)        # star light, as on the coins
STAR_CORE = (0xFF, 0xFF, 0xFF, 255)
BLADE = (0xE6, 0xF0, 0xF8, 255)
BLADE_DARK = (0x9A, 0xB0, 0xC4, 255)
STAFF = (0xF2, 0xC1, 0x4E, 255)
STAFF_DARK = (0xB0, 0x74, 0x20, 255)

# metal: (lit top-left, middle, shaded bottom-right)
METALS = {
    'copper': ((0xF4, 0xA8, 0x78, 255), (0xC8, 0x68, 0x3A, 255), (0x8A, 0x3E, 0x1E, 255)),
    'silver': ((0xF2, 0xF6, 0xFA, 255), (0xB4, 0xC0, 0xCC, 255), (0x6E, 0x7C, 0x8C, 255)),
    'gold': ((0xFF, 0xD6, 0x5C, 255), (0xE8, 0xAC, 0x38, 255), (0xB0, 0x74, 0x20, 255)),
    'violet': ((0xEA, 0xC4, 0xFF, 255), (0xC7, 0x7D, 0xFF, 255), (0x7A, 0x3C, 0xB8, 255)),
}
# file name -> (metal, number of star dots)
MEDALS = {
    'boss_medal_bronze': ('copper', 1),
    'boss_medal_silver': ('silver', 2),
    'boss_medal_gold': ('gold', 3),
    'boss_medal_astral': ('violet', 4),
}
# star dots on the face (row, col), in the order they are added
DOTS = [(7, 7), (10, 4), (11, 10), (8, 4)]

# O outline, R ribbon, r ribbon shade, S/s ribbon stripe (metal mid / lit),
# C clasp (metal mid), L/M/D rim (lit, middle, shaded), f face, F face lit,
# W/w blade (lit, shade), g sword guard, G/T staff (gold, dark), * orb, + orb core
SHAPE = [
    "...OOOOOOOOOO...",
    "...ORRRsSRRrO...",
    "...ORRRsSRRrO...",
    "....OrRsSRrO....",
    ".....OCCCCO.....",
    "..OOOOOOOOOOOO..",
    "..OLLLLLLLLLMO..",
    "..OLWFFFFF+*DO..",
    "..OLfWfffG*fDO..",
    "..OLffWfGfffDO..",
    "..OMfffGfgffDO..",
    "..OMffGfgfffDO..",
    "...OMGfgfTfDO...",
    "....OMffffDO....",
    ".....OMDDDO.....",
    "......OOOO......",
]


def draw(metal, dots):
    lit, mid, dark = METALS[metal]
    colours = {
        'O': OUTLINE, 'R': RIBBON, 'r': RIBBON_DARK, 'S': mid, 's': lit, 'C': mid,
        'L': lit, 'M': mid, 'D': dark, 'f': FACE, 'F': FACE_LIT,
        'W': BLADE, 'w': BLADE_DARK, 'g': mid, 'G': STAFF, 'T': STAFF_DARK,
        '*': STAR, '+': STAR_CORE,
    }
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(SHAPE):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != '.':
                img.putpixel((x, y), colours[ch])
    for y, x in DOTS[:dots]:
        assert SHAPE[y][x] in 'fF', (y, x, SHAPE[y][x])
        img.putpixel((x, y), STAR)
    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    images = []
    for name, (metal, dots) in MEDALS.items():
        img = draw(metal, dots)
        img.save(os.path.join(OUT_DIR, f'{name}.png'))
        images.append(img)
        print(f'wrote {OUT_DIR}/{name}.png')
    if PREVIEW:
        scale = 16
        sheet = Image.new('RGBA', (len(images) * (16 * scale + 32) + 32, 16 * scale + 64), (139, 139, 139, 255))
        for i, img in enumerate(images):
            big = img.resize((16 * scale, 16 * scale), Image.NEAREST)
            sheet.alpha_composite(big, (32 + i * (16 * scale + 32), 32))
        os.makedirs(PREVIEW, exist_ok=True)
        sheet.save(os.path.join(PREVIEW, 'boss_medals_preview.png'))
        print(f'wrote {PREVIEW}/boss_medals_preview.png')


if __name__ == '__main__':
    main()
