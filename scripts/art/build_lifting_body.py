"""The guild's first ship as a lifting body, standing on its tail to launch.
    python3 scripts/art/build_lifting_body.py <folder>
DRAFT by Claude, 2026-12-29, after the Project Maintainer's pick of the X-33 and
VentureStar as the model to follow: only the kind of shape (a wedge with four
fins and a linear aerospike), none of their marks.

Units are eighths of a block; z is up and the nose, x the width, y the back.
It is built from the inside out: engine and thrust frame, the two tanks, then
the shell closes round them in two halves, cabin, belly tiles, nose, fins.
"""
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from obj_model import Mesh, model, obj_files, painted, rx, rz, test_pack, views, write_obj  # noqa: E402

BASE = {'steel': (84, 86, 108), 'dark': (46, 48, 62), 'gold': (226, 166, 66), 'copper': (196, 108, 62), 'tube': (150, 76, 44),
        'frost': (214, 228, 238), 'kero': (150, 112, 60), 'tile': (52, 50, 60), 'tile2': (66, 62, 72), 'cap': (96, 34, 30), 'soot': (30, 28, 34), 'lamp': (255, 209, 102)}
LOOKS = {'white': {'shell': (226, 226, 230), 'shell2': (208, 210, 218), 'edge': (24, 44, 84)},
         'navy': {'shell': (34, 64, 108), 'shell2': (40, 74, 122), 'edge': (18, 34, 66)}}
LIT = ('lamp',)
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


ROUND = np.linspace(0, 2 * pi, 29)
RIGHT, LEFT, UNDER = np.linspace(-.12, pi / 2, 9), np.linspace(pi / 2, pi + .12, 9), np.linspace(pi + .12, 2 * pi - .12, 11)


def paper(z, a, i, j):
    """The two halves: light panels, a dark leading edge that steps up towards the nose."""
    side = min(a % (2 * pi), abs(pi - a), abs(2 * pi - a)) if a > -.2 else 0
    side = abs(a) if a < pi / 2 else abs(pi - a)
    return 'edge' if side < .12 + max(0, z - 40) * .013 else 'shell' if (i + j) % 2 else 'shell2'


def engine():
    m = Mesh()
    ramp = [(6.2, 10), (5.2, 7.6), (3.9, 5), (2.7, 2.8), (1.9, 1)]              # the plug the flame runs along, both sides
    for k in range(26):
        x0, x1 = -13 + k, -12 + k
        for (y0, z0), (y1, z1) in zip(ramp, ramp[1:]):
            for s in (1, -1):
                n = np.array([0, s * (z0 - z1), -(y0 - y1)])
                m.quad([(x0, s * y0, z0), (x1, s * y0, z0), (x1, s * y1, z1), (x0, s * y1, z1)], n / np.linalg.norm(n), 'copper' if k % 2 else 'tube')
    m.box((-13, -1.9, .7), (13, 1.9, 1.05), 'dark')                              # its cut-off end
    for x in (-13, 13):
        m.solid([(x - .5, -6.4, 10), (x + .5, -6.4, 10), (x + .5, 6.4, 10), (x - .5, 6.4, 10), (x - .5, -2.4, .4), (x + .5, -2.4, .4), (x + .5, 2.4, .4), (x - .5, 2.4, .4)], 'steel')
    for k in range(10):                                                          # a row of small chambers above and below
        x = -11.7 + k * 2.6
        for s in (1, -1):
            m.box((x - 1.1, s * 5.9, 7.4), (x + 1.1, s * 7.6, 10.6), 'steel')
            m.box((x - .9, s * 6.1, 6.9), (x + .9, s * 7.4, 7.45), 'soot')
    for s in (1, -1):
        m.box((-13.2, s * 7.5, 8.6), (13.2, s * 8, 9.2), 'gold')
    for x in (-16.5, 16.5):                                                      # what it stands on until it flies
        for s in (1, -1):
            m.box((x - .7, s * 3.4 - .7, .6), (x + .7, s * 3.4 + .7, 11), 'steel')
            m.box((x - 1.5, s * 3.4 - 1.5, 0), (x + 1.5, s * 3.4 + 1.5, .8), 'dark')
    return m


def frame():
    m = Mesh()
    loft(m, np.linspace(TAIL, FRAME - .4, 4), ROUND, lambda z, a, i, j: 'edge' if i == 0 or (abs(sin(a)) < .15) else 'shell' if (i + j) % 2 else 'shell2')
    cap(m, TAIL, ROUND, 'soot', False)
    cap(m, FRAME - .4, ROUND, 'dark', True, .6)
    loft(m, [FRAME - .4, FRAME], ROUND, 'gold', .5)
    cap(m, FRAME, ROUND, 'dark', True, .5)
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


def half(angles):
    m = Mesh()
    zs = np.linspace(FRAME, CABIN, 12)
    loft(m, zs, angles, paper)
    s = 1 if angles[0] < 1 else -1
    for z0, z1 in zip(zs, zs[1:]):                                               # the gold spine where they meet
        y0, y1 = skin(z0, pi / 2)[1], skin(z1, pi / 2)[1]
        m.solid([(0, y0 - .3, z0), (s * .7, y0 - .3, z0), (s * .7, y1 - .3, z1), (0, y1 - .3, z1), (0, y0 + .4, z0), (s * .5, y0 + .3, z0), (s * .5, y1 + .3, z1), (0, y1 + .4, z1)], 'gold')
    return m


def cabin():
    m = Mesh()
    top = np.concatenate([RIGHT, LEFT[1:]])
    zs = np.linspace(CABIN, NOSE, 7)
    loft(m, zs, top, paper)
    loft(m, zs, UNDER, lambda z, a, i, j: 'tile' if (i + j) % 2 else 'tile2')
    cap(m, CABIN, ROUND, 'dark', False)
    cap(m, NOSE, ROUND, 'dark', True)
    for a, b in ((.36, .47), (.53, .64)):                                        # two windscreens on the back
        q = [skin(z, k * pi) * (1.02, 1.035, 1) for z, k in ((70, a), (70, b), (75.5, .5 + (b - .5) * .85), (75.5, .5 + (a - .5) * .85))]
        g = [np.array(k) + (0, .12, 0) for k in q]
        c = np.mean(g, 0)
        panel(m, [c + (k - c) * 1.28 - (0, .06, 0) for k in g], 'gold')
        panel(m, g, 'lamp')
    for x in (1, -1):                                                            # attitude thrusters
        p = skin(66, .22 * pi if x > 0 else .78 * pi)
        m.lathe([(1.1, 0), (1.1, .4), (.7, .5), (.7, .2), (0, .2)], 'soot', 10, p, rz(-x * 40) @ rx(-90))
    return m


def belly():
    m = Mesh()
    zs = np.linspace(FRAME, CABIN, 12)
    loft(m, zs, UNDER, lambda z, a, i, j: 'tile' if (i + j) % 2 else 'tile2')
    return m


def nose():
    m = Mesh()
    loft(m, [NOSE, 83.2], ROUND, 'gold')
    loft(m, [83.2, 85, 87, 88.4, 89.3], ROUND, 'cap')
    cap(m, 89.3, ROUND, 'cap', True)
    cap(m, NOSE, ROUND, 'dark', False)
    return m


def blade(outline, thick, Q, o):
    """A fin: outline of (out, z) at the root front, tip front, tip back, root back, with dark edges and a light field."""
    m = Mesh()
    (r0, t0, t1, r1) = [np.array(k, float) for k in outline]
    cuts = (0, .2, .8, 1)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        c = [r0 + (r1 - r0) * a, t0 + (t1 - t0) * a, t0 + (t1 - t0) * b, r0 + (r1 - r0) * b]
        h = [thick * (.35 if k in (0, 1) else 1) for k in (a, a, b, b)]
        h[1], h[2] = h[1] * .6, h[2] * .6
        m.solid([Q @ np.array((u, -t, z)) + o for (u, z), t in zip(c, h)] + [Q @ np.array((u, t, z)) + o for (u, z), t in zip(c, h)], 'shell' if i == 1 else 'edge')
    d = (t0 - r0) / np.linalg.norm(t0 - r0)
    out = np.array([-d[1], d[0]]) * (.5 if d[0] > 0 else -.5)
    c = [r0, t0, t0 + out, r0 + out]
    m.solid([Q @ np.array((u, -.32, z)) + o for u, z in c] + [Q @ np.array((u, .32, z)) + o for u, z in c], 'gold')
    return m


def star(m, z, long, wide):
    y = lambda k: skin(k, pi / 2)[1]
    tips = [(0, long), (wide, 0), (0, -long), (-wide, 0)]
    for i in range(4):
        (x0, z0), (x1, z1) = tips[i], tips[(i + 1) % 4]
        dx, dz = (x0 + x1) * .2, (z0 + z1) * .2
        for a, b in (((x0, z0), (dx, dz)), ((dx, dz), (x1, z1))):
            p = [np.array(k) for k in ((0, y(z) + 1.3, z), (a[0], y(z + a[1]) + .5, z + a[1]), (b[0], y(z + b[1]) + .75, z + b[1]))]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            m.quad([*p, p[2]], n / np.linalg.norm(n) * np.sign(n[1]), 'gold')


def build():
    right, left = half(RIGHT), half(LEFT)
    wing = [(0, 31), (24, 13), (24, 7), (0, 11)]
    tail = [(0, 29), (13, 15), (13, 9), (0, 13)]
    fins = {}
    for n, s in (('right', 1), ('left', -1)):
        turn = np.diag([s, 1, 1])
        fins['wing_' + n] = blade(wing, .95, turn @ rz(22), np.array([s * 18.2, .5, 0]))
        fins['fin_' + n] = blade(tail, .7, turn @ rz(78), np.array([s * 10.5, 9.2, 0]))
    hub = Mesh()
    star(hub, 52, 6, 3.6)
    left.faces += hub.faces
    parts = {'engine': engine(), 'hull_1': frame(), 'bay_rp1': tank(FRAME + .5, SPLIT - 1, (-7.6, 7.6), 6.4, 'kero'), 'bay_lox': tank(SPLIT, CABIN - .6, (0,), 6.2, 'frost'),
             'hull_2': left, 'hull_3': right, 'hull_4': cabin(), 'tiles': belly(), 'nose': nose(), **fins}
    for m in parts.values():
        m.turned(rx(-90))                                                        # nose up; the back looks to -z
    return parts


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for look, paint in LOOKS.items():
        parts = build()
        groups = [('hull_1', 'hull_2', 'hull_3', 'hull_4', 'tiles', 'nose')] + [(n,) for n in parts if n not in ('hull_1', 'hull_2', 'hull_3', 'hull_4', 'tiles', 'nose')]
        picture, shown = painted(parts, groups, {**BASE, **paint}, LIT, density=12, scale=SCALE, warm=LIT, spill=((92, 62, 14), (92, 52, 14)), width=512, gloss=.25)
        write_obj(out, 'ship_' + look, picture, shown, still=tuple(parts), by='build_lifting_body.py')
        print(look, sum(len(f) for f in shown.values()), picture.shape)
        c = (0, 5.4, 0)
        bones = {n: shown[n] for n in ('engine', 'hull_1', 'bay_rp1', 'bay_lox', 'hull_2')}
        views(picture, shown, out / f'{look}.png', [(0, 0, 760, 800, 205, 14, 62, c, 0), (760, 0, 700, 800, 25, 8, 62, c, 0)], LIT, width=1460)
        views(picture, bones, out / f'{look}_open.png', [(0, 0, 700, 700, 205, 14, 62, (0, 4, 0), 0)], LIT, width=700)
        views(picture, shown, out / f'{look}_tail.png', [(0, 0, 700, 700, 205, -30, 95, (0, 1.6, 0), 0)], LIT, width=700)
        models = {k + 1: (f'ship_{n}', model('ship_' + look, show=(n,), every=parts, gui=.05)) for k, n in enumerate(parts)}
        test_pack(out / f'probe_{look}.zip', models, obj_files(out, 'ship_' + look))
