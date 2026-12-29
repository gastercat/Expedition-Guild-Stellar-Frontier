#!/usr/bin/env python3
"""The light on the floor that shows which way the monsters will come (Ch7, the outpost).

    python3 scripts/art/build_route.py

Writes kubejs/assets/egsf/textures/effect/outpost_route.png: one piece of the strip, which
kubejs/client_scripts/eg_moon_defence.js lays end to end and lets flow. White on nothing; the
script gives it its colour. An arrow that points to the end of the piece (up), between two
thin rails. The piece joins itself above and below.
"""
import os

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kubejs/assets/egsf/textures/effect/outpost_route.png")
W, H, FINE = 32, 32, 4


def light(x, y):
    """How bright the point is; x from -1 to 1 across, y from 0 (end) to 1 (start)."""
    rail = max(0.0, 1 - abs(abs(x) - .9) / .07)
    arrow = 0.0
    if abs(x) < .66:
        behind = y - .22 - abs(x) * .5                         # how far behind the edge of the arrow
        arrow = 1.0 if 0 <= behind < .17 else max(0.0, .5 * (1 - (behind - .17) / .3)) if behind >= .17 else 0.0
    return min(1.0, max(rail * .75, arrow, .1 if abs(x) < .9 else 0))


def main():
    picture = Image.new("RGBA", (W, H))
    for x in range(W):
        for y in range(H):
            total = sum(light(((x + (i + .5) / FINE) / W) * 2 - 1, (y + (k + .5) / FINE) / H) for i in range(FINE) for k in range(FINE))
            picture.putpixel((x, y), (255, 255, 255, round(255 * total / FINE ** 2)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    picture.save(OUT)


if __name__ == "__main__":
    main()
