"""Draws the 16x16 texture for 星輝幣 (egsf:star_coin).

Usage, from the repo root:
  python3 -I scripts/art/build_star_coin.py [preview dir]

A placeholder drawn in code (2026-12-10): a gold coin with a raised rim and a
four-pointed star in pale starlight blue. Replace the PNG with GPT art later
if the Project Maintainer wants; then retire this script."""
import os, sys
from PIL import Image

OUT = 'kubejs/assets/egsf/textures/item/star_coin.png'
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None

OUTLINE = (74, 46, 18, 255)
RIM_DARK = (176, 116, 32, 255)
RIM_LIGHT = (255, 214, 92, 255)
FACE = (232, 172, 56, 255)
FACE_SHADE = (204, 142, 44, 255)
STAR = (196, 232, 255, 255)
STAR_CORE = (255, 255, 255, 255)

img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
px = img.load()
c = 7.5
for y in range(16):
    for x in range(16):
        d = ((x - c) ** 2 + (y - c) ** 2) ** 0.5
        if d > 7.4:
            continue
        if d > 6.6:
            px[x, y] = OUTLINE
        elif d > 5.4:
            # rim: lit from the top left
            px[x, y] = RIM_LIGHT if (x + y) < 15 else RIM_DARK
        else:
            px[x, y] = FACE if (x + y) < 17 else FACE_SHADE

# four-pointed star on the face
star = [(7, 3), (8, 3), (7, 4), (8, 4), (7, 11), (8, 11), (7, 12), (8, 12),
        (3, 7), (3, 8), (4, 7), (4, 8), (11, 7), (11, 8), (12, 7), (12, 8)]
for y in range(5, 11):
    for x in range(5, 11):
        if abs(x - c) + abs(y - c) <= 3.5:
            star.append((x, y))
for x, y in star:
    px[x, y] = STAR
for x, y in [(7, 7), (8, 7), (7, 8), (8, 8)]:
    px[x, y] = STAR_CORE

img.save(OUT)
if PREVIEW:
    img.resize((256, 256), Image.NEAREST).save(os.path.join(PREVIEW, 'star_coin_preview.png'))
print('wrote', OUT)
