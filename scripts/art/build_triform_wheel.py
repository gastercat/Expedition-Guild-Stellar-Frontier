"""Draws the ring of the transform wheel (kubejs/client_scripts/
eg_vanguard_forms_wheel.js).

  python3 scripts/art/build_triform_wheel.py [forms]

One row of square frames: the plain ring, then the light for each part, the
first part at the top and the rest clockwise. Dark plate, gold rim and cyan
light, like the weapon.
"""
import math
import sys

import numpy as np
from PIL import Image

SIZE, INNER, OUTER, GAP = 160, 32, 76, 1.2
OUT = 'kubejs/assets/egsf/textures/gui/triform_wheel_{}.png'   # by number of parts


def main(forms):
    y, x = np.mgrid[0:SIZE, 0:SIZE] - (SIZE - 1) / 2
    r = np.hypot(x, y)
    angle = (np.degrees(np.arctan2(x, -y)) + 180 / forms) % 360      # 0 starts the first part
    edge = np.minimum(angle % (360 / forms), -angle % (360 / forms))
    side = r * np.sin(np.radians(np.minimum(edge, 90)))              # distance to the gap's middle
    plate = (r >= INNER) & (r <= OUTER) & (side > GAP)
    rim = plate & ((r < INNER + 1.5) | (r > OUTER - 2) | (side < GAP + 1))
    frames = [np.zeros((SIZE, SIZE, 4), np.uint8) for _ in range(forms + 1)]
    shade = (r - INNER) / (OUTER - INNER)
    frames[0][plate] = np.stack([24 + 14 * shade, 22 + 12 * shade, 40 + 20 * shade, np.full_like(r, 205)], -1)[plate]
    frames[0][rim] = (196, 150, 78, 235)
    for i in range(forms):
        own = plate & (angle // (360 / forms) == i)
        frames[i + 1][own] = np.stack([60 + 0 * r, 170 + 40 * shade, 210 + 25 * shade, 60 + 90 * shade ** 2], -1)[own]
        frames[i + 1][own & rim] = (150, 240, 250, 255)
    Image.fromarray(np.hstack(frames)).save(OUT.format(forms))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
