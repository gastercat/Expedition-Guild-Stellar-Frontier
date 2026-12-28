"""The Arcanist's first staff, 初光 (Ch1), after a picture by Rei
(.claude/art-briefs/arcanist_staff/first_light_staff.webp, 2026-12-28). Needs
numpy and Pillow.

    python3 scripts/art/build_first_light_staff.py <folder> [--ship]

Writes first_light, first_light_glass and first_light_light (.obj/.mtl/.png), the
icon and previews; with --ship also what the game loads, in kubejs/assets/egsf.

One unit is fifteen pixels of the picture, so that it is as large as 啟明
(build_daystar_staff.py), and y = 0 is the lower end. The hand is in the middle
of the leather.

- staff:   everything that stands still: the lower end, the shaft, the laurel,
           two ivory petals and three gold ribs that close over the crystal
- crystal: floats in there, drawn where it is
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import BLUE, COLOURS, FACETS, finish, gleam, icon, keel, sheet, ship, tube
from build_broken_staff import blade as leaf, star, turn
from obj_model import Mesh, ry

HAND, BADGE, CRYSTAL, TOP = 38.7, 74.2, 87.1, 98.9
RIBS = 180, 47, -16                # degrees round the shaft; the front stays open
GLASS = {'g_deep': (72, 132, 214), 'g_mid': (120, 176, 238), 'g_light': (196, 224, 252)}
PAINT = {**COLOURS, 'gold': (208, 158, 84), 'navy': (22, 42, 106), 'edge': (76, 102, 176), 'leather': (32, 40, 78)}


def ring(m, y0, y1, r, thin):
    """A gold band that comes to an edge in the middle."""
    y = (y0 + y1) / 2
    turn(m, [(0, y0), (thin, y0), (thin + .12, y0 + .25), (r, y - .15), (r, y + .15), (thin + .12, y1 - .25), (thin, y1), (0, y1)], 'gold')


def lower():
    m = Mesh()
    turn(m, [(0, 0), (1.02, 4.3), (.9, 6), (0, 6)], 'ivory', 4)
    turn(m, [(1.35, 3.6), (2.2, 6), (2.85, 6.5), (2.85, 7), (2.1, 7.5), (1.7, 9.4), (1.55, 10), (0, 10)], 'gold')
    for k in range(4):                                                       # a long star on each side, over the ivory
        Q, rim, top = ry(k * 90), [(0, 9.3, 1.8), (1.25, 6.7, 2.7), (0, 3.4, 1.5), (-1.25, 6.7, 2.7)], (0, 6.9, 3.35)
        for a, b in zip(rim, rim[1:] + rim[:1]):
            for p in ((a, b, top, top), (a, b, (*b[:2], 1), (*a[:2], 1))):
                p = np.array(p, float)
                n = np.cross(p[1] - p[0], p[2] - p[0])
                m.quad(p @ Q.T, Q @ (n / np.linalg.norm(n) * (1 if n @ ((np.array(a) + b) / 2 - (0, 6.7, 1)) > 0 else -1)), 'gold')
    turn(m, [(1.5, 9.8), (1.9, 10.3), (1.6, 10.6)], 'gold')
    ring(m, 10.5, 11.9, 1.95, 1.6)
    tube(m, 11.6, 32, 1.35)
    ring(m, 31.6, 33.7, 2.15, 1.65)
    # the grip: two straps that cross
    turn(m, [(0, 33.4), (1.42, 33.4), (1.42, 44.2), (0, 44.2)], 'leather')
    for way, r, count in ((-1, 1.6, 12), (1, 1.72, 26)):
        for k in range(count):
            at = [(sin(way * a) * q, 33.7 + 9.6 * j / (12 if way < 0 else 26) + dy, cos(way * a) * q) for q in (1.4, r)
                  for j, dy in ((k, 0), (k + 1, 0), (k + 1, .8 if way < 0 else 2), (k, .8 if way < 0 else 2)) for a in (2 * pi * j / 8,)]
            if max(p[1] for p in at) < 44.1:
                m.solid(at, 'leather')
    ring(m, 43.7, 45.8, 2.15, 1.65)
    tube(m, 45.6, 68.8, 1.35)
    return m


def neck(m):
    """The bell under the laurel, the blue neck, and the bowl that holds the head."""
    ring(m, 68.4, 70.2, 2.05, 1.6)
    turn(m, [(1.65, 70), (1.35, 71.2), (1.42, 71.9), (0, 71.9)], 'gold')
    tube(m, 71.5, 76.4, 1.3)
    turn(m, [(0, 75.9), (1.7, 75.9), (1.9, 76.8), (2.2, 77.1), (2.8, 77.8), (2.8, 78.1), (2.45, 78.8), (0, 78.8)], 'gold')
    for face in (1, -1):
        k = Mesh()
        star(k, 0, BADGE, 1.75, 1.45, 1.36, .5, 'gold', both=False, waist=.27)
        star(k, 0, 71.5, 1.15, .95, 1.5, .5, 'gold', both=False, waist=.42)
        for s in (1, -1):                                                    # the laurel stands free, beside the neck
            for i in range(6):
                a = radians(-68 + 21 * i)
                root = np.array([cos(a) * 2.95, sin(a) * 2.75])
                for lean, long in ((36, 1.5), (-34, 1.3)):
                    b = a + pi / 2 - radians(lean)
                    tip = root + np.array([cos(b), sin(b)]) * long
                    leaf(k, (s * root[0], BADGE + root[1]), (s * tip[0], BADGE + tip[1]), .06, .8, .35, ((1, 'gold'),), .3, 4)
        m.faces += k.turned(ry(0 if face > 0 else 180)).faces
    return m


def rib(m, angle, clasp):
    """A bow from the bowl to the top, as wide as it is deep."""
    path = [(.9, 78.4), (2.1, 80.6), (3.9, 83.6), (5, 86.4), (5.3, 88.8), (4.9, 91.2), (3.7, 93.4), (1.9, 95), (.5, 96)]
    Q = ry(angle)
    rows = []
    for i, (x, y) in enumerate(path):
        a, b = np.array(path[max(0, i - 1)]), np.array(path[min(len(path) - 1, i + 1)])
        d = (b - a) / np.linalg.norm(b - a)
        out, w = np.array([d[1], -d[0]]) * (.62 if 0 < i < 8 else .5), .72 if 0 < i < 8 else .55
        p, q = np.array([x, y]) + out, np.array([x, y]) - out
        rows.append([Q @ np.array(k) for k in ((*p, w * .62), (*p, -w * .62), (*q, -w), (*q, w))])
    for a, b in zip(rows, rows[1:]):
        m.solid(a + b, 'gold')
    for r0, r1, y0, y1, w in ((4.2, 6.3, 87.4, 88.6, 1.15), (4.05, 6.5, 88.5, 89.2, 1.35)) if clasp else ():
        m.box((r0, y0, -w), (r1, y1, w), 'gold', Q)


def petal(m):
    """The right one: ivory with a ridge, on a leaf of gold that is a little larger."""
    keel(m, [(1, 78.6), (2.5, 82.1), (5.3, 85), (8.9, 86.3)], [(1.9, 78.4), (3.7, 81.5), (6.3, 83.9), (8.9, 86.3)], [(2.5, 78), (4.6, 80.7), (7.1, 82.7), (8.9, 86.3)], 1, .75, 'ivory')
    keel(m, [(1.6, 78.2), (3.6, 81), (6.2, 83), (7.9, 84.4)], [(2.4, 77.9), (4.6, 80.2), (6.9, 82.1), (7.9, 84.4)], [(3.1, 77.5), (5.4, 79.6), (7.4, 81.4), (7.9, 84.4)], 1.05, .3, 'gold')


def staff():
    m = neck(lower())
    for a in RIBS:
        rib(m, a, a != 180)
    p = Mesh()
    petal(p)
    m.faces += p.faces + [(q * [-1, 1, 1], n * [-1, 1, 1], mat) for q, n, mat in p.faces]
    turn(m, [(0, 94), (.75, 95.4), (1.95, 96.3), (.8, 97.3), (0, TOP)], 'gold', 4)
    return m


def crystal():
    m = Mesh()
    turn(m, [(0, 79.3), (3.2, CRYSTAL), (0, 93.8)], FACETS, 6)
    turn(m, [(0, 82), (.3, CRYSTAL), (0, 91.4)], 'core', 4)
    return m


def main(out):
    shot, made = finish(out, 'first_light', {'staff': staff(), 'crystal': crystal()}, HAND, GLASS, gleam(CRYSTAL, (BLUE,), .95), colours=PAINT,
                        core={0: ((255, 255, 255), (196, 226, 255)), 1: ((255, 252, 240), (255, 226, 160))})
    day = 112, 146, 176
    sheet(out / 'front.png', (1500, 1100), shot, (0, 0, 2, 10.6, (400, 1100), (0, 49, 0)), (400, 0, 4, 31, (550, 1100), (0, 83, 0)), (950, -38, 14, 31, (550, 1100), (0, 83, 0)))
    sheet(out / 'close.png', (1500, 900), shot, (0, 90, 8, 27, (500, 900), (0, 84, 0)), (500, -20, 8, 40, (500, 900), (0, 40, 0)), (1000, -20, 8, 48, (500, 900), (0, 7.5, 0)))
    sheet(out / 'held.png', (1000, 1000), shot, (0, -35, 8, 7.6, (500, 1000), (6, 46, 0), (), day, True), (500, -35, 8, 7.6, (500, 1000), (6, 46, 0), (), (12, 14, 30), True))
    icon(shot, out / 'icon.png', 78)
    ship(out, 'first_light', made)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
