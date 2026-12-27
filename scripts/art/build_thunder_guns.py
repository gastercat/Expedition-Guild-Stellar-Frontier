"""紫電神諭 · 霆鳴 (egsf:thunder_assault) and 紫電神諭 · 天罰 (egsf:thunder_marksman),
the Gunner's Ch6 guns of lightning dragonsteel, from the Project Maintainer's
concept sheet (.claude/art-briefs/era_guns/07_thunder_guns.png, 2026-12-27).

    python3 scripts/art/build_thunder_guns.py <daffas_arsenal jar> [gun ...]

Violet, not cyan as before: that is the colour of the steel itself (Project
Maintainer). Every coordinate is a pixel of the sheet. The barrel of 霆鳴 is
longer than drawn (Project Maintainer); coils stand on the new part.

Bones, animations and state machines: Daffa's Arsenal by DaffaTheOne (CC BY-NC
4.0), scarhahaha for 霆鳴 and hk417 for 天罰. 天罰 had the bones of wawan2000,
whose magazine sits behind the grip; the new one has it in front, so the hand
would have reached for the wrong place. How parts work: gun_parts.py and
build_corona_gun.py. Do not edit the output by hand.
"""
import json
import sys
import zipfile
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage as nd

import era_gun as era
import preview_gun
from build_corona_gun import DAFFA, LOOKS, PAD, Corona, mix, plan
from build_era_guns import reticle
from era_gun import PACK, Kit, X, Y, Z
from gun_mesh import disc, flat, glow, spark, turned
from gun_parts import MAGS, let_down, smooth

GOLD = [(88, 48, 24), (172, 108, 48), (232, 174, 92), (255, 232, 172)]
VIOLET = [(38, 12, 96), (92, 34, 190), (160, 92, 250), (228, 196, 255)]
LOOKS['thunder'] = {
    'gold': [GOLD, VIOLET, VIOLET],
    'coal': [(12, 11, 28), (28, 26, 54), (56, 54, 98), (126, 124, 182)],
    'gem': [(44, 10, 112), (88, 26, 186), (132, 54, 238), (166, 92, 255), (202, 146, 255), (226, 212, 255)],
    'ice': [(96, 84, 240), (128, 158, 255), (184, 220, 255), (244, 250, 255)],         # a facet here and there
    'hide': [(54, 14, 128), (120, 44, 216), (180, 100, 255), (238, 204, 255)],
    'dusk': [(20, 8, 52), (38, 16, 92), (60, 28, 134), (104, 60, 196)],
    'dragon': [[(124, 60, 18), (216, 132, 44), (252, 192, 92), (255, 236, 180)], [(70, 24, 130), (150, 84, 226), (206, 150, 255), (246, 226, 255)], VIOLET]}
ARC, SPARK = (176, 96, 255), (255, 206, 120)


CURRENT = 'egsf_body'


class Thunder(Corona):
    """Adds blades of crystal with a ridge, and dragon hide."""
    grip = 400                  # what reaches further down, in pixels, is no body

    def __init__(self, kit):
        super().__init__(kit, 'thunder')
        self.crack = self.crack * 0
        if kit.fine:
            for bone in (CURRENT, CURRENT + '_illuminated'):
                self.g.bones.setdefault(bone, [])

    def carries(self, material, bone, lowest=0):
        """The bone for a part: barrel and dark body, which the current runs along, get
        one of their own (kubejs/client_scripts/eg_thunder_glint.js). Not the grip."""
        body = self.kit.body
        if self.fine and lowest < self.grip:
            if material in ('coal', 'dusk') and bone in (None, body):
                return CURRENT
            if material == 'gem' and bone == body + '_illuminated':
                return CURRENT + '_illuminated'
        return bone

    def slab(self, material, half, slant, *outline, bone=None, **more):
        points = outline[0] if len(outline) == 1 else outline
        points = np.concatenate([np.array(p, float) for p in points]) if isinstance(points, list) else np.array(points, float)
        super().slab(material, half, slant, *outline, bone=self.carries(material, bone, points[:, 1].max()), **more)

    def tube(self, material, y, *rings, bone=None, **more):
        super().tube(material, y, *rings, bone=self.carries(material, bone, y), **more)

    def dye(self, material, t, x, y, fade=None):
        if material in ('hide', 'ice', 'dusk'):
            return mix(self.look[material], t + .1)
        if material == 'dragon':
            self.look = {**LOOKS['thunder'], 'gold': LOOKS['thunder']['dragon']}
            art = super().dye('gold', t, x, y, fade)
            self.look = LOOKS['thunder']
            return art
        return super().dye(material, t, x, y, fade)

    def shard(self, points, spine, base, up, seed=0, bone=None, rim=0, low=None, fold=None):
        """A blade of crystal: its outline at base, a ridge along spine that rises
        by up in the middle and is flat at both ends. rim: gold below its edge, in pixels."""
        g, points = self.g, np.array(points, float)
        line = smooth(spine, 6) if len(spine) > 2 else np.linspace(*np.array(spine, float), 7)
        long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
        long /= long[-1]
        k = [int(((line - p) ** 2).sum(1).argmin()) for p in points]
        ridge = [(line[i], base + up * min(1, 3.4 * long[i] * (1 - long[i]) + .12)) for i in k]
        if rim:
            c = points.mean(0)
            d = points - c
            out = c + d * (1 + rim / np.maximum(np.hypot(*d.T), 1))[:, None]
            self.slab('gold', base + .05, (rim * .7, .1), *[tuple(p) for p in out], low=low if low is not None else base - .35, holes=[points], bone=bone, fold=fold)
        self.slab('gem', base - .01, (1, .01), *[tuple(p) for p in points], low=low if low is not None else base - .35, bone=bone, fold=fold)
        g.bones.setdefault(bone or self.kit.body, [])
        lit, put = (bone or self.kit.body) + '_illuminated', np.array([PAD, 0])
        g.fold = fold
        for i in range(len(points)):
            j = (i + 1) % len(points)
            (a, ha), (b, hb) = ridge[i], ridge[j]
            for n, face in enumerate(([(points[i], base), (points[j], base), (b, hb)], [(points[i], base), (b, hb), (a, ha)])):
                shade = .14 + .11 * ((i * 5 + n * 3 + seed) % 7) + (.1 if (points[i] + points[j])[1] / 2 < (a + b)[1] / 2 else 0)
                for s in (1, -1):
                    p = [g.there(at + put, x * s) for at, x in face]
                    v = np.cross(p[1] - p[0], p[2] - p[0])
                    if np.linalg.norm(v) > 1e-4:
                        flat(g, lit, p, v * np.sign(v[0] * s or 1), lambda e, u, w, t=shade, of='ice' if n and (i + seed) % 6 == 2 else 'gem': self.dye(of, t + .1 * (1 - w) + .28 * np.clip(1 - e / .035, 0, 1), u, w), 18)
        g.fold = None

    def gleam(self, tips, middle, half, up, bone=None):
        """The guild's star on any bone."""
        g, put = self.g, np.array([PAD, 0])
        for n, (a, b) in enumerate(zip(tips, tips[1:] + tips[:1])) if self.fine else ():
            for x in (1, -1):
                p = [g.there(np.array(q) + put, x * h) for q, h in ((middle, half + up), (a, half), (b, half))]
                v = np.cross(p[1] - p[0], p[2] - p[0])
                v = v / np.linalg.norm(v) * np.sign(v[0] * x)
                flat(g, bone or self.kit.body, p, v, lambda e, s, t, c=.6 + .5 * v[1] + (.2 if n % 2 else -.05): mix(GOLD, np.full(e.shape, c)), 26)

    def lit(self, polygon, half, tone, bone=None):
        super().slab('gem', half, (1, .02), *polygon, low=half - .12, bone=(bone or self.kit.body) + '_illuminated')


def four(x, y, wide, high, waist=.22):
    r = min(wide, high) * waist
    return [(x, y - high), (x + r, y - r), (x + wide, y), (x + r, y + r), (x, y + high), (x - r, y + r), (x - wide, y), (x - r, y - r)]


def horn(m, half, *points, material='hide', **more):
    """A curved spike with a ridge."""
    m.band(material, half, (14, .2), *points, low=half - .42, **more)


def pinned(m, points, dx=0, dy=0, k=1., at=(0, 0)):
    """Points moved and scaled about a place."""
    return [(at[0] + (x - at[0]) * k + dx, at[1] + (y - at[1]) * k + dy, *w) for x, y, *w in points]


# ---- 霆鳴

LONGER = 230                # pixels the muzzle moves ahead
COILS = [(240 - LONGER + 52 * n) for n in range(5)]


def assault(fine):
    k = Kit(plan(), 40, (1035 + PAD, 400, 5.3, 9.4), 'scar', fine)
    k.mags = 'magazine'
    g, m, far = k.g, Thunder(k), -LONGER
    slab, band, shard = m.slab, m.band, m.shard
    muzzle, stock = dict(bone='muzzle_default'), dict(bone='stock_default')
    at = lambda x, y: g.point(x + PAD, y)
    low = dict(low=.45)

    # ---- barrel: a cage at its end, light in the middle, coils along the new part
    move = lambda *p: [(x + far, y) for x, y in p]
    bar = move((63, 199), (73, 191), (138, 186), (166, 186), (168, 214), (146, 212), (136, 208), (74, 212))
    slab('gold', .66, (6, .26), *bar, holes=[np.array(move((82, 198), (138, 191), (143, 194), (135, 202), (84, 204)))], **muzzle)
    slab('gold', .66, (6, .26), *[(x, 444 - y) for x, y in bar], holes=[np.array([(x, 444 - y) for x, y in move((82, 198), (138, 191), (143, 194), (135, 202), (84, 204))])], **muzzle)
    slab('gold', .84, (5, .16), *move((136, 200), (168, 192), (168, 252), (136, 244), (148, 222)), **muzzle)
    m.tube('gem', 222, (76 + far, .3), (150 + far, .3), bone='muzzle_default_illuminated', sides=6)
    m.tube('coal', 222, (166 + far, .7), (168 + far, .82), (180 + far, .82), (183 + far, .6), (194 + far, .6), **muzzle)
    m.tube('gold', 222, (192 + far, .56), (194 + far, .74), (205 + far, .74), (207 + far, .5), **muzzle)
    m.tube('gem', 222, (205 + far, .46), (264, .46), bone=k.body + '_illuminated')
    for x in COILS:
        m.tube('coal', 222, (x - 9, .46), (x - 7, .66), (x + 7, .66), (x + 9, .46))
        m.tube('gold', 222, (x - 4, .66), (x - 3, .74), (x + 3, .74), (x + 4, .66))
    m.tube('gold', 222, (260, .5), (262, .82), (276, .82), (278, .6))
    m.tube('coal', 222, (276, .74), (300, .74))
    slab('gold', .24, (5, .1), (212 - 120, 168), (300, 168), (300, 181), (222 - 120, 181))      # the rod above, longer as well
    slab('coal', .2, (3, .06), (120, 181), (140, 181), (140, 206), (120, 206))

    # ---- handguard
    slab('coal', .82, (14, .36), (262, 190), (300, 158), (330, 140), (560, 138), (700, 130), (700, 290), (600, 300), (440, 303), (300, 300), (240, 294), (250, 262), (285, 240), (285, 205))
    slab('gold', .58, (6, .16), (222, 296), (238, 258), (258, 258), (246, 286), (262, 296))
    slab('gold', .9, (4, .1), (350, 261), (430, 261), (430, 278), (344, 278), **low)
    slab('gold', .9, (4, .1), (478, 261), (580, 261), (580, 269), (474, 269), **low)
    slab('gold', .6, (4, .12), (314, 297), (384, 297), (398, 307), (314, 307))
    # ---- top rail
    slab('coal', .5, (5, .14), (338, 113), (382, 129), (545, 129), (565, 116), (700, 116), (700, 150), (352, 150))
    band('gold', .57, (4, .12), (332, 110, 6), (342, 126, 6), (352, 142, 4), (460, 143, 4), (554, 143, 4), low=.3)
    for x in range(384, 540, 38):
        slab('coal', .42, (2, .05), (x, 124), (x + 22, 124), (x + 22, 132), (x, 132), low=0)
    slab('gold', .66, (5, .16), (538, 146), (568, 111), (684, 111), (708, 128), (694, 129), (680, 119), (575, 119), (552, 146), low=.3)
    shard([(580, 149), (592, 133), (640, 132), (612, 137), (598, 149)], [(582, 148), (596, 139), (636, 133)], .84, .08, 2)
    # ---- crystal feathers, front to back; what lies on top stands further out
    shard([(250, 134), (284, 133), (310, 146), (345, 164), (376, 177), (400, 172), (430, 180), (370, 183), (300, 194), (276, 165)], [(256, 138), (302, 164), (420, 179)], .92, .3, 1, rim=5)
    slab('gold', 1.0, (5, .14), (238, 126), (288, 126), (316, 142), (300, 142), (284, 133), (250, 133), (262, 152), (300, 195), (296, 202), (258, 160), low=.6)
    shard([(240, 343), (256, 300), (275, 258), (300, 246), (345, 240), (336, 280), (290, 310)], [(240, 343), (290, 283), (343, 242)], .86, .26, 3, rim=3)
    shard([(262, 264), (285, 227), (312, 202), (345, 190), (398, 187), (372, 212), (356, 228), (308, 243)], [(262, 264), (322, 214), (396, 188)], .98, .28, 5, rim=3)
    shard([(337, 283), (352, 250), (372, 212), (398, 190), (428, 183), (476, 194), (453, 219), (410, 238), (370, 262)], [(337, 283), (398, 222), (474, 194)], 1.06, .28, 0, rim=3)
    shard([(445, 293), (480, 273), (560, 272), (600, 290), (556, 300), (520, 308), (480, 313)], [(447, 293), (520, 288), (598, 290)], .84, .14, 4)
    shard([(421, 309), (433, 264), (443, 235), (470, 208), (505, 180), (524, 171), (590, 169), (634, 166), (606, 190), (572, 218), (535, 220), (500, 240), (460, 270)], [(421, 309), (490, 232), (545, 195), (632, 167)], 1.14, .28, 6, rim=3)
    shard([(588, 164), (620, 150), (690, 150), (658, 166), (634, 180), (640, 166)], [(590, 163), (640, 157), (688, 150)], .98, .12, 3)

    # ---- receiver
    slab('coal', .96, (14, .4), (590, 150), (690, 118), (745, 92), (880, 92), (900, 108), (1060, 116), (1112, 142), (1118, 235), (1060, 240), (980, 284), (640, 296), (590, 262))
    slab('coal', 1.02, (6, .14), (612, 216), (634, 190), (700, 184), (760, 190), (760, 250), (690, 258), (618, 244), low=.6)     # the dark of the jaws
    slab('gold', 1.06, (4, .1), (604, 217), (632, 186), (644, 183), (614, 216), (619, 244), (609, 244), low=.6)
    slab('gold', 1.08, (6, .2), (560, 263), (580, 262), (604, 243), (640, 249), (678, 257), (640, 257), (608, 255), (590, 267), (602, 284), (614, 296), (644, 282), (726, 292), (780, 262), (830, 259), (862, 260), (800, 272), (736, 309), (640, 294), (602, 315), (592, 288), (574, 271), low=.5)
    shard([(588, 267), (608, 255), (688, 262), (668, 279), (642, 281), (614, 295), (602, 283)], [(590, 268), (620, 272), (686, 263)], 1.0, .16, 2)
    slab('dusk', 1.0, (8, .1), (800, 150), (880, 122), (1000, 122), (1062, 130), (1104, 232), (1040, 224), (992, 240), (964, 262), (860, 262), (790, 262), low=.5)       # the body under the scales
    hide = [(888, 150), (930, 132), (1000, 146), (1062, 158), (1102, 230), (1060, 222), (1010, 226), (970, 214), (900, 196)]
    inside = k.d.inside(hide) if fine else None
    for r, y in enumerate(range(140, 236, 16)) if fine else ():         # rows of scales, each over the next
        for x in range(890 + r % 2 * 17, 1104, 34):
            if inside[min(y, 1023), x]:
                w, h = 21, 15
                slab('hide', 1.17 - .02 * r, (9, .1), (x - w * .8, y - h * .6), (x + w * .3, y - h), (x + w, y + h * .5), (x + w * .5, y + h), (x - w * .4, y + h * .7), low=1.0, small=True)
    slab('gold', 1.16, (7, .2), (868, 268), (962, 262), (992, 239), (1030, 224), (1068, 221), (1104, 234), (1060, 234), (1022, 243), (998, 259), (975, 288), (964, 274), (900, 274), low=.5)
    slab('gold', 1.2, (6, .18), (925, 142), (1000, 149), (1060, 160), (1083, 164), (1060, 131), (1072, 139), (1117, 202), (1085, 183), (1040, 168), (975, 156), low=.6)
    slab('coal', .6, (8, .2), (1050, 118), (1100, 141), (1146, 141), (1158, 128), (1186, 134), (1214, 162), (1160, 176), (1100, 236), (1050, 236))
    slab('gold', .66, (4, .12), (1158, 129), (1170, 129), (1196, 141), (1216, 162), (1208, 165), (1186, 145), low=.3)

    # ---- the dragon's head
    skull = [(650, 182), (656, 172), (668, 160), (668, 170), (698, 165), (703, 150), (720, 140), (740, 129), (775, 125), (810, 118), (850, 130), (846, 164), (820, 180), (800, 196), (760, 190), (744, 194), (715, 190), (690, 191), (672, 193), (661, 203), (655, 208), (651, 196)]
    slab('hide', 1.34, (13, .3), *skull, low=.7)
    slab('hide', 1.42, (6, .12), (698, 163), (707, 150), (742, 147), (792, 128), (782, 146), (746, 160), (722, 157), low=1.1)              # brow
    slab('hide', 1.42, (6, .12), (652, 182), (669, 163), (668, 172), (700, 168), (716, 175), (736, 178), (790, 170), (770, 184), (740, 186), (700, 180), (676, 181), (664, 190), low=1.1)
    slab('coal', 1.45, (2, .03), (665, 180), (672, 174), (679, 177), (669, 185), low=1.3, small=True)
    m.lit([(713, 168), (729, 160), (744, 163), (733, 171), (717, 172)], 1.47, .9)
    flat_eye = [(718, 168), (729, 163), (739, 164), (731, 169)]
    for s in (1, -1):
        flat(g, k.body + '_illuminated', [g.there((x + PAD, y), 1.49 * s) for x, y in flat_eye], (s, 0, 0), lambda e, u, v: np.full(e.shape + (3,), 255.))
    slab('hide', 1.32, (10, .26), (687, 262), (702, 257), (710, 261), (726, 250), (744, 232), (752, 214), (748, 198), (736, 188), (758, 188), (780, 194), (806, 204), (790, 226), (764, 246), (738, 258), (722, 270), (727, 282), (716, 277), (714, 287), (700, 281), (690, 273), low=.7)
    for tooth in ([(656, 201), (668, 199), (669, 220)], [(672, 193), (686, 191), (683, 222)], [(690, 190), (699, 190), (694, 206)], [(705, 190), (715, 190), (710, 203)], [(686, 238), (699, 256), (692, 264), (686, 256)], [(695, 236), (708, 259), (699, 262)],
                  [(711, 240), (719, 252), (711, 257)], [(722, 230), (731, 243), (723, 250)]):
        slab('hide', 1.26, (5, .16), *tooth, low=.95, small=True)
    lean = (24, 1.1, at(0, 130)[0])                     # crest and horns lean outwards and are lower than drawn: the player looks over them
    flatter = lambda points: [(x, 120 + (y - 120) * .58 if y < 120 else y, w) for x, y, w in points]
    for x, spike in ((1.3, [(728, 138, 4), (745, 130, 5), (759, 117, 1)]), (1.34, [(752, 134, 7), (772, 118, 6), (791, 99, 1)]), (1.4, [(780, 138, 10), (815, 116, 11), (842, 101, 8), (860, 74, 1)]),
                     (1.24, [(850, 128, 8), (884, 100, 9), (907, 53, 1)]), (1.2, [(870, 122, 9), (915, 96, 9), (950, 72, 1)]), (1.18, [(930, 122, 9), (985, 98, 10), (1021, 56, 1)])):
        horn(m, x, *flatter(spike), fold=lean)
    horn(m, 1.5, *flatter([(822, 166, 3), (846, 142, 8), (880, 123, 9), (918, 112, 9), (942, 96, 11), (958, 72, 12), (985, 48, 9), (1020, 32, 5), (1070, 25, 1)]), material='dragon', fold=lean)
    for x, spike in ((1.26, [(840, 158, 7), (890, 142, 8), (962, 130, 1)]), (1.4, [(752, 172, 6), (790, 162, 7), (822, 141, 1)]), (1.42, [(800, 184, 5), (828, 176, 5), (847, 165, 1)]), (1.32, [(840, 178, 8), (880, 166, 11), (928, 143, 1)]),
                     (1.4, [(760, 198, 8), (802, 197, 7), (836, 181, 1)]), (1.28, [(826, 190, 7), (860, 196, 9), (904, 210, 1)]), (1.38, [(752, 226, 8), (784, 214, 7), (818, 207, 1)]), (1.28, [(796, 214, 6), (828, 221, 8), (855, 239, 1)]), (1.34, [(748, 242, 6), (778, 236, 6), (803, 247, 1)])):
        horn(m, x, *spike)

    # ---- sight: two plates of crystal, a needle of light between them
    fin = [(619, 98), (654, 53), (669, 53), (766, 56), (816, 67), (819, 76), (762, 76), (704, 99)]
    glass = [(658, 88), (670, 58), (764, 60), (794, 67), (758, 69), (702, 89)]
    slab('gold', .66, (6, .14), *fin, low=.4, holes=[glass], bone='sight')
    shard(glass, [(662, 80), (712, 74), (792, 67)], .58, .06, 1, bone='sight', low=.42)
    slab('coal', .62, (4, .1), (628, 97), (706, 99), (816, 76), (822, 94), (900, 96), (900, 112), (626, 112), low=.3)
    slab('coal', .3, (3, .06), (560, 104), (900, 104), (900, 122), (560, 122))
    aim, front = at(640, 72)
    slab('gold', .16, (3, .06), (634, 104), (640, 84), (646, 104), bone='sight')
    flat(g, 'sight_illuminated', [(-.045, aim, front), (0, aim + .05, front), (.045, aim, front), (0, aim - .34, front)], Z, lambda e, u, v: np.ones(e.shape + (3,)) * np.array([226, 190, 255.]), 40)

    # ---- lower receiver, trigger, grip
    slab('coal', .7, (9, .26), (640, 262), (960, 262), (1000, 248), (1090, 236), (1098, 250), (1062, 264), (1040, 290), (1010, 330), (960, 342), (942, 330), (940, 284), (806, 284), (808, 314), (780, 313), (735, 306), (650, 306))
    band('gold', .32, (4, .12), (808, 290, 7), (820, 314, 7), (842, 347, 5), (880, 348, 4), (920, 346, 4), (941, 326, 3))
    slab('gold', .14, (4, .06), (896, 282), (924, 282), (914, 298), (911, 318), (892, 335), (901, 314), (904, 297))
    slab('coal', .62, (13, .34), (941, 330), (960, 300), (1010, 286), (1036, 292), (1028, 318), (1060, 360), (1086, 440), (1040, 470), (1020, 489), (1000, 489), (993, 478), (1007, 450), (985, 398), (972, 378), (965, 355))
    slab('coal', .68, (5, .1), (975, 340), (1048, 364), (1066, 400), (1070, 432), (1034, 456), (1030, 432), (1004, 380), low=.3)
    slab('gold', .7, (6, .18), (1030, 332), (1042, 334), (1068, 362), (1076, 374), (1083, 428), (1100, 434), (1102, 393), (1124, 440), (1122, 453), (1018, 489), (1030, 472), (1080, 442), (1070, 400), (1060, 368), low=.2)
    shard([(1036, 290), (1038, 310), (1056, 332), (1079, 355), (1100, 396), (1097, 430), (1087, 428), (1078, 375), (1068, 361), (1030, 324), (1024, 306)], [(1034, 294), (1040, 324), (1074, 360), (1092, 428)], .64, .1, 3)

    # ---- magazine: one more chevron of light with every level
    for level, bone in enumerate(MAGS):                 # 25, 30, 35 and 40 rounds
        p, on = Thunder(k), dict(bone=bone)
        to = let_down(330, 455, -15 * level, 46 * level)
        p.slab('coal', .5, (9, .18), *to((612, 285), (786, 285), (780, 316), (704, 520), (688, 520), (590, 480), (560, 470)), **on)
        p.slab('coal', .56, (4, .08), *to((668, 300), (752, 312), (690, 500), (606, 474)), low=.3, **on)
        p.band('coal', .56, (3, .08), *to((768, 312, 4), (740, 390, 4), (697, 512, 4)), low=.3, **on)
        p.shard(to((612, 312), (650, 300), (640, 330), (604, 424), (546, 457), (562, 420), (588, 362)), to((632, 306), (606, 372), (556, 446)), .5, .16, 4, bone=bone)
        p.band('gold', .62, (4, .14), *to((654, 302, 4), (628, 366, 4), (602, 432, 4), (590, 478, 4)), low=.2, **on)
        p.slab('gold', .64, (6, .2), *to((531, 484), (538, 472), (586, 474), (596, 481), (680, 507), (688, 520), (676, 526), (664, 524)), **on)
        for n in range(3 + level):
            v = [(x - 16 * n, y + 49 * n) for x, y in ((663, 323), (693, 356), (747, 337), (731, 358), (693, 378), (668, 349))]
            p.slab('dragon', .62, (3, .03), *v, low=.4, bone=bone + '_illuminated')
        p.build()

    # ---- stock
    slab('coal', .5, (10, .26), (1082, 264), (1118, 236), (1162, 180), (1156, 166), (1222, 158), (1290, 150), (1335, 134), (1400, 130), (1450, 150), (1452, 205), (1424, 300), (1420, 350), (1400, 334), (1352, 246), (1312, 215), (1250, 226), (1212, 238), (1206, 262), (1140, 264), **stock)
    slab('gold', .62, (5, .16), (1112, 142), (1122, 142), (1160, 167), (1222, 167), (1264, 197), (1230, 188), (1216, 183), (1166, 183), (1122, 237), (1114, 237), (1156, 178), low=.25, **stock)
    shard([(1228, 177), (1290, 166), (1318, 146), (1344, 131), (1378, 127), (1402, 137), (1362, 165), (1312, 186), (1262, 197)], [(1232, 178), (1300, 176), (1398, 137)], .54, .16, 2, **stock)
    band('gem', .6, (3, .1), (1330, 186, 1), (1268, 201, 5), (1200, 222, 6), (1150, 260, 4), (1078, 286, 1), low=.3, bone='stock_default_illuminated')
    band('gold', .6, (4, .14), (1262, 199, 1), (1320, 188, 3), (1380, 162, 5), (1432, 142, 5), low=.25, **stock)
    slab('gold', .66, (8, .24), (1378, 125), (1440, 126), (1449, 131), (1477, 166), (1456, 250), (1444, 310), (1444, 370), (1424, 394), (1360, 394), (1351, 388), (1367, 370), (1375, 378), (1410, 378), (1425, 362), (1419, 300), (1436, 240), (1453, 170), (1436, 148), (1420, 145), (1400, 137), **stock)
    m.gleam(four(1396, 209, 39, 43), (1396, 209), .5, .14, 'stock_default')
    shard([(1270, 225), (1312, 217), (1341, 232), (1366, 265), (1391, 310), (1420, 359), (1408, 377), (1378, 377), (1370, 330), (1354, 285), (1330, 245), (1300, 229)], [(1274, 225), (1325, 228), (1378, 310), (1398, 372)], .44, .16, 5, **stock)
    band('gold', .5, (5, .16), (1226, 235, 3), (1212, 247, 5), (1236, 278, 4), (1259, 306, 5), (1300, 315, 5), (1345, 325, 5), **stock)
    band('coal', .42, (4, .12), (1226, 233, 4), (1280, 232, 4), (1322, 250, 4), (1345, 292, 4), (1352, 322, 4), **stock)
    slab('gold', .5, (6, .18), (1082, 266), (1166, 258), (1202, 267), (1242, 296), (1262, 312), (1366, 373), (1360, 384), (1300, 346), (1245, 324), (1218, 292), (1178, 270), **stock)
    slab('coal', .4, (4, .12), (1290, 322), (1348, 330), (1362, 334), (1370, 368), (1310, 340), **stock)
    m.build()

    # ---- where attachments go, and what hides behind them
    y, z = at(760, 100)
    g.plain('sight_folded', (-.4, y - .5, z - 2.6), (.4, y + .06, z + 2.2), (44, 42, 78))
    y2, z2 = at(1130, 212)
    g.plain('tube', (-.2, y2 - .2, z2 - .6), (.2, y2 + .2, z2 + 3), (44, 42, 78))
    y3, z3 = at(706, 296)
    g.plain('bullet_in_mag', (-.2, y3, z3 - 1.2), (.2, y3 + .32, z3 + 1.2), (214, 160, 78))
    fx = {'fx': at(440, 222)}
    if fine:
        coils(k, at, fx, [(x, 222) for x in COILS], .62)
        burst(k, fx, at(66 + far, 222))
        arcs(k, at, fx, [('fx_arc_0', (455, 160), 1.5, 4.4, 1.9, 1), ('fx_arc_1', (1010, 170), 1.42, 5., 2.1, 5), ('fx_arc_2', (520, 318), 1.0, 3.6, 1.2, 9), ('fx_arc_3', (190 - 120, 222), .95, 3.8, 1.3, 12), ('fx_arc_4', (1190, 230), .8, 4.4, 1.5, 21)],
             (300, 225), .4, 9., 2.6)
    how = dict(moved={'scope_pos': (y + .06, z), 'muzzle_pos': at(194 + far, 222), 'muzzle_flash': at(40 + far, 222), 'laser_pos': at(320, 210), 'grip_pos': at(480, 300), 'stock_pos': (y2, z2 - .3), 'shell': at(860, 200), 'iron_view': (aim + .02, 10.5)}, fx=fx)
    return k, how


# ---- 天罰

def marksman(fine):
    k = Kit(plan(), 36, (1150 + PAD, 838, 4.4, 9.6), 'hk416d', fine)
    k.mags = 'magazine'
    g, m = k.g, Thunder(k)
    m.grip = 815
    slab, band, shard = m.slab, m.band, m.shard
    muzzle, stock = dict(bone='muzzle_default'), dict(bone='stock_default')
    at = lambda x, y: g.point(x + PAD, y)

    # ---- barrel: a ray between two rails
    slab('gold', .66, (6, .24), (14, 713), (24, 704), (100, 701), (138, 707), (121, 758), (30, 755), (14, 744), holes=[np.array([(31, 721), (82, 720), (94, 729), (82, 739), (31, 739)])], **muzzle)
    shard([(34, 711), (122, 713), (107, 739), (95, 728), (80, 716)], [(38, 712), (90, 718), (118, 716)], .67, .06, 1, bone='muzzle_default')
    slab('coal', .32, (5, .12), (106, 706), (128, 694), (150, 692), (144, 703), (168, 709), (130, 712), **muzzle)
    m.tube('gem', 730, (26, .3), (128, .3), bone='muzzle_default_illuminated', sides=6)
    m.tube('gem', 730, (128, .4), (480, .4), bone=k.body + '_illuminated')
    slab('coal', .5, (4, .16), (132, 708), (490, 708), (490, 753), (124, 753), holes=[np.array([(146, 719), (480, 719), (480, 741), (139, 741)])])
    for x in (200, 290, 380):
        slab('gold', .55, (3, .08), (x, 707), (x + 9, 707), (x + 14, 730), (x + 9, 754), (x, 754), (x + 5, 730))
    slab('gold', .34, (5, .14), (217, 753), (244, 753), (257, 764), (280, 764), (293, 756), (480, 756), (480, 763), (296, 763), (285, 767), (230, 767))

    # ---- body
    slab('coal', .88, (14, .38), (480, 706), (500, 690), (700, 690), (960, 690), (1060, 694), (1168, 704), (1168, 750), (1110, 764), (1010, 770), (960, 780), (820, 780), (640, 776), (520, 772), (500, 760))
    slab('coal', .7, (7, .2), (478, 700), (497, 678), (688, 678), (704, 692), (700, 710), (520, 720))
    slab('gold', .76, (4, .1), (480, 699), (497, 677), (567, 677), (564, 682), (500, 683), (486, 700), low=.3)
    slab('gold', .94, (4, .12), (640, 687), (690, 687), (700, 691), (960, 691), (960, 697), (690, 697), low=.4)
    slab('coal', .62, (6, .18), (640, 776), (840, 776), (840, 802), (560, 802))
    slab('gold', .68, (3, .08), (658, 796), (808, 796), (814, 802), (656, 802), low=.3)
    shard([(520, 771), (600, 771), (643, 803), (565, 800), (540, 783)], [(524, 772), (588, 784), (641, 802)], .84, .2, 3, rim=3)
    slab('gold', .98, (5, .16), (604, 771), (645, 771), (664, 775), (822, 775), (830, 770), (852, 790), (938, 790), (955, 767), (974, 767), (957, 790), (959, 804), (844, 804), (822, 781), (650, 781), (636, 791), (626, 782), low=.4)
    slab('coal', .94, (4, .1), (850, 772), (944, 772), (934, 787), (864, 787), low=.4)
    # the violet stream behind the dragon, and what trails from it
    glow = k.body + '_illuminated'
    slab('gem', .9, (8, .08), (985, 756), (1004, 726), (1050, 702), (1120, 700), (1168, 704), (1168, 748), (1144, 754), (1110, 744), (1066, 748), (1010, 764), low=.5)
    for x, w in ((1.02, [(600, 698, 1), (650, 702, 5), (697, 713, 1)]), (.98, [(690, 716, 1), (740, 738, 5), (782, 724, 7), (808, 692, 5), (836, 683, 1)]), (1.04, [(756, 748, 1), (800, 734, 5), (832, 700, 7), (862, 682, 5), (892, 679, 1)]),
                 (.98, [(604, 738, 1), (656, 764, 5), (716, 786, 6), (762, 800, 4), (812, 793, 1)]), (1.0, [(764, 780, 2), (838, 763, 6), (890, 742, 6), (940, 759, 4), (964, 772, 1)]), (1.04, [(876, 693, 1), (922, 696, 5), (962, 718, 6), (1002, 730, 6), (1040, 711, 6), (1100, 700, 7), (1166, 707, 4)]),
                 (1.0, [(1000, 752, 1), (1050, 732, 6), (1100, 722, 7), (1166, 730, 4)])):
        band('gem', x, (5, .12), *w, low=.6, bone=glow)
    slab('gold', 1.04, (6, .18), (940, 763), (990, 767), (1020, 762), (1070, 747), (1112, 744), (1145, 755), (1168, 750), (1168, 760), (1145, 767), (1110, 753), (1070, 757), (1020, 771), (985, 775), (940, 770), low=.4)
    slab('gold', .8, (7, .2), (1110, 700), (1122, 684), (1150, 684), (1176, 706), (1140, 699), low=.3)
    slab('coal', .5, (5, .12), (874, 678), (886, 667), (1100, 667), (1124, 692), (1040, 700), (940, 694))
    for x in range(892, 1092, 20):
        slab('coal', .42, (1, .03), (x, 662), (x + 11, 662), (x + 11, 670), (x, 670), low=0, small=True)
    slab('gold', .92, (3, .1), (940, 685), (1047, 685), (1037, 697), (950, 697), low=.4, holes=[np.array([(947, 688), (1040, 688), (1034, 693), (953, 693)])])

    # ---- the golden dragon: round, with two rows of scales, violet towards its tail
    back = [(590, 712, 14), (640, 713, 17), (682, 741, 18), (720, 760, 18), (762, 762, 18), (802, 746, 18), (840, 717, 18), (880, 708, 18), (920, 717, 18), (962, 745, 17), (1006, 754, 15), (1050, 736, 11), (1096, 716, 6), (1150, 716, 1)]
    tail = (950, 740, 1060, 730)
    band('dragon', 1.22, (13, .3), *back, low=.7, fade=tail, steps=2)
    curve = smooth(back[:-2], 12 if fine else 1)
    away = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(curve[:, :2], axis=0).T))])
    for n in range(int(away[-1] / 11)) if fine else ():
        s = 11 * n + 8
        x, y, w = (np.interp(s, away, curve[:, i]) for i in range(3))
        x1, y1 = (np.interp(s + 3, away, curve[:, i]) for i in range(2))
        d = np.array([x1 - x, y1 - y]) / max(np.hypot(x1 - x, y1 - y), 1e-6)
        e, c = np.array([-d[1], d[0]]), np.array([x, y]) + np.array([-d[1], d[0]]) * w * .36 * (1 if n % 2 else -1)
        slab('dragon', 1.29, (5, .07), *[tuple(c + d * a + e * b) for a, b in ((-10, 0), (-2, -w * .4), (11, 0), (-2, w * .4))], low=1.15, small=True, fade=tail)
    slab('dragon', 1.24, (9, .26), (470, 712), (478, 703), (492, 701), (493, 707), (506, 706), (520, 697), (545, 694), (580, 692), (612, 700), (612, 722), (570, 726), (540, 725), (520, 718), (500, 718), (482, 718), (474, 721), low=.6)
    slab('dragon', 1.32, (4, .1), (494, 708), (508, 706), (522, 698), (560, 694), (590, 700), (560, 705), (532, 706), (518, 711), (500, 713), low=1.)
    slab('dragon', 1.2, (8, .24), (480, 751), (490, 760), (503, 754), (518, 742), (521, 728), (530, 721), (570, 726), (548, 748), (521, 758), (505, 765), (500, 780), (490, 777), (480, 764), low=.6)
    m.lit([(513, 714), (521, 708), (532, 711), (524, 717)], 1.35, .9)
    for s in (1, -1):
        flat(g, glow, [g.there((x + PAD, y), 1.37 * s) for x, y in ((516, 713), (522, 710), (529, 712), (523, 715))], (s, 0, 0), lambda e, u, v: np.full(e.shape + (3,), 255.))
    for tooth in ([(478, 716), (488, 716), (482, 733)], [(499, 715), (506, 715), (502, 727)], [(490, 716), (495, 716), (492, 724)], [(480, 747), (488, 758), (481, 762)], [(490, 750), (496, 756), (490, 760)], [(503, 745), (509, 748), (504, 754)]):
        slab('dragon', 1.14, (4, .12), *tooth, low=.85, small=True)
    for x, spike in ((1.3, [(530, 700, 4), (548, 691, 5), (561, 682, 1)]), (1.24, [(548, 698, 6), (582, 686, 7), (606, 676, 5), (632, 665, 1)]), (1.34, [(556, 707, 7), (600, 698, 8), (636, 684, 5), (676, 682, 1)]), (1.36, [(552, 719, 6), (600, 722, 6), (630, 720, 1)]),
                     (1.3, [(540, 736, 6), (578, 740, 6), (610, 744, 1)]), (1.26, [(540, 747, 5), (566, 754, 6), (587, 762, 1)]), (1.28, [(520, 755, 4), (536, 757, 4), (542, 763, 1)])):
        horn(m, x, *spike, material='dragon')

    # ---- lower receiver, trigger, grip
    slab('coal', .66, (8, .22), (950, 768), (1110, 755), (1168, 758), (1168, 772), (1150, 782), (1110, 806), (1088, 806), (1082, 772), (990, 772), (985, 790), (965, 790))
    band('gold', .28, (4, .1), (982, 776, 6), (990, 794, 6), (1002, 814, 4), (1050, 814, 4), (1074, 800, 5), (1086, 776, 5), (1106, 769, 2))
    slab('gold', .13, (3, .05), (1038, 768), (1060, 768), (1052, 788), (1037, 806), (1045, 788))
    grip = lambda *p: [(1141 + (x - 1018) * .72, 922 + (y - 489) * .74) for x, y in p]
    slab('coal', .58, (10, .3), *grip((941, 320), (960, 292), (1010, 276), (1036, 285), (1028, 318), (1060, 360), (1086, 440), (1040, 470), (1020, 489), (1000, 489), (993, 478), (1007, 450), (985, 398), (972, 378), (965, 355)))
    slab('coal', .64, (4, .08), *grip((975, 340), (1048, 364), (1066, 400), (1070, 432), (1034, 456), (1030, 432), (1004, 380)), low=.3)
    slab('gold', .66, (5, .16), *grip((1030, 332), (1042, 334), (1068, 362), (1076, 374), (1083, 428), (1100, 434), (1102, 393), (1124, 440), (1122, 453), (1018, 489), (1030, 472), (1080, 442), (1070, 400), (1060, 368)), low=.2)
    shard(grip((1036, 290), (1038, 310), (1056, 332), (1079, 355), (1100, 396), (1097, 430), (1087, 428), (1078, 375), (1068, 361), (1030, 324), (1024, 306)), grip((1034, 294), (1040, 324), (1074, 360), (1092, 428)), .6, .1, 3)

    # ---- magazine
    for level, bone in enumerate(MAGS):                 # 6, 8, 9 and 10 rounds
        p, on = Thunder(k), dict(bone=bone)
        to = let_down(806, 866, 0, (0, 20, 38, 58)[level])
        p.slab('coal', .56, (6, .16), *to((840, 790), (953, 790), (953, 874), (840, 874)), **on)
        for x in (848, 936):
            p.slab('coal', .62, (2, .06), *to((x, 806), (x + 9, 806), (x + 9, 868), (x, 868)), low=.4, **on)
        p.slab('gold', .62, (3, .08), *to((863, 803), (933, 803), (933, 871), (863, 871)), low=.4, holes=[np.array(to((869, 807), (928, 807), (928, 865), (869, 865)))], **on)
        square = np.array(to((869, 807), (928, 807), (928, 865), (869, 865)), float)
        middle = np.array(to((891, 834))[0], float)
        p.cut((.58, square), (.64, middle + (square - middle) * .5), centre=tuple(middle), tip=.7, bone=bone, seed=level)
        p.slab('gold', .66 + .02 * level, (5, .18), *to((838, 871), (861, 871), (867, 867), (954, 869), (954, 878), (846, 884), (838, 880)), **on)
        for n in range(level):                          # a claw for every level
            y = 822 + 26 * n
            p.slab('gold', .7, (4, .1), (836, y), (862, y), (870, y + 6), (862, y + 12), (836, y + 12), **on)
            p.slab('gold', .7, (4, .1), (957, y), (934, y), (926, y + 6), (934, y + 12), (957, y + 12), **on)
        p.build()

    # ---- stock
    slab('coal', .46, (8, .22), (1160, 712), (1330, 730), (1420, 706), (1480, 690), (1502, 704), (1490, 800), (1490, 866), (1470, 822), (1442, 772), (1400, 750), (1350, 748), (1290, 754), (1250, 768), (1160, 762), **stock)
    shard([(1160, 706), (1240, 724), (1330, 715), (1374, 696), (1405, 674), (1466, 677), (1440, 698), (1352, 725), (1304, 744), (1274, 766), (1250, 743), (1204, 735), (1160, 748)], [(1164, 726), (1275, 735), (1350, 719), (1460, 679)], .56, .16, 2, **stock)
    band('gold', .62, (4, .14), (1200, 719, 1), (1260, 723, 3), (1330, 713, 3), (1370, 694, 4), (1404, 674, 3), low=.25, **stock)
    band('gold', .62, (4, .14), (1284, 778, 3), (1290, 756, 4), (1330, 735, 4), (1400, 712, 4), (1462, 686, 5), low=.25, **stock)
    slab('gold', .64, (6, .18), (1160, 751), (1200, 743), (1242, 747), (1274, 768), (1284, 780), (1272, 791), (1262, 776), (1230, 756), (1200, 753), (1160, 761), low=.25, **stock)
    slab('gold', .62, (7, .22), (1452, 674), (1503, 674), (1523, 699), (1505, 800), (1508, 875), (1491, 897), (1462, 896), (1436, 868), (1470, 883), (1484, 884), (1497, 870), (1484, 808), (1503, 704), (1490, 688), (1464, 686), (1444, 698), **stock)
    m.gleam(four(1459, 735, 32, 35), (1459, 735), .46, .13, 'stock_default')
    shard([(1412, 757), (1445, 775), (1470, 820), (1492, 868), (1484, 883), (1470, 883), (1430, 853), (1447, 840), (1446, 800)], [(1418, 760), (1456, 808), (1478, 878)], .44, .15, 4, **stock)
    shard([(1300, 787), (1345, 805), (1400, 842), (1348, 842), (1335, 818)], [(1304, 789), (1348, 822), (1396, 841)], .38, .12, 1, **stock)
    band('gold', .5, (5, .16), (1284, 772, 4), (1340, 797, 5), (1396, 834, 6), (1430, 841, 7), (1446, 820, 7), (1440, 785, 6), (1412, 760, 5), (1366, 751, 4), (1312, 754, 4), (1303, 774, 3), **stock)
    slab('gold', .5, (5, .16), (1312, 857), (1322, 844), (1346, 842), (1400, 841), (1432, 850), (1472, 883), (1462, 892), (1400, 857), (1350, 853), **stock)
    band('gold', .44, (4, .14), (1286, 784, 2), (1318, 808, 5), (1329, 846, 4), **stock)
    m.build()

    y, z = at(992, 667)                                 # the scope is an attachment that comes with the gun: scope()
    g.plain('sight_folded', (-.42, y - .4, z - 2.6), (.42, y + .14, z + 2.6), (44, 42, 78))
    y2, z2 = at(1172, 740)
    g.plain('tube', (-.18, y2 - .18, z2 - .5), (.18, y2 + .18, z2 + 3), (44, 42, 78))
    y3, z3 = at(896, 798)
    g.plain('bullet_in_mag', (-.17, y3, z3 - 1.5), (.17, y3 + .3, z3 + 1.2), (214, 160, 78))
    fx = {'fx': at(450, 730), 'fx_star_0': at(450, 734)}
    if fine:
        k.square('fx_star_0_illuminated', np.array([.6, *fx['fx_star_0']]), Z, Y, X, 1.9, spark(72), SPARK, True)
        k.square('fx_star_0_illuminated', np.array([.58, *fx['fx_star_0']]), Z, Y, X, 1.0, disc(40, 1.5) * .55, SPARK, True)
        coils(k, at, fx, [(x + 7, 730) for x in (380, 290, 200)][::-1], .6)
        burst(k, fx, at(20, 730))
        arcs(k, at, fx, [('fx_arc_0', (350, 712), .98, 5.6, 1.5, 2), ('fx_arc_1', (430, 772), .95, 4., 1.2, 8), ('fx_arc_2', (770, 724), 1.36, 5.5, 1.8, 14), ('fx_arc_3', (1240, 700), .7, 5.2, 1.3, 23)], (290, 730), .25, 9.5, 1.8)
    how = dict(moved={'scope_pos': (y + .14, z), 'muzzle_pos': at(128, 730), 'muzzle_flash': at(0, 730), 'laser_pos': at(420, 740), 'grip_pos': at(700, 800), 'stock_pos': (y2, z2 - .3), 'shell': at(1000, 715), 'iron_view': (at(0, 648)[0], 9.)}, fx=fx)
    return k, how


def scope(fine):
    """The scope of 天罰, turned round one axis. What the eye sees: see build_era_guns.reticle()."""
    k = Kit(plan(), 36, (1150 + PAD, 838, 4.4, 9.6), 'scope_body', fine)
    g, m, sides = k.g, Thunder(k), 8
    at = lambda px: g.point(px + PAD, 624)[1]
    y = g.point(0, 624)[0]
    body, lit = 'scope_body', 'crystal_illuminated'

    def metal(name):
        return lambda edge, along, angle, up: mix(GOLD if name == 'gold' else LOOKS['thunder']['coal'], .56 + .36 * np.cos(up) + .2 * np.clip(1 - edge / .05, 0, 1))

    def crystal(edge, along, angle, up):                # long facets, a slanted cut across each
        n = int((float(np.mean(angle)) + np.pi) * 4 / np.pi)
        cut = np.sin((along * 1.1 + angle * 1.3) + n * 2.1) > .35
        return mix(LOOKS['thunder']['gem'], .3 + .1 * (n * 3 % 4) + .1 * np.cos(up) + .13 * cut + .35 * np.clip(1 - edge / .035, 0, 1))

    def lens(edge, along, angle, up):
        f = np.clip((along - at(660)) / (at(664) - at(660)), 0, 1)[..., None]
        return np.array([60, 20, 130]) * (1 - f) + np.array([150, 96, 240]) * f + 90 * np.exp(-((angle + .8) / .5) ** 2)[..., None] * (1 - f)

    turn = lambda bone, paint, *rings: turned(g, bone, y, [(at(px), r) for px, r in rings], sides, paint)
    turn(body, metal('gold'), (656, .98), (654, 1.14), (680, 1.16), (686, 1.04))
    turn(body, metal('coal'), (685, 1.04), (704, 1.0))
    turn(body, metal('gold'), (702, .98), (706, 1.1), (716, 1.08), (722, .98))
    turn(lit, lens, (664, 0), (660, .98))
    turn(lit, crystal, (718, .98), (766, .94), (812, .74), (866, .56))
    turn(body, metal('gold'), (852, .5), (862, .7), (882, .66), (888, .5))
    turn(body, metal('coal'), (884, .52), (1080, .52))
    turn(body, metal('gold'), (1076, .5), (1082, .66), (1098, .68), (1104, .54))
    turn(lit, crystal, (1098, .54), (1156, .8), (1190, .74))
    turn(body, metal('gold'), (1184, .68), (1190, .84), (1196, .84), (1200, .8))
    turn(body, metal('coal'), (1198, .78), (1204, .8))
    back = at(1212)
    turned(g, 'ocular_ring', y, [(at(1202), .8), (at(1203), .92), (at(1213), .92), (at(1214), .8), (at(1208), .77)], sides * 5 if fine else sides, metal('gold'))
    if fine:
        spoke = [np.array([np.sin(b), np.cos(b), 0]) for b in np.arange(98) * np.pi / 48]
        for n, (p, q) in enumerate(zip(spoke, spoke[2:])):       # the dark inside of the eyepiece, round the picture
            c = np.array([0, y, back - .06 - .03 * (n % 2)])
            flat(g, 'ocular_ring', [c + p * .76, c + q * .76, c + q * .88, c + p * .88], (0, 0, 1), lambda e, s, t: np.ones(e.shape + (3,)) * np.array([16, 12, 34]), 64)
        for a in (np.arange(4) + .5) * np.pi / 2:       # claws of gold over the crystal
            out, along = np.array([np.sin(a), np.cos(a), 0]), np.array([np.cos(a), -np.sin(a), 0])
            for x0, r0, w0, x1, r1 in ((716, 1.06, .26, 836, .7), (1186, .84, .22, 1120, .68)):
                p, q = (np.array([0, y, at(x)]) + out * r for x, r in ((x0, r0), (x1, r1)))
                n = np.cross(along, q - p)
                flat(g, body, [p - along * w0, p + along * w0, q], n * np.sign(n @ out), lambda e, s, t, up=np.arccos(out[1]): metal('gold')(e, None, None, up), 24)
    # the turret: a knob on top and the guild's star at the side. Nothing may reach
    # into the tube (low): the eye looks through it, and it would be black
    m.slab('coal', .6, (5, .05), (966, 604), (1018, 604), (1026, 624), (1012, 650), (972, 650), (958, 624), bone=body, low=.53)
    ring = np.array([np.cos(np.arange(8) * np.pi / 4 + np.pi / 8), np.sin(np.arange(8) * np.pi / 4 + np.pi / 8)]).T
    centre = np.array([992, 624])
    m.slab('gold', .74, (4, .1), *[tuple(p) for p in centre + ring * 25], low=.53, holes=[centre + ring * 18], bone=body)
    m.slab('gem', .66, (6, .05), *[tuple(p) for p in centre + ring * 18], low=.53, bone=lit)
    m.gleam(four(992, 624, 15, 15), (992, 624), .68, .06, body)
    for name, rows in (('gem', ((-.1, .36), (.42, .36))), ('gold', ((.38, .3), (.4, .5), (.7, .5), (.74, .42), (.74, 0)))):
        for (h0, r0), (h1, r1) in zip(rows, rows[1:]):
            for i in range(8):
                a, b = (i + .5) * np.pi / 4, (i + 1.5) * np.pi / 4
                spot = lambda h, r, w: np.array([r * np.sin(w), y + .5 + h, at(992) + r * np.cos(w)])
                p = [q for q in (spot(h0, r0, a), spot(h0, r0, b), spot(h1, r1, b), spot(h1, r1, a))]
                if r1 == 0:
                    p = p[:3]
                n = np.cross(p[1] - p[0], p[2] - p[0])
                c = (a + b) / 2
                n = n * np.sign(n @ [np.sin(c), 0, np.cos(c)] if abs(h1 - h0) > .03 else n[1] or 1)
                flat(g, body if name == 'gold' else lit, p, n, lambda e, s, t, c=.45 + .3 * n[1] / np.linalg.norm(n) + .12 * (i % 3): mix(GOLD if name == 'gold' else LOOKS['thunder']['gem'], c + .2 * np.clip(1 - e / .04, 0, 1)), 24)
    foot = g.point(0, 667)[0]
    for px in (915, 1066):                              # two clamps that hold it on the rail
        m.slab('coal', .3, (3, .06), (px - 14, 643), (px + 14, 643), (px + 14, 664), (px - 14, 664), bone=body)
        m.slab('gold', .6, (4, .12), (px - 14, 607), (px + 12, 607), (px + 15, 624), (px + 12, 641), (px - 14, 641), (px - 10, 624), bone=body, low=.53)
        m.slab('gold', .52, (4, .1), (px - 13, 657), (px + 13, 657), (px + 13, 677), (px - 13, 677), bone=body)
        m.slab('gem', .56, (3, .04), (px, 659), (px + 7, 667), (px, 675), (px - 7, 667), low=.4, bone=lit)
    m.build()
    eye, far = reticle(g, y, back - .03, .77, fine, (222, 180, 255), (22, 10, 40))
    middle = at(992)
    bones = {'scope_body': (None, y, middle), 'crystal_illuminated': ('scope_body', y, middle), 'ocular_ring': (None, y, back), 'ocular': (None, y, back),
             'division': (None, y, far), 'division_illuminated': ('division', y, far), 'scope_view': (None, y, eye)}
    return k, (foot + .14, at(992)), bones


# ---- light

def bolt(wide, tall, seed, forks=3):
    """Lightning as a picture: a jagged line from side to side, with branches."""
    rng, s = np.random.default_rng(seed), np.zeros((tall, wide))

    def line(x, y, heading, length, bright, width):
        while length > 0 and 2 < x < wide - 3 and 2 < y < tall - 3:
            a, step = heading + rng.uniform(-.95, .95), rng.uniform(.05, .11) * wide
            for t in np.linspace(0, 1, int(step * 2)):
                px, py = x + np.cos(a) * step * t, y + np.sin(a) * step * t
                if 0 <= px < wide and 0 <= py < tall:
                    s[int(py), int(px)] = max(s[int(py), int(px)], bright)
            x, y, length = x + np.cos(a) * step, y + np.sin(a) * step, length - step
            heading += (tall / 2 - y) / tall * .5
            if width and rng.random() < .3:
                line(x, y, heading + rng.choice([-1, 1]) * rng.uniform(.5, 1.), length * .35, bright * .6, 0)
    line(4, tall * rng.uniform(.35, .65), 0, wide * 1.3, 1, 1)
    core = np.clip(nd.gaussian_filter(s, .75) * 2.4, 0, 1)
    ends = np.clip(np.minimum(np.arange(wide), np.arange(wide)[::-1]) / (wide * .12), .35, 1)
    return np.clip(core + .55 * np.clip(nd.gaussian_filter(s, 3.2) * 7, 0, 1), 0, 1) * ends


def arcs(k, at, fx, places, charge, inside, long, high):
    """Arcs that jump over the crystals now and then, and one along the gun that waits
    inside it until a shot throws it out. places: name, pixel, how far out, length, height, seed."""
    for name, spot, x, wide, tall, seed in places:
        fx[name] = at(*spot)
        glow_at(k, name, (x, *fx[name]), wide, tall, seed)
    fx['fx_charge'] = at(*charge)
    glow_at(k, 'fx_charge', (inside, *fx['fx_charge']), long, high, 31)


def glow_at(k, name, middle, wide, tall, seed):
    w = 112
    glow(k.g, name + '_illuminated', np.array(middle, float) - Z * wide / 2 + Y * tall / 2, Z * wide, -Y * tall, X, bolt(w, max(24, round(w * tall / wide)), seed), np.array(ARC, float), True)


def coils(k, at, fx, places, x):
    for n, spot in enumerate(places):
        fx[f'fx_coil_{n}'] = at(*spot)
        k.square(f'fx_coil_{n}_illuminated', np.array([x + .16, *at(*spot)]), Z, Y, X, .85, disc(32, 1.5) * .8, (206, 140, 255), True)


def burst(k, fx, muzzle):
    """What a shot throws out at the muzzle: a torn ring, a star seen from every side
    and arcs that run ahead. It waits inside the barrel, a fiftieth of its size."""
    fx['fx_flash'] = fx['fx_flash_ring'] = muzzle
    m = np.array([0, *muzzle])
    rng, size = np.random.default_rng(4), 128
    y, x = (np.mgrid[:size, :size] + .5) / size * 2 - 1
    turn_ = np.arctan2(y, x)
    torn = .72 + .07 * sum(np.sin(turn_ * f + rng.uniform(0, 6)) for f in (3, 7, 11)) / 1.5
    ring = np.exp(-((np.hypot(x, y) - torn) / .035) ** 2) + .4 * np.exp(-((np.hypot(x, y) - torn) / .12) ** 2)
    k.square('fx_flash_ring_illuminated', m, X, Y, Z, .05, ring.clip(0, 1), ARC)
    for e1, n in ((Z, X), (X, Z)):
        k.square('fx_flash_illuminated', m, e1, Y, n, .05, spark(96), (214, 160, 255))
    for seed, e in ((41, Y), (42, X), (43, (X + Y) / 2 ** .5), (44, (X - Y) / 2 ** .5)):
        glow(k.g, 'fx_flash_illuminated', m - Z * .16 + e * .032, Z * .16, -e * .064, np.cross(Z, e), bolt(112, 48, seed), np.array(ARC, float))


def loops(count, coil, star):
    """Arcs jump at odd times and flicker while they do. The coils fill up one after
    the other, from the body to the muzzle. A shot throws everything out at once."""
    off, bones, length = .01, {}, 6.
    for n in range(count):
        keys = {'0.0': [off] * 3}
        for j, start in enumerate(((.5, 3.4), (1.7, 4.6), (2.5, 5.3), (.1, 3.9), (1.1, 4.9))[n % 5]):
            for t, s in ((0, off), (.03, 1), (.08, .82), (.11, 1.05), (.17, .7), (.2, 1), (.27, .9), (.31, off)):
                keys[f'{start + t:.4f}'] = [1, s, .85 + .15 * s] if s != off else [off] * 3
        keys['6.0'] = [off] * 3
        bones[f'fx_arc_{n}'] = {'scale': keys}
    for n in range(coil):
        when = .2 + .3 * (coil - 1 - n)
        dim, keys = .55, {}
        for lap in (0, 3):
            keys.update({f'{lap + t:.4f}': [1, s, s] for t, s in ((0, dim), (when, dim), (when + .15, 1.25), (when + .9, .8), (2.6, dim))})
        keys['6.0'] = [1, dim, dim]
        bones[f'fx_coil_{n}'] = {'scale': keys}
    shot = {'fx_charge': {'scale': {'0.0': [4.2, 1, 1], '0.05': [4.2, 1.15, 1], '0.08': [4.2, .8, 1], '0.0801': [1, 1, 1]}},
            **{f'fx_coil_{n}': {'scale': {'0.0': [1, 2.1, 2.1], '0.12': [1, 1.6, 1.6], '0.3': [1] * 3}} for n in range(coil)}}
    shot['fx_flash'] = {'scale': {'0.0': [26] * 3, '0.03': [44, 44, 50], '0.07': [30, 30, 46], '0.0901': [1] * 3}}
    shot['fx_flash_ring'] = {'scale': {'0.0': [12, 12, 1], '0.05': [34, 34, 1], '0.12': [52, 52, 1], '0.1201': [1] * 3}, 'rotation': {'0.0': [0, 0, 0], '0.12': [0, 0, 70]}}
    if star:
        bones['fx_star_0'] = {'scale': {'0.0': [1, .8, .8], '1.5': [1, 1.08, 1.08], '3.0': [1, .8, .8], '4.5': [1, 1.08, 1.08], '6.0': [1, .8, .8]}}
        shot['fx_star_0'] = {'scale': {'0.0': [1, 1.7, 1.7], '0.3': [1] * 3}}
    return {'animation_length': length, 'loop': True, 'bones': bones}, shot


# ---- the current along the body

def current(seed, lines, wave):
    """A pattern for eg_thunder_glint.js, grey, that repeats both ways: left is the
    muzzle. Threads that jump up and down like lightning; wave: they swell towards a
    bright head on the right and break off behind it."""
    w, h = 512, 128
    rng = np.random.default_rng(seed)
    x, art = np.arange(w), np.zeros((h, w))
    rows = np.arange(h)[:, None]
    for n in range(lines):
        steps = rng.choice([16, 32])
        knots = rng.normal(0, 1, w // steps) * rng.uniform(.6, 2.4)
        y = np.interp(x, np.arange(w // steps + 1) * steps, np.append(knots, knots[0])) + (n + rng.uniform(.1, .9)) * h / lines
        away = np.abs((rows - y + h / 2) % h - h / 2)
        on = .35 + .65 * (np.sin(2 * np.pi * (x / w * rng.integers(1, 4) + rng.random())) > -.2)
        art = np.maximum(art, (np.exp(-(away / 1.1) ** 2) + .3 * np.exp(-(away / 5) ** 2)) * on * rng.uniform(.6, 1))
    if wave:
        t = x / w
        swell = np.where(t < .86, np.clip((t - .12) / .74, 0, 1) ** 2.2, np.clip(1 - (t - .86) / .05, 0, 1))
        art = swell * (.62 + .8 * art)
    return Image.fromarray((np.clip(art, 0, 1) * 255).astype('uint8')).convert('RGB')


def currents():
    to = PACK.parents[3] / 'kubejs/assets/egsf/textures/glint'
    to.mkdir(parents=True, exist_ok=True)
    current(5, 9, False).save(to / 'thunder_current.png', optimize=True)
    current(8, 7, True).save(to / 'thunder_surge.png', optimize=True)


# ---- files

def finish(name, body, current):
    """The empty bone that kubejs/client_scripts/eg_thunder_glint.js hangs on, and the
    sounds of the current (thunder_sounds.py) among those of the animation.
    current: clip -> {second: sound}."""
    path = PACK / f'geo_models/gun/{name}_geo.json'
    text = path.read_text()
    bones = json.loads(text)['minecraft:geometry'][0]['bones']
    mark = {'name': 'egsf_glint', 'parent': body, 'pivot': next(b for b in bones if b['name'] == body)['pivot']}
    at = text.rindex(']')
    at = text.rindex(']', 0, at)                        # behind the last bone
    era.save(f'geo_models/gun/{name}_geo.json', text[:at] + ',\n' + json.dumps(mark, separators=(',', ':')) + text[at:])
    path = PACK / f'animations/{name}.animation.json'
    a = json.loads(path.read_text())
    for clip, sounds in current.items():
        listed = a['animations'][clip].setdefault('sound_effects', {})
        for t, sound in sounds.items():
            while f'{t:.4f}' in listed:
                t += .001
            listed[f'{t:.4f}'] = {'effect': f'egsf:thunder/{sound}'}
        a['animations'][clip]['sound_effects'] = dict(sorted(listed.items(), key=lambda k: float(k[0])))
    era.save(f'animations/{name}.animation.json', json.dumps(a, separators=(',', ':')) + '\n')


def icon(name, extra=None):
    """The slot picture and the outline beside the ammo count, from the finished
    model. extra: an attachment on it, and where its zero goes."""
    gun = preview_gun.Gun(PACK / f'geo_models/gun/{name}_geo.json', PACK / f'textures/gun/uv/{name}.png', None, ('mag_extended', 'sight_folded', 'fx_', 'tube'))
    if extra:
        gun = Both(gun, preview_gun.Gun(PACK / f'geo_models/attachment/{extra[0]}_geo.json', PACK / f'textures/attachment/uv/{extra[0]}.png', None, ('division', 'scope_view')), extra[1])
    dark, white = (np.array(gun.outside(90, 0, (1500, 700), back=(v,) * 3)).astype(float) for v in (0, 255))
    era.pictures(name, SimpleNamespace(art=dark, gun=(white - dark).max(-1) < 128))


def scope_icon(name):
    """The slot picture of the scope by itself."""
    alone = preview_gun.Gun(PACK / f'geo_models/attachment/{name}_geo.json', PACK / f'textures/attachment/uv/{name}.png', None, ('division', 'scope_view'))
    dark, white = (np.array(alone.outside(90, 0, (900, 400), back=(v,) * 3)).astype(float) for v in (0, 255))
    d = SimpleNamespace(art=dark, gun=(white - dark).max(-1) < 128, inside=lambda area: np.ones(dark.shape[:2], bool))
    era.picture(name, d, None)


class Both(preview_gun.Gun):
    """A gun with an attachment on it, to look at."""

    def __init__(self, gun, other, zero):
        self.gun, self.other, self.zero = gun, other, np.array([0, *zero])
        self.bones = gun.bones
        h, w = max(gun.skin.shape[0], other.skin.shape[0]), gun.skin.shape[1]
        self.skin = np.zeros((h, w + other.skin.shape[1], 4), 'uint8')
        self.skin[:gun.skin.shape[0], :w], self.skin[:other.skin.shape[0], w:] = gun.skin, other.skin
        self.shift = w

    def pose(self, layers, arms):
        more = [(p + self.zero, uv + [self.shift, 0], light, arm) for p, uv, light, arm in self.other.pose((), False)]
        return self.gun.pose(layers, arms) + more


GUNS = {
    'thunder_assault': {'build': assault, 'from': 'scarhahaha', 'machine': 'hk416', 'times': {}, 'drop': [f'camfix{n or ""}' for n in (0, 2, 3, 4, 5, 6, 7, 8, 9)] + [f'hi{n}' for n in range(1, 11)], 'light': loops(5, len(COILS), False),
                        'current': {'draw': {.12: 'wake'}, 'reload_empty': {.37: 'mag_out', 1.47: 'mag_in', 2.46: 'bolt'}, 'reload_tactical': {.86: 'mag_out', 1.52: 'mag_in'}}},
    'thunder_marksman': {'build': marksman, 'from': 'hk417', 'machine': 'hk416', 'times': {'reload_empty': 4.0, 'reload_tactical': 3.4, 'draw': 1.2, 'put_away': .8},
                         'drop': ['new', 'shoot020325', 'idle_final', 'idle2', 'animation.unknown.new3', 'shoot_start', 'shoot_up', 'shoot_up_left', 'shoot_left', 'shoot_down_left', 'shoot_down', 'shoot_down_right', 'shoot_right', 'shoot_up_right'],
                         'light': loops(4, 3, True),
                         'current': {'draw': {.16: 'wake'}, 'reload_empty': {.48: 'mag_out', 1.73: 'mag_in', 3.05: 'bolt'}, 'reload_tactical': {.93: 'mag_out', 1.95: 'mag_in'}}}}


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    read = lambda p: jar.read(DAFFA + p).decode('utf-8-sig')
    currents()
    for name in sys.argv[2:] or GUNS:
        gun = GUNS[name]
        bare = json.loads(read(f"geo_models/gun/{gun['from']}_geo.json"))
        for b in bare['minecraft:geometry'][0]['bones']:         # TaCZ hides <type>_default once that slot is filled
            for key in ('name', 'parent'):
                if b.get(key) == 'stock':
                    b[key] = 'stock_default'
                    b.pop('rotation', None)             # its own boxes leaned back against it
        for fine in (False, True):
            k, how = gun['build'](fine)
            era.model(name, json.dumps(bare), k, **how, far=not fine)
        era.animation(name, read(f"animations/{gun['from']}.animation.json"), gun['times'], gun['drop'], gun['light'])
        era.lua(name, read(f"scripts/{gun['machine']}_state_machine.lua"))
        finish(name, k.body, gun['current'])
        extra = None
        if name == 'thunder_marksman':
            zero = how['moved']['scope_pos']
            for fine in (False, True):
                k, _, bones = scope(fine)
                era.attachment('thunder_marksman_scope', k, zero, bones, far=not fine)
            extra = 'thunder_marksman_scope', zero
            scope_icon(extra[0])
        icon(name, extra)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main()
