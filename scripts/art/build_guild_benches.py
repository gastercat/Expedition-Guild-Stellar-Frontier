"""Builds the guild repair bench and the upgrade altar: one frame, two tops.
    python3 scripts/art/build_guild_benches.py <folder> [--ship]
Writes <name>.obj/.mtl/.png of both and the pictures bench_view.png,
altar_view.png and pair_view.png. --ship puts the files of the game into
kubejs/assets/egsf. Needs numpy and Pillow.

The blocks are Forge OBJ models. What floats over the altar moves, so it is not
in its model: kubejs/client_scripts/eg_upgrade_altar.js draws it, with the
picture float_paint() makes (textures/effect/upgrade_altar.png). idle() shows
the same thing for the preview; keep the two in step.

Designs: .claude/art-briefs/upgrade_altar (rena, 2026-12-28): altar E, bench B.
The waist is not theirs: the Project Maintainer asked for a sloped one, broad at
the foot, as on Iron's Spells' scroll forge. Only that idea is taken from it.

Units are a sixteenth of a block, the middle of the block at x = z = 0, the
floor at y = 0, the front at +z (turned to north, -z, in the game's files). The table is TOP high: the weapon lies there
when it is repaired (kubejs/server_scripts/eg_guild_repair.js, RB_SCENE).
"""
import json
import sys
from math import atan2, cos, degrees, pi, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import many_star, prism
from build_broken_staff import glaze
from mesh_paint import noise
from obj_model import Mesh, painted, render, rx, ry, rz, write_obj

TOP = 11.5
LEG = 6.3                          # the middle of a lamp, from the middle of the block
WAIST = (4.0, 2.5), (2.2, 8.9)     # half as wide, how high: at the foot and under the table
DENSITY = 6                        # texels per unit
COLOURS = {'stone': (92, 84, 116), 'dark': (72, 64, 104), 'anvil': (126, 124, 144), 'gold': (226, 160, 62), 'wood': (122, 68, 42),
           'cloth': (74, 38, 150), 'silver': (206, 208, 236), 'chart': (28, 26, 84), 'purple': (112, 62, 178), 'iron': (150, 152, 172), 'tongs': (78, 80, 100),
           'leather': (128, 68, 40), 'flap': (146, 82, 48),
           'tube': (96, 190, 255), 'tube_core': (186, 236, 255), 'gem_a': (62, 124, 240), 'gem_b': (104, 176, 255), 'gem_c': (176, 220, 255), 'rune': (178, 112, 255)}
LIT = 'tube', 'tube_core', 'gem_a', 'gem_b', 'gem_c', 'rune'
SPILL = (22, 52, 92), (70, 48, 14)
UP = rx(-90)                       # what was drawn along z stands up


def add(m, part, Q=np.eye(3), o=(0, 0, 0)):
    m.faces += part.turned(Q, o).faces


def upright(m, profile, mat, x=0, z=0, n=8):
    """profile: (radius, height)."""
    k = Mesh()
    k.lathe(profile, mat, n)
    add(m, k, UP, (x, 0, z))


def frustum(m, low, high, y0, y1, mat, x=0, z=0):
    m.solid([(x + a * low, y0, z + b * low) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            + [(x + a * high, y1, z + b * high) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], mat)


def stud(m, at, Q=np.eye(3), r=.34):
    """A round-headed rivet, on a face that looks along Q's z."""
    k = Mesh()
    k.lathe([(r, 0), (r * .8, .2), (0, .3)], 'gold', 8)
    add(m, k, Q, at)


def bar(m, a, b, thick, mat, turn=0):
    """A square rod from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    c, s = cos(radians(turn)), sin(radians(turn))
    u, w = (u * c + w * s) * thick / 2, (w * c - u * s) * thick / 2
    m.solid([p + i * u + j * w for p in (a, b) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))], mat)


def gear(m, r, thick, teeth=10):
    """Round z, its back at 0."""
    n = teeth * 2
    for k in range(n):
        a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
        p = [(cos(t) * q, sin(t) * q) for t, q in ((a, r * .62), (b, r * .62), (b, r * .84), (a, r * .84))]
        m.solid([(*c, 0) for c in p] + [(*c, thick) for c in p], 'gold')
        if k % 2 == 0:
            m.box((r * .8, -r * .11, .08), (r, r * .11, thick - .08), 'gold', rz(degrees((a + b) / 2)))
    for k in range(4):
        m.box((r * .1, -r * .09, .1), (r * .68, r * .09, thick - .1), 'gold', rz(k * 90 + 45))
    m.lathe([(r * .3, 0), (r * .3, thick), (r * .2, thick + .2), (0, thick + .2)], 'gold', 8)


def on_sides(m, draw, sides=range(4)):
    """What draw() makes for the front, on more sides. 0 front, 1 right, 2 back, 3 left."""
    for k in sides:
        part = Mesh()
        draw(part)
        add(m, part, ry(90 * k))


# ---- what both have
def frame(altar):
    m = Mesh()
    slope = degrees(atan2(WAIST[0][0] - WAIST[1][0], WAIST[1][1] - WAIST[0][1]))
    for x in (LEG, -LEG):
        for z in (LEG, -LEG):
            sx, sz = np.sign(x), np.sign(z)
            fx, fz = sx * 6.05, sz * 6.05
            frustum(m, 1.95, 1.55, 0, 2.3, 'stone', fx, fz)
            stud(m, (fx, 1.05, fz + sz * 1.76), ry(0 if sz > 0 else 180) @ rx(-9.9))
            stud(m, (fx + sx * 1.76, 1.05, fz), ry(90 * sx) @ rx(-9.9))
            upright(m, [(0, 2.25), (1.12, 2.25), (1.12, 3.1), (.95, 3.35), (.95, 3.65), (0, 3.65)], 'gold', x, z)
            upright(m, [(.72, 3.6), (.72, 8.1)], ['tube', 'tube_core'] * 4, x, z)
            upright(m, [(0, 8), (.95, 8), (.95, 8.3), (1.15, 8.55), (1.15, 9.1), (0, 9.1)], 'gold', x, z)

    def front(k):
        k.box((-4.6, .15, 5.55), (4.6, 1.75, 7.15), 'stone')                 # between the feet
        (a, y0), (b, y1) = WAIST
        bar(k, (a, y0 + .1, a), (b, y1, b), .46, 'gold', 45)                 # a fine gold line up every edge of the waist
        for y, w in ((3.3, .16), (7.9, .16)) if altar else ():               # light in two seams of the waist
            q = Mesh()
            half = a - (y - y0) * (a - b) / (y1 - y0)
            q.box((-half + .2, -w, -.1), (half - .2, w, .07), 'rune')
            add(k, q, rx(-slope), (0, y, half))
    on_sides(m, front)
    m.box((-5.5, .1, -5.5), (5.5, 1.5, 5.5), 'dark')
    frustum(m, 4.9, 4.6, 1.5, 2.5, 'stone')                                 # the step the waist stands on
    frustum(m, *[w for w, _ in WAIST], *[y for _, y in WAIST], 'dark')
    frustum(m, 2.5, 5.0, 8.8, 9.9, 'dark')
    on_sides(m, lambda k: k.box((-2.6, 8.4, 2.1), (2.6, 8.85, 2.6), 'gold'))

    def side(k):                                                             # the gear lies on the slope of the waist
        q = Mesh()
        gear(q, 1.8, .62, 12)
        add(k, q, rx(-slope), (0, 5.6, WAIST[0][0] - (5.6 - 2.5) * (WAIST[0][0] - WAIST[1][0]) / 6.4))
    on_sides(m, side, (1, 3) if altar else (3,))                             # on the right of the bench hang the tools
    return m


def banner(m, sides=(0, 2)):
    def front(k):
        shape = lambda w, y0, y1, tip: [(-w, y1), (w, y1), (w, y0), (0, y0 - tip), (-w, y0)]
        for w, y0, tip, thick, mat, z in ((1.75, 7.5, 1.5, .1, 'gold', 7.68), (1.42, 7.64, 1.2, .13, 'cloth', 7.72)):
            q = Mesh()
            prism(q, shape(w, y0, TOP + .04, tip), thick, mat)
            add(k, q, o=(0, 0, z))
        k.box((-1.75, TOP - .02, 6.7), (1.75, TOP + .16, 7.8), 'gold')
        k.box((-1.42, TOP - .02, 6.5), (1.42, TOP + .2, 7.84), 'cloth')
        q = Mesh()
        many_star(q, 0, 8.7, [(90, 1.7), (270, 1.7), (0, 1.05), (180, 1.05)], .4, .26, ('gold', 'gold'))
        add(k, q, o=(0, 0, 7.8))
    on_sides(m, front, sides)


def cap(m, x, z, low, high, half):
    """A wooden block on a corner of the table, in brass."""
    sx, sz = np.sign(x), np.sign(z)
    m.box((x - half + .12, low + .12, z - half + .12), (x + half - .12, high - .12, z + half - .12), 'wood')
    for a in (-1, 1):
        for y in (low + .16, high - .16):
            m.box((x - half, y - .17, z + a * (half - .16) - .16), (x + half, y + .17, z + a * (half - .16) + .16), 'gold')
            m.box((x + a * (half - .16) - .16, y - .17, z - half + .05), (x + a * (half - .16) + .16, y + .17, z + half - .05), 'gold')
        for b in (-1, 1):
            m.box((x + a * (half - .16) - .17, low + .05, z + b * (half - .16) - .17), (x + a * (half - .16) + .17, high - .05, z + b * (half - .16) + .17), 'gold')
    stud(m, (x, (low + high) / 2, z + sz * (half - .13)), ry(0 if sz > 0 else 180), .36)
    stud(m, (x + sx * (half - .13), (low + high) / 2, z), ry(90 * sx), .36)


CORNERS = [(a, b) for a in (1, -1) for b in (1, -1)]


# ---- the repair bench
def bench():
    m = Mesh()
    h, v, low = 7.45, .3, 9.8                                                # one thick plate, its rim ground bright
    m.box((-h, low, -h), (h, TOP - .4, h), 'anvil')
    frustum(m, h, h - v, TOP - .4, TOP, 'anvil')
    for a, b in CORNERS:
        cap(m, a * 6.7, b * 6.7, 9.55, TOP + .24, 1.25)
        stud(m, (a * 6.7, TOP + .1, b * 6.7), UP, .42)
    banner(m)

    def hook(k, x):                                                          # on the front; the tools hang on the right
        k.box((x - .3, 9.2, 6.75), (x + .3, 9.85, 7.35), 'gold')
        q = Mesh()
        for i in range(8):
            a, b = radians(45 * i), radians(45 * (i + 1))
            bar(q, (cos(a) * .42, sin(a) * .42, 0), (cos(b) * .42, sin(b) * .42, 0), .2, 'gold')
        add(k, q, ry(90), (x, 8.85, 7.05))

    def tools(k):
        for x in (-2.9, -.2, 2.9):
            hook(k, x)
        x = -2.9                                                             # hammer
        k.box((x - .22, 7.9, 6.85), (x + .22, 8.6, 7.25), 'iron')
        k.box((x - 1.3, 6.5, 6.4), (x + 1.3, 7.95, 7.7), 'iron')
        for s in (1, -1):
            k.box((x + s * 1.3, 6.4, 6.3), (x + s * 1.62, 8.05, 7.8), 'iron')
        q = Mesh()
        q.lathe([(0, -6.5), (.3, -6.5), (.42, -5), (.36, -3.4), (0, -3.4)], 'wood', 8)
        q.lathe([(0, -3.5), (.5, -3.5), (.5, -2.9), (.3, -2.7), (0, -2.7)], 'gold', 8)
        add(k, q, rx(90), (x, 0, 7.05))
        x = -.2                                                              # tongs
        for s in (1, -1):
            line = [(s * .12, 8.5), (s * .62, 7.9), (s * .5, 7.2), (-s * .1, 6.6), (-s * .62, 5.4), (-s * .66, 4.2), (-s * .4, 3)]
            for (a, b), (c, d), w in zip(line, line[1:], (.34, .42, .46, .42, .36, .3)):
                bar(k, (x + a, b, 7.05 + s * .1), (x + c, d, 7.05 + s * .1), w * 1.15, 'tongs')
        stud(k, (x, 6.7, 7.3), r=.36)
        x = 2.9                                                              # the kit
        k.box((x - 1.25, 5.3, 6.4), (x + 1.25, 8, 7.45), 'leather')
        k.box((x - 1.35, 6.7, 6.35), (x + 1.35, 8.2, 7.7), 'flap')
        k.box((x - .35, 6.2, 7.5), (x + .35, 7.1, 7.85), 'gold')
        for s in (1, -1):
            k.box((x + s * .5 - .14, 8.1, 6.9), (x + s * .5 + .14, 8.6, 7.2), 'leather')
    on_sides(m, tools, (1,))
    return m


# ---- the altar
def altar():
    m = Mesh()
    h = 7.3
    m.box((-h, 9.8, -h), (h, TOP - .15, h), 'stone')
    m.quad([(-h + .3, TOP - .1, h - .3), (h - .3, TOP - .1, h - .3), (h - .3, TOP - .1, -h + .3), (-h + .3, TOP - .1, -h + .3)], (0, 1, 0), 'chart')
    on_sides(m, lambda k: [k.box((-4.6, TOP - .2, 6.55), (4.6, TOP + .1, 7.45), 'purple'),
                           [k.box((s * 4.0, TOP - .25, 6.45), (s * 4.9, TOP + .2, 7.55), 'silver') for s in (1, -1)]])
    for a, b in CORNERS:
        x, z = a * 6.45, b * 6.45
        cap(m, x, z, 9.3, 12, 1.5)
        frustum(m, 1.3, 1.1, 11.95, 12.35, 'gold', x, z)
        upright(m, [(0, 12.3), (.62, 12.35), (.98, 13.5), (.62, 14.7), (0, 15.6)], ['gem_a', 'gem_b', 'gem_c', 'gem_a', 'gem_b', 'gem_a'], x, z, 6)
    upright(m, [(4.55, TOP - .1), (4.6, TOP + .22), (5.2, TOP + .22), (5.3, TOP - .1)], 'gold', n=28)       # the star ring
    for k in range(8):
        big = k % 2 == 0
        w = .62 if big else .4
        m.box((4.35, TOP - .1, -w), (5.6 if big else 5.4, TOP + .42, w), 'gold', ry(45 * k))
    q = Mesh()
    many_star(q, 0, 0, [(90, 3.7), (270, 3.7), (0, 3.7), (180, 3.7)], .72, .3, ('silver', 'silver'))
    add(m, q, UP, (0, TOP - .1, 0))
    banner(m)
    return m


# ---- what cannot be modelled: painted on the texels
def ridge(d, width):
    return np.exp(-(d / width) ** 2)[:, None]


def on_anvil(p, n, c):
    if n[1] < .9:
        return c * (.95 + .1 * noise(p * [3, .5, 3], 11))[:, None]
    x, z = p[:, 0], p[:, 2]
    r = np.hypot(x, z)
    c = c * (.97 + .06 * noise(np.stack([x * .5 + z * 2.4, z * 0, x * .2], 1), 12) + .05 * noise(p * .5, 13))[:, None]
    c = c + 34 * np.exp(-(r / 2.6) ** 2)[:, None]                           # beaten bright in the middle
    c = c + 30 * (np.maximum(np.abs(x), np.abs(z)) > 6.75)[:, None]          # and on the rim
    for k in range(15):                                                      # scratches
        a, t = k * 1.7, .35 + .9 * ((k * 5) % 7) / 7
        x0, z0 = 6.2 * sin(k * 2.1), 6.2 * cos(k * 3.7)
        along, off = (x - x0) * cos(t) + (z - z0) * sin(t), (z - z0) * cos(t) - (x - x0) * sin(t)
        c = c + (20 if k % 3 else -20) * ridge(off, .11) * (np.abs(along) < .7 + a % 1.6)[:, None]
    return c


def on_chart(p, n, c):
    x, z = p[:, 0], p[:, 2]
    r, a = np.hypot(x, z), np.arctan2(z, x)
    gold, blue, violet = np.array([246, 190, 90]), np.array([110, 132, 255]), np.array([92, 48, 158])
    out = c * (1 + .12 * noise(p * .6, 21))[:, None] + np.array([26, 14, 60]) * np.exp(-(r / 2.6) ** 2)[:, None]
    band = (r > 5.35) & (r < 6.35)
    out = np.where(band[:, None], violet * (.9 + .12 * noise(p, 22))[:, None], out)
    mix = lambda out, tint, k: out * (1 - k) + tint * k
    for q, w, tint, k in ((3.05, .1, gold, .9), (4.3, .08, blue, .7), (1.55, .07, blue, .55), (6.42, .1, gold, .8)):
        out = mix(out, tint, k * ridge(r - q, w))
    step = (a / (2 * pi) * 48) % 1 - .5
    tick = (r > 3.7) & (r < 4.25) & (np.abs(step) * r * 2 * pi / 48 < .075)
    out = np.where(tick[:, None], gold * .85, out)
    cross = ((np.abs(x) < .06) | (np.abs(z) < .06)) & (r < 4.4)
    out = np.where(cross[:, None], mix(out, gold, .6), out)
    for k in range(26):                                                      # stars, and a few with rays
        b, q = k * 2.39996 + .4, 1 + 3 * ((k * 11) % 26) / 26
        dx, dz = np.abs(x - cos(b) * q), np.abs(z - sin(b) * q)
        big = k % 5 == 0
        out = mix(out, np.array([232, 236, 255]), np.maximum(ridge(np.hypot(dx, dz), .12), (ridge(np.minimum(dx, dz), .06) * (np.maximum(dx, dz) < .42)[:, None]) if big else 0))
    return out


def on_cloth(p, n, c):
    x = p[:, 0]
    fold = .5 + .5 * np.sin(x * 4.4 + .5 * np.sin(p[:, 1] * .7))
    weave = ((np.floor(x * DENSITY) + np.floor(p[:, 1] * DENSITY)) % 2) * .05
    return c * (.8 + .36 * fold + weave)[:, None]


def on_wood(p, n, c):
    axis = 1 if abs(n[1]) < .5 else 0
    q = p * np.where(np.arange(3) == axis, 4.2, .7)
    line = np.abs(noise(q, 31)) < .16
    return c * (1 + .16 * noise(q, 32) - .3 * line)[:, None]


def on_stone(p, n, c):
    return c * (1 + .08 * noise(p * 1.8, 44) + .07 * noise(p * .5, 45))[:, None]


def on_leather(p, n, c):
    seam = np.minimum(np.abs(np.abs(p[:, 2] + 2.9) - 1.08), 9)               # it hangs at z = -2.9
    stitch = (seam < .1) & ((p[:, 1] * 2.4) % 1 < .55) & (n[0] > .5)
    return np.where(stitch[:, None], np.array([226, 176, 116]), c * (1 + .1 * noise(p * 2.2, 51))[:, None])


def on_tube(p, n, c):
    y = p[:, 1]
    return c + 60 * ridge(y - 5.85, .9) + 20 * np.sin(y * 5)[:, None]


PAINT = {'anvil': on_anvil, 'chart': on_chart, 'cloth': on_cloth, 'wood': on_wood, 'stone': on_stone, 'dark': on_stone,
         'leather': on_leather, 'flap': on_leather, 'tube': on_tube, 'tube_core': on_tube}


def decorate(picture, shown):
    """Runs PAINT over the baked texture: every texel is told where on the model it lies."""
    out, (h, w) = picture.astype(float), picture.shape[:2]
    for faces in shown.values():
        for points, normal, mat, uv, _ in faces:
            if mat not in PAINT:
                continue
            t = uv * (w, h)
            keep = max(([0, 1, 2], [0, 2, 3], [0, 1, 3]), key=lambda k: abs(np.linalg.det(np.array([t[k[1]] - t[k[0]], t[k[2]] - t[k[0]]]))))
            i, j, k = keep
            M = np.array([t[j] - t[i], t[k] - t[i]])
            if abs(np.linalg.det(M)) < 1e-6:
                continue
            (x0, y0), (x1, y1) = np.floor(t.min(0) + .01).astype(int) - 1, np.ceil(t.max(0) - .01).astype(int) + 1
            gx, gy = np.meshgrid(np.arange(max(0, x0), min(w, x1)), np.arange(max(0, y0), min(h, y1)))
            s = (np.stack([gx.ravel(), gy.ravel()], 1) + .5 - t[i]) @ np.linalg.inv(M)
            p = points[i] + s @ np.array([points[j] - points[i], points[k] - points[i]])
            out[gy.ravel(), gx.ravel()] = PAINT[mat](p, normal, out[gy.ravel(), gx.ravel()])
    return np.clip(out, 0, 255).astype('uint8')


# ---- what floats over the altar: see-through, drawn in one picture of 256 x 256
FLOAT = 256
STAR_AT = 20.2


def float_paint(preview=False):
    im = np.zeros((FLOAT, FLOAT, 4))
    y, x = np.mgrid[:FLOAT, :FLOAT] + .5
    r, a = np.hypot(x - 64, y - 64) / 64, np.arctan2(y - 64, x - 64)         # top left: the ring from above
    line = np.exp(-((r - .93) / .036) ** 2) + .7 * np.exp(-((r - .8) / .01) ** 2)
    step = (a / (2 * pi) * 60) % 1 - .5
    line += .8 * ((r > .8) & (r < (np.where(np.floor(a / (2 * pi) * 60) % 5 == 0, .92, .86))) & (np.abs(step) * r < .1))
    ring = (r < 1) & (x < 128) & (y < 128)
    im[ring] = np.dstack([np.full_like(r, 255), 178 + 34 * line.clip(0, 1), 66 + 50 * line.clip(0, 1), 245 * line.clip(0, 1)])[ring]
    for k, tint in enumerate(((64, 226, 206), (178, 104, 255))):             # top right: the two panels
        u, v = (x - 128 - 64 * k) / 64, y / 128
        on = (u >= 0) & (u < 1) & (v < 1)
        edge = np.minimum(np.minimum(u, 1 - u) * .6, np.minimum(v, 1 - v)) < .022
        d = np.hypot((u - .5) * .6, v - .5)
        a2 = np.arctan2(v - .5, (u - .5) * .6)
        ink = edge | (np.abs(d - .22) < .008) | (np.abs(d - .13) < .006) | (np.abs(np.hypot((u - .62) * .6, v - .4) - .09) < .006)
        ink |= (np.abs(d - .17) < .02) & (np.abs((a2 / (2 * pi) * 12) % 1 - .5) < .05)
        for row, length in ((.08, .5), (.12, .32), (.86, .6), (.9, .42)):
            ink |= (np.abs(v - row) < .007) & (u > .12) & (u < .12 + length)
        glow = .3 + .16 * np.sin(v * 40) * .3 + .2 * (1 - v)
        colour = np.where(ink[..., None], (np.array(tint) + 255) / 2, tint)
        im[on] = np.dstack([colour, 255 * np.where(ink, .95, glow)])[on]
    u, v = x / 128, (y - 128) / 128                                          # below left: the crystal, from its middle (0) to a tip (1)
    on = (x < 128) & (y >= 128)
    t = np.clip(v, 0, 1)[..., None]
    side = (u < .5)[..., None]                                               # a bright facet and a deep one lie side by side
    colour = np.where(side, np.array([250, 244, 255]) * (1 - t) + np.array([206, 158, 255]) * t, np.array([190, 160, 255]) * (1 - t) + np.array([136, 66, 236]) * t)
    u = (u * 2) % 1
    bright = (np.exp(-((u - .02) / .05) ** 2) + np.exp(-((u - .98) / .04) ** 2))[..., None].clip(0, 1)
    im[on] = np.dstack([colour * (1 - bright) + 255 * bright, 255 * (.84 + .14 * bright[..., 0] - .06 * t[..., 0])])[on]
    dx, dy = np.abs(x - 160) / 32, np.abs(y - 160) / 32                      # a spark
    on = (dx < 1) & (dy < 1)
    s = np.clip(np.exp(-(dx * dy * 40)) * (1 - np.maximum(dx, dy)) * 1.6 + np.exp(-(np.hypot(dx, dy) / .12) ** 2), 0, 1)
    im[on] = np.dstack([np.full_like(s, 255), 216 + 39 * s, 130 + 120 * s, 255 * s])[on]
    d = np.hypot(x - 224, y - 160) / 32                                      # white, tinted when drawn: a soft glow
    on = (x >= 192) & (y >= 128) & (y < 192)
    im[on] = np.dstack([np.full((FLOAT, FLOAT, 3), 255.), 255 * np.clip(1 - d, 0, 1) ** 3])[on]
    across, up = np.abs(x - 224) / 32, (y - 192) / 64                        # and a column of light, its foot below
    on = (x >= 192) & (y >= 192)
    im[on] = np.dstack([np.full((FLOAT, FLOAT, 3), 255.), 255 * (np.clip(1 - across, 0, 1) ** 1.6 * .8 + .2 * (across < .2)) * np.clip(up, 0, 1) ** .7])[on]
    r, a = np.hypot(x - 160, y - 224) / 32, np.arctan2(y - 224, x - 160)     # a white ring, for any colour
    line = np.exp(-((r - .92) / .05) ** 2) + .6 * np.exp(-((r - .74) / .03) ** 2)
    line += .7 * ((r > .74) & (r < .9) & (np.abs((a / (2 * pi) * 24) % 1 - .5) * r < .12))
    on = (x >= 128) & (x < 192) & (y >= 192)
    im[on] = np.dstack([np.full((FLOAT, FLOAT, 3), 255.), 245 * line.clip(0, 1) * (r < 1)])[on]
    if not preview:
        return im.clip(0, 255).astype('uint8')
    for k, tint in enumerate(((70, 232, 190), (232, 110, 240), (96, 170, 255), (255, 190, 70), (20, 10, 34), (176, 96, 255))):
        im[208:224, 128 + 16 * k:144 + 16 * k] = (*tint, 235 if k < 4 else 255)    # materials, a silhouette and its rim
    return im.clip(0, 255).astype('uint8')


def sheet_quad(points, box):
    """A flat thing seen from both sides. box: its corner and size in the picture."""
    p, (x, y, w, h) = np.array(points, float), box
    n = np.cross(p[1] - p[0], p[3] - p[0])
    n /= np.linalg.norm(n)
    uv = np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float) / FLOAT
    return [(p, n, uv, False), (p, -n, uv, False)]


def crystal(tips, dip, box=(1, 129, 126, 126), o=(0, 0, 0)):
    """A cut star. tips: how far it reaches along x, z, up and down."""
    out, (x, y, w, h) = [], box
    a, b, up, down = tips
    for sx, sz, sy in [(i, j, k) for i in (1, -1) for j in (1, -1) for k in (1, -1)]:
        e = [np.array([sx * a, 0, 0.]), np.array([0, sy * (up if sy > 0 else down), 0.]), np.array([0, 0, sz * b])]
        mid = np.array([sx, sy, sz]) * dip * .62
        for i in range(3):
            for j in range(3):
                if i != j:
                    side = (e[i] / np.linalg.norm(e[i]) + e[j] / np.linalg.norm(e[j])) * dip * .86
                    p = np.array([mid, e[i], side, side])
                    n = np.cross(p[1] - p[0], p[2] - p[0])
                    n = n / np.linalg.norm(n) * (1 if n @ p.mean(0) > 0 else -1)
                    deep = ((sx > 0) + (sz > 0) + (sy > 0) + (j == (i + 1) % 3)) % 2 * w * .5
                    uv = np.array([(x + deep + w * .25, y), (x + deep + w * .03, y + h), (x + deep + w * .47, y + h * .1), (x + deep + w * .47, y + h * .1)]) / FLOAT
                    out.append((p + o, n, uv, False))
    return out


def ring_faces(r=5.4, y=STAR_AT - .6):
    return sheet_quad([(-r, y, r), (r, y, r), (r, y, -r), (-r, y, -r)], (0, 0, 128, 128))


def sparks(n=13):
    out = []
    for k in range(n):
        a, r, y, s = k * 2.39996, 2.6 + 3.4 * ((k * 5) % n) / n, 15 + 11 * ((k * 7) % n) / n, .32 + .3 * (k % 3 == 0)
        c = np.array([cos(a) * r, y, sin(a) * r])
        for Q in (ry(45), ry(135)):
            out += sheet_quad([c + Q @ np.array(p) * s for p in ((-1, 1, 0), (1, 1, 0), (1, -1, 0), (-1, -1, 0))], (128, 128, 64, 64))
    return out


def idle():
    out = crystal((3.5, 3.5, 6.8, 6), 1.05, o=(0, STAR_AT, 0)) + ring_faces() + sparks()
    for s, k in ((-1, 0), (1, 1)):
        Q, c = ry(s * -24), np.array([s * 6.2, 21.4, -1])
        out += sheet_quad([c + Q @ np.array(p) for p in ((-1.45, 2.4, 0), (1.45, 2.4, 0), (1.45, -2.4, 0), (-1.45, -2.4, 0))], (128 + 64 * k, 0, 64, 128))
    return out


def upgrading():
    """The gear is only a shape here: in the game it is the real one."""
    out = ring_faces() + ring_faces(6.3, STAR_AT - 1.5) + sparks()
    for grow, tile, z in ((0, 4, .16), (.22, 5, 0)):
        box = (130 + 16 * tile, 210, 12, 12)
        for w, y0, y1 in ((.62, 17.2, 26), (1.9, 16.5, 17.2), (.32, 13.9, 16.5), (.6, 13.4, 14)):
            w, y0, y1 = w + grow, y0 - grow, y1 + grow
            for face in ((z,), (-z,)) if z else ((0,),):
                out += sheet_quad([(-w, y1, face[0]), (w, y1, face[0]), (w, y0, face[0]), (-w, y0, face[0])], box)
    for k in range(4):
        a = radians(45 + 90 * k)
        out += crystal((.62, .62, 1.05, 1.05), .4, (130 + 16 * k, 210, 12, 12), (cos(a) * 4.6, STAR_AT + (1.4 if k % 2 else -.6), sin(a) * 4.6))
    return out


# ---- pictures
def picture_of(made, floating=None):
    picture, shown = made
    faces = [f for part in shown.values() for f in part]
    paint = float_paint(True)

    def shot(yaw, pitch, scale, size, centre, back=(24, 24, 52), night=False):
        centre = np.array(centre, float)
        image, depth = render(picture, faces, yaw, pitch, scale, size, centre, night, LIT, 0, True)
        from PIL import Image
        a = np.asarray(image).copy()
        a[(a == a[0, 0]).all(2)] = back
        image = Image.fromarray(a)
        return glaze(image, depth, {'x': floating}, paint, yaw, pitch, scale, size, centre) if floating else image
    return shot


def sheet(path, shot, busy=None):
    """Large from a corner, then front, side and top, then the other side and the other state."""
    from PIL import Image
    out = Image.new('RGB', (1800, 1200), (24, 24, 52))
    mid = (0, 13, 0) if busy else (0, 6, 0)
    out.paste(shot(-32, 27, 33 if busy else 38, (900, 1200), mid), (0, 0))
    for k, (yaw, pitch) in enumerate(((0, 0), (-90, 0), (0, 89.9))):
        out.paste(shot(yaw, pitch, 15.5, (300, 500), (0, 13, 0) if busy and pitch < 80 else (0, 6, 0)), (900 + 300 * k, 0))
    out.paste(shot(140, 27, 19, (450, 700), mid), (900, 500))
    out.paste((busy or shot)(-32, 27, 19, (450, 700), mid, **({} if busy else {'night': True, 'back': (8, 8, 16)})), (1350, 500))
    out.save(path)


def block_model(name):
    return {'credit': 'Expedition Guild, scripts/art/build_guild_benches.py', 'parent': 'minecraft:block/block', 'loader': 'forge:obj',
            'model': f'egsf:models/block/{name}.obj', 'flip_v': True, 'automatic_culling': False, 'render_type': 'minecraft:solid',
            'textures': {'particle': f'egsf:block/{name}'}}


def ship(out, names):
    from PIL import Image
    home = Path(__file__).parents[2] / 'kubejs/assets/egsf'
    for name in names:
        (home / f'models/block/{name}.obj').write_text((out / f'{name}.obj').read_text())
        (home / f'models/block/{name}.mtl').write_text((out / f'{name}.mtl').read_text().replace(f'map_Kd {name}.png', f'map_Kd egsf:block/{name}'))
        (home / f'models/block/{name}_model.json').write_text(json.dumps(block_model(name), indent=1) + '\n')
        (home / f'textures/block/{name}.png').write_bytes((out / f'{name}.png').read_bytes())
    Image.fromarray(float_paint()).save(home / 'textures/effect/upgrade_altar.png', optimize=True)


if __name__ == '__main__':
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    made = {}
    for name, top in (('guild_repair_bench', bench), ('guild_upgrade_altar', altar)):
        m = frame(top is altar)
        m.faces += top().faces
        picture, shown = painted({'body': m}, [('body',)], COLOURS, LIT, DENSITY, spill=SPILL, width=512, gloss=.55, spark=.02)
        made[name] = decorate(picture, shown), shown
        write_obj(out, name, made[name][0], {'body': [(p @ ry(180).T / 16 + (.5, 0, .5), ry(180) @ n, *rest) for p, n, *rest in shown['body']]}, still=('body',), by='build_guild_benches.py')
    if '--ship' in sys.argv:
        ship(out, made)
    work, magic, busy = picture_of(made['guild_repair_bench']), picture_of(made['guild_upgrade_altar'], idle()), picture_of(made['guild_upgrade_altar'], upgrading())
    sheet(out / 'bench_view.png', work)
    sheet(out / 'altar_view.png', magic, busy)
    pair = Image.new('RGB', (1800, 1100))
    for k, shot in enumerate((work, magic)):
        pair.paste(shot(-32, 25, 34, (900, 1100), (0, 11.5, 0)), (900 * k, 0))
    pair.save(out / 'pair_view.png')
