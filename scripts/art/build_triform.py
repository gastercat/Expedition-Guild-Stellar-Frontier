"""PROTOTYPE: the Vanguard's transforming weapon, one set of parts in three forms.

Usage, from the repo root (needs Pillow and numpy; run without -I):
  python3 scripts/art/build_triform.py <forms sheet> <output folder> [--pack]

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
from weapon_model import CELL, D, bleed, cells, rectangles, sample, shrink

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


def tier_f(rgb):
    """F 微塵: plain worn steel. Gold fades to bronze, the blue and violet
    lights go out; only the sun keeps some warmth."""
    c = rgb.astype(float) / 255
    high, low = c.max(-1), c.min(-1)
    grey = (c * (.35, .45, .2)).sum(-1)
    warm = np.clip((c[..., 0] - c[..., 2]) * 2.2, 0, 1)[..., None]
    steel = grey[..., None] * np.array((.93, .97, 1.06))
    bronze = grey[..., None] * np.array((1.16, .93, .68))
    cool = steel * .8 + c * .2
    out = cool * (1 - warm) + (bronze * .8 + c * .2) * warm
    return np.clip(out * .94, 0, 1) * 255


def polygon(size, points):
    mask = Image.new('L', size, 0)
    ImageDraw.Draw(mask).polygon([tuple(p) for p in points], fill=255)
    return np.array(mask) > 0


class Parts:
    """Parts as boxes in their own coordinates, all on one texture."""

    def __init__(self):
        self.sheet = np.zeros((ATLAS, ATLAS, 4), 'uint8')
        self.x = self.y = self.row = 0
        self.parts = {}

    def put(self, art):
        h, w = art.shape[:2]
        if self.x + w > ATLAS:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h <= ATLAS, 'the sheet is full'
        at = (self.x, self.y)
        self.sheet[at[1]:at[1] + h, at[0]:at[0] + w, :3] = np.rint(np.clip(art, 0, 255))
        self.sheet[at[1]:at[1] + h, at[0]:at[0] + w, 3] = 255
        self.x, self.row = self.x + w, max(self.row, h)
        return at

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
    texels, cover = sample(art, mask, (right - left) * CELL, (low - up) * CELL)
    at = b.put(bleed(texels, cover))
    return at, cells(cover, .45), 8 + left * CELL / D, 8 - up * CELL / D


def build(path):
    sheet = Image.open(path).convert('RGB')
    assert sheet.size == (1672, 941), sheet.size
    raw = np.array(sheet)
    b = Parts()

    # the shield without its sun: dark panel and a blue line where the sun was
    plain = raw.copy()
    big = [(193 + (x - 193) * 1.1, 436 + (y - 436) * 1.08) for x, y in SUN]
    hole = polygon(sheet.size, big)
    yy, xx = np.mgrid[:941, :1672]
    plain[hole] = (50, 48, 72)
    ring = hole & (np.abs(np.hypot(xx - 193, yy - 436) - 52) < 5)
    plain[ring] = (122, 118, 146)
    shaft = (np.abs(xx - 193) < 23) & (yy > 330) & (yy < 560)
    plain[shaft] = (58, 55, 80)
    plain[shaft & (np.abs(xx - 193) > 17)] = (112, 108, 134)
    plain[shaft & (np.abs(xx - 193) < 5)] = (96, 150, 220)
    plain = tier_f(plain)

    for name, points in (('upper', UPPER), ('lower', LOWER)):
        at, grid, left, top = flat(b, plain, points, SHIELD_C)
        for side in ('left', 'right'):
            b.relief(f'{name}_{side}', grid, at, left, top, .5, side == 'right')
            b.relief(f'{name}_{side}', shrink(grid), at, left, top, .8, side == 'right')
    at, grid, left, top = flat(b, plain, SPINE, SHIELD_C)
    b.relief('spine', grid, at, left, top, .9)

    at, grid, left, top = flat(b, tier_f(raw), SUN, (SHIELD_C[0], 436))
    b.relief('sun', grid, at, left, top, 1.15)
    b.relief('sun', shrink(grid), at, left, top, 1.35)
    warm = raw.astype(float) * (.97, .9, .78)
    n = 12                                      # texels: the glowing disc, 3 units
    disc = sample(warm[436 - 32:436 + 32, 193 - 32:193 + 32], np.ones((64, 64), bool), n, n)[0]
    at = b.put(disc)
    for half, depth in ((1, 1.75), (1.5, 1.55)):
        k = int(half * D)
        b.box('sun', (8 - half, 8 - half, 8 - depth), (8 + half, 8 + half, 8 + depth),
              (at[0] + n // 2 - k, at[1] + n // 2 - k, at[0] + n // 2 + k, at[1] + n // 2 + k), True)

    # the sword leans a little on the sheet: stand it up first
    turn = math.radians(SWORD_TILT)
    def upright(p):
        dx, dy = p[0] - SWORD_C[0], p[1] - SWORD_C[1]
        return SWORD_C[0] + dx * math.cos(turn) + dy * math.sin(turn) * 1, SWORD_C[1] - dx * math.sin(turn) * 1 + dy * math.cos(turn)
    straight = np.array(sheet.rotate(SWORD_TILT, Image.BICUBIC, center=SWORD_C))
    straight = tier_f(straight)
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
        at, grid, left, top = flat(b, whole, half_mask, SWORD_C)
        b.relief(name, grid, at, left, top, half)
        b.relief(name, shrink(grid), at, left, top, half + .35)

    draw_claws(b)

    # chain: links between the claws' hub and the shaft, only out in the spear
    steel = np.array([[(150, 152, 164), (104, 106, 120)], [(86, 88, 102), (52, 54, 68)]], float)
    at = b.put(np.repeat(np.repeat(steel, 2, 0), 2, 1))
    for i in range(15):                         # hangs from the hub, back to the shaft
        a = math.pi * (i + .5) / 15
        x, y = 8 + 4.2 * math.sin(a), 8 + 4.6 * math.cos(a)
        wide, deep = ((.5, .2), (.2, .5))[i % 2]
        b.box('chain', (x - wide, y - .6, 8 - deep), (x + wide, y + .6, 8 + deep), (at[0], at[1], at[0] + 4, at[1] + 4))
    return b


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


def draw_claws(b):
    """A smooth blade a side: dark rim, light outer bevel, white ridge, grey
    inner bevel, and a bronze arm at the root."""
    up, wide, high = 8, 7, 14                   # drawn 8 times as large, then sampled
    k = D * up
    size = (wide * k, high * k)
    yy, xx = np.mgrid[:size[1], :size[0]]
    u, v = wide - (xx + .5) / k, high - (yy + .5) / k
    art, mask = np.zeros(size[::-1] + (3,)), np.zeros(size[::-1], bool)

    def along(points):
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

    for points, half in reversed(SPIKES):
        share, off = along(points)
        width = half * np.where(share < .3, .55 + 1.5 * share, 1 - (np.clip(share - .3, 0, .7) / .7) ** 1.45)
        body = np.abs(off) < np.maximum(width, .12) * (share < .999)
        blade = np.zeros_like(art)
        blade[:] = (138, 140, 160)
        blade[off > 0] = (196, 200, 216)
        blade[np.abs(off) < .14] = (240, 242, 250)
        blade[(off < 0) & (np.abs(off) > width - .3)] = (78, 77, 98)
        art[body] = blade[body]
        mask |= body
    share, off = along(ARM)
    arm = (np.abs(off) < .62) & (share > 0) & (share < 1)
    art[arm] = (176, 136, 90)
    art[arm & (off < -.1)] = (112, 82, 58)
    art[arm & (np.abs(off) > .46)] = (52, 42, 48)
    mask |= arm
    texels, cover = sample(art, mask, wide * D, high * D, 1, 1)
    at, grid = b.put(bleed(texels, cover)), cells(cover, .36)
    for side in ('left', 'right'):
        b.relief(f'claw_{side}', grid, at, 8 - wide, 8 + high, .5, side == 'right')
        b.relief(f'claw_{side}', shrink(grid), at, 8 - wide, 8 + high, .85, side == 'right')


# ---- poses -------------------------------------------------------------------
# part: (move x, y, z), (flip around x, turn around z) in degrees, around PIVOT.
PIVOT = {'upper_left': (4, 12, 8), 'upper_right': (12, 12, 8), 'lower_left': (5, 2, 8), 'lower_right': (11, 2, 8),
         'spine': (8, 8, 8), 'sun': (8, 8, 8), 'blade': (8, 8, 8), 'hilt': (8, 8, 8), 'chain': (8, 8, 8),
         'claw_left': (6.5, 9, 8), 'claw_right': (9.5, 9, 8)}
HIDDEN = None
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
}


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
    return {'from': list(f), 'to': list(t), 'faces': faces, 'glow': e['glow']}


def step(v):
    return round(v / 22.5) * 22.5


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
            j['faces'] = {s: {'uv': [v * 16 / ATLAS for v in uv], 'texture': '#0', **({'rotation': r * 90} if r else {})} for s, (uv, r) in p['faces'].items()}
            elements.append(j)
    return {'credit': 'Expedition Guild, scripts/art/build_triform.py', 'texture_size': [ATLAS, ATLAS], 'textures': {'0': 'triform'}, 'elements': elements}


def ease(t):
    return t * t * (3 - 2 * t)


# when each part starts and stops moving, 0-1: a mechanism, not a cross fade
TIMING = {'upper_left': (.1, .9), 'upper_right': (.1, .9), 'lower_left': (.2, .85), 'lower_right': (.2, .85),
          'spine': (0, .55), 'sun': (.45, 1), 'blade': (0, .7), 'hilt': (0, .5), 'chain': (.8, 1), 'claw_left': (.3, .9), 'claw_right': (.3, .9)}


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
        if r0[0] != r1[0]:                      # plates swing out while they flip
            move[2] += 5 * math.sin(math.pi * k)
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
    rest = FORMS['sword_shield']
    elements, outliner = [], []
    for name, boxes in b.parts.items():
        move = (rest[name] or ((0, 0, 0), (0, 0)))[0]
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
            base = (rest[name] or ((0, 0, 0), (0, 0)))[0]
            for i in range(13):
                t = i / 12
                pose = between(FORMS[a], FORMS[z], t)[name]
                data = {'rotation': (0, 0, 0), 'position': (0, 0, 0), 'scale': (0, 0, 0) if pose is None else (1, 1, 1)}
                if pose:
                    data['position'] = [pose[0][k] - base[k] for k in range(3)]
                    data['rotation'] = [pose[1][0], 0, pose[1][1]]
                    data['position'][0] *= -1           # Blockbench animates x mirrored
                    data['rotation'][0] *= -1
                for channel, v in data.items():
                    keys.append({'channel': channel, 'data_points': [{k: f'{float(x):.4f}' for k, x in zip('xyz', v)}], 'uuid': uid(n, name, i, channel),
                                 'time': round(t * .6, 3), 'color': -1, 'interpolation': 'linear'})
            animators[uid('bone', name)] = {'name': name, 'type': 'bone', 'keyframes': keys}
        animations.append({'uuid': uid('animation', n), 'name': f'{n + 1}_{a}_to_{z}', 'loop': 'hold', 'override': False, 'length': .6, 'snapping': 20,
                           'selected': n == 0, 'anim_time_update': '', 'blend_weight': '', 'start_delay': '', 'loop_delay': '', 'animators': animators})
    return {'meta': {'format_version': '4.10', 'model_format': 'free', 'box_uv': False}, 'name': 'vanguard_triform_v5', 'resolution': {'width': ATLAS, 'height': ATLAS},
            'elements': elements, 'outliner': outliner,
            'textures': [{'name': 'triform.png', 'id': '0', 'uuid': uid('texture'), 'width': ATLAS, 'height': ATLAS, 'uv_width': ATLAS, 'uv_height': ATLAS,
                          'render_mode': 'default', 'internal': True, 'saved': False, 'source': 'data:image/png;base64,' + base64.b64encode(png).decode()}],
            'animations': animations}


# ---- the probe's models --------------------------------------------------------
# item of each form, and where the hand holds it (model y, at x = z = 8)
PROBE = [('sword_shield', 'simplyswords:sunfire', -9.5), ('greatsword', 'simplyswords:hiveheart', -9.5),
         ('claw_spear', 'simplyswords:icewhisper', -4.5)]
SHIELD = ('upper_left', 'upper_right', 'lower_left', 'lower_right', 'spine', 'sun', 'claw_left', 'claw_right')
STEPS = 12
# Where vanilla puts the middle of a handheld item's grip, in hand space, and
# how it turns the sprite. Our weapons stand upright, the sprite leans 45 degrees.
HAND = {'thirdperson_righthand': ((0, -1.5, 1.4), 55, 1.3), 'firstperson_righthand': ((1.1, -2.5, -1), 25, 1.0)}


def in_hand(poses):
    """The sword's hilt where the other forms have theirs, shield beside it."""
    return {n: pose and (tuple(m + d for m, d in zip(pose[0], (-8, -11, 0))), pose[1]) for n, pose in poses.items()}


def display(grip, low, high):
    """Transforms that put the grip in the hand and the weapon across a slot."""
    out = {}
    for context, (hand, lean, scale) in HAND.items():
        turn = preview_weapon.rot('y', -90) @ preview_weapon.rot('z', lean - 45)
        move = np.array(hand) - turn @ np.array([0, (grip - 8) * scale, 0])
        out[context] = {'rotation': [0, -90, lean - 45], 'translation': [round(float(v), 3) for v in move], 'scale': [scale] * 3}
    size, middle = 21 / (high - low), (high + low) / 2 - 8
    for context, share, turn in (('gui', 1, [0, 0, -45]), ('fixed', .95, [0, 180, -45]), ('ground', .6, [0, 0, -45])):
        s = min(round(size * share, 3), 1)
        m = preview_weapon.rot('x', turn[0]) @ preview_weapon.rot('y', turn[1]) @ preview_weapon.rot('z', turn[2])
        move = -(m @ np.array([0, middle * s, 0])) + (np.array([0, 3, 0]) if context == 'ground' else 0)
        out[context] = {'rotation': turn, 'translation': [round(float(v), 3) for v in move], 'scale': [s] * 3}
    return out


def extent(model):
    ys = [v for e in model['elements'] for v in (e['from'][1], e['to'][1])]
    return min(ys), max(ys)


def game_model(b, poses, shown):
    m = to_model(b, poses)
    m['textures'] = {'0': 'egsf:item/vanguard_triform', 'particle': 'egsf:item/vanguard_triform'}
    m['gui_light'] = 'front'
    used = [v for e in m['elements'] for v in e['from'] + e['to']]
    assert -16 <= min(used) and max(used) <= 32, ('out of range', min(used), max(used))
    m['display'] = shown
    return m


def write_pack(b):
    root = 'kubejs/assets'
    def save(space, path, model):
        path = f'{root}/{space}/models/item/{path}.json'
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(model, f, separators=(',', ':'))
    Image.fromarray(b.sheet).save(f'{root}/egsf/textures/item/vanguard_triform.png')
    poses = {n: in_hand(FORMS[n]) if n == 'sword_shield' else FORMS[n] for n, _, _ in PROBE}
    rest = {n: ({k: None if k in SHIELD else v for k, v in p.items()} if n == 'sword_shield' else p) for n, p in poses.items()}
    ends = {n: (grip, *extent(to_model(b, rest[n]))) for n, _, grip in PROBE}
    for i, (name, item, grip) in enumerate(PROBE):
        before = PROBE[i - 1][0]                    # the form it comes from
        overrides = []
        for s in range(1, STEPS):
            k = ease(s / STEPS)
            shown = display(*(p + (q - p) * k for p, q in zip(ends[before], ends[name])))
            save('egsf', f'triform/{name}_{s}', game_model(b, between(poses[before], poses[name], s / STEPS), shown))
            overrides.append({'predicate': {'egsf:form_morph': round(s / STEPS - .02, 3)}, 'model': f'egsf:item/triform/{name}_{s}'})
        model = game_model(b, rest[name], display(*ends[name]))
        model['overrides'] = overrides
        save(*item.split(':'), model)
    # the shield on its own, for the off hand; only its looks
    alone = {n: ((lambda m, r: ((m[0] + 9, m[1], m[2]), r))(*FORMS['sword_shield'][n]) if n in SHIELD else None) for n in b.parts}
    save('egsf', 'triform_shield_model', game_model(b, alone, {
        'thirdperson_righthand': {'rotation': [90, 90, 0], 'translation': [1.5, 0, 3], 'scale': [.8] * 3},
        'firstperson_righthand': {'rotation': [0, 170, 5], 'translation': [0, 2, 0], 'scale': [.6] * 3},
        'gui': {'scale': [.72] * 3}, 'fixed': {'rotation': [0, 180, 0], 'scale': [.72] * 3},
        'ground': {'translation': [0, 3, 0], 'scale': [.4] * 3}}))


# ---- pictures ------------------------------------------------------------------

def main():
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    b = build(sys.argv[1])
    Image.fromarray(b.sheet).save(f'{out}/triform.png')
    preview_weapon.texture = lambda model, key: b.sheet
    counts = {n: len(p) for n, p in b.parts.items()}
    print('boxes per part', counts, 'total', sum(counts.values()), 'sheet rows', b.y + b.row)
    with open(f'{out}/triform.png', 'rb') as f:
        png = f.read()
    with open(f'{out}/vanguard_triform_v5.bbmodel', 'w') as f:
        json.dump(to_bbmodel(b, png), f)
    paper, centre = (38, 36, 56), np.array([8, 8, 8.])
    front, angled = np.eye(3), preview_weapon.rot('x', 10) @ preview_weapon.rot('y', -32)
    behind = preview_weapon.rot('x', 10) @ preview_weapon.rot('y', 180 - 32)
    picture = Image.new('RGB', (3 * 620, 3 * 720), paper)
    for i, (name, poses) in enumerate(FORMS.items()):
        model = to_model(b, poses)
        used = [v for e in model['elements'] for v in e['from'] + e['to']]
        print(name, 'boxes', len(model['elements']), 'coordinates', min(used), max(used))
        with open(f'{out}/{name}.json', 'w') as f:
            json.dump(model, f, separators=(',', ':'))
        for j, turn in enumerate((front, angled, behind)):
            picture.paste(preview_weapon.render(model, turn, 14.5, (620, 720), centre, paper), (i * 620, j * 720))
    picture.save(f'{out}/forms.png')
    frames, hold = [], 14
    order = ['sword_shield', 'greatsword', 'claw_spear', 'sword_shield']
    for a, z in zip(order, order[1:]):
        for i in range(STEPS):
            model = to_model(b, between(FORMS[a], FORMS[z], i / STEPS))
            used = [v for e in model['elements'] for v in e['from'] + e['to']]
            if min(used) < -16 or max(used) > 32:
                print('out of range in game:', a, z, i, min(used), max(used))
            frame = preview_weapon.render(model, angled, 11, (560, 600), centre, paper)
            frames += [frame] * (hold if i == 0 else 1)
    frames[0].save(f'{out}/transform.gif', save_all=True, append_images=frames[1:], duration=50, loop=0)
    moving = [f for k, f in enumerate(frames) if k in (0, 16, 18, 20, 22, 24, 26, 41, 43, 45, 47, 52)]
    strip = Image.new('RGB', (6 * 280, 2 * 300), paper)
    for k, f in enumerate(moving[:12]):
        strip.paste(f.resize((280, 300)), (k % 6 * 280, k // 6 * 300))
    strip.save(f'{out}/steps.png')


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main()
    if '--pack' in sys.argv:
        write_pack(build(sys.argv[1]))
