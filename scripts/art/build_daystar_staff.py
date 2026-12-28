"""The Arcanist's staff of Ch2, 啟明, and the 元素刃 that comes out of it, after
a picture by Rei (.claude/art-briefs/arcanist_staff/first_light_metal.webp,
2026-12-28). Needs numpy and Pillow.

    python3 scripts/art/build_daystar_staff.py <folder> [--ship]

Writes daystar, daystar_glass and daystar_light (.obj/.mtl/.png), the icon, the
paint of the light and previews; with --ship also what the game loads, in
kubejs/assets/egsf. How it moves: kubejs/client_scripts/eg_arcanist_staff_model.js.

One unit is ten pixels of the picture and y = 0 is the lower end; the whole
staff is 97 units, the hand is at HAND.

The staff stays as it is when it becomes the blade (Yoi, 2026-12-28): a magic
circle opens round its head, and the blade unfolds from there.

- shaft:           everything below the head
- guard:           the badge with its laurel, and the two horns
- crystal, ring_a, ring_b: drawn where they are (rings: about the origin)
- blade:           not a model. The client script draws SHAPE with the paint of
                   pane(), because it is stretched, and must be as bright from every side

What is made of light has no shade and no dark rim: it fades to nothing (Yoi,
2026-12-28). Its pictures are rena's (light_fx, beside Rei's).
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import FACETS, finish, gleam, icon, keel, laurel, opened, pane, sheet, ship, tube
from build_broken_staff import band, beam, mirrored, star, turn, wedge
from obj_model import Mesh, rx, ry, rz

HAND, NECK, BADGE, CRYSTAL = 26, 74, 77, 88.6
ROOT, CIRCLE = 86, 97              # where the blade begins, and the circle it comes through
LONG = 68                          # of the blade
GLASS = {'g_deep': (70, 84, 236), 'g_mid': (108, 128, 255), 'g_light': (176, 192, 255)}
# the blade: height, half its width, half of the flat in the middle, half as thick
SHAPE = (0, 0, 0, 0), (7, 4.2, 2.4, .95), (9.4, 3.6, 2.4, 1), (13, 6.1, 2.6, 1.1), (15.2, 4.9, 2.6, 1.1), (56, 3.9, 2.1, .9), (LONG, 0, 0, 0)


def shaft():
    m = Mesh()
    # the lower end: a long point under a wide one, as on both pictures
    turn(m, [(0, 0), (3.5, 6.8), (1.7, 10.6), (0, 10.6)], 'gold', 4)
    turn(m, [(0, 4), (2.1, 9.6), (2.3, 11), (1.6, 12.4), (0, 12.4)], 'gold')
    tube(m, 12, 18.4)
    band(m, 18, 20, 2.05)
    # the grip: leather, bound slantwise
    turn(m, [(0, 19.6), (1.55, 19.6), (1.55, 32), (0, 32)], 'leather')
    rounds, step = 4, 8
    for k in range(rounds * step):
        at = [(sin(a) * r, 20.2 + 9.8 * j / (rounds * step) + dy, cos(a) * r) for r in (1.45, 1.8) for j, dy in ((k, 0), (k + 1, 0), (k + 1, 1.9), (k, 1.9)) for a in (2 * pi * j / step,)]
        m.solid(at, 'leather')
    band(m, 31.6, 33.4, 2.05)
    # the neck
    turn(m, [(0, 66.6), (1.7, 68.6), (2.3, 69), (2.3, 70.4), (1.8, 70.9), (0, 70.9)], 'gold')
    turn(m, [(1.6, 70.4), (1.6, 71.8)], 'navy')
    turn(m, [(0, 71.2), (2.2, 71.2), (3, 72.1), (3, 73.1), (2.3, NECK), (0, NECK)], 'gold')
    return upper(m)


def upper(m):
    """The length between the grip and the neck."""
    turn(m, [(0, 33.2), (1.9, 33.6), (1.9, 34.8), (1.4, 35.3), (0, 35.3)], 'gold')
    tube(m, 35, 68.8)
    for k in range(2):
        Q = ry(k * 180)
        m.box((-.13, 37, 1.45), (.13, 67, 1.62), 'gild', Q)
        for y in (46.7, 58):
            m.solid([Q @ np.array(p) for p in ((-.85, y, 1.4), (0, y - 1.1, 1.4), (.85, y, 1.4), (0, y + 1.1, 1.4), (-.2, y, 2.1), (0, y - .25, 2.1), (.2, y, 2.1), (0, y + .25, 2.1))], 'gold')
    return m


def horn():
    """The right one: an elbow of gold and an ivory point."""
    m, y = Mesh(), BADGE
    beam(m, (3, y - 1.3), (6.2, y - .4), 2.3, 1.9, -1.15, 1.15, 'gold', .1)
    keel(m, [(5.2, y - 1.6), (5.1, y + 1.8), (6.2, y + 3.3)], [(6.2, y - .8), (6.3, y + 1.5), (6.9, y + 2.6)], [(6.9, y - 1.4), (7.4, y + .6), (8, y + 1.7)], .8, .55, 'gold')
    m.solid([(5.1, y + 1.7, -.8), (6.2, y + 3.4, -.8), (8.1, y + 1.7, -.8), (7.3, y + .5, -.8), (5.1, y + 1.7, .8), (6.2, y + 3.4, .8), (8.1, y + 1.7, .8), (7.3, y + .5, .8)], 'gold')
    keel(m, [(5.9, y + 2.4), (6.6, y + 5), (12.4, y + 9.2)], [(6.8, y + 2.2), (8.5, y + 4.9), (12.4, y + 9.2)], [(7.8, y + 1.7), (10.5, y + 4.9), (12.4, y + 9.2)], .45, .6, 'ivory')
    return m


def guard():
    m, y = Mesh(), BADGE
    m.lathe([(0, -1.45), (3.4, -1.45), (3.8, -1), (3.8, 1), (3.4, 1.45), (0, 1.45)], 'navy', 12, (0, y, 0))
    wedge(m, (0, y), 28, 152, 3.7, 4.7, 1.25, 'gold', 7)
    turn(m, [(0, y - 4.4), (1.9, y - 4.1), (2.1, y - 3.2), (0, y - 2.4)], 'gold')
    star(m, 0, y, 2.9, 2.2, 1.4, .8, 'gold', waist=.26)
    laurel(m, y)
    h = horn()
    m.faces += h.faces + mirrored(h).faces
    return m


def crystal():
    m, y = Mesh(), CRYSTAL
    turn(m, [(0, y - 8.8), (3.1, y + .4), (0, y + 8)], FACETS, 6)
    turn(m, [(0, y - 6), (.42, y), (0, y + 5.4)], 'core', 4)
    return m


def ring(r, w, z, tilt, n=26):
    """Drawn about the origin; tilt leans it out of the picture's plane."""
    m = Mesh()
    wedge(m, (0, 0), 0, 360, r - w, r, z, 'gold', n)
    return m, rz(tilt[0]) @ rx(tilt[1])


def blue(picture, edge=(128, 140, 255), heart=(246, 246, 255)):
    """A gold picture by rena in other colours, those of the blade: warm white becomes ice, amber azure."""
    warm, amber = np.array([255, 246, 216.]), np.array([255, 184, 41.])
    k = np.clip((picture[..., :3] - amber) @ (warm - amber) / ((warm - amber) ** 2).sum(), 0, 1)[..., None]
    return np.dstack([np.array(edge) * (1 - k) + np.array(heart) * k, picture[..., 3]]).astype('uint8')


def paints():
    """What the scripts draw light with: four pictures by rena (2026-12-28), one of
    them in blue as well, two in white for the scripts to tint, and the blade."""
    from PIL import Image
    home = Path(__file__).parents[2] / '.claude/art-briefs/arcanist_staff/light_fx'
    out = {n: np.asarray(Image.open(home / f'{n}.png').convert('RGBA')) for n in ('star', 'flare', 'ring', 'circle')}
    white = {f'{n}_white': blue(out[n], (214, 214, 214), (255, 255, 255)) for n in ('ring', 'flare')}
    return {**out, 'star_blue': blue(out['star']), **white, 'blade': pane(SHAPE)}


def main(out):
    from PIL import Image
    ring_a, lean_a = ring(10, 1.5, .8, (-50, 71), 14)
    ring_b, lean_b = ring(10.8, .95, .5, (22, 74), 20)
    ring_b.lathe([(0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1)], 'bead', 8, (10.4 * cos(radians(18)), 10.4 * sin(radians(18)), 0))
    at = np.array([0, CRYSTAL, 0])
    shot, made = finish(out, 'daystar', {'shaft': shaft(), 'guard': guard(), 'crystal': crystal(), 'ring_a': ring_a, 'ring_b': ring_b},
                        HAND, GLASS, gleam(CRYSTAL), {'ring_a': (lean_a, at), 'ring_b': (lean_b, at)})
    paint = paints()
    for n, k in paint.items():
        Image.fromarray(k).save(out / f'{n}.png')

    out_ = opened(SHAPE, paint['blade'], paint['circle'], ROOT, CIRCLE)
    day = 112, 146, 176
    sheet(out / 'front.png', (1500, 1100), shot, (0, 0, 4, 10.6, (400, 1100), (0, 49, 0)), (400, -25, 14, 6.6, (550, 1100), (0, 78, 0), out_(1)), (950, -25, 14, 13, (550, 1100), (0, 108, 0), out_(1.4)))
    sheet(out / 'held.png', (1500, 1000), shot, (0, -35, 8, 7.2, (500, 1000), (6, 42, 0), (), day, True), (500, -35, 12, 4.6, (500, 1000), (6, 80, 0), out_(1.6), day, True), (1000, -35, 12, 4.6, (500, 1000), (6, 80, 0), out_(1.6), (12, 14, 30), True))
    icon(shot, out / 'icon.png')
    ship(out, 'daystar', made, {f'textures/effect/starmark/{n}.png': (out / f'{n}.png').read_bytes() for n in paint})


if __name__ == '__main__':
    main(Path(sys.argv[1]))
