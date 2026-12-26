"""The Vanguard's transforming weapon, one set of parts in three forms.

Usage, from the repo root (needs Pillow and numpy; run without -I):
  python3 scripts/art/build_triform.py <forms sheet> <crossbow sheet> <tower sheet> <output folder> [--pack]

For looking at the idea before it goes in the game (docs/design/
11_EGSF_Guild_Arsenal.md §2 三變形神兵). --pack also writes it into kubejs/ for
the probe: the Chapter 4 weapons get the three forms as their models, with the
steps of the change as overrides (predicate egsf:form_morph). Probe branch only.

Design: GPT sheet from the Project Maintainer (2026-12-19, not in the repo),
1672x941: sword and tower shield, greatsword, claw spear. Only the sword and
the shield are sampled, the two drawn flat from the front. The other forms are
those same parts moved, plus a pair of spikes and a chain drawn here:
- sword and shield: as drawn;
- greatsword: the four shield plates flip end over end, so the V at the
  shield's foot becomes the point of the blade and its side spikes the wings
  above the guard; the spine fills the middle, the blade slides out on top, and
  the sun sits on the guard;
- claw spear: the spine becomes the shaft, the spiked plates flip back and open
  45 degrees as side hooks, the foot plates close below the sun, and two
  spikes that were folded behind the shield slide out beside the blade.
  (Project Maintainer, 2026-12-19: spikes like the second sheet's, after trying
  inward claws with teeth.)
- chain warglaive (the first extra form, 2026-12-19): held in the middle, one
  blade up and one down in a single bow, after the Project Maintainer's wish for
  Simply Swords' warglaive shape; drawn here. A sickle on a chain came first.
  While it strikes the whole glaive flies out crosswise on its chain (WHIP) and
  the grip stays in the hand.
- banner spear (second extra form, 2026-12-19): hilt, spine, sun and blade in one
  long line with a flag on the shaft. The flag is a row of strips, one unit
  wide, so it can wave: the same model with the strips moved (WAVES).
- scythe (third extra form, 2026-12-19, after a third sheet): the long shaft
  again with the sun at its top, one wide crescent drawn here to the front and a
  short one behind it as the counterweight.
- heavy crossbow (last extra form, 2026-12-20; after the change it is a TaCZ gun
  with this model, build_setting_sun_gun.py): a sheet of its own, 1536x1024,
  front to the left. Its body, one bow arm and the bolt are sampled from that
  sheet; hilt and sun are the shared ones. It is the only form that lies flat in
  the hand, so its display turns over during the change.

- twin swords, 晨曦 and 暮影 (2026-12-20, after a sheet of the Project
  Maintainer's own): drawn by hand after it, on a second texture. Their light
  never changes colour, gold for dawn and violet for dusk; the tier shows in the
  metal and in how much light there is. D, where they begin: moon silver, only
  the core glows. C: gold, the edges glow and a band of light winds around each blade.
  The main hand holds dawn; dusk is an item of its own in the off hand.

Parts are rigid: they only move and turn, so the same data makes both
- stepped vanilla models. A box may turn -45..45 in steps of 22.5 around one
  axis; quarter turns are done by swapping the box's sides, so any multiple of
  22.5 works;
- a .bbmodel with one bone per part and a smooth animation, for Blockbench and
  later GeckoLib.
"""
import json
import math
import os
import sys
import uuid
import numpy as np
from PIL import Image, ImageDraw
import preview_weapon
from weapon_model import CELL, D, cells, rectangles, shrink

S = 21                      # sheet pixels per model unit
SHIELD_C = (193, 468)       # the sheet pixel at model (8, 8)
SWORD_C = (450.5, 547)      # middle of the guard's gem, also at (8, 8)
SWORD_TILT = 4.4            # degrees the sword leans on the sheet
ATLAS = 256
SIDES = ('north', 'south', 'east', 'west', 'up', 'down')

# ---- outlines on the sheet, left half of the shield (the right is its mirror)
UPPER = [(181, 268), (168, 276), (112, 299), (85, 285), (101, 317), (85, 322), (87, 346), (46, 325), (49, 367),
         (62, 376), (57, 393), (59, 428), (72, 441), (73, 496), (95, 515), (103, 503), (181, 503)]
LOWER = [(181, 500), (84, 500), (84, 572), (73, 582), (83, 627), (170, 693), (170, 590), (181, 590)]
SPINE = [(193, 245), (170, 275), (170, 660), (193, 688), (216, 660), (216, 275)]
SUN = [(193, 342), (205, 400), (243, 386), (229, 420), (272, 436), (229, 452), (243, 487), (207, 476), (193, 548),
       (179, 476), (143, 487), (157, 452), (115, 436), (157, 420), (143, 386), (181, 400)]
BLADE = [(475, 230), (500, 290), (486, 480), (498, 505), (478, 528), (425, 528), (412, 500), (427, 478), (441, 287)]
HILT = [(382, 523), (402, 537), (430, 537), (455, 515), (478, 540), (502, 540), (525, 530), (503, 574), (497, 562),
        (478, 562), (466, 583), (463, 586), (458, 660), (460, 675), (468, 680), (466, 702), (437, 727), (412, 702),
        (414, 675), (424, 675), (424, 662), (431, 660), (434, 588), (431, 585), (430, 566), (402, 558), (398, 563)]

# The spikes are drawn here: one long, smooth blade a side, pointing forward, so
# the weapon reads as a trident (after the Project Maintainer's second sheet;
# a second, shorter pair outside made it too busy, 2026-12-19). Left side, in
# units: distance from the middle, height above the hub. The line down its
# middle, from root to tip, and half its width where it is widest. The arm ties
# the root to the hub.
SPIKES = [([(2.4, .8), (3.3, 3), (3.5, 6.5), (2.9, 13.4)], 1.15)]
ARM = [(.6, .9), (1.6, .7), (2.7, 1.1)]


# A few flat colours per material, dark to light. Project Maintainer, 2026-12-19:
# the first version was grey and rough next to Cataclysm's weapons. It had 3185
# colours at a mean saturation of 0.20; theirs use 9 to 26 at 0.4 to 0.7. So the
# sheet only decides which material and which step a texel is.
RAMPS = {
    'dark': [(17, 15, 36), (31, 28, 60), (50, 45, 92), (76, 69, 130)],
    'steel': [(62, 74, 118), (106, 124, 172), (160, 180, 216), (212, 226, 244), (248, 252, 255)],
    'gold': [(98, 42, 22), (170, 86, 26), (232, 146, 36), (255, 204, 78), (255, 244, 180)],
    'energy': [(26, 78, 200), (44, 150, 250), (126, 224, 255), (232, 252, 255)]}


# The guild tier shows in the light, the trim and a tint of the armour; steel and
# shape stay (Project Maintainer, 2026-12-19). The light is the tier's colour in
# server_scripts/eg_guild_tier.js (GT_STYLES). Two colours in 'flow' run along
# the weapon, like the gradient in the A and S names.
TIERS = {
    'F': {'flow': ['#A0A5B1'], 'gold': [(58, 40, 40), (108, 76, 60), (164, 122, 86), (212, 176, 130), (244, 226, 194)],
          'dark': [(18, 18, 30), (34, 35, 54), (56, 58, 82), (86, 90, 120)]},
    'E': {'flow': ['#E06D3B'], 'gold': [(74, 26, 22), (140, 56, 30), (206, 100, 46), (244, 160, 86), (255, 224, 176)],
          'dark': [(26, 14, 24), (46, 26, 40), (74, 42, 56), (108, 64, 76)]},
    'D': {'flow': ['#5CE1E6'], 'gold': [(18, 52, 84), (36, 98, 136), (78, 160, 188), (146, 216, 228), (228, 252, 252)],
          'dark': [(13, 18, 42), (22, 34, 70), (36, 56, 104), (58, 86, 144)]},
    'C': {'flow': ['#FFD166'], 'gold': RAMPS['gold'], 'dark': RAMPS['dark']},
    'B': {'flow': ['#FF4D6D'], 'gold': [(84, 18, 26), (156, 38, 44), (222, 84, 66), (255, 150, 112), (255, 224, 200)],
          'dark': [(24, 11, 26), (46, 20, 42), (76, 32, 58), (112, 50, 78)]},
    'A': {'flow': ['#C77DFF', '#FF70A6'], 'gold': [(60, 24, 96), (114, 48, 160), (176, 90, 220), (222, 154, 250), (250, 226, 255)],
          'dark': [(19, 12, 42), (36, 22, 76), (60, 38, 114), (90, 60, 158)]},
    'S': {'flow': ['#7B2CBF', '#00F5D4', '#FFE66D'], 'gold': [(58, 66, 140), (104, 142, 212), (156, 208, 238), (208, 240, 246), (255, 255, 255)],
          'dark': [(16, 14, 46), (30, 28, 86), (48, 52, 130), (74, 88, 176)]}}
# The lowest tier a form comes in, if its chapter is a late one (Project
# Maintainer, 2026-12-19): 燎原 is forged after the Chapter 5 dragon, which makes
# the player C, and 星焰 in Chapter 6. Lower weapons show that tier.
FLOOR = {'chain_blade': 'C', 'banner_spear': 'C', 'twin': 'D'}
# Forms from the stolen arms have one look of their own and no tiers (Project
# Maintainer, 2026-12-19): charred metal, bone and soul fire, like 叛焰 from the
# same gateway. Not the plain cyan of tier D.
TIERS['SOUL'] = {'flow': ['#1593A6', '#52FAF0'], 'gold': [(40, 33, 32), (82, 70, 64), (134, 119, 106), (192, 178, 158), (238, 231, 214)],
                 'dark': [(12, 12, 15), (24, 24, 29), (39, 39, 46), (62, 62, 72)],
                 'steel': [(46, 49, 54), (88, 95, 100), (150, 160, 163), (206, 214, 215), (242, 248, 247)]}
# The Chapter 6 machine's parts instead, like 轟鳴 (Project Maintainer,
# 2026-12-20): dark steel, brass and lava. 'power' are the lava's own steps, hot
# is what the running light reaches.
TIERS['MAGMA'] = {'flow': ['#F0561A', '#FF8A24'], 'power': [(122, 24, 18), (226, 74, 24), (255, 150, 40), (255, 222, 124)], 'hot': (255, 190, 80),
                  'gold': [(74, 44, 24), (134, 84, 40), (194, 128, 54), (230, 172, 86), (255, 224, 156)],
                  'dark': [(18, 19, 25), (34, 37, 47), (54, 59, 73), (84, 91, 110)],
                  'steel': [(62, 66, 80), (104, 110, 124), (158, 164, 174), (208, 212, 218), (242, 244, 246)]}
OWN = {'scythe': 'SOUL', 'crossbow': 'MAGMA'}
OPEN = ('F', 'E', 'D', 'C')                 # tiers players can reach; the others only in pictures


def flow_colour(tier, where):
    """The light's colour at a place 0-1 along the weapon."""
    stops = [np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) for h in TIERS[tier]['flow']]
    if len(stops) == 1:
        return np.broadcast_to(stops[0], np.shape(where) + (3,))
    at = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(where, at, [s[i] for s in stops]) for i in range(3)], -1)


def pick(c, power=True):
    """Material and step of a sheet colour. Colours painted here stay as they are."""
    for kind, ramp in RAMPS.items():
        for step, colour in enumerate(ramp):
            if max(abs(a - b) for a, b in zip(c, colour)) < 3:
                return kind, step
    v, low = max(c) / 255, min(c) / 255
    s = (v - low) / v if v else 0
    red, green, blue = (x / 255 for x in c)
    hue = 0
    if v > low:
        d = v - low
        hue = 60 * ((green - blue) / d % 6 if v == red else (blue - red) / d + 2 if v == green else (red - green) / d + 4)
    if 8 <= hue <= 62 and s > .24 and v > .24:
        kind, step = 'gold', ((v - .24) / .76) ** 1.7
    elif power and 188 <= hue <= 232 and s > .42 and v > .5:
        kind, step = 'energy', (v - .5) / .5
    elif v < .44:
        kind, step = 'dark', v / .44
    else:
        kind, step = 'steel', ((v - .44) / .56) ** 1.7
    ramp = RAMPS[kind]
    return kind, min(len(ramp) - 1, int(step * len(ramp)))


def clean(rgb, mask, w, h, power=True):
    """Shrinks an area to w x h texels of ramp colours. Returns colour (h x w x 3),
    coverage, and the texels that glow."""
    high, wide = mask.shape
    kinds = np.full((h, w), None, object)
    cover = np.zeros((h, w))
    for y in range(h):
        for x in range(w):
            box = (slice(int(y * high / h), max(int((y + 1) * high / h), int(y * high / h) + 1)),
                   slice(int(x * wide / w), max(int((x + 1) * wide / w), int(x * wide / w) + 1)))
            inside = mask[box]
            cover[y, x] = inside.mean()
            if inside.any():
                kinds[y, x] = pick(np.median(rgb[box][inside], 0), power)
    # bigger, calmer patches: a texel most of its neighbours disagree with gives
    # in, and so does one that nobody next to it agrees with
    for _ in range(2):
        before = kinds.copy()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                near = [k for k in before[y - 1:y + 2, x - 1:x + 2].ravel() if k is not None]
                if before[y, x] is None or before[y, x][0] == 'energy' or len(near) < 8:
                    continue
                best = max(set(near), key=lambda k: (near.count(k), k == before[y, x], k))
                if near.count(best) >= 4 and near.count(before[y, x]) <= 2:
                    kinds[y, x] = best
    for _ in range(2):
        before = kinds.copy()
        for y in range(h):
            for x in range(w):
                if before[y, x] is None:
                    continue
                around = [before[j, i] for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))
                          if 0 <= j < h and 0 <= i < w and before[j, i] is not None]
                if around and before[y, x] not in around:
                    best = max(set(around), key=lambda k: (around.count(k), -abs(k[1] - before[y, x][1]), k))
                    kinds[y, x] = best
    out, glow = np.zeros((h, w, 3)), np.zeros((h, w), bool)
    ys, xs = np.nonzero([[k is not None for k in row] for row in kinds])
    for y in range(h):
        for x in range(w):
            k = kinds[y, x]
            if k is None:                       # borrow the nearest colour for half covered cells
                n = np.argmin((ys - y) ** 2 + (xs - x) ** 2)
                k = kinds[ys[n], xs[n]]
            else:
                glow[y, x] = k[0] == 'energy'
            out[y, x] = RAMPS[k[0]][k[1]]
    return out, cover, glow


def polygon(size, points):
    mask = Image.new('L', size, 0)
    ImageDraw.Draw(mask).polygon([tuple(p) for p in points], fill=255)
    return np.array(mask) > 0


class Parts:
    """Parts as boxes in their own coordinates, all on one texture."""

    def __init__(self):
        self.sheet = np.zeros((ATLAS, ATLAS, 4), 'uint8')
        self.light = np.zeros((ATLAS, ATLAS), bool)     # texels that glow
        self.x = self.y = self.row = 0
        self.parts = {}

    def put(self, art, glow=None):
        h, w = art.shape[:2]
        if self.x + w > ATLAS:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h <= ATLAS, 'the sheet is full'
        at = (self.x, self.y)
        self.sheet[at[1]:at[1] + h, at[0]:at[0] + w, :3] = np.rint(np.clip(art, 0, 255))
        self.sheet[at[1]:at[1] + h, at[0]:at[0] + w, 3] = 255
        if glow is not None:
            self.light[at[1]:at[1] + h, at[0]:at[0] + w] = glow
        self.x, self.row = self.x + w, max(self.row, h)
        return at

    def shine(self, part, at, size, left, top, half, mirror=False):
        """The glowing texels once more, full bright, a hair in front of the part."""
        w, h = size
        if not self.light[at[1]:at[1] + h, at[0]:at[0] + w].any():
            return
        u = [at[0], at[1], at[0] + w, at[1] + h]
        f, t = [left, top - h / D, 8 - half], [left + w / D, top, 8 + half]
        faces = {'south': u, 'north': [u[2], u[1], u[0], u[3]]}
        if mirror:
            f[0], t[0] = 16 - t[0], 16 - f[0]
            faces = {s: [v[2], v[1], v[0], v[3]] for s, v in faces.items()}
        self.parts.setdefault(part, []).append({'from': f, 'to': t, 'faces': {s: (v, 0) for s, v in faces.items()}, 'glow': True, 'light': True})

    def relief(self, part, mask, at, left, top, half, mirror=False, glow=False):
        """Boxes half units thick each way around z = 8, like weapon_model."""
        rows, cols = mask.shape
        k = CELL / D
        for x0, y0, x1, y1 in rectangles(mask):
            u = [at[0] + x0 * CELL, at[1] + y0 * CELL, at[0] + x1 * CELL, at[1] + y1 * CELL]
            faces = {'south': u, 'north': [u[2], u[1], u[0], u[3]]}
            strips = {'east': ([u[2] - 1, u[1], u[2], u[3]], x1 >= cols or not mask[y0:y1, min(x1, cols - 1)].all()),
                      'west': ([u[0], u[1], u[0] + 1, u[3]], x0 == 0 or not mask[y0:y1, x0 - 1].all()),
                      'up': ([u[0], u[1], u[2], u[1] + 1], y0 == 0 or not mask[y0 - 1, x0:x1].all()),
                      'down': ([u[0], u[3] - 1, u[2], u[3]], y1 >= rows or not mask[min(y1, rows - 1), x0:x1].all())}
            faces.update({side: uv for side, (uv, open_) in strips.items() if open_})
            f, t = [left + x0 * k, top - y1 * k, 8 - half], [left + x1 * k, top - y0 * k, 8 + half]
            if mirror:
                f[0], t[0] = 16 - t[0], 16 - f[0]
                swap = {'east': 'west', 'west': 'east'}
                faces = {swap.get(s, s): [v[2], v[1], v[0], v[3]] for s, v in faces.items()}
            self.parts.setdefault(part, []).append({'from': f, 'to': t, 'faces': {s: (v, 0) for s, v in faces.items()}, 'glow': glow})

    def box(self, part, f, t, uv, glow=False):
        self.parts.setdefault(part, []).append({'from': list(f), 'to': list(t), 'faces': {s: (list(uv), 0) for s in SIDES}, 'glow': glow})


def region(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def flat(b, rgb, points, centre, axis_edge=None):
    """Samples an outline. Returns its place on the sheet, cells, left and top."""
    ready = isinstance(points, np.ndarray)      # a mask of the whole sheet
    if ready:
        ys, xs = np.nonzero(points)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    else:
        x0, y0, x1, y1 = region(points)
    unit = S * CELL / D                         # whole cells, measured from the centre
    cx = axis_edge if axis_edge is not None else centre[0]
    left = math.floor((x0 - cx) / unit)
    right = math.ceil((x1 - cx) / unit)
    up = math.floor((y0 - centre[1]) / unit)
    low = math.ceil((y1 - centre[1]) / unit)
    size = (round((right - left) * unit), round((low - up) * unit))
    off = (round(cx + left * unit), round(centre[1] + up * unit))
    if ready:
        mask = points[off[1]:off[1] + size[1], off[0]:off[0] + size[0]]
    else:
        mask = polygon(size, [(x - off[0], y - off[1]) for x, y in points])
    art = rgb[off[1]:off[1] + size[1], off[0]:off[0] + size[0]]
    texels, cover, glow = clean(art, mask, (right - left) * CELL, (low - up) * CELL)
    at = b.put(texels, glow & (cover > .4))
    return at, cells(cover, .45), 8 + left * CELL / D, 8 - up * CELL / D


def build(path, second, third=None):
    sheet = Image.open(path).convert('RGB')
    assert sheet.size == (1672, 941), sheet.size
    raw = np.array(sheet)
    b = Parts()

    # the shield without its sun: dark panel and a blue line where the sun was
    plain = raw.copy()
    big = [(193 + (x - 193) * 1.1, 436 + (y - 436) * 1.08) for x, y in SUN]
    hole = polygon(sheet.size, big)
    yy, xx = np.mgrid[:941, :1672]
    plain[hole] = RAMPS['dark'][1]
    ring = hole & (np.abs(np.hypot(xx - 193, yy - 436) - 52) < 5)
    plain[ring] = RAMPS['steel'][0]
    shaft = (np.abs(xx - 193) < 23) & (yy > 330) & (yy < 560)
    plain[shaft] = RAMPS['dark'][1]
    plain[shaft & (np.abs(xx - 193) > 15)] = RAMPS['steel'][1]
    plain[shaft & (np.abs(xx - 193) < 5)] = RAMPS['energy'][1]

    for name, points in (('upper', UPPER), ('lower', LOWER)):
        at, grid, left, top = flat(b, plain, points, SHIELD_C)
        for side in ('left', 'right'):
            b.relief(f'{name}_{side}', grid, at, left, top, .5, side == 'right')
            b.relief(f'{name}_{side}', shrink(grid), at, left, top, .8, side == 'right')
            b.shine(f'{name}_{side}', at, (grid.shape[1] * CELL, grid.shape[0] * CELL), left, top, .84, side == 'right')
    at, grid, left, top = flat(b, plain, SPINE, SHIELD_C)
    b.relief('spine', grid, at, left, top, .9)
    b.shine('spine', at, (grid.shape[1] * CELL, grid.shape[0] * CELL), left, top, .94)

    at, grid, left, top = flat(b, raw, SUN, (SHIELD_C[0], 436))
    b.relief('sun', grid, at, left, top, 1.15)
    b.relief('sun', shrink(grid), at, left, top, 1.35)
    # the glowing disc: flat rings, white in the middle
    n = 12                                      # texels, 3 units
    ring = np.hypot(*(np.mgrid[:n, :n] - (n - 1) / 2))
    disc = np.array(RAMPS['gold'], float)[np.where(ring < 1.6, 4, np.where(ring < 3.3, 3, np.where(ring < 4.9, 2, 1)))]
    disc[ring < .8] = 255
    at = b.put(disc, ring < 5.9)
    for half, depth in ((1, 1.75), (1.5, 1.55)):
        k = int(half * D)
        b.box('sun', (8 - half, 8 - half, 8 - depth), (8 + half, 8 + half, 8 + depth),
              (at[0] + n // 2 - k, at[1] + n // 2 - k, at[0] + n // 2 + k, at[1] + n // 2 + k), True)
        b.parts['sun'][-1]['light'] = True

    # the sword leans a little on the sheet: stand it up first
    turn = math.radians(SWORD_TILT)
    def upright(p):
        dx, dy = p[0] - SWORD_C[0], p[1] - SWORD_C[1]
        return SWORD_C[0] + dx * math.cos(turn) + dy * math.sin(turn) * 1, SWORD_C[1] - dx * math.sin(turn) * 1 + dy * math.cos(turn)
    straight = np.array(sheet.rotate(SWORD_TILT, Image.BICUBIC, center=SWORD_C))
    # one side mirrored onto the other: the sheet's sparkles cross the blade's
    # left side and the guard's right tip is drawn longer
    c = SWORD_C[0]
    for name, points, half, good in (('blade', BLADE, .7, 1), ('hilt', HILT, .6, -1)):
        whole = np.array(straight)
        reach = np.arange(1, 90)
        for d in reach:
            whole[:, int(c - .5 - good * d)] = straight[:, int(c + .5 + good * d)]
        mask = polygon(sheet.size, [upright(p) for p in points])
        half_mask = mask.copy()
        for d in reach:
            half_mask[:, int(c - .5 - good * d)] = mask[:, int(c + .5 + good * d)]
        off = np.abs(xx - c)
        if name == 'blade':
            # light edge, bevel, dark groove, a line of light down the middle
            rows = np.arange(941)[:, None]
            wide = half_mask.sum(1)[:, None] / 2            # half the blade's width in this row
            steel_part = half_mask & (rows < 476)
            whole[steel_part] = RAMPS['steel'][4]
            whole[steel_part & (off < wide - 6)] = RAMPS['steel'][3]
            whole[steel_part & (off < wide - 6) & (xx > c)] = RAMPS['steel'][2]
            whole[steel_part & (off < 16) & (wide > 24)] = RAMPS['dark'][0]
            whole[steel_part & (off < 10.5) & (wide > 24)] = RAMPS['dark'][2]
            whole[steel_part & (off < 5.3) & (wide > 24)] = RAMPS['energy'][1]
        else:
            grip = half_mask & (yy > 588) & (yy < 660)
            whole[grip] = RAMPS['dark'][2]
            whole[grip & (((yy - 588) // 5.25) % 4 < 1)] = RAMPS['gold'][1]
            whole[grip & (xx > c) & (((yy - 588) // 5.25) % 4 >= 1)] = RAMPS['dark'][1]
        at, grid, left, top = flat(b, whole, half_mask, SWORD_C)
        b.relief(name, grid, at, left, top, half)
        b.relief(name, shrink(grid), at, left, top, half + .35)
        b.shine(name, at, (grid.shape[1] * CELL, grid.shape[0] * CELL), left, top, half + .39)

    draw_claws(b)

    # chain: links between the claws' hub and the shaft, only out in the spear
    steel = np.array([[RAMPS['steel'][3], RAMPS['steel'][1]], [RAMPS['steel'][1], RAMPS['dark'][2]]], float)
    at = b.put(np.repeat(np.repeat(steel, 2, 0), 2, 1))
    for i in range(15):                         # hangs from the hub, back to the shaft
        a = math.pi * (i + .5) / 15
        x, y = 8 + 4.2 * math.sin(a), 8 + 4.6 * math.cos(a)
        wide, deep = ((.5, .2), (.2, .5))[i % 2]
        b.box('chain', (x - wide, y - .6, 8 - deep), (x + wide, y + .6, 8 + deep), (at[0], at[1], at[0] + 4, at[1] + 4))
    # a straight run of the same links, in a slight wave, for the stretched chain
    for i in range(LINKS):
        y, x = 8 + (i + .5) * LINK, 8 + 1.5 * math.sin(2 * math.pi * (i + .5) / LINKS)
        wide, deep = ((.8, .3), (.3, .8))[i % 2]
        b.box(f'link_{i}', (x - wide, y - LINK * .6, 8 - deep), (x + wide, y + LINK * .6, 8 + deep), (at[0], at[1], at[0] + 4, at[1] + 4))
    leather = np.array([RAMPS['dark'][2]] * 3 + [RAMPS['gold'][1]], float)
    at = b.put(np.repeat(np.tile(leather, (5, 1))[:20][:, None], 8, 1))
    for name in ('grip', 'bar'):            # one stays in the hand, one flies with the glaive
        b.box(name, (7.35, 5.7, 7.35), (8.65, 10.3, 8.65), (at[0], at[1], at[0] + 5, at[1] + 18))
    draw_glaive(b)
    draw_flag(b)
    draw_reaper(b)
    draw_crossbow(b, second)
    draw_twins(b)
    if third:
        draw_tower(b, third)
    return b


# the stretched chain: number of links, height of one, and how far out the glaive
# is in each step
LINKS, LINK, WHIP = 24, 1.9, (12, 24, 36, 45)
GRIP_AT = -3                                # where the hand holds the warglaive


def curve(points, n=12):
    """A smooth line through the points (Catmull-Rom)."""
    p = [points[0]] + points + [points[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                   + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [points[-1]]


def along(u, v, points):
    """Share of the way from root to tip, and signed distance (+ is outwards)."""
    line = np.array(curve(points, 24))
    best, share, side = np.full(u.shape, 1e9), np.zeros(u.shape), np.zeros(u.shape)
    for i, (p, q) in enumerate(zip(line, line[1:])):
        d = q - p
        s = np.clip(((u - p[0]) * d[0] + (v - p[1]) * d[1]) / (d @ d), 0, 1)
        dx, dy = u - p[0] - s * d[0], v - p[1] - s * d[1]
        far = np.hypot(dx, dy)
        closer = far < best
        best = np.where(closer, far, best)
        share = np.where(closer, (i + s) / (len(line) - 1), share)
        side = np.where(closer, np.sign(dx * d[1] - dy * d[0]), side)
    return share, best * side


# The warglaive's upper blade, the lower one is the same upside down: the line
# down its middle from the grip, x towards the cutting edge, y up, and half its
# width where it is widest. Spikes on its back, and the gold root.
GLAIVE, GLAIVE_HALF = [(0, 1.6), (.5, 3.6), (.2, 6.2), (-1.5, 9), (-4.6, 11.4)], 1.75
GLAIVE_SPIKES = [([(-.6, 3.1), (-2.2, 3.9), (-3.4, 5.6)], .62), ([(1, 2.2), (2.2, 2.6), (3.1, 3.7)], .5)]
GLAIVE_BOX = (-6, 1, 4, 13)                 # left, bottom, right, top


def draw_glaive(b):
    """A blade with its light along the outer, cutting edge, dark armour inside
    and gold at the root; built twice, the poses turn the second one over."""
    k = D * 8
    left, low, right, top = GLAIVE_BOX
    size = ((right - left) * k, (top - low) * k)
    yy, xx = np.mgrid[:size[1], :size[0]]
    u, v = left + (xx + .5) / k, top - (yy + .5) / k
    art, mask = np.zeros(size[::-1] + (3,)), np.zeros(size[::-1], bool)
    for line, half in GLAIVE_SPIKES:
        share, off = along(u, v, line)
        body = np.abs(off) < np.maximum(half * (1 - share), .12)
        art[body] = RAMPS['gold'][2]
        art[body & (np.abs(off) < .16)] = RAMPS['gold'][3]
        mask |= body
    share, off = along(u, v, GLAIVE)
    width = GLAIVE_HALF * np.where(share < .3, .55 + 1.5 * share, 1 - (np.clip(share - .3, 0, .7) / .7) ** 1.9)
    body = (np.abs(off) < np.maximum(width, .14)) & (share > 0) & (share < .999)
    where = off / np.maximum(width, .14)                # -1 to 1, + is the cutting side
    blade = np.zeros_like(art)
    blade[:] = RAMPS['dark'][1]
    blade[where < -.5] = RAMPS['gold'][2]
    blade[where < -.78] = RAMPS['gold'][3]
    blade[where > -.12] = RAMPS['steel'][1]
    blade[where > .06] = RAMPS['steel'][3]
    blade[where > .34] = RAMPS['steel'][4]
    blade[where > .66] = RAMPS['energy'][1]
    blade[(share > .8) & (where > -.5)] = RAMPS['steel'][4]
    blade[(share > .8) & (where > .5)] = RAMPS['energy'][2]
    blade[share < .16] = RAMPS['gold'][2]
    blade[(share < .16) & (np.abs(where) < .35)] = RAMPS['energy'][2]
    blade[np.abs(share - .17) < .02] = RAMPS['gold'][0]
    art[body] = blade[body]
    mask |= body
    w, h = (right - left) * D, (top - low) * D
    texels, cover, glow = clean(art, mask, w, h)
    at, grid = b.put(texels, glow & (cover > .4)), cells(cover, .42)
    for name in ('wing_up', 'wing_down'):
        # mirrored: a held item's +x points back along the arm, so the edge is at -x
        b.relief(name, grid, at, 8 + left, 8 + top, .5, True)
        b.relief(name, shrink(grid), at, 8 + left, 8 + top, .85, True)
        b.shine(name, at, (w, h), 8 + left, 8 + top, .89, True)


# The flag: how far it hangs from the shaft, how high it is along it, and how
# deep the notch at its end goes. It hangs to -x, which is down in the hand.
FLAG_LONG, FLAG_HIGH, FLAG_NOTCH, WAVES = 12, 11, 4, 6


def draw_flag(b):
    """Dark cloth with a gold hem, and the guild's star in the tier's light."""
    k = D * 8
    size = (FLAG_LONG * k, FLAG_HIGH * k)
    yy, xx = np.mgrid[:size[1], :size[0]]
    u, v = FLAG_LONG - (xx + .5) / k, (yy + .5) / k - FLAG_HIGH / 2     # from the shaft, from the middle line
    end = FLAG_LONG - FLAG_NOTCH * (1 - np.abs(v) / (FLAG_HIGH / 2))
    mask = u < end
    art = np.zeros(size[::-1] + (3,))
    art[:] = RAMPS['dark'][2]
    art[(np.floor(u + .35 * np.sin(v)) % 4) < 1] = RAMPS['dark'][1]        # folds
    hem = (FLAG_HIGH / 2 - np.abs(v) < .55) | (end - u < .7)
    art[hem] = RAMPS['gold'][2]
    art[(FLAG_HIGH / 2 - np.abs(v) < .25) | (end - u < .3)] = RAMPS['gold'][3]
    x, y = u - 4.3, v
    far, turn = np.hypot(x, y), np.arctan2(y, x)
    art[np.abs(far - 2.9) < .24] = RAMPS['gold'][2]
    def star(long, wide, off):                                              # a four-pointed star
        a = np.abs((turn + off + math.pi / 4) % (math.pi / 2) - math.pi / 4)
        return far * (np.cos(a) / long + np.sin(a) / wide) < 1
    art[star(2.5, .8, math.pi / 4)] = RAMPS['gold'][3]
    art[star(3.9, 1, 0)] = RAMPS['energy'][1]
    art[far < .75] = RAMPS['energy'][3]
    w, h = FLAG_LONG * D, FLAG_HIGH * D
    texels, cover, glow = clean(art, mask, w, h)
    at, grid = b.put(texels, glow & (cover > .4)), cells(cover, .45)
    wide = D // CELL
    for i in range(FLAG_LONG):                                              # 0 is next to the shaft
        n = FLAG_LONG - 1 - i
        strip, spot = grid[:, n * wide:(n + 1) * wide], (at[0] + n * D, at[1])
        b.relief(f'flag_{i}', strip, spot, 7.3 - i - 1, 8 + FLAG_HIGH, .2)
        b.shine(f'flag_{i}', spot, (D, h), 7.3 - i - 1, 8 + FLAG_HIGH, .24)
    gold = np.array([RAMPS['gold'][3], RAMPS['gold'][2], RAMPS['gold'][1], RAMPS['gold'][1]], float)
    at = b.put(np.repeat(gold[:, None], 4, 1))
    for y in (.4, FLAG_HIGH - 1.4):                                         # rings that tie it on
        b.box('ring', (6.7, 8 + y, 6.7), (9.3, 9 + y, 9.3), (at[0], at[1], at[0] + 4, at[1] + 4))
    dark = np.array([RAMPS['dark'][3], RAMPS['dark'][2], RAMPS['dark'][2], RAMPS['dark'][1]], float)
    at = b.put(np.repeat(dark[None], 4, 0))
    b.box('ring', (7.2, 12, 7.2), (8.8, 8 + FLAG_HIGH + .5, 8.8), (at[0], at[1], at[0] + 4, at[1] + 4))     # shaft behind the flag's top


# The scythe's head around its hub at (0, 0), x to the back, y up. It points to
# -x, the way a swing goes. One bow, highest over the hub: the long blade falls
# away to the front and a short stub carries the same line on behind. With a
# second bow for the counterweight the head read as an M (Project Maintainer,
# 2026-12-19).
REAPER, REAPER_HALF = [(2.4, 2.1), (-3, 2.6), (-8.6, 1.2), (-13.6, -2.6), (-16.8, -9)], 2.9
BALANCE, BALANCE_HALF = [(-.4, 2.2), (2.8, 1.8), (6.4, -.2)], 1.5
REAPER_SPIKES = [([(-5, .2), (-6, -1.6), (-6, -4)], .95), ([(-10.6, 2.6), (-12.6, 2.8), (-14.6, 1.8)], .75)]
REAPER_BOX = (-18, -10, 8, 7)


def draw_reaper(b):
    """Dark blade with a gold back, steel towards the inside and the light on
    the inner, cutting edge."""
    k = D * 8
    left, low, right, top = REAPER_BOX
    size = ((right - left) * k, (top - low) * k)
    yy, xx = np.mgrid[:size[1], :size[0]]
    u, v = left + (xx + .5) / k, top - (yy + .5) / k
    art, mask = np.zeros(size[::-1] + (3,)), np.zeros(size[::-1], bool)
    for line, half in REAPER_SPIKES:
        share, off = along(u, v, line)
        body = np.abs(off) < np.maximum(half * (1 - share), .12)
        art[body] = RAMPS['gold'][2]
        art[body & (off > 0)] = RAMPS['gold'][3]
        mask |= body
    for line, half in ((BALANCE, BALANCE_HALF), (REAPER, REAPER_HALF)):
        share, off = along(u, v, line)
        width = half * np.where(share < .3, .7 + share, 1 - (np.clip(share - .3, 0, .7) / .7) ** 1.8)
        body = (np.abs(off) < np.maximum(width, .14)) & (share > 0) & (share < .999)
        inside = off / np.maximum(width, .14)           # towards the middle of the bow
        if np.mean(v[body & (inside > .5)]) > np.mean(v[body & (inside < -.5)]):
            inside = -inside
        part = np.zeros_like(art)
        part[:] = RAMPS['dark'][1]
        part[(inside < .1) & (inside > -.5)] = RAMPS['dark'][2]
        part[inside < -.5] = RAMPS['gold'][2]
        part[inside < -.76] = RAMPS['gold'][3]
        part[np.abs(inside + .12) < .09] = RAMPS['gold'][1]
        part[inside > .14] = RAMPS['steel'][2]
        part[inside > .36] = RAMPS['steel'][4]
        part[inside > .64] = RAMPS['energy'][1]
        part[(share > .82) & (inside > -.5)] = RAMPS['steel'][4]
        part[(share > .82) & (inside > .3)] = RAMPS['energy'][2]
        art[body] = part[body]
        mask |= body
    w, h = (right - left) * D, (top - low) * D
    texels, cover, glow = clean(art, mask, w, h)
    at, grid = b.put(texels, glow & (cover > .4)), cells(cover, .42)
    b.relief('reaper', grid, at, 8 + left, 8 + top, .45)
    b.relief('reaper', shrink(grid), at, 8 + left, 8 + top, .8)
    b.shine('reaper', at, (w, h), 8 + left, 8 + top, .84)
    dark = np.array([RAMPS['dark'][3], RAMPS['dark'][2], RAMPS['dark'][2], RAMPS['dark'][1]], float)
    at = b.put(np.repeat(dark[None], 4, 0))
    b.box('mast', (7.1, 0, 7.1), (8.9, 14, 8.9), (at[0], at[1], at[0] + 4, at[1] + 4))
    gold = np.array([RAMPS['gold'][3], RAMPS['gold'][2], RAMPS['gold'][1], RAMPS['gold'][1]], float)
    at = b.put(np.repeat(gold[:, None], 4, 1))
    for y, wide in ((1, 1.4), (6.4, 1.3), (10.8, 1.6)):
        b.box('mast', (8 - wide, y, 8 - wide), (8 + wide, y + 1.1, 8 + wide), (at[0], at[1], at[0] + 4, at[1] + 4))


# The crossbow on its own sheet: pixels per unit, the line down its middle, and
# the pixel where the hilt begins, at model height BUTT. The arms have their own
# pixels per unit, across and along: much wider than on the sheet and thicker,
# so it looks hard to draw (Project Maintainer, 2026-12-20).
BOW_S, BOW_MID, BOW_END, BUTT, ARM_S = 35, 260, 1230, -5.5, (19.5, 30)
BOW_ARM = [(280, 170), (335, 218), (482, 218), (474, 188), (442, 168), (500, 132), (578, 112), (596, 92), (596, 34), (524, 34), (440, 60), (395, 68), (325, 140)]
BOLT_MID, BOLT_TOP = 745, 27.5
TIP, NUT, STRANDS = (8.7, 11.9), (2.05, 1.6), 20     # the string's ends, from the middle, and its pieces
LAVA = [(496, 190, 636, 330), (806, 236, 1000, 290), (1028, 706, 1114, 774)]


def draw_crossbow(b, path):
    sheet = Image.open(path).convert('RGB')
    assert sheet.size == (1536, 1024), sheet.size
    raw = np.array(sheet)
    cut = sheet.copy()
    for seed in ((5, 5), (360, 260), (750, 150), (440, 150), (330, 260), (480, 130), (1500, 1000)):
        ImageDraw.floodfill(cut, seed, (255, 0, 255), thresh=22)
    body = (np.array(cut) != (255, 0, 255)).any(-1)
    # lava: by how bright it is, so it glows and takes the form's own colours
    light = raw @ np.array([.4, .5, .1])
    for x0, y0, x1, y1 in LAVA:
        spot = np.zeros(body.shape, bool)
        spot[y0:y1, x0:x1] = True
        spot &= (raw[..., 0] > 95) & (raw[..., 0] > raw[..., 2] * 2.2)
        for i, low in enumerate((0, 95, 160, 212)):
            raw[spot & (light >= low)] = RAMPS['energy'][i]
    yy, xx = np.mgrid[:1024, :1536]
    for d in range(1, 235):                     # both sides alike
        raw[BOW_MID + d], body[BOW_MID + d] = raw[BOW_MID - d], body[BOW_MID - d]
    # the sun is a part of its own; under it there is plain dark metal
    far = np.hypot(xx - 566, yy - BOW_MID)
    warm = (raw[..., 0] > 120) & (raw[..., 0] > raw[..., 2] * 1.5)
    sun, rays = raw.copy(), (far < 84) | (warm & (far < 128) & ((far < 100) | (np.abs(yy - BOW_MID) > 14) | (np.abs(xx - 566) < 14)) & (np.abs(np.abs(xx - 566) - np.abs(yy - BOW_MID)) < 22)) | (warm & (far < 128) & ((np.abs(xx - 566) < 15) | (np.abs(yy - BOW_MID) < 15)))
    disc = far < 112
    raw[disc] = RAMPS['dark'][1]
    body[disc & (np.abs(yy - BOW_MID) > 56)] = False
    body[disc & (np.abs(yy - BOW_MID) <= 56)] = True

    def part(name, box, wide, outline, left, half, deep, mirror=False, at=None, sheet=raw, tall=BOW_S):
        """box: pixels x0, y0, x1, y1; its front, the left side, becomes the top."""
        x0, y0, x1, y1 = box
        art, mask = (np.rot90(m[y0:y1, x0:x1], -1) for m in (sheet, outline))
        w, h = round((y1 - y0) / wide * 2) * CELL, round((x1 - x0) / tall * 2) * CELL
        texels, cover, glow = clean(art, mask, w, h)
        spot, grid = b.put(texels, glow & (cover > .4)), cells(cover, .45)
        top = at if at is not None else BUTT + (BOW_END - x0) / BOW_S
        for n, turned in ((name, False), (mirror, True)) if mirror else ((name, False),):
            b.relief(n, grid, spot, left, top, half, turned)
            b.relief(n, shrink(grid), spot, left, top, deep, turned)
            b.shine(n, spot, (w, h), left, top, deep + .04, turned)

    part('stock', (197, BOW_MID - 105, 1230, BOW_MID + 105), BOW_S, body & ((np.abs(yy - BOW_MID) < 74) | ((xx > 946) & (xx < 1060))), 5, 1, 1.5)
    arm = polygon(sheet.size, BOW_ARM) & body
    part('arm_right', (285, 26, 600, 221), ARM_S[0], arm, 8 + 1.5, .9, 1.4, 'arm_left', tall=ARM_S[1])
    part('bolt', (955, BOLT_MID - 53, 1480, BOLT_MID + 52), BOW_S, body & (xx > 930), 6.5, .35, .75, at=BOLT_TOP)

    part('core', (566 - 140, BOW_MID - 140, 566 + 140, BOW_MID + 140), BOW_S, rays, 4, 1.7, 2, at=12, sheet=sun)     # around (8, 8)
    # the slit again on the body's flanks
    hot = b.put(np.repeat(np.array([RAMPS['energy'][i] for i in (1, 2, 3, 2, 1, 2, 3, 2, 1, 2, 3, 2, 1, 2, 2, 1)], float)[:, None], 4, 1), np.ones((16, 4), bool))
    b.box('stock', (6.2, 1.8, 7.5), (9.8, 5.8, 8.5), (hot[0], hot[1], hot[0] + 4, hot[1] + 16), True)
    b.parts['stock'][-1]['light'] = True

    cord = np.array([RAMPS['dark'][3], RAMPS['dark'][2]] * 2, float)
    at = b.put(np.repeat(np.tile(cord, (4, 1))[:, None], 4, 1))
    uv = (at[0], at[1], at[0] + 4, at[1] + 16)
    # no box can lean as the string does, so it is many short ones
    high = (TIP[1] - NUT[1]) / STRANDS
    for i in range(STRANDS):
        out, y = NUT[0] + (TIP[0] - NUT[0]) * (i + .5) / STRANDS, NUT[1] + i * high
        for name, way in (('string_right', 1), ('string_left', -1)):
            x = 8 + way * out
            b.box(name, (x - .34, y, 7.7), (x + .34, y + high, 8.3), (at[0], at[1] + i % 4 * 4, at[0] + 4, at[1] + i % 4 * 4 + 4))
    b.box('cord', (8 - TIP[0], TIP[1] - .3, 7.7), (8 + TIP[0], TIP[1] + .3, 8.3), uv)     # let go


def draw_claws(b):
    """A smooth blade a side: dark rim, light outer bevel, white ridge, grey
    inner bevel, and a bronze arm at the root."""
    up, wide, high = 8, 7, 14                   # drawn 8 times as large, then sampled
    k = D * up
    size = (wide * k, high * k)
    yy, xx = np.mgrid[:size[1], :size[0]]
    u, v = wide - (xx + .5) / k, high - (yy + .5) / k
    art, mask = np.zeros(size[::-1] + (3,)), np.zeros(size[::-1], bool)

    for points, half in reversed(SPIKES):
        share, off = along(u, v, points)
        width = half * np.where(share < .3, .55 + 1.5 * share, 1 - (np.clip(share - .3, 0, .7) / .7) ** 1.45)
        body = np.abs(off) < np.maximum(width, .12) * (share < .999)
        blade = np.zeros_like(art)
        blade[:] = RAMPS['steel'][1]
        blade[off > 0] = RAMPS['steel'][3]
        blade[np.abs(off) < .16] = RAMPS['steel'][4]
        blade[(off < 0) & (np.abs(off) > width - .3)] = RAMPS['dark'][3]
        art[body] = blade[body]
        mask |= body
    share, off = along(u, v, ARM)
    arm = (np.abs(off) < .62) & (share > 0) & (share < 1)
    art[arm] = RAMPS['gold'][2]
    art[arm & (off < -.1)] = RAMPS['gold'][1]
    art[arm & (np.abs(off) > .46)] = RAMPS['gold'][0]
    mask |= arm
    texels, cover, _ = clean(art, mask, wide * D, high * D, False)
    at, grid = b.put(texels), cells(cover, .36)
    for side in ('left', 'right'):
        b.relief(f'claw_{side}', grid, at, 8 - wide, 8 + high, .5, side == 'right')
        b.relief(f'claw_{side}', shrink(grid), at, 8 - wide, 8 + high, .85, side == 'right')


# ---- the twin swords, on a sheet of their own ------------------------------------
# Drawn after .claude/art-briefs/vanguard_triform_dawn_dusk.webp. Sampled from it
# they came out noisy and lopsided, so these are its shapes in model units, the
# same on both sides of x = 0, with y = 0 in the middle of the guard.
TWIN_MID = -4.5                             # model y of the guard's middle
TWIN_RAMPS = {                              # dark to light; 'trim' is the tier's
    'dawn': {'light': [(188, 104, 34), (238, 162, 62), (255, 206, 110), (255, 234, 172), (255, 251, 228)],
             'steel': [(70, 80, 122), (118, 134, 178), (166, 184, 218), (214, 226, 244), (250, 252, 255)],
             'dark': [(17, 15, 36), (31, 28, 60), (50, 45, 92), (76, 69, 130)],
             'gem': [(18, 46, 150), (34, 96, 228), (92, 162, 255), (206, 232, 255)]},
    'dusk': {'light': [(82, 34, 168), (132, 68, 232), (178, 124, 255), (216, 180, 255), (250, 238, 255)],
             'steel': [(58, 46, 92), (92, 76, 136), (138, 120, 186), (190, 176, 226), (236, 230, 252)],
             'dark': [(18, 12, 32), (34, 22, 56), (56, 38, 88), (86, 62, 128)],
             'gem': [(70, 20, 150), (128, 54, 226), (186, 120, 255), (242, 220, 255)]}}
TWIN_TRIM = {'D': [(48, 54, 84), (92, 104, 142), (146, 162, 196), (202, 216, 238), (246, 251, 255)], 'C': RAMPS['gold']}
TWIN_BLADE = {                              # half the blade's width at each height
    'dawn': [(1.2, 2.6), (2.4, 2.3), (4, 1.75), (4.5, 2.35), (5.2, 2.2), (5.8, 1.75), (11.6, 1.75), (12.3, 2.5), (12.8, 2.4), (16.8, 0)],
    'dusk': [(1.2, 2.6), (2.6, 2.35), (4.2, 1.95), (11.2, 1.95), (11.9, 2.9), (12.5, 2.8), (16.8, 0)]}
TWIN_STARS = {'dawn': (6.6, 11), 'dusk': (5.8, 10.6)}                      # heights of the sparks on the core
TWIN_LIMBS = {                              # right half: line, half its width at the root, material
    'dawn': [([(.8, 0), (2.8, .1), (5.6, -.5)], 1.15, 'trim'), ([(.9, .8), (2, 1.5), (2.8, 1.9), (4.2, 3.2)], .8, 'trim')],
    'dusk': [([(.8, -.9), (2, -1.6), (2.9, -3)], .95, 'steel'), ([(.8, .1), (2.4, .3), (5.2, 1.3)], 1.0, 'trim'), ([(3.1, 1.3), (3.3, .4), (3.9, -.9)], .8, 'trim')]}
ORBIT = {'dawn': (3.3, 5.5, 1), 'dusk': (3.5, 6.5, -1)}         # how far out, the height it starts at, the way it winds
ORBIT_RISE, ORBIT_WIDE, ORBIT_HIGH = 5, 11, 7                     # units per turn, and the texels of one of its 8 panels


def twin_texels(name):
    """Material and step of every texel of one sword, and where it is solid."""
    half, low, high = 6, -10.5, 17
    w, h = 2 * half * D, round((high - low) * D)
    yy, xx = np.mgrid[:h, :w]
    x, y = -half + (xx + .5) / D, high - (yy + .5) / D
    u, left = np.abs(x), x < 0
    kind, level, solid = np.full((h, w), 'dark', object), np.ones((h, w), int), np.zeros((h, w), bool)

    def fill(where, what, step):
        kind[where], level[where], solid[where] = what, np.broadcast_to(step, (h, w))[where], True

    heights, widths = zip(*TWIN_BLADE[name])
    wide = np.interp(y, heights, widths)
    blade = (u < wide) & (y > 1.2)
    edge = wide - u                         # how far in from the edge
    if name == 'dawn':                      # bright steel, gold along the edge
        fill(blade, 'steel', np.where(left, 4, 2))
        fill(blade & (u < .9), 'steel', np.where(left, 3, 1))
        fill(blade & (u < .5) & (y < 13), 'dark', 2)
        fill(blade & (edge < .5), 'light', np.where(left, 4, 3))
        fill(blade & (y > 12.4) & (edge < 1), 'light', np.where(left, 4, 2))
    else:                                   # night inside, a broad edge of light
        fill(blade, 'dark', np.where(left, 2, 1))
        fill(blade & (edge < 1.15), 'light', np.where(left, 2, 1))
        fill(blade & (edge < .72), 'light', np.where(left, 4, 3))
        fill(blade & (u > .7) & (edge > 1.15) & left, 'dark', 3)
    core = (u < .27) & (y > 3.4) & (y < 12.6)
    fill(core, 'core', 2)
    for at in TWIN_STARS[name]:
        far = np.abs(y - at)
        fill(core & (far < 1.6), 'core', 3)
        fill((u < .27) & (far < 1) | (u < .77) & (far < .27), 'core', 4)

    for line, root, what in TWIN_LIMBS[name]:
        share, off = along(u, y, line)
        body = np.abs(off) < np.maximum(root * (1 - share) ** .8, .13)
        fill(body, what, np.where(off < 0, 3, 1))                     # lit from above
        fill(body & (off < 0) & (np.abs(off) > root * (1 - share) ** .8 - .3), what, 4)
    # the pointed plate where the blade begins
    plate = (u < 1.5 * (4.3 - y) / 3.3) & (y > .6) & (y < 4.3)
    fill(plate, 'trim', np.where(left, 3, 2))
    fill((u < 1.5 * (3.2 - y) / 3.3) & (y > .6), 'steel' if name == 'dawn' else 'dark', np.where(left, 3, 2))
    # the grip, its collars and the pommel
    fill((u < .75) & (y < -1) & (y > -8), 'dark', np.where(np.floor((x + y) * 1.6) % 3 == 0, 3, np.where(left, 2, 1)))
    for at, size in ((-2.6, 1), (-7.6, 1)):
        fill((u < size) & (np.abs(y - at) < .5), 'trim', np.where(y > at, 4, np.where(left, 2, 1)))
    ball = u / 1.75 + np.abs(y + 9) / 1.5
    fill(ball < 1, 'trim', np.where(y > -9, np.where(left, 4, 3), np.where(left, 2, 1)))
    fill(ball < .52, 'gem', np.where(left & (y > -9), 3, np.where(y > -9, 2, 1)))
    # the stone in the middle of the guard
    stone = u / 1.5 + np.abs(y + .1) / 2.1
    fill(stone < 1, 'trim', np.where(y > -.1, np.where(left, 4, 3), np.where(left, 2, 1)))
    fill(stone < .62, 'gem', np.where(left == (y > -.1), 2, 1))
    fill(stone < .25, 'gem', 3)
    return kind, level, solid, (half, high)


def draw_twins(b):
    """Both swords and the light that winds around them, as parts of b; their own
    sheet is b.twin."""
    b.twin = t = Parts()
    t.looks, t.orbits = [], []
    for name in TWIN_BLADE:
        kind, level, solid, (half, high) = twin_texels(name)
        h, w = solid.shape
        glow = solid & np.isin(kind, ('light', 'gem', 'core'))
        # boxes are two texels wide, so a texel outside the shape looks like the nearest inside
        ys, xs = np.nonzero(solid)
        for j, i in zip(*np.nonzero(~solid)):
            n = np.argmin((ys - j) ** 2 + (xs - i) ** 2)
            kind[j, i], level[j, i] = kind[ys[n], xs[n]], level[ys[n], xs[n]]
        at, grid = t.put(np.zeros((h, w, 3)), glow), cells(solid.astype(float), .45)
        t.looks.append((at, kind, level, name))
        left, top = 8 - half, TWIN_MID + high
        t.relief(name, grid, at, left, top, .45)
        t.relief(name, shrink(grid), at, left, top, .8)
        t.shine(name, at, (w, h), left, top, .84)
        # a winding band from eight upright panels, each a step higher
        at = t.put(np.zeros((ORBIT_HIGH, ORBIT_WIDE * 8, 3)), np.ones((ORBIT_HIGH, ORBIT_WIDE * 8), bool))
        t.orbits.append((at, name))
        out, low, way = ORBIT[name]
        wide, tall = out * math.tan(math.pi / 8), ORBIT_HIGH / D / 2
        t.parts[f'{name}_orbit'] = boxes = []
        for i in range(8):
            y = TWIN_MID + low + ORBIT_RISE * (i + .5) / 8
            quarter_turn, odd = i // 2, i % 2
            a, c = [(0, 1), (1, 0), (0, -1), (-1, 0)][quarter_turn]         # the way the panel faces: x, z
            f, to = [8 + a * out - abs(c) * wide, y - tall, 8 + c * out - abs(a) * wide], [8 + a * out + abs(c) * wide, y + tall, 8 + c * out + abs(a) * wide]
            u = [at[0] + i * ORBIT_WIDE, at[1], at[0] + (i + 1) * ORBIT_WIDE, at[1] + ORBIT_HIGH]
            side = {(0, 1): 'south', (1, 0): 'east', (0, -1): 'north', (-1, 0): 'west'}[a, c]
            back = {'south': 'north', 'north': 'south', 'east': 'west', 'west': 'east'}[side]
            boxes.append({'from': f, 'to': to, 'faces': {side: (u, 0), back: ([u[2], u[1], u[0], u[3]], 0)}, 'glow': True, 'light': True,
                          **({'rotation': {'origin': [8, y, 8], 'axis': 'y', 'angle': 45}} if odd else {})})
    for part, boxes in t.parts.items():
        b.parts[part] = [{**e, 'own': True} for e in boxes]


def twin_sheets(b, tier):
    """The second texture and its eight frames of light, in a tier's metal."""
    t, full = b.twin, tier == 'C'
    sheet = t.sheet.copy()
    frames = [np.zeros_like(sheet) for _ in range(8)]
    for at, kind, level, name in t.looks:
        ramps = {**TWIN_RAMPS[name], 'trim': TWIN_TRIM[tier], 'core': TWIN_RAMPS[name]['light']}
        h, w = kind.shape
        for j in range(h):
            for i in range(w):
                what, x, y = kind[j, i], at[0] + i, at[1] + j
                dim = what == 'light' and not full      # in D the edges are only coloured
                colour = np.array(ramps[what][max(0, level[j, i] - dim)], float)
                sheet[y, x] = (*colour.astype(int), 255)
                if not t.light[y, x] or dim:
                    continue
                for n, f in enumerate(frames):
                    wave = (.5 + .5 * math.cos(2 * math.pi * (j / 24 + n / 8))) ** 2 * (.45 if full else .3)
                    f[y, x] = (*(colour * (1 - wave) + 255 * wave).astype(int), 255)
    for at, name in t.orbits:
        ramp, long = TWIN_RAMPS[name]['light'], ORBIT_WIDE * 8
        sheet[at[1]:at[1] + ORBIT_HIGH, at[0]:at[0] + long] = 0
        for n, f in enumerate(frames if full else ()):
            for i in range(long):
                behind = ((n * ORBIT_WIDE - i) if ORBIT[name][2] > 0 else (i - n * ORBIT_WIDE)) % long / long
                if behind > .7:
                    continue
                thick = 2 if behind < .4 else 1
                # the band climbs across each panel, so the panels join up
                row = round((ORBIT_HIGH - thick) / 2 - ((i % ORBIT_WIDE + .5) / ORBIT_WIDE - .5) * ORBIT_RISE * D / 8)
                f[at[1] + row:at[1] + row + thick, at[0] + i] = (*ramp[4 - min(4, int(behind / .15))], 255)
    return sheet, frames


# ---- 永晝 as a two-handed tower shield (Project Maintainer, 2026-12-21, after
# the multiplayer test). Sampled from .claude/art-briefs/vanguard_triform/
# tower_shield.webp (1536x1024, front view on the left, side view on the right,
# plain background), on a texture of its own like the twins: the main sheet is
# full. Its colours are ramp colours, so the tiers recolour it like the rest.
TOWER_HIGH = 26                             # model units from the crown to the foot
TOWER_TOP = 21                              # model y of the crown
TOWER = {'tower': ((0, 0, 0), (0, 0))}         # 永晝's pose, the tower alone
# Held in both hands in front and a little to the left, face ahead, with the
# arms of player_animation/triform_tower(_block).json; bigger than a vanilla
# shield, from about the feet to the head (Project Maintainer in game and a
# sheet of poses, 2026-12-21, .claude/art-briefs/vanguard_triform/
# tower_poses.webp). Third person worked out from those arm angles so the tower
# stands upright 4 units clear of the body, and the bash (triform_tower_bash)
# never goes nearer than 2.5; first person low under the crosshair, raised to
# it while guarding.
TOWER_SHOWN = {'thirdperson_righthand': {'rotation': [-135.84, 25.78, -180.0], 'translation': [-3.621, 2.646, -1.96], 'scale': [1.15] * 3},
               'firstperson_righthand': {'rotation': [0, 175, 0], 'translation': [-6, -7, -4], 'scale': [.75] * 3}}
TOWER_RAISED = {'thirdperson_righthand': {'rotation': [-152.24, 22.79, 177.47], 'translation': [-3.359, .628, -2.279], 'scale': [1.15] * 3},
                'firstperson_righthand': {'rotation': [0, 175, 0], 'translation': [-3, 0, -6], 'scale': [.75] * 3}}
# 碎星 guarding (player_animation/triform_great_guard.json): the hilt up to the
# right, the blade across to the bottom left, its flat ahead; in first
# person bigger and across the view under the crosshair (Project Maintainer,
# 2026-12-26: it was small and right on the crosshair; 7% of the middle now, was 34%).
GREAT_RAISED = {'thirdperson_righthand': {'rotation': [162.78, -17.78, 50.76], 'translation': [-18.396, -14.693, 8.128], 'scale': [1.3] * 3},
                'firstperson_righthand': {'rotation': [8.48, -9.31, 120], 'translation': [-10, -2.43, -6.22], 'scale': [.85] * 3}}


def draw_tower(b, path):
    """The tower shield as part 'tower' of b; its own sheet is b.tower."""
    b.tower = t = Parts()
    rgb = np.array(Image.open(path).convert('RGB'))
    assert rgb.shape[:2] == (1024, 1536), rgb.shape
    mask = np.abs(rgb.astype(int) - rgb[0, 0].astype(int)).max(-1) > 22
    mask[:, 1000:] = False                  # the side view
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    c = (x0 + x1) / 2
    # the left half mirrored onto the right, for a clean, even shield
    for d in range(int(c - x0) + 2):
        rgb[:, int(c + d)], mask[:, int(c + d)] = rgb[:, int(c - 1 - d)], mask[:, int(c - 1 - d)]
    # the violet and blue crystals are light: painted in the light's own ramp,
    # which pick keeps as it is (it only knows bright blue light by itself)
    hsv = np.array(Image.fromarray(rgb).convert('HSV')).astype(int)
    crystal = (hsv[..., 0] >= 140) & (hsv[..., 0] <= 215) & (hsv[..., 1] > 60) & (hsv[..., 2] > 115)
    step = np.digitize(hsv[..., 2], (120, 170, 215))
    rgb[crystal] = np.array(RAMPS['energy'], 'uint8')[step[crystal]]
    unit = (y1 - y0) / TOWER_HIGH
    wide = 2 * math.ceil((x1 - x0) / unit / 2)                  # whole units, even
    left_px = round(c - wide / 2 * unit)
    crop = (slice(y0, y0 + round(TOWER_HIGH * unit)), slice(left_px, left_px + round(wide * unit)))
    texels, cover, glow = clean(rgb[crop], mask[crop], wide * D, TOWER_HIGH * D)
    at = t.put(texels, glow & (cover > .4))
    grid = cells(cover, .45)
    gold = np.zeros(cover.shape)
    for colour in RAMPS['gold']:
        gold += (np.abs(texels - colour).max(-1) < 1) * (cover > .45)
    left = 8 - wide / 2
    t.relief('tower', grid, at, left, TOWER_TOP, .7)             # the plates
    t.relief('tower', cells(gold, .5), at, left, TOWER_TOP, 1.05)  # the gold frame stands out
    t.shine('tower', at, (wide * D, TOWER_HIGH * D), left, TOWER_TOP, 1.09)
    b.parts['tower'] = [{**e, 'tower': True} for e in t.parts['tower']]


def tower_sheet(b, tier):
    """The tower shield's texture and its light frames in a tier's colours."""
    main = (b.sheet, b.light, getattr(b, 'frames', None))
    b.sheet, b.light, b.frames = b.tower.sheet, b.tower.light, {}
    try:
        return tier_sheet(b, tier), light_frames(b, tier)
    finally:
        b.sheet, b.light = main[0], main[1]
        if main[2] is None:
            del b.frames
        else:
            b.frames = main[2]


def ease(t):
    return t * t * (3 - 2 * t)


def step(v):
    return round(v / 22.5) * 22.5


# ---- poses -------------------------------------------------------------------
# part: (move x, y, z), (flip around x, turn around z) in degrees, around PIVOT.
BOW = ('stock', 'arm_left', 'arm_right', 'bolt', 'core', 'string_left', 'string_right', 'cord')
PIVOT = {'upper_left': (4, 12, 8), 'upper_right': (12, 12, 8), 'lower_left': (5, 2, 8), 'lower_right': (11, 2, 8),
         'spine': (8, 8, 8), 'sun': (8, 8, 8), 'blade': (8, 8, 8), 'hilt': (8, 8, 8), 'chain': (8, 8, 8),
         'claw_left': (6.5, 9, 8), 'claw_right': (9.5, 9, 8), **{n: (8, 8, 8) for n in ('wing_up', 'wing_down', 'grip', 'bar', 'ring', 'reaper', 'mast', *BOW, *(f'flag_{i}' for i in range(FLAG_LONG)))}, **{f'link_{i}': (8, 8, 8) for i in range(LINKS)},
         **{n: (8, 0, 8) for n in ('dawn', 'dusk')}, **{f'{n}_orbit': (8, 0, 8) for n in ORBIT}, 'tower': (8, 8, 8)}
HIDDEN = None
TWIN = ('dawn', 'dusk', 'dawn_orbit', 'dusk_orbit')
SHIELD = ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'spine', 'sun', 'claw_left', 'claw_right')
FORMS = {
    'sword_shield': {
        'upper_left': ((-9, 0, 0), (0, 0)), 'upper_right': ((-9, 0, 0), (0, 0)),
        'lower_left': ((-9, 0, 0), (0, 0)), 'lower_right': ((-9, 0, 0), (0, 0)),
        'spine': ((-9, 0, 0), (0, 0)), 'sun': ((-9, 1.5, 0), (0, 0)),
        'claw_left': ((-8.2, -4, -1.5), (0, 0)), 'claw_right': ((-9.8, -4, -1.5), (0, 0)),
        'blade': ((8, -3, 0), (0, 0)), 'hilt': ((8, -3, 0), (0, 0)), 'chain': HIDDEN},
    'greatsword': {
        'upper_left': ((1, -10.5, 0), (180, 0)), 'upper_right': ((-1, -10.5, 0), (180, 0)),
        'lower_left': ((1, 9.5, 0), (180, 0)), 'lower_right': ((-1, 9.5, 0), (180, 0)),
        'spine': ((0, -2.5, 0), (180, 0)), 'sun': ((0, -11, 0), (0, 0)),
        'claw_left': ((1.6, -9.5, -1.5), (0, 0)), 'claw_right': ((-1.6, -9.5, -1.5), (0, 0)),
        'blade': ((0, -3.5, 0), (0, 0)), 'hilt': ((0, -14, 0), (0, 0)), 'chain': HIDDEN},
    'claw_spear': {
        'upper_left': ((-1, 1.5, 0), (0, 45)), 'upper_right': ((1, 1.5, 0), (0, -45)),
        'lower_left': ((1.6, 3.5, 0), (0, 0)), 'lower_right': ((-1.6, 3.5, 0), (0, 0)),
        'claw_left': ((0, 6, .4), (0, 0)), 'claw_right': ((0, 6, .4), (0, 0)),
        'spine': ((0, -3.6, 0), (180, 0)), 'sun': ((0, 5.5, 0), (0, 0)),
        'blade': ((0, 7.5, 0), (0, 0)), 'hilt': ((0, -14.6, 0), (0, 0)), 'chain': ((0, -2.5, 0), (0, 0))},
    'chain_blade': {
        **{n: HIDDEN for n in ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'claw_left', 'claw_right', 'spine', 'sun', 'blade', 'hilt')},
        'wing_up': ((0, GRIP_AT - 8, 0), (0, 0)), 'wing_down': ((0, GRIP_AT - 8, 0), (180, 0)),
        'grip': ((0, GRIP_AT - 8, 0), (0, 0)), 'chain': ((0, GRIP_AT - 8, 0), (0, 0))},
    'banner_spear': {
        **{n: HIDDEN for n in ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'claw_left', 'claw_right', 'chain')},
        'spine': ((0, -4.5, 0), (180, 0)), 'sun': ((0, -5, 0), (0, 0)), 'blade': ((0, 8, 0), (0, 0)), 'hilt': ((0, -14.6, 0), (0, 0)),
        # the flag flies right under the blade (Project Maintainer, 2026-12-19: half
        # way down the shaft was too low); the sun is the guard above the hand
        'ring': ((0, -2, 0), (0, 0)), **{f'flag_{i}': ((0, -2, 0), (0, 0)) for i in range(FLAG_LONG)}},
    'scythe': {
        **{n: HIDDEN for n in ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'claw_left', 'claw_right', 'chain', 'blade')},
        'spine': ((0, -4.5, 0), (180, 0)), 'hilt': ((0, -14.6, 0), (0, 0)), 'mast': ((0, 10, 0), (0, 0)),
        'sun': ((0, 14, 0), (0, 0)), 'reaper': ((0, 14, 0), (0, 0))},
    'crossbow': {
        **{n: HIDDEN for n in ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'claw_left', 'claw_right', 'chain', 'blade', 'spine')},
        'hilt': ((0, -14.6, 0), (0, 0)), 'sun': HIDDEN, 'core': ((0, 5.5, 0), (0, 0)),
        **{n: ((0, 0, 0), (0, 0)) for n in ('stock', 'arm_left', 'arm_right', 'bolt', 'string_left', 'string_right')}},
    # what the main hand holds; dusk is in the other one
    'twin': {
        **{n: HIDDEN for n in (*SHIELD, 'blade', 'hilt', 'chain')},
        'dawn': ((0, 0, 0), (0, 0)), 'dawn_orbit': ((0, 0, 0), (0, 0))},
}
NEW = (*TWIN, 'tower', 'wing_up', 'wing_down', 'grip', 'bar', 'ring', 'reaper', 'mast', *BOW, *(f'flag_{i}' for i in range(FLAG_LONG)), *(f'link_{i}' for i in range(LINKS)))
for poses in FORMS.values():
    for name in NEW:
        poses.setdefault(name, HIDDEN)
def stretched(out):
    """The warglaive flying crosswise at the end of its chain, this far out."""
    poses = {name: HIDDEN for name in FORMS['chain_blade']}
    at = GRIP_AT - 8
    poses |= {'grip': ((0, at, 0), (0, 0)), 'wing_up': ((0, at + out, 0), (0, -90)), 'wing_down': ((0, at + out, 0), (180, -90)),
              'bar': ((0, at + out, 0), (0, 90)), 'sun': ((0, at + out, 0), (0, 0))}
    for i in range(min(LINKS, math.ceil((out - 2) / LINK))):
        poses[f'link_{i}'] = ((0, at + 1.5, 0), (0, 0))
    return poses


def shot(poses):
    """The crossbow with its bolt gone and the string forward."""
    return {**poses, 'bolt': HIDDEN, 'string_left': HIDDEN, 'string_right': HIDDEN, 'cord': ((0, 0, 0), (0, 0))}


def waving(poses, frame):
    """The flag's strips moved in a wave that runs away from the shaft."""
    poses = dict(poses)
    for i in range(FLAG_LONG):
        if poses.get(f'flag_{i}'):
            (x, y, z), turn = poses[f'flag_{i}']
            swing = math.sin(2 * math.pi * frame / WAVES - i * .62)
            poses[f'flag_{i}'] = ((x, y, z + 1.5 * (i / FLAG_LONG) ** .8 * swing), turn)
    return poses


STEPS = 15
MILLIS = 750                                # 15 ticks; also in eg_vanguard_forms_morph.js,
                                            # and the arms in assets/egsf/player_animation/triform_*.json
GUARD = 5.5                                 # the shield's height beside the sword
FAR = 10                                    # how far to the left hand, along z


def whole_shield(angle, off, up, squeeze, exact):
    """The shield as one piece, turned in its own plane, off to the left hand.
    Hanging arms turn a held item so that its z axis points at the other hand."""
    angle = angle if exact else step(angle)
    a, out = math.radians(angle), {}
    for name in SHIELD:
        x, y = PIVOT[name][0] - 8, PIVOT[name][1] - 8 + (1.5 if name == 'sun' else 0)
        spikes = name.startswith('claw')            # folded behind, they stay upright
        px, py = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        if spikes:
            px, py = x, y - 4
        px -= math.copysign(squeeze, px) if abs(px) > 1 else 0
        out[name] = ((8 + px - PIVOT[name][0], 8 + py + up - PIVOT[name][1], off - (1.5 if spikes else 0)),
                     (0, 0 if spikes else angle))
    return out


def span(t, start, stop):
    return ease(min(1, max(0, (t - start) / (stop - start))))


def change(index, t, exact=False):
    """Poses of change 0 (shield onto the sword), 1 (greatsword to spear),
    2 (spear back to sword and shield) or 3 (greatsword to chain blade), t from
    0 to 1. Extra forms only need a change from the greatsword: see path()."""
    if index == 3:
        great, chain = dict(FORMS['greatsword']), dict(FORMS['chain_blade'])
        # everything folds towards the grip and goes out of sight behind the blades,
        # which open from behind the plates
        at = GRIP_AT - 8
        for name in ('upper_left', 'upper_right', 'lower_left', 'lower_right'):
            away = -1 if name.endswith('left') else 1
            chain[name] = ((great[name][0][0] - away * 2.5, at + (3 if name.startswith('upper') else -3), 0), great[name][1])
        chain |= {'blade': ((0, -13, 0), (0, 0)), 'hilt': ((0, -9, 0), (0, 0)), 'sun': ((0, at, 0), (0, 0)),
                  'spine': great['spine'], 'claw_left': great['claw_left'], 'claw_right': great['claw_right']}
        great |= {'wing_up': ((0, at - 5, -1), (0, 0)), 'wing_down': ((0, at + 5, -1), (180, 0)), 'grip': ((0, at, 0), (0, 0))}
        out = between(great, chain, t)
        for name, gone in (('claw_left', .25), ('claw_right', .25), ('spine', .4), ('blade', .6), ('hilt', .72), ('lower_left', .74),
                           ('lower_right', .74), ('upper_left', .8), ('upper_right', .8), ('sun', .88)):
            if t > gone:
                out[name] = None
        for name, starts in (('wing_up', .2), ('wing_down', .2), ('grip', .5)):
            if t < starts:
                out[name] = None
        return out
    if index == 4:
        # the plates slide up the shaft and shut behind the sun, the flag rolls out
        great, banner = dict(FORMS['greatsword']), waving(FORMS['banner_spear'], 0)
        for name in ('upper_left', 'upper_right', 'lower_left', 'lower_right'):
            away = -1 if name.endswith('left') else 1
            (x, y, z), turned = great[name]
            banner[name] = ((x - away * 2.8, y + 7, z), turned)
        banner |= {'claw_left': great['claw_left'], 'claw_right': great['claw_right']}
        great['ring'] = banner['ring']
        for i in range(FLAG_LONG):
            (x, y, z), turned = banner[f'flag_{i}']
            great[f'flag_{i}'] = ((i + .7, y, 0), turned)
        out = between(great, banner, t)
        for name, gone in (('claw_left', .25), ('claw_right', .25), ('lower_left', .6), ('lower_right', .6), ('upper_left', .72), ('upper_right', .72)):
            if t > gone:
                out[name] = None
        for name in ('ring', *(f'flag_{i}' for i in range(FLAG_LONG))):
            if t < .4:
                out[name] = None
        return out
    if index == 5:
        # the sword sinks into the shaft, the sun carries the head up, and the
        # crescents swing out from behind the plates
        great, scythe = dict(FORMS['greatsword']), dict(FORMS['scythe'])
        for name in ('upper_left', 'upper_right', 'lower_left', 'lower_right'):
            away = -1 if name.endswith('left') else 1
            (x, y, z), turned = great[name]
            scythe[name] = ((x - away * 2.8, y + 8, z), turned)
        scythe |= {'claw_left': great['claw_left'], 'claw_right': great['claw_right'], 'blade': ((0, -11, 0), (0, 0))}
        great |= {'mast': ((0, -2, 0), (0, 0)), 'reaper': ((5, 2, -1.2), (0, 0))}
        out = between(great, scythe, t)
        for name, gone in (('claw_left', .25), ('claw_right', .25), ('blade', .6), ('lower_left', .6), ('lower_right', .6), ('upper_left', .72), ('upper_right', .72)):
            if t > gone:
                out[name] = None
        for name in ('mast', 'reaper'):
            if t < .3:
                out[name] = None
        return out
    if index == 6:
        # the body runs out over the blade, the plates swing wide and lock as the
        # bow's arms, the sun climbs up the body and fills with lava
        great, bow = dict(FORMS['greatsword']), shot(FORMS['crossbow'])
        for name in ('upper_left', 'upper_right', 'lower_left', 'lower_right'):
            away = -1 if name.endswith('left') else 1
            (x, y, z), turned = great[name]
            bow[name] = ((x + away * 1.5, y + (12 if name.startswith('upper') else -4), z), turned)
        bow |= {'claw_left': great['claw_left'], 'claw_right': great['claw_right'], 'blade': ((0, -12, 0), (0, 0)), 'spine': great['spine'], 'sun': bow['core']}
        great |= {'stock': ((0, -7, 0), (0, 0)), 'core': great['sun'], 'arm_left': ((5, -9, -.4), (0, 0)), 'arm_right': ((-5, -9, -.4), (0, 0))}
        out = between(great, bow, t)
        for name, gone in (('claw_left', .25), ('claw_right', .25), ('spine', .45), ('blade', .6), ('lower_left', .55), ('lower_right', .55), ('upper_left', .7), ('upper_right', .7), ('sun', .6)):
            if t > gone:
                out[name] = None
        for name, starts in (('stock', .3), ('arm_left', .45), ('arm_right', .45), ('core', .6), ('cord', .9)):
            if t < starts:
                out[name] = None
        return out
    if index == 7:
        # the plates fold in, and out of the great blade come two: dawn stays in
        # the hand, dusk goes over to the other one
        great, twin = dict(FORMS['greatsword']), dict(FORMS['twin'])
        for name in ('upper_left', 'upper_right', 'lower_left', 'lower_right'):
            away = -1 if name.endswith('left') else 1
            (x, y, z), turned = great[name]
            twin[name] = ((x - away * 2.6, y - (8 if name.startswith('upper') else 1), z), turned)
        twin |= {'claw_left': great['claw_left'], 'claw_right': great['claw_right'], 'spine': ((0, -9, 0), (180, 0)),
                 'blade': ((0, -12, 0), (0, 0)), 'hilt': great['hilt'], 'sun': ((0, -13, 0), (0, 0)), 'dusk': ((0, 0, FAR), (0, 0))}
        great |= {'dawn': ((0, -1, .9), (0, 0)), 'dusk': ((0, -1, -.9), (0, 0))}
        out = between(great, twin, t)
        for name, gone in (('claw_left', .25), ('claw_right', .25), ('spine', .5), ('blade', .5), ('hilt', .4), ('sun', .62), ('lower_left', .55),
                           ('lower_right', .55), ('upper_left', .62), ('upper_right', .62)):
            if t > gone:
                out[name] = None
        for name in ('dawn', 'dusk'):
            if t < .28:
                out[name] = None
        if t < .8:
            out['dawn_orbit'] = None
        return out
    great, spear = FORMS['greatsword'], FORMS['claw_spear']
    sword = {'blade': ((0, -14, 0), (0, 0)), 'hilt': ((0, -14, 0), (0, 0)), 'chain': None}
    if index == 1:
        return between(great, spear, t)
    if index == 0:
        # turn it upside down on the way over, dock it, then everything locks
        turn, near, lock = span(t, 0, .5), span(t, .3, .66), span(t, .66, .92)
        out = whole_shield(180 * turn, FAR * (1 - near), GUARD + (-2.5 - GUARD) * near, lock, exact)
        mix = lambda p, q, k: tuple(a + (b - a) * k for a, b in zip(p, q))
        low = out['sun'][0]
        out['sun'] = (mix(low, (0, -11, 0), lock), (0, 0))
        for name in ('claw_left', 'claw_right'):
            out[name] = (mix(out[name][0], great[name][0], near), (0, 0))
        out['blade'] = (mix(sword['blade'][0], great['blade'][0], span(t, .6, .88)), (0, 0))
        out['hilt'], out['chain'] = sword['hilt'], None
        return out
    # the claws fold into the greatsword, then the docking runs backwards
    if t < .4:
        return between(spear, great, t / .4)
    return change(0, 1 - (t - .4) / .6, exact)


# ---- shield to dusk, sword to dawn ---------------------------------------------
# 永晝 and 晨昏 change into each other directly, each hand for itself (Project
# Maintainer, 2026-12-20), not by way of the greatsword. The old piece draws in
# towards the middle of the guard and the new one grows out of it. Backwards it
# is the way back.
SUN_AT = 9.5                                # model y of the sun on the shield alone
SWAP_LIFT = SUN_AT - TWIN_MID


def clipped(elements, low, high):
    """The boxes between two heights, cut where they cross them."""
    out = []
    for e in elements:
        y0, y1 = e['from'][1], e['to'][1]
        a, z = max(y0, low), min(y1, high)
        if z - a < .05:
            continue
        if a > y0 or z < y1:
            if 'rotation' in e:
                continue
            e = {**e, 'from': [e['from'][0], a, e['from'][2]], 'to': [e['to'][0], z, e['to'][2]], 'faces': dict(e['faces'])}
            for side in ('north', 'south', 'east', 'west'):
                if side in e['faces']:
                    f = e['faces'][side]
                    assert 'rotation' not in f, 'a turned face cannot be cut'
                    u0, v0, u1, v1 = f['uv']
                    each = (v1 - v0) / (y1 - y0)
                    e['faces'][side] = {**f, 'uv': [u0, v0 + (y1 - z) * each, u1, v1 - (a - y0) * each]}
            f = e['faces'].get('south')
            if f and e['to'][2] - e['from'][2] > .1:            # no looking into the cut
                u0, v0, u1, v1 = f['uv']
                for side, cut, v in (('up', z < y1, v0), ('down', a > y0, v1 - 16 / ATLAS)):
                    if cut:
                        e['faces'][side] = {'uv': [u0, v, u1, v + 16 / ATLAS], 'texture': f['texture']}
        out.append(e)
    return out


def swap(b, hand, t):
    """The model in the main ('dawn') or off hand ('dusk'), t from 0 (永晝) to 1."""
    none = {n: None for n in b.parts}
    if hand == 'dusk':
        down, up = -SWAP_LIFT * ease(t), SWAP_LIFT * (1 - ease(t))
        old = {n: ((m[0] + 9, m[1] + down, m[2]), turned) for n, (m, turned) in ((n, FORMS['sword_shield'][n]) for n in SHIELD)}
        k = span(t, .1, .55)
        for name in ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'claw_left', 'claw_right'):
            (x, y, z), turned = old[name]
            old[name] = ((x + (1 if name.endswith('left') else -1) * 2.4 * k, y, z), turned)
        top, foot, gone = 12, 19, .58
    else:
        held = change(2, 1)                     # the sword as it is in the hand
        up, old = 0, {n: held[n] for n in ('blade', 'hilt')}
        top, foot, gone = 20, 11, .62
    middle = TWIN_MID + up
    left = 1 - span(t, .1, .6)
    model = to_model(b, {**none, **old})
    body = clipped(model['elements'], middle - foot * left - .5, middle + top * left + .5) if t < gone else []
    if t > .26:
        grown = to_model(b, {**none, hand: ((0, up, 0), (0, 0))})['elements']
        body += clipped(grown, middle - 1.5 - 9.5 * span(t, .25, .75), middle + 1.5 + 15.6 * span(t, .3, .95))
    model['elements'] = body
    return model


def rotation(axis, degrees):
    return np.rint(preview_weapon.rot(axis, degrees))


def face_points(f, t, side):
    """Texture corners 0-3 as the game numbers them: top left, bottom left,
    bottom right, top right."""
    a, b, c = [np.array(p, float) for p in preview_weapon.corners(list(f) + list(t), side)]
    return [a, c, b + c - a, b]


def quarter(e, axis, turns, pivot):
    """The box turned by quarter turns, with its faces moved along."""
    m = rotation(axis, 90 * turns)
    p = np.array(pivot, float)
    ends = [m @ (np.array(e[k]) - p) + p for k in ('from', 'to')]
    f, t = np.minimum(*ends), np.maximum(*ends)
    faces = {}
    for side, (uv, r) in e['faces'].items():
        old = [m @ (q - p) + p for q in face_points(e['from'], e['to'], side)]
        for new in SIDES:
            got = face_points(f, t, new)
            match = [next((i for i in range(4) if np.allclose(g, old[i], atol=1e-6)), None) for g in got]
            if None not in match and len(set(match)) == 4:
                shift = match[0]
                assert all(match[i] == (i + shift) % 4 for i in range(4))
                faces[new] = (uv, (r + shift) % 4)
    return {**e, 'from': list(f), 'to': list(t), 'faces': faces}


def place(e, pivot, move, turn):
    """A box in a pose, with angles in steps of 22.5."""
    flip, roll = step(turn[0]), step(turn[1])
    # only one free axis per box: whichever is not a quarter turn
    out, free = e, None
    for axis, angle in (('x', flip), ('z', roll)):
        quarters = round(angle / 90)
        rest = angle - quarters * 90
        if quarters % 4:
            out = quarter(out, axis, quarters % 4, pivot)
        if rest:
            assert free is None, 'two free turns at once'
            free = (axis, rest)
    out = dict(out)
    out['from'], out['to'] = [a + m for a, m in zip(out['from'], move)], [a + m for a, m in zip(out['to'], move)]
    if 'rotation' in e:                     # leans by itself, so its part never turns
        assert free is None and out['faces'] is e['faces'], 'a leaning box cannot turn'
        out['rotation'] = {**e['rotation'], 'origin': [a + m for a, m in zip(e['rotation']['origin'], move)]}
    if free:
        out['rotation'] = {'origin': [p + m for p, m in zip(pivot, move)], 'axis': free[0], 'angle': free[1]}
    return out


def to_model(b, poses):
    elements = []
    for name, pose in poses.items():
        if pose is None:
            continue
        for e in b.parts[name]:
            p = place(e, PIVOT[name], *pose)
            j = {'name': name, 'from': [round(float(v), 3) for v in p['from']], 'to': [round(float(v), 3) for v in p['to']]}
            if 'rotation' in p:
                j['rotation'] = {'origin': [round(float(v), 3) for v in p['rotation']['origin']], 'axis': p['rotation']['axis'], 'angle': p['rotation']['angle']}
            if p['glow']:
                j['forge_data'] = {'block_light': 15, 'sky_light': 15}
            j['faces'] = {s: {'uv': [v * 16 / ATLAS for v in uv], 'texture': ('#5' if e.get('light') else '#4') if e.get('tower') else ('#3' if e.get('light') else '#2') if e.get('own') else '#1' if e.get('light') else '#0', **({'rotation': r * 90} if r else {})} for s, (uv, r) in p['faces'].items()}
            elements.append(j)
    return {'credit': 'Expedition Guild, scripts/art/build_triform.py', 'texture_size': [ATLAS, ATLAS], 'textures': {'0': 'triform', '1': 'triform_light'}, 'elements': elements}


# when each part starts and stops moving, 0-1: a mechanism, not a cross fade
TIMING = {'upper_left': (.1, .9), 'upper_right': (.1, .9), 'lower_left': (.2, .85), 'lower_right': (.2, .85),
          'spine': (0, .55), 'sun': (.45, 1), 'blade': (0, .7), 'hilt': (0, .5), 'chain': (.8, 1), 'claw_left': (.3, .9), 'claw_right': (.3, .9),
          'wing_up': (.2, .9), 'wing_down': (.2, .9), 'grip': (0, 1), 'bar': (0, 1), 'ring': (0, 1), 'reaper': (.3, .95), 'mast': (.1, .8), **{n: (.3, .9) for n in BOW},
          'core': (.45, 1), **{n: (.2, .8) for n in TWIN}, 'dusk': (.35, 1), 'tower': (.2, .8),
          **{f'flag_{i}': (.4, .7 + .025 * i) for i in range(FLAG_LONG)}, **{f'link_{i}': (.8, 1) for i in range(LINKS)}}


def between(a, b, t):
    out = {}
    for name in a:
        start, stop = TIMING[name]
        k = ease(min(1, max(0, (t - start) / (stop - start))))
        if a[name] is None or b[name] is None:
            out[name] = b[name] if k >= .5 else a[name]
            continue
        (m0, r0), (m1, r1) = a[name], b[name]
        move = [p + (q - p) * k for p, q in zip(m0, m1)]
        flip = roll = k
        if r0[0] != r1[0] and r0[1] != r1[1]:   # one axis at a time
            first, second = min(1, k / .6), max(0, (k - .6) / .4)
            flip, roll = (first, second) if abs(r1[1]) > abs(r0[1]) else (second, first)
        out[name] = (tuple(move), (r0[0] + (r1[0] - r0[0]) * flip, r0[1] + (r1[1] - r0[1]) * roll))
    return out


# ---- Blockbench ----------------------------------------------------------------

def uid(*key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'egsf/triform/' + '/'.join(map(str, key))))


def to_bbmodel(b, png):
    """One bone per part, at rest as sword and shield; two animations."""
    import base64
    rest = change(0, 0, True)
    elements, outliner = [], []
    for name, boxes in b.parts.items():
        move = (rest.get(name) or ((0, 0, 0), (0, 0)))[0]
        ids = []
        for i, e in enumerate(boxes):
            ids.append(uid(name, i))
            elements.append({'name': name, 'type': 'cube', 'uuid': ids[-1], 'box_uv': False, 'rescale': False, 'locked': False,
                             'from': [float(v + m) for v, m in zip(e['from'], move)], 'to': [float(v + m) for v, m in zip(e['to'], move)],
                             'autouv': 0, 'color': len(outliner) % 8, 'origin': [float(p + m) for p, m in zip(PIVOT[name], move)],
                             'faces': {s: ({'uv': e['faces'][s][0], 'texture': 0} if s in e['faces'] else {'uv': [0, 0, 0, 0], 'texture': None}) for s in SIDES}})
        outliner.append({'name': name, 'uuid': uid('bone', name), 'origin': [float(p + m) for p, m in zip(PIVOT[name], move)], 'rotation': [0, 0, 0],
                         'export': True, 'isOpen': False, 'visibility': True, 'children': ids})
    animations = []
    order = ['sword_shield', 'greatsword', 'claw_spear', 'sword_shield']
    for n, (a, z) in enumerate(zip(order, order[1:])):
        animators = {}
        for name in b.parts:
            keys = []
            base = (rest.get(name) or ((0, 0, 0), (0, 0)))[0]
            for i in range(STEPS + 1):
                t = i / STEPS
                pose = change(n, t, True).get(name)
                data = {'rotation': (0, 0, 0), 'position': (0, 0, 0), 'scale': (0, 0, 0) if pose is None else (1, 1, 1)}
                if pose:
                    data['position'] = [pose[0][k] - base[k] for k in range(3)]
                    data['rotation'] = [pose[1][0], 0, pose[1][1]]
                    data['position'][0] *= -1           # Blockbench animates x mirrored
                    data['rotation'][0] *= -1
                for channel, v in data.items():
                    keys.append({'channel': channel, 'data_points': [{k: f'{float(x):.4f}' for k, x in zip('xyz', v)}], 'uuid': uid(n, name, i, channel),
                                 'time': round(t * MILLIS / 1000, 3), 'color': -1, 'interpolation': 'linear'})
            animators[uid('bone', name)] = {'name': name, 'type': 'bone', 'keyframes': keys}
        animations.append({'uuid': uid('animation', n), 'name': f'{n + 1}_{a}_to_{z}', 'loop': 'hold', 'override': False, 'length': MILLIS / 1000, 'snapping': 20,
                           'selected': n == 0, 'anim_time_update': '', 'blend_weight': '', 'start_delay': '', 'loop_delay': '', 'animators': animators})
    return {'meta': {'format_version': '4.10', 'model_format': 'free', 'box_uv': False}, 'name': 'vanguard_triform_v7', 'resolution': {'width': ATLAS, 'height': ATLAS},
            'elements': elements, 'outliner': outliner,
            'textures': [{'name': 'triform.png', 'id': '0', 'uuid': uid('texture'), 'width': ATLAS, 'height': ATLAS, 'uv_width': ATLAS, 'uv_height': ATLAS,
                          'render_mode': 'default', 'internal': True, 'saved': False, 'source': 'data:image/png;base64,' + base64.b64encode(png).decode()}],
            'animations': animations}


def tier_sheet(b, tier):
    """The sheet in a tier's colours: every texel is a ramp colour, so look it up."""
    out = b.sheet.copy()
    where = (np.mgrid[:ATLAS, :ATLAS][0] % 60) / 59
    light = flow_colour(tier, where)
    for kind, ramp in RAMPS.items():
        for i, colour in enumerate(ramp):
            spot = (b.sheet[..., :3] == np.array(colour, 'uint8')).all(-1) & (b.sheet[..., 3] > 0)
            if kind == 'energy' and 'power' in TIERS[tier]:
                new = TIERS[tier]['power'][i]
            elif kind == 'energy':
                new = (light * (.62, 1, 1, 1)[i] + (255 - light) * (0, 0, .5, .86)[i])[spot]
            elif kind not in TIERS[tier]:       # steel is the same in every tier
                continue
            else:
                new = TIERS[tier][kind][i]
            out[spot, :3] = np.clip(new, 0, 255)
    return out


def light_frames(b, tier='F'):
    """The glowing texels alone: a wave of light runs up the weapon."""
    if not hasattr(b, 'frames'):
        b.frames = {}
    if tier not in b.frames:
        yy = np.mgrid[:ATLAS, :ATLAS][0]
        power = np.zeros((ATLAS, ATLAS), bool)
        for colour in RAMPS['energy']:
            power |= (b.sheet[..., :3] == np.array(colour, 'uint8')).all(-1)
        sheet, low = tier_sheet(b, tier), flow_colour(tier, (yy % 60) / 59)
        high = np.array(TIERS[tier]['hot'], float) if 'hot' in TIERS[tier] else 255 - (255 - low) * .22
        made = []
        for i in range(8):
            f = sheet.copy()
            wave = ((.5 + .5 * np.cos(2 * math.pi * (yy / 22 + i / 8))) ** 2)[..., None]
            base = sheet[..., :3] if 'power' in TIERS[tier] else low            # lava keeps its crust
            reach = .3 if 'power' in TIERS[tier] else 1
            f[..., :3] = np.clip(np.where(power[..., None], base + (high - base) * wave * reach, f[..., :3] + 22 * wave - 6), 0, 255)
            f[~b.light] = 0
            made.append(f)
        b.frames[tier] = made
    return b.frames[tier]


# ---- the probe's models --------------------------------------------------------
# item of each form, and where the hand holds it (model y, at x = z = 8)
GAME_FORMS = [('sword_shield', 'egsf:triform_sword', -9.5), ('greatsword', 'egsf:triform_greatsword', -9.5),
         ('claw_spear', 'egsf:triform_spear', -4.5), ('chain_blade', 'egsf:triform_chain', GRIP_AT),
         ('banner_spear', 'egsf:triform_banner', -4.5), ('scythe', 'egsf:triform_scythe', -9),      # near the foot, or it cuts through the body in a swing
         ('crossbow', 'egsf:triform_crossbow', -3.5), ('twin', 'egsf:triform_twin', -9.5)]     # behind the nut, the hilt is its stock
# Where vanilla puts the middle of a handheld item's grip, in hand space, and
# how it turns the sprite. Our weapons stand upright, the sprite leans 45 degrees.
HAND = {'thirdperson_righthand': ((0, -1.5, 1.4), 55, 1.3), 'firstperson_righthand': ((1.1, -2.5, -1), 25, 1.0)}
# The crossbow lies flat and points away from the arm, as vanilla's crossbow
# model does: the hand, turn around x and z, size.
FLAT = {'crossbow': {'thirdperson_righthand': ((0, -.5, -1), (-90, -15), .85), 'firstperson_righthand': ((-1, -1, -1), (-86, 4), .8)}}


# The shield on the left arm, written for the right one as every off hand item.
SHIELD_SHOWN = {
    # 25 units tall in the hand, 烈焰壁壘 has 28. Clear of the body by 1.4 in
    # every Better Combat sword swing with the arm held as in
    # player_animation/triform_guard.json; with the arm swinging freely none
    # of 720 placements was (simulated from its animation files, 2026-12-19).
    'thirdperson_righthand': {'rotation': [90, 110, 0], 'translation': [4, 0, 3], 'scale': [1.2] * 3},
    # low and to the left: 7% of the view, it was 30%
    'firstperson_righthand': {'rotation': [0, 165, 5], 'translation': [7, -7, -4], 'scale': [.95] * 3},
    'gui': {'scale': [.72] * 3}, 'fixed': {'rotation': [0, 180, 0], 'scale': [.72] * 3},
    'ground': {'translation': [0, 3, 0], 'scale': [.5] * 3}}


def turned_between(a, b, k):
    """The rotation a share k of the way from a to b."""
    d = a.T @ b
    angle = math.acos(np.clip((np.trace(d) - 1) / 2, -1, 1))
    if angle < 1e-6:
        return a
    x, y, z = np.array([d[2, 1] - d[1, 2], d[0, 2] - d[2, 0], d[1, 0] - d[0, 1]]) / (2 * math.sin(angle))
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return a @ (np.eye(3) + math.sin(angle * k) * cross + (1 - math.cos(angle * k)) * cross @ cross)


def flat_display(shown, form, grip, k):
    """Lays the weapon down: k is 0 for a blade held upright, 1 for the form's own way."""
    for context, (hand, (x, z), scale) in FLAT[form].items():
        at, lean, size = HAND[context]
        m = turned_between(preview_weapon.rot('y', -90) @ preview_weapon.rot('z', lean - 45), preview_weapon.rot('x', x) @ preview_weapon.rot('z', z), k)
        size += (scale - size) * k
        move = np.array(at) + (np.array(hand) - np.array(at)) * k - m @ np.array([0, (grip - 8) * size, 0])
        if context.startswith('first'):     # dips on the way, or it swings through the crosshair
            move[1] -= 5 * math.sin(math.pi * k)
        angles = (math.atan2(-m[1, 2], m[2, 2]), math.asin(np.clip(m[0, 2], -1, 1)), math.atan2(-m[0, 1], m[0, 0]))
        shown[context] = {'rotation': [round(math.degrees(v), 2) for v in angles], 'translation': [round(float(v), 3) for v in move], 'scale': [round(size, 4)] * 3}
    return shown


def clipped_x(elements, low, high):
    """The boxes between two x, cut where they cross them; a box with a turned
    face shows only when it is all inside."""
    out = []
    for e in elements:
        x0, x1 = e['from'][0], e['to'][0]
        a, z = max(x0, low), min(x1, high)
        if z - a < .05:
            continue
        if a > x0 or z < x1:
            if 'rotation' in e or any('rotation' in f for f in e['faces'].values()):
                continue
            e = {**e, 'from': [a, e['from'][1], e['from'][2]], 'to': [z, e['to'][1], e['to'][2]], 'faces': dict(e['faces'])}
            for side in ('south', 'north', 'up', 'down'):
                if side in e['faces']:
                    f = e['faces'][side]
                    u0, v0, u1, v1 = f['uv']
                    each = (u1 - u0) / (x1 - x0)
                    # the north face runs from +x, the others from -x
                    cut = (u0 + (x1 - z) * each, u1 - (a - x0) * each) if side == 'north' else (u0 + (a - x0) * each, u1 - (x1 - z) * each)
                    e['faces'][side] = {**f, 'uv': [cut[0], v0, cut[1], v1]}
            f = e['faces'].get('south')
            if f:                                   # no looking into the cut
                u0, v0, u1, v1 = f['uv']
                for side, cut, u in (('west', a > x0, u0), ('east', z < x1, u1 - 16 / ATLAS)):
                    if cut:
                        e['faces'][side] = {'uv': [u, v0, u + 16 / ATLAS, v1], 'texture': f['texture']}
        out.append(e)
    return out


def expand(b, great, t):
    """碎星 opening into the tower (Project Maintainer, 2026-12-21: out of the
    blade): a strip of the tower the width of the blade, then wider to its full
    width, while the greatsword goes; t from 0 to 1."""
    tower = to_model(b, TOWER)['elements']
    middle, half = TOWER_TOP - TOWER_HIGH / 2, TOWER_HIGH / 2
    tall = 6 + (half - 6) * span(t, .05, .5)
    wide = 1.2 + 7.3 * span(t, .15, .9)
    body = clipped(tower, middle - tall, middle + tall) if t > .05 else []
    body = clipped_x(body, 8 - wide, 8 + wide)
    if t < .4:
        body += to_model(b, great)['elements']
    return {**to_model(b, {}), 'elements': body}


def blended(a, b, k):
    """A display k of the way from a to b, turning the short way round."""
    out = {n: (a if k < .5 else b)[n] for n in a if n not in HAND}
    for context in HAND:
        p, q = a[context], b[context]
        m = turned_between(turned_by(p), turned_by(q), k)
        angles = (math.atan2(-m[1, 2], m[2, 2]), math.asin(np.clip(m[0, 2], -1, 1)), math.atan2(-m[0, 1], m[0, 0]))
        out[context] = {'rotation': [round(math.degrees(v), 2) for v in angles],
                        'translation': [round(p['translation'][i] + (q['translation'][i] - p['translation'][i]) * k, 3) for i in range(3)],
                        'scale': [round(p['scale'][0] + (q['scale'][0] - p['scale'][0]) * k, 4)] * 3}
    return out


def growing(b, poses, grip, share):
    """The model of a form grown out of its grip by share (0-1), cut flat."""
    model = to_model(b, poses)
    low, high = extent(model)
    bottom, top = grip - (grip - low) * share - .01, grip + (high - grip) * share + .01
    # a box with a turned face cannot be cut: it shows once it is all inside
    turned = [e for e in model['elements'] if 'rotation' in e or any('rotation' in f for f in e['faces'].values())]
    whole = [e for e in turned if e['from'][1] >= bottom and e['to'][1] <= top]
    model['elements'] = clipped([e for e in model['elements'] if e not in turned], bottom, top) + whole
    return model


def path(a, b):
    """The 14 step models for a change from form a to form b (numbers in GAME_FORMS).
    The greatsword is the hub: an extra form closes into it and opens again, so
    each needs only its own steps."""
    names = [n for n, _, _ in GAME_FORMS]
    # 永晝 (the tower shield since 2026-12-21) opens out of the greatsword's blade
    own = {(1, 0): 0, (1, 2): 2, **{(1, n): n for n in range(3, len(names))}}
    if (a, b) in own:
        return [f'{names[own[a, b]]}_{s}' for s in range(1, STEPS)]
    if (b, a) in own:
        return path(b, a)[::-1]
    return path(a, 1)[1::2] + path(1, b)[1::2]


def turned_by(shown):
    x, y, z = shown.get('rotation', (0, 0, 0))
    return preview_weapon.rot('x', x) @ preview_weapon.rot('y', y) @ preview_weapon.rot('z', z)


def swap_display(sword, k):
    """Off hand: from the shield's place on the arm to dusk's grip in the hand.
    The held point of swap()'s model runs down evenly with k = ease(t)."""
    out = {n: (SHIELD_SHOWN if k < .5 else sword)[n] for n in ('gui', 'fixed', 'ground')}
    grip = np.array([0, GAME_FORMS[7][2] - 8, 0])
    for context in HAND:
        a, z = SHIELD_SHOWN[context], sword[context]
        hand = np.array(z['translation']) + turned_by(z) @ grip * z['scale'][0]
        at = np.array(a['translation']) + (hand - np.array(a['translation'])) * k
        m, size = turned_between(turned_by(a), turned_by(z), k), a['scale'][0] + (z['scale'][0] - a['scale'][0]) * k
        angles = (math.atan2(-m[1, 2], m[2, 2]), math.asin(np.clip(m[0, 2], -1, 1)), math.atan2(-m[0, 1], m[0, 0]))
        out[context] = {'rotation': [round(math.degrees(v), 2) for v in angles], 'translation': [round(float(v), 3) for v in at - m @ grip * k * size], 'scale': [round(size, 4)] * 3}
    return out


def lowest(model):
    """The number in OPEN of the tier the plain model is made in."""
    return next((OPEN.index(t) for form, t in FLOOR.items() if model.startswith(form)), 0)


def own_look(model):
    """The colours of a form that has no tiers, or None."""
    return next((look for form, look in OWN.items() if model.startswith(form)), None)


def coloured(model, n):
    """The file of a model for tier number n."""
    return model if model == 'nothing' or own_look(model) or n <= lowest(model) else f'{OPEN[n].lower()}/{model}'


def display(grip, low, high, small=1):
    """Transforms that put the grip in the hand and the weapon across a slot.
    small: the model is stored at this size, see packed()."""
    out = {}
    for context, (hand, lean, scale) in HAND.items():
        turn = preview_weapon.rot('y', -90) @ preview_weapon.rot('z', lean - 45)
        move = np.array(hand) - turn @ np.array([0, (grip - 8) * scale / small, 0])
        out[context] = {'rotation': [0, -90, lean - 45], 'translation': [round(float(v), 3) for v in move], 'scale': [round(scale / small, 4)] * 3}
    size, middle = 21 / (high - low), (high + low) / 2 - 8
    for context, share, turn in (('gui', 1, [0, 0, -45]), ('fixed', .95, [0, 180, -45]), ('ground', .6, [0, 0, -45])):
        s = min(round(size * share, 3), 1)
        m = preview_weapon.rot('x', turn[0]) @ preview_weapon.rot('y', turn[1]) @ preview_weapon.rot('z', turn[2])
        move = -(m @ np.array([0, middle * s, 0])) + (np.array([0, 3, 0]) if context == 'ground' else 0)
        out[context] = {'rotation': turn, 'translation': [round(float(v), 3) for v in move], 'scale': [s] * 3}
    return out


def packed(model, grip):
    """A model too long for the -16 to 32 box, stored smaller with its grip near
    the bottom; display() makes it the right size again. Returns the size too."""
    ys = [v for e in model['elements'] for v in (e['from'][1], e['to'][1])]
    small = min(1, 47.5 / (max(ys) - min(ys)))
    low = -15.8 + (grip - min(ys)) * small
    def put(p):
        return [round(v, 3) for v in (8 + (p[0] - 8) * small, low + (p[1] - grip) * small, 8 + (p[2] - 8) * small)]
    for e in model['elements']:
        e['from'], e['to'] = put(e['from']), put(e['to'])
        if 'rotation' in e:
            e['rotation']['origin'] = put(e['rotation']['origin'])
    return model, low, small


def extent(model):
    ys = [v for e in model['elements'] for v in (e['from'][1], e['to'][1])]
    return min(ys), max(ys)


def game_model(b, poses, shown, m=None):
    m = m or to_model(b, poses)
    m['textures'] = {'0': 'egsf:item/vanguard_triform_f', '1': 'egsf:item/vanguard_triform_f_light', 'particle': 'egsf:item/vanguard_triform_f',
                     '4': 'egsf:item/vanguard_tower_f', '5': 'egsf:item/vanguard_tower_f_light'}
    m['gui_light'] = 'front'
    used = [v for e in m['elements'] for v in e['from'] + e['to']]
    assert not used or -16 <= min(used) and max(used) <= 32, ('out of range', min(used), max(used))
    m['display'] = shown
    return m


def write_pack(b):
    root = 'kubejs/assets'
    def save(space, path, model):
        plain = path.split('/')[-1]
        if path.startswith('triform/') and path.count('/') == 1 and (lowest(plain) or own_look(plain)):
            model['textures'] = textures(own_look(plain) or OPEN[lowest(plain)], plain)
        path = f'{root}/{space}/models/item/{path}.json'
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(model, f, separators=(',', ':'))
    def textures(tier, model=''):
        name, twin = 'egsf:item/vanguard_triform_' + tier.lower(), 'egsf:item/vanguard_twin_' + tier.lower()
        tower = 'egsf:item/vanguard_tower_' + tier.lower()
        return {'0': name, '1': name + '_light', 'particle': name, '4': tower, '5': tower + '_light',
                **({'2': twin, '3': twin + '_light'} if model.startswith('twin') else {})}
    for tier in (*OPEN, *OWN.values()):
        texture = f'{root}/egsf/textures/item/vanguard_triform_{tier.lower()}'
        Image.fromarray(tier_sheet(b, tier)).save(f'{texture}.png')
        Image.fromarray(np.vstack(light_frames(b, tier))).save(f'{texture}_light.png')
        with open(f'{texture}_light.png.mcmeta', 'w') as f:
            json.dump({'animation': {'frametime': 2, 'interpolate': True}}, f, indent=2)
            f.write('\n')
    for tier in OPEN[OPEN.index(FLOOR['twin']):]:
        sheet, frames = twin_sheets(b, tier)
        texture = f'{root}/egsf/textures/item/vanguard_twin_{tier.lower()}'
        Image.fromarray(sheet).save(f'{texture}.png')
        Image.fromarray(np.vstack(frames)).save(f'{texture}_light.png')
        with open(f'{texture}_light.png.mcmeta', 'w') as f:
            json.dump({'animation': {'frametime': 2, 'interpolate': True}}, f, indent=2)
            f.write('\n')
    for tier in OPEN:
        sheet, frames = tower_sheet(b, tier)
        texture = f'{root}/egsf/textures/item/vanguard_tower_{tier.lower()}'
        Image.fromarray(sheet).save(f'{texture}.png')
        Image.fromarray(np.vstack(frames)).save(f'{texture}_light.png')
        with open(f'{texture}_light.png.mcmeta', 'w') as f:
            json.dump({'animation': {'frametime': 2, 'interpolate': True}}, f, indent=2)
            f.write('\n')
    def tint(name):
        """The model in the other tiers' colours."""
        for tier in () if own_look(name) else OPEN[lowest(name) + 1:]:
            save('egsf', f'triform/{tier.lower()}/{name}', {'parent': f'egsf:item/triform/{name}', 'textures': textures(tier, name)})
    def overrides(name, groups):
        """groups: (conditions, model), later ones win; every tier in turn."""
        found = []
        for n, tier in enumerate(OPEN):
            level = {'egsf:form_tier': round(n / 10 - .05, 2)} if n else {}
            for when, model in ([({}, name)] if n else []) + groups:
                found.append({'predicate': {**level, **when}, 'model': f'egsf:item/triform/{coloured(model, n)}'})
        return found
    rest = {'sword_shield': TOWER,
            'greatsword': FORMS['greatsword'], 'claw_spear': FORMS['claw_spear'], 'chain_blade': FORMS['chain_blade'],
            'banner_spear': waving(FORMS['banner_spear'], 0), 'scythe': FORMS['scythe'], 'crossbow': FORMS['crossbow'], 'twin': FORMS['twin']}
    ends = {n: (grip, *extent(to_model(b, rest[n]))) for n, _, grip in GAME_FORMS}
    def tower_display(shown):
        return {**display(*ends['sword_shield']), **shown}
    for i, (name, item, grip) in enumerate(GAME_FORMS):
        before = GAME_FORMS[i - 1 if i < 3 else 1][0]    # the form its own steps start from
        if i == 0:                          # out of the greatsword's blade
            for s in range(1, STEPS):
                k = s / STEPS
                shown = blended(display(*ends['greatsword']), tower_display(TOWER_SHOWN), span(k, 0, .6))
                save('egsf', f'triform/{name}_{s}', game_model(b, None, shown, expand(b, rest['greatsword'], k)))
                tint(f'{name}_{s}')
        for s in (range(1, STEPS) if i > 1 else ()):  # the greatsword has no steps of its own
            k = ease(s / STEPS)
            now = [p + (q - p) * k for p, q in zip(ends[before], ends[name])]
            shown = display(*now)
            if name in FLAT:
                flat_display(shown, name, now[0], k)
            save('egsf', f'triform/{name}_{s}', game_model(b, change((i - 1) % 3 if i < 3 else i, s / STEPS), shown))
            tint(f'{name}_{s}')
        still = flat_display(display(*ends[name]), name, grip, 1) if name in FLAT else tower_display(TOWER_SHOWN) if i == 0 else display(*ends[name])
        save('egsf', f'triform/{name}', game_model(b, rest[name], still))
        tint(name)
        groups = [({'egsf:form_from': max(0, round(a / 10 - .05, 2)), 'egsf:form_morph': round(s / STEPS - .02, 3)}, model)
                  for a in range(len(GAME_FORMS)) if a != i for s, model in enumerate(path(a, i), 1)]
        if name == 'chain_blade':
            for n, out in enumerate(WHIP, 1):
                long, low, small = packed(to_model(b, stretched(out)), grip)
                save('egsf', f'triform/{name}_out_{n}', game_model(b, None, display(low, *ends[name][1:], small), long))
                tint(f'{name}_out_{n}')
                groups.append(({'egsf:form_whip': round(n / len(WHIP) - .05, 2)}, f'{name}_out_{n}'))
        if name == 'banner_spear':
            for n in range(1, WAVES):
                save('egsf', f'triform/{name}_wave_{n}', game_model(b, waving(FORMS[name], n), display(*ends[name])))
                tint(f'{name}_wave_{n}')
                groups.append(({'egsf:form_wave': round(n / WAVES - .03, 2)}, f'{name}_wave_{n}'))
        raised = {'sword_shield': TOWER_RAISED, 'greatsword': GREAT_RAISED}.get(name)
        if raised:                          # while guarding (egsf:form_block)
            save('egsf', f'triform/{name}_block', {'parent': f'egsf:item/triform/{name}', 'display': raised})
            tint(f'{name}_block')
            groups.append(({'egsf:form_block': 1}, f'{name}_block'))
        save(*item.split(':'), {'parent': f'egsf:item/triform/{name}', 'overrides': overrides(name, groups)})
    # dusk, for the off hand; away while it is still on its way there
    dusk = {**{n: None for n in b.parts}, 'dusk': ((0, 0, 0), (0, 0)), 'dusk_orbit': ((0, 0, 0), (0, 0))}
    save('egsf', 'triform/twin_dusk', game_model(b, dusk, display(-9.5, *ends['twin'][1:])))
    tint('twin_dusk')
    def off_hand(other, back):
        """The steps from form number other; from any other form it is away at first."""
        steps = [({'egsf:form_from': max(0, round(other / 10 - .05, 2)), 'egsf:form_morph': round(s / STEPS - .02, 3)}, f'twin_swap_dusk_{STEPS - s if back else s}') for s in range(1, STEPS)]
        away = ({'egsf:form_morph': .01}, 'nothing')
        return [away] + steps if other == 7 else steps + [({'egsf:form_from': .05, **away[0]}, 'nothing')]
    # away during every change; 永晝 no longer hands it over from the shield
    save('egsf', 'triform_dusk', {'parent': 'egsf:item/triform/twin_dusk', 'overrides': overrides('twin_dusk', [({'egsf:form_morph': .01}, 'nothing')])})
    # the shield on its own, for the off hand; only its looks
    alone = {n: ((lambda m, r: ((m[0] + 9, m[1], m[2]), r))(*FORMS['sword_shield'][n]) if n in SHIELD else None) for n in b.parts}
    shield = game_model(b, alone, SHIELD_SHOWN)
    # gone while its parts are still flying back from the main hand
    save('egsf', 'triform/shield', shield)
    # raised (egsf:form_block): upright, facing forward, for the arm as in
    # player_animation/triform_block.json; 4 units clear of head and chest
    save('egsf', 'triform/shield_block', {'parent': 'egsf:item/triform/shield', 'display': {
        'thirdperson_righthand': {'rotation': [-155.9, 31.2, 180], 'translation': [-.04, -3.67, -3.41], 'scale': [1.2] * 3},
        # 15% of the view, up to the middle of the screen
        'firstperson_righthand': {'rotation': [0, 165, 0], 'translation': [4, -2, -1], 'scale': [.95] * 3}}})
    # The item's own file: overrides are not inherited from a parent model
    # (BlockModel#getOverrides reads its own list only), so .parentModel left
    # the shield at F and in view during the change.
    tint('shield')
    tint('shield_block')
    save('egsf', 'triform_shield', {'parent': 'egsf:item/triform/shield', 'overrides': overrides(
        'shield', [({'egsf:form_morph': .01}, 'nothing'), ({'egsf:form_block': 1}, 'shield_block')])})
    save('egsf', 'triform/nothing', {'textures': {'particle': 'egsf:item/vanguard_triform_f'}, 'elements': []})


# ---- pictures ------------------------------------------------------------------

def main():
    out = sys.argv[4]
    os.makedirs(out, exist_ok=True)
    b = build(*sys.argv[1:4])
    Image.fromarray(tier_sheet(b, 'F')).save(f'{out}/triform.png')
    tier = ['F']
    sheets = {n: tier_sheet(b, n) for n in TIERS}
    twins = {n: twin_sheets(b, 'C' if n in ('C', *OWN.values()) else 'D') for n in TIERS}
    towers = {n: tower_sheet(b, n) for n in OPEN}
    preview_weapon.texture = lambda model, key: {'#0': lambda: sheets[tier[0]], '#1': lambda: light_frames(b, tier[0])[2],
                                                 '#2': lambda: twins[tier[0]][0], '#3': lambda: twins[tier[0]][1][2],
                                                 '#4': lambda: towers.get(tier[0], towers['C'])[0], '#5': lambda: towers.get(tier[0], towers['C'])[1][2]}[key]()
    counts = {n: len(p) for n, p in b.parts.items()}
    print('boxes per part', counts, 'total', sum(counts.values()), 'sheet rows', b.y + b.row)
    with open(f'{out}/triform.png', 'rb') as f:
        png = f.read()
    with open(f'{out}/vanguard_triform_v7.bbmodel', 'w') as f:
        json.dump(to_bbmodel(b, png), f)
    paper, centre = (38, 36, 56), np.array([8, 8, 8.])
    front, angled = np.eye(3), preview_weapon.rot('x', 10) @ preview_weapon.rot('y', -32)
    behind = preview_weapon.rot('x', 10) @ preview_weapon.rot('y', 180 - 32)
    picture = Image.new('RGB', (len(FORMS) * 620, 3 * 720), paper)
    for i, (name, poses) in enumerate(FORMS.items()):
        model = to_model(b, poses)
        used = [v for e in model['elements'] for v in e['from'] + e['to']]
        print(name, 'boxes', len(model['elements']), 'coordinates', min(used), max(used))
        with open(f'{out}/{name}.json', 'w') as f:
            json.dump(model, f, separators=(',', ':'))
        for j, turn in enumerate((front, angled, behind)):
            picture.paste(preview_weapon.render(model, turn, 14.5, (620, 720), centre, paper), (i * 620, j * 720))
    picture.save(f'{out}/forms.png')
    ranks = Image.new('RGB', (len(TIERS) * 260, len(FORMS) * 430), paper)
    for i, name in enumerate(TIERS):
        tier[0] = name
        for j, form in enumerate(FORMS):
            model = to_model(b, FORMS[form])
            ranks.paste(preview_weapon.render(model, front, 8.4, (260, 430), np.array([8, 8 if j else 9, 8.]), paper), (i * 260, j * 430))
    ranks.save(f'{out}/tiers.png')
    tier[0] = 'F'
    frames, hold = [], 14
    for a in range(3):
        for i in range(STEPS):
            model = to_model(b, change(a, i / STEPS))
            used = [v for e in model['elements'] for v in e['from'] + e['to']]
            if min(used) < -16 or max(used) > 32:
                print('out of range in game:', a, i, min(used), max(used))
            frame = preview_weapon.render(model, angled, 11, (560, 600), centre, paper)
            frames += [frame] * (hold if i == 0 else 1)
    frames[0].save(f'{out}/transform.gif', save_all=True, append_images=frames[1:], duration=50, loop=0)
    moving = [f for k, f in enumerate(frames) if k in (0, 16, 18, 20, 22, 24, 26, 44, 47, 50, 53, 56)]
    strip = Image.new('RGB', (6 * 280, 2 * 300), paper)
    for k, f in enumerate(moving[:12]):
        strip.paste(f.resize((280, 300)), (k % 6 * 280, k // 6 * 300))
    strip.save(f'{out}/steps.png')


if __name__ == '__main__':
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    main()
    if '--pack' in sys.argv:
        write_pack(build(*sys.argv[1:4]))
