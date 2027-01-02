"""弧矢 (egsf:hushi), the Gunner's laser gun of Chapter 7: one gun, a rifle and a marksman's rifle.

Plan: hushi_a_v3.webp and its views from above and from the front (rena; picked by the Project Maintainer 2027-01-02).
Coordinates are pixels of the side view, its upper gun, muzzle to the right.

What moves, and only that (kubejs/client_scripts/eg_hushi.js moves it, with the numbers this script writes):
- two wings, one shape: the second is the first turned half round the barrel. Shut they lie along its sides, open
  they stand out to the upper right and the lower left, so the line of sight stays free.
- the barrel, three pieces one inside the other. TRAVEL is one and a half times the drawing's (Project Maintainer,
  2027-01-02). Every piece keeps a part of itself in the one behind, see check().

Bones: <piece>, <piece>_shine (the white alloy, where the light runs: eg_thunder_glint.js), <piece>_illuminated, and
fx_line_*: threads that hang round the gun, nearly clear; the light that runs along them is drawn by the same script.
Skeleton, hands and clips are those of Daffa's Arsenal hk417 (CC BY-NC 4.0), as in build_era_guns.py.

    python3 scripts/art/build_hushi_gun.py <daffas_arsenal jar> <folder for the pictures>
"""
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

import era_gun as era
import gun_parts
from build_era_guns import DAFFA, reticle
from gun_mesh import Gun, flat, spark, turned
from gun_parts import LEVEL, Parts, ribbon, tone
import preview_gun

NAME = 'hushi'
WIDE, HIGH, UNIT, AXIS, SIGHT = 1536, 420, 29., 235, 122
Y = 13.1                                          # the line of the barrel in the model
AT = (WIDE - 480, AXIS, 4.5, Y)                   # the grip
TRAVEL = {'hs_tube_1': 5.5, 'hs_tube_2': 13., 'hs_muzzle': 20.}
HINGE = np.array([1.24, Y + .1, 4.5 - (914 - 480) / UNIT])         # on the gold ring between the teeth
TILT, ROLL, SLIDE = 27., 45., 1.45
BODY = 'hk416d'
MOVING = 'hs_tube_1', 'hs_tube_2', 'hs_muzzle', 'hs_wing_r', 'hs_wing_l'

# Pearl titanium (kept for this gun: Project Maintainer, 2026-12-31): whiter and sharper than silver, blue and violet only in small places.
PEARL = np.array([(44, 42, 78), (98, 98, 142), (150, 152, 186), (198, 202, 222), (250, 251, 255)], float)        # not brighter: light that runs over white is not seen
GOLD = np.array([(92, 56, 24), (172, 116, 46), (236, 184, 88), (255, 240, 190)], float)
TINTS = np.array([(128, 112, 250), (92, 176, 255), (196, 130, 246)], float)


def ramp(of, t):
    v = np.clip(t, 0, 1) * (len(of) - 1)
    low = np.minimum(np.asarray(v).astype(int), len(of) - 2)
    part = (v - low)[..., None]
    return of[low] * (1 - part) + of[low + 1] * part


def finish(material, t, x, y):
    """Few wide bands of light across the whole gun, no scratches."""
    if material not in ('silver', 'gold'):
        return tone(material, t)
    run = (np.asarray(x, float) * .8 + np.asarray(y, float) * 1.5) / 330
    t = np.asarray(t, float) + .2 * np.exp(-(((run % 1) - .5) / .1) ** 2) - .1 * np.exp(-(((run % 1) - .72) / .07) ** 2)
    if material == 'gold':
        return ramp(GOLD, t + .06)
    c = ramp(PEARL, t + .04)
    film = (run * 2.3 + .2) % 3
    k = film.astype(int) % 3
    much = .42 * np.exp(-(((film % 1) - .5) / .13) ** 2) * np.clip(1.25 - t, .25, 1)
    return c * (1 - much[..., None]) + TINTS[k] * much[..., None]


def m(*points):
    """The tools want the muzzle on the left."""
    return [(WIDE - x, y, *more) for x, y, *more in points]


class Lean(Parts):
    """Curves of fewer pieces: this gun has many of them. The white alloy goes into a bone of its own."""

    def slab(self, material, half, slant, *outline, bone=None, **more):
        if material == 'silver' and bone is None:
            bone = self.kit.body + '_shine'
        super().slab(material, half, slant, *outline, bone=bone, **more)

    def band(self, material, half, slant, *points, **more):
        self.slab(material, half, slant, ribbon(points, (3 if len(points) > 3 else 4) if self.fine else 2), **more)

    def dye(self, material, t, x, y, fade=None):
        return finish(material, t, x, y)

    def tube(self, material, y, *rings, bone=None, sides=10, alpha=255):
        def paint(edge, along, angle, up):
            t = LEVEL[material] + .36 * np.cos(up) + .14 * (edge < .05) * (up < 1.7)
            return finish(material, t, 1056 + (np.asarray(along) - 4.5) * UNIT, np.full(np.shape(along), y + 30 * up))
        bone = bone or self.kit.body + ('_shine' if material == 'silver' else '')
        turned(self.g, bone, self.g.point(0, y)[0], [(self.g.point(x, y)[1], r) for x, r in rings], sides if self.fine else max(6, sides // 2), paint, alpha)


class Plan:
    """In place of a drawing: every colour here comes from the materials."""
    art = np.full((HIGH, WIDE, 3), 128.)
    gun = np.ones((HIGH, WIDE), bool)

    def inside(self, polygon):
        return np.zeros((HIGH, WIDE), bool)


class Kit:
    mags = 'magazine'

    def __init__(self, body, fine=True, g=None):
        self.body, self.fine, self.g = body, fine, g or Gun(Plan(), UNIT, AT, 2)

    def piece(self, bone):
        return Kit(bone, self.fine, self.g)


def feather(p, material, half, base, tip, wide, bend=0, low=0, slant=(7, .2), bone=None):
    """A long leaf from base to tip, widest near its root. bend: how far its middle hangs aside, in pixels."""
    a, b = np.array(base, float), np.array(tip, float)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.array([-d[1], d[0]])
    line = []
    for t, w in ((0, .55), (.28, 1), (.62, .7), (.88, .24), (1, .02)):
        line.append((*(a + (b - a) * t + side * bend * 4 * t * (1 - t)), wide * w))
    p.band(material, half, slant, *m(*line), low=low, bone=bone)


def body(kit):
    p = Lean(kit)
    slab = lambda material, half, slant, *o, **k: p.slab(material, half, slant, *m(*o), **k)
    band = lambda material, half, slant, *o, **k: p.band(material, half, slant, *m(*o), **k)
    glow = kit.body + '_illuminated'
    # the stock: a frame round the guild's star, and two arms to the receiver
    slab('navy', .42, (5, .08), (98, 222), (165, 202), (205, 232), (262, 262), (205, 296), (172, 332), (104, 340), (116, 280))
    band('gold', .72, (6, .16), (84, 214, 7), (106, 245, 8), (112, 280, 8), (104, 315, 8), (86, 352, 7))
    band('gold', .7, (6, .16), (82, 350, 7), (130, 342, 7), (178, 356, 8))
    band('silver', .78, (7, .2), (98, 214, 8), (132, 198, 11), (168, 190, 12), (200, 212, 14), (240, 231, 15), (285, 229, 16), (330, 212, 17), (380, 199, 17), (430, 203, 17), (480, 217, 17), (530, 228, 16), (600, 230, 14), (680, 226, 8))
    band('gold', .84, (4, .14), (84, 212, 5), (125, 190, 5), (168, 180, 5), (186, 196, 3))
    band('gold', .7, (5, .14), (170, 208, 4), (205, 233, 5), (245, 249, 5), (290, 247, 5), (335, 229, 5), (385, 216, 5), (435, 220, 5), (485, 234, 5), (535, 245, 5), (605, 247, 5))
    band('silver', .58, (5, .15), (172, 346, 9), (200, 318, 9), (240, 294, 8), (290, 280, 7), (340, 279, 8), (362, 262, 8), (400, 248, 6), (440, 249, 6), (486, 268, 6))
    band('gold', .64, (4, .12), (178, 360, 6), (205, 328, 5), (245, 303, 5), (295, 289, 5), (352, 290, 5), (372, 270, 4), (405, 257, 3))
    band('cyan', .2, (4, .06), (205, 262, 4), (265, 256, 5), (320, 262, 6), (365, 240, 7), (410, 230, 6), (455, 243, 5), (490, 262, 3), bone=glow)
    star = [(158, 212), (169, 255), (204, 266), (169, 277), (158, 324), (147, 277), (116, 266), (147, 255)]
    p.star(m(*star), m((158, 266))[0], .5, .2)
    # feathers down the back: fewer and larger than drawn
    for base, tip, wide, half in (((345, 206), (258, 200), 11, .5), ((392, 196), (296, 180), 12, .58), ((440, 198), (340, 162), 13, .66), ((492, 212), (388, 156), 13, .74)):
        feather(p, 'silver', half, base, tip, wide, 5)
    # grip, trigger, magazine
    slab('navy', .7, (6, .2), (462, 236), (560, 244), (545, 268), (522, 284), (502, 322), (498, 352), (470, 356), (478, 320), (492, 276))
    slab('silver', .62, (7, .18), (470, 244), (500, 262), (496, 292), (478, 322), (470, 356), (438, 350), (452, 312), (480, 276))
    band('gold', .78, (5, .16), (428, 353, 7), (465, 357, 7), (510, 377, 7))
    band('gold', .32, (4, .1), (545, 250, 4), (547, 276, 4), (560, 289, 4), (600, 289, 4), (614, 272, 4), (614, 250, 4))
    band('gold', .16, (3, .05), (564, 250, 4), (564, 266, 4), (573, 279, 2))
    # receiver, hollow in front for the barrel
    slab('navy', 1.0, (9, .3), (470, 222), (540, 190), (690, 184), (770, 196), (778, 262), (735, 270), (640, 272), (540, 258), (470, 242))
    band('gold', 1.06, (5, .16), (488, 205, 3), (525, 186, 5), (575, 178, 6), (640, 180, 6), (700, 190, 4), low=.78)
    band('cyan', 1.04, (4, .05), (500, 219, 2), (540, 213, 5), (585, 202, 2), low=.9, bone=glow)
    # the mane, in layers: the nearer to the head the further out
    for half, feathers in (
            (1.18, (((690, 212), (535, 226), 15, -6), ((700, 196), (600, 184), 11, 3))),
            (1.34, (((735, 222), (583, 258), 18, -10), ((735, 206), (628, 188), 13, 4))),
            (1.5, (((765, 238), (645, 264), 15, -8), ((760, 214), (655, 216), 13, 2))),
            (1.64, (((790, 246), (692, 280), 14, -8), ((780, 226), (698, 232), 11, 1)))):
        for base, tip, wide, bend in feathers:
            feather(p, 'silver', half, base, tip, wide, bend, low=max(0, half - .55), slant=(8, .24))
    # The head, larger than drawn: its jaws have to go round a barrel. up, down: pixels away from the line of the barrel.
    up = lambda *o: [(x, y - 12, *r) for x, y, *r in o]
    down = lambda *o: [(x, y + 8, *r) for x, y, *r in o]
    slab('silver', 1.3, (16, .6), *up((712, 210), (736, 190), (776, 180), (812, 184), (834, 198), (836, 214), (806, 222), (760, 226), (724, 226)))      # skull
    slab('silver', 1.02, (11, .42), *up((800, 190), (838, 192), (872, 200), (896, 210), (903, 222), (895, 233), (868, 230), (830, 226), (796, 228)))    # snout
    slab('silver', 1.12, (6, .2), *up((866, 198), (884, 198), (900, 212), (892, 220), (872, 212)))                                                      # nose
    band('navy', 1.16, (3, .05), *up((880, 210, 1), (888, 210, 3), (894, 214, 1)), low=.9)
    slab('silver', 1.5, (8, .34), *up((742, 192), (790, 186), (826, 196), (838, 205), (806, 203), (768, 208)), low=.8)                                   # brow
    band('cyan', 1.48, (2, .06), *up((784, 211, 2), (804, 213, 7), (828, 208, 2)), low=.9, bone=glow)
    slab('silver', 1.34, (9, .36), *down((716, 232), (752, 238), (776, 246), (770, 262), (736, 262), (712, 250)))                                        # cheek
    slab('silver', .98, (9, .36), *down((752, 246), (790, 250), (824, 262), (858, 268), (874, 262), (878, 272), (858, 288), (832, 290), (796, 280), (760, 268)))   # lower jaw
    feather(p, 'silver', .7, down((846, 282))[0], down((812, 312))[0], 10, 4)                                                                           # beard
    feather(p, 'gold', .5, down((800, 276))[0], down((776, 302))[0], 7, 3)
    for x, y, long in ((884, 218, 25), (862, 216, 15), (842, 214, 14), (822, 212, 13)):
        slab('silver', 1.0, (1, .03), (x - 7, y - 5), (x + 7, y - 5), (x + 2, y + long), low=.64)
    for x, y, long in ((866, 272, 22), (844, 273, 14), (824, 270, 13)):
        slab('silver', .94, (1, .03), (x - 7, y + 5), (x + 7, y + 5), (x + 2, y - long), low=.6)
    for base, tip, wide, half in (((752, 244), (700, 262), 9, 1.44), ((764, 262), (722, 292), 10, 1.3)):
        feather(p, 'silver', half, base, tip, wide, -4, low=.8)
    slab('dark', .6, (6, .1), (770, 196), (806, 204), (806, 274), (770, 262))                # the throat
    # horns: they lean out and pass the sight on both sides
    horn = lambda half, *line: p.band('gold', half, (5, .2), *m(*line), low=half - .55, fold=(26, 1.0, Y + 1.6))
    horn(1.35, (776, 178, 10), (734, 164, 10), (690, 146, 8), (656, 128, 5), (634, 110, 1))
    horn(1.6, (806, 180, 6), (776, 168, 7), (744, 152, 5), (716, 132, 1))
    p.build()
    p.tube('gold', AXIS, *m((888, .9), (890, 1.06), (904, 1.06), (910, 1.2), (924, 1.2), (927, .92)), sides=12)       # the ring it bites on: the wings hang here
    band_on = Lean(kit)
    band_on.slab('gold', .34, (4, .1), *m((574, 160), (610, 160), (604, 172), (618, 190), (566, 190), (582, 172)))
    band_on.build()


def magazine(kit):
    p = Lean(kit)
    slab = lambda material, half, slant, *o, **k: p.slab(material, half, slant, *m(*o), **k)
    band = lambda material, half, slant, *o, **k: p.band(material, half, slant, *m(*o), **k)
    glow = kit.body + '_illuminated'
    slab('navy', .6, (5, .12), (632, 262), (734, 258), (770, 352), (668, 380))
    band('gold', .76, (6, .16), (640, 268, 8), (652, 318, 8), (672, 376, 8))
    band('gold', .7, (4, .12), (738, 268, 5), (754, 312, 5), (769, 354, 5))
    band('gold', .84, (6, .18), (662, 379, 8), (716, 369, 8), (772, 354, 7))
    for line in (((678, 288, 3), (702, 299, 6), (728, 306, 3)), ((682, 309, 3), (708, 320, 6), (736, 326, 3)), ((690, 331, 3), (714, 341, 6), (744, 345, 3))):
        band('cyan', .66, (1, .04), *line, low=.5, bone=glow)
    p.build()


def tubes(kit, n):
    """One piece of the barrel: a round tube, a gold ring at its front, a rail of light on both sides and ribs over it."""
    long, r = {1: (12, .84), 2: (10, .66)}[n]
    p, front = Lean(kit), 945
    back = front - long * UNIT
    p.tube('silver', AXIS, *m((front - 3, r), (back, r)), sides=12)
    p.tube('gold', AXIS, *m((front, r - .18), (front, r + .1), (front - 14, r + .1), (front - 17, r)), sides=12)
    p.tube('dark', AXIS, *m((front, r - .18), (back, r - .18)), sides=12)
    reach = (TRAVEL['hs_tube_1'] if n == 1 else TRAVEL['hs_tube_2'] - TRAVEL['hs_tube_1']) * UNIT      # what comes out of the piece behind
    p.band('cyan', r + .03, (2, .03), *m((front - 24, AXIS, 3.4), (front - reach, AXIS, 3.4)), low=r - .2, bone=kit.body + '_illuminated')
    for k in (.38, .7):
        x = front - reach * k
        p.slab('navy', r + .08, (2, .04), *m((x - 4, AXIS - 11), (x + 4, AXIS - 11), (x + 4, AXIS + 11), (x - 4, AXIS + 11)), low=r - .25)
    p.build()


def muzzle(kit):
    p = Lean(kit)
    slab = lambda material, half, slant, *o, **k: p.slab(material, half, slant, *m(*o), **k)
    band = lambda material, half, slant, *o, **k: p.band(material, half, slant, *m(*o), **k)
    glow = kit.body + '_illuminated'
    slab('navy', .62, (8, .22), (958, 214), (1150, 212), (1172, 222), (1172, 250), (1150, 258), (958, 256))
    band('silver', .78, (6, .2), (958, 214, 8), (990, 212, 10), (1030, 222, 8), (1070, 220, 8), (1110, 213, 8), (1160, 216, 7), low=.3)
    band('silver', .78, (6, .2), (958, 256, 8), (990, 258, 10), (1020, 250, 9), (1055, 240, 7), (1085, 246, 6), (1120, 256, 7), (1160, 254, 7), low=.3)
    band('cyan', .7, (4, .05), (1060, 232, 1), (1095, 231, 6), (1140, 234, 1), low=.5, bone=glow)
    band('cyan', .7, (4, .05), (975, 235, 1), (1000, 236, 6), (1030, 236, 1), low=.5, bone=glow)
    for y0, y1, y2 in ((209, 211, 222), (261, 259, 248)):
        band('gold', .5, (5, .16), (1140, y0, 6), (1185, y1, 7), (1234, y2, 5))
    slab('gold', .9, (6, .2), (1158, 224), (1180, 230), (1232, 231), (1232, 239), (1180, 240), (1158, 246), low=.3)
    band('cyan', .51, (2, .03), (940, AXIS, 2.6), (945 - (TRAVEL['hs_muzzle'] - TRAVEL['hs_tube_2']) * UNIT, AXIS, 2.6), low=.3, bone=glow)
    p.build()
    p.tube('gold', AXIS, *m((940, .5), (942, .88), (958, .88), (962, .7)), sides=12)
    p.tube('steel', AXIS, *m((950, .48), (950 - 9 * UNIT, .48)), sides=12)
    p.tube('dark', AXIS, *m((950 - 9 * UNIT, .48), (950 - 9 * UNIT, 0)), sides=12)
    p.tube('gold', AXIS, *m((1196, .4), (1196, .62), (1206, .62), (1206, .4)), sides=12)
    p.tube('cyan', AXIS, *m((1224, 0), (1222, .3), (1160, .3)), bone=glow, sides=8)


def wing(kit):
    """Seen from its own side, shut. Built flat in the middle; wing_at() puts it where it belongs."""
    p = Lean(kit)
    short = lambda *o: m(*((900 + (x - 846) * .885, y, *more) for x, y, *more in o))      # from behind the snout in the drawing to before it
    slab = lambda material, half, slant, *o, **k: p.slab(material, half, slant, *short(*o), **k)
    band = lambda material, half, slant, *o, **k: p.band(material, half, slant, *short(*o), **k)
    glow = kit.body + '_illuminated'
    slab('navy', .1, (4, .03), (862, 222), (930, 200), (1030, 190), (1110, 200), (1180, 226), (1110, 236), (1052, 262), (960, 252), (862, 254))
    band('gold', .22, (5, .1), (850, 222, 5), (884, 204, 6), (940, 192, 6), (1020, 184, 6), (1090, 190, 6), (1150, 208, 5), (1214, 236, 1))
    band('silver', .28, (8, .14), (852, 236, 10), (900, 220, 15), (960, 206, 12), (1030, 197, 9), (1100, 201, 7), (1160, 217, 2))
    band('cyan', .16, (5, .04), (925, 236, 2), (980, 228, 9), (1050, 217, 11), (1110, 214, 6), (1160, 222, 1), bone=glow)
    band('silver', .24, (6, .12), (852, 250, 7), (910, 248, 8), (970, 245, 7), (1020, 250, 9), (1052, 262, 5))
    band('gold', .24, (5, .1), (1050, 266, 5), (1072, 246, 5), (1110, 232, 5), (1160, 226, 3), (1206, 234, 1))
    band('gold', .2, (4, .08), (850, 262, 4), (910, 260, 4), (970, 256, 4), (1020, 263, 4), (1054, 272, 3))
    p.build()
    p.tube('gold', AXIS - 3, *short((846, .1), (848, .28), (876, .28), (878, .1)), sides=10)


def turn(axis, degrees):
    x, y, z = np.array(axis, float) / np.linalg.norm(axis)
    a = math.radians(degrees)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def wing_at(t):
    """Matrix and shift of the first wing, 0 shut to 1 open. It rolls until its flat side looks along the way it
    opens, swings out in its own plane, and slides outwards so that its root clears the barrel."""
    roll = turn((0, 0, 1), -ROLL * t)
    way = np.array([math.sin(math.radians(ROLL)), math.cos(math.radians(ROLL)), 0])
    swing = turn(np.cross((0, 0, -1), way), TILT * t)
    r = swing @ roll
    home = HINGE - np.array([0, Y + .1, HINGE[2]])            # from the middle, where it is built, to its side
    return r, home + way * SLIDE * min(1, t * 2.2) + np.array([0, Y + .1, HINGE[2]]) - r @ np.array([0, Y + .1, HINGE[2]])


def half_round(r, s):
    """The other wing: the same, turned half round the barrel."""
    h, c = np.diag([-1., -1, 1]), np.array([0, Y, 0])
    return h @ r, h @ (s - c) + c


def ease(t, a, b):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def places(t):
    """Where every piece is, 0 rifle to 1 marksman: first the wings, then the barrel, the foremost piece first."""
    w = wing_at(ease(t, 0, .45))
    out = {BODY: (np.eye(3), np.zeros(3)), 'hs_wing_r': w, 'hs_wing_l': half_round(*w)}
    far = TRAVEL['hs_muzzle'] * ease(t, .25, 1)
    for name, most in TRAVEL.items():
        held = TRAVEL['hs_muzzle'] - most                      # the piece in front pulls it along
        out[name] = (np.eye(3), np.array([0, 0, -max(0, far - held) if name != 'hs_muzzle' else -far]))
    return out


def sight(fine):
    """Its own scope, an attachment as on 天衡: only a fitted one can change its power."""
    k = Kit('scope_body', fine)
    p = Lean(k)
    tube = lambda material, *rings, **more: p.tube(material, SIGHT, *m(*rings), **more)
    tube('silver', (470, 1.05), (492, .8), (530, .6), (560, .56), (700, .56), (744, .68), (786, 1.0), (826, 1.28), sides=12, bone='scope_body')
    tube('gold', (824, 1.24), (826, 1.44), (850, 1.44), (853, 1.28), sides=12)
    tube('gold', (556, .6), (558, .68), (566, .68), (568, .6), sides=12)
    tube('gold', (577, .6), (579, .8), (605, .8), (607, .6), sides=12)
    tube('cyan', (852, 1.27), (853, 0), bone='lens_illuminated', sides=12)
    tube('gold', (474, 1.0), (474, 1.16), (452, 1.16), (448, 1.0), (456, .96), sides=24 if fine else 12, bone='ocular_ring')
    if fine:                                            # the dark inside of the eyepiece
        y, z = k.g.point(*m((455, SIGHT))[0])
        spoke = [np.array([np.sin(b), np.cos(b), 0]) for b in np.arange(50) * np.pi / 24]
        for n, (a, b) in enumerate(zip(spoke, spoke[2:])):
            c = np.array([0, y, z + .03 * (n % 2)])
            flat(k.g, 'ocular_ring', [c + a * .9, c + b * .9, c + b * 1.08, c + a * 1.08], (0, 0, 1), lambda e, s, t: np.ones(e.shape + (3,)) * np.array([16, 18, 34]), 64)
    p.slab('gold', .36, (4, .1), *m((572, 138), (612, 138), (606, 162), (610, 168), (574, 168), (578, 162)))
    feather(p, 'silver', .74, (618, 101), (694, 93), 9, -4, low=.3, bone='scope_body')
    p.build()
    y, back = k.g.point(*m((456, SIGHT))[0])
    eye, far = reticle(k.g, y, back, .91, fine, (150, 240, 246), (10, 12, 26))
    middle = k.g.point(*m((590, SIGHT))[0])[1]
    bones = {'scope_body': (None, y, middle), 'lens_illuminated': ('scope_body', y, middle), 'ocular_ring': (None, y, back), 'ocular': (None, y, back),
             'division': (None, y, far), 'division_illuminated': ('division', y, far), 'scope_view': (None, y, eye)}
    return k, k.g.point(*m((590, 168))[0]), bones


def spot(g, bone, at, size, colour):
    """A small cross of light, seen from both sides."""
    art = spark(24)
    tint = np.array(colour, float)
    patch = np.dstack([tint + (255 - tint) * np.clip(art * 1.6 - .6, 0, 1)[..., None], art * 255])
    for side in (1, -1):
        g.facet(bone, np.array(at) + [side * .02, size, -size], (0, 0, 2 * size), (0, -2 * size, 0), (side, 0, 0), patch)


def threads(kit):
    """Lines of light round the gun, as in the drawing: each a narrow strip along a turn round it, clear towards its ends."""
    g = kit.g
    at = lambda x: 4.5 - (x - 480) / UNIT
    # Three bones in all, each costs time in every frame: what stays, what goes when the wings open, what comes with the barrel.
    lines = [('fx_line_a', at(150), at(430), 1.5, 2.6, 190, -20, Y + .3), ('fx_line_a', at(120), at(400), 1.5, 2.4, 20, 230, Y - .8), ('fx_line_a', at(470), at(860), 2.2, 2.6, 150, 400, Y + .2),
             ('fx_line_d', at(900), at(1200), 2.0, 2.3, -30, 300, Y), ('fx_line_d', at(900), at(1215), 2.1, 2.2, 150, 480, Y), ('fx_coil_a', -10.6, -30.6, 1.35, 1.35, 0, 760, Y), ('fx_coil_a', -10.6, -30.6, 1.35, 1.35, 180, 940, Y)]
    for bone, z0, z1, rx, ry, a0, a1, y in lines:
        n = (40 if bone.startswith('fx_coil') else 26) if kit.fine else 24 if bone.startswith('fx_coil') else 12
        s = np.linspace(0, 1, n + 1)
        a = np.radians(a0 + (a1 - a0) * s)
        swell = 1 if bone.startswith('fx_coil') else .55 + .45 * np.sin(np.pi * s)
        p = np.stack([np.cos(a) * rx * swell, y + np.sin(a) * ry * swell, z0 + (z1 - z0) * s], 1)
        for k in range(n):
            along = p[k + 1] - p[k]
            out = np.array([np.cos(a[k]), np.sin(a[k]), 0])
            side = np.cross(along, out)
            side *= (.07 + .11 * np.sin(np.pi * s[k])) * (1 if kit.fine else 1.7) / np.linalg.norm(side)      # from outside a thin one is less than a pixel
            clear = int(30 + 225 * np.sin(np.pi * (k + .5) / n))
            for way in (1, -1):                             # from behind as well: the far half of a turn
                g.facet(bone + '_illuminated', p[k] - side, along, side * 2, out * way, np.array([[[120, 240, 246, clear]]]))
        for k in () if bone.startswith('fx_coil') else (n // 4, n * 2 // 3):                # golden sparks on the way
            spot(g, bone + '_illuminated', p[k], .6 if kit.fine else .9, (255, 222, 140))
    return {'fx_line_a': (Y, 0), 'fx_line_d': (Y, -12), 'fx_coil_a': (Y, -10.6)}


STARS = ((158, 266, 2.6), (1232, 235, 2.2), (838, 235, 1.8))


def sparks(kit):
    """A cross of light on the guild's star, in the dragon's mouth and before the muzzle; era_gun.moves() lets them swell."""
    art = spark()
    tint = np.array([[255, 226, 150], [255, 226, 150], [140, 244, 250]], float)
    out = {}
    for n, (x, y, size) in enumerate(STARS):
        py, pz = kit.g.point(*m((x, y))[0])
        patch = np.dstack([np.ones(art.shape + (3,)) * (tint[n] + (255 - tint[n]) * np.clip(art * 1.6 - .6, 0, 1)[..., None]), art * 255])
        for side in (1, -1):
            o = np.array([side * (.95 if n == 0 else 1.3 if n == 2 else .05), py + size, pz - size])
            kit.g.facet(f'fx_star_{n}_illuminated', o, (0, 0, 2 * size), (0, -2 * size, 0), (side, 0, 0), patch)
        out[f'fx_star_{n}'] = (py, pz)
    return out


def whole(fine):
    kit = Kit(BODY, fine)
    body(kit)
    magazine(kit.piece('mag_standard'))
    for n in (1, 2):
        tubes(kit.piece(f'hs_tube_{n}'), n)
    muzzle(kit.piece('hs_muzzle'))
    for bone, side in (('hs_wing_r', 1), ('hs_wing_l', -1)):
        kit.g.turn = None if side > 0 else (np.diag([-1., -1, 1]), np.array([0, Y, 0]))
        wing(kit.piece(bone))
        kit.g.turn = None
        for name, cubes in kit.g.bones.items():
            if name.startswith(bone):
                for c in cubes:
                    c['origin'][0] = round(c['origin'][0] + side * HINGE[0], 4)
                    if 'pivot' in c:
                        c['pivot'][0] = round(c['pivot'][0] + side * HINGE[0], 4)
    fx = {bone: (HINGE[1], HINGE[2]) for bone in MOVING}
    fx.update(threads(kit))
    fx.update(sparks(kit))
    place = lambda x, y: kit.g.point(*m((x, y))[0])
    y, z = place(590, 168)
    moved = {'scope_pos': (y, z), 'muzzle_pos': place(1235, AXIS), 'muzzle_flash': place(1250, AXIS), 'laser_pos': place(900, 260), 'grip_pos': place(820, 290), 'stock_pos': place(440, 230), 'shell': place(560, 200),
             'iron_view': (place(0, SIGHT)[0], 9.)}
    return kit, dict(moved=moved, fx=fx)


def ordered(far):
    """What era_gun.model() cannot know: the shining bones hang on their pieces, the hook stands before what it moves,
    the flash goes with the muzzle."""
    path = era.PACK / f"geo_models/gun/{NAME}{'_lod' if far else ''}_geo.json"
    g = json.loads(path.read_text())
    shape = g['minecraft:geometry'][0]
    bones = {b['name']: b for b in shape['bones']}
    for name in list(bones):
        if name.endswith('_shine'):
            bones[name].update(parent=name[:-6], pivot=bones[name[:-6]]['pivot'])
    bones['hs_hook'] = {'name': 'hs_hook', 'parent': BODY, 'pivot': bones[BODY]['pivot']}
    bones['egsf_glint'] = {'name': 'egsf_glint', 'parent': BODY, 'pivot': bones[BODY]['pivot']}
    for name in ('muzzle_pos', 'muzzle_flash', 'fx_star_1'):
        if name in bones:
            bones[name]['parent'] = 'hs_muzzle'
    bones['idle_view']['pivot'] = [5.9, 19.9, 12.5]          # its sight is large: further back than 天衡
    clear = lambda n: n.startswith('fx_')
    first = ['hs_hook'] + [n for n in bones if n.startswith('hs_') and n != 'hs_hook'] + [n for n in bones if n.endswith('_shine') and not n.startswith('hs_')]
    order, done = [], set()

    def put(name):
        if name in done:
            return
        if bones[name].get('parent'):
            put(bones[name]['parent'])
        done.add(name)
        order.append(bones[name])
    put(BODY)
    for name in first + [n for n in bones if not clear(n)] + [n for n in bones if clear(n)]:
        put(name)
    shape['bones'] = order
    text = json.dumps(g, separators=(',', ':'))
    era.save(f"geo_models/gun/{path.name}", text.replace('{"name"', '\n{"name"') + '\n')


class Whole(preview_gun.Gun):
    """The gun as the game has it, with its pieces where places() puts them."""

    def __init__(self, scope=True):
        load = lambda: preview_gun.Gun(era.PACK / f'geo_models/gun/{NAME}_geo.json', era.PACK / f'textures/gun/uv/{NAME}.png', None)
        self.parts, self.skin = {}, load().skin
        for piece in (BODY,) + MOVING:
            one = load()
            for name, b in one.bones.items():
                up = name
                while up and up not in MOVING:
                    up = one.bones[up].get('parent')
                if (up or BODY) != piece or name.startswith(('fx_coil', 'fx_star', 'sight')):
                    b['cubes'] = []
            self.parts[piece] = [(p * [-1, 1, 1], uv, light) for p, uv, light, _ in one.pose([], False)]
        if scope:
            one = preview_gun.Gun(era.PACK / f'geo_models/attachment/{NAME}_scope_geo.json', era.PACK / f'textures/attachment/uv/{NAME}_scope.png', None)
            for name in ('division', 'division_illuminated', 'ocular'):
                one.bones[name]['cubes'] = []
            y, z = Gun(Plan(), UNIT, AT, 2).point(*m((590, 168))[0])
            down, right = self.skin.shape[0], max(self.skin.shape[1], one.skin.shape[1])
            pad = lambda s: np.pad(s, ((0, 0), (0, right - s.shape[1]), (0, 0)))
            self.skin = np.vstack([pad(self.skin), pad(one.skin)])
            self.parts[BODY] += [(p * [-1, 1, 1] + [0, y, z], uv + [0, down], light) for p, uv, light, _ in one.pose([], False)]

    def view(self, t, yaw, pitch, size, k, middle, back=(34, 38, 48)):
        """Without perspective, k pixels for a unit: pictures that can be compared."""
        a, b = math.radians(yaw), math.radians(pitch)
        look = np.array([[math.cos(a), 0, math.sin(a)], [math.sin(a) * math.sin(b), math.cos(b), -math.cos(a) * math.sin(b)], [-math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]])
        mid = look @ (np.array(middle, float) * [-1, 1, 1])
        out = []
        home = places(0)
        for name, (r, s) in places(t).items():
            r0, s0 = home[name]                             # the model is shut already
            for p, uv, light in self.parts[name]:
                q = ((p - s0) @ r0 @ r.T + s) * [-1, 1, 1] @ look.T - mid
                out.append((np.stack([size[0] / 2 + q[:, 0] * k, size[1] / 2 - q[:, 1] * k, 100 + q[:, 2]], 1), uv, light, None))
        return self.draw(out, size, back, True)


def check(gun):
    """Does a wing run into the barrel on its way? Is every piece of the barrel still held when it is out?"""
    solid = {n: np.array([c for q in gun.parts[n] for c in (*q[0], q[0].mean(0))]) for n in gun.parts}
    worst, home = {}, places(0)
    for t in np.linspace(0, 1, 21):
        at = places(t)
        (r, s), (r0, s0) = at['hs_wing_r'], home['hs_wing_r']
        w = (solid['hs_wing_r'] - s0) @ r0 @ r.T + s
        for name in TRAVEL:
            q = solid[name] + at[name][1]
            for z in np.arange(-44, -9.6, .5):
                near, mine = q[abs(q[:, 2] - z) < .5], w[abs(w[:, 2] - z) < .25]
                if len(near) and len(mine):
                    half, tall = abs(near[:, 0]).max(), abs(near[:, 1] - Y).max()
                    deep = np.minimum(half - abs(mine[:, 0]), tall - abs(mine[:, 1] - Y)).max()
                    if deep > worst.get(name, (-9,))[0]:
                        worst[name] = (round(float(deep), 2), round(float(t), 2), round(float(z), 1))
    print('wing into the barrel (units, when, where; below 0 is free):', worst)
    ends = {n: (round(float(solid[n][:, 2].min() - TRAVEL[n]), 1), round(float(solid[n][:, 2].max() - TRAVEL[n]), 1)) for n in TRAVEL}
    print('barrel out, front and back:', ends)


def main():
    jar, folder = zipfile.ZipFile(sys.argv[1]), Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    read = lambda p: jar.read(DAFFA + p).decode('utf-8-sig')
    bare = read('geo_models/gun/hk417_geo.json')
    era.LAST = era.LAST + ('fx_line', 'fx_coil')
    for fine in (False, True):
        kit, how = whole(fine)
        era.model(NAME, bare, kit, **how, far=not fine)
        ordered(not fine)
        k, zero, bones = sight(fine)
        era.attachment(f'{NAME}_scope', k, zero, bones, far=not fine)
    era.animation(NAME, read('animations/hk417.animation.json'), {'reload_empty': 2.5, 'reload_tactical': 2.0, 'draw': .6, 'put_away': .5},
                  ['new', 'shoot020325', 'idle_final', 'idle2', 'animation.unknown.new3', 'shoot_start', 'shoot_up', 'shoot_up_left', 'shoot_left', 'shoot_down_left', 'shoot_down', 'shoot_down_right', 'shoot_right', 'shoot_up_right'],
                  era.moves(UNIT, (), len(STARS)))
    era.lua(NAME, read('scripts/hk416_state_machine.lua'))
    gun = Whole()
    check(gun)
    back = (255, 0, 255)
    shot = np.array(gun.view(0, 90, 0, (1400, 520), 32, (0, Y, -1.6), back))

    class Seen:
        art, gun = shot, (shot != back).any(-1)
    era.pictures(NAME, Seen)
    rows = [gun.view(t, 90, 0, (1400, 300), 19, (0, Y, -11.5)) for t in (0, 1)] + [gun.view(t, 120, 20, (1400, 420), 20, (0, Y, -10)) for t in (0, 1)]
    page = Image.new('RGB', (1400, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        page.paste(r, (0, y))
        y += r.height
    page.save(folder / 'look.png')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main()
