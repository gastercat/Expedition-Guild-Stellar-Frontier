"""The star printer and the starlight panel, after rena's printer C and panel B
(.claude/art-briefs/star_printer, picked by the Project Maintainer 2026-12-30).

    python3 scripts/art/build_star_printer.py <folder> [--ship]

--ship also writes the models into kubejs/assets/egsf.

Units are sixteenths of a block; x and z are 0 in the middle of the block, y is 0 on
the ground, the front looks to -z. Parts that move are apart: of the printer the screen
(turned to who placed it), the claws and the crystal; of the panel its two wings, which
fold up when another panel stands beside it.
"""
import json
import re
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from obj_model import Mesh, painted, render, rx, ry, rz, write_obj  # noqa: E402

SCALE = 1 / 16
METAL = {'shell': (236, 239, 244), 'navy': (24, 50, 104), 'gold': (228, 168, 66), 'dark': (40, 43, 58), 'steel': (112, 122, 146), 'glass': (12, 46, 60)}
CYAN = {'glow': (150, 244, 250), 'line': (92, 225, 230), 'ice1': (226, 252, 253), 'ice2': (146, 226, 232), 'ice3': (84, 188, 200), 'ice4': (44, 140, 158)}
LIT = tuple(CYAN)
CLEAR = 120                     # of 255: how solid the crystal's shell is
TILT = 28                       # of the panel's wings
HUB = np.array([0, 15.5, 0])    # where the wings meet


def polished(points, normals):
    """What clean metal mirrors, as mesh_paint.mirror without its small panels: light from above, and
    broad leaning bands of glare, each with a dark edge, across the whole thing. No grain, no worn edges."""
    up = normals @ np.array([.12, .92, -.3])
    across = points @ np.array([.62, .7, .36])                                   # the bands lean, and run on from part to part
    band = lambda middle, wide: np.exp(-(((across - middle + .45) % .9 - .45) / wide) ** 2)
    bright = .95 + .14 * up + .2 * band(.2, .13) - .15 * band(.42, .09)            # a bright sweep with a dark edge behind it
    return bright, .5 * band(.2, .055) + .2 * band(.31, .02) + .12 * np.clip(up, 0, 1) ** 3


CLEAN = dict(gloss=1, bake=.3, spark=0, shine=polished)     # ART_STYLE.md §5, after the landing: polished metal, hardly any painted shade


# ---- shapes
def disc(m, r, y0, y1, mat, n=12, o=(0, 0, 0)):
    m.lathe([(0, y0), (r - .25, y0), (r, y0 + .25), (r, y1 - .25), (r - .25, y1), (0, y1)], mat, n, o, rx(-90))


def hoop(m, r0, r1, y0, y1, mat, n=12):
    m.lathe([(r1, y0), (r1, y1), (r0, y1), (r0, y0)], mat, n, (0, 0, 0), rx(-90))


def bar(m, a, b, wide, thick, mat, side):
    """A square bar from a to b; side is where its width lies."""
    a, b, s = np.array(a, float), np.array(b, float), np.array(side, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = s - d * (s @ d)
    s /= np.linalg.norm(s)
    u = np.cross(d, s)
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    m.solid([p + s * i * wide / 2 + u * j * thick / 2 for p in (a, b) for i, j in ring], mat)


def frustum(m, r0, y0, r1, y1, mat):
    m.solid([(x * r, y, z * r) for r, y in ((r0, y0), (r1, y1)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat)


def gem(m, profile, o=(0, 0, 0), Q=np.eye(3), n=6):
    """Large facets; each ring of them has shades of its own, light on top."""
    shades = [['ice3', 'ice4'], ['ice1', 'ice2'], ['ice2', 'ice1']]
    for k, pair in enumerate(zip(profile, profile[1:])):
        m.lathe(list(pair), [shades[k][i % 2] for i in range(n)], n, o, Q @ rx(-90))


def foot(m, half, high):
    """Dark sole, navy band with a gold line, a white shoe on each corner."""
    m.box((-half, 0, -half), (half, 1, half), 'dark')
    m.box((-half + .6, 1, -half + .6), (half - .6, high, half - .6), 'navy')
    m.box((-half + .4, 1.4, -half + .4), (half - .4, 2.1, half - .4), 'gold')
    for x in (-1, 1):
        for z in (-1, 1):
            m.box((x * (half - 3.2), .5, z * (half - 3.2)), (x * (half + .05), high + .5, z * (half + .05)), 'shell')


# ---- the printer
def printer():
    body, screen, claws, crystal, heart = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
    foot(body, 7.8, 4)
    frustum(body, 7, 3.9, 7.3, 6.8, 'shell')
    frustum(body, 7.3, 6.8, 5.7, 10.3, 'shell')
    for k in range(4):                                                           # a navy field on each side, the screen stands before one
        Q = ry(90 * k)
        body.solid([Q @ np.array(p) for p in ((-3.6, 4.6, -7.05), (3.6, 4.6, -7.05), (3.6, 4.6, -7.3), (-3.6, 4.6, -7.3),
                                              (-3.2, 6.6, -7.2), (3.2, 6.6, -7.2), (3.2, 6.6, -7.55), (-3.2, 6.6, -7.55))], 'navy')
        body.box((-2.2, 5.3, -7.75), (2.2, 5.8, -7.3), 'gold', Q)
    disc(body, 6.3, 10.2, 11.2, 'navy', 8)
    disc(body, 5.1, 11.2, 12.1, 'dark')
    disc(body, 6, 12.1, 13.4, 'gold')
    disc(body, 5.2, 13.4, 14, 'steel')
    hoop(body, 4, 4.7, 13.9, 14.25, 'glow')
    # the slanting screen with the blueprint on it
    lean, o = rx(16), np.array([0, 7, -8.1])
    put = lambda a, b, mat: screen.box(a, b, mat, lean, o)
    put((-5.7, -3.4, 0), (5.7, 3.4, 1.7), 'navy')
    put((-4.9, -2.6, -.35), (4.9, 2.6, .1), 'gold')
    put((-4.4, -2.1, -.5), (4.4, 2.1, -.3), 'glass')
    for a, b in (((-3.8, 1.35), (3.8, 1.6)), ((-3.8, -1.6), (3.8, -1.35)), ((-3.8, -1.35), (-3.55, 1.35)), ((3.55, -1.35), (3.8, 1.35)),      # a rim, and a plan: two rooms and a door
                 ((-2.7, .65), (2.7, .9)), ((-2.7, -.9), (.5, -.65)), ((1.6, -.9), (2.7, -.65)), ((-2.7, -.65), (-2.45, .65)), ((2.45, -.65), (2.7, .65)),
                 ((-.6, -.05), (-.35, .65))):
        put((*a, -.62), (*b, -.45), 'line')
    # three claws on a turntable, tied by a ring
    for k in range(3):
        Q = ry(120 * k)
        side = Q @ np.array([1, 0, 0])
        at = lambda r, y: Q @ np.array([0, y, -r])
        bar(claws, at(4.5, 13.3), at(6.5, 19.4), 1.7, 1.2, 'gold', side)
        bar(claws, at(6.5, 19.1), at(6.5, 21.4), 2.1, 1.9, 'navy', side)
        bar(claws, at(6.5, 21.3), at(5.5, 25), 1.6, 1.1, 'gold', side)
    for k in range(12):
        a, b = (np.array([6.3 * sin(t), 20.2, -6.3 * cos(t)]) for t in (pi * k / 6, pi * (k + 1) / 6))
        bar(claws, a, b, .7, .7, 'steel', (0, 1, 0))
    gem(crystal, [(0, 15.6), (3.6, 21.6), (3.2, 24.6), (0, 31)])
    gem(heart, [(0, 18.6), (1.5, 21.8), (1.3, 24.2), (0, 27.4)])                    # the light in it, seen through the shell
    return {'body': body, 'screen': screen, 'claws': claws, 'crystal': crystal, 'heart': heart}


# ---- the panel
WING = np.array([(1.3, 2.4), (16, 9), (19.3, -5.6), (11.7, -9.8), (1.9, -6.7)])      # out, up the slope


def inset(points, d):
    """The outline drawn in by d."""
    out, n = [], len(points)
    way = np.sign(sum(np.cross(points[i], points[(i + 1) % n]) for i in range(n)))
    line = []
    for i in range(n):
        a, b = points[i], points[(i + 1) % n]
        e = (b - a) / np.linalg.norm(b - a)
        line.append((a + np.array([-e[1], e[0]]) * d * way, e))
    for i in range(n):
        (p, u), (q, v) = line[i - 1], line[i]
        out.append(p + u * np.cross(q - p, v) / np.cross(u, v))
    return np.array(out)


def board(m, side, points, mat, low, high=None, hole=None, h1=None):
    """In the wing's own plane: a plate from low to high, or the band between two outlines."""
    at = lambda p, h: np.array([side * p[0], h, p[1]])
    n, centre = len(points), points.mean(0)
    if hole is not None:
        for i in range(n):
            j = (i + 1) % n
            q = [at(points[i], low), at(points[j], low), at(hole[j], h1), at(hole[i], h1)]
            f = np.cross(q[1] - q[0], q[2] - q[0])
            f /= np.linalg.norm(f)
            m.quad(q, f if f[1] > 0 else -f, mat)
        return
    for h, up in ((high, 1), (low, -1)):
        m.quad([at(points[k], h) for k in (0, 1, 2, 3)], (0, up, 0), mat)
        m.quad([at(points[k], h) for k in (0, 3, 4, 4)], (0, up, 0), mat)
    for i in range(n):
        a, b = points[i], points[(i + 1) % n]
        e = b - a
        f = np.array([side * e[1], 0, -e[0]]) / np.linalg.norm(e)
        out = np.array([side * ((a + b) / 2 - centre)[0], 0, ((a + b) / 2 - centre)[1]])
        m.quad([at(a, low), at(b, low), at(b, high), at(a, high)], f if f @ out > 0 else -f, mat)


def star(m, side, u, v, long, wide, h):
    for k in range(4):
        t = pi / 2 * k
        tip, l, r = [np.array([u, v]) + q for q in (np.array([sin(t), cos(t)]) * long * (1 if k % 2 == 0 else .7), np.array([sin(t - pi / 4), cos(t - pi / 4)]) * wide, np.array([sin(t + pi / 4), cos(t + pi / 4)]) * wide)]
        p = [np.array([side * q[0], h, q[1]]) for q in (np.array([u, v]), l, tip, r)]
        m.quad(p, (0, 1, 0), 'star')


def wing(side):
    """Drawn flat round the hinge; place() leans it to the sun."""
    m = Mesh()
    rim, glass = inset(WING, .9), inset(WING, 1.6)
    board(m, side, WING, 'shell', -.7, .3)
    board(m, side, WING, 'shell', .3, None, rim, .75)
    board(m, side, rim, 'gold', .75, None, glass, .5)
    board(m, side, glass, 'pane', .3, .5)
    dot = lambda u, v, r: m.quad([(side * (u + a * r), .56, v + b * r) for a, b in ((-1, 0), (0, 1), (1, 0), (0, -1))], (0, 1, 0), 'star')
    star(m, side, 13.6, 3.7, 1.9, .5, .58)
    star(m, side, 7.2, -2.6, 1.5, .42, .58)
    for u, v, r in ((9.8, 3, .36), (15.8, -1.2, .4), (12, -4.6, .36), (5, 1.3, .3), (16.2, 2, .28), (10.4, -.6, .3)):
        dot(u, v, r)
    arc = [(2.9 + 13.6 * t, -3.1 + 1.2 * t + 5.6 * t ** 2.4) for t in np.linspace(0, 1, 9)]       # an orbit from wing to wing
    for a, b in zip(arc, arc[1:]):
        a, b = np.array(a), np.array(b)
        s = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a) * .13
        m.quad([(side * p[0], .55, p[1]) for p in (a - s, b - s, b + s, a + s)], (0, 1, 0), 'orbit')
    bar(m, (side * 1.2, .9, -.6), (side * 10.9, .9, -8), 1, .7, 'gold', (0, 0, 1))                # the strut that gathers to the core
    return m


def panel():
    base, core = Mesh(), Mesh()
    foot(base, 7, 3)
    frustum(base, 5.4, 3, 2.6, 8.4, 'shell')
    frustum(base, 2.6, 8.4, 2, 13.4, 'shell')
    base.box((-1.9, 4, -5.7), (1.9, 6.4, -3.9), 'navy')
    Q = rx(-TILT)
    base.box((-1.6, -2.4, -3), (1.6, -.6, 3), 'dark', Q, HUB)
    base.lathe([(0, -1.2), (2.7, -1.2), (3.1, -.6), (3.1, 1.2), (2.5, 1.9), (0, 1.9)], 'gold', 8, HUB, Q @ rx(-90))
    base.lathe([(2, 1.95), (0, 1.95)], 'dark', 8, HUB, Q @ rx(-90))
    core.box((-1.3, 4.9, -5.95), (1.3, 5.4, -5.6), 'lamp')                       # goes with the crystal: gold by day, cyan by night
    gem(core, [(1.5, 1.8), (2.1, 3), (1.4, 4.6), (0, 5.3)], HUB, Q)
    return {'base': base, 'core': core, 'wing_right': wing(1), 'wing_left': wing(-1)}


def place(shown, fold=0):
    """Both wings where the game puts them; fold: degrees up."""
    out = {}
    for n, faces in shown.items():
        if not n.startswith('wing'):
            out[n] = faces
            continue
        Q = rx(-TILT) @ rz(fold if n.endswith('right') else -fold)
        out[n] = [(q @ Q.T + HUB * SCALE, Q @ np.array(f), *rest) for q, f, *rest in faces]
    return out


DAY = {'pane': (22, 78, 160), 'star': (150, 186, 226), 'orbit': (92, 140, 200), 'lamp': (255, 209, 102), 'ice1': (255, 246, 214), 'ice2': (255, 220, 140), 'ice3': (240, 176, 74), 'ice4': (214, 136, 40)}
NIGHT_LOOK = {'pane': (18, 32, 88), 'star': (206, 250, 255), 'orbit': (92, 225, 230), 'lamp': (150, 244, 250)}


PARTS = {'screen': ('star_printer', 'screen'), 'claws': ('star_printer', 'claws'), 'crystal': ('star_printer_glass', 'crystal'), 'heart': ('star_printer', 'heart'),
         **{f'{part}_{time}': (f'starlight_panel_{time}', part) for time in ('day', 'night') for part in ('core', 'wing_right', 'wing_left')}}


def ship(out, every):
    from PIL import Image
    """The still part of each is the block; what moves are models of egsf:machine_part, whose order is
    MP_MODELS in kubejs/startup_scripts/eg_star_printer.js; the item in the hand is all of it."""
    home = Path(__file__).parents[2] / 'kubejs/assets/egsf'
    files = {}
    for file in every:
        if file == 'star_printer_glass':
            continue
        files[f'models/item/machine/{file}.obj'] = (out / f'{file}.obj').read_text()
        files[f'models/item/machine/{file}.mtl'] = re.sub(r'map_Kd (\w+)\.png', r'map_Kd egsf:item/machine/\1', (out / f'{file}.mtl').read_text()).replace('_item', '_day')
        if file != 'starlight_panel_item':                                       # that one shares the picture of the day
            files[f'textures/item/machine/{file}.png'] = (out / f'{file}.png').read_bytes()

    def one(file, show, middle, **more):
        picture = file.replace('_item', '_day')
        return json.dumps({'credit': 'Expedition Guild, scripts/art/build_star_printer.py', **more, 'loader': 'forge:obj', 'model': f'egsf:models/item/machine/{file}.obj', 'flip_v': True,
                           'automatic_culling': False, 'render_type': 'minecraft:solid', 'transform': {'translation': middle}, 'textures': {'particle': f'egsf:item/machine/{picture}'},
                           'visibility': {n: n in show for n in every[file]}}, indent=1)
    for name, (file, part) in PARTS.items():
        files[f'models/item/machine/{name}.json'] = one(file, (part,), [.5, .5, .5])
    stand = {'parent': 'minecraft:block/block'}
    glass = one('star_printer', ('crystal',), [.5, .5, .5]).replace('minecraft:solid', 'minecraft:translucent').replace('machine/star_printer"', 'machine/star_printer_glass"')
    files['models/item/machine/crystal.json'] = glass.replace('egsf:models/item/machine/star_printer.obj', 'egsf:models/item/machine/star_printer_glass.obj')
    files['models/item/machine/star_printer_glass.obj'] = files['models/item/machine/star_printer.obj'].replace('star_printer.mtl', 'star_printer_glass.mtl')
    files['models/item/machine/star_printer_glass.mtl'] = files['models/item/machine/star_printer.mtl'].replace('machine/star_printer', 'machine/star_printer_glass')
    clear = Image.open(out / 'star_printer.png').convert('RGBA')
    clear.putalpha(CLEAR)
    clear.save(out / 'star_printer_glass.png')
    files['textures/item/machine/star_printer_glass.png'] = (out / 'star_printer_glass.png').read_bytes()
    files['models/block/star_printer.json'] = one('star_printer', ('body',), [.5, 0, .5], **stand)
    files['models/block/starlight_panel.json'] = one('starlight_panel_day', ('base',), [.5, 0, .5], **stand)
    for name, file, size, down in (('star_printer', 'star_printer', .4, -3.2), ('starlight_panel', 'starlight_panel_item', .36, -.6)):
        hand = {'rotation': [10, 160, 0], 'translation': [0, 1, 0], 'scale': [.32] * 3}
        files[f'models/item/{name}.json'] = one(file, every[file], [.5, 0, .5], **stand, display={
            'gui': {'rotation': [24, 205, 0], 'translation': [0, down, 0], 'scale': [size] * 3}, 'ground': {'translation': [0, 2, 0], 'scale': [.25] * 3}, 'fixed': {'translation': [0, -3, 0], 'scale': [.4] * 3},
            'firstperson_righthand': hand, 'firstperson_lefthand': hand, 'thirdperson_righthand': {**hand, 'rotation': [75, 200, 0]}, 'thirdperson_lefthand': {**hand, 'rotation': [75, 200, 0]}})
    whole = json.loads(files['models/item/star_printer.json'])
    solid = json.loads(one('star_printer', ('body', 'screen', 'claws', 'heart'), [.5, 0, .5]))
    clear = {**json.loads(files['models/item/machine/crystal.json']), 'transform': {'translation': [.5, 0, .5]}}
    files['models/item/star_printer.json'] = json.dumps({'credit': whole['credit'], 'parent': 'minecraft:block/block', 'loader': 'forge:composite', 'textures': whole['textures'],
                                                         'children': {'solid': solid, 'clear': clear}, 'item_render_order': ['solid', 'clear'], 'display': whole['display']}, indent=1)
    files['blockstates/star_printer.json'] = json.dumps({'variants': {'': {'model': 'egsf:block/star_printer'}}}, indent=1)
    files['blockstates/starlight_panel.json'] = json.dumps({'variants': {f'facing={side}': {'model': 'egsf:block/starlight_panel', 'y': 90 * k} for k, side in enumerate(('north', 'east', 'south', 'west'))}}, indent=1)
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(data.encode() if isinstance(data, str) else data)
    print(len(files), 'files;', ' '.join(PARTS))


def main():
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    spill = ((16, 48, 54), (0, 0, 0))
    paint = dict(density=32, scale=SCALE, spill=spill, width=256, **CLEAN, dull=('glass', 'pane'))
    parts = printer()
    pic, shown = painted(parts, [('body', 'screen'), ('claws',), ('crystal',), ('heart',)], {**METAL, **CYAN}, LIT, **paint)
    write_obj(out, 'star_printer', pic, shown, still=tuple(parts), by='build_star_printer.py', lift=.3)
    looks = {}
    for name, more, lit in (('day', DAY, ('lamp', 'ice1', 'ice2', 'ice3', 'ice4')), ('night', NIGHT_LOOK, LIT + ('star', 'orbit', 'lamp'))):
        wings = panel()
        looks[name] = painted(wings, [('base', 'core'), ('wing_right',), ('wing_left',)], {**METAL, **CYAN, **more}, lit, **paint) + (lit,)
        write_obj(out, 'starlight_panel_' + name, *looks[name][:2], still=tuple(wings), by='build_star_printer.py', lift=.3)
    write_obj(out, 'starlight_panel_item', looks['day'][0], place(looks['day'][1]), still=tuple(looks['day'][1]), by='build_star_printer.py', lift=.3)
    if '--ship' in sys.argv:
        ship(out, {'star_printer': tuple(shown), 'star_printer_glass': tuple(shown), **{f'starlight_panel_{n}': tuple(looks['day'][1]) for n in ('day', 'night', 'item')}})
    sheet = Image.new('RGB', (1800, 1500))
    every = [f for p in shown.values() for f in p]
    for k, (yaw, pitch, night) in enumerate(((180, 6, False), (215, 28, False), (215, 28, True))):
        sheet.paste(render(pic, every, yaw, pitch, 330, (600, 750), (0, .95, 0), night, LIT, .3), (600 * k, 0))
    for k, (name, fold, yaw, pitch, night) in enumerate((('day', 0, 196, 24, False), ('night', 0, 196, 24, True), ('day', 72, 196, 24, False))):
        p, s, lit = looks[name]
        sheet.paste(render(p, [f for q in place(s, fold).values() for f in q], yaw, pitch, 220, (600, 750), (0, .85, 0), night, lit, .3), (600 * k, 750))
    sheet.save(out / 'preview.png')
    print({n: sum(len(f) for f in s.values()) for n, s in (('printer', shown), ('panel', looks['day'][1]))})


if __name__ == '__main__':
    main()
