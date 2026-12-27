"""The fire at the muzzle of the guild's issue guns, one picture each.

    python3 scripts/art/gun_flash.py [preview.png]

TaCZ shows the picture for a twentieth of a second, turned at random, twice
(MuzzleFlashRender): once half transparent, once half as large and added to what
is behind it. The second ignores transparency, so whatever is not lit has to be
black, not just clear.

The colour is the gun's own: powder is gold, steam amber, the stone teal, the
spark blue, the ray violet, and so is the lightning of 霆鳴 and 天罰. Always the guild's star in the middle.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / 'tacz/egsf_armory/assets/egsf/textures/flash'
SIZE = 160
y, x = (np.mgrid[:SIZE, :SIZE] + .5) / SIZE * 2 - 1
far, angle = np.hypot(x, y), np.arctan2(y, x)


def ray(at, length, width, power=1.6):
    """A tongue of fire from the middle: angle in degrees, thinner to its tip."""
    a = np.radians(at)
    along, off = x * np.cos(a) + y * np.sin(a), np.abs(-x * np.sin(a) + y * np.cos(a))
    f = np.clip(1 - along / length, 0, 1) * (along > -.04)
    return f ** .8 * np.exp(-(off / (width * np.maximum(f, .02) ** power + .004)) ** 2)


def star(length, width, turn=0, points=4):
    return np.max([ray(turn + k * 360 / points, length, width, 2.4) for k in range(points)], 0)


def ring(r, width, gaps=0, turn=0):
    out = np.exp(-((far - r) / width) ** 2)
    return out * np.clip(.55 + np.cos(angle * gaps + turn) * 1.4, 0, 1) if gaps else out


def ball(r, power=1.5):
    return np.clip(1 - far / r, 0, 1) ** power


def sparks(n, seed, near=.35, out=.9, size=.02):
    rng = np.random.default_rng(seed)
    s = np.zeros_like(x)
    for _ in range(n):
        a, r, k = rng.uniform(0, 2 * np.pi), rng.uniform(near, out), size * rng.uniform(.6, 1.5)
        s = np.maximum(s, np.exp(-(((x - r * np.cos(a)) ** 2 + (y - r * np.sin(a)) ** 2) / k ** 2)) * (1.15 - r))
    return s


def smoke(seed, rough=5):
    """Uneven, so that no tongue is like the next."""
    rng = np.random.default_rng(seed)
    a = sum(np.cos(angle * k + rng.uniform(0, 6)) * rng.uniform(.3, 1) / k ** .5 for k in range(2, 2 + rough))
    return 1 + .3 * a / np.abs(a).max()


def fire(name):
    """(strength of the outer colour, strength of the inner light)"""
    if name == 'setting_out':                               # powder: a round burst, sparks
        return ball(.62 , 1.1) * smoke(1) * .8 + star(.95, .09) + sparks(16, 1), ball(.3) + star(.6, .05)
    if name == 'gale':                                      # steam: slim, swept round, soon forgotten
        swirl = np.max([ray(k * 72 + 26 * 1.0, .82, .075) for k in range(5)], 0) * (.75 + .25 * np.cos(angle * 5 + far * 9))
        return swirl + ball(.44, 1.2) * smoke(2) * .7 + sparks(7, 2, size=.014), ball(.24) + star(.46, .04, 45)
    if name == 'resound':                                   # a blow: a wave runs ahead of it
        return ball(.72, 1) * smoke(3, 7) * .85 + np.max([ray(k * 45 + 8, .98 if k % 2 == 0 else .72, .1) for k in range(8)], 0) + ring(.8, .035, 4, 1) * .55 + sparks(22, 3, size=.024), ball(.38) + star(.72, .07, 8)
    if name == 'vigil':                                     # a spark: a clean star
        return star(.98, .075) + star(.5, .05, 45) * .8 + ball(.42, 1.3) * .7 + ring(.52, .018, 4) * .45, ball(.22) + star(.66, .035)
    if name == 'thunder':                                   # lightning: crooked arms, each its own length
        crooked = lambda at, long, seed: np.max([ray(at + 9 * np.sin(k * 2.4 + seed), long * (1 - .16 * k), .05) for k in range(4)], 0)
        return np.max([crooked(k * 60 + 14 * np.sin(k * 5.1), (.98, .7, .88, .62, .94, .76)[k], k) for k in range(6)], 0) * 1.1 + ball(.46, 1.2) * smoke(5, 6) * .8 + sparks(12, 6, size=.016), ball(.26) + star(.6, .04, 20)
    return star(1.0, .06) + star(.74, .05, 45) + star(.5, .03, 22.5, 8) * .7 + ring(.6, .016, 8) * .5 + ring(.42, .014, 4, 2) * .5 + ball(.4, 1.3) * .6, ball(.24) + star(.76, .028)


COLOURS = {      # rim, body, core
    'setting_out': ((214, 84, 18), (255, 176, 64), (255, 246, 214)), 'gale': ((196, 74, 14), (255, 158, 54), (255, 240, 204)), 'resound': ((14, 132, 138), (74, 232, 218), (246, 255, 244)),
    'vigil': ((24, 84, 214), (96, 190, 255), (240, 251, 255)), 'equipoise': ((84, 30, 200), (176, 112, 255), (246, 238, 255)),
    'thunder': ((96, 26, 214), (184, 104, 255), (250, 238, 255))}


def picture(name):
    outer, inner = (np.clip(s, 0, 1) for s in fire(name))
    edge = np.clip((1 - far) / .08, 0, 1)
    outer, inner = outer * edge, inner * edge
    rim, body, core = (np.array(c, float) for c in COLOURS[name])
    s = outer[..., None]
    art = rim * np.clip(s * 2.2, 0, 1) * (1 - s) + body * s
    art = art + (core - art) * np.clip(inner * 1.25, 0, 1)[..., None]
    alpha = np.clip(np.maximum(outer ** 1.7 * 1.6, inner), 0, 1) * 255
    return Image.fromarray(np.dstack([np.where(alpha[..., None] < 6, 0, art), np.where(alpha < 6, 0, alpha)]).clip(0, 255).astype('uint8'))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = Image.new('RGB', (SIZE * 12, SIZE * 2), (120, 160, 200))
    sheet.paste((30, 34, 44), (0, SIZE, SIZE * 12, SIZE * 2))
    for i, name in enumerate(COLOURS):
        p = picture(name)
        p.save(OUT / f'{name}.png', optimize=True)
        big = p.resize((SIZE * 2, SIZE * 2), Image.LANCZOS)
        sheet.paste(big, (i * SIZE * 2, 0), big)
    if len(sys.argv) > 1:
        sheet.save(sys.argv[1])


if __name__ == '__main__':
    main()
