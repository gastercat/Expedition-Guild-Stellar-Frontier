"""天穹裁決 · 墜星, the orbital cannon, as a mesh (OBJ).

    python3 -I scripts/art/build_falling_star.py [--preview preview.png]

Writes falling_star.obj and .mtl to .claude/art-briefs/falling_star/, outside
the pack: the shape is settled, but nothing in the game loads it yet. What was
decided and what is left is in falling_star_brief.md in that folder. Needs
numpy, and Pillow for the preview.

Shape: Project Maintainer, 2026-12-23, over several rounds, last after concept
art by Rena.

- The barrel lies along Z: muzzle at -Z, up is +Y. The origin is on the axis,
  at the rear end of the hull. The star stands behind it, across the barrel.
- The parts are drawn in units of their own; the file is in blocks, at full
  size (BLOCK). Every part is an object: rails, hull, joint, wheel, wing_1 to
  wing_6, thrusters. Joint, wheel, wings and thrusters are meant to turn
  together around Z; the hull and the rails stay still.
- Plain colours, one material each. No UV yet.
- A mesh and not boxes, because boxes only give stairs for the slanted edges.
  Forge 1.20.1 has an OBJ loader (net.minecraftforge.client.model.obj.ObjLoader,
  registered as "obj"); this pack has not used it so far.

No random numbers: the same script writes the same files.
"""
import argparse
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

OUT = Path('.claude/art-briefs/falling_star')
BLOCK = 2 / 3                      # blocks per unit: about 120 blocks long
COLOURS = {'steel': (84, 86, 108), 'steel_light': (98, 101, 126), 'dark': (56, 57, 74), 'seam': (40, 41, 54),
           'white': (232, 224, 212), 'gold': (228, 172, 72), 'crystal': (240, 79, 176), 'crystal_light': (255, 150, 220)}
STEEL, STEEL2, DARK, SEAM, WHITE, GOLD, PINK, LIGHT = COLOURS
H3 = 3 ** .5 / 2
I = np.eye(3)
WHEEL = 8                          # how far the star stands behind the hull
RAIL, SLOT = 8, 2.1                # the rails' hexagon, and half the slot between them
WING_TILT = 18                     # degrees the wings lean back
THICK = 1.7                        # half the thickness of a wing


def rx(a):
    a = radians(a)
    return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])


def ry(a):
    a = radians(a)
    return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])


def rz(a):
    a = radians(a)
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])


def side(s):
    """A frame on the hull's side s: x runs up, y out of the side, z along the barrel."""
    return np.array([[0, s, 0], [1, 0, 0], [0, 0, 1.]])


def half_hexagon(r, slot):
    return [(-r + slot / 3 ** .5, slot), (-r / 2, r * H3), (r / 2, r * H3), (r - slot / 3 ** .5, slot)]


class Mesh:
    """Faces of one part: (four corners, outward normal, material). A triangle
    repeats its last corner. Q turns a shape, o moves it."""

    def __init__(self):
        self.faces = []

    def quad(self, points, normal, mat):
        self.faces.append((np.array(points, float), np.array(normal, float), mat))

    def solid(self, points, mat):
        """Any six-sided block: four corners, then the four opposite them."""
        p = np.array(points, float)
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            q = p[list(f)]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            n /= np.linalg.norm(n)
            self.quad(q, n if n @ (q.mean(0) - p.mean(0)) > 0 else -n, mat)

    def box(self, low, high, mat, Q=I, o=(0, 0, 0)):
        """A box between two corners. Large ones get chamfered edges."""
        low, high, o = np.minimum(low, high) * 1., np.maximum(low, high) * 1., np.array(o, float)
        size, middle = high - low, (low + high) / 2
        v = min(.28, size.min() * .14) if size.min() >= 1.2 else 0

        def corner(axis, signs):                       # as the face across axis has it
            return Q @ (middle + np.array(signs) * (size / 2 - v * (np.arange(3) != axis))) + o

        def signs(*pairs):
            out = [0, 0, 0]
            for k, e in pairs:
                out[k] = e
            return out

        for axis in range(3):
            a, b = [k for k in range(3) if k != axis]
            for e in (1, -1):
                self.quad([corner(axis, signs((axis, e), (a, u), (b, w))) for u, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))],
                          Q @ np.array(signs((axis, e))), mat)
            for u in (1, -1) if v else ():
                for w in (1, -1):
                    self.quad([corner(f, signs((axis, e), (a, u), (b, w))) for e, f in ((1, a), (1, b), (-1, b), (-1, a))],
                              Q @ np.array(signs((a, u), (b, w))) / 2 ** .5, mat)
        for x, y, z in [(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)] if v else ():
            p = [corner(k, (x, y, z)) for k in range(3)]
            self.quad(p + [p[2]], Q @ np.array([x, y, z]) / 3 ** .5, mat)

    def lathe(self, profile, mat, n=8, o=(0, 0, 0), Q=I):
        """A profile of (radius to the flat, z) turned round Z in n sides. A
        list of materials goes round the sides."""
        t = (np.arange(n + 1) + .5) * 2 * pi / n
        rim, o = np.stack([np.sin(t), np.cos(t)], 1) / cos(pi / n), np.array(o, float)
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            length = np.hypot(r1 - r0, z1 - z0)
            for i in range(n):
                a = t[i] + pi / n
                normal = np.array([sin(a) * (z1 - z0), cos(a) * (z1 - z0), -(r1 - r0)]) / length
                p = [(*rim[i] * r0, z0), (*rim[i + 1] * r0, z0), (*rim[i + 1] * r1, z1), (*rim[i] * r1, z1)]
                if r0 < 1e-6:
                    p = [p[0], p[2], p[3], p[3]]
                elif r1 < 1e-6:
                    p = [p[0], p[1], p[2], p[2]]
                self.quad([Q @ np.array(k) + o for k in p], Q @ normal, mat[i % len(mat)] if isinstance(mat, list) else mat)

    def ring(self, r, z0, z1, mat, n=8, o=(0, 0, 0)):
        """A disc or a cylinder with chamfered rims."""
        v = min(.25, (z1 - z0) * .2, r * .1)
        self.lathe([(0, z0), (r - v, z0), (r, z0 + v), (r, z1 - v), (r - v, z1), (0, z1)], mat, n, o)

    def hoop(self, r, z0, z1, n=8, o=(0, 0, 0)):
        """A gold hoop: two raised lips and a dark groove between them."""
        k, a, b = lambda t: z0 + (z1 - z0) * t, r - .3, r - .5
        self.lathe([(0, z0), (r - .18, z0), (r, k(.07)), (r, k(.22)), (a, k(.32)), (a, k(.42)), (b, k(.44))], GOLD, n, o)
        self.lathe([(b, k(.44)), (b, k(.56))], SEAM, n, o)
        self.lathe([(b, k(.56)), (a, k(.58)), (a, k(.68)), (r, k(.78)), (r, k(.93)), (r - .18, z1), (0, z1)], GOLD, n, o)

    def gem(self, r, z0, z1, o=(0, 0, 0), Q=I):
        """A cut crystal from z0, its point past z1."""
        length, back = abs(z1 - z0) * 1.25, z1 < z0
        z = -z0 if back else z0
        self.lathe([(r * .78, z), (r, z + length * .22), (r * .62, z + length * .55), (0, z + length)], [PINK, LIGHT], 6, o,
                   Q @ np.diag([-1, 1, -1.]) if back else Q)

    def plates(self, x0, x1, z0, z1, y, mat, Q=I, cols=(1,), rows=(1,), h=.34, bolts=False):
        """A face at height y split into bevelled panels with seams between."""
        seam = .12
        xs = x0 + (x1 - x0) * np.cumsum((0,) + tuple(cols)) / sum(cols)
        zs = z0 + (z1 - z0) * np.cumsum((0,) + tuple(rows)) / sum(rows)
        for a, b in zip(xs + seam, xs[1:] - seam):
            for e, f in zip(zs + seam, zs[1:] - seam):
                v = min(.3, (b - a) / 5, (f - e) / 5)
                self.solid([Q @ np.array(p) for p in ((a, y, e), (b, y, e), (b, y, f), (a, y, f), (a + v, y + h, e + v),
                                                      (b - v, y + h, e + v), (b - v, y + h, f - v), (a + v, y + h, f - v))], mat)
        for x, z in [(x, z) for x in (x0 + .6, x1 - .6) for z in (z0 + .6, z1 - .6)] if bolts else ():
            self.lathe([(.22, 0), (.16, .16), (0, .16)], GOLD, 6, Q @ np.array([x, y + h, z]), Q @ rx(-90))

    def star(self, size, Q, o, h):
        """Four sharp points with a ridge each, facing Q's +Y."""
        o = np.array(o, float)
        top, up = Q @ np.array([0, h * 2.2, 0]) + o, Q @ np.array([0, 1, 0])
        point = [Q @ (np.array([sin(i * pi / 4), 0, cos(i * pi / 4)]) * size * (.24 if i % 2 else 1)) + o for i in range(9)]
        for a, b in zip(point, point[1:]):
            n = np.cross(a - top, b - top)
            n /= np.linalg.norm(n)
            self.quad([top, a, b, b], n if n @ up > 0 else -n, GOLD)

    def shell(self, r, t, z0, z1, mat, slot):
        """The outer faces of a hexagon split by a slot, t thick, mitred."""
        outer, inner = half_hexagon(r, slot), half_hexagon(r - t / H3, slot)
        for s in (1, -1):
            for k in range(3):
                self.solid([(x, s * y, z) for z in (z0, z1) for x, y in (outer[k], outer[k + 1], inner[k + 1], inner[k])], mat)

    def core(self, r, z0, z1, slot):
        for s in (1, -1):
            self.solid([(x, s * y, z) for z in (z0, z1) for x, y in half_hexagon(r, slot)], DARK)

    def wedge(self, w0, z0, z1, y0, w1, z2, z3, y1, mat):
        """A block along the barrel whose top differs from its bottom."""
        self.solid([(-w0, y0, z0), (w0, y0, z0), (w0, y0, z1), (-w0, y0, z1), (-w1, y1, z2), (w1, y1, z2), (w1, y1, z3), (-w1, y1, z3)], mat)


# ---- parts ---------------------------------------------------------------
def rails():
    m, r, g = Mesh(), RAIL, SLOT
    m.core(r - .6, -131, -44, g)
    m.shell(r, .8, -131, -44, STEEL, g)
    faces = [(s, a) for s in (0, 180) for a in (0, -60, 60)]
    for i in range(6):                                 # white panels in two layouts, a hoop after each
        z1 = -54 - i * 12.6
        z0 = z1 - 11
        for s, a in faces:
            Q, y = rz(s + a), r * H3 - .02
            x0 = -r / 2 + .45 + (g / H3 if a == 60 else 0)
            x1 = r / 2 - .45 - (g / H3 if a == -60 else 0)
            if i % 2:
                m.plates(x0, x1, z0 + .2, z1 - .2, y, WHITE, Q, rows=(1.3, 5, 1.3))
                x = (x0 + x1) / 2
                for k in (-1, 1):
                    m.box((x + k * 1.35, y + .34, z0 + 3), (x + k * 1.5, y + .42, z1 - 3), GOLD, Q)
                m.box((x - .5, y + .3, z0 + 4), (x + .5, y + .5, z1 - 4), STEEL, Q)
            else:
                m.plates(x0, x1, z0 + .2, z1 - .2, y, WHITE, Q, cols=(1, 3.2, 1), rows=(2.2, 1), bolts=True)
        if i < 5:
            m.shell(r + .35, .8, z0 - 1.5, z0 - .1, GOLD, g)
            m.shell(r + .7, .8, z0 - 1.5, z0 - 1.15, GOLD, g)
            m.shell(r + .7, .8, z0 - .45, z0 - .1, GOLD, g)

    # muzzle: whole gold faces, cut at a slant that reaches furthest at the slot
    back, top, tip, edge = -128.1, -138, -149, r / 2 - g / H3
    corner = r / 2 + .3
    slant = lambda x: top + (tip - top) * (x + corner) / (edge + corner)
    for s in (0, 180):
        for y0, y1, mat, z in ((r * H3 - .9, r * H3 - .05, DARK, -131), (r * H3 - .1, r * H3 + .95, GOLD, back)):
            m.box((-corner, y0, top), (corner, y1, z), mat, rz(s))
            for a, k in ((-60, 1), (60, -1)):
                m.solid([rz(s + a) @ np.array([k * x, y, e]) for y in (y0, y1)
                         for x, e in ((-corner, z), (edge, z), (edge, tip), (-corner, top))], mat)
        y = r * H3 + .93
        m.plates(-r / 2 + .2, r / 2 - .2, top + .6, back - .4, y, GOLD, rz(s), cols=(1, 3, 1), rows=(3, 1), h=.3)
        strips = [-r / 2 + .2, -r / 2 + 1.6, edge - 1.5, edge - .15]
        for a, k in ((-60, 1), (60, -1)):
            for x0, x1 in zip(strips, strips[1:]):
                for front, z1 in ((None, -133.4), (-133.1, back - .4)):
                    for v, h in ((0, .17), (.2, .3)):
                        xa, xb = x0 + .12 + v, x1 - .12 - v
                        end = lambda x: slant(x) + .55 + v if front is None else front + v
                        m.solid([rz(s + a) @ np.array([k * x, yy, z]) for yy in (y, y + h)
                                 for x, z in ((xa, z1 - v), (xb, z1 - v), (xb, end(xb)), (xa, end(xa)))], GOLD)

    for s in (1, -1):                                  # cut crystals along the slot
        for z in np.arange(-128, -60, 9.2):
            m.box((-3.3, s * (g - .25), z - .3), (3.3, s * g, z + 7.3), STEEL2)
            ends = [(1.5, .3, g - .35), (2.9, 1.3, g - .95), (2.9, 1.3, g - .95), (1.5, .3, g - .35)]
            for k, mat in enumerate((LIGHT, PINK, LIGHT)):
                p = []
                for (w, t, y), at in ((ends[k], (0, .18, .82)[k]), (ends[k + 1], (.18, .82, 1)[k])):
                    p.append((w, t, y, z + 7 * at))
                (w0, t0, y0, q0), (w1, t1, y1, q1) = p
                m.solid([(-w0, s * g, q0), (w0, s * g, q0), (w1, s * g, q1), (-w1, s * g, q1),
                         (-t0, s * y0, q0), (t0, s * y0, q0), (t1, s * y1, q1), (-t1, s * y1, q1)], mat)
        for x in (-5, 5):
            m.box((x - .18, s * (g - .2), -131), (x + .18, s * g, -54), GOLD)
    m.ring(1.6, -50, -43, GOLD)                        # the emitter between them
    m.gem(1.3, -50, -58)
    return m


def hull():
    m = Mesh()
    m.ring(8.4, -41, -4, DARK)
    m.ring(9.1, -9, -3.4, STEEL)
    m.ring(9, -41, -37, STEEL)
    m.hoop(9.7, -8.4, -5)
    m.hoop(9, -20.8, -18.2)
    for i in range(8):
        Q = rz(i * 45)
        if i % 2:
            m.plates(-3.3, 3.3, -18, -9.2, 8.38, STEEL, Q, cols=(1, 2.4, 1), rows=(1, 2), bolts=True)
            m.plates(-3.4, 3.4, -40.8, -37.2, 8.95, STEEL, Q, cols=(1, 1))
        elif i in (2, 6):
            m.plates(-3.3, 3.3, -18, -9.2, 8.1, STEEL, Q, cols=(1, 1), rows=(1, 1), h=.2)
            m.plates(-3.4, 3.4, -40.8, -37.2, 8.95, STEEL, Q, cols=(1, 2, 1))
        m.plates(-3.6, 3.6, -4.8, -3.5, 9.05, STEEL2, Q, cols=(1,) * 4, h=.2)

    # clamp that holds the rails
    m.core(9.6, -47, -41, 1.7)
    m.shell(10.4, 1, -47, -41, STEEL, 1.7)
    m.shell(10.9, 1, -47.6, -44.6, GOLD, 1.7)
    m.shell(10.9, 1, -42, -40.2, GOLD, 1.7)
    m.shell(9.2, 1, -52, -47.6, STEEL, 1.8)
    for r, z0, z1, cols in ((9.2, -51.8, -47.8, (1, 2, 1)), (10.4, -44.4, -42.2, (1,) * 5)):
        cut = 1.8 / H3 + .2
        for s in (0, 180):
            for a in (0, -60, 60):
                m.plates(-r / 2 + .4 + (cut if a == 60 else 0), r / 2 - .4 - (cut if a == -60 else 0), z0, z1, r * H3, STEEL, rz(s + a), cols=cols)

    for s in (1, -1):
        gear(m, s)
        window(m, s)
        for t in (1, -1):                              # capacitors, half sunk into the hull
            o = (s * 6.6, t * 6.4, 0)
            m.ring(2.3, -36, -21, STEEL, 16, o)
            m.hoop(2.75, -30.5, -27.5, 16, o)
            m.hoop(2.65, -37, -35.4, 16, o)
            for z in (-34.6, -33.4, -32.2, -26.4, -25.2, -24, -22.8):
                m.ring(2.45, z, z + .55, STEEL2, 16, o)
            m.gem(1.7, -37, -39.6, o)
    tower(m)
    keel(m)
    return m


def gear(m, s):
    o, S = np.array([s * 8.2, 0, -13.6]), np.array([[0, 0, s], [0, 1, 0], [1, 0, 0.]])      # z of S points out of the side
    m.lathe([(0, 0), (4.2, 0), (4.2, .8), (4, 1), (0, 1)], GOLD, 40, o, S)
    m.lathe([(3.4, 1.02), (0, 1.02)], DARK, 40, o, S)
    m.lathe([(1.9, 1), (1.9, 1.5), (1.7, 1.7), (0, 1.7)], GOLD, 16, o, S)
    m.gem(1.35, 1.6, 3.2, o, S)
    for i in range(10):
        m.solid([S @ rz(i * 36) @ np.array(p) + o for p in ((-.95, 4, 0), (.95, 4, 0), (.6, 5.4, 0), (-.6, 5.4, 0),
                                                            (-.95, 4, .95), (.95, 4, .95), (.5, 5.2, .95), (-.5, 5.2, .95))], GOLD)
    for i in range(5):
        for y0, y1 in ((1.7, 3.5), (-3.5, -1.7)):
            m.box((-.3, y0, 1), (.3, y1, 1.5), GOLD, S @ rz(i * 36 + 18), o)


def window(m, s):
    Q = rz(-90 * s)
    m.box((s * 8, -2.6, -36), (s * 8.9, 2.6, -22), STEEL)
    m.box((s * 9, -1.9, -35), (s * 9.4, 1.9, -23), DARK)
    for x0, x1 in ((-2.6, -1.95), (1.95, 2.6)):
        m.plates(x0, x1, -36, -22, 8.9, STEEL2, Q, rows=(1,) * 5, h=.3)
    for z0, z1 in ((-22.9, -22), (-36, -35.1)):
        m.plates(-1.9, 1.9, z0, z1, 8.9, GOLD, Q, h=.35)
    for i in range(5):                                 # one long crystal, cut along its length
        (a0, e0), (a1, e1) = ((.35, 9.45) if k in (0, 5) else (1.55, 10.2) for k in (i, i + 1))
        z0, z1 = -34.6 + i * 2.32, -34.6 + (i + 1) * 2.32
        for t in (1, -1):
            m.solid([(s * 9, 0, z0), (s * 9, t * a0, z0), (s * 9, t * a1, z1), (s * 9, 0, z1), (s * e0, 0, z0),
                     (s * (e0 - .35), t * a0 * .75, z0), (s * (e1 - .35), t * a1 * .75, z1), (s * e1, 0, z1)], (PINK, LIGHT)[(i + (t > 0)) % 2])


def tower(m):
    """The aiming tower, a low fairing on the back of the hull."""
    m.wedge(5.6, -35, -2.6, 7.4, 4.4, -32, -5, 9.6, DARK)
    m.wedge(4.4, -32, -5, 9.6, 4.4, -31.5, -5.6, 11.3, STEEL)
    m.wedge(4.4, -31.5, -5.6, 11.3, 2.95, -28.8, -7.8, 12.7, STEEL)
    m.plates(-2.7, 2.7, -28.4, -8.2, 12.7, WHITE, cols=(1, 3.4, 1), rows=(1.4, 3, 3, 1.4), h=.5, bolts=True)
    m.box((-2.6, 12.7, -20), (2.6, 13.1, -17), WHITE)
    m.star(4.4, I, (0, 13.2, -18.5), .6)
    for s in (1, -1):
        for z in np.arange(-30.6, -26.6, .9):
            m.box((s * 4.4, 9.8, z), (s * 4.75, 11.2, z + .45), STEEL2)
        m.plates(9.75, 11.25, -11.6, -5.2, 4.4, STEEL, side(s), rows=(1, 1, 1), h=.3)
        m.solid([(s * 4.3, 11.25, -31), (s * 4.7, 11.6, -30.6), (s * 4.7, 11.6, -6), (s * 4.3, 11.25, -6),
                 (s * 2.95, 12.75, -29), (s * 3.2, 13.15, -28.8), (s * 3.2, 13.15, -7.8), (s * 2.95, 12.75, -7.8)], GOLD)
        m.box((s * 4.4, 9.9, -26), (s * 4.9, 11, -12), PINK)
        m.box((s * 4.4, 8.9, -32.4), (s * 5.4, 9.7, -4), GOLD)
    o = (0, 10.4, 0)                                   # scope
    m.ring(2.7, -37, -31, STEEL, 16, o)
    m.hoop(3.2, -38, -35.4, 16, o)
    m.ring(2.85, -34.4, -33.8, STEEL2, 16, o)
    m.ring(2.85, -33, -32.4, STEEL2, 16, o)
    m.gem(2.2, -38, -40.4, o)


def keel(m):
    """The energy magazine along the belly, four cells a side."""
    m.wedge(4.6, -42, -7, -7.4, 4.6, -42, -7, -10, DARK)
    m.wedge(4, -43, -9, -10, 4, -43, -9, -12.4, STEEL)
    m.wedge(4, -43, -9, -12.4, 1.8, -38, -15, -14.4, DARK)
    for w0, a, b, z0, w1, c, d, z1, mat in ((4, -10, -12.4, -43, .7, -10.2, -10.9, -52, STEEL), (1.6, -9.9, -11.5, -49.4, .4, -10.2, -10.7, -54.5, GOLD)):
        m.solid([(-w0, a, z0), (w0, a, z0), (w0, b, z0), (-w0, b, z0), (-w1, c, z1), (w1, c, z1), (w1, d, z1), (-w1, d, z1)], mat)
    for s in (1, -1):
        m.box((s * 4, -10.3, -43), (s * 4.8, -9.5, -8), GOLD)
        m.box((s * 3.2, -12.9, -41), (s * 4.2, -12.2, -12), GOLD)
        m.box((s * 4.7, -10, -42.6), (s * 5, -9.8, -8.4), STEEL)
        m.plates(-9.4, -7.8, -40.6, -7.4, 4.6, STEEL, side(s), rows=(2, 1, 3, 1, 3, 1, 2), h=.25)
        for i in range(4):
            z, y = -39 + i * 6.4, -11.25
            m.box((s * 3.8, -12.1, z - .15), (s * 4.3, -10.4, z + 5.75), SEAM)
            for t, mat in ((1, LIGHT), (-1, PINK)):
                m.solid([(s * 4.2, y, z + .2), (s * 4.2, y + t * .75, z + .2), (s * 4.2, y + t * .75, z + 5.4), (s * 4.2, y, z + 5.4),
                         (s * 4.95, y, z + 1), (s * 4.6, y + t * .55, z + 1), (s * 4.6, y + t * .55, z + 4.6), (s * 4.95, y, z + 4.6)], mat)
        m.star(2.2, rz(-90 * s), (s * 4.6, -11.2, -26.5), .5)


def joint():
    """Turntable, bearing with twelve lights, and a brace to each wing."""
    m = Mesh()
    m.ring(8.6, -3.4, -1.8, STEEL)
    m.hoop(7.9, -1.9, -.2)
    m.ring(6.4, -.4, 4, DARK, 12)
    m.ring(7.6, 3.2, 4.8, STEEL, 12)
    for i in range(12):
        m.box((-.65, 6, .4), (.65, 6.75, 2.7), PINK, rz(15 + i * 30))
    for i in range(6):
        Q = rz(i * 60)
        for w, outline, mat in ((1.5, ((7, -5), (9.6, -5), (12.6, 8), (7, 8)), STEEL), (.8, ((9.5, -5.2), (10.2, -5.2), (13.3, 8), (12.5, 8)), GOLD)):
            m.solid([Q @ np.array([x, y, z]) for x in (-w, w) for y, z in outline], mat)
        for t in (1, -1):
            for w, y0, y1, z0, z1, mat in ((1.75, 7.4, 9.8, 1.2, 6.8, STEEL2), (1.95, 7.9, 9.3, 1.8, 3.7, PINK),
                                           (1.95, 7.9, 9.3, 4.3, 6.2, PINK), (1.75, 7.4, 9.2, -3.4, .6, STEEL2)):
                m.box((t * 1.5, y0, z0), (t * w, y1, z1), mat, Q)
    return m


def wheel():
    m = Mesh()
    m.ring(8, WHEEL - 3.4, WHEEL + 3, DARK, 6)
    m.hoop(8.5, WHEEL + 1.2, WHEEL + 3.3, 6)
    m.ring(6.6, WHEEL + 3, WHEEL + 3.8, STEEL, 6)
    return m


def wing(angle):
    """One blade. In its own frame x runs across it, y out of its face, r from
    the axis to the tip."""
    m, h = Mesh(), THICK
    Q = ry(90) @ rx(angle) @ ry(WING_TILT)
    at = lambda x, y, r: Q @ np.array([y, x, -r]) + np.array([0, 0, WHEEL])
    width = lambda r: float(np.interp(r, [6, 12.5, 28.5], [2.8, 6.3, 1.3]))

    def panel(r0, r1, a, b, y0, y1, mat, v=0):
        """Between two slanted lines a(r) and b(r), bevelled by v."""
        k = v if b(r0) > a(r0) else -v
        m.solid([at(x, y0, r) for x, r in ((a(r0), r0), (b(r0), r0), (b(r1), r1), (a(r1), r1))]
                + [at(x, y1, r) for x, r in ((a(r0) + k, r0 + v), (b(r0) - k, r0 + v), (b(r1) - k, r1 - v), (a(r1) + k, r1 - v))], mat)

    def ridge(r0, r1, w0, w1, y0, t0, t1, y1, mat):
        m.solid([at(x, y0, r) for x, r in ((-w0, r0), (w0, r0), (w1, r1), (-w1, r1))]
                + [at(x, y1, r) for x, r in ((-t0, r0), (t0, r0), (t1, r1), (-t1, r1))], mat)

    for r0, r1 in ((6, 12.5), (12.5, 28.5)):           # the blade thins towards its edge
        panel(r0, r1, lambda r: -width(r), width, -.4, .4, STEEL)
        for f in (1, -1):
            w0, w1 = width(r0), width(r1)
            ridge(r0, r1, w0, w1, f * .4, max(.3, w0 - 1.1), max(.3, w1 - 1.1), f * h, STEEL)
    for t in (1, -1):
        # gold: the edge in two lengths, a clasp on the shoulder, a cap at the tip
        for r0, r1, out, inside, y in ((6.4, 12.5, .35, .35, .55), (12.5, 28.5, .35, .35, .55), (12.9, 17.2, .75, 1.1, .95), (24.6, 28.4, .6, 1.1, 1.25)):
            panel(r0, r1, lambda r: t * (width(r) - inside), lambda r: t * (width(r) + out), -y, y, GOLD)
        for f in (1, -1):
            for r0, r1 in ((8.6, 12.35), (12.65, 17.8), (18.1, 23.6)):
                panel(r0, r1, lambda r: t * 1.45, lambda r: t * max(1.75, width(r) - 1.55), f * (h - .05), f * (h + .4), WHITE, .2)
    steps = np.linspace(7.6, 25.6, 7)
    for f in (1, -1):                                  # the light, a long ridge
        for k, (r0, r1) in enumerate(zip(steps, steps[1:])):
            w0, w1 = (float(np.interp(r, (7.6, 10.5, 25.6), (.3, 1.05, .4))) for r in (r0, r1))
            ridge(r0, r1, w0, w1, f * (h - .1), .12, .12, f * (h + .9), (PINK, LIGHT)[k % 2])
    for r0, r1, a, b, mat in ((28.2, 30, 1.25, 2, PINK), (30, 34.2, 2, .06, LIGHT)):          # the crystal at the tip
        m.solid([at(x * w, y * w, r) for r, w in ((r0, a), (r1, b)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat)
    return m


def thrusters():
    m = Mesh()
    for i in range(4):
        o = rz(45 + i * 90) @ np.array([0, 4.3, 0]) + np.array([0, 0, WHEEL])
        end = 17 if i % 2 else 13
        m.ring(2.3, 3, end, STEEL, 16, o)
        m.hoop(2.8, end - 5.6, end - 3.2, 16, o)
        m.hoop(2.8, end - 1, end + .6, 16, o)
        for z in np.arange(4.4, end - 6, 1.1):
            m.ring(2.5, z, z + .5, STEEL2, 16, o)
        m.gem(1.9, end + .6, end + 4.4, o)
    return m


def build():
    parts = {'rails': rails(), 'hull': hull(), 'joint': joint(), 'wheel': wheel()}
    for i in range(6):
        parts[f'wing_{i + 1}'] = wing(30 + i * 60)
    parts['thrusters'] = thrusters()
    return parts


# ---- output --------------------------------------------------------------
def write(parts):
    OUT.mkdir(parents=True, exist_ok=True)
    lines, index = ['# Written by scripts/art/build_falling_star.py. Do not edit.', 'mtllib falling_star.mtl'], {}
    for name, mesh in parts.items():
        lines.append(f'o {name}')
        for mat in COLOURS:
            faces = [f for f in mesh.faces if f[2] == mat]
            if faces:
                lines.append(f'usemtl {mat}')
            for points, normal, _ in faces:
                p = [k for i, k in enumerate(points) if i == 0 or np.abs(k - points[i - 1]).max() > 1e-6]
                if np.cross(p[1] - p[0], p[2] - p[0]) @ normal < 0:          # counter-clockwise from outside
                    p = p[::-1]
                ids = []
                for k in p:
                    key = ' '.join(f'{v:.4f}' for v in k * BLOCK + 0.).replace('-0.0000', '0.0000')
                    if key not in index:
                        index[key] = len(index) + 1
                        lines.append(f'v {key}')
                    ids.append(str(index[key]))
                lines.append('f ' + ' '.join(ids))
    (OUT / 'falling_star.obj').write_text('\n'.join(lines) + '\n')
    (OUT / 'falling_star.mtl').write_text(''.join(f'newmtl {n}\nKd {" ".join(f"{v / 255:.4f}" for v in c)}\n' for n, c in COLOURS.items()))


def render(faces, yaw, pitch, scale, size, centre):
    """An orthographic view with a depth buffer."""
    from PIL import Image
    w, h = size
    view, light = rx(pitch) @ ry(yaw), np.array([.35, .85, .45]) / np.linalg.norm([.35, .85, .45])
    image, depth = np.full((h, w, 3), 128, 'uint8'), np.full((h, w), -1e9)
    for points, normal, mat in faces:
        n = view @ normal
        if n[2] <= .001:
            continue
        p = (points - centre) @ view.T
        x, y, z = w / 2 + p[:, 0] * scale, h / 2 - p[:, 1] * scale, p[:, 2]
        colour = np.clip(np.array(COLOURS[mat]) * (.55 + .5 * max(0, n @ light)), 0, 255)
        for t in ([0, 1, 2], [0, 2, 3]):
            (xa, xb, xc), (ya, yb, yc), (za, zb, zc) = x[t], y[t], z[t]
            x0, x1, y0, y1 = max(0, int(x[t].min())), min(w - 1, int(x[t].max()) + 1), max(0, int(y[t].min())), min(h - 1, int(y[t].max()) + 1)
            d = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
            if x0 > x1 or y0 > y1 or abs(d) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            a = ((yb - yc) * (gx - xc) + (xc - xb) * (gy - yc)) / d
            b = ((yc - ya) * (gx - xc) + (xa - xc) * (gy - yc)) / d
            far = a * za + b * zb + (1 - a - b) * zc
            seen = depth[y0:y1 + 1, x0:x1 + 1]
            on = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6) & (far > seen)
            seen[on] = far[on]
            image[y0:y1 + 1, x0:x1 + 1][on] = colour
    return Image.fromarray(image)


def preview(parts, path):
    from PIL import Image
    faces = [f for m in parts.values() for f in m.faces]
    w, h = 1000, 640
    sheet = Image.new('RGB', (2 * w, 3 * h))
    sheet.paste(render(faces, -90, 0, 10.2, (2 * w, h), (0, 0, -56)), (0, 0))
    for i, (yaw, pitch, scale, centre) in enumerate(((-38, 14, 7.4, (0, 0, -52)), (-118, 14, 20, (0, 0, -22)), (-150, 14, 21, (0, 0, -122)), (-28, 10, 9.5, (0, 0, 0)))):
        sheet.paste(render(faces, yaw, pitch, scale, (w, h), centre), (i % 2 * w, (1 + i // 2) * h))
    sheet.save(path)


def main():
    args = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    args.add_argument('--preview', help='also draw the model from five sides')
    args = args.parse_args()
    parts = build()
    write(parts)
    points = np.concatenate([f[0] for m in parts.values() for f in m.faces]) * BLOCK
    print('faces', sum(len(m.faces) for m in parts.values()), {n: len(m.faces) for n, m in parts.items()})
    print('blocks', np.ptp(points, 0).round(1))
    if args.preview:
        preview(parts, args.preview)


if __name__ == '__main__':
    main()
