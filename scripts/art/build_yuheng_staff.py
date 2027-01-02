"""玉衡, the Arcanist's staff of Chapter 7, and 璇璣, the three rings that float beside them.

Drawn by rena (.claude/art-briefs/star_codex: yuheng_views.webp, xuanji_views.webp; C 分軌, chosen by the Project
Maintainer 2027-01-02). The head is an empty ring to look through. Its two upper wings slide apart when 元素刃 grows out
of it. What shines is a part of its own in three colours, and the game shows the one of the last spell:
server_scripts/eg_yuheng.js. The star in the middle, the five small ones and the dark star are pictures, drawn by
client_scripts/eg_arcanist_staff_model.js and eg_star_codex.js.

    python3 scripts/art/build_yuheng_staff.py <folder> [--ship]

One unit is 1/40 block: rena's sixteenths times 2.5. y = 0 is the lower tip, the hand is at HAND.
"""
import json
import sys
from math import cos, radians, sin
from pathlib import Path

import numpy as np

from arcanist_staff import SIZE
from build_broken_staff import person, turn
from build_star_printer import CLEAN, GUILD, METAL
from obj_model import Mesh, model, obj_files, painted, render, write_obj

HAND, RING = 30, 90                     # RING: the middle of the head
SLIDE = 2.5                             # how far a wing goes
STARS = 7.07, (-90, -26, 206, 38, 142)  # the five places: how far out, and where, in the order they light up
WHITER = .72                            # the middle of a line of light
TONES = {'violet': (196, 120, 255), 'ice': (112, 218, 255), 'silver': (240, 246, 255)}      # 星殞, 凜冬, 月祈
LIT = *TONES, *(t + '_core' for t in TONES)
COLOURS = {**METAL, 'trim': (134, 158, 188), 'blue': (33, 68, 118), 'hole': (10, 16, 34), **TONES,
           **{t + '_core': tuple(round(c + (255 - c) * WHITER) for c in rgb) for t, rgb in TONES.items()}}
ALLOYS = {**GUILD, 'blue': 'blue'}
FINE = 4                                # the paint is worked out at this size


def facet(m, points, mat, middle):
    """A flat face that looks away from middle."""
    p = np.array(points, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n /= np.linalg.norm(n)
    m.quad(p if len(p) == 4 else [*p, p[2]], n if n @ (p.mean(0) - middle) > 0 else -n, mat)


def arc(m, a0, a1, section, mats, n, y=RING, ends=None):
    """section: corners (out, deep), swept from a0 to a1 in degrees, 0 to the right. mats: one for each side, None leaves it open."""
    at = lambda a, r, z: (r * cos(radians(a)), y + r * sin(radians(a)), z)
    steps, mid = np.linspace(a0, a1, n + 1), np.mean(section, 0)
    for a, b in zip(steps, steps[1:]):
        for (p, q), mat in zip(zip(section, section[1:] + section[:1]), mats):
            if mat:
                facet(m, [at(a, *p), at(b, *p), at(b, *q), at(a, *q)], mat, np.array(at((a + b) / 2, *mid)))
    for a, other in ((a0, a1), (a1, a0)) if ends else ():
        middle = np.array(at(a + (1 if other > a else -1), *mid))
        for i in range(1, len(section) - 1, 2):
            facet(m, [at(a, *section[k]) for k in (0, i, i + 1, min(i + 2, len(section) - 1))][:4 if i + 2 < len(section) else 3], ends, middle)


def plate(m, outline, z, high, mat):
    """A cut plate on both faces, a point in its middle. z: half as thick at each corner, high: in the middle."""
    c = np.mean(outline, 0)
    for side in (1, -1):
        for (p, zp), (q, zq) in zip(zip(outline, z), zip(outline[1:] + outline[:1], z[1:] + z[:1])):
            facet(m, [(*p, side * zp), (*q, side * zq), (*c, side * high)], mat, np.array([*c, -side * 9]))
    for (p, zp), (q, zq) in zip(zip(outline, z), zip(outline[1:] + outline[:1], z[1:] + z[:1])):
        facet(m, [(*p, -zp), (*q, -zq), (*q, zq), (*p, zp)], mat, np.array([*c, 0]))


def both(m, x, y, r, z, mat, n=8):
    """A stud on both faces."""
    for side in (1, -1):
        rim = [(x + r * cos(radians(a)), y + r * sin(radians(a))) for a in np.arange(n) * 360 / n + 180 / n]
        for p, q in zip(rim, rim[1:] + rim[:1]):
            facet(m, [(*p, 0), (*q, 0), (*q, side * z), (*p, side * z)], mat, np.array([x, y, side * z / 2]))
        for i in range(1, n - 1, 2):
            m.quad([(*rim[k], side * z) for k in (0, i, i + 1, min(i + 2, n - 1))], (0, 0, side), mat)


# ---- the head
BAND = [(10, -.7), (10, .7), (9.5, 1.25), (8.2, 1.25), (7.7, .7), (7.7, -.7), (8.2, -1.25), (9.5, -1.25)]


def wing(side):
    """side: 1 the right one. Dark metal: its light is for Chapter 10."""
    m = Mesh()
    a = lambda d: d if side > 0 else 180 - d
    arc(m, a(-26), a(87.5), BAND, ['gold', 'gold', 'navy', 'shell', 'shell', 'shell', 'navy', 'gold'], 16, ends='gold')
    for d in range(-8, 84, 7):                                                            # the scale
        for z in (1.3, -1.3):
            c, s = cos(radians(a(d))), sin(radians(a(d)))
            p = [(r * c - w * s, RING + r * s + w * c, z) for r, w in ((8.35, -.13), (8.95, -.13), (8.95, .13), (8.35, .13))]
            m.quad(p, (0, 0, np.sign(z)), 'trim')
    for outline in ([(1.5, 9.55), (4.9, 9.95), (6.9, 7.1), (5.5, 7.2), (3.3, 8.5)], [(7.9, 5.9), (10.9, 2.6), (9.95, -1.4), (9.1, .7), (8.3, 3.6)]):
        plate(m, [(side * x, RING + y) for x, y in outline], [.5 if np.hypot(x, y) > 9.8 else 1.3 for x, y in outline], 1.9, 'shell')
    both(m, side * 8.15, RING - 2.7, .95, 1.55, 'gold')
    both(m, side * 8.15, RING - 2.7, .6, 1.7, 'navy')
    both(m, side * 8.15, RING - 2.7, .3, 1.85, 'shell')
    return m


def head(m):
    low = [(10, -.7), (10, .7), (9.5, 1.25), (8.2, 1.25), (7.7, .7), (7.7, -.7), (8.2, -1.25), (9.5, -1.25)]
    arc(m, -146, -34, low, ['shell', 'shell', 'blue', 'shell', 'shell', 'shell', 'blue', 'shell'], 16, ends='gold')
    for side in (1, -1):
        m.box((side * 6.2, RING - 4.5, -.4), (side * 9, RING - 3.9, .4), 'steel')         # what the wing slides on
    thin = [(7.18, -.14), (7.18, .14), (6.94, .14), (6.94, -.14)]
    arc(m, -218, 38, thin, ['trim'] * 4, 36, ends='trim')
    for d in STARS[1]:
        x, y = STARS[0] * cos(radians(d)), RING + STARS[0] * sin(radians(d))
        both(m, x, y, .72, .4, 'gold')
        both(m, x, y, .5, .5, 'hole')
    for side in (1, -1):                                                                   # the crest that holds it
        for z in (1, -1):
            facet(m, [(side * 3.5, RING - 9.5, z * 1.0), (0, RING - 9.9, z * 1.9), (0, RING - 13.8, z * 1.5)], 'navy', np.array([0, RING - 11, 0]))
        m.solid([(side * 3.1, RING - 9.3, -1.1), (side * 4.3, RING - 9.0, -1.1), (0, RING - 14.9, -1.1), (0, RING - 13.3, -1.1),
                 (side * 3.1, RING - 9.3, 1.3), (side * 4.3, RING - 9.0, 1.3), (0, RING - 14.9, 1.9), (0, RING - 13.3, 1.9)], 'gold')


# ---- the shaft
def bands(m, y, r=2.15):
    turn(m, [(0, y), (r, y), (r + .25, y + .3), (r, y + .6), (r - .35, y + .62), (r - .35, y + .8), (r, y + .82), (r + .25, y + 1.1), (r, y + 1.4), (0, y + 1.4)], 'gold')


def blades(m, rows, mat='shell', edge=.5):
    """Four upright blades round the shaft: rows of (height, how far in, how far out)."""
    for Q in (45, 135, 225, 315):
        c, s = cos(radians(Q)), sin(radians(Q))
        put = lambda x, y, z: (x * c - z * s, y, x * s + z * c)
        for (y0, i0, o0), (y1, i1, o1) in zip(rows, rows[1:]):
            m.solid([put(i0, y0, -edge * 1.5), put(o0, y0, 0), put(o0, y0, .02), put(i0, y0, edge * 1.5), put(i1, y1, -edge * 1.5), put(o1, y1, 0), put(o1, y1, .02), put(i1, y1, edge * 1.5)], mat)


def staff():
    m = Mesh()
    turn(m, [(0, 0), (.9, 2.4), (1.75, 4.7), (0, 4.7)], ['gold', 'shell'] * 4)
    bands(m, 4.7)
    turn(m, [(0, 6), (1.45, 6), (1.75, 11), (1.45, 13.4), (0, 13.4)], 'navy')
    blades(m, [(6, 1.3, 2.2), (9.6, 1.5, 3.3), (13.4, 1.3, 2)])
    bands(m, 13.4)
    turn(m, [(0, 14.7), (1.7, 14.7), (1.55, 32.4), (0, 32.4)], ['navy', 'blue'] * 4)
    bands(m, 32.3)
    blades(m, [(33.6, 1.4, 2.5), (35.4, 1.4, 3.2), (38.4, 1.3, 1.7)], 'gold', .42)
    turn(m, [(0, 33.6), (1.45, 33.6), (1.45, 54), (0, 54)], ['navy', 'blue'] * 4)
    for k in range(12):                                                                    # the long arm is ruled
        for z in (1, -1):
            y, w = 38.8 + k * 1.15, .75 if k % 4 == 0 else .45
            m.quad([(-.62, y, z * 1.5), (-.62 + w, y, z * 1.5), (-.62 + w, y + .26, z * 1.5), (-.62, y + .26, z * 1.5)], (0, 0, z), 'gold')
    blades(m, [(50.6, 1.3, 1.6), (54.4, 1.4, 2.5), (59, 1.7, 3)])
    bands(m, 54.2)
    turn(m, [(0, 55.6), (1.3, 55.6), (1.3, 60.5), (0, 60.5)], 'navy')
    bands(m, 60.4, 1.9)
    turn(m, [(0, 61.8), (1.35, 61.8), (1.5, 77), (0, 77)], 'navy')
    for side in (1, -1):                                                                   # two long blades carry the head
        rows = [(61.8, .8, 1.9, .9), (70, .85, 2.1, 1.1), (77, 1.2, 3.2, 1.15), (81.8, 3.5, 4.1, .35)]
        for (y0, i0, o0, z0), (y1, i1, o1, z1) in zip(rows, rows[1:]):
            m.solid([(side * i0, y0, -z0 * 1.3), (side * o0, y0, -z0 * .45), (side * o0, y0, z0 * .45), (side * i0, y0, z0 * 1.3),
                     (side * i1, y1, -z1 * 1.3), (side * o1, y1, -z1 * .45), (side * o1, y1, z1 * .45), (side * i1, y1, z1 * 1.3)], 'shell')
    head(m)
    return m


def glow(tone):
    m, core = Mesh(), tone + '_core'
    for z in (1, -1):
        arc(m, -142, -38, [(9.15, z * 1.1), (9.15, z * 1.42), (8.5, z * 1.42), (8.5, z * 1.1)], [tone] * 3 + [None], 16, ends=tone)
        arc(m, -140, -40, [(8.96, z * 1.3), (8.96, z * 1.54), (8.7, z * 1.54), (8.7, z * 1.3)], [core] * 3 + [None], 16, ends=core)
        for x, w, y0, y1, out in ((0, .3, 62.6, 75.4, 1.72), (.45, .17, 39, 50.2, 1.6)):
            m.box((x - w, y0, z * (out - .3)), (x + w, y1, z * out), tone)
            m.box((x - w * .4, y0 + .3, z * (out - .1)), (x + w * .4, y1 - .3, z * (out + .12)), core)
        for p in ([(0, 1.5), (.3, 0), (-.3, 0)], [(0, -1.5), (.3, 0), (-.3, 0)], [(.95, 0), (0, .3), (0, -.3)], [(-.95, 0), (0, .3), (0, -.3)]):
            q = [(x, 9.9 + y, z * 1.95) for x, y in p]
            m.quad([*q, q[2]], (0, 0, z), core)
    return m


# ---- 璇璣
def orbit(r, mat, n):
    """Round its own middle. A bevelled hoop with a small star place on two sides."""
    m, w = Mesh(), .8
    section = [(r, -.22), (r, .22), (r - .2, .42), (r - w + .2, .42), (r - w, .22), (r - w, -.22), (r - w + .2, -.42), (r - .2, -.42)]
    arc(m, 0, 360, section, [mat] * 8, n, 0)
    for y in (1, -1):
        both(m, 0, y * (r - w / 2), .78, .62, 'gold' if mat != 'gold' else 'shell')
        both(m, 0, y * (r - w / 2), .5, .7, 'hole')
        both(m, 0, y * (r - w / 2), .26, .8, 'silver')
    return m


PARTS = {'staff': staff, 'wing_r': lambda: wing(1), 'wing_l': lambda: wing(-1), **{f'glow_{t}': (lambda t=t: glow(t)) for t in TONES},
         'outer': lambda: orbit(10, 'gold', 40), 'middle': lambda: orbit(8.1, 'shell', 36), 'inner': lambda: orbit(6.25, 'trim', 32)}
LOOSE = 'outer', 'middle', 'inner'


SHINES = 'shell', 'navy', 'blue'        # the metal a light runs over; gold, stars and lines of light stay as they are
LEAST = .12                             # smaller faces are left out, in square units: nobody sees the light on them


def flow(shown):
    """The metal once more, for client_scripts/eg_yuheng_shine.js: part -> x, y, z, along, across of every corner, in
    thousandths of a block. along: how far the light has come from the lower tip, up the shaft and then round the ring on
    both sides. The places are seen from the hand, as in the model."""
    out = {}
    for n in ('staff', 'wing_r', 'wing_l'):
        row = []
        for points, normal, mat, *_ in shown[n]:
            p = np.asarray(points, float)
            size = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 + np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[0])) / 2
            if mat not in SHINES or size < LEAST:
                continue
            x, y, z = p.T
            if n != 'staff' or np.hypot(x, y - RING).max() < 10.6:
                far = np.hypot(x, y - RING)
                along = RING - 9 + 9 * np.abs(np.arctan2(x, RING - y))               # from the foot of the ring
                across = far + z
            else:
                turn = np.arctan2(z, x)
                turn = turn[0] + (turn - turn[0] + np.pi) % (2 * np.pi) - np.pi        # no face goes the long way round
                along, across = y, turn * 2
            for k in range(4):
                row += [round(float(v) * SIZE * 1000) for v in (x[k], y[k] - HAND, z[k], along[k], across[k])]
        out[n] = row
    return out


def star(image, at, size, colour):
    """What the game draws as a picture: here only to show where."""
    h, w = image.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = np.abs(x - at[0]) / size, np.abs(y - at[1]) / size
    k = np.clip(1.15 - (dx ** .55 + dy ** .55), 0, 1) ** .7 + .35 * np.exp(-(dx ** 2 + dy ** 2) * 9)
    return image + (np.array(colour, float) - image) * np.clip(k, 0, 1)[..., None]


def main(out):
    from PIL import Image
    out.mkdir(parents=True, exist_ok=True)
    parts = {n: make() for n, make in PARTS.items()}
    print({n: len(m.faces) for n, m in parts.items()})
    groups = [('staff',), ('wing_r',), ('wing_l',), *((f'glow_{t}',) for t in TONES), *((n,) for n in LOOSE)]
    picture, shown = painted(parts, groups, COLOURS, LIT, 5 / FINE, scale=FINE, spill=((40, 52, 84), (60, 42, 12)), width=512, dull=('hole',), **{**CLEAN, 'alloys': ALLOYS})
    print('picture', picture.shape)
    shown = {n: [(p / FINE, *rest) for p, *rest in faces] for n, faces in shown.items()}
    small = {n: [((p - (0 if n in LOOSE else np.array([0, HAND, 0]))) * SIZE, *rest) for p, *rest in faces] for n, faces in shown.items()}
    write_obj(out, 'yuheng', picture, small, still=tuple(n for n in small if n not in LOOSE), by='build_yuheng_staff.py', lift=.4, crease=24)

    seen, body = person(picture)
    body = [(p * .03 / SIZE + (0, HAND, 0), *rest) for p, *rest in body]
    move = lambda faces, o, Q=np.eye(3): [(p @ Q.T + o, Q @ n, *rest) for p, n, *rest in faces]

    def shot(tone, yaw, pitch, scale, size, centre, open_=0, stars=0, held=False, staff_=True, rings=None, night=False):
        faces = []
        if staff_:
            faces += shown['staff'] + shown[f'glow_{tone}'] + move(shown['wing_r'], (SLIDE * open_, 0, 0)) + move(shown['wing_l'], (-SLIDE * open_, 0, 0))
        if rings:
            at, turns = rings
            for n, Q in zip(LOOSE, turns):
                faces += move(shown[n], np.array(at, float), Q)
        image = np.asarray(render(seen, faces + (body if held else []), yaw, pitch, scale, size, np.array(centre, float), night, LIT, .4)).astype(float)
        image[(image == image[0, 0]).all(2)] = (16, 24, 44)
        from obj_model import rx, ry
        view = rx(pitch) @ ry(yaw)
        spot = lambda p: (lambda q: (size[0] / 2 + q[0] * scale, size[1] / 2 - q[1] * scale))(view @ (np.array(p, float) - centre))
        if staff_:
            image = star(image, spot((0, RING, 0)), 3.2 * scale, TONES[tone])
            for d in STARS[1][:stars]:
                image = star(image, spot((STARS[0] * cos(radians(d)), RING + STARS[0] * sin(radians(d)), .6)), 1.3 * scale, TONES[tone])
        if rings:
            image = star(image, spot(rings[0]), 4 * scale, TONES[tone])
        return Image.fromarray(image.clip(0, 255).astype('uint8'))

    from obj_model import rx, ry, rz
    idle = (ry(20) @ rx(72), ry(-35) @ rx(20) @ rz(30), ry(60) @ rx(-25))
    lined = (ry(28) @ rx(12),) * 3
    sheet = Image.new('RGB', (1800, 1240))
    for (x, y), args, more in (
            ((0, 0), ('silver', 0, 0, 11.6, (420, 1240), (0, 50, 0)), {}),
            ((420, 0), ('silver', -35, 8, 11.6, (300, 1240), (0, 50, 0)), {}),
            ((720, 0), ('violet', 0, 0, 20, (540, 620), (0, 88, 0)), {'stars': 2}),
            ((1260, 0), ('ice', -32, 10, 20, (540, 620), (0, 88, 0)), {'open_': 1, 'stars': 5}),
            ((720, 620), ('silver', 0, 0, 17, (360, 620), (0, 0, 0)), {'staff_': False, 'rings': ((0, 0, 0), idle)}),
            ((1080, 620), ('silver', 0, 0, 17, (360, 620), (0, 0, 0)), {'staff_': False, 'rings': ((0, 0, 0), lined)}),
            ((1440, 620), ('violet', 155, 6, 5.1, (360, 620), (8, 46, 0)), {'held': True, 'rings': ((40, 62, 12), idle)})):
        sheet.paste(shot(*args, **more), (x, y))
    sheet.save(out / 'preview.png')
    shot('violet', -18, 6, 46, (1400, 1200), (0, 84, 0), stars=3).save(out / 'close.png')
    if '--ship' in sys.argv:
        ship(out, tuple(small), flow(shown))


def ship(out, names, shine):
    """One model for every part, in the order of parts in startup_scripts/eg_arcanist_staffs.js."""
    home, drawn = Path(__file__).parents[2] / 'kubejs/assets/egsf', Path(__file__).parents[2] / '.claude/art-briefs/star_codex'
    here = lambda text: text.replace('egsf_probe:models/item/', 'egsf:models/item/yuheng_staff/').replace('egsf_probe:item/', 'egsf:item/yuheng_staff/')
    files = {f'models/item/yuheng_staff/{n}.json': here(json.dumps({k: v for k, v in model('yuheng', show=(n,), every=names).items() if k != 'display'}, indent=1)) for n in names}
    for path, data in obj_files(out, 'yuheng').items():
        files[path.replace('assets/egsf_probe/', '').replace('/item/', '/item/yuheng_staff/')] = here(data) if isinstance(data, str) else data
    hand = [f'{view}person_{side}hand' for view in ('first', 'third') for side in ('right', 'left')]
    for tone in TONES:                                                     # the icon follows the light: global.EG_ARCANIST_STAFF_ITEM, with another picture
        icon = f'egsf:item/yuheng_staff/icon_{tone}'
        files[f'textures/item/yuheng_staff/icon_{tone}.png'] = (drawn / f'yuheng_icon_{tone}.png').read_bytes()
        files[f'models/item/yuheng_staff/icon_{tone}.json'] = json.dumps({
            'loader': 'forge:separate_transforms', 'gui_light': 'front', 'textures': {'particle': icon},
            'base': {'loader': 'forge:item_layers', 'gui_light': 'front', 'textures': {'layer0': icon, 'particle': icon}},
            'perspectives': {k: {'textures': {'particle': icon}, 'elements': []} for k in hand},
            'display': {'ground': {'translation': [0, 2, 0], 'scale': [.7] * 3}, 'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}}, indent=1)
    files['textures/item/yuheng_staff/icon.png'] = files['textures/item/yuheng_staff/icon_violet.png']
    import io
    from PIL import Image
    blue, white = np.asarray(Image.open(home / 'textures/effect/starmark/star_blue.png').convert('RGBA')).copy(), io.BytesIO()
    blue[..., :3] = blue[..., :3].max(2)[..., None]                        # her star without its colour: the game gives it one
    Image.fromarray(blue, 'RGBA').save(white, 'PNG')
    files['textures/effect/starmark/star_white.png'] = white.getvalue()
    for name in ('core', 'hole', 'burst'):
        files[f'textures/effect/codex/{name}.png'] = (drawn / f'{name}.png').read_bytes()
    files['textures/effect/codex/dark_star.png'] = (drawn / 'xuanji_dark_star.png').read_bytes()
    files['shine/yuheng.json'] = json.dumps(shine, separators=(',', ':'))
    print('shine:', {n: len(row) // 20 for n, row in shine.items()})
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(data.encode() if isinstance(data, str) else data)
    print(len(files), 'files;', ' '.join(names))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
