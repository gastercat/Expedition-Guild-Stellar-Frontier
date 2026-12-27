"""紫電神諭 · 雷弦, the Gunner's Ch6 bow, as a compound bow: its models, how it
sits in the hand, and the arms that draw it.

    python3 scripts/art/build_thunder_bow.py [preview dir]

After the Project Maintainer's concept sheet of 2026-12-27
(.claude/art-briefs/era_guns/07_thunder_bow.png). They asked for the working
parts of a real compound bow: wheels that turn, cables from wheel to wheel, a
piston in each limb, a sight, a stabiliser. Violet like the steel it is made of.
It replaces the flat bow of 2026-12-13.

The bow is iceandfire:dragonbone_bow with CustomModelData 1. Vanilla's `pull`
predicate picks one of the models written here, nearly one for every tick:
- the limbs bend about PIVOT, each wheel rolls, its arm follows the string
- string, cables and pistons are stretched between their two ends
- all models share one texture; only the lightning has its own, which moves
- each has its own place in the hand, so the bow swings up with the arm

Units: one is UNIT pixels of the sheet, SIZE blocks. x runs from the bow to the
archer, y up, z out of the sheet; the origin is the middle of the grip. Only the
upper half is written down, the lower one is its mirror image.

The arms: kubejs/assets/egsf/player_animation/thunder_bow_aim.json, played and
turned to where the player looks by kubejs/client_scripts/eg_thunder_bow_aim.js.
Needs numpy, Pillow and scipy. Do not edit the output by hand.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

from build_triform_poses import HAND, HELD, angles, turn
from gun_parts import ribbon, smooth
from obj_model import Mesh, painted, rx, ry, rz, write_obj

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'kubejs/assets'
NAME, CMD = 'thunder_bow', 1
UNIT, SIZE, DEEP = 40, .043, 1.5        # pixels per unit, blocks per unit, how much thicker than flat
FINE = .25                              # the paint is worked out at this size
MID = 731                               # the row the two halves mirror each other in
GRIP = 340                              # column of the grip's middle
AXLE, PIVOT, PEG = (718, 140), (440, 310), (750, 252)
STRING = 750
NOCK_Y = 668                            # the arrow lies above the hand
DRAWN = 920                             # column of the nock at full draw
BEND = 14                               # degrees a limb gives
ROLL = 150                              # degrees a wheel turns
ARROW = 25                              # units from nock to point
TICKS = [0, 1, 2, 3, 4, 6, 8, 11, 14, 17, 20]      # of drawing, one model each
RAISE = 5                               # ticks until the arms are up; the string moves from the third on

COLOURS = {'navy': (62, 60, 112), 'steel': (34, 32, 56), 'silver': (150, 148, 178), 'gold': (255, 186, 82), 'grip': (40, 34, 52), 'hide': (138, 62, 226), 'scale': (172, 92, 250),
           'g0': (84, 26, 184), 'g1': (120, 46, 226), 'g2': (152, 78, 250), 'g3': (186, 122, 255), 'g4': (214, 172, 255), 'ice': (150, 196, 255), 'beam': (246, 226, 255), 'halo': (178, 92, 255)}
# At full draw the current is let into the crystals (Project Maintainer: as the flat bow did)
FULL = {**COLOURS, 'g0': (150, 70, 250), 'g1': (182, 110, 255), 'g2': (206, 150, 255), 'g3': (228, 192, 255), 'g4': (244, 224, 255), 'ice': (226, 244, 255), 'beam': (255, 250, 255), 'scale': (206, 140, 255), 'hide': (168, 88, 248), 'gold': (255, 208, 120)}
LIT = 'g0', 'g1', 'g2', 'g3', 'g4', 'ice', 'beam', 'halo'
FACET = 'g1', 'g3', 'g0', 'g2', 'g4', 'g1', 'g2'


def pt(x, y):
    return np.array([(x - GRIP) / UNIT, (MID - y) / UNIT])


def area(p):
    return .5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, np.roll(p, -1, 0)))


def ears(p):
    """A polygon, counter-clockwise, as triangles."""
    left, out = list(range(len(p))), []
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(left) > 3:
        best = None
        for i in range(len(left)):
            a, b, c = (left[(i + k) % len(left)] for k in (-1, 0, 1))
            if cross(p[a], p[b], p[c]) <= 1e-9:
                continue
            if any(cross(p[a], p[b], p[q]) >= 0 and cross(p[b], p[c], p[q]) >= 0 and cross(p[c], p[a], p[q]) >= 0 for q in left if q not in (a, b, c)):
                continue
            size = np.linalg.norm(p[a] - p[c])
            if best is None or size < best[0]:
                best = size, i, (a, b, c)
        if best is None:
            break
        out.append(best[2])
        del left[best[1]]
    return out + [tuple(left[:3])]


def plate(m, points, high, mat, low=0, bevel=(.12, .12), px=True):
    """An outline with bevelled edges, on both sides of the bow. low: only from
    there out, so that there is room between the two."""
    p = np.array([pt(*q) for q in points] if px else points, float)
    p = p[np.hypot(*(p - np.roll(p, 1, 0)).T) > 1e-4]
    if area(p) < 0:
        p = p[::-1]
    d = np.roll(p, -1, 0) - p
    d /= np.hypot(*d.T)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)                # inwards
    wide = min(bevel[0], .42 * abs(area(p)) / max(np.hypot(*(np.roll(p, -1, 0) - p).T).sum() / 2, 1e-6))
    both = n + np.roll(n, 1, 0)
    q = p + both / np.maximum((both ** 2).sum(1), .7)[:, None] * 2 * wide
    if area(q) < .3 * area(p):
        q = p + (p.mean(0) - p) * .15
    z0, z1, z2 = low * DEEP, (high - bevel[1]) * DEEP, high * DEEP
    tris = ears(q)
    for s in (1, -1):
        for t in tris:
            c = [(*q[i], s * z2) for i in t]
            m.quad(c + [c[2]], (0, 0, s), mat)
        for i in range(len(p)):
            j = (i + 1) % len(p)
            face = np.array([(*p[i], s * z1), (*p[j], s * z1), (*q[j], s * z2), (*q[i], s * z2)])
            v = np.cross(face[1] - face[0], face[3] - face[0])
            m.quad(face, v / max(np.linalg.norm(v), 1e-9) * (1 if v[2] * s > 0 else -1), mat)
            if low > 0:
                m.quad([(*p[i], s * z0), (*p[j], s * z0), (*p[j], s * z1), (*p[i], s * z1)], (*-n[i], 0), mat)
    for i in range(len(p)) if low <= 0 else ():
        j = (i + 1) % len(p)
        m.quad([(*p[i], -z1), (*p[j], -z1), (*p[j], z1), (*p[i], z1)], (*-n[i], 0), mat)


def bar(m, points, high, mat, low=0, bevel=(.1, .1), steps=2):
    """A plate along a curve: points of x, y and half its width, in pixels."""
    plate(m, ribbon(points, steps), high, mat, low, bevel)


def shard(m, points, spine, base, up, seed=0):
    """A blade of crystal with a ridge along spine, on both sides."""
    p, line = np.array([pt(*q) for q in points]), np.array([pt(*q) for q in smooth(spine, 5)])
    long = np.linspace(0, 1, len(line))
    k = [int(((line - q) ** 2).sum(1).argmin()) for q in p]
    ridge = [(*line[i], base + up * min(1, 3.4 * long[i] * (1 - long[i]) + .1)) for i in k]
    for s in (1, -1):
        for i in range(len(p)):
            j = (i + 1) % len(p)
            a, b = (*p[i], base), (*p[j], base)
            for n, face in enumerate(((a, b, ridge[j]), (a, ridge[j], ridge[i]))):
                c = np.array(face) * (1, 1, s * DEEP)
                v = np.cross(c[1] - c[0], c[2] - c[0])
                if np.linalg.norm(v) > 1e-4:
                    m.quad([*c, c[2]], v / np.linalg.norm(v) * (1 if v[2] * s > 0 else -1), 'ice' if n and (i + seed) % 4 == 1 else FACET[(i * 3 + n * 2 + seed) % 7])
    for i in range(len(p)):
        j = (i + 1) % len(p)
        d = p[j] - p[i]
        out = np.array([d[1], -d[0]]) / max(np.hypot(*d), 1e-9) * (1 if area(p) > 0 else -1)
        m.quad([(*p[i], -base * DEEP), (*p[j], -base * DEEP), (*p[j], base * DEEP), (*p[i], base * DEEP)], (*out, 0), 'g0')


def disc(m, x, y, r, z0, z1, mat, n=8):
    """A round piece on both sides."""
    o = pt(x, y)
    for s in (1, -1):
        m.lathe([(0, z0 * DEEP), (r - .08, z0 * DEEP), (r, z0 * DEEP + .08), (r, z1 * DEEP - .1), (r - .1, z1 * DEEP), (0, z1 * DEEP)], mat, n, (*o, 0), np.diag([1., 1, 1]) if s > 0 else ry(180))


def ringed(m, x, y, r0, r1, high, mat, n=18, a0=0, a1=360, low=0, bevel=.08):
    """A ring or a part of one, square in section with its outer edges cut."""
    o = pt(x, y)
    t = np.radians(np.linspace(a0, a1, n + 1))
    c = np.stack([np.cos(t), np.sin(t)], 1)
    z = high * DEEP
    for a, b in zip(c, c[1:]):
        mid = (a + b) / np.linalg.norm(a + b)
        at = lambda u, r, h: (*(o + u * r), h)
        for s in (1, -1):
            m.quad([at(a, r0, s * z), at(b, r0, s * z), at(b, r1 - bevel, s * z), at(a, r1 - bevel, s * z)], (0, 0, s), mat)
            m.quad([at(a, r1 - bevel, s * z), at(b, r1 - bevel, s * z), at(b, r1, s * (z - bevel)), at(a, r1, s * (z - bevel))], (*mid * .707, s * .707), mat)
        m.quad([at(a, r1, bevel - z), at(b, r1, bevel - z), at(b, r1, z - bevel), at(a, r1, z - bevel)], (*mid, 0), mat)
        m.quad([at(a, r0, -z), at(b, r0, -z), at(b, r0, z), at(a, r0, z)], (*-mid, 0), mat)
    if a1 - a0 < 360:
        for u, w in ((c[0], -1), (c[-1], 1)):
            m.quad([at(u, r0, -z), at(u, r1, -z), at(u, r1, z), at(u, r0, z)], (-u[1] * w, u[0] * w, 0), mat)


# ---- the parts of the upper half

def riser():
    """What does not move: the blade, the plate with the star, the braces and the clasp."""
    m = Mesh()
    shard(m, [(175, 500), (195, 440), (232, 352), (290, 298), (340, 230), (375, 175), (410, 150), (455, 126), (430, 170), (416, 215), (402, 264), (388, 264), (320, 314), (300, 345), (278, 384), (240, 410), (208, 446)],
          [(175, 500), (250, 372), (330, 288), (396, 208), (455, 126)], .5, .42, 1)
    bar(m, [(454, 128, 2), (428, 195, 6), (408, 262, 7)], .66, 'gold', bevel=(.12, .16), steps=1)
    bar(m, [(410, 266, 7), (360, 294, 6), (320, 318, 7)], .66, 'gold', bevel=(.12, .16), steps=1)
    bar(m, [(320, 316, 7), (304, 350, 6), (280, 386, 7), (242, 414, 5), (206, 458, 4), (176, 499, 1)], .64, 'gold', bevel=(.12, .16), steps=1)
    plate(m, [(322, 322), (398, 280), (440, 270), (470, 262), (446, 316), (424, 352), (410, 366), (360, 396), (318, 420), (308, 398), (286, 386), (306, 352)], .72, 'navy', bevel=(.2, .16))
    plate(m, [(316, 424), (324, 434), (412, 378), (420, 352), (408, 356), (398, 372)], .82, 'gold', bevel=(.1, .14))
    for a in range(4):                                  # the guild's star, every half point its own slope
        for k in (0, 1):
            c, e = pt(365, 346), [pt(365 + math.cos(w) * r, 346 + math.sin(w) * r) for w, r in ((a * math.pi / 2, 30), (a * math.pi / 2 + (.785 if k else -.785), 9))]
            for s in (1, -1):
                f = np.array([(*c, .9 * DEEP * s), (*e[0], .74 * DEEP * s), (*e[1], .74 * DEEP * s)])
                v = np.cross(f[1] - f[0], f[2] - f[0])
                m.quad([*f, f[2]], v / np.linalg.norm(v) * (1 if v[2] * s > 0 else -1), 'gold')
    # joint and braces, open in between
    bar(m, [(265, 448, 9), (300, 424, 10), (330, 400, 12)], .42, 'steel', steps=1)
    bar(m, [(262, 462, 7), (308, 498, 7), (318, 540, 7), (308, 590, 7)], .42, 'steel', steps=1)
    bar(m, [(272, 480, 3), (308, 506, 3)], .5, 'gold', steps=1)
    disc(m, 265, 448, .52, 0, .56, 'steel', 6)
    disc(m, 265, 448, .24, .5, .68, 'gold', 6)
    bar(m, [(438, 350, 14), (426, 430, 11), (424, 480, 11), (432, 530, 10)], .5, 'navy', bevel=(.12, .14), steps=1)
    bar(m, [(400, 384, 9), (412, 440, 6), (424, 486, 6)], .34, 'steel', steps=1)
    bar(m, [(350, 400, 8), (346, 440, 7), (330, 490, 6)], .34, 'steel', steps=1)
    bar(m, [(400, 470, 6), (420, 500, 7)], .36, 'steel', steps=1)
    shard(m, [(394, 427), (386, 470), (382, 525), (376, 546), (340, 572), (318, 592), (283, 610), (304, 570), (320, 535), (342, 483)], [(394, 427), (362, 512), (286, 608)], .46, .34, 3)
    bar(m, [(397, 428, 2), (389, 480, 4), (384, 530, 4), (376, 550, 3)], .56, 'gold', steps=1)
    # clasp: where the crystal is held, and the fork above the hand
    bar(m, [(300, 620, 8), (362, 578, 11), (410, 548, 10), (436, 540, 8)], .5, 'steel', steps=1)
    plate(m, [(263, 623), (278, 600), (318, 600), (323, 607), (312, 619), (270, 637)], .74, 'gold', bevel=(.12, .16))
    plate(m, [(366, 566), (402, 541), (430, 521), (438, 500), (455, 527), (433, 534), (410, 546), (372, 574)], .7, 'gold', bevel=(.1, .14))
    bar(m, [(436, 534, 5), (412, 566, 6), (392, 602, 6), (374, 622, 6)], .6, 'gold', steps=1)
    plate(m, [(321, 628), (330, 615), (364, 612), (376, 604), (390, 622), (400, 651), (386, 664), (370, 638), (334, 641), (318, 681), (308, 682), (291, 658), (306, 655)], .72, 'gold', bevel=(.12, .16))
    plate(m, [(300, 618), (330, 600), (382, 600), (384, 650), (370, 668), (318, 668), (300, 650)], .52, 'steel')
    disc(m, 316, 622, .16, .5, .62, 'gold', 6)
    # piston: its barrel is fixed to the brace, see moving()
    return m


def limb():
    """What bends: two rails with dragon hide between them, a fork round the wheel."""
    m = Mesh()
    hide = [(404, 372), (426, 318), (456, 262), (520, 242), (572, 227), (640, 190), (694, 158), (702, 172), (660, 215), (620, 258), (560, 266), (520, 282), (490, 320), (466, 352), (432, 362)]
    plate(m, hide, .56, 'hide', low=.4, bevel=(.1, .08))
    plate(m, [(404, 372), (426, 318), (456, 262), (520, 242), (572, 227), (592, 262), (560, 266), (520, 282), (490, 320), (466, 352), (432, 362)], .42, 'steel')
    bar(m, [(442, 268, 6), (520, 238, 6), (574, 222, 6), (640, 186, 6), (700, 150, 7)], .7, 'steel', low=.4, steps=1)
    bar(m, [(402, 378, 6), (466, 358, 6), (522, 284, 6), (578, 268, 5)], .72, 'gold', low=.2, bevel=(.1, .14), steps=1)
    bar(m, [(570, 270, 7), (622, 262, 8), (668, 218, 8), (712, 172, 9)], .68, 'steel', low=.4, steps=1)
    bar(m, [(430, 290, 9), (470, 246, 9), (500, 186, 9), (560, 160, 9), (612, 134, 10), (704, 136, 12)], .74, 'navy', low=.4, bevel=(.1, .12), steps=1)
    bar(m, [(482, 250, 4), (512, 192, 4), (560, 172, 4), (608, 158, 3)], .8, 'gold', low=.4, steps=1)
    # scales: the drawn ones, each a low pyramid
    inside = lambda x, y: sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(hide, hide[1:] + hide[:1])) % 2
    d, e = np.array([.88, -.47]), np.array([.47, .88])
    for i in range(-2, 13):
        for j in range(-5, 6):
            c = np.array([420, 340]) + d * 26 * i + e * (23 * j + 11.5 * (i % 2))
            tips = [c + d * 19, c + e * 13, c - d * 12, c - e * 13]
            if inside(*c) and sum(inside(*t) for t in tips) >= 3:
                q = [pt(*t) for t in tips]
                top = pt(*(c + d * 6))
                for s in (1, -1):
                    for a, b in zip(q, q[1:] + q[:1]):
                        f = np.array([(*a, .56 * DEEP * s), (*b, .56 * DEEP * s), (*top, .68 * DEEP * s)])
                        v = np.cross(f[1] - f[0], f[2] - f[0])
                        m.quad([*f, f[2]], v / np.linalg.norm(v) * (1 if v[2] * s > 0 else -1), 'scale')
    disc(m, *AXLE, .72, .4, .8, 'steel')
    disc(m, *AXLE, .42, .78, .92, 'gold')
    disc(m, *AXLE, .2, .9, 1.02, 'silver', 6)
    return m


def wheel():
    m, (x, y) = Mesh(), AXLE
    ringed(m, x, y, 2.12, 2.72, .3, 'gold')
    ringed(m, x, y, .5, .98, .36, 'steel', 12)
    ringed(m, x, y, .55, .8, .42, 'gold', 12, bevel=.04)
    for a in (92, 212, 332):                            # three forked spokes; the ring is not the same all round, so one sees it turn
        p = lambda r, w: (x + r * UNIT * math.cos(math.radians(a + w)), y - r * UNIT * math.sin(math.radians(a + w)))
        plate(m, [p(.8, -14), p(1.55, -5), p(2.2, -13), p(2.2, -6), p(1.75, 0), p(2.2, 6), p(2.2, 13), p(1.55, 5), p(.8, 14)], .26, 'gold', bevel=(.06, .06))
        plate(m, [p(2.05, -5), p(2.95, -2.5), p(2.95, 2.5), p(2.05, 5)], .38, 'gold', bevel=(.06, .08))
    ringed(m, x, y, 1.72, 1.92, .12, 'g3', 7, 350, 422, bevel=.03)
    ringed(m, x, y, 1.72, 1.92, .12, 'g2', 7, 112, 184, bevel=.03)
    return m


def arm():
    """Hangs on the axle and holds the string."""
    m, (x, y), (u, v) = Mesh(), AXLE, PEG
    plate(m, [(x - 12, y + 6), (x + 14, y - 4), (x + 38, y + 88), (x + 22, y + 92)], .5, 'gold', low=.36, bevel=(.06, .08))
    plate(m, [(u - 13, v - 8), (u, v - 16), (u + 13, v - 8), (u + 13, v + 8), (u, v + 16), (u - 13, v + 8)], .5, 'gold', bevel=(.08, .1))
    disc(m, u, v, .16, .48, .6, 'silver', 6)
    return m


def handle():
    """The middle, which has no mirror image: grip, rest, sight, stabiliser."""
    m = Mesh()
    plate(m, [(316, 640), (374, 640), (368, 690), (364, 731), (368, 772), (374, 822), (316, 822), (312, 772), (314, 731), (312, 690)], .74, 'grip', bevel=(.3, .3))
    for y in range(690, 776, 14):
        plate(m, [(322, y), (356, y - 6), (356, y), (322, y + 6)], .79, 'steel', low=.5, bevel=(.04, .05))
    bar(m, [(374, 676, 3), (367, 731, 3), (374, 786, 3)], .5, 'gold', steps=2)
    # the arrow rests on a small fork beside the bow
    m.box((*pt(372, 684), -.3), (*pt(326, 677), 1.0), 'gold')
    # sight: a ring ahead of the string, three pins in it
    m.box((*pt(300, 588), .3), (*pt(288, 576), 1.9), 'steel')
    o, z = pt(294, 582), 2.1
    for a in range(12):
        t0, t1 = (a * 30, a * 30 + 30)
        p = [np.array([0, math.cos(math.radians(t)) * r, math.sin(math.radians(t)) * r]) + (o[0], o[1], z + .75) for t in (t0, t1) for r in (.62, .8)]
        w = np.array([.14, 0, 0])
        m.solid([p[0] - w, p[1] - w, p[3] - w, p[2] - w, p[0] + w, p[1] + w, p[3] + w, p[2] + w], 'gold')
    for h, mat in ((.22, 'g4'), (0, 'beam'), (-.22, 'ice')):
        m.box((o[0] - .06, o[1] + h - .05, z), (o[0] + .06, o[1] + h + .05, z + .8), mat)
    # stabiliser: a rod that points ahead, with weights at its end
    Q, at = ry(-90), (*pt(300, 836), 0)
    m.lathe([(0, 0), (.34, 0), (.34, .9), (.16, 1.1), (.16, 4.4), (.36, 4.6), (.36, 5.2), (.26, 5.3), (.26, 5.5), (.4, 5.6), (.4, 6.3), (.2, 6.6), (0, 6.6)], 'steel', 8, at, Q)
    m.lathe([(.18, 2.2), (.26, 2.2), (.26, 2.6), (.18, 2.6)], 'gold', 8, at, Q)
    m.lathe([(.36, 4.75), (.42, 4.8), (.42, 5.05), (.36, 5.1)], 'gold', 8, at, Q)
    return m


def rod(profile, mat, n=6):
    """Something between two ends: drawn along z from 0 to 1, stretched later."""
    m = Mesh()
    m.lathe(profile, mat, n)
    return m


def barrel():
    m = rod([(0, 0), (.3, 0), (.3, .9), (0, .9)], 'hide', 8)
    m.lathe([(.3, .1), (.36, .1), (.36, .2), (.3, .2)], 'gold', 8)
    m.lathe([(.3, .8), (.38, .8), (.38, 1), (0, 1)], 'gold', 8)
    return m


def arrow():
    """From the nock, along -x."""
    m, Q = Mesh(), ry(-90)
    m.lathe([(0, .3), (.12, .3), (.12, ARROW - 1.6), (0, ARROW - 1.6)], 'steel', 6, Q=Q)
    m.lathe([(0, -.1), (.2, 0), (.2, .5), (.12, .6)], 'g4', 6, Q=Q)
    m.lathe([(.12, ARROW - 3), (.3, ARROW - 2.8), (.3, ARROW - 2.2), (.12, ARROW - 2)], 'gold', 6, Q=Q)
    m.lathe([(0, ARROW - 2), (.55, ARROW - 1.7), (0, ARROW + .8)], ['g3', 'ice', 'g2', 'g4'], 4, Q=Q)
    for k in range(3):
        R = rx(120 * k)
        m.solid([R @ np.array(p) for p in ((-.8, .1, -.04), (-3.4, .1, -.04), (-2.9, .8, -.04), (-.9, .8, -.04), (-.8, .1, .04), (-3.4, .1, .04), (-2.9, .8, .04), (-.9, .8, .04))], 'g2')
    return m


# ---- lightning: flat pictures that change

FRAMES, WIDE, TALL = 10, 96, 32
ARCS = [((196, 446), (238, 330), 26, 0), ((234, 336), (330, 206), 30, 1), ((326, 212), (432, 134), 30, 2), ((440, 176), (560, 96), 34, 3), ((548, 104), (690, 30), 30, 4), ((456, 420), (522, 340), 24, 5), ((516, 346), (634, 262), 26, 6)]


def lightning():
    from build_thunder_guns import bolt
    rows = []
    for f in range(FRAMES):
        s = bolt(WIDE, TALL, 100 + f * 7) if f not in (4, 5, 9) else np.zeros((TALL, WIDE))      # now and then there is none
        k = np.clip((s - .35) / .5, 0, 1)[..., None]
        art = np.array([140, 60, 255]) * (1 - k) + np.array([240, 214, 255]) * k
        rows.append(np.dstack([art, np.where(s > .3, 255, 0)]))
    return np.vstack(rows).astype('uint8')


def sheet(a, b, wide, slot, across=None):
    """A picture from a to b, seen from both sides. slot: where along the picture it
    starts. across: which way it is wide, else up in the plane of the bow."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    side = np.array([-d[1], d[0], 0]) / np.hypot(d[0], d[1]) if across is None else across
    p = [a + side * wide / 2, b + side * wide / 2, b - side * wide / 2, a - side * wide / 2]
    u0 = (slot * .37) % .5
    uv = np.array([(u0, 0), (u0 + .5, 0), (u0 + .5, 1), (u0, 1)])
    n = np.cross(p[1] - p[0], p[3] - p[0])
    n /= np.linalg.norm(n)
    return [(np.array(p), n, 'arc', uv, 'arc'), (np.array(p), -n, 'arc', uv, 'arc')]


# ---- putting it together

def about(px, degrees):
    """Turns about a point of the sheet, as (matrix, move)."""
    R, c = rz(degrees), np.array([*pt(*px), 0])
    return R, c - R @ c


def then(a, b):
    """First a, then b."""
    return b[0] @ a[0], b[0] @ a[1] + b[1]


def between(a, b):
    """Lays what is drawn from 0 to 1 along z between two points."""
    a, b = np.array(a, float), np.array(b, float)
    w = b - a
    long = np.linalg.norm(w)
    w = w / long
    u = np.cross([0, 0, 1.] if abs(w[2]) < .9 else [1., 0, 0], w)
    u /= np.linalg.norm(u)
    return np.stack([u, np.cross(w, u), w * long], 1), a


def apply(m, faces):
    R, o = m
    inverse = np.linalg.inv(R).T
    out = []
    for p, n, mat, uv, level in faces:
        v = inverse @ n
        out.append((p @ R.T + o, v / np.linalg.norm(v), mat, uv, level))
    return out


FLIP = np.diag([1., -1, 1])


def draw_of(tick):
    """How far the string is back, 0 to 1."""
    t = np.clip((tick - 2) / (TICKS[-1] - 2), 0, 1)
    return t * (1.6 - .6 * t)


def assembled(parts, tick):
    """All faces of the bow at a tick, in units."""
    p = draw_of(tick)
    out = {'riser': list(parts['riser']), 'handle': list(parts['handle'])}
    nock = np.array([*pt(STRING + (DRAWN - STRING) * p, NOCK_Y), 0])
    bend = about(PIVOT, -BEND * p)
    move = lambda m, q: m[0] @ np.array([*pt(*q), 0]) + m[1]
    out['limb'] = apply(bend, parts['limb'])
    out['wheel'] = apply(then(about(AXLE, -ROLL * p), bend), parts['wheel'])
    axle = move(bend, AXLE)
    pegs = []
    for up in (1, -1):                                  # the arrow is above the middle, so the two arms differ a little
        to = nock * (1, up, 1) - axle
        rest = np.array([*pt(*PEG), 0]) - np.array([*pt(*AXLE), 0])
        k = min(1, p * 2.5)
        aim = rest / np.linalg.norm(rest) * (1 - k) + to / np.linalg.norm(to) * k
        a = math.degrees(math.atan2(aim[1], aim[0]) - math.atan2(rest[1], rest[0]))
        turned = then(about(AXLE, a), (np.eye(3), axle - np.array([*pt(*AXLE), 0])))
        half = apply(turned, parts['arm'])
        peg = move(turned, PEG)
        if up > 0:
            out['arm_up'] = half
        else:
            out['arm_low'], peg = apply((FLIP, 0), half), peg * (1, -1, 1)
        pegs.append(peg)
    a, b = np.array([*pt(446, 520), 0]), move(bend, (585, 268))
    out['barrel'] = apply(between(a, a + (b - a) * .55), parts['barrel'])
    out['piston'] = apply(between(a + (b - a) * .4, b), parts['piston'])
    for n in ('riser', 'limb', 'wheel', 'barrel', 'piston'):
        out[n + '_low'] = apply((FLIP, 0), out[n])
    for n, peg in zip(('string_up', 'string_low'), pegs):
        out[n] = apply(between(peg, nock), parts['string'])
    out['nock'] = apply((np.eye(3), nock), parts['nock'])
    for s, n in ((1, 'cable_a'), (-1, 'cable_b')):      # from each wheel to the axle of the other, one on each side
        rim = axle + (-.55, .3 * s, 0)
        ends = (rim * (1, s, 1), axle * (1, -s, 1) + (-.35, 0, 0))
        out[n] = apply(between(ends[0] + (0, 0, .62 * s * DEEP), ends[1] + (0, 0, .62 * s * DEEP)), parts['cable'])
    if tick:
        out['arrow'] = apply((np.eye(3), nock), parts['arrow'])
    arcs = []
    for i, (a, b, w, slot) in enumerate(ARCS):
        m = bend if i in (3, 4, 6) else (np.eye(3), np.zeros(3))
        for up in (1, -1):
            f = np.array([1, up, 1])
            arcs += sheet(move(m, a) * f, move(m, b) * f, w / UNIT * 1.7, slot + 3 * (up < 0))
    if p >= 1:                                          # full: rings of lightning round the arrow, long arcs down the string
        for x, wide, high, count in ((-2.6, 3.1, 1.5, 9), (-6.4, 2.1, 1.2, 7), (-9.6, 1.2, .9, 5)):
            spot = lambda k: np.array([x, nock[1] + wide * math.cos(k * 2 * math.pi / count), wide * math.sin(k * 2 * math.pi / count)])
            for k in range(count):
                arcs += sheet(spot(k), spot(k + 1.15), high, k, across=np.array([0, math.cos((k + .5) * 2 * math.pi / count), math.sin((k + .5) * 2 * math.pi / count)]))
        for i, peg in enumerate(pegs):
            arcs += sheet(nock, nock + (peg - nock) * .5, 1.5, i) + sheet(nock + (peg - nock) * .45, peg, 1.3, i + 3)
        for up in (1, -1):
            hub = axle * (1, up, 1)
            for k in range(4):
                a, b = (hub + 3.1 * np.array([math.cos(w), math.sin(w), 0]) for w in (k * 1.57 + .4, k * 1.57 + 1.6))
                arcs += sheet(a, b, 1.5, k)
    if p > .3:                                          # it gathers along the arrow
        for i in range(int(6 * p)):
            a = nock - (3 + 3.2 * i, 0, 0)
            arcs += sheet(a + (0, 0, .25 * (-1) ** i), a - (3.6, 0, .25 * (-1) ** i), 1.1 + 1.1 * p, i)
    out['arcs'] = arcs
    return {n: [(q * SIZE, *more) for q, *more in faces] for n, faces in out.items()}


# ---- the arms, in player space: x is the player's left, y down, z behind; 16 to a block

ARM_R, ARM_L = np.array([-5., 2, 0]), np.array([5., 2, 0])
STANCE = -72                            # degrees the body turns: the bow's shoulder goes ahead
HOLD = np.array([4.9, .4, -13.])        # the middle of the grip at full draw; the nock is then beside the cheek
PALM = np.array([-1., 9.6, -.4])        # where the arm holds it
LARGE = 1.29                            # of the bow in somebody's hand: two blocks long, as the flat one was (Project Maintainer, 2026-12-27)


def reach(shoulder, to):
    """Pitch and yaw that point a hanging arm at a place."""
    v = np.array(to, float) - shoulder
    v /= np.linalg.norm(v)
    return np.array([-math.acos(np.clip(v[1], -1, 1)), math.atan2(-v[0], -v[2]), 0])


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def pose(tick):
    """The limbs at a tick: name to (place, angles)."""
    k = ease(tick / RAISE)
    a = math.radians(STANCE) * k
    trunk = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    right, left = trunk @ ARM_R + (0, 0, -.6 * k), trunk @ ARM_L + (0, 0, 1.6 * k)
    off = np.array([PALM[0], 0, 0])                     # the bow is not in the middle of the arm
    r = reach(right, HOLD - off)
    r = np.array([r[0] * k - .1 * (1 - k), r[1] * k, 0])
    p = draw_of(tick)
    nock = HOLD + np.array([0, -(MID - NOCK_Y) / UNIT, (STRING + (DRAWN - STRING) * p - GRIP) / UNIT]) * SIZE * 16 * LARGE
    l = reach(left, nock + (.6, .4, 0))
    l = np.array([l[0] * k, l[1] * k, 0])
    out = {'torso': (np.zeros(3), np.array([0, a, 0])), 'rightArm': (right, r), 'leftArm': (left, l)}
    for n, x, swing in (('leftLeg', 1.9, .16), ('rightLeg', -1.9, -.16)):
        out[n] = (np.array([x * math.cos(a * .6), 12, -x * math.sin(a * .6) * 1.5]), np.array([swing * k, a * .6, 0]))
    return out


def upright(lean, cant, yaw=0.):
    """The bow in player space, x to the archer. lean: its top ahead, cant: its top to the right, yaw: it points to the left."""
    base = np.stack([(0, 0, 1.), (0, -1., 0), (1., 0, 0)], 1)
    return _turn(ry, -yaw) @ _turn(rz, cant) @ _turn(rx, lean) @ base


def _turn(f, degrees):
    return f(degrees)


def slerp(a, b, k):
    r = a.T @ b
    w = math.acos(np.clip((np.trace(r) - 1) / 2, -1, 1))
    if w < 1e-6:
        return a
    n = np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]]) / (2 * math.sin(w))
    c = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
    return a @ (np.eye(3) + math.sin(w * k) * c + (1 - math.cos(w * k)) * c @ c)


def euler(m):
    """ItemTransform's angles: Rx Ry Rz."""
    y = math.asin(np.clip(m[0][2], -1, 1))
    found = [round(math.degrees(v), 3) + 0. for v in (math.atan2(-m[1][2], m[2][2]), y, math.atan2(-m[0][1], m[0][0]))]
    assert np.allclose(rx(found[0]) @ ry(found[1]) @ rz(found[2]), m, atol=2e-3)
    return found


def third(tick):
    """Where the bow sits in the hand, so that it stays upright while the arm swings up."""
    k = ease(tick / RAISE)
    at, (x, y, z) = pose(tick)['rightArm']
    arm_ = turn(x, y, z)
    want = slerp(upright(36, 8), upright(0, 5), k)       # hanging down it leans, or its lower wheel would be in the ground
    R = (arm_ @ HAND).T @ want
    move = HAND.T @ (PALM + np.array([-1.2, 1.2, 0]) * (1 - k)) - HELD
    return R, move, LARGE


# In first person, camera space: x right, y up, z behind, in blocks.
REST = {'at': (.8, -.5, -1.3), 'yaw': 38, 'cant': 8, 'lean': 8, 'size': .87}
AIM = {'at': (.5, -.24, -1.25), 'yaw': 30, 'cant': 12, 'lean': -4, 'size': .87}


def first(tick):
    """Undoes what the game does to a bow while it is drawn (ItemInHandRenderer
    #renderArmWithItem, 1.20.1), then puts it where we want it."""
    k = ease(tick / RAISE)
    mix = lambda n: np.array(REST[n], float) * (1 - k) + np.array(AIM[n], float) * k
    base = np.stack([(0, 0, 1.), (0, 1., 0), (-1., 0, 0)], 1)
    want = ry(float(mix('yaw'))) @ rz(-float(mix('cant'))) @ rx(-float(mix('lean'))) @ base
    R, o, stretch = vanilla(tick)
    inside = np.linalg.inv(R @ np.diag([1, 1, stretch]))
    u, _, v = np.linalg.svd(inside @ want)              # the nearest turn: the game stretches it a little
    return u @ v, inside @ (mix('at') - o) * 16, float(mix('size'))


def vanilla(tick):
    hand = np.array([.56, -.52, -.72])
    if not tick:
        return np.eye(3), hand, 1.
    f = tick / 20
    f = min(1, (f * f + f * 2) / 3)
    R = rx(-13.935) @ ry(35.3) @ rz(-9.785)
    return R @ ry(-45), hand + (-.2785682, .18344387, .15731531) + R @ np.array([0, 0, .04 * f]), 1.
    # the stretch along z by up to a fifth comes before the last turn; left out: it only makes the bow a little deeper


def transform(R, move, size, left=False):
    """The game mirrors the left hand's: what belongs to the model is mirrored back first."""
    if left:
        R = np.diag([-1., 1, 1]) @ R @ np.diag([-1., 1, 1]) @ ry(180)
    return {'rotation': euler(R), 'translation': [round(float(v), 3) for v in move], 'scale': [round(size, 4)] * 3}


def display(tick):
    return {'thirdperson_righthand': transform(*third(tick)), 'thirdperson_lefthand': transform(*third(tick), True),
            'firstperson_righthand': transform(*first(tick)), 'firstperson_lefthand': transform(*first(tick), True),
            'ground': {'rotation': [0, 0, -45], 'translation': [0, 3, 0], 'scale': [.45] * 3},
            'head': {'rotation': [0, 180, -45], 'translation': [0, 13, 7], 'scale': [.6] * 3},
            'fixed': {'rotation': [0, 180, -45], 'translation': [-2, -1.5, 0], 'scale': [.85] * 3},
            'gui': {'rotation': [0, 0, -45], 'translation': [-2.2, -1.6, 0], 'scale': [.72] * 3}}


# ---- files

# Ice and Fire's own transforms, kept for the plain dragonbone bow.
IAF_DISPLAY = {
    'thirdperson_righthand': {'rotation': [-80, 260, -40], 'translation': [-1, -2, 2.5], 'scale': [1.2, 0.9, 1.2]},
    'thirdperson_lefthand': {'rotation': [-80, -280, 40], 'translation': [-1, -2, 2.5], 'scale': [1.2, 0.9, 1.2]},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.88, 0.68, 0.88]},
    'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.88, 0.68, 0.88]},
}


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def override():
    """Ice and Fire's own model, with ours after its overrides: the last match wins."""
    plain = [{'pulling': 1}, {'pulling': 1, 'pull': 0.65}, {'pulling': 1, 'pull': 0.9}]
    ours = [{}] + [{'pulling': 1, **({'pull': round(t / 20 - .02, 3)} if t > 1 else {})} for t in TICKS[1:]]
    dump(ASSETS / 'iceandfire/models/item/dragonbone_bow.json', {
        'parent': 'item/generated', 'textures': {'layer0': 'iceandfire:item/dragonbone_bow'}, 'display': IAF_DISPLAY,
        'overrides': [{'predicate': p, 'model': f'iceandfire:item/dragonbone_bow_pulling_{i}'} for i, p in enumerate(plain)]
        + [{'predicate': {'custom_model_data': CMD, **p}, 'model': f'egsf:item/{NAME}/{i}'} for i, p in enumerate(ours)]})


def animation():
    """The arms, a key for every tick; from the last one on they hold still."""
    moves = []
    for tick in range(TICKS[-1] + 1):
        for limb_, (place, a) in pose(tick).items():
            moves.append({'tick': tick, 'easing': 'LINEAR', 'turn': 0, limb_: {**dict(zip('xyz', (round(float(v), 3) for v in place))), **dict(zip(('pitch', 'yaw', 'roll'), (round(float(v), 4) for v in a)))}})
    dump(ASSETS / 'egsf/player_animation/thunder_bow_aim.json', {
        'name': 'thunder_bow_aim', 'author': 'Expedition Guild', 'description': 'Drawing 紫電神諭 · 雷弦. Made by scripts/art/build_thunder_bow.py, played by kubejs/client_scripts/eg_thunder_bow_aim.js.',
        'emote': {'isLoop': 'true', 'returnTick': TICKS[-1], 'beginTick': 0, 'endTick': TICKS[-1], 'stopTick': TICKS[-1] + 4, 'degrees': False, 'moves': moves}})


def built():
    parts = {'riser': riser(), 'limb': limb(), 'wheel': wheel(), 'arm': arm(), 'handle': handle(), 'barrel': barrel(), 'piston': rod([(0, 0), (.17, 0), (.17, 1), (0, 1)], 'silver'),
             'string': rod([(0, 0), (.13, 0), (.13, 1), (0, 1)], 'beam'), 'cable': rod([(0, 0), (.07, 0), (.07, 1), (0, 1)], 'g2', 4), 'arrow': arrow()}
    m = Mesh()
    m.lathe([(0, -.42), (.3, 0), (0, .42)], ['beam', 'g4', 'beam', 'g3'], 4, Q=rx(90))
    parts['nock'] = m
    for part in parts.values():                         # what a bevel has shrunk to nothing
        part.faces = [f for f in part.faces if max(np.linalg.norm(np.cross(f[0][1] - f[0][0], f[0][2] - f[0][0])), np.linalg.norm(np.cross(f[0][2] - f[0][0], f[0][3] - f[0][0]))) > 1e-5]
    looks = []
    for colours, lit in ((COLOURS, LIT), (FULL, (*LIT, 'scale'))):
        picture, shown = painted(parts, [(n,) for n in parts], colours, lit, density=36, scale=FINE, spill=((40, 14, 80), (0, 0, 0)), width=512, gloss=.85)
        looks.append((picture, {n: [(q / FINE, *more) for q, *more in faces] for n, faces in shown.items()}))
    return looks


def main():
    looks = built()
    home, file = ASSETS / 'egsf/models/item' / NAME, ASSETS / 'egsf/textures/item'
    for old in [*home.glob('*'), *(ASSETS / 'egsf/models/item').glob(f'{NAME}*.json')]:
        old.unlink()
    for old in file.glob(f'{NAME}*'):
        old.unlink()
    night = {'body': .34, 'near': .6, 'glow': 1, 'arc': 1}
    for i, tick in enumerate(TICKS):
        full = tick == TICKS[-1]
        skin = NAME + ('_full' if full else '')
        picture, parts = looks[full]
        shown = assembled(parts, tick)
        write_obj(home, str(i), picture, shown, shown, 'build_thunder_bow.py', night)
        head, tail = (home / f'{i}.mtl').read_text().replace(f'map_Kd {i}.png', f'map_Kd egsf:item/{skin}').split('newmtl arc')
        (home / f'{skin}.mtl').write_text(head + 'newmtl arc' + tail.replace(f'item/{skin}', f'item/{NAME}_arc'))
        (home / f'{i}.mtl').unlink()
        (home / f'{i}.png').unlink()
        (home / f'{i}.obj').write_text((home / f'{i}.obj').read_text().replace(f'mtllib {i}.mtl', f'mtllib {skin}.mtl'))
        dump(home / f'{i}.json', {'loader': 'forge:obj', 'model': f'egsf:models/item/{NAME}/{i}.obj', 'flip_v': True, 'automatic_culling': False, 'gui_light': 'front',
                                  'render_type': 'minecraft:cutout', 'transform': {'translation': [.5, .5, .5]}, 'textures': {'particle': f'egsf:item/{NAME}'}, 'display': display(tick)})
        Image.fromarray(picture).save(file / f'{skin}.png', optimize=True)
    Image.fromarray(lightning()).save(file / f'{NAME}_arc.png', optimize=True)
    (file / f'{NAME}_arc.png.mcmeta').write_text(json.dumps({'animation': {'frametime': 2, 'width': WIDE, 'height': TALL}}) + '\n')
    override()
    animation()
    print('faces', sum(map(len, assembled(looks[1][1], 20).values())), 'bytes', sum(f.stat().st_size for f in home.glob('*')))
    if len(sys.argv) > 1:
        import preview_bow
        preview_bow.sheet(Path(sys.argv[1]), sys.modules[__name__], looks)


if __name__ == '__main__':
    main()
