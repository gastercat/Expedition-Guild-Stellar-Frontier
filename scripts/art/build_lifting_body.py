"""The guild's first ship as a lifting body, standing on its tail to launch.
    python3 scripts/art/build_lifting_body.py <folder> [--ship]
After the Project Maintainer's pick of the X-33 and VentureStar as the model to
follow (2026-12-29): only the kind of shape (a wedge with four fins and a linear
aerospike), none of their marks. White is the look that was chosen. --ship also
writes the models into kubejs/assets, with the launch console beside them.

Units are eighths of a block; z is up and the nose, x the width, y the back.
It is built from the inside out: engine and thrust frame, the two tanks, then
the shell closes round them in two halves, cabin, belly tiles, nose, fins.
"""
import json
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from obj_model import Mesh, model, obj_files, painted, render, rx, ry, rz, test_pack, views, write_obj  # noqa: E402

BASE = {'steel': (84, 86, 108), 'dark': (46, 48, 62), 'gold': (226, 166, 66), 'copper': (196, 108, 62), 'tube': (150, 76, 44),
        'frost': (214, 228, 238), 'kero': (150, 112, 60), 'tile': (54, 58, 72), 'tile2': (64, 69, 84), 'cap': (166, 52, 38), 'soot': (22, 21, 27), 'bell': (104, 114, 136), 'lamp': (255, 209, 102),
        'glow': (30, 56, 72), 'glow2': (42, 76, 92), 'glow3': (66, 106, 118), 'seam': (176, 186, 206), 'band': (38, 72, 126), 'vent': (62, 70, 92), 'groove': (38, 41, 52)}
LOOK = {'shell': (232, 234, 240), 'edge': (20, 42, 86)}
LIT = ('lamp', 'glow', 'glow2', 'glow3')
SCALE = 1 / 8
TAIL, FRAME, SPLIT, CABIN, NOSE, TIP = 10, 20, 44, 62, 82, 90
#        z,  half width, back, belly
SHAPE = np.array([(10, 21, 10, 7.5), (20, 20.6, 11.6, 8), (32, 18.6, 12.4, 8), (44, 15.6, 11.8, 7.6), (56, 12.2, 10.2, 6.8), (66, 9.4, 8.4, 6),
                  (75, 6.9, 6.5, 5), (82, 4.9, 4.8, 4), (87, 3, 3, 2.7), (89.3, 1.3, 1.3, 1.2)], float)


def skin(z, a, inside=0):
    """A point of the hull at height z; a turns from +x (0) over the back (90) to -x and the belly."""
    w, up, low = (np.interp(z, SHAPE[:, 0], SHAPE[:, k]) - inside for k in (1, 2, 3))
    c, s = cos(a), sin(a)
    p, q = (.8, .85) if s >= 0 else (.45, .75)                    # round over the back, flat below
    return np.array([np.sign(c) * abs(c) ** p * w, np.sign(s) * abs(s) ** q * (up if s >= 0 else low), z])


def shine(points, normals):
    """Polished metal for something that stands upright: light runs along the hull in long bands, the same on both sides.
    points in blocks, y up, the back to -z. Everything else mirrors two lamps."""
    z = points[:, 1] / SCALE
    across = np.abs(points[:, 0] / SCALE) / np.interp(z, SHAPE[:, 0], SHAPE[:, 1])
    hull = (z > TAIL - .1) & (across < .99) & (np.abs(normals[:, 1]) < .8)
    band = lambda middle, wide: np.exp(-((across - middle) / wide) ** 2)
    under = points[:, 2] > 0
    bright = .93 + .2 * band(.4, .22) + .12 * band(.86, .1) - .17 * band(.64, .1) - .1 * band(0, .14)
    glare = (.55 * band(.4, .07) + .5 * band(.86, .05)) * np.where(under, .3, 1) + .1 * band(.4, .2)
    lamps = np.maximum(0, normals @ (np.array([[.5, .35, -.8], [-.45, .35, .82]]) / 1.0).T).max(1)
    return np.where(hull, bright, .84 + .34 * lamps ** 2), np.where(hull, glare, .5 * lamps ** 14 + .12 * np.exp(-(((z + points[:, 0] * 3) % 14 - 7) / 1.6) ** 2))


def panel(m, corners, mat):
    p = np.array(corners)                                         # nearly flat: one face, or its shine breaks up
    n = np.cross(p[2] - p[0], p[3] - p[1])
    out = p.mean(0) * (1, 1, 0) + (0, 0, 1e-3)
    m.quad(p, n / np.linalg.norm(n) * (1 if n @ out > 0 else -1), mat)


def loft(m, zs, angles, mat, inside=0):
    """Panels between heights and angles. mat: a name, or a function of (z, angle, row, column)."""
    for i, (z0, z1) in enumerate(zip(zs, zs[1:])):
        for j, (a, b) in enumerate(zip(angles, angles[1:])):
            name = mat if isinstance(mat, str) else mat((z0 + z1) / 2, (a + b) / 2, i, j)
            panel(m, [skin(z0, a, inside), skin(z0, b, inside), skin(z1, b, inside), skin(z1, a, inside)], name)


def cap(m, z, angles, mat, up, inside=0):
    middle = np.array([0, 0, z])
    for a, b in zip(angles, angles[1:]):
        p = [middle, skin(z, a, inside), skin(z, b, inside)]
        m.quad([*p, p[2]], (0, 0, 1 if up else -1), mat)


BELLS = (-8.6, 0, 8.6)                                                           # kept in step with RK_BELLS in eg_rocket_stand.js
ROUND = np.linspace(0, 2 * pi, 29)
UNDER = np.linspace(pi + .12, 2 * pi - .12, 11)


def back(z, x):
    """The angle on the back at which the hull is x wide."""
    return np.arccos((x / np.interp(z, SHAPE[:, 0], SHAPE[:, 1])) ** 1.25)


def belly_at(z, x):
    c = (abs(x) / np.interp(z, SHAPE[:, 0], SHAPE[:, 1])) ** (1 / .45)
    return 1.5 * pi + np.sign(x) * np.arcsin(c)


def border(z):
    """Where the blue shoulder ends and the white back begins (rena's rocket_paint_b.png)."""
    return back(z, np.interp(z, (20, 32, 43, 52, 60, 68, 82), (16, 14.8, 12.2, 8.6, 6.4, 6.3, 3.9)))


def rows(z0, z1, n, seam=.5):
    """Heights of n panels with a seam between each two: a list of (low, high, is it a seam)."""
    out, step = [], (z1 - z0) / n
    for i in range(n):
        out.append((z0 + i * step + (seam if i else 0), z0 + (i + 1) * step, False))
        if i:
            out.append((z0 + i * step, z0 + i * step + seam, True))
    return sorted(out)


def shoulder(m, z0, z1, n, sides):
    """Blue, a gold line, and white up to the middle of the back. sides: 1 is right, -1 left."""
    for s in sides:
        turn = (lambda a: a) if s > 0 else (lambda a: pi - a)
        for low, high, seam in rows(z0, z1, n):
            for a0, a1, steps, mat in ((lambda z: -.12, lambda z: border(z) - .05, 4, 'edge'), (lambda z: border(z) - .05, lambda z: border(z) + .035, 1, 'gold'),
                                       (lambda z: border(z) + .035, lambda z: pi / 2, 6, 'seam' if seam else 'shell')):
                for k in range(steps):
                    a, b = ([turn(a0(z) + (a1(z) - a0(z)) * f / steps) for z in (low, high)] for f in (k, k + 1))
                    panel(m, [skin(low, a[0]), skin(low, b[0]), skin(high, b[1]), skin(high, a[1])], mat)


def on(z, a):
    """A flat place on the hull: turn it by Q (x across, y out, z towards the nose) and put it at o."""
    o = skin(z, a)
    up, side = skin(z + .5, a) - skin(z - .5, a), skin(z, a - .02) - skin(z, a + .02)
    up /= np.linalg.norm(up)
    n = np.cross(up, side)
    n /= np.linalg.norm(n)
    n = n if n @ (o * (1, 1, 0)) > 0 else -n
    return np.stack([np.cross(n, up), n, up], 1), o


def hatch(m, z, a, frame, inner, w=1.9, h=2.4):
    Q, o = on(z, a)
    for low, high in (((-w, -.4, -h), (w, .55, -h + .6)), ((-w, -.4, h - .6), (w, .55, h)), ((-w, -.4, -h + .6), (-w + .6, .55, h - .6)), ((w - .6, -.4, -h + .6), (w, .55, h - .6))):
        m.box(low, high, frame, Q, o)
    m.box((-w + .6, -.4, -h + .6), (w - .6, .12, h - .6), inner, Q, o)
    m.box((-.7, 0, -1), (.7, .3, -.45), 'soot', Q, o)


def louvres(m, z, a):
    Q, o = on(z, a)
    m.box((-2.6, -.4, -2.2), (2.6, .08, 2.2), 'soot', Q, o)
    for k in (-1.5, 0, 1.5):
        m.solid([Q @ np.array(k_) + o for k_ in ((-2.6, 0, k - .35), (2.6, 0, k - .35), (2.6, 0, k + .6), (-2.6, 0, k + .6), (-2.6, .75, k - .35), (2.6, .75, k - .35), (2.6, .15, k + .6), (-2.6, .15, k + .6))], 'vent')


def scales(m, z0, z1, n, wide=6):
    """Large diamond tiles, nearly flush, over a slightly darker ground. Each follows the hull in small pieces."""
    across = lambda z, u: belly_at(z, (2 * u / wide - 1) * .93 * np.interp(z, SHAPE[:, 0], SHAPE[:, 1]))
    loft(m, np.linspace(z0, z1, 9), UNDER, 'groove', .16)
    for a in (pi, 2 * pi):                                                       # behind the joint with the shoulder, or the sky shows through
        loft(m, np.linspace(z0, z1, 9), np.linspace(a - .3, a + .3, 7), 'edge', .3)
    for low, high in zip(np.linspace(z0, z1, 5), np.linspace(z0, z1, 5)[1:]):    # blue round the corner to the shoulder
        for u, end in ((0, pi + .12), (wide, 2 * pi - .12)):
            for f in range(3):
                q = [(z, across(z, u) + (end - across(z, u)) * k / 3) for z, k in ((low, f), (low, f + 1), (high, f + 1), (high, f))]
                panel(m, [skin(z, a) for z, a in q], 'edge')
    for i in range(wide + 1):
        for j in range(n + 1):
            if (i + j) % 2:
                continue
            c = [np.clip(k, (0, 0), (wide, n)).astype(float) for k in ((i + 1, j), (i, j + 1), (i - 1, j), (i, j - 1))]
            mid = np.mean(c, 0)
            c = [mid + (k - mid) * .965 for k in c]
            spot = lambda p, q: (c[0] * (1 - p) + c[1] * p) * (1 - q) + (c[3] * (1 - p) + c[2] * p) * q
            for p in range(4):
                for q in range(4):
                    some = [spot(a / 4, b / 4) for a, b in ((p, q), (p + 1, q), (p + 1, q + 1), (p, q + 1))]
                    panel(m, [skin(z, across(z, u)) for u, z in ((u, z0 + (z1 - z0) * v / n) for u, v in some)], 'tile')


def engine():
    """Three bells under a mounting plate (rena's rocket_engine_a.png)."""
    m = Mesh()
    m.box((-13.2, -6.4, 9), (13.2, 6.4, 10.6), 'edge')
    m.box((-13.3, -6.5, 8.65), (13.3, 6.5, 9), 'gold')
    m.box((-13, -6.2, 7.7), (13, 6.2, 8.65), 'dark')
    for k in range(8):                                                           # slots along both sides
        x = -11 + k * 22 / 7
        for s in (1, -1):
            m.box((x - 1.1, s * 6.2, 7.95), (x + 1.1, s * 6.4, 8.45), 'bell')
    for x in (-13, 13):
        for s in (1, -1):
            m.box((x - .5, s * 5.2, 7.5), (x + .5, s * 6.7, 9.5), 'steel')
    for x in BELLS:
        o = (x, 0, 0)
        m.lathe([(3.1, 6.7), (3.2, 7), (3.2, 7.7)], 'steel', 16, o)              # flange, copper manifold, throat
        m.lathe([(2.3, 6), (3, 6.05), (3, 6.65), (2.3, 6.7)], 'copper', 16, o)
        for k in range(8):
            t = k * pi / 4
            m.box((-.28, -.28, 5.2), (.28, .28, 6.1), 'copper', rz(k * 45), (x + 2.35 * cos(t), 2.35 * sin(t), 0))
        m.lathe([(2, 5.1), (2, 6.1)], 'bell', 16, o)
        m.lathe([(2.7, 3.9), (2.25, 4.6), (2, 5.1)], 'bell', 16, o)
        m.lathe([(2.95, 3.6), (2.95, 3.9), (2.7, 3.9)], 'steel', 16, o)          # a hoop half way down
        m.lathe([(3.75, 1.1), (3.4, 2.2), (2.8, 3.6), (2.95, 3.6)], 'bell', 16, o)
        m.lathe([(3.95, .4), (3.95, 1.1), (3.75, 1.1)], 'steel', 16, o)          # the rim, then the dark inside
        m.lathe([(3.4, .4), (3.95, .4)], 'steel', 16, o)
        m.lathe([(0, 4.6), (1.5, 4.6), (2.3, 3.4), (3, 1.8), (3.4, .4)], 'soot', 16, o)
    return m


def legs():
    """What it stands on. They slide up into the hull after the launch (rkGear in eg_rocket_stand.js)."""
    m = Mesh()
    for x in (-16.5, 16.5):
        for s in (1, -1):
            m.box((x - .7, s * 3.4 - .7, .6), (x + .7, s * 3.4 + .7, 11), 'steel')
            m.box((x - 1.5, s * 3.4 - 1.5, 0), (x + 1.5, s * 3.4 + 1.5, .8), 'dark')
    return m


def frame():
    m = Mesh()
    for z0, z1, mat in ((TAIL, 13, 'edge'), (13, 13.7, 'gold'), (13.7, FRAME - .8, 'shell'), (FRAME - .8, FRAME, 'gold')):
        loft(m, [z0, z1], ROUND, mat)
    cap(m, TAIL, ROUND, 'soot', False)
    cap(m, FRAME, ROUND, 'dark', True)
    for x in (-15, -10, -5, 0, 5, 10, 15):                                       # openings all round the white belt
        for a in (back(16.4, abs(x)) if x >= 0 else pi - back(16.4, -x), belly_at(16.4, x)):
            Q, o = on(16.4, a)
            m.box((-1.7, -.5, -1.3), (1.7, .1, 1.3), 'soot', Q, o)
            m.box((-1.7, 0, .9), (1.7, .4, 1.3), 'vent', Q, o)
    return m


def tank(z0, z1, xs, r, mat):
    """Round ends, side by side. Seen while it is being built, and never again."""
    m = Mesh()
    for x in xs:
        m.lathe([(0, z0), (r * .6, z0 + 1), (r, z0 + 3.4), (r, z1 - 3.4), (r * .6, z1 - 1), (0, z1)], mat, 14, (x, 1.6, 0))
        for z in np.linspace(z0 + 4.5, z1 - 4.5, 4):
            m.lathe([(r, z - .35), (r + .3, z - .2), (r + .3, z + .2), (r, z + .35)], 'gold', 14, (x, 1.6, 0))
    m.box((-.5, 7, z0), (.5, 7.8, z1), 'copper')
    return m


def half(s):
    m = Mesh()
    shoulder(m, FRAME, CABIN, 5, (s,))
    turn = (lambda a: a) if s > 0 else (lambda a: pi - a)
    hatch(m, 35, turn(back(35, 8.6)), 'seam', 'shell')
    louvres(m, 27, turn(back(27, 8.2)))
    return m


def emblem(m):
    """The dark plate along the back, with the guild's star and a gold line on it."""
    y = lambda z: skin(z, pi / 2)[1]
    for (z0, w0), (z1, w1) in (((FRAME + .2, 2.2), (41, 4.6)), ((41, 4.6), (50.5, .15))):
        m.solid([(-w0, y(z0) - 1.5, z0), (w0, y(z0) - 1.5, z0), (w1, y(z1) - 1.5, z1), (-w1, y(z1) - 1.5, z1),
                 (-w0, y(z0) + .6, z0), (w0, y(z0) + .6, z0), (w1, y(z1) + .6, z1), (-w1, y(z1) + .6, z1)], 'edge')
    m.solid([(-.5, y(21.5), 21.5), (.5, y(21.5), 21.5), (.5, y(34.5), 34.5), (-.5, y(34.5), 34.5),
             (-.5, y(21.5) + .95, 21.5), (.5, y(21.5) + .95, 21.5), (.5, y(34.5) + .95, 34.5), (-.5, y(34.5) + .95, 34.5)], 'gold')
    star(m, 41.5, 5.6, 3.5, .55)


def cabin():
    m = Mesh()
    shoulder(m, CABIN, NOSE, 3, (1, -1))
    scales(m, CABIN, NOSE, 2)
    cap(m, CABIN, ROUND, 'dark', False, .4)
    cap(m, NOSE, ROUND, 'dark', True)
    windows(m, ('soot',) * 3, 0)
    for x in (1, -1):                                                            # attitude thrusters
        Q, o = on(66, back(66, 5.4) if x > 0 else pi - back(66, 5.4))
        m.lathe([(1.35, -.5), (1.35, .8), (.95, .9), (.95, .2)], 'bell', 12, o, Q @ rx(-90))
        m.lathe([(.95, .2), (0, .2)], 'soot', 12, o, Q @ rx(-90))
    return m


def windows(m, mat, out):
    """One windscreen round the back, dark until the rune circuit is in."""
    def spot(s, f, v, high):                                                     # f: from the middle to the side, v: from below up
        z = (70 + 1.8 * f) * (1 - v) + 77.4 * v
        a = back(z, f * (4.9 * (1 - v) + 3.9 * v))
        a = a if s > 0 else pi - a
        return skin(z, a) + on(z, a)[0][:, 1] * high
    cuts = (0, .29, .58, .87, 1)
    for s in (1, -1):
        for f0, f1 in zip(cuts, cuts[1:]):
            for v0, v1, k in ((.15, .34, 2), (.34, .6, 1), (.6, .86, 0)) if f1 < 1 else ():      # darker towards the top, like tinted glass
                panel(m, [spot(s, f, v, .12 + out) for f, v in ((f0, v0), (f1, v0), (f1, v1), (f0, v1))], mat[k])
            for v0, v1 in ((0, .15), (.86, 1)) + (((.15, .86),) if f1 == 1 else ()):
                if not out:                                                      # the frame stands out round the glass
                    q = ((f0, v0), (f1, v0), (f1, v1), (f0, v1))
                    m.solid([spot(s, f, v, -.4) for f, v in q] + [spot(s, f, v, .5) for f, v in q], 'gold')
    return m


def belly():
    m = Mesh()
    scales(m, FRAME, CABIN, 6)
    for z in (28.5, 47):
        for x in (4.4, -4.4):
            hatch(m, z, belly_at(z, x), 'vent', 'tile')
    return m


def nose():
    m = Mesh()
    loft(m, [NOSE, 83.2], ROUND, 'gold')
    loft(m, [83.2, 85, 87, 88.4, 89.3], ROUND, 'cap')
    cap(m, 89.3, ROUND, 'cap', True)
    cap(m, NOSE, ROUND, 'dark', False)
    return m


def blade(outline, thick, Q, o, dark):
    """A fin: outline of (out, z) at the root front, tip front, tip back, root back. Across it runs a blue band with a gold
    line, along it dark edges. dark: the side to the belly is tiled."""
    m = Mesh()
    (r0, t0, t1, r1) = [np.array(k, float) for k in outline]
    at = lambda u, k: (r0 + (t0 - r0) * u) * (1 - k) + (r1 + (t1 - r1) * u) * k
    tall = lambda u, k: thick * (.35 if k in (0, 1) else 1) * (1 - .4 * u)
    place = lambda u, k, side: Q @ np.array((at(u, k)[0], side, at(u, k)[1])) + o
    for u0, u1, mat in ((0, .3, 'shell'), (.3, .36, 'gold'), (.36, .6, 'band'), (.6, 1, 'shell')):
        for k0, k1 in ((0, .18), (.18, .82), (.82, 1)):
            c = [(u0, k0), (u1, k0), (u1, k1), (u0, k1)]
            m.solid([place(u, k, -tall(u, k)) for u, k in c] + [place(u, k, tall(u, k)) for u, k in c], mat if k0 == .18 else 'edge')
            if dark and mat == 'shell' and k0 == .18:
                m.solid([place(u, k, -tall(u, k) - .12) for u, k in c] + [place(u, k, -tall(u, k) + .1) for u, k in c], 'tile2')
    d = (t0 - r0) / np.linalg.norm(t0 - r0)
    out = np.array([-d[1], d[0]]) * (.6 if d[0] > 0 else -.6)
    c = [r0, t0, t0 + out, r0 + out]
    m.solid([Q @ np.array((u, -.4, z)) + o for u, z in c] + [Q @ np.array((u, .4, z)) + o for u, z in c], 'gold')
    return m


def star(m, z, long, wide, over):
    y = lambda k: skin(k, pi / 2)[1] + over
    tips = [(0, long), (wide, 0), (0, -long), (-wide, 0)]
    for i in range(4):
        (x0, z0), (x1, z1) = tips[i], tips[(i + 1) % 4]
        dx, dz = (x0 + x1) * .2, (z0 + z1) * .2
        for a, b in (((x0, z0), (dx, dz)), ((dx, dz), (x1, z1))):
            p = [np.array(k) for k in ((0, y(z) + 1.3, z), (a[0], y(z + a[1]) + .5, z + a[1]), (b[0], y(z + b[1]) + .75, z + b[1]))]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            m.quad([*p, p[2]], n / np.linalg.norm(n) * np.sign(n[1]), 'gold')


def build():
    right, left = half(1), half(-1)
    wing = [(0, 31), (24, 13), (24, 7), (0, 11)]
    tail = [(0, 29), (13, 15), (13, 9), (0, 13)]
    fins = {}
    for n, s in (('right', 1), ('left', -1)):
        turn = np.diag([s, 1, 1])
        fins['wing_' + n] = blade(wing, .95, turn @ rz(22), np.array([s * 18.2, .5, 0]), True)
        fins['fin_' + n] = blade(tail, .7, turn @ rz(78), np.array([s * 12, 8.6, 0]), False)
    emblem(left)
    parts = {'legs': legs(), 'engine': engine(), 'hull_1': frame(), 'bay_rp1': tank(FRAME + .5, SPLIT - 1, (-7.6, 7.6), 6.4, 'kero'), 'bay_lox': tank(SPLIT, CABIN - .6, (0,), 6.2, 'frost'),
             'hull_2': left, 'hull_3': right, 'hull_4': cabin(), 'circuit': windows(Mesh(), ('glow', 'glow2', 'glow3'), .12), 'tiles': belly(), 'nose': nose(), **fins}
    for m in parts.values():
        m.turned(rx(-90))                                                        # nose up; the back looks to -z
    return parts


def console():
    """The desk beside the pad (rena's console_design.png), in sixteenths of a block; its front looks to -z.
    What lies on the desk is drawn flat and laid on the slope by put()."""
    desk, shut, up = Mesh(), Mesh(), Mesh()
    m = desk
    slope = rx(-18)
    at = lambda x, z: np.array([x, 9.7 + (z - 1.2) * .3249, z])
    put = lambda a, b, mat, x, z, mesh=desk, Q=np.eye(3), lift=(0, 0, 0): mesh.box(a, b, mat, slope @ Q, at(x, z) + slope @ np.array(lift, float))
    turn = lambda profile, mat, x, z, n=14, lift=0: m.lathe(profile, mat, n, at(x, z) + slope @ np.array([0, lift, 0.]), slope @ rx(-90))
    m.box((1, 0, 1.8), (15, 1.7, 14.4), 'dark')                                  # foot and pedestal
    m.box((1.7, 1.7, 2.5), (14.3, 2.2, 13.7), 'bell')
    m.solid([(2.4, 2.2, 3.2), (13.6, 2.2, 3.2), (13.6, 2.2, 13), (2.4, 2.2, 13), (3.1, 8, 4), (12.9, 8, 4), (12.9, 8, 12.4), (3.1, 8, 12.4)], 'blue')
    m.box((4.4, 2.9, 2.7), (11.6, 7.2, 4.4), 'steel')
    for y in (3.7, 4.9, 6.1):
        m.box((5.2, y, 2.4), (10.8, y + .55, 2.8), 'soot')
    for x, s in ((2.9, -1), (13.1, 1)):
        m.box((x - .7, 2.9, 5.6), (x + .7, 7.2, 10.6), 'steel')
        for z in (6.2, 7.4, 8.6, 9.6):
            m.box((x + s * .6, 3.4, z), (x + s * .95, 6.7, z + .5), 'soot')
    m.box((4.2, 2.7, 11.8), (11.8, 7.2, 13.2), 'steel')
    for y in (3.2, 4.1, 5, 5.9):
        m.box((7.8, y, 13), (11.2, y + .45, 13.45), 'soot')
    for x in (5, 6.5):
        m.lathe([(.5, 2.4), (.5, 7.3)], 'copper', 10, (x, 0, 13.6), rx(-90))
        for y in (2.9, 6.3):
            m.lathe([(.5, y), (.68, y), (.68, y + .6), (.5, y + .6)], 'bell', 10, (x, 0, 13.6), rx(-90))
    head = lambda x, z: at(x, z) - (0, 1.2, 0)
    m.solid([(1.1, 7.6, 2), (14.9, 7.6, 2), (14.9, 7.6, 14.2), (1.1, 7.6, 14.2), head(.6, 1), head(15.4, 1), head(15.4, 14.8), head(.6, 14.8)], 'blue')
    put((-7.6, -1.25, -7.15), (7.6, -.4, 7.15), 'gold', 8, 7.9)
    put((-7.4, -.4, -6.95), (7.4, 0, 6.95), 'dark', 8, 7.9)
    put((-7, 0, -6.6), (7, .22, 6.6), 'deck', 8, 7.9)
    for x in (1.6, 14.4):
        for z in (2.2, 13.6):
            turn([(.3, 0), (.22, .42), (0, .42)], 'pale', x, z, 8)
    for a, b in (((-4, .2, -2.8), (4, 1.15, -2.2)), ((-4, .2, 2.2), (4, 1.15, 2.8)), ((-4, .2, -2.2), (-3.4, 1.15, 2.2)), ((3.4, .2, -2.2), (4, 1.15, 2.2))):
        put(a, b, 'dark', 9.8, 10.4)                                             # a frame, and the screen sunk into it
    put((-3.4, .2, -2.2), (3.4, .5, 2.2), 'glass', 9.8, 10.4)
    turn([(1.55, .56), (1.05, .56)], 'screen', 8.3, 10.4, 16)
    turn([(.45, .56), (0, .56)], 'screen', 8.3, 10.4, 10)
    for k, high in enumerate((.8, 1.5, 2.3, 3)):
        put((-.22, .5, -1.5), (.22, .56, -1.5 + high), 'screen', 12.6 - k * .7, 10.4)
    for x, z, needle in ((3.4, 11.9, 40), (3.4, 8.3, -35)):                      # two dials
        turn([(1.6, .2), (1.6, .85), (1.3, 1)], 'dark', x, z, 16)
        turn([(1.3, 1), (1.3, .85), (0, .85)], 'pale', x, z, 16)
        put((-.18, .85, -.9), (.18, 1.05, .5), 'soot', x, z, Q=ry(needle))
    turn([(1.15, .2), (1.15, .8), (.8, .8)], 'dark', 3.3, 4.6)
    turn([(.8, .8), (.8, 1.6), (0, 1.6)], 'bell', 3.3, 4.6)
    put((-.16, 1.6, -.1), (.16, 1.75, .8), 'soot', 3.3, 4.6)
    put((-2.5, .2, -1.7), (2.5, .5, 1.7), 'dark', 8, 4.6)
    for k, x in enumerate((-1.6, 0, 1.6)):
        put((x - .6, .5, -1.4), (x + .6, 1, -.2), 'lamp' if k == 1 else 'gold', 8, 4.6)
        put((x - .6, .5, .2), (x + .6, 1, 1.4), 'bell', 8, 4.6)
    put((-1.7, .2, -1.9), (1.7, .5, 1.9), 'soot', 12.7, 4.4)                     # the switch that lights the engine
    for x in (-1.7, 1.4):
        put((x, .2, -1.7), (x + .3, 1.5, 1.7), 'gold', 12.7, 4.4)
    put((-.4, .5, -.4), (.4, 1.2, .4), 'bell', 12.7, 4.4)
    put((-.75, 1.1, -.4), (.75, 1.45, .4), 'cap', 12.7, 4.4)
    put((-1.7, 1.5, -1.8), (1.7, 1.8, 1.8), 'gold', 12.7, 4.4, shut)
    put((-1.7, 0, -.15), (1.7, 2.6, .15), 'gold', 12.7, 4.4, up, rx(20), (0, 1.35, 1.75))
    for part in (desk, shut, up):
        part.turned(np.eye(3), (-8, 0, -8))
    return {'desk': desk, 'shut': shut, 'up': up}


def write_console(out):
    paint = {**BASE, 'cap': (150, 44, 34), 'blue': (20, 48, 100), 'deck': (32, 60, 110), 'dark': (30, 34, 48), 'steel': (56, 64, 84), 'pale': (206, 212, 220),
             'glass': (12, 44, 54), 'screen': (92, 225, 230)}
    lit = ('lamp', 'screen')
    picture, shown = painted(console(), [('desk',), ('shut',), ('up',)], paint, lit, density=32, scale=1 / 16, warm=('lamp',), spill=((14, 40, 44), (60, 42, 14)), width=256, gloss=.7)
    shown = {n: [(q + (.5, 0, .5), *rest) for q, *rest in f] for n, f in shown.items()}
    write_obj(out, 'rocket_console', picture, shown, still=tuple(shown), by='build_lifting_body.py', lift=.35)
    for name, lid in (('console', 'shut'), ('console_open', 'up')):
        some = {n: shown[n] for n in ('desk', lid)}
        views(picture, some, out / f'{name}.png', [(0, 0, 600, 600, 180, 0, 480, (.5, .5, .5), 0), (600, 0, 600, 600, 215, 32, 480, (.5, .5, .5), 0), (1200, 0, 600, 600, 30, 15, 480, (.5, .5, .5), 0)], lit, width=1800)
    print('console', sum(len(f) for f in shown.values()), picture.shape)


def icon(picture, shown, path, size=32):
    """A stand-in for the item's picture until the drawn one is there."""
    from PIL import Image
    faces = [f for n, part in shown.items() if n not in ('legs', 'bay_rp1', 'bay_lox') for f in part]
    image, depth = render(picture, faces, 205, 14, 62, (800, 800), (0, 5.7, 0), lit=LIT, deep=True)
    cut = np.dstack([np.asarray(image), np.where(depth > -1e8, 255, 0).astype('uint8')])
    small = np.asarray(Image.fromarray(cut, 'RGBA').rotate(-35, Image.BICUBIC).crop((60, 60, 740, 740)).resize((size, size), Image.LANCZOS)).copy()
    small[..., 3] = np.where(small[..., 3] > 110, 255, 0)
    Image.fromarray(small, 'RGBA').save(path)


def ship(out, parts):
    """One model a part, and one of all that flies. Their order is RK_MODELS in kubejs/startup_scripts/eg_rocket_stand.js."""
    from PIL import Image
    home = Path(__file__).parents[2] / 'kubejs/assets'
    flies = [n for n in parts if n not in ('legs', 'bay_rp1', 'bay_lox')]
    here = lambda text: text.replace('egsf_probe:models/item/', 'egsf:models/item/rocket/').replace('egsf_probe:item/', 'egsf:item/rocket/')
    models = {**{n: model('ship_white', show=(n,), every=parts) for n in parts}, 'whole': model('ship_white', show=flies, every=parts)}
    files = {f'egsf/models/item/rocket/{n}.json': here(json.dumps({k: v for k, v in m.items() if k != 'display'}, indent=1)) for n, m in models.items()}
    for path, data in obj_files(out, 'ship_white').items():
        files[path.replace('assets/egsf_probe/', 'egsf/').replace('/item/', '/item/rocket/')] = here(data) if isinstance(data, str) else data
    block = {'credit': 'Expedition Guild, scripts/art/build_lifting_body.py', 'parent': 'minecraft:block/block', 'loader': 'forge:obj', 'model': 'egsf:models/block/rocket_console.obj',
             'flip_v': True, 'automatic_culling': False, 'render_type': 'minecraft:solid', 'textures': {'particle': 'egsf:block/rocket_console'}}
    for name, lid in (('rocket_console_model', 'shut'), ('rocket_console_open', 'up')):
        files[f'egsf/models/block/{name}.json'] = json.dumps({**block, 'visibility': {n: n in ('desk', lid) for n in ('desk', 'shut', 'up')}}, indent=1)
    files['egsf/models/block/rocket_console.obj'] = (out / 'rocket_console.obj').read_text()
    files['egsf/models/block/rocket_console.mtl'] = (out / 'rocket_console.mtl').read_text().replace('map_Kd rocket_console.png', 'map_Kd egsf:block/rocket_console')
    files['egsf/textures/block/rocket_console.png'] = (out / 'rocket_console.png').read_bytes()
    # Ad Astra's own rocket: nothing to see, eg_rocket_stand.js draws ours in its place; the item gets a flat picture
    Image.new('RGBA', (16, 16)).save(out / 'clear.png')
    files['ad_astra/textures/entity/rocket/tier_1_rocket.png'] = (out / 'clear.png').read_bytes()
    files['ad_astra/models/item/tier_1_rocket.json'] = json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'egsf:item/tier_1_rocket'}}, indent=1)
    drawn = Path(__file__).parents[2] / '.claude/art-briefs/rocket/art/tier_1_rocket.png'
    files['egsf/textures/item/tier_1_rocket.png'] = (drawn if drawn.exists() else out / 'icon.png').read_bytes()
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(data.encode() if isinstance(data, str) else data)
    print(len(files), 'files;', ' '.join(models))


if __name__ == '__main__':
    out = Path(sys.argv[1])
    parts = build()
    fixed = ('hull_1', 'hull_2', 'hull_3', 'hull_4', 'circuit', 'tiles', 'nose')
    picture, shown = painted(parts, [fixed] + [(n,) for n in parts if n not in fixed], {**BASE, **LOOK}, LIT, density=12, scale=SCALE, warm=('lamp',),
                             spill=((5, 12, 15), (92, 52, 14)), width=512, gloss=1, spark=.015, shine=shine)
    write_obj(out, 'ship_white', picture, shown, still=tuple(parts), by='build_lifting_body.py', lift=.25, crease=40)
    print('ship', sum(len(f) for f in shown.values()), picture.shape)
    c, flies = (0, 5.4, 0), {n: f for n, f in shown.items() if n not in ('bay_rp1', 'bay_lox')}
    views(picture, flies, out / 'white.png', [(0, 0, 800, 900, 215, 12, 72, c, 0), (800, 0, 800, 900, 35, 8, 72, c, 0)], LIT, width=1600)
    views(picture, shown, out / 'white_tail.png', [(0, 0, 700, 700, 205, -35, 130, (0, 1, 0), 0)], LIT, width=700)
    models = {k + 1: (f'ship_{n}', model('ship_white', show=(n,), every=parts, gui=.05)) for k, n in enumerate(parts)}
    test_pack(out / 'probe_white.zip', models, obj_files(out, 'ship_white'))
    icon(picture, shown, out / 'icon.png')
    write_console(out)
    if '--ship' in sys.argv:
        ship(out, tuple(parts))
