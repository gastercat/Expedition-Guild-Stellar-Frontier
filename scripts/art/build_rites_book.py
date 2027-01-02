#!/usr/bin/env python3
"""The book of the Stellar Rites as a thing with leaves, after rena's book A in 64 x 64 and her drawing
of how it is bound (.claude/art-briefs/star_altar/v2/book_64: book_fold.png, book_detail.png).

    python3 scripts/art/build_rites_book.py <folder> [--ship]

Units are sixteenths of a block; y is up along the spine. Every part has its own middle, so that the
client can move it without steps (kubejs/client_scripts/eg_rites_book.js, which knows the same M, C,
T, L, H):

- back: lies open to the right of its hinge (x = 0), the outside of the cover on z = 0, the leaves over
  it up to z = C + T. front: the same to the left. ARCHES of each, from flat (shut) to vaulted, with
  the leaves sinking into the middle (open).
- spine: from x = -2 M to 0 as it lies when the book is open, the rings of the binding on it.
- shut and open: all of it put together, for everybody else and for a book on the ground.

The leaves that turn are drawn by the client. Two looks on the same shapes: notes and woken.
--ship also writes everything into kubejs/assets/egsf.
"""
import json
import sys
from math import cos, pi, sin
from pathlib import Path

HOME = Path(__file__).parents[2] / 'kubejs/assets/egsf'
BRIEF = Path(__file__).parents[2] / '.claude/art-briefs/star_altar/v2'
SAY = 'Expedition Guild, scripts/art/build_rites_book.py'
W, H, C, T = 6.8, 7.4, .16, .78                 # cover: wide, high, thick; T: half of the leaves
L, LH = 6.42, 6.96                              # the leaves
M = C + T                                       # half the spine
ARCHES, SEGMENTS, LAYERS = 9, 9, 6
SIZE, FINE = 256, 4                             # the sheet: 256 x 256, drawn at four times that, for the title
PLACES = {'front': (0, 0), 'back': (64, 0), 'left': (128, 0), 'right': (192, 0), 'front_glow': (0, 64), 'spine': (64, 64)}
INKS = {'navy': (22, 44, 84), 'deep': (12, 24, 50), 'gold': (228, 168, 66), 'bronze': (150, 98, 40), 'cream': (240, 222, 184), 'paper': (222, 198, 154), 'edge': (176, 144, 98), 'gutter': (120, 84, 48),
        'ring': (52, 34, 40), 'ribbon': (44, 98, 168), 'ribbon2': (30, 70, 128)}
SPOT = {n: (136 + 12 * (i % 8), 72 + 12 * (i // 8)) for i, n in enumerate(INKS)}


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


CODEX = BRIEF.parents[1] / 'star_codex'            # the book once it has woken all the way: another cover, with the Plough on it


def face(name, look):
    """One side of the cover, 64 by 64, or None."""
    from PIL import Image
    if look == 'codex' and name == 'front':
        return Image.open(CODEX / 'codex_cover.png').convert('RGBA')
    file = BRIEF / 'book_64' / ('book_spine.png' if name == 'spine' else f"book_{name}_{'woken' if look == 'codex' else look}.png")
    if not file.exists():
        return None
    pic = Image.open(file).convert('RGBA')
    return Image.alpha_composite(pic, Image.open(CODEX / 'codex_dipper_glow.png').convert('RGBA')) if look == 'codex' and name == 'front_glow' else pic


def sheet(look):
    from PIL import Image, ImageDraw, ImageFont
    pic = Image.new('RGBA', (SIZE * FINE, SIZE * FINE))
    for name, (x, y) in PLACES.items():
        side = face(name, look)
        if side:
            pic.paste(side.resize((64 * FINE, 64 * FINE), Image.NEAREST), (x * FINE, y * FINE))
    pen = ImageDraw.Draw(pic)
    for name, (x, y) in SPOT.items():
        pen.rectangle(((x - 5) * FINE, (y - 5) * FINE, (x + 5) * FINE, (y + 5) * FINE), fill=(*INKS[name], 255))
    for path in ('/System/Library/Fonts/PingFang.ttc', '/System/Library/Fonts/STHeiti Medium.ttc', '/System/Library/Fonts/Hiragino Sans GB.ttc'):
        if Path(path).exists():                                  # rena left x 13 to 51, y 47 to 54 free for it
            pen.text((32.5 * FINE, 51 * FINE), '星界法典' if look == 'codex' else '星界秘儀', font=ImageFont.truetype(path, 31), fill=(255, 224, 140, 255) if look == 'notes' else (170, 246, 250, 255), anchor='mm')
            break
    return pic


class Part:
    def __init__(self):
        self.faces = []                         # ([4 corners], [4 places on the sheet], shines, normal or None)

    def quad(self, corners, uv, shines=False, normal=None):
        """corners: counterclockwise as one looks at it. uv: an ink, or one place for each."""
        if isinstance(uv, str):
            uv = [SPOT[uv]] * 4
        self.faces.append((corners, uv, shines, normal))

    def box(self, lo, hi, ink, but=()):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        sides = {'z+': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'z-': [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], 'x+': [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)],
                 'x-': [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], 'y+': [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], 'y-': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
        for name, corners in sides.items():
            if name not in but:
                self.quad(corners, ink)

    def mirrored(self):
        out = Part()
        out.faces = [([(-x, y, z) for x, y, z in c[::-1]], uv[::-1], s, (-n[0], n[1], n[2]) if n else None) for c, uv, s, n in self.faces]
        return out

    def moved(self, move):
        out = Part()
        origin = move((0, 0, 0))
        out.faces = [([move(p) for p in c], uv, s, tuple(a - b for a, b in zip(move(n), origin)) if n else None) for c, uv, s, n in self.faces]
        return out


def place(name, u, v):
    x, y = PLACES[name]
    return x + 64 * u, y + 64 * v


def top(o, u):
    """The uppermost leaf from the middle (u 0) to its edge (1): x and z. o: how far the book is open."""
    x0 = .04 - (M - .05) * o
    x = x0 + (L - x0) * u
    rise = 1 + (smooth(u / .2) * .86 + .14 - 1) * o
    return x, C + T * rise + o * (.34 * sin(pi * min(1, u / .62) ** .8) * (u < .62) - .16 * smooth((u - .5) / .5))


def half(o, front):
    """The right half, or the left one mirrored."""
    p, h, k = Part(), H / 2, LH / 2
    cover = 'front' if front else 'back'
    flip = (lambda u: u) if front else (lambda u: 1 - u)         # seen from outside, the hinge of the front is on its left
    out = lambda x, y: place(cover, flip(1 - x / W) if front else 1 - x / W, .5 - y / H)
    if front:
        out = lambda x, y: place(cover, x / W, .5 - y / H)       # mirrored later: the hinge at u 0
    p.quad([(W, -h, 0), (0, -h, 0), (0, h, 0), (W, h, 0)], [out(W, -h), out(0, -h), out(0, h), out(W, h)])
    if front:
        glow = lambda x, y: place('front_glow', x / W, .5 - y / H)
        p.quad([(W, -h, -.015), (0, -h, -.015), (0, h, -.015), (W, h, -.015)], [glow(W, -h), glow(0, -h), glow(0, h), glow(W, h)], True)
    p.box((0, -h, 0), (W, h, C), 'navy', but=('z-', 'x-'))
    for s in (-1, 1):                                            # the metal corners stand out a little
        a, b = sorted((s * (h - 1.05), s * (h + .07)))
        p.box((W - 1.05, a, C * .2), (W + .07, b, C + .07), 'gold')
    # the leaves, in layers that do not end at the same place
    us = [i / SEGMENTS for i in range(SEGMENTS + 1)]
    us = [u ** 1.35 for u in us]
    line = [top(o, u) for u in us]
    ends = [0, -.1, -.03, -.13, -.05, -.09, 0]
    for j in range(LAYERS):
        lo, hi = j / LAYERS, (j + 1) / LAYERS
        end = ends[j] + .2 * o * (1 - hi)
        at = lambda i, f: (line[i][0] + (end if i == SEGMENTS else 0), C + (line[i][1] - C) * f)
        ink = ('cream', 'paper')[j % 2]
        for i in range(SEGMENTS):
            (xa, a0), (xb, b0), (_, a1), (_, b1) = at(i, lo), at(i + 1, lo), at(i, hi), at(i + 1, hi)
            p.quad([(xa, -k, a0), (xb, -k, b0), (xb, -k, b1), (xa, -k, a1)], ink, normal=(0, .55, .83))
            p.quad([(xb, k, b0), (xa, k, a0), (xa, k, a1), (xb, k, b1)], ink)
            seam = .018                                          # a dark line between two layers
            p.quad([(xa, -k - .004, a1 - seam), (xb, -k - .004, b1 - seam), (xb, -k - .004, b1), (xa, -k - .004, a1)], 'edge', normal=(0, .55, .83))
        x, z0, z1 = at(SEGMENTS, lo)[0], at(SEGMENTS, lo)[1], at(SEGMENTS, hi)[1]
        p.quad([(x, -k, z1), (x, -k, z0), (x, k, z0), (x, k, z1)], ink)
        if j + 1 < LAYERS:                                       # what one sees of a layer that ends further out
            p.quad([(L - .3, -k, z1), (x, -k, z1), (x, k, z1), (L - .3, k, z1)], 'edge', normal=(0, 1, 0))
    page = 'left' if front else 'right'
    for i in range(SEGMENTS):
        (xa, za), (xb, zb) = line[i], line[i + 1]
        ua, ub = (1 - us[i], 1 - us[i + 1]) if front else (us[i], us[i + 1])
        p.quad([(xa, -k, za), (xb, -k, zb), (xb, k, zb), (xa, k, za)], [place(page, ua, 1), place(page, ub, 1), place(page, ub, 0), place(page, ua, 0)], normal=(0, 1, 0))
    if not front:                                                # the ribbon hangs out below, near the middle
        z, points = C + T * .55, [(0, 0), (.5, .1), (1.1, .06), (1.7, -.14), (2.1, -.4)]
        for n, ((d0, w0), (d1, w1)) in enumerate(zip(points, points[1:])):
            ink = 'gold' if n == 3 else 'ribbon'
            quad = [(.7, -k - d1, z + w1), (1.25, -k - d1, z + w1), (1.25, -k - d0, z + w0), (.7, -k - d0, z + w0)]
            p.quad(quad, ink, normal=(0, 1, 0))
            p.quad([quad[1], quad[0], quad[3], quad[2]], 'bronze' if n == 3 else 'ribbon2')
    return p.mirrored() if front else p


def spine():
    p, h = Part(), H / 2
    at = lambda x, y: place('spine', -x / (2 * M), .5 - y / H)
    p.quad([(0, -h, 0), (-2 * M, -h, 0), (-2 * M, h, 0), (0, h, 0)], [at(0, -h), at(-2 * M, -h), at(-2 * M, h), at(0, h)])
    p.box((-2 * M, -h, 0), (0, h, C), 'deep', but=('z-',))
    p.box((-M - .07, -LH / 2, C), (-M + .07, LH / 2, C + T * .2), 'gutter')
    for i in range(5):                                           # rings of the binding, in the fold
        y = (i - 2) * 1.32
        for a, b, z0, z1 in ((-.46, -.3, .3, .62), (-.32, .32, .52, .7), (.3, .46, .3, .62)):
            p.box((-M + a, y - .08, C + T * z0), (-M + b, y + .08, C + T * z1), 'ring')
    return p


def poses(o):
    """How the front and the spine lie when the book is so far open. The same in the client script."""
    a = pi * smooth(o)
    phi = pi / 2 + a / 2
    about = lambda t, q=(0, 0): (lambda p: (q[0] + p[0] * cos(t) + p[2] * sin(t), p[1], q[1] - p[0] * sin(t) + p[2] * cos(t)))
    return about(pi - a, (2 * M * cos(phi), 2 * M * sin(phi))), about(pi - phi)


def whole(o):
    front, back = poses(o)
    p = Part()
    shift = lambda q: (q[0] + (M if o else -W / 2), q[1], q[2] - M)
    p.faces = half(o, False).moved(shift).faces + half(o, True).moved(lambda q: shift(front(q))).faces + spine().moved(lambda q: shift(back(q))).faces
    return p


def obj(p, name):
    lines, ids = [f'# {SAY}', f'mtllib {name}.mtl', 'o book'], {'v': {}, 'vt': {}, 'vn': {}}

    def number(kind, key):
        if key not in ids[kind]:
            ids[kind][key] = len(ids[kind]) + 1
            lines.append(f'{kind} {key}')
        return ids[kind][key]
    for shines in (False, True):
        some = [f for f in p.faces if f[2] == shines]
        if some:
            lines.append('usemtl ' + ('light' if shines else 'paper'))
        for corners, uv, _, normal in some:
            if normal is None:
                u, v = ([corners[i][k] - corners[0][k] for k in range(3)] for i in (1, 3))
                normal = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            long = sum(k * k for k in normal) ** .5
            if long < 1e-9:
                continue
            n = number('vn', ' '.join(f'{k / long:.2f}' for k in normal))
            lines.append('f ' + ' '.join(f"{number('v', ' '.join(f'{k / 16:.4f}' for k in c))}/{number('vt', f'{x / SIZE:.4f} {1 - y / SIZE:.4f}')}/{n}" for c, (x, y) in zip(corners, uv)))
    return '\n'.join(lines) + '\n'


LOOKS = 'notes', 'woken', 'codex'                 # as far awake as 0, .5, 1
NAMES = [f'{side}_{i}' for side in ('back', 'front') for i in range(ARCHES)] + ['spine']


def files_for():
    import io
    files = {}
    for look in LOOKS:
        data = io.BytesIO()
        sheet(look).save(data, 'PNG')
        files[f'textures/item/rites_book_{look}.png'] = data.getvalue()
        files[f'textures/item/stellar_rites_{look}.png'] = (BRIEF / f"book_icon_{'woken' if look == 'codex' else look}.png").read_bytes()
        files[f'models/item/rites_book/{look}.mtl'] = ''.join(f'newmtl {n}\nKa {k} {k} {k}\nKd 1 1 1\nmap_Kd egsf:item/rites_book_{look}\n' for n, k in (('paper', 0), ('light', 1)))
    parts = {**{f'{side}_{i}': half(i / (ARCHES - 1), side == 'front') for side in ('back', 'front') for i in range(ARCHES)}, 'spine': spine(), 'shut': whole(0), 'open': whole(1)}

    def one(name, look, **more):
        return {**more, 'loader': 'forge:obj', 'model': f'egsf:models/item/rites_book/{name}.obj', 'mtl_override': f'egsf:models/item/rites_book/{look}.mtl', 'flip_v': True, 'automatic_culling': False, 'emissive_ambient': True,
                'gui_light': 'front', 'render_type': 'minecraft:cutout', 'transform': {'translation': [.5, .5, .5]}, 'textures': {'particle': f'egsf:item/rites_book_{look}'}}
    for name, part in parts.items():
        files[f'models/item/rites_book/{name}.obj'] = obj(part, 'notes')
        for look in LOOKS:
            if name in NAMES:
                files[f'models/item/machine/book_{look}_{name}.json'] = one(name, look, credit=SAY)
    # from outside: the cover to who stands in front, the open pages to who holds it. The game turns y the other way for the left hand.
    held = lambda y: {f'thirdperson_{hand}hand': {'rotation': [0, y * k, 0], 'translation': [0, 4, 2.5], 'scale': [.72] * 3} for hand, k in (('right', 1), ('left', -1))}
    show = {'shut': held(90), 'open': held(-90)}
    overrides = []
    for look in LOOKS:
        for name in ('shut', 'open'):
            display = {**show[name], 'firstperson_righthand': {'rotation': [0, -10, 0], 'translation': [0, 3, 0], 'scale': [.7] * 3}, 'firstperson_lefthand': {'rotation': [0, 10, 0], 'translation': [0, 3, 0], 'scale': [.7] * 3},
                       'ground': {'rotation': [-80, 0, 0], 'translation': [0, 1, 0], 'scale': [.7] * 3}, 'fixed': {'rotation': [0, 180, 0], 'scale': [1.1] * 3}}
            files[f'models/item/stellar_rites/{look}_{name}.json'] = {'credit': SAY, 'loader': 'forge:separate_transforms', 'gui_light': 'front', 'base': {**one(name, look), 'display': display}, 'display': display,
                                                                      'perspectives': {'gui': {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'egsf:item/stellar_rites_{look}'}}}}
            overrides.append({'predicate': {**({'egsf:woken': LOOKS.index(look) / 2} if look != 'notes' else {}), 'egsf:open': 1 if name == 'open' else 0}, 'model': f'egsf:item/stellar_rites/{look}_{name}'})
    files['models/item/stellar_rites.json'] = {**files['models/item/stellar_rites/notes_shut.json'], 'overrides': overrides}
    files.update(screen())
    return files


# ---- the page one reads, as light over the book: Patchouli draws it from these pictures
def screen():
    """rena's sheet for the screen, its two pages made of light. The places of everything are Patchouli's."""
    import io
    from PIL import Image, ImageDraw
    old = Image.open(BRIEF / 'book_gui.png').convert('RGBA')
    pic = old.copy()
    pic.paste((0, 0, 0, 0), (0, 0, 272, 180))
    pen = ImageDraw.Draw(pic)
    cyan, gold = (92, 225, 230), (255, 214, 92)
    for x0, x1 in ((6, 135), (137, 266)):                        # the words are on 15 to 131 and 141 to 257
        for y in range(4, 176):                                  # darker below, a faint line now and then
            a = 204 + (y - 90) // 9 - (14 if y % 4 == 0 else 0)
            pen.line((x0, y, x1, y), fill=(14 + y // 14, 34 + y // 9, 66 + y // 6, a))
        for d, alpha in ((0, 235), (1, 90)):
            pen.rectangle((x0 + d, 4 + d, x1 - d, 175 - d), outline=(*cyan, alpha))
        for cx, sx in ((x0, 1), (x1, -1)):
            for cy, sy in ((4, 1), (175, -1)):
                pen.line((cx, cy, cx + sx * 11, cy), fill=(*gold, 255))
                pen.line((cx, cy, cx, cy + sy * 11), fill=(*gold, 255))
                pen.point((cx + sx * 5, cy + sy * 5), fill=(*gold, 255))
        for n in range(26):                                      # far stars, always the same
            pen.point((x0 + 6 + (n * 47) % 117, 9 + (n * 83) % 160), fill=(*cyan, 70 + n % 3 * 30))
    for y in range(180, 212):                                    # the plate with the name lets light through too
        for x in range(0, 140):
            r, g, b, a = pic.getpixel((x, y))
            if a and b > r:
                pic.putpixel((x, y), (r, g + 10, b + 20, 205))
    files = {}
    keep = lambda path, p: (lambda data: (p.save(data, 'PNG'), files.update({path: data.getvalue()})))(io.BytesIO())
    keep('textures/gui/rites/book.png', pic)
    grid = Image.new('RGBA', (128, 256))                         # recipes: the same places as Patchouli's own picture
    pen = ImageDraw.Draw(grid)

    def cell(x0, y0, x1, y1):
        pen.rectangle((x0, y0, x1, y1), fill=(92, 225, 230, 34), outline=(*cyan, 200))
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            pen.point((x, y), fill=(*gold, 255))

    def arrow(x, y):
        pen.rectangle((x, y + 3, x + 4, y + 5), fill=(*gold, 255))
        pen.polygon([(x + 4, y), (x + 8, y + 4), (x + 4, y + 8)], fill=(*gold, 255))
    for i in range(3):
        for j in range(3):
            cell(3 + 19 * i, 3 + 19 * j, 22 + 19 * i, 22 + 19 * j)
    cell(79, 22, 98, 41), arrow(65, 27)
    pen.arc((1, 65, 10, 74), 200, 20, fill=(*gold, 255)), pen.arc((1, 65, 10, 74), 20, 160, fill=(*cyan, 255))
    for y, two in ((73, False), (137, True)):
        cell(13, y, 32, y + 19), arrow(38, y + 6 + 12 * two), arrow(71, y + 6 + 12 * two), cell(85, y + 9 * two, 104, y + 19 + 9 * two)
        if two:
            cell(13, y + 19, 32, y + 38)
    keep('textures/gui/rites/recipes.png', grid)
    star = Image.new('RGBA', (128, 128))                         # on an empty page: a four-pointed star and its orbit
    pen = ImageDraw.Draw(star)
    pen.ellipse((34, 34, 94, 94), outline=(*cyan, 70)), pen.ellipse((22, 50, 106, 78), outline=(*gold, 70))
    pen.polygon([(64, 40), (68, 60), (88, 64), (68, 68), (64, 88), (60, 68), (40, 64), (60, 60)], fill=(*cyan, 90))
    keep('textures/gui/rites/empty.png', star)
    return files


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    sheet('woken').save(out / 'book_sheet.png')
    print({n: len(p.faces) for n, p in (('back', half(1, False)), ('front', half(1, True)), ('spine', spine()))})
    if '--ship' in sys.argv:
        files = files_for()
        for path, data in files.items():
            (HOME / path).parent.mkdir(parents=True, exist_ok=True)
            (HOME / path).write_bytes((json.dumps(data, indent=1) + '\n').encode() if isinstance(data, dict) else data.encode() if isinstance(data, str) else data)
        print(len(files), 'files,', sum((HOME / path).stat().st_size for path in files) // 1024, 'KB')


if __name__ == '__main__':
    main()
