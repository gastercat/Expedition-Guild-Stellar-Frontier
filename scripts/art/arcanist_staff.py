"""What the staffs that Rei draws for the Arcanist have in common: shapes, and
everything from the paint to the files of the game. Used by
build_first_light_staff.py (初光), build_daystar_staff.py (啟明), build_law_staffs.py
(星律, 雷律), build_corona_new_staff.py (焚天) and build_winter_staff.py (凜冬). Needs numpy
and Pillow. The glass and the person are build_broken_staff.py's.

One unit is SIZE blocks, y = 0 the lower end of the staff. In the game the hand
is the origin. A part that turns is drawn about its own origin; places says
where it goes.
"""
import json
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

import star_circle
from build_broken_staff import LIFT, OWN, backed, blade as leaf, glaze, glazed, light, panes, person, turn, write_glass
from obj_model import Mesh, model, obj_files, painted, render, rx, ry, rz, write_obj
from star_circle import Layer

SIZE = .025                        # blocks per unit
DENSITY, FINE = 5, 4               # as in build_broken_staff.py
COLOURS = {'gold': (232, 164, 60), 'navy': (26, 34, 98), 'edge': (66, 82, 170), 'leather': (24, 28, 74), 'ivory': (240, 226, 208),
           'gild': (255, 214, 130), 'core': (244, 244, 255), 'bead': (255, 232, 160)}
LIT = 'gild', 'core', 'bead', 'glow'
FACETS = ['g_mid', 'g_deep', 'g_light', 'g_mid', 'g_deep', 'g_light']        # round a crystal, so that its sides show
SPILL = (30, 36, 84), (70, 48, 14)
BLUE, LILAC = 0, 1
LIGHT = {BLUE: ((250, 250, 255), (112, 128, 255)), LILAC: ((255, 246, 255), (206, 132, 255))}


def keel(m, left, spine, right, z, thick, mat):
    """A plate in the picture's plane with a ridge along spine, on both faces."""
    for side in (1, -1):
        for rim in (left, right):
            for (a, b), (c, d) in zip(zip(rim, rim[1:]), zip(spine, spine[1:])):
                last = b == d
                p = np.array([(*a, side * z), (*b, side * (0 if last else z)), (*d, side * (0 if last else z + thick)), (*c, side * (z + thick))], float)
                n = np.cross(p[1] - p[0], p[3] - p[0])
                m.quad([p[0], p[1], p[3], p[3]] if last else p, n / np.linalg.norm(n) * (1 if n[2] * side > 0 else -1), mat)
    for rim in (left, right):
        for a, b in zip(rim, rim[1:]):
            e = 0 if b == spine[-1] else z
            p = np.array([(*a, -z), (*b, -e), (*b, e), (*a, z)], float)
            n = np.cross(p[1] - p[0], p[3] - p[0])
            away = np.array([*(np.add(a, b) / 2 - np.mean(spine, 0)), 0])
            m.quad(p if e else [p[0], p[1], p[3], p[3]], n / np.linalg.norm(n) * (1 if n @ away > 0 else -1), mat)


def tube(m, y0, y1, r=1.5):
    """A length of the shaft: eight sides, every second corner a lighter line."""
    turn(m, [(0, y0), (r, y0), (r, y1), (0, y1)], 'navy')
    for k in range(4):
        m.box((-.16, y0, r * 1.02), (.16, y1, r * 1.12), 'edge', ry(k * 90 + 45) @ ry(22.5))


def laurel(m, y, r=3.75, z=1.75):
    """Two twigs round (0, y), leaves on both sides, on both faces."""
    for face in (1, -1):
        for s in (1, -1):
            for k in range(6):
                a = radians(-74 + 21 * k)
                root = np.array([cos(a), sin(a)]) * r
                for lean, long in ((38, 2), (-30, 1.7)):
                    b = a + pi / 2 - radians(lean)
                    tip = root + np.array([cos(b), sin(b)]) * long * (1 - .05 * k)
                    leaf(m, (s * root[0], y + root[1]), (s * tip[0], y + tip[1]), .06, .95, face * z, ((1, 'gold'),), .28 * face, 4)


def limb(m, path, widths, thick, mats, z=0, n=14):
    """A bent plate with a ridge, along a smooth line through the points of path in
    the picture's plane. widths: at equal steps. mats: (up to which share, material)."""
    p = np.array([2 * np.subtract(path[0], 0) - path[1], *path, 2 * np.subtract(path[-1], 0) - path[-2]], float)

    def at(t):
        i = min(int(t * (len(path) - 1)), len(path) - 2)
        u, (a, b, c, d) = t * (len(path) - 1) - i, p[i:i + 4]
        return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)

    rows = []
    for t in np.linspace(0, 1, n + 1):
        way = at(min(1, t + .01)) - at(max(0, t - .01))
        w = np.interp(t, np.linspace(0, 1, len(widths)), widths)
        s = np.array([-way[1], way[0]]) / np.linalg.norm(way) * w / 2
        rows.append((at(t), s, thick * (.25 + .75 * w / max(widths))))
    for k, ((a, s, h), (b, r, g)) in enumerate(zip(rows, rows[1:])):
        mat = next(name for share, name in mats if (k + .5) / n <= share)
        for face in (1, -1):
            for e in (1, -1):
                q = np.array([(*a, z + face * h), (*(a + e * s), z), (*(b + e * r), z), (*b, z + face * g)], float)
                c = np.cross(q[1] - q[0], q[3] - q[0])
                m.quad(q, c / max(np.linalg.norm(c), 1e-9) * (1 if c[2] * face > 0 else -1), mat)


def prism(m, points, z, mat, inset=0, at=(0, 0)):
    """A flat plate with a convex outline, z deep to both sides. inset: drawn in from its outline, for what lies in a frame."""
    p = np.array(points, float) + at
    if inset:
        c = p.mean(0)
        p = c + (p - c) * (1 - inset)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    for side in (1, -1):
        for i in range(1, len(p) - 1, 2):
            q = [p[0], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]]
            m.quad([(*k, side * z) for k in q], (0, 0, side), mat)
    for a, b in zip(p, np.roll(p, -1, 0)):
        n = np.array([b[1] - a[1], a[0] - b[0], 0]) / np.hypot(*(b - a))
        m.quad([(*a, -z), (*b, -z), (*b, z), (*a, z)], n, mat)


def jewel(m, x, y, high, wide, z, thick, frame, gem, Q=np.eye(3)):
    """A diamond on both faces, z away from the middle: a frame (None: none) with a cut stone in it."""
    k = Mesh()
    for side in (1, -1):
        for size, base, top, mat in ((1, z, z + thick * .45, frame), (.64 if frame else 1, z + (thick * .3 if frame else 0), z + thick, gem)):
            if mat is None:
                continue
            rim = [(x, y + high * size), (x + wide * size, y), (x, y - high * size), (x - wide * size, y)]
            for a, b in zip(rim, rim[1:] + rim[:1]):
                p = np.array([(*a, side * base), (*b, side * base), (x, y, side * top), (x, y, side * top)], float)
                n = np.cross(p[1] - p[0], p[2] - p[0])
                k.quad(p, n / np.linalg.norm(n) * (1 if n[2] * side > 0 else -1), mat)
                if mat == frame:
                    d = np.array([b[1] - a[1], a[0] - b[0], 0.]) / np.hypot(b[0] - a[0], b[1] - a[1])
                    k.quad([(*a, side * (z - 1.5)), (*b, side * (z - 1.5)), (*b, side * base), (*a, side * base)], d * (1 if d @ ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0) > 0 else -1), mat)
    m.faces += k.turned(Q).faces


def many_star(m, x, y, points, waist, thick, mats):
    """A star of any number of points, cut like a crystal: a ridge along every point. points: (degrees, how long). mats: the two sides of a ridge."""
    points = sorted(points)
    for i, (a, long) in enumerate(points):
        tip = x + cos(radians(a)) * long, y + sin(radians(a)) * long
        for s, mat in ((1, mats[0]), (-1, mats[1])):
            b, _ = points[(i + s) % len(points)]
            half = radians(a + ((b - a + 180) % 360 - 180) / 2)
            dip = x + cos(half) * waist, y + sin(half) * waist
            for side in (1, -1):
                p = np.array([(x, y, side * thick), (*tip, 0), (*dip, 0), (*dip, 0)], float)
                n = np.cross(p[1] - p[0], p[2] - p[0])
                m.quad(p, n / np.linalg.norm(n) * (1 if n[2] * side > 0 else -1), mat)


def orb(m, y, r, mats, n=10, rows=6):
    """A cut ball. mats go round it, one further in every row."""
    t = np.linspace(0, pi, rows + 1)
    ring = [(r * sin(a), y - r * cos(a)) for a in t]
    for k, (a, b) in enumerate(zip(ring, ring[1:])):
        turn(m, [(max(0, a[0]) if k else 0, a[1]), (b[0] if k < rows - 1 else 0, b[1])], [mats[(i + k) % len(mats)] for i in range(n)], n)


# ---- blades. SHAPE: height, half the width, half of the flat in the middle, half as thick; from the root to the point
def shell(shape, stretch=1, wide=13):
    """(corners, normal, uv, inside), as glazed() has them. Only what lies between
    the shoulders and the point gets longer. wide: of the paint."""
    long, low, high = shape[-1][0], shape[-3][0], shape[-2][0]
    up = lambda y: y if y < low else low + (y - low) * stretch if y <= high else y + (high - low) * (stretch - 1)
    out = []
    for (y0, w0, i0, z0), (y1, w1, i1, z1) in zip(shape, shape[1:]):
        for face in (1, -1):
            for s in (1, -1):
                for (a, za), (b, zb), (c, zc), (d, zd) in ((((w0, 0), (w1, 0), (i1, z1), (i0, z0))), (((i0, z0), (i1, z1), (0, z1 * 1.2), (0, z0 * 1.2)))):
                    p = np.array([(s * a, y0, face * za), (s * b, y1, face * zb), (s * c, y1, face * zc), (s * d, y0, face * zd)], float)
                    n = np.cross(p[1] - p[0], p[3] - p[0])
                    n = n / np.linalg.norm(n) * (1 if n[2] * face > 0 else -1)
                    uv = np.stack([p[:, 0] / wide + .5, p[:, 1] / long], 1)
                    p[:, 1] = [up(k) for k in p[:, 1]]
                    out += [(p, n, uv, False), (p, -n, uv, True)]
    return out


def pane(shape, body=(96, 104, 246), left=(206, 150, 255), right=(120, 208, 255), pale_=(242, 244, 255), wide=13, extra=None):
    """The paint of a blade, RGBA: what is at (x, y) of its front. body turns to left
    and right further up, bright along every edge. extra(x, y, w): (colour, how
    much) of what is in the glass."""
    w_, h_, long = 128, 512, shape[-1][0]
    y, x = np.mgrid[:h_, :w_].astype(float) + .5
    x, y = (x / w_ - .5) * wide, y / h_ * long
    ys, broad, flat, _ = np.array(shape, float).T
    w, i = np.interp(y, ys, broad), np.interp(y, ys, flat)
    down = np.clip((y - 25) / 40, 0, 1)[..., None]
    side = np.clip(x / 9 + .5, 0, 1)[..., None]
    low = np.array(left) * (1 - side) + np.array(right) * side
    colour = np.array(body) * (1 - down * .75) + low * down * .75
    cloud = .5 + .5 * np.sin(x * .9 + 2.1 * np.sin(y * .21)) * np.sin(y * .33 + 1.3 * np.sin(x * .7))
    colour = colour * (.84 + .22 * cloud[..., None])
    more = 0
    if extra:
        tint, more = extra(x, y, w)
        colour = colour * (1 - more[..., None]) + np.array(tint, float) * more[..., None]
    line = np.maximum(np.exp(-((np.abs(x) - w + .2) / .2) ** 2), .8 * np.exp(-((np.abs(x) - i) / .12) ** 2))
    glint = .3 * np.exp(-((((x + y * .55) % 17) - 8) / .8) ** 2)
    pale = np.clip(line + glint + .35 * np.exp(-(x / .9) ** 2), 0, 1)[..., None]
    alpha = np.where(np.abs(x) > i, .46, .34) + .1 * cloud + .6 * pale[..., 0] + .5 * more
    colour = np.minimum(colour, 255)
    return np.dstack([colour * (1 - pale) + np.array(pale_) * pale, np.clip(alpha, 0, .96) * 255]).astype('uint8')


def cracks(paths, width=.16, colour=(238, 226, 255)):
    """Lines in the glass, for pane(extra=...): lightning, or whatever else paths draw."""
    def at(x, y, w):
        near = np.full(x.shape, 1e9)
        for path in paths:
            for (x0, y0), (x1, y1) in zip(path, path[1:]):
                d = np.array([x1 - x0, y1 - y0])
                t = np.clip(((x - x0) * d[0] + (y - y0) * d[1]) / (d @ d), 0, 1)
                near = np.minimum(near, np.hypot(x - x0 - t * d[0], y - y0 - t * d[1]))
        return colour, np.clip(np.exp(-(near / width) ** 2) + .3 * np.exp(-(near / (width * 4)) ** 2), 0, 1)
    return at


def opened(shape, paint, circle, root, disc, wide=13):
    """What shot() draws as well when the blade is out: a function of its size."""
    flat = [(np.array([(-17, disc, -17), (17, disc, -17), (17, disc, 17), (-17, disc, 17)], float), np.array([0, s, 0.]), np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float), False) for s in (1, -1)]
    return lambda k: [(flat, circle), ([(p * k + np.array([0, root, 0]), *rest) for p, *rest in shell(shape, wide=wide)], paint)]


def gleam(y, colours=(BLUE, LILAC), size=1):
    """The star in a crystal, seen from two sides. A second colour is a smaller one that stands askew."""
    g = Layer()
    g.star(0, 0, 3.4 * size, colours[0])
    if len(colours) > 1:
        g.star(0, 0, 1.8 * size, colours[1], pi / 4)
    g.faces = [(p @ Q.T + np.array([0, y, 0]), uv) for Q in (np.eye(3), ry(90)) for p, uv in g.faces]
    return {'gleam': g}


def finish(out, name, parts, hand, glass, gleam_, places={}, colours=COLOURS, core=LIGHT, by=None, rim=1, white=(236, 255, 248)):
    """Paints the parts and writes <name>, <name>_glass and <name>_light. Returns
    shot(), which draws the staff, and what ship() wants. places: for a part that
    turns, how it lies and where. glass: colour of each kind of pane; rim: how
    bright the edges between panes are, and white what they are bright in."""
    from PIL import Image
    out.mkdir(parents=True, exist_ok=True)
    star_circle.CORE = core
    by = by or f'build_{name}_staff.py'
    clear = {n: k for n, m in parts.items() if (k := glazed(m, glass))}
    print({n: len(m.faces) for n, m in parts.items()}, sum(len(m.faces) for m in parts.values()))
    picture, shown = painted(parts, [(n,) for n in parts], colours, LIT, DENSITY / FINE, scale=FINE, spill=SPILL, width=256, gloss=.9, spark=.012)
    shown = {n: backed([(p / FINE, *rest) for p, *rest in faces]) for n, faces in shown.items()}
    tiles, ramp, up, still = panes(glass, rim, white), star_circle.gradient(), np.array([0, hand, 0]), np.zeros(3)
    small = {n: [((p - (0 if n in places else up)) * SIZE, *rest) for p, *rest in faces] for n, faces in shown.items()}
    write_obj(out, name, picture, small, still=tuple(n for n in small if n not in places), by=by, night=OWN, lift=LIFT)
    write_glass(out, {n: [(p - (0 if n in places else up), *rest) for p, *rest in faces] for n, faces in clear.items()}, tiles, f'{name}_glass', SIZE, by)
    layers = {n: Layer() for n in gleam_}
    for n, layer in layers.items():
        layer.faces = [((p - up) * SIZE, uv) for p, uv in gleam_[n].faces]
    text, mtl = star_circle.obj(layers, f'{name}_light.png', f'{name}_light', 0, tuple(layers))
    (out / f'{name}_light.obj').write_text(text.replace('star_circle.py', by))
    (out / f'{name}_light.mtl').write_text(mtl)
    Image.fromarray(ramp).save(out / f'{name}_light.png')

    moved = lambda some, Q, o: [(p @ Q.T + o, Q @ n, *rest) for p, n, *rest in some]
    faces = [f for n, some in shown.items() for f in moved(some, *places.get(n, (np.eye(3), still)))]
    panes_ = [f for n, some in clear.items() for f in moved(some, *places.get(n, (np.eye(3), still)))]
    seen, body = person(picture)
    body = [(p * .03 / SIZE + up, *rest) for p, *rest in body]                # person() is drawn for a staff of .03 blocks a unit

    def shot(yaw, pitch, scale, size, centre, more=(), back=(2, 2, 30), held=False):
        """more: (faces, paint) of see-through things to draw as well."""
        centre = np.array(centre, float)
        image, depth = render(seen, faces + (body if held else []), yaw, pitch, scale, size, centre, False, LIT, LIFT, True)
        image = np.asarray(image).copy()
        image[(image == image[0, 0]).all(2)] = back
        bare = Image.fromarray(image)
        done = light(glaze(bare, depth, {'x': panes_}, tiles, yaw, pitch, scale, size, centre), bare, gleam_, ramp, yaw, pitch, scale, size, centre)
        for some, paint in more:
            done = glaze(done, depth, {'x': some}, paint, yaw, pitch, scale, size, centre)
        return done

    return shot, (list(small), list(clear), list(layers))


def sheet(path, size, shot, *shots):
    from PIL import Image
    out = Image.new('RGB', size)
    for x, *rest in shots:
        out.paste(shot(*rest), (x, 0))
    out.save(path)


def icon(shot, path, middle=76):
    """The upper part of the staff, leaning as items do. See-through is what differs on black and on white."""
    from PIL import Image
    size = 1024
    dark, pale = (np.asarray(shot(0, 6, 15, (size, size), (0, middle, 0), back=(c, c, c))).astype(float) for c in (0, 255))
    alpha = 1 - (pale - dark).mean(2) / 255
    colour = np.where(alpha[..., None] > .02, dark / np.maximum(alpha, .02)[..., None], 0)
    image = Image.fromarray(np.dstack([np.clip(colour, 0, 255), alpha * 255]).astype('uint8'), 'RGBA').rotate(-40, Image.BICUBIC).crop((190, 190, 834, 834)).resize((64, 64), Image.LANCZOS)
    pixels = np.asarray(image).copy()
    pixels[..., 3] = np.where(pixels[..., 3] > 70, 255, 0)                   # the game cuts, it does not blend
    Image.fromarray(pixels, 'RGBA').save(path)


def blade_file(out, name, paint):
    """The paint of its blade, for ship(more=...)."""
    from PIL import Image
    Image.fromarray(paint).save(out / 'blade.png')
    return {f'textures/effect/starmark/blade_{name}.png': (out / 'blade.png').read_bytes()}


def ship(out, name, made, more={}):
    """One model for every part. Their order is parts in kubejs/startup_scripts/eg_arcanist_staffs.js.
    more: other files, by their path in kubejs/assets/egsf."""
    if '--ship' not in sys.argv:
        return
    home, (solid, clear, layers) = Path(__file__).parents[2] / 'kubejs/assets/egsf', made
    models = {n: model(name, show=(n,), every=solid) for n in solid}
    models.update({'glass_' + n: model(f'{name}_glass', show=(n,), every=clear, glass=True) for n in clear})
    models.update({'light_' + n: model(f'{name}_light', show=(n,), every=layers, glass=True) for n in layers})
    here = lambda text: text.replace('egsf_probe:models/item/', f'egsf:models/item/{name}_staff/').replace('egsf_probe:item/', f'egsf:item/{name}_staff/')
    files = {f'models/item/{name}_staff/{n}.json': here(json.dumps({k: v for k, v in m.items() if k != 'display'}, indent=1)) for n, m in models.items()}
    for n in (name, f'{name}_glass', f'{name}_light'):
        for path, data in obj_files(out, n).items():
            files[path.replace('assets/egsf_probe/', '').replace('/item/', f'/item/{name}_staff/')] = here(data) if isinstance(data, str) else data
    files[f'textures/item/{name}_staff/icon.png'] = (out / 'icon.png').read_bytes()
    files.update(more)
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(data.encode() if isinstance(data, str) else data)
    print(len(files), 'files;', ' '.join(models))
