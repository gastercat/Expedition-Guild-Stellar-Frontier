"""The guild's own first rocket, in the sections it is put together from.
    python3 scripts/art/build_rocket.py <folder>
DRAFT by Claude, 2026-12-29: a stand-in to try the assembly with, until the
Project Maintainer's own design. Writes rocket.obj/.mtl/.png, previews, and
probe.zip for the game (.claude/skills/guild-model/mesh.md).

Units are eighths of a block; the pad is at 0. It is a kerosene and liquid
oxygen rocket, laid out as such rockets are:
engine: a bell cooled by the kerosene in its tubes, turbopump and its exhaust
hull_1: thrust section    bay_rp1: kerosene    hull_2: between the tanks
bay_lox: oxygen, colder, above the kerosene, white with frost
hull_3: guidance (circuit board) and the attitude thrusters    hull_4: cabin
nose: gyroscope    fins: it also stands on them
"""
import sys
from math import cos, radians, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from obj_model import Mesh, model, obj_files, painted, rx, rz, test_pack, views, write_obj  # noqa: E402

COLOURS = {'navy': (34, 64, 108), 'deep': (18, 34, 66), 'steel': (84, 86, 108), 'dark': (46, 48, 62), 'gold': (226, 166, 66),
           'copper': (196, 108, 62), 'tube': (150, 76, 44), 'frost': (214, 228, 238), 'tile': (96, 34, 30),
           'soot': (30, 28, 34), 'lamp': (255, 209, 102)}
LIT = ('lamp',)
SCALE = 1 / 8
R, N = 8, 16                       # of the body, and its sides
AT = {'skirt': 13, 'hull_1': 19, 'bay_rp1': 27, 'hull_2': 43, 'bay_lox': 48, 'hull_3': 66, 'hull_4': 73, 'nose': 84}
TOP = 100


def drum(m, z0, z1, mat, r=R, seam='gold'):
    """A closed length of the body, its rims cut back so that a joint shows."""
    m.lathe([(0, z0), (r - .5, z0), (r - .5, z0 + .35), (r, z0 + .6), (r, z1 - .6), (r - .5, z1 - .35), (r - .5, z1), (0, z1)], mat, N)
    if seam:
        m.lathe([(r, z1 - 1.5), (r + .22, z1 - 1.35), (r + .22, z1 - .85), (r, z1 - .7)], seam, N)


def along(m, z0, z1, mat, angle, x=0, w=.7, h=.7, r=R):
    """A box that lies along the body."""
    m.box((x - w, r - .3, z0), (x + w, r + h, z1), mat, rz(angle))


def pipe(m, a, b, r, mat, n=8):
    a, b = np.array(a, float), np.array(b, float)
    z = (b - a) / np.linalg.norm(b - a)
    x = np.cross(z, (0, 1, 0) if abs(z[1]) < .9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    m.lathe([(0, 0), (r, 0), (r, np.linalg.norm(b - a)), (0, np.linalg.norm(b - a))], mat, n, a, np.stack([x, np.cross(z, x), z], 1))


def star(m, z, angle, long, wide, r=R):
    """The guild's four-pointed star, flat on the body."""
    tips = [(0, long), (wide, 0), (0, -long), (-wide, 0)]
    for i in range(4):
        (x0, z0), (x1, z1) = tips[i], tips[(i + 1) % 4]
        dx, dz = (x0 + x1) * .2, (z0 + z1) * .2
        for a, b in (((x0, z0), (dx, dz)), ((dx, dz), (x1, z1))):
            p = [(0, r + .75, z), (a[0], r + .12, z + a[1]), (b[0], r + .3, z + b[1])]
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
            n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
            Q = rz(angle)
            m.quad([Q @ np.array(k) for k in p + [p[2]]], Q @ n, 'gold')


def engine():
    m = Mesh()
    bell = [(1.7, 9.6), (2.1, 8.6), (3.1, 7), (4.3, 5), (5.1, 3), (5.5, 1.4)]
    m.lathe(bell[::-1], ['copper', 'tube'], 32)                                       # the cooling tubes
    m.lathe([(r - .35, z) for r, z in bell], 'soot', 32)                              # seen from below
    m.lathe([(5.15, 1.4), (5.5, 1.4)][::-1], 'gold', 32)                              # its lip
    for z, r in ((1.5, 5.5), (4.8, 4.45), (7.6, 2.85)):
        m.lathe([(r, z - .35), (r + .4, z - .2), (r + .4, z + .2), (r, z + .35)], 'gold', 32)
    m.lathe([(1.7, 9.6), (2.7, 10.6), (2.7, 13), (0, 13.4)], 'steel', 16)
    m.lathe([(0, 9.4), (1.2, 9.4), (1.5, 9.9), (1.5, 12), (0, 12.4)], 'dark', 10, (4.4, 0, 0))       # turbopump
    pipe(m, (4.4, 0, 9.5), (4.4, 0, 8.4), .8, 'gold')
    pipe(m, (4.4, 0, 8.4), (6.5, 0, 5.4), .62, 'steel')
    pipe(m, (6.5, 0, 5.6), (6.5, 0, 2.8), .62, 'soot')
    pipe(m, (4.4, 0, 11.6), (1.5, 0, 11.6), .55, 'copper')
    pipe(m, (-3.4, 0, 13), (-3.4, 0, 8.6), .5, 'copper')
    pipe(m, (-3.4, 0, 8.7), (-2, 0, 7.7), .5, 'copper')
    z = AT['skirt']
    m.lathe([(R - .6, z), (R, z + .4), (R, AT['hull_1'] - .6), (R - .5, AT['hull_1'] - .35), (R - .5, AT['hull_1']), (0, AT['hull_1'])], 'dark', N)
    m.lathe([(R - .6, z), (R - .9, z + 2.5), (0, z + 2.5)][::-1], 'soot', N)
    m.lathe([(R, z + .5), (R + .25, z + .7), (R + .25, z + 1.4), (R, z + 1.6)], 'gold', N)
    for i in range(8):
        along(m, z + 2, z + 5, 'steel', i * 45, w=1.2, h=.25)
    return m


def hull_1():
    m = Mesh()
    drum(m, AT['hull_1'], AT['bay_rp1'], 'steel')
    for i in range(16):
        along(m, AT['hull_1'] + 1.2, AT['bay_rp1'] - 2, 'dark', i * 22.5, w=.45, h=.3)
    return m


def bay(name, end, mat, bands, rim):
    m = Mesh()
    drum(m, AT[name], AT[end], mat)
    for k in range(1, bands + 1):
        z = AT[name] + (AT[end] - AT[name]) * k / (bands + 1)
        m.lathe([(R, z - .3), (R + .14, z - .15), (R + .14, z + .15), (R, z + .3)], rim, N)
    along(m, AT[name] + .3, AT[end] - .3, 'steel', 45, w=.8, h=.8)                     # the raceway: cables past the tanks
    along(m, AT[name] + .3, AT[end] - .3, 'copper', 225, w=.55, h=.7)                  # the feed line
    return m


def hull_2():
    m = Mesh()
    a, b = AT['hull_2'], AT['bay_lox']
    drum(m, a, b, 'dark', seam=None)
    for i in range(16):                                                                # an open truss look between the tanks
        Q = rz(i * 22.5)
        lean = 1.2 if i % 2 else -1.2
        m.solid([Q @ np.array(p) for p in ((-.25 - lean, R - .2, a + .7), (.25 - lean, R - .2, a + .7), (.25 + lean, R - .2, b - .7), (-.25 + lean, R - .2, b - .7),
                                           (-.25 - lean, R + .3, a + .7), (.25 - lean, R + .3, a + .7), (.25 + lean, R + .3, b - .7), (-.25 + lean, R + .3, b - .7))], 'gold')
    return m


def hull_3():
    m = Mesh()
    a, b = AT['hull_3'], AT['hull_4']
    drum(m, a, b, 'navy')
    for i in range(4):
        Q = rz(i * 90 + 45)
        m.box((-1.3, R - .3, a + 1.6), (1.3, R + .8, a + 4.6), 'steel', Q)             # attitude thrusters, four of them
        for dx, dz in ((1.6, 0), (-1.6, 0), (0, 1.9), (0, -1.9)):
            m.box((dx - .4, R, a + 3.1 + dz - .4), (dx + .4, R + .7, a + 3.1 + dz + .4), 'soot', Q)
        along(m, a + 2, a + 4.8, 'dark', i * 90, w=2, h=.25)
        along(m, a + 3.2, a + 3.6, 'lamp', i * 90, w=1.4, h=.36)
    return m


def hull_4():
    m = Mesh()
    a, b = AT['hull_4'], AT['nose']
    drum(m, a, b, 'navy')
    star(m, (a + b) / 2, 0, 4.2, 2.7)
    star(m, (a + b) / 2, 180, 4.2, 2.7)
    for angle in (90, 270):                                                            # round windows
        Q = rz(angle)
        m.lathe([(0, 0), (2, 0), (2, .75), (1.45, .95), (1.45, .6), (0, .6)], 'gold', 12, Q @ np.array([0, R - .3, (a + b) / 2 + .6]), Q @ rx(-90))
        m.lathe([(1.4, .72), (0, .72)], 'lamp', 12, Q @ np.array([0, R - .3, (a + b) / 2 + .6]), Q @ rx(-90))
    return m


def tiles():
    """The dragonsteel heat tiles: a collar in front of the cabin."""
    m = Mesh()
    for row in range(2):
        for i in range(16):
            z, turn = AT['nose'] - 3.6 + row * 1.5, rz((i + .5 * row) * 22.5)
            m.box((-1.45, R - .1, z), (1.45, R + .3 + .1 * row, z + 1.35), 'tile', turn)
    return m


def nose():
    m = Mesh()
    a, h = AT['nose'], 13
    rho = (R * R + h * h) / (2 * R)                                                    # a tangent ogive, as a real nose cone
    curve = [((rho * rho - (h * k / 8) ** 2) ** .5 + R - rho, a + .6 + h * k / 8) for k in range(8)]
    m.lathe([(0, a), (R - .5, a), (R - .5, a + .35)] + curve, 'navy', N)
    tip = curve[-1]
    m.lathe([tip, (tip[0] + .35, tip[1] + .1), (tip[0] + .2, tip[1] + .8), (.35, tip[1] + 2.2), (.25, TOP), (0, TOP + .5)], 'gold', N)
    r3, z3 = curve[3]
    m.lathe([(r3, z3 - .3), (r3 + .3, z3 - .2), (r3 + .15, z3 + .3), (r3 - .1, z3 + .4)], 'gold', N)
    return m


def fin(angle):
    """Swept, thin at the edge, with a foot: the rocket stands on four."""
    m, Q = Mesh(), rz(angle)
    outline = [(R - .4, 30), (15, 12), (16.4, 1), (13.4, 1), (11.8, 9), (R - .4, 15)]
    for i, j, k, l in ((0, 1, 4, 5), (1, 2, 3, 4)):
        c = [outline[n] for n in (i, j, k, l)]
        half = [.7, .25, .55, .8] if i == 0 else [.25, .3, .5, .55]
        m.solid([Q @ np.array((-t, y, z)) for (y, z), t in zip(c, half)] + [Q @ np.array((t, y, z)) for (y, z), t in zip(c, half)], 'navy')
    for (y0, z0), (y1, z1) in ((outline[0], outline[1]), (outline[1], outline[2])):    # the gold leading edge
        d = np.array([z0 - z1, y1 - y0]) / np.hypot(z0 - z1, y1 - y0) * .45
        c = [(y0, z0), (y1, z1), (y1 + d[0], z1 + d[1]), (y0 + d[0], z0 + d[1])]
        m.solid([Q @ np.array((-.42, y, z)) for y, z in c] + [Q @ np.array((.42, y, z)) for y, z in c], 'gold')
    m.box((-1.3, 13, 0), (1.3, 17, 1.1), 'steel', Q)
    return m


def build():
    parts = {'engine': engine(), 'hull_1': hull_1(), 'bay_rp1': bay('bay_rp1', 'hull_2', 'deep', 3, 'navy'), 'hull_2': hull_2(),
             'bay_lox': bay('bay_lox', 'hull_3', 'frost', 3, 'steel'), 'hull_3': hull_3(), 'hull_4': hull_4(), 'tiles': tiles(), 'nose': nose(),
             **{f'fin_{i + 1}': fin(i * 90) for i in range(4)}}
    for m in parts.values():
        m.turned(rx(-90))
    return parts


if __name__ == '__main__':
    out = Path(sys.argv[1])
    parts = build()
    picture, shown = painted(parts, [(n,) for n in parts], COLOURS, LIT, density=14, scale=SCALE, warm=LIT, spill=((92, 62, 14), (92, 52, 14)), width=512, gloss=1,
                             same={f'fin_{i}': 'fin_1' for i in (2, 3, 4)})
    write_obj(out, 'rocket', picture, shown, still=tuple(parts), by='build_rocket.py')
    print({n: len(f) for n, f in shown.items()}, sum(len(f) for f in shown.values()), picture.shape)
    centre = (0, 6.3, 0)
    views(picture, shown, out / 'view.png', [(0, 0, 520, 1000, 25, 8, 74, centre, 0), (520, 0, 520, 1000, 70, 8, 74, centre, 1),
                                             (1040, 0, 560, 500, 30, -28, 130, (0, 1.6, 0), 0), (1040, 500, 560, 500, 20, 12, 130, (0, 10.4, 0), 0)], LIT, width=1600)
    models = {k + 1: ('rocket_' + n, model('rocket', show=(n,), every=parts, gui=.05)) for k, n in enumerate(parts)}
    test_pack(out / 'probe.zip', models, obj_files(out, 'rocket'))
