"""霜淵聖諭 · 凜冬, the Arcanist's staff of Ch6, in its new shape after a picture
by Rei (.claude/art-briefs/arcanist_staff/ch6_frost.webp, 2026-12-28). Needs numpy
and Pillow. The old one is build_frost_staff.py's.

    python3 scripts/art/build_winter_staff.py <folder> [--ship]

The broad bands of light and the circles on the ground of the picture are left
out: too much. But the three of Ch6 should have more to them than those before
(both Yoi, 2026-12-28): a halo behind the ball, a ring that floats round the
neck, splinters, and one orbit of light. A spell makes all of it faster.

LINES has the colours and the crown, also for the other two of 霜冠秘典
(docs/design/11 §14.3): 星殞 and 月祈, after pictures by rena
(rena_staffs/ch6_starfall.webp, ch6_moonprayer.webp). One unit is 8.6 pixels of the picture, so
that it is as long as the others; y = 0 is the lower end.

- staff:   ice dragonsteel, silver, the wings of ice
- crystal: the ball, which floats
- halo:    stands behind the ball and turns in the picture's plane, about its own middle
- collar:  six blocks that float round the neck, about their own middle
- shards:  splinters that go round the staff
- orbit, ribbon: light, drawn where it is
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import BLUE, COLOURS, LILAC, blade_file, cracks, finish, gleam, icon, limb, opened, orb, pane, prism, sheet, ship, tube
from build_broken_staff import star, turn, wedge
from build_daystar_staff import paints
from build_law_staffs import twice
from obj_model import Mesh, rx, ry, rz
from star_circle import Layer

HAND, HEAD = 30, 91
ROOT, CIRCLE = 89, 104
SHAPE = (0, 0, 0, 0), (5, 3.6, 2, .9), (8, 5.6, 2.9, 1.1), (11, 5.4, 2.9, 1.1), (54, 5.4, 2.9, 1.1), (67, 0, 0, 0)
PAINT = {**COLOURS, 'silver': (176, 184, 212), 'steel': (112, 122, 160), 'navy': (24, 60, 168), 'edge': (92, 142, 238)}
ICE = {'g_deep': (58, 84, 250), 'g_mid': (70, 140, 255), 'g_light': (112, 196, 255), 'g_far': (184, 84, 255)}


def ring(m, y0, y1, r, thin, mat='silver'):
    y = (y0 + y1) / 2
    turn(m, [(0, y0), (thin, y0), (r, y - .3), (r, y + .3), (thin, y1), (0, y1)], mat)


def spar(m, root, tip, wide, thick, near=.34, mats=('g_mid', 'g_light', 'g_far', 'g_deep')):
    """A long crystal from root to tip in the picture's plane: blue where it is held, violet at its end."""
    a, b = np.array(root, float), np.array(tip, float)
    d = b - a
    long = np.linalg.norm(d)
    Q = np.array([[d[1] / long, d[0] / long, 0], [-d[0] / long, d[1] / long, 0], [0, 0, 1.]])      # its axis is y before it is turned
    k = Mesh()
    for (r0, y0), (r1, y1), pair in (((.25, 0), (1, near * long), mats[:2]), ((1, near * long), (0, long), mats[2:])):
        rim = lambda r, y: [np.array([sin(t) * r * wide, y, cos(t) * r * thick]) for t in np.arange(7) * pi / 3 + pi / 6]
        p, q = rim(r0, y0), rim(r1, y1)
        for i in range(6):
            f = np.array([p[i], p[i + 1], q[i + 1], q[i]] if r1 else [p[i], p[i + 1], q[i], q[i]])
            n = np.cross(f[1] - f[0], f[3] - f[0])
            k.quad(f, n / np.linalg.norm(n) * (1 if n @ (f.mean(0) * (1, 0, 1)) > 0 else -1), pair[i % 2])
    m.faces += k.turned(Q, (*a, 0)).faces


def thorn(m, root, tip, wide, thick, mat='silver'):
    """The same in metal, short."""
    spar(m, root, tip, wide, thick, .4, (mat,) * 4)


def wings():
    """A clasp of silver, two long crystals out of it."""
    m = Mesh()
    for root, tip, w in (((3.4, 74.6), (8.6, 80.6), 1.25), ((5.2, 78.6), (11.6, 79.8), 1.35), ((5.4, 79.4), (6.4, 86.2), 1.25), ((5.8, 77.6), (10.4, 74), 1.2), ((6.4, 80.6), (9.6, 84), .95)):
        thorn(m, root, tip, w, 1.05)
    spar(m, (8.2, 80.4), (26, 89.4), 2, 1.05)
    spar(m, (8, 75.8), (18.4, 68), 1.75, .95)
    return m


def spikes():
    """Three blue arms on a side, and out of each a violet point. The middle pair lies level (Yoi, 2026-12-28)."""
    m = Mesh()
    for path, root, tip, w in (([(2.4, 73.6), (4.6, 78.2), (9, 82.6), (12.2, 86.6)], (11.4, 85.7), (26.8, 98), 2.1),
                               ([(2.6, 74), (5.6, 76.9), (10, 78), (14.6, 78)], (13.6, 78), (31.5, 78), 2),
                               ([(2.4, 72.8), (5, 73.4), (8, 72.6), (10.8, 70.9)], (10, 71.5), (22, 63.8), 1.6)):
        limb(m, path, [1.5, 1.6, 1.7, 1.1], .8, ((1, 'silver'),), n=8)
        limb(m, path, [.7, .8, .8, .4], 1, ((1, 'navy'),), n=8)
        spar(m, root, tip, w, 1, .36, ('g_deep', 'g_mid', 'g_light', 'g_far'))
    thorn(m, (4.6, 78.6), (7.4, 84.4), .8, .8)
    return m


def plumes():
    """A wing spread wide: long feathers, short ones over them, a silver arm. It is
    drawn folded beside the ring, and opened by out()."""
    m, turned = Mesh(), radians(-33)

    def out(p, long=1.32):
        x, y = p[0] - 2, p[1] - 73
        return 2 + (x * cos(turned) - y * sin(turned)) * long, 73.6 + (x * sin(turned) + y * cos(turned)) * long * .94
    long = (((10.6, 86.4), (15.4, 92), (10, 98)), ((9.8, 84), (14.8, 88), (15.6, 94)), ((8.8, 81.6), (14, 83.8), (17.2, 88.6)),
            ((7.6, 79.4), (12.4, 80.4), (15.9, 83.6)), ((6.2, 77.4), (10, 77.6), (12.8, 79.7)), ((4.8, 75.8), (7.2, 75.7), (9, 77.3)))
    for k, path in enumerate(long):
        path = [out(p) for p in path]
        limb(m, path, [2, 3.2 - .2 * k, .05], .42, ((1, 'plume'),), .12 * (-1) ** k, 9)
        for z in (.5, -.5):
            a, b, c = (np.array(p) for p in path)
            limb(m, [a, a + (b - a) * .55, a + (b - a) * .95 + (c - b) * .12], [1.6, 2, .05], .3, ((1, 'pale'),), z, 6)
    limb(m, [out(p) for p in ((1.9, 72.6), (3.6, 75.4), (7.4, 80.2), (10.4, 84.4), (11, 87.6))], [1.6, 2, 2, 1.7, .3], 1.05, ((1, 'silver'),), n=14)
    return m


def staff(line):
    m = Mesh()
    # the lower end: a crystal in a silver ferrule
    turn(m, [(0, 0), (1.95, 6.4), (1.35, 9.4), (0, 9.4)], ['g_mid', 'g_light', 'g_deep', 'g_mid', 'g_light', 'g_far'], 6)
    turn(m, [(0, 1.5), (.35, 6), (0, 9)], 'core', 4)
    ring(m, 8.8, 10.4, 1.9, 1.6)
    ring(m, 10.2, 14.4, 3.1, 1.7)
    ring(m, 14.2, 15.4, 2, 1.6)
    ring(m, 15.6, 16.6, 1.95, 1.7)
    tube(m, 16, 55, 1.6)
    # the grip: the same steel, held by two narrow bands
    for y in (23, 36):
        ring(m, y, y + 1.2, 1.95, 1.7)
    for k in range(5):
        ring(m, 25.2 + 2.2 * k, 26.2 + 2.2 * k, 1.78, 1.6, 'steel')
    for y in (53.4, 55, 56.4):
        ring(m, y, y + 1.3, 2.05, 1.7)
    # an eight-sided frame with a star in it, on both faces
    eight = lambda r: [(cos(pi / 8 + k * pi / 4) * r, 62.2 + sin(pi / 8 + k * pi / 4) * r) for k in range(8)]
    big, small = eight(5.1), eight(3.5)
    for k in range(8):
        a, b, c, d = big[k], big[(k + 1) % 8], small[(k + 1) % 8], small[k]
        m.solid([(*a, -1.5), (*b, -1.5), (*c, -1.9), (*d, -1.9), (*a, 1.5), (*b, 1.5), (*c, 1.9), (*d, 1.9)], 'silver')
    prism(m, eight(3.6), .9, 'well')
    star(m, 0, 62.2, 2.9, 2.6, .92, .35, 'core', waist=.1)
    # the neck and the cup
    ring(m, 66.4, 68, 2.2, 1.7)
    ring(m, 68, 72.6, 3.3, 1.8)
    turn(m, [(1.7, 72.2), (1.9, 75), (2.6, 78), (3.7, 80.4), (0, 80.4)], 'navy')
    for k in range(8):
        Q = ry(k * 45 + 22.5)
        rows = [(2.05, 72.2), (2.25, 75), (2.95, 78), (4.2, 80.6)]
        for (r0, y0), (r1, y1) in zip(rows, rows[1:]):
            m.solid([Q @ np.array(p) for p in ((-.42, y0, r0 - .5), (.42, y0, r0 - .5), (.42, y1, r1 - .5), (-.42, y1, r1 - .5), (-.42, y0, r0), (.42, y0, r0), (.42, y1, r1), (-.42, y1, r1))], 'silver')
    turn(m, [(0, 80.2), (4.2, 80.2), (4.7, 80.7), (4.7, 81.4), (4.2, 81.8), (3.4, 81.8), (3, 81), (0, 81)], 'silver')
    twice(m, line['sides']())
    if line.get('halo'):                                                     # a ring that stands on the cup, the ball in the middle of it
        wedge(m, (0, HEAD), 0, 360, 9.6, 10.6, .55, 'silver', 36)
        wedge(m, (0, HEAD), 0, 360, 9.9, 10.3, .75, 'pale', 36)
    return m


def crystal():
    m = Mesh()
    orb(m, HEAD, 7.2, ['g_mid', 'g_deep', 'g_mid', 'g_deep', 'g_far', 'g_deep'], 12, 7)
    turn(m, [(0, HEAD - 5.4), (.5, HEAD), (0, HEAD + 5.4)], 'core', 4)
    return m


def frost_halo():
    """A snow crystal round the ball: six arcs, six points of ice between them."""
    m = Mesh()
    for k in range(6):
        a = 60 * k
        wedge(m, (0, 0), a + 13, a + 47, 10.4, 11.3, .4, 'silver', 5)
        d = lambda r, b=a: (cos(radians(b)) * r, sin(radians(b)) * r)
        thorn(m, d(9.4), d(12.6), .8, .7)
        spar(m, d(11.6), d(17), 1.05, .7)
        for s in (1, -1):
            spar(m, d(13), d(15.4, a + s * 11), .55, .4)
    return m


def broken_halo():
    """What is left of a ring that burst: three arcs that grow broad, and fragments that fly off."""
    m = Mesh()
    for k in range(3):
        a0 = 120 * k + 20
        path = [(cos(radians(a0 + t)) * (10.8 + .025 * t), sin(radians(a0 + t)) * (10.8 + .025 * t)) for t in (0, 20, 40, 60, 78)]
        limb(m, path, [.1, 1, 1.7, 1.9, .1], .6, ((1, 'silver'),), n=12)
        for t, r0, r1, w in ((34, 12.6, 15.6, .7), (58, 13.2, 17.6, .95), (84, 12.4, 14.8, .6)):
            b = radians(a0 + t)
            spar(m, (cos(b) * r0, sin(b) * r0), (cos(b + .1) * r1, sin(b + .1) * r1), w, .6, .36, ('g_deep', 'g_mid', 'g_light', 'g_far'))
    return m


def moon_halo():
    """Outside the ring that stands still: a fine one with the phases of the moon."""
    m = Mesh()
    wedge(m, (0, 0), 0, 360, 12.5, 12.85, .2, 'pale', 40)
    for k in range(8):
        a = radians(45 * k + 22.5)
        x, y, r = cos(a) * 12.7, sin(a) * 12.7, 1.25 - .13 * min(k, 8 - k)
        m.lathe([(0, -.45), (r, -.3), (r, .3), (0, .45)], 'silver', 10, (x, y, 0))
        m.lathe([(0, -.62), (r * .62, -.5), (r * .62, .5), (0, .62)], 'pale', 8, (x, y, 0))     # the script lights them: dsBeads
    return m


def collar():
    """Six blocks with a stone each, lying flat."""
    m = Mesh()
    for k in range(6):
        wedge(m, (0, 0), 60 * k + 9, 60 * k + 51, 6.6, 7.6, .75, 'silver', 4)
        wedge(m, (0, 0), 60 * k + 16, 60 * k + 44, 6.5, 7.75, .3, 'well', 3)
        m.lathe([(0, -1.1), (.5, 0), (0, 1.1)], 'core', 4, (cos(radians(60 * k)) * 7.1, sin(radians(60 * k)) * 7.1, 0))
    return m


def shards():
    m = Mesh()
    for k, (a, y, size) in enumerate(((20, 71, 1), (80, 84, .7), (138, 64, .8), (205, 76, .9), (258, 88, .75), (310, 66, 1.1))):
        x, z = cos(radians(a)) * 13.5, sin(radians(a)) * 13.5
        turn(m, [(0, y - 2.1 * size), (.62 * size, y), (0, y + 2.1 * size)], ['g_far', 'g_light', 'g_deep', 'g_far'], 4, (x, 0, z))
        turn(m, [(0, y - 1.2 * size), (.13 * size, y), (0, y + 1.2 * size)], 'core', 4, (x, 0, z))
    return m


def swirl():
    """One orbit round the head, leaning, with small stars on it, and two bands that climb the upper shaft."""
    orbit, ribbon = Layer(), Layer()
    Q, at = rz(9) @ rx(-79), np.array([0, 82, 0])
    ring_ = Layer()
    ring_.ring(19, 1.1, BLUE, 72)
    ring_.ring(17.6, .5, LILAC, 72)
    orbit.faces = [(p @ Q.T + at, uv) for p, uv in ring_.faces]
    for k in range(6):
        dot = Layer()
        dot.star(0, 0, 1.5 if k % 2 else 2.1, BLUE if k % 2 else LILAC)
        spot = Q @ np.array([cos(k * pi / 3 + .4) * 19, sin(k * pi / 3 + .4) * 19, 0]) + at
        orbit.faces += [(p + spot, uv) for p, uv in dot.faces]
    n = 44
    for start, broad in ((0, 1.5), (pi, .8)):
        where = lambda t: np.array([cos(start + 5.2 * t * pi) * (2.9 + 3 * t), 26 + 41 * t, sin(start + 5.2 * t * pi) * (2.9 + 3 * t)])
        for k in range(n):
            t, u = k / n, (k + 1) / n
            w = [np.array([0, broad * sin(pi * v) ** .7 + .01, 0]) for v in (t, u)]
            ribbon.quad([where(t) - w[0], where(u) - w[1], where(u) + w[1], where(t) + w[0]], (.02, .02, .98, .98), LILAC if (k // 8 + (start > 0)) % 2 else BLUE)
    return {'orbit': orbit, 'ribbon': ribbon}


VIOLET = {'g_deep': (96, 24, 200), 'g_mid': (140, 48, 240), 'g_light': (190, 128, 255), 'g_far': (164, 84, 250)}
MOON = {'g_deep': (132, 152, 200), 'g_mid': (176, 192, 226), 'g_light': (226, 234, 250), 'g_far': (194, 200, 236)}
VEIL = [[(s * 2.4 * sin(1.3 + t / 5.2), 10 + t * 1.15) for t in range(38)] for s in (1, -1)]
LINES = {
    'starfall': {'sides': spikes, 'behind': broken_halo, 'glass': VIOLET, 'light': {BLUE: ((255, 250, 255), (190, 90, 255)), LILAC: ((255, 246, 255), (214, 130, 255))}, 'well': (92, 20, 176), 'white': (232, 206, 255),
                 'paint': dict(body=(112, 36, 226), left=(170, 84, 255), right=(150, 60, 246), pale_=(246, 232, 255), extra=cracks(VEIL[:1], .3, (206, 140, 255)))},
    'moonprayer': {'sides': plumes, 'behind': moon_halo, 'glass': MOON, 'light': {BLUE: ((255, 255, 255), (206, 220, 250)), LILAC: ((255, 255, 255), (220, 214, 250))}, 'well': (104, 124, 172), 'halo': True, 'white': (246, 249, 255),
                   'paint': dict(body=(132, 160, 212), left=(196, 212, 244), right=(206, 214, 246), pale_=(255, 255, 255), extra=cracks(VEIL[:1], .3, (234, 240, 255)))},
    'winter': {'sides': wings, 'behind': frost_halo, 'well': (30, 66, 214), 'glass': ICE, 'light': {BLUE: ((250, 253, 255), (96, 176, 255)), LILAC: ((252, 246, 255), (170, 120, 255))},
               'paint': dict(body=(70, 150, 255), left=(182, 128, 255), right=(150, 176, 255), pale_=(236, 248, 255))},
}


def main(out):
    paint = paints()
    for name, line in LINES.items():
        to = out / name
        shot, made = finish(to, name, {'staff': staff(line), 'crystal': crystal(), 'halo': line['behind'](), 'collar': collar(), 'shards': shards()}, HAND, line['glass'],
                            {**gleam(HEAD, (BLUE,), 1.7), **swirl()}, {'halo': (rz(15), np.array([0, HEAD, -1.2])), 'collar': (rx(-90), np.array([0, 69.6, 0]))},
                            colours={**PAINT, 'well': line['well'], 'plume': (150, 184, 226), 'pale': (206, 220, 242)}, core=line['light'], by='build_winter_staff.py', rim=.35, white=line.get('white', (226, 240, 255)))
        cut = pane(SHAPE, **line['paint'])
        blade = opened(SHAPE, cut, paint['circle'], ROOT, CIRCLE)
        sheet(to / 'front.png', (1900, 1100), shot, (0, 0, 2, 9.4, (800, 1100), (0, 53, 0)), (800, -22, 12, 17, (680, 1100), (0, 78, 0)), (1480, -22, 12, 6.6, (420, 1100), (0, 80, 0), blade(1)))
        sheet(to / 'close.png', (1500, 900), shot, (0, -20, 8, 36, (500, 900), (0, 11, 0)), (500, -20, 8, 24, (500, 900), (0, 65, 0)), (1000, 80, 8, 26, (500, 900), (0, 82, 0)))
        icon(shot, to / 'icon.png', 78)
        ship(to, name, made, blade_file(to, name, cut))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
