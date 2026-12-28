"""The Arcanist's last staff, 蒼穹聖扉 · 緘默之翼, after a concept by Rei
(.claude/art-briefs/broken_staff/rei_staff_concept.webp, 2026-12-26).
docs/design/11 §13. Needs numpy and Pillow.

    python3 scripts/art/build_broken_staff.py <folder> [--ship]

Writes broken_staff.obj/.mtl/.png, staff_glass.obj/.mtl/.png,
staff_circles.obj/.mtl/.png and previews; with --ship also what the game loads,
in kubejs/assets/egsf. How it moves: kubejs/client_scripts/eg_broken_staff_model.js.

One unit is ten pixels of the whole staff in the concept; it is 106 units tall
and y = 0 is where the hand is. The crown (蒼穹聖扉) does not touch the staff (緘默之翼): a flat
circle of light holds it up, and that is where the staff is broken. Each part
that moves is a mesh of its own:

- staff:          shaft, star, crystals
- wing_r, wing_l: hinge at (+-1.6, WING)
- crown, piece:   the halo and the part of it that is missing, about (0, CROWN)
- shrine, motes:  float inside the halo and turn round the upright axis
- tower_*:        four small lanterns beside it
- vane_up, vane_low: one of four plates round the shaft, above and below the
                  hand; they fold outwards from what is under them, a rod of light
- prong:          one of the four pinnacles of the foot
- gyro, gyro_big: rings that turn round the shaft, drawn about the origin

The crystals are see-through and a mesh of their own (glass), with the same
parts: a shell whose facets are clear in the middle and bright at the rim,
round a core that shines.
"""
import json
import sys
from math import atan2, cos, degrees, pi, radians, sin
from pathlib import Path

import numpy as np

import cannon_sounds
import staff_sounds
import star_circle
from obj_model import Mesh, model, obj_files, painted, render, rx, ry, rz, write_obj
from star_circle import Layer

UP = rx(-90)                       # stands up what is drawn along z
UPPER, LOWER = 7, 4                # how much longer the shaft is than in the concept, above and below the hand (Yoi, 2026-12-26)
WING, CROWN, TRAY, TAIL = 14.6 + UPPER, 44 + UPPER, 28.3 + UPPER, -17.6 - LOWER
GAP = 34, 58                       # degrees of the halo that are missing
VANES = (4.6, 10.4), (-17.4, -9.4) # the plates, from and to; the upper ones are hinged below, the lower ones above
PRONG = -23.4                      # hinge of the pinnacles
GYROS = (15, 'gyro_big'), (7.6, 'gyro'), (-13.4, 'gyro')     # where the rings float at rest
AWAY = 2.6                         # how far the missing piece has drifted
SIZE = .03                         # blocks per unit: 3.2 blocks in all
DENSITY = 5                        # texels per unit
LIFT = .5                          # ivory has to look white: see obj_model.write_obj
OWN = {'body': .6, 'near': .8, 'glow': 1}   # light of its own: it is a holy thing, a dark night does not dye it
FINE = 4                           # the paint is worked out at this size: its shade is too coarse for small parts

COLOURS = {'ivory': (246, 228, 204), 'stone': (222, 200, 178), 'gold': (240, 152, 22), 'teal': (14, 70, 74), 'feather': (250, 238, 220),
           'deep': (8, 104, 82), 'core': (222, 255, 242), 'gild': (255, 206, 104)}
LIT = 'deep', 'core', 'gild'
GLASS = {'g_deep': (0, 196, 140), 'g_mid': (30, 240, 170), 'g_light': (130, 255, 214), 'g_tip': (60, 246, 184)}
FACETS = ['g_mid', 'g_deep', 'g_light', 'g_mid', 'g_deep', 'g_light']        # round a crystal, so that its sides show
SPILL = (16, 74, 50), (0, 0, 0)


def turn(m, profile, mat, n=8, at=(0, 0, 0)):
    """A profile of (radius, height) round an upright axis."""
    m.lathe(profile, mat, n, at, UP)


def beam(m, a, b, w0, w1, z0, z1, mat, more=0):
    """A bar in the picture's plane from a to b, w0 wide at a and w1 at b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.array([-d[1], d[0]])
    a, b = a - d * more, b + d * more
    ends = [a - s * w0 / 2, b - s * w1 / 2, b + s * w1 / 2, a + s * w0 / 2]
    m.solid([(*p, z0) for p in ends] + [(*p, z1) for p in ends], mat)


def wedge(m, centre, a0, a1, r0, r1, z, mat, n=1):
    """A block of an arch, from a0 to a1 degrees, z deep to both sides."""
    for k in range(n):
        s, t = (radians(a0 + (a1 - a0) * (k + j) / n) for j in (0, 1))
        ends = [(centre[0] + cos(a) * r, centre[1] + sin(a) * r) for a, r in ((s, r0), (t, r0), (t, r1), (s, r1))]
        m.solid([(*p, -z) for p in ends] + [(*p, z) for p in ends], mat)


def star(m, x, y, high, wide, z, thick, mat, both=True, waist=.2):
    """A four-pointed star with a raised middle, on the front and on the back."""
    rim = []
    for k in range(8):
        a = k * pi / 4
        r = (wide if k % 4 == 0 else high) if k % 2 == 0 else waist * (wide + high) / 2 * 1.42
        rim.append((x + cos(a) * r, y + sin(a) * r))
    for side in (1, -1) if both else (1,):
        for p, q in zip(rim, rim[1:] + rim[:1]):
            tri = np.array([(x, y, side * (z + thick)), (*p, side * z), (*q, side * z)])
            n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            n = n / np.linalg.norm(n) * (1 if n[2] * side > 0 else -1)
            m.quad([*tri, tri[2]], n, mat)


def blade(m, root, tip, bend, width, z, mats, thick=.22, n=5):
    """A feather: a curved leaf with a ridge. mats: (up to which share of it, material)."""
    root, tip = np.array(root, float), np.array(tip, float)
    d = tip - root
    side = np.array([-d[1], d[0]])
    path = lambda t: root + d * t + side * bend * 4 * t * (1 - t)
    broad = lambda t: width * (.62 + .9 * t - .55 * t * t) * (1 - max(0, (t - .62) / .38) ** 1.7)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        mat = next(name for share, name in mats if (t0 + t1) / 2 <= share)
        rows = []
        for t in (t0, t1):
            p, q = path(t), path(min(1, t + .02)) - path(max(0, t - .02))
            s = np.array([-q[1], q[0]]) / np.linalg.norm(q) * broad(t) / 2
            rows.append((p - s, p, p + s))
        for face in (1, -1):
            for e in (0, 2):
                pts = np.array([(*rows[0][1], z + face * thick), (*rows[0][e], z), (*rows[1][e], z), (*rows[1][1], z + face * thick)])
                nrm = np.cross(pts[1] - pts[0], pts[3] - pts[0])
                nrm = nrm / np.linalg.norm(nrm) * (1 if nrm[2] * face > 0 else -1)
                if np.abs(pts[2] - pts[3]).max() < 1e-6:
                    pts[2] = pts[3]
                m.quad(pts, nrm, mat)


def mirrored(mesh):
    """The same part on the other side; the faces stay in order, so it can share the paint."""
    out, flip = Mesh(), np.array([-1, 1, 1])
    out.faces = [(p * flip, n * flip, mat) for p, n, mat in mesh.faces]
    return out


def moved(mesh, o):
    out = Mesh()
    out.faces = [(p + np.array(o, float), n, mat) for p, n, mat in mesh.faces]
    return out


def band(m, y0, y1, r, mat='gold', n=8):
    v = min(.22, (y1 - y0) * .25)
    turn(m, [(0, y0), (r - v, y0), (r, y0 + v), (r, y1 - v), (r - v, y1), (0, y1)], mat, n)


def staff():
    m = Mesh()
    # from the top: crystal, socket, star, grip
    turn(m, [(0, 17), (1.15, 17.4), (1.4, 20.4), (0, 24)], FACETS, 6)
    turn(m, [(0, 17), (.16, 17.6), (.24, 20.2), (0, 22.2)], 'core', 4)
    turn(m, [(0, 11.6), (1.55, 11.6), (1.55, 17), (1.3, 17.4), (0, 17.4)], 'ivory')
    band(m, 16.1, 16.7, 1.8)
    for k in range(4):
        x, z = cos(k * pi / 2 + pi / 4) * 1.5, sin(k * pi / 2 + pi / 4) * 1.5
        turn(m, [(0, 15.6), (.36, 15.6), (.36, 18), (0, 19.2)], 'gold', 4, (x, 0, z))
    star(m, 0, WING - UPPER, 3.9, 3.1, 1.75, .75, 'gold')
    star(m, 0, WING - UPPER, 2.5, 1.9, 2.2, .3, 'deep')
    star(m, 0, WING - UPPER, 1.7, 1.1, 2.4, .3, 'core')
    star(m, 0, WING - UPPER, 2.9, 2.2, 2.3, 1, 'g_light')
    band(m, 10.7, 11.5, 1.75)
    band(m, 11.5, 12.1, 1.45, 'ivory')
    turn(m, [(1.22, 5.2), (1.22, 10.8)], 'teal')
    for k in range(8):
        a = (k + .5) * pi / 4
        turn(m, [(.15, 5.2), (.15, 10.8)], 'gild', 4, (cos(a) * 1.28, 0, sin(a) * 1.28))
    band(m, 4.9, 5.6, 1.8)
    band(m, 4.3, 4.9, 1.5, 'ivory')
    band(m, -5.4, -4.6, 1.7)
    turn(m, [(1.15, -7.5), (1.15, -5.3)], 'teal')
    band(m, -8.2, -7.4, 1.7)
    # the foot: a narrow gate with four pointed doors, and a long crystal in it
    band(m, -15.2, -14.4, 1.75)
    turn(m, [(1.3, -16.4), (1.3, -15)], 'ivory')
    turn(m, [(0, -17.4), (2.1, -17.4), (2.1, -16.9), (1.5, -16.2), (0, -16.2)], 'gold', 4)
    for k in range(4):
        Q = ry(k * 90)
        for s in (1, -1):
            m.solid([Q @ np.array(p) for p in ((0, -16.9, 1.7), (0, -18.3, 1.9), (s * 2.3, -21.7, 2.2), (s * 2.6, -20.3, 2.2),
                                              (0, -16.9, 2.3), (0, -18.3, 2.5), (s * 2.3, -21.7, 2.85), (s * 2.6, -20.3, 2.85))], 'gold')
    turn(m, [(0, -17.4), (1.4, -18.4), (1.85, -24.5), (0, -36.5)], FACETS, 6)
    turn(m, [(0, -18), (.2, -19), (.32, -24.5), (0, -33)], 'core', 4)
    for q, _, _ in m.faces:                                                  # only the two lengths of shaft get longer
        q[:, 1] += np.where(q[:, 1] > 2, UPPER, np.where(q[:, 1] < -11, -LOWER, 0))
    # the shaft: two lengths of ivory, open where the plates lie: four ribs round a rod of light
    for (y0, y1), (v0, v1) in (((-4.6, 11.5), VANES[0]), ((-18.7, -8.2), VANES[1])):
        for a, b in ((y0, v0), (v1, y1)):
            turn(m, [(0, a), (1.12, a), (1.12, b), (0, b)], 'ivory')
        for y in (v0 - .5, v1):
            band(m, y, y + .5, 1.45)
        turn(m, [(.34, v0), (.34, v1)], 'core', 6)
        if y0 > -5:                                                          # where the hand is
            for k in range(4):
                m.box((-.46, y0 + .6, 1), (.46, v0 - 1, 1.2), 'gold', ry(k * 90))
                m.box((-.24, y0 + .9, 1.1), (.24, v0 - 1.3, 1.3), 'gild', ry(k * 90))
        turn(m, [(.8, v0), (.8, v1)], FACETS, 6)
        for k in range(4):
            Q = ry(k * 90 + 45)
            m.box((-.2, v0, .82), (.2, v1, 1.14), 'gold', Q)
            for y in np.linspace(v0, v1, 5)[1:-1]:
                m.box((-.32, y - .14, .74), (.32, y + .14, 1.2), 'ivory', Q)
    return m


def vane(y0, y1, up):
    """One plate, on the side of +z. up: its loose end is the upper one."""
    m = Mesh()
    m.box((-.74, y0 + .06, .98), (.74, y1 - .06, 1.26), 'ivory')
    m.box((-.5, y0 + .5, 1.2), (.5, y1 - .5, 1.36), 'gold')
    m.box((-.26, y0 + .8, 1.3), (.26, y1 - .8, 1.46), 'gild')
    end = y1 if up else y0
    s = 1 if up else -1
    m.solid([(-.74, end - s * .1, .98), (.74, end - s * .1, .98), (.14, end + s * .9, 1.02), (-.14, end + s * .9, 1.02),
             (-.74, end - s * .1, 1.3), (.74, end - s * .1, 1.3), (.14, end + s * .9, 1.14), (-.14, end + s * .9, 1.14)], 'gold')
    m.box((-.6, y0 + .1, .9), (.6, y1 - .1, .99), 'teal')                    # its inside
    return m


def prong():
    m, d = Mesh(), -LOWER
    turn(m, [(0, -29.6 + d), (.42, -27 + d), (.72, -25.6 + d), (.72, -20.4 + d), (0, -19.4 + d)], 'ivory', 4, (2.15, 0, 2.15))
    turn(m, [(0, -25.9 + d), (.9, -25.9 + d), (.9, -25.2 + d), (0, -25.2 + d)], 'gold', 4, (2.15, 0, 2.15))
    turn(m, [(0, -20.7 + d), (.62, -20.3 + d), (.62, -19.6 + d), (0, -17.8 + d)], 'gold', 4, (2.3, 0, 2.3))
    return m


def gyro(r, parts):
    """A flat ring of ivory arcs, with a crystal set in each gap."""
    m, step = Mesh(), 360 / parts
    for k in range(parts):
        a, gap = k * step, 17 if parts == 3 else 15
        wedge(m, (0, 0), a + gap, a + step - gap, r, r + .85, .42, 'ivory', 5)
        wedge(m, (0, 0), a + gap + 6, a + step - gap - 6, r + .2, r + .65, .62, 'gold', 4)
        wedge(m, (0, 0), a + gap, a + step - gap, r - .22, r + .02, .2, 'teal', 5)
        for e in (a + gap, a + step - gap):
            m.box((r - .3, -.3, -.66), (r + 1.2, .3, .66), 'gold', rz(e))
        m.lathe([(0, 0), (.42, 0), (.3, .5), (0, 1.5)], 'gold', 4, rz(a + step / 2) @ np.array([r + .8, 0, 0]), rz(a + step / 2) @ ry(90))
        Q, o = rz(a) @ ry(90), rz(a) @ np.array([r + .4, 0, 0])
        m.lathe([(0, -1.05), (.52, 0), (0, 1.05)], ['g_light', 'g_mid', 'g_deep', 'g_mid'], 4, o, Q)
        m.lathe([(0, -.6), (.17, 0), (0, .6)], 'core', 4, o, Q)
    return m.turned(UP)


def wing():
    """The right one. Everything is measured from the star."""
    m, y = Mesh(), WING
    arm = [(1.6, -.6), (4.6, 2), (7.4, 3), (9.2, 4.9), (13, 6.3)]
    wide = [1.9, 1.7, 1.45, 1.2, .55]
    for k, (a, b) in enumerate(zip(arm, arm[1:])):
        beam(m, (a[0], y + a[1]), (b[0], y + b[1]), wide[k], wide[k + 1], -.75 + k * .08, .75 - k * .08, 'gold', .12)
        beam(m, (a[0], y + a[1] + .1), (b[0], y + b[1] + .1), wide[k] * .45, wide[k + 1] * .45, -.95 + k * .08, .95 - k * .08, 'gold')
    glass = (.52, 'feather'), (1, 'g_tip')
    long = [((9.6, 5.2), (18, 9.6)), ((9.2, 4.2), (18.9, 5.4)), ((8.4, 3), (17.7, 1.5)), ((7.2, 2.2), (15, -1.9)), ((5.8, 1.6), (11.8, -4.4))]
    for k, (a, b) in enumerate(long):
        blade(m, (a[0], y + a[1]), (b[0], y + b[1]), -.09 + .015 * k, 2.9 - .14 * k, .05 - .1 * (k % 2), glass, .16, 7)
        d = np.array(b) - a                                                  # a quill of light inside the glass
        quill = [np.array(a) + d * t + np.array([-d[1], d[0]]) * (-.09 + .015 * k) * 4 * t * (1 - t) for t in (.5, .7, .88)]
        for u, v, w in ((quill[0], quill[1], .3), (quill[1], quill[2], .2)):
            beam(m, (u[0], y + u[1]), (v[0], y + v[1]), w, w * .6, .05 - .1 * (k % 2) - .07, .05 - .1 * (k % 2) + .07, 'core')
    for side in (1, -1):                                                     # shorter ones over them, on both faces
        for k in range(7):
            t = k / 6
            root = np.array([3.4 + 6.2 * t, .4 + 4.2 * t])
            a = radians(-68 + 66 * t)
            tip = root + np.array([cos(a), sin(a)]) * (5 + 3.2 * t)
            blade(m, (root[0], y + root[1]), (tip[0], y + tip[1]), -.07, 1.55, side * (.3 + .1 * k), ((1, 'feather'),), .1)
        for k in range(6):
            t = k / 5
            root = np.array([3.2 + 6.4 * t, .9 + 4.2 * t])
            a = radians(-60 + 58 * t)
            tip = root + np.array([cos(a), sin(a)]) * (2.7 + 1.1 * t)
            blade(m, (root[0], y + root[1]), (tip[0], y + tip[1]), -.06, 1.25, side * (.6 + .12 * k), ((1, 'feather'),), .1, 4)
    return m


def halo(m, a0, a1, blocks):
    """Ivory blocks on a dark core, with a raised course along the middle."""
    at = 0, CROWN
    wedge(m, at, a0 + .4, a1 - .4, 7.95, 9.35, .8, 'teal', blocks * 2)
    step = (a1 - a0) / blocks
    for k in range(blocks):
        s, t = a0 + step * k + .45, a0 + step * (k + 1) - .45
        wedge(m, at, s, t, 7.7, 9.6, 1, 'ivory', 2)
        wedge(m, at, s + .5, t - .5, 8.25, 9.15, 1.32, 'stone' if k % 3 == 1 else 'ivory', 2)


def clamp(m, a, big=1):
    Q, o = rz(a), (0, CROWN, 0)
    m.box((7.35, -.62 * big, -1.55), (10 + .3 * big, .62 * big, 1.55), 'gold', Q, o)
    m.box((7.15, -.9 * big, -1.15), (7.9, .9 * big, 1.15), 'gold', Q, o)


def ray(m, a, size=1):
    """A stepped ivory spike."""
    Q, o = rz(a), (0, CROWN, 0)
    for r0, r1, w, z in ((9.3, 10.6, 1.05, .85), (10.5, 11.7, .72, .65), (11.6, 12.9, .4, .45)):
        m.box((r0, -w * size, -z), (9.3 + (r1 - 9.3) * size, w * size, z), 'ivory', Q, o)


def thorn(m, a, length=1.7):
    Q = rz(a) @ ry(90)                                                       # its axis points away from the middle
    o = np.array([0, CROWN, 0]) + rz(a) @ np.array([9.4, 0, 0])
    m.lathe([(0, 0), (.5, 0), (.5, .55), (.34, .7), (.42, .9), (0, .9 + length)], 'gold', 4, o, Q)


def crown():
    m = Mesh()
    halo(m, GAP[1], 360 + GAP[0], 21)
    for a, big in ((79, 1.25), (177, 1.1), (355, 1.1), (128, .7), (217, .8), (323, .8), (GAP[1] + 1.4, .38), (GAP[0] - 1.4, .38)):
        clamp(m, a, big)
    for a in (199, 177, 155, 139, 15, 355, 335):
        ray(m, a)
    for a in (221, 317):
        ray(m, a, .7)
    for a in (68, 90, 100, 110, 119, 147, 166, 188, 210, 25, 5, 345, 326):
        thorn(m, a)
    thorn(m, 79, 3.6)
    # the bow under it, and the little door in the middle of the bow
    y = CROWN
    for s in (1, -1):
        for a, b, w, z, mat in (((9.6, -7), (6, -7.6), 1.6, .85, 'ivory'), ((8.8, -8.3), (4.6, -9.7), 1.5, .75, 'ivory'), ((6.4, -10), (1.6, -11.6), 1.3, .65, 'ivory'),
                                ((8.6, -5.9), (6.6, -8.4), 1.05, 1.35, 'gold'), ((6.8, -8.2), (4, -9.3), 1.05, 1.35, 'gold'), ((4.2, -9), (2.6, -10.9), 1.05, 1.35, 'gold'), ((2.9, -10.6), (.2, -12.2), 1, 1.35, 'gold')):
            beam(m, (s * a[0], y + a[1]), (s * b[0], y + b[1]), w, w, -z, z, mat, .1)
    m.box((-1.5, y - 11.4, -1.2), (1.5, y - 7.9, 1.2), 'ivory')
    for s in (1, -1):
        for side in (1, -1):
            beam(m, (s * 1.75, y - 8.3), (0, y - 6.7), .55, .55, side * 1.1, side * 1.65, 'gold', .12)
        beam(m, (s * 1.45, y - 11.6), (s * 1.45, y - 8.2), .45, .45, -1.5, 1.5, 'gold')
    m.box((-.8, y - 11.1, -1.26), (.8, y - 8.3, 1.26), 'deep')
    m.box((-.24, y - 10.7, -1.38), (.24, y - 8.8, 1.38), 'core')
    m.box((-.8, y - 11.1, -1.6), (.8, y - 8.3, 1.6), 'g_mid')
    star(m, 0, y - 12.6, 1.9, 1.3, .9, .7, 'gold', waist=.33)
    star(m, 0, y - 12.6, .9, .6, 1.3, .35, 'core', waist=.33)
    star(m, 0, y - 12.6, 1.3, .9, 1.3, .7, 'g_light', waist=.33)
    return m


def piece():
    m, a = Mesh(), (GAP[0] + GAP[1]) / 2
    halo(m, *GAP, 2)
    clamp(m, a, .5)
    for e in (GAP[0] + 1.4, GAP[1] - 1.4):
        clamp(m, e, .32)
    thorn(m, a - 6)
    thorn(m, a + 6)
    return moved(m, (cos(radians(a)) * AWAY, sin(radians(a)) * AWAY, 0))


def shrine():
    m, y = Mesh(), CROWN - .5
    for w, y0, y1, mat in ((3.1, -4.3, -3.7, 'ivory'), (3.3, -3.7, -3.25, 'gold'), (2.5, -5, -4.3, 'stone'), (1.8, -5.6, -5, 'ivory'), (1, -6.2, -5.6, 'stone'),
                           (3.1, 2.6, 3.2, 'ivory'), (3.25, 2.2, 2.6, 'gold'), (2.5, 3.2, 4.1, 'stone'), (1.9, 4.1, 5, 'ivory'), (1.3, 5, 5.8, 'stone'), (.75, 5.8, 6.4, 'ivory')):
        m.box((-w, y + y0, -w), (w, y + y1, w), mat)
    turn(m, [(0, y + 6.4), (.45, y + 6.4), (0, y + 7.6)], 'gold', 4)
    for k in range(4):
        Q = ry(k * 90)
        at = Q @ np.array([2.45, 0, 2.45])
        turn(m, [(.46, y - 3.2), (.42, y + 2.3)], 'ivory', 8, at)
        for y0, y1 in ((-3.3, -2.7), (1.6, 2.2)):
            turn(m, [(0, y + y0), (.66, y + y0), (.66, y + y1), (0, y + y1)], 'gold', 8, at)
        for s in (1, -1):                                                    # a pointed arch between the pillars, a gable over it
            m.solid([Q @ np.array(p) for p in ((0, y + 2.5, 2.3), (0, y + 1.5, 2.3), (s * 2.1, y - .3, 2.3), (s * 2.1, y + 2.5, 2.3),
                                              (0, y + 2.5, 2.75), (0, y + 1.5, 2.75), (s * 2.1, y - .3, 2.75), (s * 2.1, y + 2.5, 2.75))], 'ivory')
            m.solid([Q @ np.array(p) for p in ((0, y + 5.1, 2.6), (0, y + 4.4, 2.6), (s * 2.9, y + 2.5, 2.6), (s * 2.9, y + 3.2, 2.6),
                                              (0, y + 5.1, 3.4), (0, y + 4.4, 3.4), (s * 2.9, y + 2.5, 3.4), (s * 2.9, y + 3.2, 3.4))], 'gold')
        m.solid([Q @ np.array(p) for p in ((0, y + 4.5, 2.4), (-2.6, y + 2.7, 2.4), (2.6, y + 2.7, 2.4), (.01, y + 4.5, 2.4),
                                          (0, y + 4.5, 3.1), (-2.6, y + 2.7, 3.1), (2.6, y + 2.7, 3.1), (.01, y + 4.5, 3.1))], 'ivory')
    turn(m, [(0, y - 3.2), (1.35, y - 2), (1.5, y + .2), (0, y + 2.4)], FACETS, 6)
    turn(m, [(0, y - 2.7), (.2, y - 1.9), (.28, y), (0, y + 1.6)], 'core', 4)
    return m


def motes():
    m = Mesh()
    for k in range(12):
        a = (k + .5) * pi / 6
        m.box((-.24, -.24, -.24), (.24, .24, .24), 'gold', rz(45 * (k % 2)), (cos(a) * 6.4, CROWN + sin(a) * 6.4, 0))
    return m


def tower(tall):
    """A lantern, tall the height of its windows; drawn about (0, 0)."""
    m, h, s = Mesh(), tall / 2, 1 if tall > 4 else .86
    m.box((-1.15 * s, -h, -1.15 * s), (1.15 * s, h, 1.15 * s), 'ivory')
    for k in range(4):
        Q = ry(k * 90)
        m.box((-.56 * s, -h + .4, 1.1 * s), (.56 * s, h - .8, 1.18 * s), 'deep', Q)
        m.box((-.17 * s, -h + .8, 1.12 * s), (.17 * s, h - 1.3, 1.25 * s), 'core', Q)
        m.box((-.56 * s, -h + .4, 1.2 * s), (.56 * s, h - .8, 1.42 * s), 'g_mid', Q)
        for e in (1, -1):
            m.box((e * .55 * s, -h + .3, 1.1 * s), (e * .82 * s, h - .9, 1.45 * s), 'gold', Q)
            m.solid([Q @ np.array(p) * np.array([s, 1, s]) for p in ((0, h + .1, 1.1), (0, h - .5, 1.1), (e * .95, h - 1.2, 1.1), (e * .95, h - .6, 1.1),
                                                                     (0, h + .1, 1.5), (0, h - .5, 1.5), (e * .95, h - 1.2, 1.5), (e * .95, h - .6, 1.5))], 'gold')
        x, z = (Q @ np.array([1.3 * s, 0, 1.3 * s]))[[0, 2]]
        turn(m, [(0, -h), (.42 * s, -h), (.42 * s, h + .3), (0, h + .3)], 'ivory', 4, (x, 0, z))
        turn(m, [(0, h + .3), (.52 * s, h + .3), (.52 * s, h + .7), (.3 * s, h + .8), (0, h + 1.9)], 'gold', 4, (x, 0, z))
    low = [(0, -h - 2.9 - tall * .2), (1.15 * s, -h - 1.3), (1.15 * s, -h - 1), (0, -h - 1)]
    turn(m, low, 'gold', 8)
    turn(m, [(0, -h - 1.1), (1.35 * s, -h - 1.1), (1.75 * s, -h - .4), (0, -h - .4)], 'stone', 8)
    turn(m, [(0, -h - .5), (2.05 * s, -h - .5), (2.05 * s, -h + .1), (0, -h + .1)], 'gold', 8)
    turn(m, [(0, h - .1), (1.3 * s, h - .1), (1.3 * s, h + 1), (0, h + 1)], 'ivory', 8)
    turn(m, [(0, h + 1), (1.5 * s, h + 1), (1.5 * s, h + 1.4), (1.05 * s, h + 1.5), (.62 * s, h + 2.4 + tall * .05), (.8 * s, h + 2.6 + tall * .05), (0, h + 3.6 + tall * .22)], 'gold', 8)
    return m


GOLD, GREEN = 0, 1
STEPS = 12                         # in how many steps the lanterns write their circle


def circles():
    """Everything drawn with light. back stands behind the halo and turns slowly,
    signs in front of it the other way; tray and foot lie flat; paths and ribbon stay."""
    out = {n: Layer() for n in ('back', 'signs', 'paths', 'tray', 'tray_in', 'foot', 'ribbon', *(f'draw_{k}' for k in range(STEPS)), 'seal', 'flare', 'pillar', 'pulse')}
    polar = lambda r, a: (cos(a) * r, sin(a) * r)
    at = lambda layer, o, flat=False: [None for i, (p, uv) in enumerate(layer.faces) if layer.faces.__setitem__(i, ((p @ rx(-90).T if flat else p) + np.array(o, float), uv))]

    b = out['back']
    b.ring(15, 0.61, GOLD, 96)
    b.ring(14.2, 0.32, GREEN, 96)
    for k in range(72):
        b.line(polar(14.3, k * pi / 36), polar(14.75 if k % 3 else 14.95, k * pi / 36), .14, GOLD)
    for k in range(4):
        b.star(*polar(15, k * pi / 2 + pi / 4), 1.7, GOLD, pi / 4)
        b.star(*polar(15, k * pi / 2), 1.9, GREEN, 0)
    s = out['signs']
    for turn_, w in ((0, .4), (pi / 4, .3)):
        for k in range(4):
            s.line(polar(14.1, turn_ + k * pi / 2), polar(14.1, turn_ + (k + 1) * pi / 2), w, GREEN)
    for k in range(8):
        s.line(polar(11, k * pi / 4 + pi / 8), polar(13.6, k * pi / 4 + pi / 8), .18, GREEN)
    at(b, (0, CROWN, -2.6))
    at(s, (0, CROWN, -2.2))

    p = out['paths']                                                         # beside the lanterns
    for side in (0, pi):
        for k in range(-13, 14):
            a = side + k * .055
            if abs(k) % 13:
                p.line(polar(21.3, a - .017), polar(21.3, a + .017), .34, GOLD)
        p.star(*polar(21.3, side), 1.7, GOLD)
        for e in (.42, -.42):
            p.star(*polar(21.3, side + e), 1, GREEN)
    at(p, (0, CROWN + .4, 0))

    t = out['tray']
    t.ring(13, 0.72, GOLD, 96)
    t.ring(12, 0.32, GREEN, 96)
    for k in range(60):
        t.line(polar(12.1, k * pi / 30), polar(12.7, k * pi / 30), .16, GREEN if k % 5 else GOLD)
    for k in range(8):
        t.star(*polar(13, k * pi / 4), 2 if k % 2 else 2.8, GOLD, k * pi / 4)
    i = out['tray_in']
    i.ring(9.6, 0.52, GOLD, 72)
    i.ring(8.9, 0.26, GREEN, 72)
    for turn_ in (0, pi / 4):
        for k in range(4):
            i.line(polar(9.4, turn_ + k * pi / 2), polar(3.6, turn_ + k * pi / 2 + pi / 4), .36, GREEN)
            i.line(polar(3.6, turn_ + k * pi / 2 + pi / 4), polar(9.4, turn_ + (k + 1) * pi / 2), .36, GREEN)
    i.star(0, 0, 5, GREEN)
    i.star(0, 0, 2.6, GOLD, pi / 4)
    f = out['foot']
    f.ring(9, 0.61, GOLD, 72)
    f.ring(8.1, 0.29, GREEN, 72)
    f.ring(5.6, 0.41, GOLD, 48)
    for k in range(8):
        f.line(polar(5.7, k * pi / 4), polar(8, k * pi / 4 + pi / 8), .2, GREEN)
        f.line(polar(5.7, k * pi / 4), polar(8, k * pi / 4 - pi / 8), .2, GREEN)
    for k in range(4):
        f.star(*polar(9, k * pi / 2), 1.6, GOLD, 0)
    for layer, y in ((t, TRAY), (i, TRAY + .05), (f, TAIL)):
        at(layer, (0, y, 0), True)

    r = out['ribbon']                                                        # round the shaft: a broad glow and a bright line in it. Two strips crossed, or it would vanish where it turns its edge
    n, y0, y1 = 96, WING - 2.2, TAIL + 1.5

    def place(u, broad, far, flat):                                          # both rims, square to the way it runs
        at = lambda t: np.array([cos(t * 5 * pi) * (2 + 3 * sin(t * pi) + far), y0 + (y1 - y0) * t, sin(t * 5 * pi) * (2 + 3 * sin(t * pi) + far)])
        way, away = at(u + .002) - at(u - .002), np.array([cos(u * 5 * pi), 0, sin(u * 5 * pi)])
        side = np.cross(away, way)
        side = np.cross(side, way) if flat else side
        side *= broad * min(1, 6 * min(u, 1 - u) + .06) / 2 / np.linalg.norm(side)
        return at(u) - side, at(u) + side

    for broad, far, colour, rim in ((3, 0, GOLD, .02), (1.5, .06, GOLD, .3)):
        for k in range(2 * n):
            u, flat = k % n / n, k >= n
            (a, d), (b, c) = place(u, broad, far, flat), place(u + 1 / n, broad, far, flat)
            r.quad([a, b, c, d], (rim, rim, 1 - rim, 1 - rim), colour)

    # What the four lanterns write above the crown while a spell is cast, about
    # the origin and lying flat. Each writes a quarter, so a step is four pieces.
    for k in range(STEPS):
        d, step = out[f'draw_{k}'], pi / 2 / STEPS
        for q in range(4):
            for j in range(2):
                a, b = (q * pi / 2 + step * (k + (j + e) / 2) for e in (0, 1.06))
                for radius, w, colour in ((9.5, .75, GOLD), (8.5, .4, GREEN), (6.1, .5, GOLD)):
                    d.quad([(*polar(radius - w / 2, a), 0), (*polar(radius - w / 2, b), 0), (*polar(radius + w / 2, b), 0), (*polar(radius + w / 2, a), 0)], (.02, .02, .98, .98), colour)
            a = q * pi / 2 + step * k
            if k % 3 == 0:
                d.line(polar(6.2, a), polar(8.4, a + step * 1.5), .34, GREEN)
                d.line(polar(6.2, a + step * 3), polar(8.4, a + step * 1.5), .34, GREEN)
            d.line(polar(9.8, a), polar(10.5, a), .22, GOLD)
        at(d, (0, 0, 0), True)
    e = out['seal']                                                          # and what lights up in it once it is whole
    for turn_ in (0, pi / 4):
        for k in range(4):
            e.line(polar(5.8, turn_ + k * pi / 2), polar(5.8, turn_ + (k + 1) * pi / 2), .4, GOLD if turn_ else GREEN)
    e.ring(3.3, .5, GOLD, 40)
    e.star(0, 0, 3.4, GREEN)
    e.star(0, 0, 5.6, GOLD, pi / 4)
    at(e, (0, 0, 0), True)
    for n, size, colour in ((0, 4.6, GREEN), (1, 2.6, GOLD)):                # a glint, for whatever crystal is alight; seen from every side
        glint = Layer()
        glint.star(0, 0, size, colour, 0)
        for Q in (np.eye(3), ry(90)):
            out['flare'].faces += [(p_ @ Q.T, uv) for p_, uv in glint.faces]
    u = out['pulse']                                                         # runs up the shaft while a spell is cast
    u.ring(2.6, 1.5, GREEN, 32)
    u.ring(2.6, .7, GOLD, 32)
    for k in range(6):
        u.line(polar(2.8, k * pi / 3), polar(4.1, k * pi / 3), .3, GOLD)
    at(u, (0, 0, 0), True)
    for k in range(3):                                                       # the light that comes down when the gate shuts
        for w, colour, rim in ((15, GREEN, .02), (9, GOLD, .02), (4, GOLD, .3)):
            x, z = cos(k * pi / 3) * w / 2, sin(k * pi / 3) * w / 2
            for y0_, y1_ in ((-45, 30), (30, 110), (110, 230)):
                out['pillar'].quad([(-x, y0_, -z), (-x, y1_, -z), (x, y1_, z), (x, y0_, z)], (rim, rim, 1 - rim, 1 - rim), colour)
    return out


TILE = 32


def panes(glass=GLASS, rim_=1, white=(236, 255, 248)):
    """The paint of the glass, RGBA, one tile per colour and kind. A facet is
    clear in the middle and bright at its rim, with a slanting glint. A leaf is
    bright on one long side only, or the feathers would look like ladders."""
    out = np.zeros((2 * TILE, len(glass) * TILE, 4), 'uint8')
    y, x = (np.mgrid[:TILE, :TILE] + .5) / TILE
    for k, rgb in enumerate(glass.values()):
        for leaf in (0, 1):
            rim = 1 - (y if leaf else np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * 2)
            edge = np.clip((rim - .8) / .14, 0, 1) * rim_
            across = (x + y * .8) % 1.8
            glint = np.exp(-((across - .72) / .07) ** 2) * .55 + np.exp(-((across - .92) / .025) ** 2) * .4
            pale = np.clip(edge * .95 + glint * (0 if leaf else 1) + .12 * rim ** 3, 0, 1)[..., None]
            alpha = np.clip(.3 + .3 * rim ** 3 + .6 * edge + .5 * glint * (1 - leaf) + .16 * leaf, 0, 1)
            out[leaf * TILE:(leaf + 1) * TILE, k * TILE:(k + 1) * TILE] = np.dstack([np.array(rgb) * (1 - pale) + np.array(white) * pale, alpha[..., None] * 255])
    return out


def glazed(mesh, glass=GLASS):
    """Takes the glass out of a mesh: (corners, normal, uv, inside). Every pane is
    there twice, the second time as seen from within, which is what shows the
    facets on the far side."""
    out, names = [], list(glass)
    for p, normal, mat in [f for f in mesh.faces if f[2] in glass]:
        k, leaf = names.index(mat), mat == 'g_tip'
        spot = [(.03, .97), (.03, .03), (.97, .03), (.97, .97)] if leaf else [(.03, .97), (.97, .97), (.97, .03), (.03, .03)]
        if np.abs(p[2] - p[3]).max() < 1e-6 and not leaf:
            spot = [(.03, .97), (.97, .97), (.5, .03), (.5, .03)]
        uv = np.array([((k + u) / len(names), (leaf + v) / 2) for u, v in spot])
        out += [(p, normal, uv, False), (p, -normal, uv, True)]
    mesh.faces = [f for f in mesh.faces if f[2] not in glass]
    return out


def write_glass(folder, parts, picture, file='staff_glass', size=SIZE, by='build_broken_staff.py'):
    from PIL import Image
    lines, n = [f'# Written by scripts/art/{by}. Do not edit.', f'mtllib {file}.mtl', 'vn 0 1 0'], 0
    for name, faces in parts.items():
        lines += [f'o {name}', 'usemtl glass']
        for p, normal, uv, _ in sorted(faces, key=lambda f: not f[3]):       # the far side first
            for (x, y, z), (u, v) in zip(p * size, uv):
                lines += [f'v {x:.4f} {y:.4f} {z:.4f}', f'vt {u:.4f} {1 - v:.4f}']
            ids = [n + 1, n + 2, n + 3] + ([n + 4] if np.abs(p[2] - p[3]).max() > 1e-6 else [])
            n += 4
            if np.cross(p[1] - p[0], p[2] - p[0]) @ normal < 0:
                ids = ids[::-1]
            lines.append('f ' + ' '.join(f'{k}/{k}/1' for k in ids))
    (folder / f'{file}.obj').write_text('\n'.join(lines) + '\n')
    (folder / f'{file}.mtl').write_text(f'newmtl glass\nKa 1 1 1\nKd 1 1 1\nmap_Kd {file}.png\n')
    Image.fromarray(picture).save(folder / f'{file}.png')


def glaze(image, depth, parts, picture, yaw, pitch, scale, size, centre):
    """Draws the glass over a picture made by render(), far panes first."""
    from PIL import Image
    w, h = size
    view, out, texture = rx(pitch) @ ry(yaw), np.asarray(image).astype(float), picture.astype(float)
    todo = []
    for p, normal, uv, inside in (f for faces in parts.values() for f in faces):
        if (view @ normal)[2] > .001:
            q = (p - np.array(centre)) @ view.T
            todo.append((q[:, 2].mean(), q, uv, inside))
    for _, q, uv, inside in sorted(todo, key=lambda t: t[0]):
        x, y, z = w / 2 + q[:, 0] * scale, h / 2 - q[:, 1] * scale, q[:, 2]
        x0, x1, y0, y1 = max(0, int(x.min())), min(w - 1, int(x.max()) + 1), max(0, int(y.min())), min(h - 1, int(y.max()) + 1)
        if x0 > x1 or y0 > y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        done = np.zeros(gx.shape, bool)
        for t in ([0, 1, 2], [0, 2, 3]):
            (xa, xb, xc), (ya, yb, yc), (za, zb, zc) = x[t], y[t], z[t]
            d = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
            if abs(d) < 1e-9:
                continue
            a = ((yb - yc) * (gx - xc) + (xc - xb) * (gy - yc)) / d
            b = ((yc - ya) * (gx - xc) + (xa - xc) * (gy - yc)) / d
            on = (a >= 0) & (b >= 0) & (a + b <= 1) & (a * za + b * zb + (1 - a - b) * zc > depth[y0:y1 + 1, x0:x1 + 1]) & ~done
            done |= on
            at = a[on][:, None] * uv[t[0]] + b[on][:, None] * uv[t[1]] + (1 - a - b)[on][:, None] * uv[t[2]]
            c = texture[np.clip((at[:, 1] * texture.shape[0]).astype(int), 0, texture.shape[0] - 1), np.clip((at[:, 0] * texture.shape[1]).astype(int), 0, texture.shape[1] - 1)]
            part = out[y0:y1 + 1, x0:x1 + 1]
            part[on] += (c[:, :3] - part[on]) * c[:, 3:] / 255
    return Image.fromarray(out.astype('uint8'))


def light(image, bare, layers, colours, yaw, pitch, scale, size, centre):
    """Draws the light over a picture: behind what stands before it, which is read
    from bare, the picture as render() made it."""
    from PIL import Image, ImageChops, ImageDraw
    w, h = size
    view, solid = rx(pitch) @ ry(yaw), np.asarray(bare).astype(int)
    empty = Image.fromarray((np.abs(solid - solid[0, 0]).max(2) == 0).astype('uint8') * 255)
    behind, before = (Image.new('RGB', size) for _ in range(2))
    pens = [ImageDraw.Draw(k) for k in (behind, before)]
    for layer in layers.values():
        for p, uv in layer.faces:
            q = (p - np.array(centre)) @ view.T
            pen = pens[int(q[:, 2].mean() > 0)]
            for i in range(6):
                a, b, v = i / 6, (i + 1) / 6, uv[0][1] + (uv[3][1] - uv[0][1]) * (i + .5) / 6
                r = [q[0] + (q[3] - q[0]) * a, q[1] + (q[2] - q[1]) * a, q[1] + (q[2] - q[1]) * b, q[0] + (q[3] - q[0]) * b]
                c = colours[min(15, int(v * 16)), int(uv[0][0] * 32)]
                pen.polygon([(w / 2 + x * scale, h / 2 - y * scale) for x, y, _ in r], fill=tuple(int(k) * int(c[3]) // 255 for k in c[:3]))
    lit = ImageChops.multiply(behind, Image.merge('RGB', [empty] * 3))
    return ImageChops.screen(ImageChops.screen(image, lit), before)


def backed(faces):
    """The back wears the paint of the front: every part is the same on both
    sides, but the painted light comes from the front and leaves the back dull."""
    key = lambda p: tuple(sorted(tuple(k) for k in (np.round(p, 2) + 0.).tolist()))
    front = {key(f[0]): f for f in faces if f[1][2] > .02}
    out = []
    for p, normal, mat, uv, kind in faces:
        twin = front.get(key(p * [1, 1, -1])) if normal[2] < -.02 else None
        if twin:
            uv = np.array([twin[3][np.abs(twin[0] - k).sum(1).argmin()] for k in p * [1, 1, -1]])
        out.append((p, normal, mat, uv, kind))
    return out


def build():
    parts = {'staff': staff(), 'wing_r': wing(), 'crown': crown(), 'piece': piece(), 'shrine': shrine(), 'motes': motes(),
             'vane_up': vane(*VANES[0], True), 'vane_low': vane(*VANES[1], False), 'prong': prong(), 'gyro': gyro(3, 3), 'gyro_big': gyro(3.9, 4)}
    parts['wing_l'] = mirrored(parts['wing_r'])
    for n, tall, x, y in (('tower_big', 6.2, 16.6, CROWN + 5.4), ('tower_small', 2.9, 14.4, CROWN - 5.8)):
        parts[n + '_r'] = moved(tower(tall), (x, y, 0))
        parts[n + '_l'] = mirrored(parts[n + '_r'])
    glass = {n: faces for n, m in parts.items() if (faces := glazed(m))}
    groups = [('staff',), ('wing_r',), ('crown',), ('piece',), ('shrine',), ('motes',), ('tower_big_r',), ('tower_small_r',),
              ('vane_up',), ('vane_low',), ('prong',), ('gyro',), ('gyro_big',)]
    same = {n[:-1] + 'l': n for n in ('wing_r', 'tower_big_r', 'tower_small_r')}
    print({n: len(m.faces) for n, m in parts.items()}, sum(len(m.faces) for m in parts.values()))
    picture, shown = painted(parts, groups, COLOURS, LIT, DENSITY / FINE, scale=FINE, same=same, spill=SPILL, width=512, gloss=.9, spark=.012)
    return picture, {n: backed([(p / FINE, *rest) for p, *rest in faces]) for n, faces in shown.items()}, glass


def person(picture):
    """Someone 1.8 blocks tall who holds it, for the previews: the hand is at (0, 0, 0)."""
    picture, k = picture.copy(), 1 / 16 * .94 / SIZE
    out, floor = [], -13.5 * k
    for n, (low, high, colour) in enumerate((((-4, 0, -2), (4, 12, 2), (70, 78, 110)), ((-4, 12, -2), (4, 24, 2), (112, 92, 150)), ((-4, 24, -4), (4, 32, 4), (206, 164, 140)),
                                             ((4, 12, -2), (8, 24, 2), (124, 104, 162)), ((-8, 20, -2), (-4, 24, 2), (124, 104, 162)), ((-8, 20, 2), (-4, 24, 10), (206, 164, 140)))):
        m = Mesh()
        m.box(np.array(low) * k, np.array(high) * k, 'x')
        picture[-2 * n - 2:, -2:] = picture[-2 * n - 2:, -2:]
        picture[-2 * n - 2:picture.shape[0] - 2 * n, -2:] = colour
        spot = (1 - 1 / picture.shape[1], 1 - (2 * n + 1) / picture.shape[0])
        out += [(p + np.array([6 * k, floor - 8.5 * k, -9 * k]), normal, 'x', np.array([spot] * 4), 'body') for p, normal, _ in m.faces]
    return picture, out


def main(out):
    from PIL import Image
    star_circle.CORE = {GOLD: ((255, 248, 214), (255, 196, 92)), GREEN: ((214, 255, 238), (62, 232, 166))}
    picture, shown, glass = build()
    paint = panes()
    write_glass(out, glass, paint)
    lights, colours = circles(), star_circle.gradient()
    small = {n: [(p * SIZE, *rest) for p, *rest in faces] for n, faces in shown.items()}
    write_obj(out, 'broken_staff', picture, small, still=tuple(small), by='build_broken_staff.py', night=OWN, lift=LIFT)
    text, mtl = star_circle.obj({n: scaled(k) for n, k in lights.items()}, 'staff_circles.png', 'staff_circles', 0, tuple(lights))      # the staff is upright most of the time
    (out / 'staff_circles.obj').write_text(text.replace('star_circle.py', 'build_broken_staff.py'))
    (out / 'staff_circles.mtl').write_text(mtl)
    Image.fromarray(colours).save(out / 'staff_circles.png')

    def whole(parts):                                                        # with every copy of what is drawn more than once
        put_ = {}
        for n, some in parts.items():
            places = [(ry(k * 90), 0) for k in range(4)] if n.startswith('vane') or n == 'prong' else [(np.eye(3), y) for y, g in GYROS if g == n] if n.startswith('gyro') else [(np.eye(3), 0)]
            put_[n] = [(p @ Q.T + np.array([0, y, 0]), Q @ normal, *rest) for Q, y in places for p, normal, *rest in some]
        return put_

    faces = [f for part in whole(shown).values() for f in part]
    clear = whole(glass)
    seen, body = person(picture)

    def shot(yaw, pitch, scale, size, centre, back=(8, 16, 40), held=False):
        image, depth = render(seen, faces + (body if held else []), yaw, pitch, scale, size, np.array(centre, float), False, LIT, LIFT, True)
        image = np.asarray(image).copy()
        image[(image == image[0, 0]).all(2)] = back
        bare = Image.fromarray(image)
        rest = {n: k for n, k in lights.items() if not n.startswith(('draw', 'seal', 'flare', 'pillar', 'pulse'))}
        return light(glaze(bare, depth, clear, paint, yaw, pitch, scale, size, centre), bare, rest, colours, yaw, pitch, scale, size, centre)

    def sheet(file, size, *shots):
        out_ = Image.new('RGB', size)
        for x, *rest in shots:
            out_.paste(shot(*rest), (x, 0))
        out_.save(out / file)

    sheet('front.png', (1536, 1024), (0, 0, 9, 18, (1000, 1024), (0, 35 + UPPER, 0)), (1000, 0, 9, 8.9, (536, 1024), (0, 13, 0)))
    sheet('round.png', (1800, 1100), (0, -35, 14, 17, (900, 1100), (0, 33 + UPPER, 0)), (900, 145, 14, 17, (900, 1100), (0, 33 + UPPER, 0)))
    sheet('held.png', (1500, 1000), (0, 0, 6, 8.2, (500, 1000), (6, 8, 0), (112, 146, 176), True), (500, -40, 10, 8.2, (500, 1000), (6, 8, 0), (112, 146, 176), True),
          (1000, 0, 6, 8.2, (500, 1000), (6, 8, 0), (10, 12, 26), True))
    sheet('shaft.png', (1500, 1000), (0, -20, 12, 40, (750, 1000), (0, 9, 0)), (750, -20, 12, 40, (750, 1000), (0, -20, 0)))
    sheet('crystals.png', (1800, 900), (0, -20, 8, 62, (600, 900), (0, WING + 4, 0)), (600, -20, 8, 46, (600, 900), (0, -28 - LOWER, 0)), (1200, -28, 10, 46, (600, 900), (0, CROWN - 1, 0)))

    icon(shot, out / 'broken_staff_icon.png')
    if '--ship' in sys.argv:
        ship(out, list(small), list(glass), list(lights))


def icon(shot, path):
    """The upper part of the staff, leaning as items do. See-through is what differs on black and on white."""
    from PIL import Image
    size, k = 1024, 11
    dark, pale = (np.asarray(shot(0, 6, k, (size, size), (0, WING + 11, 0), back=(c, c, c))).astype(float) for c in (0, 255))
    alpha = 1 - (pale - dark).mean(2) / 255
    colour = np.where(alpha[..., None] > .02, dark / np.maximum(alpha, .02)[..., None], 0)
    image = Image.fromarray(np.dstack([np.clip(colour, 0, 255), alpha * 255]).astype('uint8'), 'RGBA').rotate(-40, Image.BICUBIC).crop((190, 190, 834, 834)).resize((64, 64), Image.LANCZOS)
    pixels = np.asarray(image).copy()
    pixels[..., 3] = np.where(pixels[..., 3] > 70, 255, 0)                   # the game cuts, it does not blend
    Image.fromarray(pixels, 'RGBA').save(path)


def ship(out, solid, glass, lights):
    """One model for every part. Their order is BSM_PARTS in kubejs/startup_scripts/eg_broken_staff_item.js."""
    home = Path(__file__).parents[2] / 'kubejs/assets/egsf'
    models = {n: model('broken_staff', show=(n,), every=solid) for n in solid}
    for n in solid:
        if n.startswith('tower'):                                            # with its light out
            models[n + '_out'] = {**models[n], 'emissive_ambient': False}
    models.update({'glass_' + n: model('staff_glass', show=(n,), every=glass, glass=True) for n in glass})
    models.update({'light_' + n: model('staff_circles', show=(n,), every=lights, glass=True) for n in lights})
    here = lambda text: text.replace('egsf_probe:models/item/', 'egsf:models/item/broken_staff/').replace('egsf_probe:item/', 'egsf:item/broken_staff/')
    files = {f'models/item/broken_staff/{n}.json': here(json.dumps({k: v for k, v in m.items() if k != 'display'}, indent=1)) for n, m in models.items()}
    for n in ('broken_staff', 'staff_glass', 'staff_circles'):
        for path, data in obj_files(out, n).items():
            files[path.replace('assets/egsf_probe/', '').replace('/item/', '/item/broken_staff/')] = here(data) if isinstance(data, str) else data
    files['textures/item/broken_staff/icon.png'] = (out / 'broken_staff_icon.png').read_bytes()
    for n, x in staff_sounds.sounds().items():
        files[f'sounds/broken_staff/{n}.ogg'] = cannon_sounds.ogg(x)
    listed = json.loads((home / 'sounds.json').read_text())
    listed.update({f'broken_staff.{n}': {'sounds': [f'egsf:broken_staff/{n}']} for n in staff_sounds.LOUD})
    files['sounds.json'] = json.dumps(listed, indent=2) + '\n'
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(data.encode() if isinstance(data, str) else data)
    print(len(files), 'files;', ' '.join(models))


def scaled(layer):
    out = Layer()
    out.faces = [(p * SIZE, uv) for p, uv in layer.faces]
    return out


if __name__ == '__main__':
    main(Path(sys.argv[1]))
