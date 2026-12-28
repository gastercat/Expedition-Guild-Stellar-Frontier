"""日冕聖裁 · 焚天, the Arcanist's staff of the fire line in Ch5, in its new shape
after a picture by Rei (.claude/art-briefs/arcanist_staff/ch5_corona.webp,
2026-12-28). Needs numpy and Pillow. The old one is build_corona_staff.py's.

    python3 scripts/art/build_corona_new_staff.py <folder> [--ship]

LINES has its colours and what stands beside the neck, also for the staffs of the
ice and the lightning line, after pictures by rena (rena_staffs/ch5_ice.webp with the
sides of ch5_ice_options.webp A, ch5_thunder.webp). All three are of the bones of the same dragon.

One unit is ten pixels of the picture and y = 0 is the lower end.

- staff:     dragon bone, gold, two horns of bone, the lit ring under the head
- crystal:   the ball, which floats
- ring_a:    the scaled ring round it, open at its tail, about its own middle
- crescents: two slivers of light that go round further out, about their own middle
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import BLUE, COLOURS, LILAC, blade_file, cracks, finish, gleam, icon, jewel, limb, opened, orb, pane, prism, sheet, ship
from build_broken_staff import blade as leaf, turn, wedge
from build_daystar_staff import paints
from build_law_staffs import collar, twice
from build_winter_staff import spar, thorn
from obj_model import Mesh, rx, ry, rz

HAND, HEAD = 17, 85.6
ROOT, CIRCLE = 85, 99.5
SHAPE = (0, 0, 0, 0), (5, 4, 1.6, .9), (8, 6.6, 1.9, 1.1), (9.5, 5.9, 1.9, 1.1), (45, 3.7, 1.2, .85), (60, 0, 0, 0)
PAINT = {**COLOURS, 'gold': (214, 154, 58), 'horn': (238, 192, 108), 'ivory': (236, 220, 198), 'leather': (30, 32, 62), 'gild': (255, 214, 120), 'core': (255, 244, 206)}


SPLITS = [[(s * .8, y), (s * 2.6, y + 2.4), (s * 1.6, y + 5), (s * 4.6, y + 7.4)] for s in (1, -1) for y in range(8, 48, 8)]
SPARKS = [[(0, y), (s * 1.7, y + 2.6), (s * 1.2, y + 4.4), (s * 3.6, y + 7.6)] for s, first in ((1, 8), (-1, 13)) for y in range(first, 50, 10)]


def bone_horns():
    """Like the end of a wing: an arm that bends outwards, and three claws."""
    m = Mesh()
    for root, tip, bend, wide, thick in (((1.3, 62.6), (4.3, 71.2), .13, 2.9, 1), ((3.6, 68.6), (3.5, 74.4), -.2, 1.7, .7), ((3.2, 69.2), (7.2, 70.2), .26, 1.9, .7),
                                         ((2.8, 67.4), (5.7, 66.6), .26, 1.3, .55), ((3.3, 71.6), (5.4, 73), .2, 1.1, .45)):
        leaf(m, root, tip, bend, wide, 0, ((1, 'ivory'),), thick, 7)
    return m


def ice_wings():
    """The end of a wing: an arm of bone, two fingers, skin of ice between them, and ice that grows on the shoulder."""
    m = Mesh()
    arm = [(1.5, 66.4), (3.2, 70), (6.4, 72.8), (11, 72.6), (15.4, 69.4), (18.6, 64.4)]
    one, two = [(6.6, 72), (10.2, 69.4), (12.2, 65.6), (12.8, 61.6)], [(4.8, 71), (6.5, 68.4), (7, 65.4), (6.6, 62.4)]
    limb(m, arm, [2.2, 2.6, 2.6, 2.1, 1.4, .05], 1, ((1, 'ivory'),), n=18)
    for path in (one, two):
        limb(m, path, [1.4, 1, .8, .05], .6, ((1, 'ivory'),), n=9)
    skins = [((11, 72.2), (15.2, 69), (14.6, 66.6), (10.4, 69.2)), ((15.2, 69), (18.4, 64.6), (15, 65.2), (14.6, 66.6)), ((10.4, 69.2), (14.6, 66.6), (15, 65.2), (12.4, 65.4)), ((12.4, 65.4), (15, 65.2), (13.6, 64), (12.8, 62)),
             ((7.4, 72), (10.2, 69.4), (9.4, 67), (6.4, 68.6)), ((10.2, 69.4), (12.2, 65.6), (12.7, 62), (9.4, 67)), ((6.4, 68.6), (9.4, 67), (9.8, 64.6), (7, 65.4)), ((9.4, 67), (12.7, 62), (11.4, 63.8), (9.8, 64.6)), ((7, 65.4), (9.8, 64.6), (8, 63.9), (6.6, 62.6)),
             ((3.4, 70), (6.4, 68.6), (4.4, 66), (2, 66.8)), ((6.4, 68.6), (6.9, 65.4), (6.6, 62.6), (4.4, 66)), ((2, 66.8), (4.4, 66), (3.6, 65), (1.7, 64.4))]
    for k, points in enumerate(skins):
        m.quad([(*p, 0) for p in points], (0, 0, 1), ('g_mid', 'g_deep', 'g_light')[k % 3])
    for root, tip, w in (((6, 72.4), (8.4, 78), .95), ((5.2, 72), (5.4, 76), .7), ((7.2, 72.8), (11.2, 76), .75), ((8.4, 72.8), (10, 74.8), .5)):
        spar(m, root, tip, w, .8, .4, ('g_deep', 'g_mid', 'g_light', 'g_mid'))
        thorn(m, root, tuple(np.add(root, np.subtract(tip, root) * .7)), w * .22, .2, 'core')
    return m


def forks():
    """An arch of bone, and a bolt out of it with two prongs, violet at their ends."""
    m = Mesh()
    limb(m, [(1.3, 64.6), (2.4, 69), (5.4, 71.4), (8.8, 70.6), (12.4, 67.9)], [1.8, 2, 2, 2.1, 2.4], .9, ((1, 'ivory'),), n=12)
    for part in ([(10.3, 70), (15.6, 69.6), (14.6, 66.3), (11.6, 66.6)], [(9.4, 70), (11.8, 69.2), (13.6, 73), (10.6, 73.2)], [(7, 74.5), (14.6, 74.4), (13.4, 72.3), (10.2, 72.3)], [(11.6, 76.7), (17.8, 76.4), (17, 73.6), (13, 73.4)]):
        prism(m, part, .7, 'ivory')
    for tip in ([(15.2, 70.2), (26.4, 68.6), (14.6, 66.5)], [(16.6, 77), (26.6, 75.3), (16.4, 73.4)]):
        prism(m, tip, .62, 'ivory')
        prism(m, tip, .82, 'gem', .4)
    return m


LINES = {
    'corona_ice': {'sides': ice_wings, 'glass': {'g_deep': (22, 150, 206), 'g_mid': (70, 198, 236), 'g_light': (170, 236, 255)}, 'gem': (54, 188, 236), 'crescents': False,
                   'paints': {'core': (232, 252, 255), 'gild': (236, 222, 160)}, 'white': (232, 250, 255),
                   'light': {BLUE: ((250, 255, 255), (110, 226, 255)), LILAC: ((246, 252, 255), (160, 220, 255))},
                   'paint': dict(body=(96, 214, 244), left=(48, 160, 216), right=(48, 160, 216), pale_=(240, 253, 255), extra=cracks(SPLITS, .12, (222, 250, 255)))},
    'corona_thunder': {'sides': forks, 'glass': {'g_deep': (70, 24, 200), 'g_mid': (112, 52, 246), 'g_light': (176, 130, 255)}, 'gem': (124, 48, 232), 'glow': (120, 204, 255),
                       'paints': {'core': (196, 230, 255)}, 'white': (214, 190, 255),
                       'light': {BLUE: ((250, 253, 255), (90, 170, 255)), LILAC: ((250, 244, 255), (170, 110, 255))},
                       'paint': dict(body=(120, 60, 246), left=(92, 36, 214), right=(92, 36, 214), pale_=(220, 232, 255), extra=cracks(SPARKS, .13, (202, 166, 255)))},
    'corona_fire': {'sides': bone_horns, 'glass': {'g_deep': (206, 44, 8), 'g_mid': (244, 98, 20), 'g_light': (255, 170, 60)}, 'gem': (214, 54, 22),
                    'light': {BLUE: ((255, 250, 226), (255, 176, 52)), LILAC: ((255, 244, 206), (255, 132, 30))},
                    'paint': dict(body=(255, 146, 26), left=(226, 74, 22), right=(212, 56, 24), pale_=(255, 236, 178))},
}


def embers(x, y, w):
    """Bone along the middle of the blade, and darker veins beside it."""
    from numpy import abs as a, clip, exp, sin as s
    vein = exp(-((s(x * 1.7 + 2.4 * s(y * .37)) + s(y * .52 + 1.9 * s(x * 1.1))) / .34) ** 2) * .42
    bone = clip((1.05 * clip((52 - y) / 40, .0, 1) - a(x)) / .18, 0, 1) * (y > 4)
    tint = np.where(bone[..., None] > .5, np.array([240, 224, 196.]) * (1 - .22 * a(x)[..., None]), np.array([150, 26, 10.]))
    return tint, np.maximum(vein * (1 - bone), bone * .92)


def staff(line):
    m = Mesh()
    # the lower end: a cut stone in a cup of gold leaves
    turn(m, [(0, 0), (1.9, 5.2), (1.4, 7), (0, 7)], ['g_mid', 'g_deep', 'g_light', 'g_mid', 'g_deep', 'g_light'], 6)
    turn(m, [(0, 1.6), (.32, 5), (0, 6.3)], 'core', 4)
    turn(m, [(1.8, 5.6), (2.45, 6.6), (1.75, 8.4), (0, 8.4)], 'gold')
    for k in range(4):
        Q = ry(45 + 90 * k)
        keelish(m, Q)
    collar(m, 8.2, 9.6, 1.9, 1.5)
    turn(m, [(1.55, 9.4), (1.9, 10), (1.6, 10.7), (0, 10.7)], 'gold')
    # the grip: leather, a gold band wound round each end
    turn(m, [(0, 10.5), (1.45, 10.5), (1.45, 23.4), (0, 23.4)], 'leather')
    for start, y0, high, n, mat, r, h in ((0, 11.2, 11, 34, 'leather', 1.62, 1.6), (.4, 10.9, 2.6, 7, 'gold', 1.72, .5), (2.6, 20.4, 2.6, 7, 'gold', 1.72, .5)):
        for k in range(n):
            at = [(sin(a) * q, y0 + high * j / n + dy, cos(a) * q) for q in (1.36, r) for j, dy in ((k, 0), (k + 1, 0), (k + 1, h), (k, h)) for a in (start + 2 * pi * j / 8,)]
            if max(p[1] for p in at) < 23.3:
                m.solid(at, mat)
    collar(m, 23, 24.4, 1.95, 1.5)
    turn(m, [(1.5, 24.3), (1.7, 25.4), (2, 26.3), (1.75, 27), (0, 27)], 'gold')
    # dragon bone: it narrows, and is twisted
    turn(m, [(0, 26.8), (1.4, 26.8), (1.3, 45), (1.22, 63.6), (0, 63.6)], 'ivory')
    for s in range(3):
        for k in range(26):
            at = [(sin(a) * q, 27 + 35.6 * j / 26 + dy, cos(a) * q) for q in (1.1, 1.52 - .006 * k) for j, dy in ((k, 0), (k + 1, 0), (k + 1, .85), (k, .85)) for a in (s * 2.094 + 2 * pi * j / 14,)]
            m.solid(at, 'ivory')
    # the neck: gold with a stone, and the horns
    turn(m, [(0, 61.4), (1.5, 63), (1.95, 65.6), (1.7, 69.4), (1.25, 70.4), (0, 70.4)], 'gold')
    jewel(m, 0, 66.8, 3.9, 1.6, 1.85, .75, 'gold', 'gem')
    collar(m, 70.2, 71.8, 1.75, 1.2)
    twice(m, line['sides']())
    # what holds the head: a spindle of light through a lit ring
    turn(m, [(0, 71.6), (.95, 71.6), (.4, 74), (.3, 75), (.45, 76.4), (.95, 78.2), (0, 78.4)], 'gild')
    k = Mesh()
    wedge(k, (0, 0), 0, 360, 4.4, 5, .16, 'gild', 28)
    wedge(k, (0, 0), 0, 360, 2.4, 2.65, .1, 'gild', 20)
    for a in range(0, 360, 90):
        k.box((.3, -.1, -.08), (4.5, .1, .08), 'gild', rz(a + 45))
    m.faces += k.turned(rx(-90), (0, 75.1, 0)).faces
    return m


def keelish(m, Q):
    """One gold leaf of the cup."""
    k = Mesh()
    rows = [((-1.25, 7.9), (0, 8.5), (1.25, 7.9), 1.7), ((-1.15, 5.9), (0, 5.8), (1.15, 5.9), 2.15), ((0, 3.6), (0, 3.6), (0, 3.6), 1.55)]
    for (a, b, c, z), (d, e, f, y) in zip(rows, rows[1:]):
        for p in ((a, b, e, d), (b, c, f, e)):
            z4 = [z + (.35 if p[0] == b else 0), z + (.35 if p[1] == b else 0), y + (.35 if p[2] == e and d != e else 0), y + (.35 if p[3] == e and d != e else 0)]
            q = np.array([(*xy, h) for xy, h in zip(p, z4)], float)
            n = np.cross(q[1] - q[0], q[2] - q[0])
            k.quad(q, n / max(np.linalg.norm(n), 1e-9) * (1 if n[2] > 0 else -1), 'gold')
    m.faces += k.turned(Q).faces


def scaled_ring(r=10.2, n=30):
    """A dragon's tail that bites nothing: broad on one side, and open where it ends."""
    m = Mesh()
    a0, a1 = radians(64), radians(64 + 338)
    size = lambda u: (.35 + 1.25 * sin(pi * min(1, u * 1.15 + .04)) ** .7 * (1 - .35 * u)) * (1 if u < .93 else (1 - u) / .07 * .9 + .1)
    rows = []
    for k in range(n + 1):
        u = k / n
        a, w = a0 + (a1 - a0) * u, size(u)
        d = np.array([cos(a), sin(a), 0])
        rows.append([d * (r - .7 * w), d * (r + .1 * w) + (0, 0, 1.15 * w), d * (r + .95 * w), d * (r + .1 * w) - (0, 0, 1.15 * w)])
    for p, q in zip(rows, rows[1:]):
        m.solid(p + q, 'horn')
    for k in range(1, n - 2):                                                # scales on the outer two faces, one row over the other
        u = (k + .5) / n
        a, w, da = a0 + (a1 - a0) * u, size(u), (a1 - a0) / n
        for s in (1, -1):
            for lift, wide, back in ((.32, .62, 0), (.74, .5, .5)):
                at = lambda b, t, up: np.array([cos(b), sin(b), 0]) * (r + (.1 + .85 * t) * w + up) + np.array([0, 0, s * (1.15 * w * (1 - t) + up)])
                b = a + da * back
                m.solid([at(b - da * .62, lift, .02), at(b, lift + wide * .36, .02), at(b + da * .62, lift, .02), at(b, lift - wide * .36, .02),
                         at(b - da * .45, lift, .2), at(b, lift + wide * .22, .2), at(b + da * .3, lift, .24), at(b, lift - wide * .22, .2)], 'horn')
    return m


def crescents(mat):
    m = Mesh()
    for a0, a1, r in ((112, 172, 11.6), (300, 352, 11.6)):
        n = 9
        for k in range(n):
            u, v = k / n, (k + 1) / n
            at = lambda t: (radians(a0 + (a1 - a0) * t), .62 * sin(pi * t) ** .8 + .02)
            (a, w), (b, x) = at(u), at(v)
            p = [(cos(a) * (r - w), sin(a) * (r - w)), (cos(b) * (r - x), sin(b) * (r - x)), (cos(b) * (r + x * .5), sin(b) * (r + x * .5)), (cos(a) * (r + w * .5), sin(a) * (r + w * .5))]
            m.solid([(*q, -.14) for q in p] + [(*q, .14) for q in p], mat)
    return m


def crystal():
    m = Mesh()
    orb(m, HEAD, 6.2, ['g_mid', 'g_deep', 'g_mid', 'g_light', 'g_deep'], 10, 6)
    orb(m, HEAD, 4.7, ['g_deep', 'g_mid', 'g_deep', 'g_deep'], 8, 4)
    turn(m, [(0, HEAD - 4), (.55, HEAD), (0, HEAD + 4)], 'core', 4)
    return m


def main(out):
    paint, at = paints(), np.array([0, HEAD, 0])
    for name, line in LINES.items():
        to = out / name
        shot, made = finish(to, name, {'staff': staff(line), 'crystal': crystal(), 'ring_a': scaled_ring(), **({'crescents': crescents('glow' if 'glow' in line else 'gild')} if line.get('crescents', True) else {})}, HAND, line['glass'], gleam(HEAD, (BLUE,), 1.35),
                            {'ring_a': (rz(38) @ rx(66), at), 'crescents': (np.eye(3), at)}, {**PAINT, 'gem': line['gem'], 'glow': line.get('glow', (60, 214, 250)), 'rime': (150, 214, 240), **line.get('paints', {})}, line['light'], 'build_corona_new_staff.py', .4, line.get('white', (255, 226, 160)))
        cut = pane(SHAPE, wide=15, **{'extra': embers, **line['paint']})
        blade = opened(SHAPE, cut, paint['circle'], ROOT, CIRCLE, 15)
        sheet(to / 'front.png', (1700, 1100), shot, (0, 0, 2, 10.6, (600, 1100), (0, 50, 0)), (600, -22, 12, 24, (560, 1100), (0, 80, 0)), (1160, -22, 12, 6.8, (540, 1100), (0, 78, 0), blade(1)))
        sheet(to / 'close.png', (1500, 900), shot, (0, -20, 8, 34, (500, 900), (0, 13, 0)), (500, -20, 8, 36, (500, 900), (0, 65, 0)), (1000, 80, 8, 26, (500, 900), (0, 82, 0)))
        icon(shot, to / 'icon.png', 78)
        ship(to, name, made, blade_file(to, name, cut))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
