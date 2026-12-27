"""日冕軍令 · 貫日 (egsf:corona_decree) and its rare twin 淬火 (corona_decree_tempered),
from the Project Maintainer's concept sheets (2026-12-27).

    python3 scripts/art/build_corona_gun.py <daffas_arsenal jar>

One model, two sheets with the same layout (gun_mesh.Twins): gold round an ember,
and gold that runs into violet and blue at every tip. The drawings share their
outlines, so every coordinate below is a pixel of either. Only the barrel is
longer than drawn (Project Maintainer), and the blade under it grows along.

Bones, animations and state machine: Daffa's Arsenal aksopmod by DaffaTheOne
(CC BY-NC 4.0). How parts work: gun_parts.py. Do not edit the output by hand.
"""
import json
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage as nd

import era_gun as era
import preview_gun
from era_gun import PACK, Kit, X, Y, Z
from gun_mesh import Drawing, Twins, circle, disc, flat, gem, simple, turned
from gun_parts import MAGS, Parts, let_down, ribbon

DAFFA = 'addon/daffas/assets/daffas_arsenal/'
NAME, TWIN = 'corona_decree', 'corona_decree_tempered'
PAD, UNIT = 260, 38         # columns added on the left of the drawing; its pixels per unit
LONGER = 230                # pixels the muzzle moves ahead
IDLE = [5.6, 29., 13.]
LOOKS = {
    NAME: {'gold': [[(92, 48, 16), (180, 114, 40), (236, 180, 80), (255, 230, 156)]],
           'coal': [(17, 15, 19), (38, 35, 42), (68, 64, 76), (132, 128, 146)],
           'gem': [(150, 28, 0), (238, 88, 6), (255, 178, 44), (255, 248, 200)], 'light': (255, 150, 40), 'ring': (255, 196, 96), 'far': (255, 170, 60)},
    TWIN: {'gold': [[(82, 42, 20), (164, 96, 42), (226, 154, 78), (255, 220, 156)], [(44, 26, 100), (94, 62, 182), (148, 112, 232), (220, 204, 255)], [(18, 48, 140), (42, 104, 222), (96, 172, 255), (212, 240, 255)]],
           'coal': [(15, 11, 25), (35, 26, 54), (62, 50, 92), (126, 110, 170)],
           'gem': [(50, 12, 128), (118, 50, 232), (188, 124, 255), (248, 232, 255)], 'light': (160, 90, 255), 'ring': (170, 130, 255), 'far': (110, 170, 255)}}
SUN = [(238, 150, 40), (255, 206, 92), (255, 236, 160), (255, 252, 226)]


def mix(ramp, t):
    ramp = np.array(ramp, float)
    v = np.clip(t, 0, 1) * (len(ramp) - 1)
    low = np.minimum(np.asarray(v).astype(int), len(ramp) - 2)
    part = (v - low)[..., None]
    return ramp[low] * (1 - part) + ramp[low + 1] * part


def cracks(h, w):
    """Lines between plates, like a hide of stone: -1 in a line, a little above 0 on its lit rim."""
    rng = np.random.default_rng(11)
    seeds = np.ones((h, w), bool)
    for y in range(0, h, 26):
        for x in range(0, w, 40):
            seeds[min(h - 1, y + rng.integers(0, 24)), min(w - 1, x + rng.integers(0, 38))] = False
    near = nd.distance_transform_edt(seeds, sampling=(1.5, 1), return_distances=False, return_indices=True)
    plate = near[0] * w + near[1]
    line = (plate != np.roll(plate, 1, 0)) | (plate != np.roll(plate, 1, 1))
    line = nd.gaussian_filter(line.astype(float), .9) * 1.8
    return np.clip(np.roll(line, (2, 1), (0, 1)), 0, 1) * .16 - np.clip(line, 0, 1) * .3


class Corona(Parts):
    """Parts whose places are pixels of the drawing as it is, and whose gold may
    fade along a line: fade = (x, y still gold, x, y already blue)."""

    def __init__(self, kit, look):
        super().__init__(kit)
        self.look, self.crack = LOOKS[look], cracks(*kit.d.gun.shape)

    def dye(self, material, t, x, y, fade=None):
        if material == 'sun':
            return mix(SUN, t)
        if material == 'coal':
            h, w = self.crack.shape
            return mix(self.look['coal'], t + .06 + self.crack[np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)] * .8)
        if material == 'gem':
            return mix(self.look['gem'], t)
        ramps, t = self.look['gold'], t + .16
        art = mix(ramps[0], t)
        if fade and len(ramps) > 1:
            a, b = np.array(fade[:2], float) + (PAD, 0), np.array(fade[2:], float) + (PAD, 0)
            k = (((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1]) / ((b - a) @ (b - a))).clip(0, 1)[..., None] * 2
            art = np.where(k < 1, art * (1 - k) + mix(ramps[1], t) * k, mix(ramps[1], t) * (2 - k) + mix(ramps[2], t) * (k - 1))
        return art

    def shadow(self, over, f):
        """At half the size: this drawing is large and has many parts."""
        soft = nd.gaussian_filter(np.roll(over[::2, ::2], 1, 0), 2 * f)
        return soft.repeat(2, 0).repeat(2, 1)[:over.shape[0], :over.shape[1]]

    def slab(self, material, half, slant, *outline, holes=(), **more):
        outline = outline[0] if len(outline) == 1 else outline
        many = isinstance(outline, list)
        put = lambda p: np.array(p, float) + (PAD, 0)
        super().slab(material, half, slant, [put(p) for p in outline] if many else put(outline), holes=[put(p) for p in holes], **more)

    def band(self, material, half, slant, *points, **more):
        """As in Parts, but cut into pieces only where it bends: there are some forty vines."""
        p = ribbon(points)
        side = len(p) // 2
        slack = .9 if self.fine else 2.4
        self.slab(material, half, slant, *[tuple(q) for part in (p[:side], p[side:]) for q in simple(part, slack)], **more)

    def tube(self, material, y, *rings, bone=None, sides=8):
        g = self.g

        def paint(edge, along, angle, up):
            return self.dye(material, .5 + .36 * np.cos(up) + .14 * (edge < .06) * (up < 1.7), np.zeros(edge.shape), np.zeros(edge.shape))
        turned(g, bone or self.kit.body, g.point(0, y)[0], [(g.point(x + PAD, y)[1], r) for x, r in rings], sides, paint)

    def cut(self, *levels, bone=None, material='gem', centre=None, tip=None, seed=0):
        """A cut stone in the side of the gun: levels of (half, points), outside to
        inside, all with as many points, then its tip. Every facet has its own shade."""
        g = self.g
        g.bones.setdefault(bone or self.kit.body, [])   # the bone it hangs on comes first
        bone = (bone or self.kit.body) + '_illuminated'
        levels = [(x, np.array(p, float) + (PAD, 0)) for x, p in levels]
        c = np.array(centre, float) + (PAD, 0)
        faces = []
        for (x0, p), (x1, q) in zip(levels, levels[1:]):
            for i in range(len(p)):
                j = (i + 1) % len(p)
                faces += [[(p[i], x0), (p[j], x0), (q[j], x1)], [(p[i], x0), (q[j], x1), (q[i], x1)]]
        x1, q = levels[-1]
        faces += [[(q[i], x1), (q[(i + 1) % len(q)], x1), (c, tip)] for i in range(len(q))]
        for n, face in enumerate(faces):
            inner = n / max(1, len(faces) - 1)
            shade = .1 + .78 * inner ** 1.1 + .3 * (((n * 5 + seed) % 7) / 6 - .45)
            for s in (1, -1):
                p = [g.there(at, x * s) for at, x in face]
                v = np.cross(p[1] - p[0], p[2] - p[0])
                if np.linalg.norm(v) < 1e-6:
                    continue
                flat(g, bone, p, v * np.sign(v[0] * s), lambda e, a, b, k=shade: self.dye(material, k + .14 * (1 - b) + .2 * np.clip(1 - e / .05, 0, 1), a, b), 18)

    def jewel(self, points, half, up=.16, bone=None, frame=0, seed=0, fade=None, centre=None):
        """A small stone, in a frame of gold when frame is given (its width in pixels)."""
        p = np.array(points, float)
        c = p.mean(0) if centre is None else np.array(centre, float)
        if frame:
            d = p - c
            out = c + d * (1 + frame / np.hypot(*d.T))[:, None]
            self.slab('gold', half + .06, (frame * .5, .06), *[tuple(k) for k in out], low=half - .25, holes=[p], bone=bone, fade=fade)
        self.cut((half - .02, p), (half + up * .7, c + (p - c) * .5), centre=c, tip=half + up, bone=bone, seed=seed)


def plan():
    """The size of the drawing is all that is left of it: every part has its own material."""
    d = SimpleNamespace(art=np.zeros((1024, 1536 + PAD, 3)), gun=np.ones((1024, 1536 + PAD), bool))
    d.inside = lambda polygon: Drawing.inside(d, polygon)
    return d


def moved(points, dx, dy=0):
    return [(x + dx, y + dy, *w) for x, y, *w in points]


def corona(fine, look):
    d = plan()
    k = Kit(d, UNIT, (1060 + PAD, 590, 4.9, 17.9), 'account', fine)
    k.g.sheet = Twins()
    k.mags = 'magazine'
    g, m = k.g, Corona(k, look)
    slab, band, stock, muzzle = m.slab, m.band, dict(bone='stock_default'), dict(bone='muzzle_default')
    at = lambda x, y: g.point(x + PAD, y)
    far = -LONGER

    # ---- barrel: eight-sided, a crown at its end, the drawn ornament twice
    m.tube('gold', 398, (194 + far, .58), (186 + far, .66), (185 + far, .84), (199 + far, 1.12), (216 + far, 1.12), (220 + far, 1.02), (236 + far, 1.02), (242 + far, .8), **muzzle)
    inner = [(np.sin(a) * .6, at(0, 398)[0] + np.cos(a) * .6, at(193 + far, 0)[1]) for a in (np.arange(8) + .5) * np.pi / 4]
    flat(g, 'muzzle_default', inner, (0, 0, -1), lambda e, s, t: np.zeros(e.shape + (3,)) + 8 + 26 * np.clip(1 - e / .12, 0, 1)[..., None])
    slab('coal', .82, (18, .44), (232 + far, 363), (640, 363), (640, 434), (232 + far, 434))
    slab('gold', .46, (4, .12), (236 + far, 356), (590, 357), (590, 367), (236 + far, 367))
    slab('gold', .46, (4, .12), (236 + far, 430), (560, 430), (560, 440), (236 + far, 440))
    for dx in (0, -212):
        for spike in ([(300, 358), (324, 352), (345, 341), (362, 332), (352, 349), (356, 358)], [(400, 358), (421, 351), (444, 339), (435, 351), (439, 358)]):
            slab('gold', .2, (4, .16), *moved(spike, dx), fade=(330 + dx, 356, 362 + dx, 334) if spike[0][0] < 350 else (415 + dx, 356, 444 + dx, 340))
        slab('gold', .92, (4, .08), *moved([(240, 398), (254, 394), (260, 386), (267, 394), (284, 398), (267, 402), (260, 411), (253, 402)], dx), low=.6)
        band('gold', .92, (4, .1), *moved([(280, 398, 2), (312, 397, 3), (332, 389, 4), (352, 376, 5), (378, 368, 5), (420, 367, 4), (456, 370, 1)], dx), low=.4)
        band('gold', .9, (4, .1), *moved([(262, 422, 1), (290, 408, 3), (318, 404, 4), (342, 408, 5), (360, 421, 5), (373, 437, 2)], dx), low=.4)
        band('gold', .94, (4, .1), *moved([(373, 436, 2), (382, 416, 5), (398, 398, 5), (422, 387, 5), (450, 391, 4), (482, 401, 3), (516, 399, 1)], dx), low=.4)
        m.jewel(moved([(342, 399), (358, 389), (373, 379), (398, 387), (414, 392), (390, 404), (372, 425), (358, 409)], dx), .88, .2, centre=(373 + dx, 399), seed=dx)

    # ---- the blade under it
    long = lambda *points: [(480 - (480 - x) * 1.5 if x < 480 else x, y, *w) for x, y, *w in points]
    tip = (long((300, 0))[0][0], 500, long((60, 0))[0][0], 500)
    slab('gold', .34, (11, .28), *long((34, 504), (44, 499), (120, 499), (180, 494), (238, 480), (219, 490), (212, 499), (230, 504), (260, 501), (285, 490), (310, 473), (343, 460), (325, 472), (314, 484), (318, 490), (345, 487), (375, 476),
                                       (405, 473), (440, 477), (458, 481), (472, 502), (455, 498), (430, 490), (400, 486), (372, 492), (352, 501), (385, 508), (415, 526), (432, 545), (447, 567), (430, 553), (400, 535), (360, 523),
                                       (320, 517), (290, 520), (277, 527), (225, 530), (160, 522), (90, 511)), fade=tip)
    slab('coal', .22, (4, .08), *long((362, 500), (400, 486), (440, 490), (480, 478), (560, 486), (660, 482), (660, 506), (480, 508), (430, 520), (400, 514)))
    m.jewel(long((388, 503), (418, 497), (444, 503), (418, 512)), .2, .16, seed=2)
    band('gold', .4, (5, .16), (450, 481, 3), (468, 472, 6), (479, 455, 7), (510, 440, 1))
    band('gold', .36, (4, .12), (476, 468, 4), (492, 481, 5), (520, 488, 5), (590, 489, 5), (660, 476, 5))
    band('gold', .36, (4, .12), *long((424, 534, 1), (434, 517, 4), (455, 508, 5)), (500, 507, 5), (590, 503, 5), (660, 492, 5))

    # ---- body
    slab('coal', .86, (16, .4), (600, 384), (840, 380), (960, 375), (1010, 362), (1073, 360), (1165, 368), (1200, 402), (1262, 414), (1262, 444), (1200, 460), (1140, 470), (1060, 482), (1020, 492), (960, 474), (900, 482), (860, 500),
         (830, 512), (770, 506), (680, 506), (620, 470), (580, 440))
    slab('coal', .7, (8, .3), (770, 490), (830, 490), (870, 520), (874, 548), (850, 530), (810, 512))
    band('gold', .78, (4, .14), (768, 497, 3), (808, 505, 5), (845, 521, 5), (868, 543, 5), (880, 562, 1), low=.3)
    # ---- the heart: an eye of ember in a frame of gold
    eye = np.array([(602, 413), (640, 377), (668, 353), (700, 344), (736, 352), (764, 380), (797, 411), (768, 442), (738, 468), (700, 481), (660, 470), (630, 442)], float)
    heart = np.array((700., 412))
    slab('gold', 1.08, (9, .26), (512, 437), (548, 428), (574, 404), (581, 392), (571, 383), (585, 379), (606, 383), (640, 362), (668, 345), (668, 484), (630, 466), (602, 446), (580, 448), (556, 440), low=.5)
    slab('gold', 1.08, (9, .26), (736, 344), (768, 366), (806, 384), (822, 412), (806, 448), (770, 476), (736, 484), low=.5)
    slab('gold', 1.3, (6, .2), *[tuple(p) for p in heart + (eye - heart) * 1.15], low=.5, holes=[eye])
    slab('gem', .97, (1, .02), *[tuple(p) for p in eye], bone='account_illuminated', low=.6)      # behind the facets: no gaps to look through
    m.cut((1.0, eye), (1.22, heart + (eye - heart) * (.76, .66)), (1.46, heart + (eye - heart) * (.42, .34)), centre=heart, tip=1.56)
    for spike, fade in (([(607, 304), (634, 330), (657, 351), (656, 366), (641, 362), (624, 334)], (650, 356, 612, 310)), ([(614, 520), (626, 490), (648, 464), (661, 478), (640, 494)], (650, 475, 616, 516)),
                        ([(778, 507), (742, 480), (750, 462), (764, 477)], (750, 474, 776, 504)), ([(742, 383), (752, 372), (764, 364), (780, 374), (796, 402), (776, 388), (760, 382)], None)):
        slab('gold', 1.38, (6, .16), *spike, low=.9, fade=fade)
    slab('gold', 1.42, (6, .16), (698, 468), (703, 490), (713, 498), (703, 506), (698, 520), (693, 506), (683, 498), (693, 490), low=.8)

    # ---- the wing: two leaning blades of feathers, the line of sight runs between them
    hinge = at(0, 392)[0]
    lean = lambda a: (a, .95, hinge)

    def sweep(points):
        """Lower and further ahead than drawn: at the drawn height it stands before the player's eyes."""
        a, out = np.radians(5), []
        for x, y, *w in points:
            dx, dy = (x - 770) * .92, (y - 420) * .92
            out.append((770 + dx * np.cos(a) - dy * np.sin(a) * .4, 420 + dy * np.cos(a) + dx * np.sin(a), *w))
        return out
    for half, a, fade, feather in (
            (1.12, 25, (960, 270, 1130, 160), [(850, 352), (856, 312), (872, 288), (905, 274), (945, 276), (1000, 256), (1052, 234), (1100, 194), (1140, 137), (1138, 186), (1115, 230), (1070, 270), (1010, 297), (950, 313), (900, 331)]),
            (1.2, 20, (950, 340, 1080, 316), [(842, 394), (850, 356), (900, 331), (960, 318), (1020, 324), (1060, 322), (1088, 310), (1060, 335), (1030, 350), (980, 353), (930, 366), (880, 380)]),
            (1.26, 13, (900, 372, 1000, 364), [(818, 407), (836, 393), (870, 374), (920, 358), (960, 357), (1004, 363), (980, 378), (950, 387), (900, 386), (860, 393)]),
            (1.14, 0, (840, 440, 915, 426), [(765, 474), (808, 442), (850, 423), (916, 424), (885, 446), (850, 446), (830, 461), (800, 482)]),
            (1.24, 0, (850, 415, 955, 408), [(756, 446), (800, 412), (850, 401), (900, 399), (930, 409), (958, 407), (930, 420), (880, 421), (840, 426), (800, 442), (768, 468)]),
            (1.36, 25, (900, 255, 1018, 160), [(742, 364), (765, 328), (800, 288), (840, 263), (880, 247), (925, 234), (965, 214), (998, 188), (1019, 153), (1019, 186), (1003, 222), (972, 253), (938, 276), (915, 268), (890, 270), (865, 284),
                                              (850, 310), (847, 345), (835, 375), (812, 402), (786, 420), (806, 392), (822, 366), (824, 345), (814, 331), (795, 328), (770, 342)])):
        slab('gold', half, (8, .16), *(sweep(feather) if a else feather), low=half - .3, fade=sum(sweep([fade[:2], fade[2:]]), ()) if a else fade, fold=lean(a) if a else None)
    for a, x, points in ((25, 1.15, [(880, 318, 1), (940, 298, 2), (1010, 278, 2), (1070, 246, 2), (1112, 200, 1)]), (20, 1.23, [(880, 358, 1), (930, 344, 2), (990, 336, 2), (1050, 332, 1)]), (25, 1.39, [(800, 312, 1), (850, 274, 2), (920, 250, 2), (975, 226, 2), (1008, 190, 1)])):
        band('gold', x + .02, (2, .05), *[(p, q, w + 1.6) for p, q, w in sweep(points)], low=x - .1, fold=lean(a), small=True, fade=sum(sweep([(960, 290), (1110, 190)]), ()))         # ribs

    # ---- receiver: the guild's shield in a frame
    slab('coal', .98, (10, .14), (950, 440), (985, 408), (1030, 382), (1073, 364), (1120, 388), (1164, 406), (1150, 432), (1108, 456), (1058, 472), (1022, 450), (985, 440), low=.4)
    band('gold', 1.08, (4, .14), (934, 446, 1), (958, 428, 4), (980, 398, 5), (1000, 380, 5), (1036, 373, 4), (1074, 362, 5), (1112, 386, 4), (1162, 406, 3), low=.4)
    band('gold', 1.06, (4, .12), (946, 445, 2), (992, 412, 3), (1034, 386, 3), (1064, 376, 1), low=.4)
    band('gold', 1.08, (4, .14), (944, 444, 2), (985, 438, 4), (1022, 448, 6), (1056, 471, 5), low=.4)
    band('gold', 1.08, (5, .16), (1054, 472, 3), (1090, 460, 6), (1130, 450, 8), (1158, 431, 9), (1176, 402, 7), (1172, 378, 5), (1160, 365, 4), (1134, 363, 1), low=.4)
    slab('gold', 1.02, (6, .18), (1112, 458), (1140, 450), (1162, 462), (1198, 454), (1240, 446), (1196, 462), (1162, 474), (1146, 488), (1134, 474), low=.4)
    band('gold', 1.0, (5, .16), (1166, 368, 3), (1194, 391, 6), (1230, 407, 6), (1286, 411, 5), (1334, 404, 1), low=.3)
    band('gold', 1.0, (5, .16), (1164, 456, 3), (1200, 453, 5), (1238, 440, 6), (1264, 422, 5), (1292, 411, 3), low=.3)
    m.jewel([(1166, 447), (1182, 431), (1196, 420), (1240, 421), (1218, 438), (1190, 449)], .9, .18, centre=(1201, 433), seed=3)
    slab('gold', .5, (5, .16), (1040, 478), (1060, 470), (1090, 466), (1076, 488), (1066, 480))
    m.laurel(1073, 418, 34, 1.02)
    m.star([(1073 + PAD, 392), (1078 + PAD, 408), (1094 + PAD, 414), (1078 + PAD, 419), (1073 + PAD, 437), (1068 + PAD, 419), (1053 + PAD, 414), (1068 + PAD, 408)], (1073 + PAD, 414), .99, .12)
    # rear sight: the drawn horn on both sides, a gap between
    slab('gold', .64, (7, .16), (1028, 343), (1080, 338), (1120, 330), (1155, 315), (1178, 299), (1190, 281), (1184, 310), (1167, 330), (1148, 341), (1136, 361), (1122, 349), (1095, 341), (1060, 345), low=.36, bone='sight', fade=(1130, 335, 1188, 290))
    slab('coal', .5, (4, .12), (1000, 366), (1040, 340), (1110, 345), (1140, 366), low=0)

    # ---- trigger, guard, grip
    band('gold', .5, (5, .16), (838, 503, 1), (860, 491, 6), (900, 477, 7), (950, 471, 7), (990, 477, 6), (1020, 490, 1))
    band('gold', .34, (5, .14), (846, 502, 3), (862, 512, 7), (871, 535, 6), (874, 560, 6), (872, 587, 1), fade=(873, 545, 872, 585))
    band('gold', .28, (4, .12), (872, 562, 5), (892, 555, 5), (940, 553, 4), (974, 552, 5), (990, 536, 1))
    slab('gold', .14, (4, .08), (934, 480), (952, 480), (962, 490), (974, 498), (961, 510), (952, 525), (935, 544), (945, 522), (948, 505))
    slab('coal', .62, (13, .36), (985, 478), (1050, 478), (1068, 500), (1062, 520), (1075, 550), (1095, 580), (1115, 610), (1130, 640), (1104, 666), (1060, 666), (1025, 680), (1028, 640), (1018, 600), (1000, 565), (984, 545), (992, 520))
    slab('gold', .7, (6, .18), (1021, 536), (1030, 507), (1045, 497), (1062, 498), (1072, 509), (1055, 507), (1046, 516), (1046, 530), (1070, 555), (1096, 590), (1109, 626), (1098, 618), (1085, 590), (1060, 556), (1036, 541), low=.2)
    slab('gold', .74, (7, .24), (1007, 693), (1022, 680), (1027, 664), (1040, 670), (1080, 658), (1102, 662), (1118, 645), (1130, 637), (1138, 650), (1104, 679), (1060, 676), fade=(1070, 655, 1070, 684))
    band('gold', .7, (3, .1), (1036, 674, 2), (1056, 652, 3), (1084, 630, 3), low=.2)
    m.jewel([(1097, 616), (1109, 637), (1099, 656), (1086, 638)], .66, .16, frame=5, seed=1)

    # ---- magazine: the well stays, the rest comes out
    slab('gold', .78, (6, .2), (660, 516), (672, 499), (682, 503), (760, 503), (772, 499), (781, 520), (770, 524), (773, 541), (760, 537), (680, 537), (666, 541), (671, 524))
    for level, bone in enumerate(MAGS):                 # 30, 34, 37 and 40 rounds
        p, on = Corona(k, look), dict(bone=bone)
        to = let_down(550, 690, *((0, 0), (-14, 20), (-30, 42), (-50, 68))[level])
        p.slab('coal', .5, (9, .2), *to((674, 512), (762, 512), (762, 540), (760, 590), (745, 640), (720, 690), (685, 736), (590, 702), (625, 660), (655, 605), (670, 560), (674, 540)), **on)
        p.band('gold', .57, (4, .12), *to((676, 536, 4), (669, 580, 5), (650, 625, 5), (620, 666, 5), (588, 696, 5)), low=.15, **on)
        p.band('gold', .57, (4, .12), *to((761, 536, 4), (757, 590, 5), (740, 640, 5), (715, 690, 5), (682, 732, 5)), low=.15, **on)
        p.band('gold', .56, (3, .08), *to((736, 540, 1), (726, 575, 3), (702, 605, 3), (668, 633, 3), (640, 662, 1)), low=.3, **on)
        p.band('gold', .56, (3, .08), *to((722, 638, 1), (700, 656, 3), (666, 676, 3), (628, 694, 2), (600, 698, 1)), low=.3, **on)
        p.jewel(to((712, 607), (723, 637), (698, 656), (688, 627)), .52, .16, frame=5, seed=4, bone=bone)
        if level:                                       # a second stone, then a third, then claws round it
            p.jewel(to((697, 552), (706, 571), (694, 588), (686, 570)), .5, .14, frame=4, seed=1, bone=bone)
        if level > 1:
            p.jewel(to((664, 668), (676, 684), (652, 706), (642, 690)), .52, .14, frame=4, seed=5, bone=bone)
            p.band('gold', .66, (4, .14), *to((652, 590, 1), (690, 588, 5), (730, 596, 6), (772, 588, 1)), low=.2, **on)
        if level > 2:
            for a in ([(588, 640, 1), (612, 652, 6), (640, 690, 6), (690, 716, 5)], [(640, 600, 1), (652, 626, 6), (690, 662, 6), (742, 672, 1)]):
                p.band('gold', .7, (5, .16), *to(*a), low=.2, fade=(660, 690, 590, 650), **on)
        blue = to((640, 712), (612, 756))
        p.slab('gold', .66 + .03 * level, (7, .22), *to((578, 692), (598, 693), (640, 712), (684, 728), (686, 748), (677, 752), (664, 765), (620, 750), (566, 719), (580, 706)), fade=(*blue[0], *blue[1]), **on)
        p.build()

    # ---- stock: an arm held by three claws, an arch below
    slab('coal', .52, (12, .3), (1240, 414), (1330, 402), (1400, 387), (1450, 371), (1492, 376), (1490, 402), (1452, 426), (1400, 430), (1330, 434), (1280, 456), (1240, 456), **stock)
    slab('coal', .36, (5, .14), (1080, 470), (1240, 452), (1290, 452), (1262, 482), (1240, 490), (1200, 486))
    for claw, tipped in (([(1261, 412, 2), (1272, 394, 5), (1292, 383, 7), (1318, 381, 8), (1337, 396, 9), (1357, 427, 6), (1369, 465, 1)], (1340, 400, 1369, 465)),
                         ([(1330, 396, 2), (1339, 373, 5), (1360, 362, 7), (1382, 361, 8), (1402, 383, 9), (1420, 417, 7), (1429, 459, 1)], (1400, 380, 1428, 455)),
                         ([(1392, 372, 2), (1404, 352, 5), (1430, 347, 8), (1446, 361, 9), (1457, 390, 9), (1459, 426, 6), (1452, 462, 1)], (1455, 385, 1452, 460))):
        band('gold', .74, (6, .22), *claw, fade=tipped, **stock)
    slab('coal', .4, (6, .16), (1440, 385), (1488, 384), (1484, 426), (1458, 455), (1444, 500), (1440, 557), (1424, 552), (1424, 480), (1410, 442), (1400, 420), **stock)
    slab('gold', .54, (6, .2), (1503, 368), (1497, 400), (1493, 438), (1470, 466), (1456, 500), (1452, 540), (1456, 567), (1440, 561), (1437, 530), (1441, 490), (1455, 456), (1478, 430), (1484, 394), (1468, 397), (1454, 384), (1480, 379), fade=(1470, 440, 1450, 560), **stock)
    m.jewel([(1441, 438), (1448, 462), (1431, 511), (1420, 490), (1428, 462)], .42, .16, centre=(1434, 476), seed=6, frame=3, **stock)
    band('gold', .46, (4, .14), (1396, 422, 2), (1411, 446, 5), (1411, 472, 3), **stock)
    slab('coal', .3, (5, .1), (1236, 482), (1300, 468), (1360, 478), (1400, 508), (1418, 556), (1390, 566), (1350, 522), (1300, 496), **stock)
    band('gold', .5, (6, .2), (1176, 467, 1), (1214, 477, 4), (1241, 493, 6), (1266, 476, 6), (1310, 467, 7), (1360, 472, 8), (1400, 495, 9), (1423, 528, 9), (1431, 562, 6), fade=(1370, 480, 1432, 562), **stock)
    band('gold', .4, (4, .14), (1244, 488, 2), (1300, 490, 4), (1345, 515, 5), (1378, 548, 5), (1392, 572, 3), fade=(1320, 500, 1390, 570), **stock)
    slab('gold', .52, (6, .2), (1378, 588), (1384, 566), (1400, 558), (1430, 554), (1444, 561), (1420, 574), fade=(1420, 552, 1395, 584), **stock)

    # ---- the star over the heart: the front sight, thin as a hair for whoever aims
    c = np.array((704., 285))
    star = [(0, -98), (9, -14), (36, -36), (14, -9), (84, 0), (14, 9), (36, 36), (9, 14), (0, 74), (-9, 14), (-36, 36), (-14, 9), (-84, 0), (-14, -9), (-36, -36), (-9, -14)]
    star = [c + p for p in star]
    m.cut((.012, star), centre=c, tip=.1, bone='sight', material='sun')
    m.build()
    aim, front = at(704, 285)
    k.hoop('sight', (0, aim, front), .72, .1, .08, X, Y, [(150, 90, 24), (255, 214, 120), (255, 246, 200)], 20)
    for a in range(4):                                  # four needles towards the middle of that ring
        e = X * np.cos(a * np.pi / 2) + Y * np.sin(a * np.pi / 2)
        o = np.array([e[1], -e[0], 0]) if a % 2 else np.array([-e[1], e[0], 0])
        p = np.array([0, aim, front + .02])
        flat(g, 'sight_illuminated', [p + e * .68 + o * .05, p + e * .34, p + e * .68 - o * .05], (0, 0, 1), lambda q, s, t: mix(SUN, np.full(q.shape, .8)), 30)

    # ---- where attachments go, and what hides behind them
    y, z = at(1060, 362)
    g.plain('sight_folded', (-.4, y - .4, z - 2.2), (.4, y + .16, z + 1.6), (44, 40, 50))
    y2, z2 = at(1262, 434)
    g.plain('tube', (-.2, y2 - .2, z2 - .6), (.2, y2 + .2, z2 + 3), (44, 40, 50))
    y3, z3 = at(716, 512)
    g.plain('bullet_in_mag', (-.17, y3, z3 - 1), (.17, y3 + .3, z3 + 1), (214, 160, 78))
    lights = light(k, look, at, m) if fine else {}
    fx = {'fx': at(700, 412), **lights}
    how = dict(moved={'scope_pos': (y + .16, z - .2), 'muzzle_pos': at(236 + far, 398), 'muzzle_flash': at(170 + far, 398), 'laser_pos': at(520, 362), 'grip_pos': at(560, 508), 'stock_pos': (y2, z2 - .3), 'shell': at(930, 400),
                      'iron_view': (aim, 13.)}, fx=fx, sights=[])
    return k, how


# ---- light

def comet(size=160, radius=.86, width=.07):
    """A ring that begins thick and thins out behind itself."""
    y, x = (np.mgrid[:size, :size] + .5) / size * 2 - 1
    a = (np.arctan2(y, x) / 2 / np.pi) % 1
    w = width * (1 - a) ** 1.4 + 1e-3
    return np.exp(-((np.hypot(x, y) - radius) / w) ** 2) * np.clip((1 - a) * 1.5 - .3, 0, 1) * np.clip(a / .02, 0, 1)


def dial(size=256):
    """An astrolabe's ring: a line, and marks inside it."""
    y, x = (np.mgrid[:size, :size] + .5) / size * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x) / 2 / np.pi % 1
    mark = lambda n, r0, r1, w: (np.abs((a * n + .5) % 1 - .5) / n * 2 * np.pi * r < w) & (r > r0) & (r < r1)
    s = np.exp(-((r - .965) / .012) ** 2) + .75 * mark(72, .86, .89, .006) + .85 * mark(24, .84, .91, .007)
    for q in range(4):                                  # a small star at each quarter
        c, t = .965 * np.array([np.cos(q * np.pi / 2), np.sin(q * np.pi / 2)]), .11
        u, v = np.abs(x - c[0]) / t, np.abs(y - c[1]) / t
        s = s + np.clip(1 - (u ** .5 + v ** .5), 0, 1) * 2.5
    return np.clip(s, 0, 1)


RINGS = {'fx_ring_a': (704, 360, 5.5, dial(), .85, 'ring'), 'fx_ring_b': (704, 360, 3.4, circle(160, .94, .016, 3), .8, 'far')}
ORBITS = {'fx_ring_c': (150, 398, 2.7, (14, 0, 10)), 'fx_ring_d': (704, 418, 3.6, (-10, 0, -8)), 'fx_ring_e': (1330, 440, 2.5, (12, 0, -12))}
SHARDS = {'fx_stone_a': (430, 300, 2.9, .6), 'fx_stone_b': (1236, 545, -1.7, .5), 'fx_stone_c': (300, 566, -1.5, .5), 'fx_stone_d': (940, 640, 1.7, .4)}


def light(k, look, at, m):
    g, tint = k.g, LOOKS[look]
    c = lambda name: np.array(tint[name], float)
    fx = {}
    for name, (x, y, r, picture, strength, colour) in RINGS.items():
        fx[name] = at(x, y)
        k.square(name + '_illuminated', np.array([.02, *fx[name]]), Z, Y, X, r, picture * strength, c(colour), True)
    for name, (x, y, r, _) in ORBITS.items():
        fx[name] = at(x, y)
        k.square(name + '_illuminated', np.array([0, *fx[name]]), X, Z, Y, r, comet(), c('ring' if name != 'fx_ring_d' else 'far'))
    for n, (name, (x, y, off, size)) in enumerate(SHARDS.items()):
        fx[name] = at(x, y)
        ramp = tint['gem']
        gem(g, name + '_illuminated', (off, *fx[name]), [(size * 1.3, 0), (.1 * size, size * .42), (-size * 1.3, 0)], 4, (ramp[1], ramp[2], ramp[3]), facing=.4 + n)
    # round the heart, and what a shot throws out at the muzzle
    fx['fx_halo'] = at(700, 412)
    k.square('fx_halo_illuminated', np.array([1.62, *fx['fx_halo']]), Z, Y, X, 3.1, disc(48, 1.7) * .42, c('light'), True)
    fx['fx_star_0'] = at(704, 285)
    k.square('fx_star_0_illuminated', np.array([.12, *fx['fx_star_0']]), Z, Y, X, 1.7, disc(40, 1.6) * .5, (255, 206, 110), True)
    return fx


def loops():
    """The light by itself, and what a shot adds. Angles as in the game's files."""
    turn = lambda axis, way, laps=1: {'rotation': {f'{t * 1.5:.4f}': [90 * t * way * laps * (n == axis) for n in range(3)] for t in range(5)}}
    bones = {'fx_ring_a': turn(0, 1), 'fx_ring_b': turn(0, -1), 'fx_ring_c': turn(1, 1), 'fx_ring_d': turn(1, -1), 'fx_ring_e': turn(1, 1)}
    for n, name in enumerate(SHARDS):
        up = .22 if n % 2 else -.22
        bones[name] = {'position': {'0.0': [0, 0, 0], '1.5': [0, up, 0], '3.0': [0, 0, 0], '4.5': [0, -up, 0], '6.0': [0, 0, 0]}}
    beat = lambda k: {'scale': {'0.0': [1] * 3, '1.5': [1, k, k], '3.0': [1] * 3, '4.5': [1, k, k], '6.0': [1] * 3}}
    bones.update(fx_halo=beat(1.16), fx_star_0=beat(1.25))
    kick = lambda axis, way: {'rotation': {t: [a * way * (n == axis) for n in range(3)] for t, a in (('0.0', 0), ('0.1', 50), ('0.25', 80), ('0.5', 90))}}
    shot = {'fx_ring_a': kick(0, 1), 'fx_ring_b': kick(0, -1), 'fx_ring_c': kick(1, 1), 'fx_ring_d': kick(1, -1),
            'fx_halo': {'scale': {'0.0': [1, 1.5, 1.5], '0.3': [1] * 3}}, 'fx_star_0': {'scale': {'0.0': [1, 1.6, 1.6], '0.3': [1] * 3}}}
    return {'animation_length': 6., 'loop': True, 'bones': bones}, shot


def icon(name):
    """The slot picture and the outline beside the ammo count, from the finished model."""
    gun = preview_gun.Gun(PACK / f'geo_models/gun/{NAME}_geo.json', PACK / f'textures/gun/uv/{name}.png', None, ('mag_extended', 'sight_folded', 'fx_', 'tube'))
    dark, white = (np.array(gun.outside(90, 0, (1500, 700), back=(v,) * 3)).astype(float) for v in (0, 255))
    era.pictures(name, SimpleNamespace(art=dark, gun=(white - dark).max(-1) < 128))


def patches(fine):
    return corona(fine, TWIN)[0].g.sheet.list


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    read = lambda p: jar.read(DAFFA + p).decode('utf-8-sig')
    bare = json.loads(read('geo_models/gun/aksopmod_geo.json'))
    bones = bare['minecraft:geometry'][0]['bones']
    for b in bones:                                     # TaCZ hides <type>_default once that slot is filled
        for key in ('name', 'parent'):
            if b.get(key) == 'stock':
                b[key] = 'stock_default'
        if b['name'] == 'idle_view':                    # a big gun: held further away
            b['pivot'] = IDLE
    pool = ProcessPoolExecutor(2)
    for fine, others in [(fine, pool.submit(patches, fine)) for fine in (False, True)]:
        k, how = corona(fine, NAME)
        k.g.sheet.others = others.result()
        era.model(NAME, json.dumps(bare), k, **how, lean={n: v[3] for n, v in ORBITS.items()}, far=not fine)
        Image.fromarray(k.g.sheet.twin).save(PACK / f"textures/gun/uv/{TWIN}{'' if fine else '_lod'}.png", optimize=True)
    clips = json.loads(read('animations/akas.animation.json'))['animations']
    drop = [c for c in clips if c.startswith('shoot2_') or c in ('dalevitate', 'static_idle2', 'shoot_neutral', *(f'shoot_{n}' for n in range(10, 19)))]
    era.animation(NAME, read('animations/akas.animation.json'), {}, drop, loops())
    era.lua(NAME, read('scripts/ak47_state_machine.lua'))
    for name in (NAME, TWIN):
        icon(name)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main()
