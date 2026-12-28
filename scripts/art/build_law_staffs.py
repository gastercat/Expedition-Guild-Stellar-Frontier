"""The Arcanist's staffs of Ch3, 星律, and Ch4, after pictures by Rei
(.claude/art-briefs/arcanist_staff/ch3_star.webp, ch4_thunder.webp: 雷律) and rena
(rena_staffs/ch4_fire.webp, ch4_ice.webp with the sides of ch4_ice_options.webp C), 2026-12-28. Needs numpy and Pillow.

    python3 scripts/art/build_law_staffs.py <folder> [--ship]

One staff, and what stands beside its head: LAWS has for each its colours, its
two sides (bare: they stand where the dial has its diamonds), and what is in its
blade.

One unit is ten pixels of the picture and y = 0 is the lower end, as 啟明.

- staff:          all that stands still, with the dial round the head
- crystal:        the star of eight points
- ring_a, ring_b: turn round it, drawn about their own middle
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import BLUE, COLOURS, LIGHT, LILAC, blade_file, cracks, finish, gleam, icon, jewel, keel, laurel, many_star, opened, pane, prism, sheet, ship, tube
from build_broken_staff import beam, blade as leaf, star, turn, wedge
from build_daystar_staff import paints, ring
from obj_model import Mesh, ry

HAND, BADGE, HEAD = 26.5, 76, 86.7
ROOT, CIRCLE = 85, 98.5
SHAPE = (0, 0, 0, 0), (7, 5.6, 2.6, .95), (10.5, 8.8, 3, 1.1), (15.5, 6, 3.1, 1.1), (56, 4.8, 2.6, .9), (68.5, 0, 0, 0)


def twice(m, side):
    """A right side, and the same on the left."""
    m.faces += side.faces + [(p * [-1, 1, 1], n * [-1, 1, 1], mat) for p, n, mat in side.faces]


def collar(m, y0, y1, r, thin):
    """Gold that comes to an edge in the middle, eight-sided."""
    y = (y0 + y1) / 2
    turn(m, [(0, y0), (thin, y0), (r, y - .2), (r, y + .2), (thin, y1), (0, y1)], 'gold')


def ivory_horns():
    m, y = Mesh(), BADGE
    beam(m, (4, y - 1.2), (6.6, y - .4), 2, 1.8, -1, 1, 'gold', .1)
    m.solid([(5.6, y + .6, -.8), (6.4, y - 1.6, -.8), (8.6, y + 1.2, -.8), (7.2, y + 2.4, -.8), (5.6, y + .6, .8), (6.4, y - 1.6, .8), (8.6, y + 1.2, .8), (7.2, y + 2.4, .8)], 'gold')
    keel(m, [(6.4, y + 1.5), (8.4, y + 4), (13.9, y + 7.6)], [(7.2, y + .9), (9.6, y + 3.4), (13.9, y + 7.6)], [(8, y + .2), (11.2, y + 3), (13.9, y + 7.6)], .5, .6, 'ivory')
    return m


def bolts():
    m, y = Mesh(), BADGE
    beam(m, (4, y - .8), (7.6, y + .3), 1.5, 1.3, -.7, .7, 'gold', .1)
    for part in ([(16, y + 11.3), (6.6, y + 3), (11.2, y + 4)], [(5.2, y - 3.4), (14.2, y + 4.2), (9.4, y + 3.1)]):
        prism(m, part, .6, 'gold')
        prism(m, part, .85, 'gem', .42)
    prism(m, [(7, y + 2.9), (10, y + 1.6), (13.4, y + 4.3), (10.6, y + 5)], .5, 'gold')
    return m


def flames():
    """A crescent that bends inwards, a red stone in it, and a small curl: no more fire than that."""
    m = Mesh()
    leaf(m, (2.2, 72.3), (12.2, 88.8), -.32, 4.4, 0, ((1, 'gold'),), .9, 12)
    leaf(m, (6.6, 73.4), (12, 84.6), -.33, 2.7, .55, ((1, 'gem'),), .75, 9)
    leaf(m, (6.6, 73.4), (12, 84.6), -.33, 2.7, -.55, ((1, 'gem'),), .75, 9)
    leaf(m, (4.4, 73), (7.4, 80.4), -.3, 1.7, 0, ((1, 'gold'),), .75, 7)
    return m


def ice_blades():
    """A kite of ice on each side that hangs outwards, framed in gold and open in the middle."""
    m = Mesh()
    beam(m, (4, 75.2), (7.4, 75.6), 1.5, 1.2, -.7, .7, 'gold', .1)
    rim = [np.array(p, float) for p in ((5.9, 78), (13.6, 73.6), (19.4, 58.4), (7.4, 68.6))]
    hole = [np.array(p, float) for p in ((9.9, 72), (12.3, 70.4), (13.1, 66.4), (10.1, 68.3))]
    for a, b, c, d, pair in zip(rim, rim[1:] + rim[:1], hole[1:] + hole[:1], hole, (('g_light', 'g_mid'), ('g_mid', 'g_deep'), ('g_deep', 'g_mid'), ('g_light', 'g_deep'))):
        p, q = a * .5 + d * .5, b * .5 + c * .5                              # the ridge between the outer and the inner edge
        for side in (1, -1):
            for (e, ez), (f, fz), (g, gz), (h, hz), mat in (((a, .35), (b, .35), (q, 1.15), (p, 1.15), pair[0]), ((p, 1.15), (q, 1.15), (c, .35), (d, .35), pair[1])):
                k = np.array([(*e, side * ez), (*f, side * fz), (*g, side * gz), (*h, side * hz)])
                n = np.cross(k[1] - k[0], k[3] - k[0])
                m.quad(k, n / np.linalg.norm(n) * (1 if n[2] * side > 0 else -1), mat)
        beam(m, a, b, .85, .85, -.62, .62, 'gold', .3)
        beam(m, d, c, .5, .5, -.55, .55, 'gold', .15)
    return m


VIOLET = {'g_deep': (104, 58, 236), 'g_mid': (142, 92, 255), 'g_light': (206, 178, 255)}
STAR = {'g_deep': (74, 82, 232), 'g_mid': (112, 124, 255), 'g_light': (184, 196, 255)}
BOLT = [[(0, 12), (-1.6, 16), (-1, 18), (-3.4, 22), (-2.8, 25), (-4.6, 29)], [(0, 14), (1.8, 17.5), (1.2, 20), (3.8, 24)], [(0, 27), (1.4, 31), (.9, 33.5), (3.6, 39), (3, 42), (4.4, 46)],
        [(0, 34), (-1.8, 38), (-1.2, 40.5), (-3.8, 45), (-3.2, 48)], [(0, 47), (1.6, 51), (1, 53), (2.8, 57)], [(0, 50), (-1.4, 54), (-2.2, 58)]]
EMBER = {'g_deep': (222, 50, 10), 'g_mid': (255, 104, 24), 'g_light': (255, 190, 96)}
FROST = {'g_deep': (56, 164, 232), 'g_mid': (112, 208, 255), 'g_light': (208, 244, 255)}
WARM = {BLUE: ((255, 250, 226), (255, 176, 52)), LILAC: ((255, 240, 206), (255, 120, 40))}
COLD = {BLUE: ((250, 254, 255), (110, 210, 255)), LILAC: ((246, 252, 255), (160, 220, 255))}
curve = lambda s, y0, y1, w, turns, start: [(s * (w * (.55 + .45 * sin(start + turns * t / 6))), y0 + (y1 - y0) * t / 24) for t in range(25)]
LICKS = [curve(s, a, b, w, t, c) for s in (1, -1) for a, b, w, t, c in ((10, 34, 3.6, 1.5, 1), (22, 48, 3.2, 1.6, 3.6), (38, 62, 2.8, 1.5, .6))]
RIME = [[(s * .6, y), (s * 2.4, y + 3.2), (s * 4.6, y + 4.6)] for s in (1, -1) for y in range(12, 54, 6)]
LAWS = {
    'fire_law': {'sides': flames, 'glass': EMBER, 'gem': (214, 34, 16), 'line': 'gild', 'dial': 'gem', 'light': (BLUE, LILAC), 'core': WARM, 'white': (255, 232, 180),
                 'paint': dict(body=(226, 62, 14), left=(255, 128, 30), right=(255, 128, 30), pale_=(255, 232, 170), extra=cracks(LICKS, .14, (255, 176, 70)))},
    'ice_law': {'sides': ice_blades, 'glass': FROST, 'gem': (40, 170, 236), 'line': 'core', 'dial': 'gem', 'badge': 'gem', 'bare': True, 'light': (BLUE, LILAC), 'core': COLD, 'white': (240, 252, 255),
                'paint': dict(body=(64, 176, 226), left=(140, 220, 250), right=(140, 220, 250), pale_=(244, 253, 255), extra=cracks(RIME, .12, (226, 250, 255)))},
    'star_law': {'sides': ivory_horns, 'glass': STAR, 'gem': (54, 60, 206), 'line': 'gild', 'dial': 'gold', 'light': (BLUE, LILAC),
                 'paint': dict(body=(94, 98, 240), left=(196, 140, 255), right=(168, 150, 255))},
    'thunder_law': {'sides': bolts, 'glass': VIOLET, 'gem': (112, 48, 224), 'line': 'core', 'dial': 'gem', 'light': (LILAC, BLUE),
                    'paint': dict(body=(104, 66, 238), left=(150, 104, 255), right=(110, 170, 255), extra=cracks(BOLT))},
}


def staff(law):
    m, y = Mesh(), BADGE
    # the lower end: a kite with a stone, a crown of points over it
    turn(m, [(0, 0), (2.9, 7.3), (1.7, 10.8), (0, 10.8)], 'gold', 4)
    for k in (0, 1):
        jewel(m, 0, 7.1, 2.9, 1.5, 2.85, .5, 'gold', 'gem', ry(k * 90))
    collar(m, 10, 13.6, 2.85, 1.7)
    for k in (0, 1):
        jewel(m, 0, 12, 2.6, 1.35, 2.5, .6, None, 'gold', ry(k * 90))
    tube(m, 13, 19.4, 1.75)
    # the grip
    collar(m, 18.8, 21.2, 2.5, 1.9)
    turn(m, [(0, 20.8), (1.6, 20.8), (1.6, 32.4), (0, 32.4)], 'leather')
    for k in range(32):
        at = [(sin(a) * r, 21.3 + 9.4 * j / 32 + dy, cos(a) * r) for r in (1.5, 1.84) for j, dy in ((k, 0), (k + 1, 0), (k + 1, 1.9), (k, 1.9)) for a in (2 * pi * j / 8,)]
        if max(p[1] for p in at) < 32.2:
            m.solid(at, 'leather')
    collar(m, 31.8, 34, 2.5, 1.9)
    turn(m, [(1.6, 33.8), (1.6, 34.9)], 'navy')
    collar(m, 34.6, 36.8, 2.5, 1.9)
    tube(m, 36.4, 68, 1.75)
    for side in (0, 180):
        Q = ry(side)
        for a, b in ((13.6, 18.8), (37.4, 66)):
            m.box((-.2, a, 1.68), (.2, b, 1.92), law['line'], Q)
        for a, b, c in ((35.7, 1.9, 2), (47, 1.15, 1.7), (58.7, 1.15, 1.7), (19.4, 2, 2)):
            k = Mesh()
            jewel(k, 0, a, b, .95, c, .55, None, 'gold')
            m.faces += [(p @ Q.T, Q @ n, mat) for p, n, mat in k.faces if n[2] > 0]
    # the neck, with a stone
    collar(m, 66.6, 70, 3.1, 2)
    jewel(m, 0, 67.8, 3.6, 1.7, 2.75, .8, 'gold', 'gem')
    turn(m, [(1.7, 69.8), (1.7, 71)], 'navy')
    collar(m, 70.6, 73, 3.1, 2.1)
    # the badge is open: a bow, the laurel, a star that hangs between them
    wedge(m, (0, y), 20, 160, 3.9, 4.8, 1, 'gold', 8)
    for s in (1, -1):
        beam(m, (s * 1.4, 72.6), (s * 4.3, y - .6), 1, .9, -.8, .8, 'gold', .1)
    star(m, 0, y, 3.1, 2.4, .35, .75, law.get('badge', 'gold'), waist=.25)
    m.box((-.3, 72.6, -.3), (.3, y, .3), 'gold')
    laurel(m, y, 3.9, 1.2)
    twice(m, law['sides']())
    # the dial: dashes, and a diamond at the top and on both sides
    for k in range(30):
        a = 12 * k + 3.5
        if not any(abs((a + 2.5 - b + 180) % 360 - 180) < 13 for b in (0, 90, 180)) and not 236 < a < 300:
            wedge(m, (0, HEAD), a, a + (7.5 if k % 3 else 4), 9.9, 10.35, .22, 'gold')
    for x, y_, high, wide in ((0, HEAD + 10.6, 2.2, 1.2), (11, HEAD, 1.35, 2.2), (-11, HEAD, 1.35, 2.2))[:1 if law.get('bare') else 3]:
        m.lathe([(0, -high), (wide * .72, 0), (0, high)], law['dial'], 4, (x, y_, 0), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])) if not x else prism_diamond(m, x, y_, high, wide, law['dial'])
        if x:
            m.box((min(x, x - np.sign(x) * 4.2), HEAD - .12, -.12), (max(x, x - np.sign(x) * 4.2), HEAD + .12, .12), 'gold')
    return m


def prism_diamond(m, x, y, high, wide, mat):
    """An octahedron, longer sideways than upwards."""
    tips = [np.array(t, float) for t in ((wide, 0, 0), (0, high, 0), (-wide, 0, 0), (0, -high, 0))]
    for a, b in zip(tips, tips[1:] + tips[:1]):
        for side in (1, -1):
            p = np.array([a, b, (0, 0, side * high * .9), (0, 0, side * high * .9)])
            n = np.cross(p[1] - p[0], p[2] - p[0])
            m.quad(p + (x, y, 0), n / np.linalg.norm(n) * (1 if n @ (a + b + p[2]) > 0 else -1), mat)


def crystal():
    m = Mesh()
    many_star(m, 0, HEAD, [(90, 8), (270, 8.2), (0, 6.3), (180, 6.3), (45, 5), (135, 5), (225, 5), (315, 5)], 3.2, 2.1, ('g_mid', 'g_deep'))
    star(m, 0, HEAD, 5.4, 4.1, 0, .5, 'core', waist=.09)
    return m


def main(out):
    ring_a, lean_a = ring(10, 1.15, .75, (33, 69), 16)
    ring_b, lean_b = ring(9.6, 1, .6, (-31, 70), 16)
    ring_a.lathe([(0, -1), (.65, -.65), (.95, 0), (.65, .65), (0, 1)], 'bead', 8, (9.6 * cos(radians(24)), 9.6 * sin(radians(24)), 0))
    paint, at = paints(), np.array([0, HEAD, 0])
    for name, law in LAWS.items():
        to = out / name
        shot, made = finish(to, name, {'staff': staff(law), 'crystal': crystal(), 'ring_a': ring_a, 'ring_b': ring_b}, HAND, law['glass'], gleam(HEAD, law['light'], .75),
                            {'ring_a': (lean_a, at), 'ring_b': (lean_b, at)}, {**COLOURS, 'gem': law['gem'], 'gold': (222, 156, 62)}, law.get('core', LIGHT), 'build_law_staffs.py', .7, law.get('white', (236, 240, 255)))
        glass = pane(SHAPE, wide=19, **law['paint'])
        blade = opened(SHAPE, glass, paint['circle'], ROOT, CIRCLE, 19)
        sheet(to / 'front.png', (1700, 1100), shot, (0, 0, 2, 10.6, (600, 1100), (0, 50, 0)), (600, -22, 12, 24, (560, 1100), (0, 82, 0)), (1160, -22, 12, 6.8, (540, 1100), (0, 78, 0), blade(1)))
        sheet(to / 'close.png', (1500, 900), shot, (0, -20, 8, 36, (500, 900), (0, 9, 0)), (500, -20, 8, 36, (500, 900), (0, 68, 0)), (1000, 80, 8, 26, (500, 900), (0, 82, 0)))
        icon(shot, to / 'icon.png', 78)
        ship(to, name, made, blade_file(to, name, glass))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
