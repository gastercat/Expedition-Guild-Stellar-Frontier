"""Tools for models too large or too slanted for boxes: a mesh drawn in plain
colours becomes an OBJ with one baked texture that the game loads. Needs numpy,
and Pillow. How to use it: .claude/skills/guild-model/mesh.md. The first model
made with it is build_falling_star.py.

    mesh = Mesh(); mesh.box((0, 0, 0), (2, 1, 1), 'steel')
    picture, shown = painted({'body': mesh}, [('body',)], COLOURS, lit=('lamp',), density=7)
    write_obj(folder, 'name', picture, shown, still=('body',))
    views(picture, shown, 'preview.png', [...], lit=('lamp',))
    test_pack('probe.zip', {1: ('name', model('name'))}, obj_files(folder, 'name'))
"""
import json
import re
import zipfile
from math import cos, pi, radians, sin

import numpy as np

from mesh_paint import SPILL, paint

I = np.eye(3)
NIGHT = {'body': .2, 'near': .55, 'glow': 1}   # light of its own, 0 to 1: the model, what is beside a lamp, what shines
PACK = 'egsf_probe'                # name space of a test pack
ITEM = 'structure_void'            # the vanilla item whose CustomModelData a test pack uses


def rx(a):
    a = radians(a)
    return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])


def ry(a):
    a = radians(a)
    return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])


def rz(a):
    a = radians(a)
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])


class Mesh:
    """Faces of one part: (four corners, outward normal, material). A triangle
    repeats its last corner. Q turns a shape, o moves it."""

    def __init__(self):
        self.faces = []

    def turned(self, Q, o=(0, 0, 0)):
        """All of it so far, turned by Q and moved by o: rx(-90) stands up what was drawn along z."""
        self.faces = [(p @ Q.T + np.array(o, float), Q @ n, mat) for p, n, mat in self.faces]
        return self

    def quad(self, points, normal, mat):
        self.faces.append((np.array(points, float), np.array(normal, float), mat))

    def solid(self, points, mat):
        """Any six-sided block: four corners, then the four opposite them."""
        p = np.array(points, float)
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            q = p[list(f)]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            n /= np.linalg.norm(n)
            self.quad(q, n if n @ (q.mean(0) - p.mean(0)) > 0 else -n, mat)

    def box(self, low, high, mat, Q=I, o=(0, 0, 0)):
        """A box between two corners. Large ones get chamfered edges."""
        low, high, o = np.minimum(low, high) * 1., np.maximum(low, high) * 1., np.array(o, float)
        size, middle = high - low, (low + high) / 2
        v = min(.28, size.min() * .14) if size.min() >= 1.2 else 0

        def corner(axis, signs):                       # as the face across axis has it
            return Q @ (middle + np.array(signs) * (size / 2 - v * (np.arange(3) != axis))) + o

        def signs(*pairs):
            out = [0, 0, 0]
            for k, e in pairs:
                out[k] = e
            return out

        for axis in range(3):
            a, b = [k for k in range(3) if k != axis]
            for e in (1, -1):
                self.quad([corner(axis, signs((axis, e), (a, u), (b, w))) for u, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))],
                          Q @ np.array(signs((axis, e))), mat)
            for u in (1, -1) if v else ():
                for w in (1, -1):
                    self.quad([corner(f, signs((axis, e), (a, u), (b, w))) for e, f in ((1, a), (1, b), (-1, b), (-1, a))],
                              Q @ np.array(signs((a, u), (b, w))) / 2 ** .5, mat)
        for x, y, z in [(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)] if v else ():
            p = [corner(k, (x, y, z)) for k in range(3)]
            self.quad(p + [p[2]], Q @ np.array([x, y, z]) / 3 ** .5, mat)

    def lathe(self, profile, mat, n=8, o=(0, 0, 0), Q=I):
        """A profile of (radius to the flat, z) turned round Z in n sides. A
        list of materials goes round the sides."""
        t = (np.arange(n + 1) + .5) * 2 * pi / n
        rim, o = np.stack([np.sin(t), np.cos(t)], 1) / cos(pi / n), np.array(o, float)
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            length = np.hypot(r1 - r0, z1 - z0)
            for i in range(n):
                a = t[i] + pi / n
                normal = np.array([sin(a) * (z1 - z0), cos(a) * (z1 - z0), -(r1 - r0)]) / length
                p = [(*rim[i] * r0, z0), (*rim[i + 1] * r0, z0), (*rim[i + 1] * r1, z1), (*rim[i] * r1, z1)]
                if r0 < 1e-6:
                    p = [p[0], p[2], p[3], p[3]]
                elif r1 < 1e-6:
                    p = [p[0], p[1], p[2], p[2]]
                self.quad([Q @ np.array(k) + o for k in p], Q @ normal, mat[i % len(mat)] if isinstance(mat, list) else mat)

    def ring(self, r, z0, z1, mat, n=8, o=(0, 0, 0)):
        """A disc or a cylinder with chamfered rims."""
        v = min(.25, (z1 - z0) * .2, r * .1)
        self.lathe([(0, z0), (r - v, z0), (r, z0 + v), (r, z1 - v), (r - v, z1), (0, z1)], mat, n, o)

    def plates(self, x0, x1, z0, z1, y, mat, Q=I, cols=(1,), rows=(1,), h=.34, bolts=False):
        """A face at height y split into bevelled panels with seams between.
        bolts: the colour of a bolt in each corner."""
        seam = .12
        xs = x0 + (x1 - x0) * np.cumsum((0,) + tuple(cols)) / sum(cols)
        zs = z0 + (z1 - z0) * np.cumsum((0,) + tuple(rows)) / sum(rows)
        for a, b in zip(xs + seam, xs[1:] - seam):
            for e, f in zip(zs + seam, zs[1:] - seam):
                v = min(.3, (b - a) / 5, (f - e) / 5)
                self.solid([Q @ np.array(p) for p in ((a, y, e), (b, y, e), (b, y, f), (a, y, f), (a + v, y + h, e + v),
                                                      (b - v, y + h, e + v), (b - v, y + h, f - v), (a + v, y + h, f - v))], mat)
        for x, z in [(x, z) for x in (x0 + .6, x1 - .6) for z in (z0 + .6, z1 - .6)] if bolts else ():
            self.lathe([(.22, 0), (.16, .16), (0, .16)], bolts, 6, Q @ np.array([x, y + h, z]), Q @ rx(-90))


def painted(parts, groups, colours, lit=(), density=7, warm=(), scale=1, same={}, near=.22, spill=SPILL, width=1024, gloss=0, spark=.06, shine=None, bake=1, dull=(), alloys={}):
    """parts: name to Mesh. groups: names that never move against each other;
    shade is only baked within one. same: a part that is a turned copy of
    another, and which; it shares that one's paint. scale: blocks per unit.
    warm, spill, width, gloss, spark, shine, bake, dull, alloys: see mesh_paint.paint.
    Returns the texture, and per part its visible faces: (corners in blocks,
    normal, colour, uv, which of NIGHT)."""
    first, faces = {}, []
    for n in [n for group in groups for n in group]:
        first[n] = len(faces)
        faces += [(q * scale, normal, mat) for q, normal, mat in parts[n].faces]
    spans = [[i for n in group for i in range(first[n], first[n] + len(parts[n].faces))] for group in groups]
    picture, uv, lamps = paint(faces, spans, colours, lit, density, warm, spill, width, gloss, spark, shine, bake, dull, alloys)
    out = {}
    for n, mesh in parts.items():
        at = first[same.get(n, n)]
        out[n] = [(q * scale, normal, mat, uv[at + i], 'glow' if mat in lit else 'near' if lamps[at + i] > near else 'body')
                  for i, (q, normal, mat) in enumerate(mesh.faces) if uv[at + i] is not None]
    return picture, out


def lifted(normal, lift):
    """The normal, leaning towards the sky."""
    n = np.array(normal, float) + (0, lift, 0)
    return n / max(np.linalg.norm(n), 1e-6)


def rounded(parts, crease):
    """For each corner the mean of the faces that meet there at less than crease degrees, so light runs over an edge."""
    meet = {}
    for faces in parts.values():
        for points, normal, *_ in faces:
            size = np.linalg.norm(np.cross(points[2] - points[0], points[3] - points[1])) + 1e-9
            for k in points:
                meet.setdefault(tuple(np.round(k, 3)), []).append((np.array(normal, float), size))
    flat = cos(radians(crease))

    def at(point, normal):
        near = sum((n * size for n, size in meet[tuple(np.round(point, 3))] if n @ normal > flat), np.zeros(3))
        return near / np.linalg.norm(near)
    return at


def write_obj(folder, file, picture, parts, still, by='obj_model.py', night=NIGHT, lift=0, crease=0):
    """Three materials on one texture, after NIGHT. The game reads Ka as light of
    its own. It still darkens a face that looks away from the sky, so a glowing
    face says it looks up; on a part that is not still, along the z axis. A part
    that turns round an upright axis counts as still. lift: how far every other
    face leans towards the sky, for something white: upright faces only get 74 %.
    crease: edges flatter than so many degrees are rounded off in the light."""
    from PIL import Image
    folder.mkdir(parents=True, exist_ok=True)
    lines = [f'# Written by scripts/art/{by}. Do not edit.', f'mtllib {file}.mtl', 'vn 0 1 0', 'vn 0 0 1']
    index = {'v': {}, 'vt': {}, 'vn': {'0 1 0': 1, '0 0 1': 2}}

    def number(kind, key):
        if key not in index[kind]:
            index[kind][key] = len(index[kind]) + 1
            lines.append(f'{kind} {key}')
        return index[kind][key]

    soft = rounded(parts, crease) if crease else None
    for name, faces in parts.items():
        lines.append(f'o {name}')
        for level in night:
            some = [f for f in faces if f[4] == level]
            if some:
                lines.append('usemtl ' + level)
            for points, normal, _, uv, _ in some:
                keep = [i for i, k in enumerate(points) if i == 0 or np.abs(k - points[i - 1]).max() > 1e-6]
                if np.cross(points[keep[1]] - points[keep[0]], points[keep[2]] - points[keep[0]]) @ normal < 0:      # counter-clockwise from outside
                    keep = keep[::-1]
                ids = []
                for i in keep:
                    n = soft(points[i], normal) if soft else normal
                    lean = number('vn', ' '.join(f'{k:.3f}' for k in lifted(n, lift) + 0.).replace('-0.000', '0.000')) if (lift or soft) and level != 'glow' else None
                    v = number('v', ' '.join(f'{k:.4f}' for k in points[i] + 0.).replace('-0.0000', '0.0000'))
                    t = number('vt', f'{uv[i][0]:.5f} {1 - uv[i][1]:.5f}')
                    ids.append(f'{v}/{t}' + (f'/{1 if name in still else 2}' if level == 'glow' else f'/{lean}' if lean else ''))
                lines.append('f ' + ' '.join(ids))
    (folder / f'{file}.obj').write_text('\n'.join(lines) + '\n')
    (folder / f'{file}.mtl').write_text(''.join(f'newmtl {n}\nKa {a} {a} {a}\nKd 1 1 1\nmap_Kd {file}.png\n' for n, a in night.items()))
    Image.fromarray(picture).save(folder / f'{file}.png', optimize=True)


def model(file, texture=None, show=None, every=(), glass=False, gui=.008):
    """The item model of an OBJ. show: only these of its parts, out of every one.
    glass: see-through. Never leave the render type out: the game then draws the
    model late and slowly, and what is see-through as solid."""
    out = {'loader': 'forge:obj', 'model': f'{PACK}:models/item/{file}.obj', 'flip_v': True, 'automatic_culling': False,
           'render_type': 'minecraft:translucent' if glass else 'minecraft:solid',
           'transform': {'translation': [.5, .5, .5]},     # items are drawn half a block off: put the origin back on the entity
           'textures': {'particle': f'{PACK}:item/{texture or file}'},
           'display': {'gui': {'rotation': [15, -60, 0], 'scale': [gui] * 3}}}
    return out if show is None else {**out, 'visibility': {n: n in show for n in every}}


def obj_files(folder, file, picture=True):
    """An OBJ with its materials and texture, as files of a test pack."""
    root = f'assets/{PACK}'
    out = {f'{root}/models/item/{file}.obj': (folder / f'{file}.obj').read_text(),
           f'{root}/models/item/{file}.mtl': re.sub(r'map_Kd (\w+)\.png', rf'map_Kd {PACK}:item/\1', (folder / f'{file}.mtl').read_text())}
    for end in ('.png', '.png.mcmeta'):
        if picture and (folder / (file + end)).exists():
            out[f'{root}/textures/item/{file}{end}'] = (folder / (file + end)).read_bytes()
    return out


def test_pack(path, models, files, about='Test only.'):
    """A resource pack (and data pack, if files has data) that shows models on
    ITEM without registering anything. models: CustomModelData to (name, model())."""
    vanilla = {'parent': 'item/generated', 'textures': {'layer0': f'item/{ITEM}'},
               'overrides': [{'predicate': {'custom_model_data': k}, 'model': f'{PACK}:item/{n}'} for k, (n, _) in sorted(models.items())]}     # the game takes the last that fits
    every = {'pack.mcmeta': json.dumps({'pack': {'pack_format': 15, 'description': about}}),
             f'assets/minecraft/models/item/{ITEM}.json': json.dumps(vanilla),
             **{f'assets/{PACK}/models/item/{n}.json': json.dumps(m) for n, m in models.values()}, **files}
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as pack:
        for n, data in every.items():
            pack.writestr(zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)


def render(picture, faces, yaw, pitch, scale, size, centre, night=False, lit=(), lift=0, deep=False):
    """An orthographic view with a depth buffer, lit the way the game lights items.
    scale: pixels per block. centre: the block in the middle of the picture. deep: the depth of every pixel as well."""
    from PIL import Image
    w, h = size
    view, k = rx(pitch) @ ry(yaw), 1 / np.linalg.norm([.2, 1, .7])
    lamps = np.array([[.2, 1, -.7], [-.2, 1, .7]]) * k
    image, depth = np.full((h, w, 3), (24, 26, 38) if night else (128, 134, 142), 'uint8'), np.full((h, w), -1e9)
    texture = picture.astype(float)
    for points, normal, mat, uv, kind in faces:
        if (view @ normal)[2] <= .001:
            continue
        p = (points - centre) @ view.T
        x, y, z = w / 2 + p[:, 0] * scale, h / 2 - p[:, 1] * scale, p[:, 2]
        light = 1 if mat in lit else min(1, .4 + .6 * np.maximum(0, lamps @ (lifted(normal, lift) if lift else normal)).sum()) * (max(.3, NIGHT[kind]) if night else 1)
        for t in ([0, 1, 2], [0, 2, 3]):
            (xa, xb, xc), (ya, yb, yc), (za, zb, zc) = x[t], y[t], z[t]
            x0, x1, y0, y1 = max(0, int(x[t].min())), min(w - 1, int(x[t].max()) + 1), max(0, int(y[t].min())), min(h - 1, int(y[t].max()) + 1)
            d = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
            if x0 > x1 or y0 > y1 or abs(d) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            a = ((yb - yc) * (gx - xc) + (xc - xb) * (gy - yc)) / d
            b = ((yc - ya) * (gx - xc) + (xa - xc) * (gy - yc)) / d
            far = a * za + b * zb + (1 - a - b) * zc
            seen = depth[y0:y1 + 1, x0:x1 + 1]
            on = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6) & (far > seen)
            seen[on] = far[on]
            at = a[on][:, None] * uv[t[0]] + b[on][:, None] * uv[t[1]] + (1 - a - b)[on][:, None] * uv[t[2]]
            texel = np.clip((at * texture.shape[1::-1]).astype(int), 0, np.array(texture.shape[1::-1]) - 1)
            image[y0:y1 + 1, x0:x1 + 1][on] = texture[texel[:, 1], texel[:, 0]] * light
    return (Image.fromarray(image), depth) if deep else Image.fromarray(image)


def views(picture, parts, path, shots, lit=(), width=2000):
    """A sheet. shots: (x, y, w, h, yaw, pitch, scale, centre, night), one per picture."""
    from PIL import Image
    faces = [f for part in parts.values() for f in part]
    sheet = Image.new('RGB', (width, max(y + h for _, y, _, h, *_ in shots)))
    for x, y, w, h, yaw, pitch, scale, centre, night in shots:
        sheet.paste(render(picture, faces, yaw, pitch, scale, (w, h), centre, night, lit), (x, y))
    sheet.save(path)
