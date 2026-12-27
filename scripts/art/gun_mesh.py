"""Turn a side view of a gun into a smooth TaCZ (Bedrock) gun model.

A Bedrock model only has boxes. But a box may have no thickness, may be turned
any way and its picture may have holes, so it can be any flat polygon anywhere:
that is what facet() makes. With facets a slanted line in the drawing is one
straight slope, not a staircase.

The drawing looks at the gun's left side, muzzle to the left. shape() takes an
area of it, turns its outline into straight lines and builds walls, a rounded
edge and a flat side from them, on both sides of the gun. The flat sides show the
drawing. What faces up or down was never drawn: it gets the
material beside it, polished, see METALS. Taking the drawing's outermost
pixels there gave a flat top with bars of colour (Project Maintainer, 2026-12-27).

Units are the model's. In a point (x, y, z), x is across the gun, y up, and the
muzzle is at -z. A bone whose name ends with _illuminated is drawn full bright.
Half transparent pictures need "enable_transparency" in the gun's display file;
TaCZ then draws bone after bone, and what is drawn first hides what comes later
behind it. So glass and light go into bones at the end of the model.

How TaCZ turns a box: BedrockModel#loadNewModel (1.2.0-hotfix, javap), Rz Ry Rx
of the angles as they are, in a space whose y looks down. In the file's space
that is Rz(-c) Ry(b) Rx(-a).

Needs Pillow, numpy and scipy.
"""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd


class Drawing:
    """The drawing without its background."""

    def __init__(self, path, near=13, hole=150, solid=(), cut=()):
        self.art = np.array(Image.open(path).convert('RGB')).astype(float)
        edge = np.concatenate([self.art[:40].reshape(-1, 3), self.art[-40:].reshape(-1, 3)])
        close = np.abs(self.art - np.median(edge, 0)).max(-1) < near
        name, count = nd.label(close)
        size = nd.sum(close, name, range(1, count + 1))
        gun = ~np.isin(name, [i + 1 for i, s in enumerate(size) if s > hole])
        gun = nd.binary_opening(gun, iterations=2)
        for p in cut:
            gun &= ~self.inside(p)
        for p in solid:
            gun |= self.inside(p)
        name, count = nd.label(gun)                     # sparks around the gun
        size = nd.sum(gun, name, range(1, count + 1))
        self.gun = np.isin(name, [i + 1 for i, s in enumerate(size) if s > 900])

    def inside(self, polygon):
        im = Image.new('1', self.art.shape[1::-1])
        ImageDraw.Draw(im).polygon([tuple(p) for p in polygon], fill=1)
        return np.array(im)


def outlines(mask, slack=1.4, least=60):
    """The outlines of a mask as straight-lined polygons in pixels, the gun on
    their left: outer ones and holes. least: pixels an area needs."""
    mask = np.pad(nd.gaussian_filter(mask.astype(float), 1.1) > .5, 1)
    name, count = nd.label(mask)
    size = nd.sum(mask, name, range(1, count + 1))
    mask = np.isin(name, [i + 1 for i, s in enumerate(size) if s >= least])
    name, count = nd.label(~mask)
    size = nd.sum(~mask, name, range(1, count + 1))
    mask |= np.isin(name, [i + 1 for i, s in enumerate(size) if s < least / 2])
    step = {}
    for dy, dx, a, b in ((-1, 0, (1, 0), (0, 0)), (1, 0, (0, 1), (1, 1)), (0, -1, (0, 0), (0, 1)), (0, 1, (1, 1), (1, 0))):
        ys, xs = np.nonzero(mask & ~np.roll(mask, (-dy, -dx), (0, 1)))
        for x, y in zip(xs.tolist(), ys.tolist()):
            step.setdefault((x + a[0], y + a[1]), []).append((x + b[0], y + b[1]))
    out = []
    while step:
        start = at = next(iter(step))
        line, way = [], None
        while True:
            line.append(at)
            ends = step[at]
            to = ends[0] if len(ends) == 1 or way is None else min(ends, key=lambda e: way[0] * (e[1] - at[1]) - way[1] * (e[0] - at[0]))
            ends.remove(to)
            if not ends:
                del step[at]
            way, at = (to[0] - at[0], to[1] - at[1]), to
            if at == start:
                break
        p = np.array(line, float) - 1
        p = np.roll(p, -int(((p - p.mean(0)) ** 2).sum(1).argmax()), 0)       # begin at a real corner
        far = int(((p - p[0]) ** 2).sum(1).argmax())
        if far:
            q = simple(p[:far + 1], slack)[:-1] + simple(np.vstack([p[far:], p[:1]]), slack)[:-1]
            if len(q) > 2:
                out.append(np.array(q))
    return out


def simple(p, slack):
    """Douglas and Peucker: leave out what lies within slack of a straight line."""
    if len(p) < 3:
        return [p[0], p[-1]]
    d = p[-1] - p[0]
    away = np.abs((p[:, 0] - p[0, 0]) * d[1] - (p[:, 1] - p[0, 1]) * d[0]) / max(np.hypot(*d), 1e-9)
    k = int(away.argmax())
    return [p[0], p[-1]] if away[k] <= slack else simple(p[:k + 1], slack)[:-1] + simple(p[k:], slack)


def fill(polygons, x0, y0, w, h, step, fine=3):
    """How much of each texel lies in the polygons (even-odd), 0 to 1."""
    total = np.zeros((h * fine, w * fine), bool)
    for p in polygons:
        im = Image.new('1', (w * fine, h * fine))
        ImageDraw.Draw(im).polygon([((x - x0) / step * fine, (y - y0) / step * fine) for x, y in p], fill=1)
        total ^= np.array(im)
    return total.reshape(h, fine, w, fine).mean((1, 3))


METALS = {      # dark to bright: what a polished piece shows as it curves away from the light
    'gold': [(74, 46, 20), (156, 105, 44), (226, 173, 90), (255, 238, 182)],
    'bronze': [(70, 54, 50), (134, 112, 100), (190, 170, 156), (246, 234, 222)],
    'silver': [(56, 58, 70), (112, 116, 132), (176, 180, 194), (244, 246, 252)],
    'steel': [(15, 15, 19), (34, 34, 40), (64, 64, 74), (138, 140, 152)],
    'navy': [(12, 14, 36), (24, 29, 66), (42, 52, 106), (112, 132, 190)],
    'wood': [(28, 14, 12), (56, 30, 25), (88, 50, 40), (136, 92, 74)],
    'copper': [(58, 25, 17), (116, 54, 35), (172, 96, 64), (236, 176, 138)],
    'glow': [(24, 84, 190), (70, 170, 250), (150, 226, 255), (236, 250, 255)],
    'iron': [(38, 35, 38), (82, 76, 79), (132, 124, 124), (204, 194, 190)],
    'dark': [(5, 5, 8), (12, 12, 16), (22, 22, 28), (44, 44, 52)],
    'amber': [(128, 42, 2), (232, 116, 18), (255, 184, 66), (255, 240, 180)],
    'cyan': [(4, 92, 100), (28, 188, 190), (112, 246, 238), (232, 255, 252)],
    'violet': [(54, 18, 134), (128, 60, 236), (196, 134, 255), (246, 230, 255)]}
NAMES = list(METALS)
RAMPS = np.array([METALS[n] for n in NAMES], float)


def materials(art, gun, has, reach, over=(), only=()):
    """Which of METALS every pixel is made of. A drawing shows gold as brown lines,
    gold and white glare; all of that is one material here. has: the metals of
    this gun, the first one stands in for what fits none. over: (mask, name). only: name -> mask, the one place that has it."""
    r, g, b = np.moveaxis(nd.gaussian_filter(art, (2, 2, 0)), -1, 0)
    light, warm = (r + g + b) / 3, r - b
    red = (r - g) > 1.05 * (g - b)
    test = {'copper': red & (warm > 45) & (light > 62), 'wood': red & (warm > 12) & (light < 90), 'gold': warm > 20, 'bronze': (warm > 14) | ((light > 112) & (b - r < 20)),
            'navy': b - r > 20, 'silver': light > 118, 'steel': light > 0}
    kind = np.full(gun.shape, NAMES.index(has[0]))
    free = np.ones(gun.shape, bool)
    for name in test:
        if name in has:
            on = free & test[name] & dict(only).get(name, True)
            kind[on], free = NAMES.index(name), free & ~on
    deep = nd.distance_transform_edt(gun) > 3
    share = np.stack([nd.gaussian_filter(((kind == i) & deep).astype(float), reach) for i in range(len(NAMES))], -1)
    kind = share.argmax(-1)                             # whole patches, no crumbs
    for mask, name in over:
        kind[mask] = NAMES.index(name)
    return kind


def polish(kind, turn):
    """Colours of a round, polished piece. turn: 0 where it looks straight up, pi/2
    where it has become the side."""
    gloss = np.array([1, .9, .95, .85, .7, .45, 1, 1, .9, .3, 1, 1, 1])[kind]
    v = .66 + gloss * .34 * np.exp(-((turn - .62) / .34) ** 2) - .2 * turn
    v = np.clip(v, 0, 1) * (RAMPS.shape[1] - 1)
    low = np.minimum(v.astype(int), RAMPS.shape[1] - 2)
    part = (v - low)[..., None]
    return RAMPS[kind, low] * (1 - part) + RAMPS[kind, low + 1] * part


class Sheet:
    """Patches in rows; the same one only once."""

    def __init__(self, width=1024):
        self.width, self.seen = width, {}

    def put(self, patch):
        return self.seen.setdefault((patch.shape, patch.tobytes()), (patch, {}))[1]

    def pack(self):
        x = y = row = 0
        spots = []
        for patch, at in sorted(self.seen.values(), key=lambda p: (-p[0].shape[0], -p[0].shape[1])):
            h, w = patch.shape[:2]
            if x + w > self.width:
                x, y, row = 0, y + row, 0
            spots.append((patch, x, y))
            at.update(x=x, y=y)
            x, row = x + w, max(row, h)
        height = 2 ** math.ceil(math.log2(y + row))
        art = np.zeros((height, self.width, next(iter(self.seen.values()))[0].shape[2]), 'uint8')
        for patch, x, y in spots:
            art[y:y + patch.shape[0], x:x + patch.shape[1]] = patch
        return art


class Twins(Sheet):
    """Two looks of one model on sheets with the same layout. Build the gun in its
    second look too, and give pack() the .list of that one's sheet: it returns the
    first look and leaves the second in .twin."""

    def __init__(self):
        super().__init__()
        self.list, self.spots, self.others, self.twin = [], [], (), None

    def put(self, patch):
        self.list.append(patch)
        self.spots.append({})
        return self.spots[-1]

    def pack(self):
        assert len(self.list) == len(self.others), 'the two looks differ in shape'
        found = []
        for patch, other in zip(self.list, self.others):
            assert (other[..., 3] == patch[..., 3]).all(), 'the two looks differ in shape'
            found.append(self.seen.setdefault((patch.shape, patch.tobytes(), other.tobytes()), (np.dstack([patch, other]), {}))[1])
        art = super().pack()
        for spot, at in zip(self.spots, found):
            spot.update(at)
        self.twin = art[..., 4:]
        return art[..., :4]


class Gun:
    """drawing: a Drawing. unit: its pixels per model unit. at: (pixel x, pixel
    y, model z, model y) of one point. texel: pixels of the drawing per texel."""

    def __init__(self, drawing, unit, at, texel=2, has=('steel', 'gold'), over=(), only=()):
        self.d, self.unit, self.at, self.texel = drawing, unit, at, texel
        self.sheet, self.bones = Sheet(), {}
        core = nd.binary_erosion(drawing.gun, iterations=2)
        near = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
        self.skin = drawing.art[near[0], near[1]]              # gun colours only, also past its edge
        self.left = drawing.gun.copy()
        self.turn = None                                # (matrix, pivot): turns whatever is built while it is set
        self.fold = None                                # (degrees, x, y): leans both sides outwards round a line along the gun
        self.solid = None                               # a gun_parts.Finish: colours that do not come from the drawing
        self.metal = materials(self.skin, drawing.gun, has, unit * .2, over, only)

    # ---- places
    def point(self, px, py):
        """Model y and z of a pixel."""
        return round(self.at[3] - (py - self.at[1]) / self.unit, 4), round(self.at[2] + (px - self.at[0]) / self.unit, 4)

    def there(self, p, x):
        return np.array([x, self.at[3] - (p[1] - self.at[1]) / self.unit, self.at[2] + (p[0] - self.at[0]) / self.unit])

    def colour(self, x, y, of=None):
        of = self.skin if of is None else of
        h, w = of.shape[:2]
        return of[np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)]

    # ---- one flat picture
    def facet(self, bone, o, u, v, normal, patch):
        """A picture (rows, columns, RGBA) on the rectangle at corner o with the
        edges u (along its rows) and v (down its columns), seen from normal."""
        o, u, v = (np.array(k, float) for k in (o, u, v))
        if self.turn:
            m, p = self.turn
            o, u, v, normal = m @ (o - p) + p, m @ u, m @ v, m @ np.array(normal, float)
        if self.fold:
            side = np.sign((o + (u + v) / 2)[0]) or 1
            a = -math.radians(self.fold[0]) * side
            m, p = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]), np.array([self.fold[1] * side, self.fold[2], 0])
            o, u, v, normal = m @ (o - p) + p, m @ u, m @ v, m @ np.array(normal, float)
        wide, tall = np.linalg.norm(u), np.linalg.norm(v)
        if wide < 1e-3 or tall < 1e-3 or not patch[..., 3].any():
            return
        n = np.cross(u, v) / wide / tall
        flip = n @ normal < 0                       # a west face has u x v along its normal
        a = np.stack([-n if flip else n, -v / tall, (-u if flip else u) / wide], 1)
        if math.hypot(a[0, 0], a[1, 0]) > 1e-4:
            turn = [-math.degrees(math.atan2(a[2, 1], a[2, 2])), math.degrees(-math.asin(np.clip(a[2, 0], -1, 1))), -math.degrees(math.atan2(a[1, 0], a[0, 0]))]
        else:                                       # looks straight along the gun: two of the angles are one
            turn = [-math.degrees(math.atan2(-a[1, 2], a[1, 1])), -90 * math.copysign(1, a[2, 0]), 0]
        middle = o + (u + v) / 2
        h, w = patch.shape[:2]
        cube = {'origin': [round(k, 4) for k in (middle - [0, tall / 2, wide / 2]).tolist()], 'size': [0, round(float(tall), 4), round(float(wide), 4)],
                'patch': (self.sheet.put(patch.astype('uint8')), w, h, flip)}
        if max(map(abs, turn)) > .01:
            cube.update(pivot=[round(k, 4) for k in middle.tolist()], rotation=[round(k, 3) for k in turn])
        self.bones.setdefault(bone, []).append(cube)

    def both(self, bone, o, u, v, normal, patch):
        """The same on both sides of the gun."""
        for s in (1, -1):
            m = np.array([s, 1, 1])
            self.facet(bone, np.array(o) * m, np.array(u) * m, np.array(v) * m, np.array(normal) * m, patch)

    def side(self, bone, polygons, x, alpha=255, minus=(), paint=None):
        """A flat picture of the drawing at x: inside the polygons, not inside minus."""
        p = np.vstack(polygons)
        t = self.texel
        x0, y0 = (np.floor(p.min(0) / t) * t).astype(int)
        w, h = np.ceil((p.max(0) - (x0, y0)) / t).astype(int)
        cover = fill(polygons, x0, y0, w, h, t)
        for q in minus:
            cover = np.where(fill([q], x0, y0, w, h, t) > .7, 0, cover)
        on = cover >= .4                            # no crumbs along the outline: they would hang in the air
        cover = np.where(nd.binary_dilation(nd.binary_opening(on, np.ones((3, 3))), np.ones((3, 3))) & on, cover, 0)
        gx, gy = np.meshgrid(x0 + (np.arange(w) + .5) * t, y0 + (np.arange(h) + .5) * t)
        if self.solid and not paint:
            art = self.solid.side(gx, gy, cover >= .4)
        else:
            art = nd.uniform_filter(self.skin, (t, t, 1))[np.clip(gy, 0, self.skin.shape[0] - 1).astype(int), np.clip(gx, 0, self.skin.shape[1] - 1).astype(int)]
            if paint:
                art = paint(art)
        patch = np.dstack([art.clip(0, 255), np.where(cover >= .4, alpha, 0)])
        o = self.there((x0, y0), x)
        self.both(bone, o, self.there((x0 + w * t, y0), x) - o, self.there((x0, y0 + h * t), x) - o, (1, 0, 0), patch)

    # ---- an area with walls and rounded edges
    def shape(self, bone, mask, top, low=0, edge=6, drop=.2, slack=1.4, least=60, holes=(), alpha=255, paint=None, steps=1):
        """top: half thickness of its flat side. low: where its walls start, 0
        for all the way through. edge: how many pixels wide the rounded edge is,
        drop: how deep, steps: of how many slants it is made. holes: polygons left
        out of the flat side."""
        polygons = mask if isinstance(mask, list) else outlines(mask, slack, least)
        if not polygons:
            return polygons
        h, w = self.d.gun.shape
        inside = fill(polygons, 0, 0, w, h, 1, 1) > .5
        strips = []
        for p in polygons:
            n = len(p)
            d = np.roll(p, -1, 0) - p
            long = np.hypot(*d.T)
            d = d / long[:, None]
            inward = np.stack([d[:, 1], -d[:, 0]], 1)       # the gun is on the left with y down
            if inside_of(inside, p + (np.roll(p, -1, 0) - p) / 2 + inward * 1.5) < .5:
                inward = -inward
            wide = np.array([self.width(inside, p[i], np.roll(p, -1, 0)[i], inward[i], edge) for i in range(n)])
            for i in range(n):
                a, b = p[i], p[(i + 1) % n]
                w = wide[i]
                qa = meet(a, d[i - 1], inward[i - 1] * wide[i - 1], d[i], inward[i] * w)
                qb = meet(b, d[i], inward[i] * w, d[(i + 1) % n], inward[(i + 1) % n] * wide[(i + 1) % n])
                rim = top - drop
                self.wall(bone, a, b, inward[i], low, rim, alpha, paint)
                turn = np.arange(steps + 1) / steps * np.pi / 2
                on, out = 1 - np.cos(turn), rim + drop * np.sin(turn)          # a quarter of an ellipse
                for f0, f1, x0, x1 in zip(on, on[1:], out, out[1:]):
                    self.slant(bone, a + (qa - a) * f0, b + (qb - b) * f0, a + (qa - a) * f1, b + (qb - b) * f1, d[i], inward[i], w * (f1 - f0), x0, x1, alpha, paint, (f0, f1))
                strips.append(np.array([a, b, qb, qa]))
        self.side(bone, polygons, top, alpha, strips + list(holes), paint)
        return polygons

    def width(self, inside, a, b, inward, edge):
        """The slant's width: less where the shape is thinner than two of them."""
        best = edge
        for s in (.2, .5, .8):
            at = a + (b - a) * s
            for k in range(2, math.ceil(2 * edge) + 1):
                x, y = (at + inward * k).astype(int)
                if not (0 <= y < inside.shape[0] and 0 <= x < inside.shape[1]) or not inside[y, x]:
                    best = min(best, k / 2)
                    break
        return max(best, .8)

    def wall(self, bone, a, b, inward, low, high, alpha, paint):
        if high - low < 1e-3:
            return
        n = max(1, round(np.hypot(*(b - a)) / self.texel))
        s = (np.arange(n) + .5)[:, None] / n
        at = a + (b - a) * s + inward * 4
        if paint:
            patch = np.dstack([paint(self.colour(at[:, 0], at[:, 1])[None]).clip(0, 255), np.full((1, n), alpha)])
        elif self.solid:
            patch = np.dstack([self.solid.wall((0, inward[1], -inward[0]), at).clip(0, 255), np.full((1, n), alpha)])
        else:                                       # polished: a soft light along the middle
            lean = np.abs((np.arange(6) + .5) / 3 - 1)[:, None] * .25
            art = polish(self.colour(at[:, 0], at[:, 1], self.metal)[None].repeat(6, 0), lean.repeat(n, 1))
            patch = np.dstack([art.clip(0, 255), np.full((6, n), alpha)])
        out = np.array([0, inward[1], -inward[0]])
        for x0, x1 in ((-high, high),) if low <= 0 else ((low, high), (-high, -low)):
            o = self.there(a, x0)
            self.facet(bone, o, self.there(b, x0) - o, (x1 - x0, 0, 0), out, patch)

    def slant(self, bone, a, b, qa, qb, d, inward, w, rim, top, alpha, paint, part=(0, 1)):
        """From one line at rim to the one w further in at top: a rectangle with its
        ends cut. part: where on the rounded edge, 0 its top, 1 the flat side."""
        along = [(k - a) @ d for k in (a, b, qa, qb)]
        s0, s1 = min(along), max(along)
        t = self.texel
        n, m = max(1, math.ceil((s1 - s0) / t)), max(1, math.ceil(math.hypot(w, (top - rim) * self.unit) / t))
        s, r = np.meshgrid(s0 + (np.arange(n) + .5) / n * (s1 - s0), (np.arange(m) + .5) / m)
        ends = [along[0] + (along[2] - along[0]) * r, along[1] + (along[3] - along[1]) * r]
        half = (s1 - s0) / n / 2
        on = (s + half >= ends[0]) & (s - half <= ends[1])
        px = a[0] + d[0] * s + inward[0] * r * w
        py = a[1] + d[1] * s + inward[1] * r * w
        art = self.colour(px, py)
        o = self.there(a + d * s0, rim)
        u = self.there(a + d * s1, rim) - o
        v = self.there(a + d * s0 + inward * w, top) - o
        out = np.cross(u, v)
        out = out * np.sign(out[0] or 1)
        if paint:
            art = paint(art)
        elif self.solid:
            art = self.solid.slant(px, py, out, r)
        else:                                       # from the polished top into the drawing
            f = part[0] + (part[1] - part[0]) * r
            own = np.clip((f - .4) / .5, 0, 1)[..., None]
            art = polish(self.colour(px, py, self.metal), np.arccos(np.clip(1 - f, 0, 1)) * .9 + .15) * (1 - own) + art * own
        patch = np.dstack([art.clip(0, 255), np.where(on, alpha, 0)])
        self.both(bone, o, u, v, out, patch)

    # ---- the rest
    def plain(self, bone, low, high, pixel, alpha=255):
        """A box in the colour of one pixel of the drawing, or in a colour of three numbers."""
        low, high = np.array(low, float), np.array(high, float)
        patch = np.array([[[*(pixel if len(pixel) == 3 else self.colour(np.array(pixel[0]), np.array(pixel[1]))), alpha]]])
        size = high - low
        for k in range(3):
            i, j = [m for m in range(3) if m != k]
            for e in (0, 1):
                o = low.copy()
                o[k] = high[k] if e else low[k]
                n = np.zeros(3)
                n[k] = 1 if e else -1
                self.facet(bone, o, np.eye(3)[i] * size[i], np.eye(3)[j] * size[j], n, patch)

    def cubes(self, k=1):
        """bone -> boxes, once the sheet is packed."""
        out = {}
        for bone, list_ in self.bones.items():
            for c in list_:
                at, w, h, flip = c['patch']
                x, y = at['x'], at['y']
                uv = {'uv': [x + w, y], 'uv_size': [-w, h]} if flip else {'uv': [x, y], 'uv_size': [w, h]}
                out.setdefault(bone, []).append({**{k: v for k, v in c.items() if k != 'patch'}, 'uv': {'west': uv}})
        return out


def inside_of(inside, points):
    x, y = points.astype(int).T
    h, w = inside.shape
    return inside[y.clip(0, h - 1), x.clip(0, w - 1)].mean()


def meet(corner, d0, off0, d1, off1):
    """Where the two inner lines at a corner cross."""
    cross = d0[0] * d1[1] - d0[1] * d1[0]
    if abs(cross) < .12:
        return corner + (off0 + off1) / 2
    p, q = corner + off0, corner + off1
    s = ((q - p)[0] * d1[1] - (q - p)[1] * d1[0]) / cross
    at = p + d0 * s
    far = np.hypot(*(at - corner))
    most = 2.5 * max(np.hypot(*off0), np.hypot(*off1))
    return corner + (at - corner) * min(1, most / max(far, 1e-9))


# ---- crystals and light

def flat(gun, bone, points, normal, paint=None, dense=20, alpha=255):
    """A flat polygon of points in space. paint(d, s, t): colours (0 to 255, and
    optionally opacity) from the distance to its edge in units and the place
    along and down its box, 0 to 1. Without paint it wears the drawing."""
    p = np.array(points, float)
    d = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
    u = (np.roll(p, -1, 0) - p)[d.argmax()] / d.max()
    n = np.array(normal, float) / np.linalg.norm(normal)
    v = np.cross(n, u)
    x, y = (p - p[0]) @ u, (p - p[0]) @ v
    w, h = np.ptp(x), np.ptp(y)
    cols, rows = max(2, math.ceil(w * dense)), max(2, math.ceil(h * dense))
    s, t = np.meshgrid((np.arange(cols) + .5) / cols, (np.arange(rows) + .5) / rows)
    q = np.stack([x - x.min(), y - y.min()], 1)
    at = np.stack([s * w, t * h], -1)
    away = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        e = (b - a) / max(np.hypot(*(b - a)), 1e-9)
        k = (at[..., 0] - a[0]) * e[1] - (at[..., 1] - a[1]) * e[0]
        away.append(k * np.sign((q.mean(0) - a) @ [e[1], -e[0]]))
    edge = np.min(away, 0)
    if paint:
        art = paint(edge, s, t)
    else:
        o = p[0] + u * x.min() + v * y.min()
        at3 = o + (s * w)[..., None] * u + (t * h)[..., None] * v
        art = gun.colour(gun.at[0] + (at3[..., 2] - gun.at[2]) * gun.unit, gun.at[1] - (at3[..., 1] - gun.at[3]) * gun.unit)
    if art.shape[-1] == 3:
        art = np.dstack([art, np.full(edge.shape, alpha)])
    art[..., 3] = np.where(edge > -.35 / dense, art[..., 3], 0)
    gun.facet(bone, p[0] + u * x.min() + v * y.min(), u * w, v * h, n, art.clip(0, 255))


def gem(gun, bone, middle, rings, sides, colours, alpha=255, facing=0, shine=.35):
    """A cut stone round an upright axis. rings: (height, radius) from the top
    down, radius 0 for a tip. colours: (dark, light, edge)."""
    c, (dark, light, line) = np.array(middle, float), (np.array(k, float) for k in colours)
    ang = facing + np.arange(sides) * 2 * math.pi / sides
    at = lambda h, r, k: c + [r * math.sin(ang[k % sides]), h, r * math.cos(ang[k % sides])]
    for i, ((h0, r0), (h1, r1)) in enumerate(zip(rings, rings[1:])):
        for k in range(sides):
            points = [at(h0, r0, k), at(h0, r0, k + 1), at(h1, r1, k + 1), at(h1, r1, k)]
            points = [q for m, q in enumerate(points) if np.linalg.norm(q - points[m - 1]) > 1e-6]
            n = np.cross(points[1] - points[0], points[2] - points[0])
            n *= np.sign(n @ (np.mean(points, 0) - c))
            tone = ((k * 5 + i * 3) % 7) / 6                # each face its own shade, always the same

            def paint(edge, s, t, tone=tone):
                f = np.clip(.15 + .6 * tone + .35 * (1 - t) * (s * .5 + .5), 0, 1)[..., None]
                art = dark + (light - dark) * f
                rim = np.clip(1 - edge / .045, 0, 1)[..., None]
                return art + (line - art) * rim * shine * 2
            flat(gun, bone, points, n, paint, 24, alpha)


def turned(gun, bone, y, rings, sides, paint, alpha=255):
    """A piece turned round the axis at height y along the gun. rings: (z, radius)
    from the front to the back, radius 0 for a tip. paint(edge, along, round, up):
    colours from the distance to the face's edge, z, the angle round the axis and
    how far the face looks up, 0 for straight up and pi for down."""
    ang = (np.arange(sides + 1) + .5) * 2 * math.pi / sides
    at = lambda z, r, a: np.array([r * math.sin(a), y + r * math.cos(a), z])
    for (z0, r0), (z1, r1) in zip(rings, rings[1:]):
        for a, b in zip(ang, ang[1:]):
            points = [at(z0, r0, a), at(z1, r1, a), at(z1, r1, b), at(z0, r0, b)]
            points = [q for m, q in enumerate(points) if np.linalg.norm(q - points[m - 1]) > 1e-6]
            n = np.cross(points[1] - points[0], points[2] - points[0])
            m = (a + b) / 2
            n *= np.sign(n @ [math.sin(m), math.cos(m), 0] or n[2] * (z1 - z0) or 1)
            n /= np.linalg.norm(n)
            # flat() lays its picture out along the longest edge: hand paint() real places instead
            p = np.array(points)
            d = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
            u = (np.roll(p, -1, 0) - p)[d.argmax()] / d.max()
            v = np.cross(n, u)
            x, w = (p - p[0]) @ u, (p - p[0]) @ v

            def face(edge, s, t):
                q = p[0] + (x.min() + s * np.ptp(x))[..., None] * u + (w.min() + t * np.ptp(w))[..., None] * v
                return paint(edge, q[..., 2], np.arctan2(q[..., 0], q[..., 1] - y), math.acos(np.clip(n[1], -1, 1)))
            flat(gun, bone, points, n, face, 20, alpha)


def glow(gun, bone, o, u, v, normal, strength, colour, both=False):
    """A soft light: strength is a picture from 0 to 1. The game drops what is under a tenth."""
    s = np.where(strength > .1, strength, 0)
    patch = np.dstack([np.ones(s.shape + (3,)) * colour, s * 255])
    white = np.clip((s - .55) / .45, 0, 1)[..., None]
    patch[..., :3] += (255 - patch[..., :3]) * white
    (gun.both if both else gun.facet)(bone, o, u, v, normal, patch)


def disc(size=32, power=2.):
    y, x = (np.mgrid[:size, :size] + .5) / size * 2 - 1
    return np.clip(1 - np.hypot(x, y), 0, 1) ** power


def spark(size=48):
    """A star with four points."""
    y, x = np.abs((np.mgrid[:size, :size] + .5) / size * 2 - 1)
    ray = lambda a, b: np.clip(1 - a, 0, 1) * np.exp(-(b / (.018 + .07 * np.clip(1 - a, 0, 1) ** 3)) ** 2)
    return np.clip(ray(x, y) + ray(y, x) + .8 * np.clip(1 - np.hypot(x, y) / .3, 0, 1) ** 2, 0, 1)


def circle(size=96, radius=.88, width=.035, gaps=0):
    """A thin ring; gaps: how many times it is broken."""
    y, x = (np.mgrid[:size, :size] + .5) / size * 2 - 1
    ring = np.exp(-((np.hypot(x, y) - radius) / width) ** 2)
    if gaps:
        ring = ring * np.clip(.62 + np.cos(np.arctan2(y, x) * gaps) * 1.3, .0, 1)
    return ring
