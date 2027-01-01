"""Paints a mesh of flat colours: one texture with baked shade, worn edges and
brushed metal, and drops the faces nobody can see. Used by
build_falling_star.py. Needs numpy.

The shade is measured, not drawn: the mesh is looked at from DIRECTIONS sides
with a depth buffer, and a texel is as dark as the share of them that cannot
see it. A face that no side sees is left out.

No random numbers: the same mesh gives the same picture.
"""
from multiprocessing import Pool

import numpy as np

from guild_metal import alloyed

np.seterr(divide='ignore', over='ignore', invalid='ignore')     # numpy on macOS warns about matmul for nothing; paint() checks the result

DIRECTIONS = 96
PIXELS = 9                         # depth buffer pixels per block
SPILL = (120, 30, 84), (92, 52, 14)     # what light adds to the faces beside it: a lit part, and a lamp


def sphere(n):
    k = np.arange(n) + .5
    z, a = 1 - 2 * k / n, k * np.pi * (1 + 5 ** .5)
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


def looks(args):
    """Which of the points can be seen from far away in this direction."""
    d, quads, normals, points, facing = args
    a = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])
    a /= np.linalg.norm(a)
    frame = np.stack([a, np.cross(d, a), d])
    p = quads[normals @ d > 1e-4] @ frame.T
    low = p[..., :2].reshape(-1, 2).min(0) - .5
    size = np.ceil((p[..., :2].reshape(-1, 2).max(0) + .5 - low) * PIXELS).astype(int)
    depth = np.full((size[1], size[0]), -1e9)
    p[..., :2] = (p[..., :2] - low) * PIXELS
    for q in p:
        for t in ((0, 1, 2), (0, 2, 3)):
            (xa, ya, za), (xb, yb, zb), (xc, yc, zc) = q[t[0]], q[t[1]], q[t[2]]
            e = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
            if abs(e) < 1e-9:
                continue
            x0, x1, y0, y1 = int(min(xa, xb, xc)), int(max(xa, xb, xc)) + 1, int(min(ya, yb, yc)), int(max(ya, yb, yc)) + 1
            gx, gy = np.arange(x0, x1) + .5, (np.arange(y0, y1) + .5)[:, None]
            u = ((yb - yc) * (gx - xc) + (xc - xb) * (gy - yc)) / e
            v = ((yc - ya) * (gx - xc) + (xa - xc) * (gy - yc)) / e
            z = np.where((u >= 0) & (v >= 0) & (u + v <= 1), u * za + v * zb + (1 - u - v) * zc, -1e9)
            part = depth[y0:y1, x0:x1]
            np.maximum(part, z, out=part)
    out = np.zeros(len(points), bool)
    k = np.nonzero(facing @ d > .02)[0]
    s = points[k] @ frame.T
    x, y = ((s[:, :2] - low) * PIXELS).astype(int).T
    x, y = np.clip(x, 0, size[0] - 1), np.clip(y, 0, size[1] - 1)             # a small part alone can have a texel just outside it
    slope = np.sqrt(1 / np.maximum(facing[k] @ d, .1) ** 2 - 1)
    out[k] = s[:, 2] > depth[y, x] - .02 - np.minimum(slope, 4) / PIXELS
    return out


def noise(p, seed=0):
    """Smooth noise from -1 to 1 at points p."""
    cell = np.floor(p).astype(np.int64)
    f = p - cell
    f = f * f * (3 - 2 * f)
    total = 0
    for i in range(8):
        c = np.array([i & 1, i >> 1 & 1, i >> 2 & 1])
        total = total + grain(cell + c, seed) * np.prod(np.where(c, f, 1 - f), 1)
    return total


def grain(cell, seed=0):
    k = np.asarray(cell, np.int64) & 0xffff
    h = (k[:, 0] * 73856093 ^ k[:, 1] * 19349663 ^ k[:, 2] * 83492791 ^ (seed + 1) * 2654435761) & 0xffffffff
    h = (h ^ h >> 15) * 2246822519 & 0xffffffff
    h = (h ^ h >> 13) * 3266489917 & 0xffffffff
    return (h ^ h >> 16) / 2147483648 - 1


def layout(points, density):
    """A face's own flat frame: origin, two axes, and its size in texels."""
    edge = np.roll(points, -1, 0) - points
    u = edge[np.argmax((edge ** 2).sum(1))]
    u = u / np.linalg.norm(u)
    n = np.cross(points[1] - points[0], points[2] - points[0])
    w = np.cross(n / np.linalg.norm(n), u)
    a, b = (points - points[0]) @ u, (points - points[0]) @ w
    size = np.array([np.ptp(a), np.ptp(b)])
    return points[0] + u * a.min() + w * b.min(), u, w, size, np.maximum(1, np.round(size * density)).astype(int)


def engraving(inset, x, y, size, seed, texel, square):
    """Gold inlay on one panel, from 0 to 1: a line that follows the rim, open
    in places, and on a wide, square-cut panel a chain of small diamonds along its middle.
    x, y and inset in blocks."""
    line = np.abs(inset - .36) < texel * .55
    along = (x / size[0] + y / size[1]) * 9 + seed * 3
    out = line & ((along % 3) > .55)
    if square and size[1] > 1.5 and size[0] > 2:
        k = np.arange(5)
        px = size[0] * (.17 + .165 * k)
        py = size[1] * (.5 + .17 * grain(np.stack([k, k * 0 + int((seed + 1) * 500), k * 0], 1), 7))
        for a in range(5):
            out |= np.abs(x - px[a]) + np.abs(y - py[a]) < texel * (2.1 if a == 2 else 1.4)
            if a < 4:
                t = np.clip((x - px[a]) / (px[a + 1] - px[a]), 0, 1)
                out |= (np.abs(y - py[a] - t * (py[a + 1] - py[a])) < texel * .55) & (x >= px[a]) & (x <= px[a + 1])
    return out


def mirror(normals, points, middles, reach):
    """How bright polished metal is, about 1, and how much white glare is on it.
    The game has no reflections, so they are painted: a panel is taken to bulge a
    little, and mirrors a bright horizon with dark ground under it."""
    away = (points - middles) / np.maximum(reach, .3)[:, None]
    up = normals @ np.array([.18, .9, .4]) + away @ np.array([.12, .5, .22])
    sky, ground = 1.42 - .5 * np.clip(up, 0, 1.2), .62 + .5 * np.clip(-up, 0, 1.2)
    edge = np.clip(up / .1 + .5, 0, 1)
    sweep = (points @ np.array([.1, .2, .97])) % 11 - 5.5                    # a soft broad light every few blocks: a sharp one breaks into squares
    glare = .16 * np.exp(-(sweep / 1.5) ** 2)
    return ground + (sky - ground) * edge, glare + .34 * np.exp(-((up - .16) / .12) ** 2)


def paint(faces, groups, colours, lit, density, warm=(), spill=SPILL, width=1024, gloss=0, spark=.06, shine=None, bake=1, dull=(), alloys={}):
    """faces: (corners in blocks, normal, material). groups: lists of face
    numbers that never move against each other. Returns the texture and, for
    each face, None when it is hidden or its corners' (u, v) from 0 to 1, and how
    much warm light falls on it. lit shine by themselves, warm among them are
    lamps; spill is what each kind adds to the faces
    beside it. width: of the texture. Colours called gold and white are treated
    as brass, which turns brown in corners, and as enamel, which chips and
carries a gold inlay. gloss: 0 is worn and matt, 1 is polished: less dirt and
    grain, and every panel mirrors a sky that is not there (mirror).
    bake: how much of the measured shade is painted on; clean metal takes .3.
    dull: colours that mirror nothing, such as a hole or a carrot.
    spark: how grainy what shines is. shine: takes the place of mirror, for a
    large curved skin; called with points and normals. Its faces then have no bright
    rim and no tint of their own.
    alloys: colours that are one of the guild's metals instead, and which (guild_metal.py)."""
    faces = [(np.array(q, float), np.array(n, float), m) for q, n, m in faces]
    plan = [layout(q, density) for q, _, _ in faces]
    spots, owner, inside = [], [], []
    for i, (q, n, _) in enumerate(faces):
        o, u, w, size, (a, b) = plan[i]
        x, y = np.meshgrid((np.arange(-1, a + 1) + .5) / a, (np.arange(-1, b + 1) + .5) / b)          # one texel spare on each side
        x, y = x.ravel(), y.ravel()
        spots.append(o + np.clip(x, .02, .98)[:, None] * size[0] * u + np.clip(y, .02, .98)[:, None] * size[1] * w)
        owner.append(np.full(len(x), i))
    points, owner = np.concatenate(spots), np.concatenate(owner)
    normals = np.array([n for _, n, _ in faces])
    corners = np.array([q for q, _, _ in faces])

    # how far each texel is inside its face, in blocks
    inset = np.full(len(points), 1e9)
    for e in range(4):
        a, b = corners[owner, e], corners[owner, (e + 1) % 4]
        along = b - a
        length = np.linalg.norm(along, axis=1)
        away = np.cross(normals[owner], along / np.maximum(length, 1e-9)[:, None])
        middle = corners.mean(1)[owner]
        d = ((points - a) * away).sum(1) * np.sign(((middle - a) * away).sum(1))
        inset = np.where(length > 1e-6, np.minimum(inset, d), inset)
        points = points - np.where((length > 1e-6) & (d < 0), d, 0)[:, None] * away * np.sign(((middle - a) * away).sum(1))[:, None]

    shade, seen = np.zeros(len(points)), np.zeros(len(points), bool)
    glow, lamp = np.zeros(len(points)), np.zeros(len(points))
    directions = sphere(DIRECTIONS)
    for group in groups:
        mine = np.isin(owner, group)
        facing = normals[owner[mine]]
        at = points[mine] + facing * .03
        with Pool(4) as pool:
            hits = pool.map(looks, [(d, corners[group], normals[group], at, facing) for d in directions])
        weight = np.maximum(0, facing @ directions.T)
        hits = np.array(hits).T
        shade[mine] = (weight * hits).sum(1) / weight.sum(1)
        seen[mine] = shade[mine] > .02                                      # a crack is not a view
        assert np.isfinite(shade[mine]).all() and shade[mine].max() > .9
        for cold, reach in ((True, .42), (False, 1.1)):                     # light that falls on what is near
            lamps = [i for i in group if faces[i][2] in lit and (faces[i][2] not in warm) == cold]
            if not lamps:
                continue
            spots = np.concatenate([[faces[i][0].mean(0), (faces[i][0][0] + faces[i][0][3]) / 2, (faces[i][0][1] + faces[i][0][2]) / 2] for i in lamps])
            near = np.full(mine.sum(), 1e9)
            for part in np.array_split(np.arange(len(at)), max(1, len(at) // 4000)):
                near[part] = ((at[part] ** 2).sum(1)[:, None] - 2 * at[part] @ spots.T + (spots ** 2).sum(1)).min(1)
            (glow if cold else lamp)[mine] = np.exp(-np.sqrt(np.maximum(near, 0)) / reach) * (.3 + .7 * shade[mine])
    visible = np.zeros(len(faces), bool)
    np.logical_or.at(visible, owner, seen)

    # ---- colour
    kind = np.array([m for _, _, m in faces])[owner]
    base = np.array([colours[m] for m in colours], float)[[list(colours).index(m) for m in kind]]
    thin = np.array([min(s[3]) for s in plan])[owner] < .24
    metal = ~np.isin(kind, ['white', *lit])
    tint = grain(np.round(corners.mean(1) * 16), 5)[owner] * (shine is None)
    texel = np.floor(points * density + .01)
    blotch, fine, speck = noise(points / 2.6, 1), noise(points / .7, 2), grain(texel, 3)
    brushed = noise(points * [2.6, 2.6, .3], 4)
    matt = 1 - gloss
    value = 1 + .05 * (1 - .6 * gloss) * tint + matt * (.07 * blotch + .05 * fine + .035 * speck + np.where(metal, .07 * brushed, 0))
    worn = (inset < 1.1 / density) & (fine + .6 * speck > .05) | thin & (speck > -.4)
    rim = (inset < 1.1 / density) & ~thin
    value += np.where(worn & metal & (shade > .45), .2 * matt, 0) + np.where(rim & (shade > .4) & (shine is None), .28 * gloss, 0)
    colour = base * value[:, None]
    gold = kind == 'gold'                                                   # brass: brown where hands and rain do not reach
    age = bake * np.clip((.75 - shade) * 1.3 + .35 * blotch + .25 * fine, 0, .75)[:, None] * (1 - .7 * gloss)
    colour = np.where(gold[:, None], colour * (1 - age) + np.array([122, 78, 44]) * value[:, None] * age, colour)
    chip = (kind == 'white') & (inset < 1.6 / density) & (fine + .5 * speck > .78) & (gloss < .5)
    colour = np.where(chip[:, None], np.array([112, 108, 112]) * value[:, None], colour)
    inlay = np.zeros(len(points), bool)
    for i, (q, _, mat) in enumerate(faces):
        o, u, w, size, _ = plan[i]
        if mat == 'white' and size.min() > .95 and size.max() > 1.6:
            mine = slice(*np.searchsorted(owner, [i, i + 1]))
            inlay[mine] = engraving(inset[mine], (points[mine] - o) @ u, (points[mine] - o) @ w, size, float(tint[mine][0]), 1 / density,
                                     np.linalg.norm(np.cross(q[2] - q[0], q[3] - q[1])) / 2 > .95 * size.prod())
    colour = np.where(inlay[:, None], np.array([226, 168, 86]) * (value + .08 * speck)[:, None], colour)
    dirt = np.clip(1 - shade, 0, 1)[:, None]
    colour = colour * (1 - dirt * np.array([.72, .74, .64]) * (1 - .45 * gloss) * bake)
    if gloss:
        middles = corners.mean(1)
        reach = np.array([max(np.linalg.norm(q - q.mean(0), axis=1).max() * .7, .3) for q in corners])
        bright, glare = shine(points, normals[owner]) if shine else mirror(normals[owner], points, middles[owner], reach[owner])
        plain = np.isin(kind, list(dull))
        bright, glare = np.where(plain, 1, bright), np.where(plain, 0, glare)
        colour = colour * (1 + gloss * (bright - 1))[:, None]
        over = np.maximum(1, colour.max(1) / 244)[:, None]                      # too bright turns pale, not yellow
        colour = colour / over
        colour = colour + (255 - colour) * np.clip((over - 1) * .9 + (gloss * glare * (.25 + .75 * shade))[:, None], 0, .85)
    for name, alloy in alloys.items():
        mine = kind == name
        if mine.any() and name not in dull:
            colour[mine] = alloyed(alloy, points[mine], normals[owner[mine]], points) * (1 - dirt[mine] * np.array([.72, .74, .64]) * bake)
    colour = colour + glow[:, None] * np.array(spill[0]) + lamp[:, None] * np.array(spill[1])
    hot = np.isin(kind, list(lit))
    colour = np.where(hot[:, None], base * (1 + spark * speck[:, None]), colour)
    colour = np.clip(colour, 0, 255).astype('uint8')

    # ---- one picture: like materials side by side, tall ones first
    order = sorted(np.nonzero(visible)[0], key=lambda i: (-plan[i][4][1], faces[i][2], -plan[i][4][0], i))
    start = np.concatenate([[0], np.cumsum([(p[4][0] + 2) * (p[4][1] + 2) for p in plan])])
    x = y = row = 0
    spot = {}
    for i in order:
        a, b = plan[i][4] + 2
        if x + a > width:
            x, y, row = 0, y + row, 0
        spot[i] = (x, y)
        x, row = x + a, max(row, b)
    used = y + row
    height = next(h for h in (32, 64, 128, 256, 512, 1024, 2048, 4096) if h >= used)
    picture = np.zeros((height, width, 3), 'uint8')
    uv = [None] * len(faces)
    for i, (x, y) in spot.items():
        o, u, w, size, (a, b) = plan[i]
        picture[y:y + b + 2, x:x + a + 2] = colour[start[i]:start[i + 1]].reshape(b + 2, a + 2, 3)
        q = faces[i][0] - o
        uv[i] = np.stack([(x + 1 + q @ u / size[0] * a) / width, (y + 1 + q @ w / size[1] * b) / height], 1)
    print(f'texture {width}x{height}, {used} rows used; faces kept {len(spot)} of {len(faces)}')
    return picture, uv, np.bincount(owner, lamp, len(faces)) / np.bincount(owner, minlength=len(faces))
