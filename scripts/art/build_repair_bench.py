"""The guild repair bench of 2026-12-19: a 3D block model with animated textures.

Replaced on 2026-12-28 by build_guild_benches.py, so it no longer runs by itself:
it would overwrite the new bench. build_transform_bench.py still uses its Bench,
colours and helpers.

Design: the GPT sheet of 2026-12-19 (not in the repo, the one
build_repair_art.py cuts the repair kits from). The Project Maintainer asked for
an enchanting-table feel: a low table with a glowing star chart, and a star, a
gold ring and hologram panels floating above it.

How:
- D texels per model unit, the same as the guild weapons (weapon_model.py).
- Banner, table top and gear are sampled from the sheet. Steel, gold, glass and
  crystal are painted here in the sheet's colours, one patch per box face.
- KubeJS blocks have no renderer of their own, so everything that moves is an
  animated texture: the ring and the chart's arcs really turn (they lie flat);
  the star bobs and gets narrower and wider, which reads as a slow spin.
- Animated textures are 32 or 64 texels square. The block atlas lowers the mipmap
  level of every block if one sprite is not a multiple of 16.
- The floating parts and the glass are full bright (forge_data) and unshaded
  ("shade": false). Both are needed: without the second the game still darkens
  upright faces to 60-80%, and the star came out grey (2026-12-19). So light and
  dark are painted in. Each has its own colour ramp, from a nearly white hot end
  to a dark end of another hue, and its own rhythm: the star breathes (white,
  lavender, violet, magenta tips), the ring is a comet (white, gold, ember), and
  the three pages (cyan, violet, mint) light up one after another.
- The floating parts are cutout, not translucent: one render type for the whole
  block, and no sorting trouble next to water or glass.

Writes kubejs/assets/egsf/models/block/guild_repair_bench_model.json and
textures/block/guild_repair_bench*.png (+ .mcmeta).
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preview_weapon  # noqa: E402
from weapon_model import rectangles  # noqa: E402

NAME = 'guild_repair_bench'
MODELS = 'kubejs/assets/egsf/models/block'
TEXTURES = 'kubejs/assets/egsf/textures/block'
D = 4
ATLAS = 256
FRAMES = 24
FRAMETIME = 3           # 24 * 3 ticks = 3.6 s a turn
TOP = 11.5              # table top; an enchanting table is 12
STAR_Y = 18.5           # middle of the floating star

# light, base, shade, dark edge
STEEL = [(150, 142, 172), (92, 88, 116), (64, 61, 86), (30, 28, 46)]
DARK = [(78, 70, 108), (46, 41, 70), (36, 32, 57), (19, 17, 34)]
GOLD = [(255, 205, 128), (205, 134, 66), (158, 92, 46), (84, 46, 36)]
CLOTH = [(240, 228, 238), (190, 176, 205), (152, 138, 176), (206, 144, 78)]
PIPE = [(196, 146, 214), (132, 88, 164), (96, 62, 128), (50, 34, 76)]
GLASS = [(236, 252, 255), (122, 208, 255), (70, 150, 245), (46, 88, 200)]

# sheet boxes (pixels of the 1536x1024 sheet)
TOP_BOX = (742, 497, 928, 671)
BANNER_BOX = (783, 724, 891, 856)
# outline of the banner inside its box
BANNER_OUTLINE = [(0, 0), (108, 0), (108, 51), (91, 51), (91, 109), (80, 99), (72, 104), (64, 115), (54, 132),
                  (44, 115), (37, 102), (28, 99), (18, 109), (18, 51), (0, 51)]
GEAR_BOX = (1086, 636, 1203, 766)


def shrink(img, w, h):
    """Each texel takes the median of the pixels it covers (keeps edges crisp)."""
    a = np.asarray(img.convert('RGB')).astype(float)
    out = np.zeros((h, w, 3))
    for j in range(h):
        for i in range(w):
            y0, y1 = int(j * a.shape[0] / h), max(int((j + 1) * a.shape[0] / h), int(j * a.shape[0] / h) + 1)
            x0, x1 = int(i * a.shape[1] / w), max(int((i + 1) * a.shape[1] / w), int(i * a.shape[1] / w) + 1)
            out[j, i] = np.median(a[y0:y1, x0:x1].reshape(-1, 3), 0)
    return out


def rgba(rgb, mask=None):
    out = np.full(rgb.shape[:2] + (4,), 255, 'uint8')
    out[..., :3] = np.clip(rgb, 0, 255)
    if mask is not None:
        out[~mask] = 0
    return out


def plate(colours, w, h, rivet=False):
    """A bevelled face: light on top and left, dark at the bottom and right."""
    light, base, shade, dark = [np.array(c, float) for c in colours]
    a = np.zeros((h, w, 3))
    for y in range(h):
        for x in range(w):
            a[y, x] = base if (x * 7 + y * 13 + x * y) % 11 else base * .88 + shade * .12
            if y > h * .62:
                a[y, x] = a[y, x] * .5 + shade * .5
    a[:, -1], a[-1] = shade, dark
    a[:, 0], a[0] = (light + base) / 2, light
    if rivet and w >= 7 and h >= 7:
        a[h // 2, w // 2], a[h // 2 + 1, w // 2 + 1] = light, dark
    return a


def planks(w, h):
    a = plate(DARK, w, h)
    for x in range(9, w - 2, 10):
        a[1:-1, x] = DARK[3]
        a[1:-1, x + 1] = DARK[0]
    return a


def glass(w, h):
    light, base, shade, dark = [np.array(c, float) for c in GLASS]
    a = np.zeros((h, w, 3))
    for x in range(w):
        d = abs(x + .5 - w / 2) / (w / 2)
        a[:, x] = light if d < .3 else base if d < .75 else shade
    a[-1] = a[-1] * .5 + shade * .5
    a[0] = light
    return a


PAINT = {
    'steel': lambda w, h: plate(STEEL, w, h, True), 'beam': lambda w, h: plate(STEEL, w, h),
    'dark': lambda w, h: plate(DARK, w, h), 'planks': planks, 'gold': lambda w, h: plate(GOLD, w, h, True),
    'cloth': lambda w, h: plate(CLOTH, w, h), 'pipe': lambda w, h: plate(PIPE, w, h), 'glass': glass,
}


class Bench:
    def __init__(self):
        self.sheet = np.zeros((ATLAS, ATLAS, 4), 'uint8')
        self.x = self.y = self.row = 0
        self.known = {}
        self.elements = []

    def patch(self, art, key=None):
        """Puts art on the sheet, shelf by shelf. Returns its box in texels."""
        if key in self.known:
            return self.known[key]
        h, w = art.shape[:2]
        if self.x + w > ATLAS:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h <= ATLAS, 'the sheet is full'
        box = (self.x, self.y, self.x + w, self.y + h)
        self.sheet[box[1]:box[3], box[0]:box[2]] = art
        self.x, self.row = self.x + w, max(self.row, h)
        if key:
            self.known[key] = box
        return box

    @staticmethod
    def uv(box, size=ATLAS, tex='#0'):
        return {'uv': [round(v * 16 / size, 4) for v in box], 'texture': tex}

    def add(self, f, t, faces, glow=False, rotation=None):
        f, t = [round(float(v), 3) for v in f], [round(float(v), 3) for v in t]
        assert all(-16 <= v <= 32 for v in f + t), (f, t)
        e = {'from': f, 'to': t}
        if rotation:
            e['rotation'] = rotation
        if glow:    # full bright, as weapon_model.py, and not darkened by direction
            e['forge_data'] = {'block_light': 15, 'sky_light': 15}
            e['shade'] = False
        e['faces'] = faces
        self.elements.append(e)

    def box(self, f, t, material, skip=(), glow=False, over=None):
        size = [b - a for a, b in zip(f, t)]
        faces = {}
        for side in ('north', 'south', 'east', 'west', 'up', 'down'):
            if side in skip:
                continue
            w = size[2] if side in ('east', 'west') else size[0]
            h = size[2] if side in ('up', 'down') else size[1]
            w, h = max(1, round(w * D)), max(1, round(h * D))
            faces[side] = self.uv(self.patch(rgba(PAINT[material](w, h)), (material, w, h)))
        faces.update(over or {})
        self.add(f, t, faces, glow)


def mirrored(f, t):
    """The same box at all four corners."""
    for mx in (False, True):
        for mz in (False, True):
            x = (16 - t[0], 16 - f[0]) if mx else (f[0], t[0])
            z = (16 - t[2], 16 - f[2]) if mz else (f[2], t[2])
            yield (x[0], f[1], z[0]), (x[1], t[1], z[1])


def turned(f, t):
    """A box on the north side, and the same one on the south side."""
    yield f, t, 'north'
    yield (16 - t[0], f[1], 16 - t[2]), (16 - f[0], t[1], 16 - f[2]), 'south'


def sideways(f, t):
    """x is the depth from the west side, z runs along it; and the east side."""
    yield f, t, 'west'
    yield (16 - t[0], f[1], 16 - t[2]), (16 - f[0], t[1], 16 - f[2]), 'east'


def build_table(b, sheet):
    top = shrink(sheet.crop(TOP_BOX), 64, 64)
    yy, xx = np.mgrid[0:64, 0:64]
    r = np.hypot(xx - 31.5, yy - 31.5)
    top[r < 17.5] = (27, 24, 62)            # the glowing chart goes over this
    top[(r >= 16.5) & (r < 17.5)] = (58, 62, 150)
    art = b.patch(rgba(top), 'top')

    def part(x0, z0, x1, z1):
        return b.uv([art[0] + round(v * D) if i % 2 == 0 else art[1] + round(v * D) for i, v in enumerate((x0, z0, x1, z1))])

    # feet, rails and body
    for f, t in mirrored((0, 0, 0), (2.9, 2.75, 2.9)):
        b.box(f, t, 'steel')
    for f, t, _ in turned((2.9, .5, .7), (13.1, 2, 2.5)):
        b.box(f, t, 'beam', skip=('east', 'west'))
    for f, t, _ in sideways((.7, .5, 2.9), (2.5, 2, 13.1)):
        b.box(f, t, 'beam', skip=('north', 'south'))
    b.box((2.25, .25, 2.25), (13.75, 8.25, 13.75), 'planks', skip=('up',))
    # pillars: clamp, light tube, clamp
    for f, t in mirrored((.45, 2.75, .45), (2.45, 4.25, 2.45)):
        b.box(f, t, 'gold', skip=('down',))
    for f, t in mirrored((.65, 4.25, .65), (2.25, 7.25, 2.25)):
        b.box(f, t, 'glass', skip=('up', 'down'), glow=True)
    for f, t in mirrored((.45, 7.25, .45), (2.45, 8.25, 2.45)):
        b.box(f, t, 'gold', skip=('up',))
    # table top in two steps, then gold corners with crystals
    b.box((1, 8.25, 1), (15, 9.25, 15), 'dark', skip=('up',))
    b.box((.5, 9.25, .5), (15.5, 11.25, 15.5), 'beam', over={'up': part(.5, .5, 15.5, 15.5)})
    for f, t in mirrored((0, 9.25, 0), (2.75, TOP, 2.75)):
        b.box(f, t, 'gold', over={'up': part(f[0], f[2], t[0], t[2])})
    for f, t in mirrored((.5, TOP, .5), (2.25, 13, 2.25)):
        b.box(f, t, 'glass', skip=('down',), glow=True)
    for edge, low, high in ((.8, 13, 13.6), (1.1, 13.6, 14.2)):
        for f, t in mirrored((edge, low, edge), (2.75 - edge, high, 2.75 - edge)):
            b.box(f, t, 'glass', skip=('down',), glow=True)


def build_banner(b, sheet):
    w, h = 32, 38
    img = sheet.crop(BANNER_BOX)
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).polygon(BANNER_OUTLINE, fill=255)
    mask = np.asarray(mask.resize((w, h), Image.BOX)) > 127
    art = rgba(shrink(img, w, h), mask)
    box = b.patch(art, 'banner')
    flipped = (box[2], box[1], box[0], box[3])
    for f, t, side in turned((4, 1.9, .2), (12, 11.4, .2)):
        back = 'south' if side == 'north' else 'north'
        b.add(f, t, {side: b.uv(box), back: b.uv(flipped)})
    # the cloth goes over the edge of the table; the two straps stand out
    for f, t, side in turned((4, 11.2, .2), (12, 11.4, 1.75)):
        over = (box[0], box[1], box[2], box[1] + 6)
        b.add(f, t, {'up': b.uv(over if side == 'south' else (over[2], over[3], over[0], over[1]))})
    for x in (4, 10.4):
        for f, t, side in turned((x, 7.75, .05), (x + 1.6, 11.45, .5)):
            b.box(f, t, 'cloth')
        for f, t, side in turned((x, 7.35, 0), (x + 1.6, 7.85, .5)):
            b.box(f, t, 'gold')
    # gold steps on the body, left and right of the banner
    for x, y in ((2.5, 3.4), (3.1, 4.6), (3.7, 5.7)):
        for g in (x, 16 - x - 1.4):
            for f, t, _ in turned((g, y, 1.75), (g + 1.4, y + 1.2, 2.25)):
                b.box(f, t, 'gold', skip=('south',) if f[2] < 8 else ('north',))


def build_gear(b, sheet):
    n = 24
    img = shrink(sheet.crop(GEAR_BOX), n, n)
    gold = (img[..., 0] > img[..., 2] + 22) & (img[..., 0] > 78)
    # the sheet's gear is seen at an angle: keep its teeth, make it round again
    yy, xx = np.mgrid[0:n, 0:n]
    dx, dy = xx - (n - 1) / 2, yy - (n - 1) / 2
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    teeth = np.cos(8 * a) > -.1
    mask = (r < 9.3) | ((r < 11.9) & teeth)
    mask &= ~((r > 2.9) & (r < 7.4) & (np.abs(np.sin(2 * a)) > .5))
    base = np.median(img[gold], 0) * .4 + np.array(GOLD[1]) * .6
    lum = np.clip(1.05 - .028 * (dx + dy), .72, 1.35)
    colour = base * lum[..., None]
    colour[(r > 8.4) & (r < 9.3)] *= .8
    colour[(r > 7) & (r < 8)] *= 1.2
    colour[r < 1.6] = GOLD[0]
    # blocks of 2x2 texels, so the gear is made of few boxes
    cells = mask.reshape(n // 2, 2, n // 2, 2).mean((1, 3)) >= .5
    mask = np.repeat(np.repeat(cells, 2, 0), 2, 1)
    at = b.patch(rgba(colour), 'gear')
    z0, y1 = 7.2, 8.3
    for x0, r0, x1, r1 in rectangles(cells):
        u = (at[0] + x0 * 2, at[1] + r0 * 2, at[0] + x1 * 2, at[1] + r1 * 2)
        k = .45         # 5.4 units across
        for f, t, side in sideways((1.35, y1 - r1 * k, z0 + x0 * k), (2.25, y1 - r0 * k, z0 + x1 * k)):
            faces = {side: b.uv(u), 'up': b.uv((u[0], u[1], u[2], u[1] + 1)), 'down': b.uv((u[0], u[3] - 1, u[2], u[3])),
                     'north': b.uv((u[0], u[1], u[0] + 1, u[3])), 'south': b.uv((u[2] - 1, u[1], u[2], u[3]))}
            b.add(f, t, faces)


def build_pipes(b):
    parts = [((1.3, 6.6, 3.2), (2.25, 7.8, 4.4), 'pipe'), ((1, 6, 3), (2.25, 6.6, 4.6), 'gold'),
             ((1.15, 3.9, 3.2), (2.25, 6, 4.4), 'glass'), ((1, 3.3, 3), (2.25, 3.9, 4.6), 'gold'),
             ((1.2, 2.1, 3.2), (2.25, 3.3, 6), 'gold'), ((1, 2, 6), (2.25, 3.4, 6.6), 'gold'),
             ((1.15, 2.15, 6.6), (2.25, 3.25, 10.6), 'pipe'), ((1, 2, 10.6), (2.25, 3.4, 11.2), 'gold')]
    for low, high, material in parts:
        for f, t, _ in sideways(low, high):
            b.box(f, t, material, glow=material == 'glass')


# ---- animated textures -------------------------------------------------------

def canvas(n, up=4):
    yy, xx = np.mgrid[0:n * up, 0:n * up]
    return (xx + .5) / up - n / 2, (yy + .5) / up - n / 2


def down(mask, up=4, share=.5):
    n = mask.shape[0] // up
    return mask.reshape(n, up, n, up).mean((1, 3)) >= share


def arc(angle, start, length):
    return ((angle - start) % (2 * math.pi)) < length


def paint_star(n, cx, cy, w, h, glow, lit):
    """One star. lit moves the light from its left facets to its right ones."""
    out = np.zeros((n, n, 4))
    yy, xx = np.mgrid[0:n, 0:n]
    x, y = xx + .5 - cx, yy + .5 - cy
    ax, ay = np.abs(x) / w, np.abs(y) / h
    k = .29
    # the edge runs from a tip (0, 1) to the waist (k, k)
    inside = np.where(ay >= ax, ax <= np.clip((1 - ay) * k / (1 - k), 0, k), ay <= np.clip((1 - ax) * k / (1 - k), 0, k))
    inside &= (ax <= 1) & (ay <= 1)
    pale, blue, deep = np.array((196, 186, 255.)), np.array((140, 150, 255.)), np.array((84, 92, 226.))
    side = np.where((x < 0) == (y < 0), 1 - lit, lit)[..., None]
    colour = deep * (1 - side) + pale * side
    colour = np.where((ay < .42)[..., None] & (ax < .42)[..., None], colour * .6 + blue * .4, colour)
    out[..., :3], out[..., 3] = colour, inside * 255
    solid = inside
    near = np.zeros_like(solid)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        near |= ~np.roll(solid, (dy, dx), (0, 1))
    out[solid & near, :3] = out[solid & near, :3] * .35 + np.array((232, 238, 255)) * .65
    out[solid & (((np.abs(x) < .5) & (ay < .8)) | ((np.abs(y) < .5) & (ax < .8))), :3] = (255, 255, 255)
    out[..., :3] = np.clip(out[..., :3] * glow, 0, 255)
    return out.astype('uint8')


def ramp(stops, v):
    """Colours for values 0 (dark end) to 1 (hot end)."""
    at = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(v, at, [s[i] for s in stops]) for i in range(3)], -1)


STAR = [(104, 30, 150), (196, 72, 214), (150, 120, 255), (206, 198, 255), (255, 255, 255)]
RING = [(112, 34, 30), (196, 74, 34), (246, 150, 52), (255, 212, 116), (255, 250, 224)]
PAGES = [[(16, 62, 140), (34, 140, 226), (120, 226, 255), (236, 255, 255)],      # cyan
         [(62, 28, 138), (124, 72, 226), (198, 150, 255), (250, 238, 255)],      # violet
         [(10, 92, 96), (26, 170, 150), (126, 244, 206), (238, 255, 246)]]       # mint


def floating_star(i):
    t = 2 * math.pi * i / FRAMES
    n, h = 64, 19
    w = 14 * (.86 + .14 * math.cos(2 * t))      # a four-sided star looks the same every quarter turn
    cy = 31.5 - round(2.4 * math.sin(t))
    shape = paint_star(n, 31.5, cy, w, h, 1, .5)
    yy, xx = np.mgrid[0:n, 0:n]
    x, y = xx + .5 - 31.5, yy + .5 - cy
    far = np.maximum(np.abs(x) / w, np.abs(y) / h)      # 0 in the middle, 1 at the tips
    breath = .5 + .5 * math.sin(t)
    lit = .5 + .42 * math.sin(2 * t)
    facet = np.where((x < 0) == (y < 0), 1 - lit, lit)
    heat = .98 - 1.0 * far + .24 * (facet - .5) + .2 * (breath - .5)
    solid = shape[..., 3] > 0
    edge = np.zeros_like(solid)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        edge |= ~np.roll(solid, (dy, dx), (0, 1))
    heat = np.where(edge, heat + .16, heat)
    heat = np.where(((np.abs(x) < .5) | (np.abs(y) < .5)) & (far < .5 + .35 * breath), 1, heat)
    out = np.zeros((n, n, 4))
    out[..., :3], out[..., 3] = ramp(STAR, np.clip(heat, 0, 1)), solid * 255
    # motes around the star, each with its own moment
    for k, (mx, my) in enumerate(((-9, -10), (8, -12), (10, 9), (-8, 12), (-13, 5), (12, -4))):
        glow = math.cos(t - k * 2 * math.pi / 6)
        if glow < .25:
            continue
        cx, my = 31 + mx, 31 + my
        out[my, cx] = (*ramp(STAR, np.array(.45 + .55 * glow)), 255)
        if glow > .85:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                out[my + dy, cx + dx] = (*STAR[1], 255)
    return np.clip(out, 0, 255).astype('uint8')


def star_frames():
    return [floating_star(i) for i in range(FRAMES)]


def ring_frames():
    frames = []
    x, y = canvas(64)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    sx, sy = np.meshgrid(np.arange(64) - 31.5, np.arange(64) - 31.5)
    sr, sa = np.hypot(sx, sy), np.arctan2(sy, sx)
    for i in range(FRAMES):
        t = 2 * math.pi * i / FRAMES
        out = np.zeros((64, 64, 4))
        # a comet: how far behind its head, 0 at the head, 1 all the way round
        behind, small = ((t - a) / (2 * math.pi)) % 1, ((t - sa) / (2 * math.pi)) % 1
        comet = np.abs(r - 23.5) < .65 + 1.9 * np.clip(1 - behind * 2.6, 0, 1)
        comet &= ~((behind > .62) & (np.sin(behind * 2 * math.pi * 16) > .1)) & (behind < .95)
        mask = down(comet)
        heat = np.clip(1.05 - 1.25 * small, .06, 1) + .12 * (np.abs(sr - 23.5) < .9) * (small < .4)
        out[mask, :3] = ramp(RING, np.clip(heat, 0, 1))[mask]
        # the inner ring turns the other way, darker, with two bright spots
        inner = (np.abs(r - 17) < .6) & ~(arc(a, -t, .8) | arc(a, -t + 2.4, .5) | arc(a, -t + 4, .9))
        thin = down(inner, share=.4)
        glint = .2 + .55 * np.clip(np.cos(2 * (sa + t)), 0, 1) ** 6
        out[thin, :3] = ramp(RING, glint)[thin]
        out[mask | thin, 3] = 255
        frames.append(np.clip(out, 0, 255).astype('uint8'))
    return frames


def chart_frames():
    frames = []
    x, y = canvas(64)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    for i in range(FRAMES):
        t = 2 * math.pi * i / FRAMES
        out = np.zeros((64, 64, 4), 'uint8')
        out[down((np.abs(r - 15.3) < .55) & (arc(a, t, 2.3) | arc(a, t + math.pi, 2.3)))] = (72, 148, 255, 255)
        out[down((np.abs(r - 10.6) < .5) & (arc(a, -t, 1.1) | arc(a, -t + 2.1, 1.1) | arc(a, -t + 4.2, 1.1)))] = (84, 110, 235, 255)
        # four rays that light up one after another
        for q in range(4):
            g = .55 + .45 * max(0, math.cos(t - q * math.pi / 2))
            at = math.pi / 4 + q * math.pi / 2
            ray = down((np.abs(x * math.sin(at) - y * math.cos(at)) < .6) & (x * math.cos(at) + y * math.sin(at) > 7) & (r < 13.5))
            out[ray] = tuple(int(v * g) for v in (170, 220, 255)) + (255,)
        star = paint_star(64, 31.5, 31.5, 14, 14, .93 + .1 * math.sin(t), .3)
        out = np.where(star[..., 3:] > 0, star, out)
        frames.append(out.astype('uint8'))
    return frames


def panel_frames():
    """Three hologram pages above each other on the sheet. The writing scrolls
    up, and the pages light up one after another."""
    frames = []
    lines = [8, 13, 6, 11, 9, 14]
    yy, xx = np.mgrid[0:14, 0:18]
    for i in range(FRAMES):
        out = np.zeros((64, 64, 4))
        for n, stops in enumerate(PAGES):
            glow = .5 + .5 * math.cos(2 * math.pi * (i / FRAMES - n / 3))
            # lit from the bottom left, where the beam comes from
            heat = .1 + .3 * glow + .2 * (yy / 13) + .1 * (1 - xx / 17) - .06 * (yy % 2)
            scan = (13 - i // 2 - n * 4) % 14
            heat = heat + .2 * (yy == scan) + .08 * (yy == (scan + 1) % 14)
            for k in range(0, 12, 2):
                y = 1 + (k - i // 2) % 12
                heat[y, 3:lines[k // 2]] = .72 + .28 * glow
            heat[[0, 13]] = heat[:, [0, 17]] = .55 + .3 * glow
            for cy, cx in ((0, 0), (0, 17), (13, 0), (13, 17)):
                heat[cy, cx] = 1
            out[n * 16:n * 16 + 14, 0:18, :3] = ramp(stops, np.clip(heat, 0, 1))
            out[n * 16:n * 16 + 14, 0:18, 3] = 255
        frames.append(np.clip(out, 0, 255).astype('uint8'))
    return frames


def save_animation(name, frames, frametime):
    Image.fromarray(np.vstack(frames)).save(f'{TEXTURES}/{NAME}_{name}.png')
    with open(f'{TEXTURES}/{NAME}_{name}.png.mcmeta', 'w') as out:
        json.dump({'animation': {'frametime': frametime}}, out, indent=2)
        out.write('\n')


def build_floating(b):
    chart = b.uv((12, 12, 52, 52), 64, '#1')
    b.add((3, 11.3, 3), (13, 11.3, 13), {'up': chart}, True)
    # the star: two crossed sheets. The north-east corner has no panel: it is
    # the one in front in the inventory icon.
    u = (16, 8, 48, 56)
    y0, y1 = STAR_Y - 6, STAR_Y + 6
    b.add((4, y0, 8), (12, y1, 8), {'north': b.uv(u, 64, '#2'), 'south': b.uv(u, 64, '#2')}, True)
    b.add((8, y0, 4), (8, y1, 12), {'east': b.uv(u, 64, '#2'), 'west': b.uv(u, 64, '#2')}, True)
    ring = b.uv((4, 4, 60, 60), 64, '#3')
    b.add((1, STAR_Y, 1), (15, STAR_Y, 15), {'up': ring, 'down': ring}, True)
    # (middle x, y, z), degrees around y
    for n, ((x, y, z), angle) in enumerate((((1.9, 15.2, 1.9), 45), ((1.9, 16.4, 14.1), -45), ((14.1, 15.6, 14.1), 45))):
        page = b.uv((0, n * 16, 18, n * 16 + 14), 64, '#4')
        b.add((x - 2.25, y, z), (x + 2.25, y + 3.5, z), {'south': page, 'north': page}, True,
              {'origin': [x, y, z], 'axis': 'y', 'angle': angle})


DISPLAY = {
    'gui': {'rotation': [30, 225, 0], 'translation': [0, -.4, 0], 'scale': [.52, .52, .52]},
    'ground': {'translation': [0, 2, 0], 'scale': [.25, .25, .25]},
    'fixed': {'translation': [0, -1.5, 0], 'scale': [.45, .45, .45]},
    'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [.34, .34, .34]},
    'firstperson_righthand': {'rotation': [0, 45, 0], 'translation': [0, 1, 0], 'scale': [.36, .36, .36]},
    'firstperson_lefthand': {'rotation': [0, 225, 0], 'translation': [0, 1, 0], 'scale': [.36, .36, .36]},
}


def view(model, frame, scale, size):
    """The bench from the front corner, at one frame of its animations."""
    def texture(m, key):
        art = preview_weapon.Image.open(f"kubejs/assets/egsf/textures/{m['textures'][key[1:]].split(':')[1]}.png")
        a = np.array(art.convert('RGBA'))
        n = a.shape[0] // a.shape[1]
        k = (frame if n == FRAMES else frame // (FRAMES // n)) % n
        return a[k * a.shape[1]:(k + 1) * a.shape[1]]
    preview_weapon.texture = texture
    turn = preview_weapon.rot('x', 27) @ preview_weapon.rot('y', 212)
    return preview_weapon.render(model, turn, scale, size, np.array([8, 11, 8.]), (38, 36, 56))


def main():
    sheet = Image.open(sys.argv[1]).convert('RGB')
    assert sheet.size == (1536, 1024), 'the boxes are measured on the 1536x1024 sheet'
    b = Bench()
    build_table(b, sheet)
    build_banner(b, sheet)
    build_gear(b, sheet)
    build_pipes(b)
    build_floating(b)
    os.makedirs(MODELS, exist_ok=True)
    Image.fromarray(b.sheet).save(f'{TEXTURES}/{NAME}.png')
    save_animation('chart', chart_frames(), FRAMETIME)
    save_animation('star', star_frames(), FRAMETIME)
    save_animation('ring', ring_frames(), FRAMETIME)
    save_animation('panel', panel_frames(), FRAMETIME)
    tex = {str(i): f'egsf:block/{NAME}{s}' for i, s in enumerate(('', '_chart', '_star', '_ring', '_panel'))}
    tex['particle'] = f'egsf:block/{NAME}'
    model = {'credit': 'Expedition Guild, scripts/art/build_repair_bench.py', 'parent': 'minecraft:block/block',
             'texture_size': [ATLAS, ATLAS], 'textures': tex, 'elements': b.elements, 'display': DISPLAY}
    with open(f'{MODELS}/{NAME}_model.json', 'w') as out:
        json.dump(model, out, separators=(',', ':'))
    print('elements', len(b.elements), 'faces', sum(len(e['faces']) for e in b.elements), 'sheet rows used', b.y + b.row)
    if len(sys.argv) > 2:
        big = view(model, 0, 26, (720, 860))
        front = preview_weapon.render(model, preview_weapon.rot('y', 180), 18, (400, 430), np.array([8, 11, 8.]), (38, 36, 56))
        side = preview_weapon.render(model, preview_weapon.rot('y', 90), 18, (400, 430), np.array([8, 11, 8.]), (38, 36, 56))
        above = preview_weapon.render(model, preview_weapon.rot('x', 90), 18, (400, 430), np.array([8, 11, 8.]), (38, 36, 56))
        turn = np.eye(3)
        for axis, degrees in zip('xyz', DISPLAY['gui']['rotation']):
            turn = turn @ preview_weapon.rot(axis, degrees)
        s = DISPLAY['gui']['scale'][0]
        centre = 8 - np.linalg.inv(turn) @ (np.array(DISPLAY['gui']['translation'], float) / s)
        slot = preview_weapon.render(model, turn, s * 4, (64, 64), centre, preview_weapon.SLOT).resize((384, 384), Image.NEAREST)
        out = Image.new('RGB', (1520, 860), (38, 36, 56))
        for img, at in ((big, (0, 0)), (front, (720, 0)), (side, (1120, 0)), (above, (720, 430)), (slot, (1128, 453))):
            out.paste(img, at)
        out.save(sys.argv[2])
    if len(sys.argv) > 3:
        frames = [view(model, i, 20, (520, 620)) for i in range(FRAMES)]
        frames[0].save(sys.argv[3], save_all=True, append_images=frames[1:], duration=FRAMETIME * 50, loop=0)


if __name__ == '__main__':
    sys.exit(__doc__)
