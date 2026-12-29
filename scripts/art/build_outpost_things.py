"""The repair terminal and the harvest basket of the outpost on the moon, after rena's terminal C
and basket A (.claude/art-briefs/outpost_grade_e, picked by the Project Maintainer 2026-12-30).

    python3 scripts/art/build_outpost_things.py <folder> [--ship]

Units are sixteenths of a block; x and z are 0 in the middle of the block, y is 0 on the ground,
the front looks to -z. The terminal has three looks on one shape: off (no power), wait and ready;
which one is a state of the block (server_scripts/eg_moon_outpost_terminal.js).
--ship also writes the models into kubejs/assets/egsf.
"""
import json
import re
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from build_star_printer import CLEAN, METAL, SCALE, bar, disc, hoop  # noqa: E402
from obj_model import Mesh, painted, render, rx, ry, write_obj  # noqa: E402

OLD = {**METAL, 'shell': (222, 222, 216), 'patch': (176, 138, 104), 'trim': (188, 194, 206)}         # seven years on: warmer white, a plate from something else
LOOKS = {
    'off': {'screen': (20, 26, 36), 'line': (38, 48, 62), 'lamp': (255, 84, 84), 'button': (150, 84, 40), 'ring': (70, 84, 100), 'eye': (40, 52, 66)},
    'wait': {'screen': (16, 66, 84), 'line': (150, 244, 250), 'lamp': (150, 244, 250), 'button': (190, 104, 44), 'ring': (150, 244, 250), 'eye': (92, 225, 230)},
    'ready': {'screen': (18, 82, 98), 'line': (190, 250, 252), 'lamp': (150, 244, 250), 'button': (255, 206, 92), 'ring': (190, 250, 252), 'eye': (150, 244, 250)}}
SHINES = {'off': ('lamp',), 'wait': ('line', 'lamp', 'ring', 'eye'), 'ready': ('line', 'lamp', 'ring', 'eye', 'button')}
OCT = 8
DULL = ('soot', 'screen', 'patch', 'tomato', 'carrot', 'leaf')


def mirrored(m):
    """Drawn with x to the right as on the picture; seen from the front it is to the left."""
    flip = np.array([-1, 1, 1])
    m.faces = [(q * flip, n * flip, mat) for q, n, mat in m.faces]
    return m


def cone(m, r0, y0, r1, y1, mat, n=OCT):
    m.lathe([(r0, y0), (r1, y1)], mat, n, (0, 0, 0), rx(-90))


def star(m, put, x, y, long, wide, mat):
    """A star of four points on a plane; put turns (x, y) of the plane into a place."""
    for k in range(4):
        t = pi / 2 * k
        tip = (x + sin(t) * long * (1 if k % 2 == 0 else .75), y + cos(t) * long * (1 if k % 2 == 0 else .75))
        side = [(x + sin(t + e * pi / 4) * wide, y + cos(t + e * pi / 4) * wide) for e in (-1, 1)]
        p = [put(*q) for q in ((x, y), side[0], tip, side[1])]
        n = np.cross(p[1] - p[0], p[3] - p[0])
        n /= np.linalg.norm(n)
        front = put(0, 0, 1) - put(0, 0, 0)
        m.quad(p, n if n @ front > 0 else -n, mat)


def terminal():
    m = Mesh()
    m.box((-7.6, 0, -7.6), (7.6, 1.8, 7.6), 'dark')                              # sole, gold line, navy band
    m.box((-7.3, 1.8, -7.3), (7.3, 2.4, 7.3), 'gold')
    m.box((-6.9, 2.4, -6.9), (6.9, 3.2, 6.9), 'navy')
    for x in (-6.4, -5.3, -4.2):                                                 # where the paint is gone
        m.box((x, .7 + (x + 6.4) * .25, -7.7), (x + .8, 1.1 + (x + 6.4) * .25, -7.55), 'trim')
    cone(m, 6.7, 3.2, 6, 5.4, 'shell')                                           # the body, an octagon that narrows at the waist
    disc(m, 6, 3, 5.5, 'shell', OCT)
    disc(m, 5.2, 5.3, 10.4, 'navy', OCT)
    disc(m, 6.3, 10.2, 11.4, 'gold', OCT)
    cone(m, 5.9, 11.4, 6.5, 16.9, 'shell')
    disc(m, 5.9, 11.3, 16.9, 'shell', OCT)
    disc(m, 7.5, 16.8, 18.2, 'navy', OCT)
    disc(m, 7.6, 18.2, 19.3, 'gold', OCT)
    for k in (1, 3, 5, 7):                                                       # struts on the slanting sides
        Q = ry(45 * k)
        at = lambda r, y: Q @ np.array([0, y, -r])
        bar(m, at(6.5, 4.6), at(5.9, 10.4), 1.7, 1, 'gold', Q @ np.array([1, 0, 0]))
        m.box((-1.5, 8, -7), (1.5, 11, -5.6), 'trim', Q)
    m.box((-6.7, 12.4, -2.2), (-5.7, 16, 1.8), 'patch')                            # the plate that does not match
    for y in (13, 15.4):
        for z in (-1.7, 1.3):
            m.box((-6.85, y - .2, z - .2), (-6.6, y + .2, z + .2), 'dark')
    m.solid([(x, y, z) for y, z0 in ((5, -7.3), (10.6, -6.2)) for x, z in ((-5.2, z0), (5.2, z0), (5.2, -4), (-5.2, -4))], 'dark')      # the slot things go into
    lean, o = rx(11), np.array([0, 7.8, -6.9])
    put = lambda a, b, mat: m.box(a, b, mat, lean, o)
    put((-4.4, .9, -.25), (4.4, 1.5, .2), 'gold')
    put((-4.4, -1.6, -.12), (4.4, .8, .2), 'soot')
    put((-4.6, -2.3, -1), (4.6, -1.7, .2), 'steel')
    for x in (-3.8, 3.2):
        put((x, -1, -.3), (x + .6, .4, .1), 'eye')
    lean, o = rx(28), np.array([0, 14, -7.6])                                    # the slanting desk: screen, lamp, and the button
    desk = lambda a, b, mat: m.box(a, b, mat, lean, o)
    desk((-6.7, -2.9, 0), (6.7, 2.9, 2.6), 'navy')
    desk((-5.9, -2.1, -.35), (1.6, 2.1, .1), 'trim')
    desk((-5.4, -1.6, -.5), (1.1, 1.6, -.2), 'screen')
    face = lambda x, y, h=0: lean @ np.array([x, y, -.56 - h]) + o
    star(m, face, -3.8, 0, 1.25, .32, 'line')
    for y, x1 in ((.9, .5), (.1, -.1), (-.7, .2)):
        desk((-2, y - .17, -.6), (x1, y + .17, -.45), 'line')
    m.lathe([(.55, 0), (.55, .5), (0, .5)], 'lamp', 8, lean @ np.array([2.2, 2, -.1]) + o, lean @ ry(180))
    at = lean @ np.array([4.2, -.1, 0]) + o
    m.lathe([(2.35, 0), (2.35, .9), (1.9, 1.2), (0, 1.2)], 'steel', 10, at, lean @ ry(180))
    m.lathe([(1.75, 1.1), (1.75, 1.9), (1.45, 2.2), (0, 2.2)], 'button', 10, at, lean @ ry(180))
    star(m, lambda x, y, h=0: lean @ np.array([4.2 + x, -.1 + y, -2.26 - h]) + o, 0, 0, 1, .26, 'dark')
    hoop(m, 4.4, 5.3, 19.2, 19.9, 'ring')                                        # what it shows floats over this
    disc(m, 4.4, 19.2, 19.55, 'steel')
    hoop(m, 2.1, 2.5, 19.5, 19.7, 'eye')
    for k in (1, 3, 5, 7):
        m.box((-1.1, 19.2, -7.2), (1.1, 19.9, -6), 'trim', ry(45 * k))
    return {'terminal': mirrored(m)}


# ---- the basket
FOOT, RIM = (5.2, 3.9), (7.4, 5.7)         # half its width and depth, at the bottom and at the rim
LOW, HIGH = 1.6, 7.4


def ringed(y, out=0.):
    """The eight corners of the basket at a height."""
    t = (y - LOW) / (HIGH - LOW)
    w, d = (FOOT[k] + (RIM[k] - FOOT[k]) * t + out for k in (0, 1))
    c = 1.5
    return np.array([(-w + c, y, -d), (w - c, y, -d), (w, y, -d + c), (w, y, d - c), (w - c, y, d), (-w + c, y, d), (-w, y, d - c), (-w, y, -d + c)])


def band(m, y0, y1, mat, out=0., thick=.55, which=range(8)):
    a0, a1, b0, b1 = ringed(y0, out), ringed(y1, out), ringed(y0, out - thick), ringed(y1, out - thick)
    for i in which:
        j = (i + 1) % 8
        m.solid([a0[i], a0[j], b0[j], b0[i], a1[i], a1[j], b1[j], b1[i]], mat)


def basket():
    m, net = Mesh(), Mesh()
    base = ringed(LOW, .1)
    for y0, y1, out, mat in ((0, 1, .1, 'navy'), (1, 1.7, .35, 'gold')):
        p = ringed(LOW, out)
        lo, hi = p.copy(), p.copy()
        lo[:, 1], hi[:, 1] = y0, y1
        middle = np.array([0, 0, 0.])
        for i in range(8):
            j = (i + 1) % 8
            e = lo[j] - lo[i]
            n = np.cross(e, [0, 1, 0])
            n /= np.linalg.norm(n)
            m.quad([lo[i], lo[j], hi[j], hi[i]], n if n @ (lo[i] + lo[j]) > 0 else -n, mat)
            m.quad([hi[i], hi[j], middle + (0, y1, 0), middle + (0, y1, 0)], (0, 1, 0), mat)
            m.quad([lo[i], lo[j], middle + (0, y0, 0), middle + (0, y0, 0)], (0, -1, 0), mat)
    long_, corner = (0, 2, 4, 6), (1, 3, 5, 7)
    band(m, LOW, 6.6, 'shell', 0, .7, corner)                                    # white posts at the corners
    for y in (2.3, 4.4):
        band(m, y, y + 1.15, 'navy', .12, .5, long_)
    band(m, 6.3, 7.4, 'shell', .1, .7)
    band(m, 7.4, 7.8, 'gold', .2, .9)
    for x in (-4.6, -2.3, 0, 2.3, 4.6):                                          # the net of light, and on it what was picked
        net.box((x - .1, 5.9, -5), (x + .1, 6.1, 5), 'line')
    for z in (-3.6, -1.2, 1.2, 3.6):
        net.box((-6.6, 5.9, z - .1), (6.6, 6.1, z + .1), 'line')
    m.solid([(x, y, z) for y, r in ((6.1, 1.3), (7.6, 1.75)) for x, z in ((-2 - r, -r), (-2 + r, -r), (-2 + r, r), (-2 - r, r))], 'tomato')
    m.solid([(x, y, z) for y, r in ((7.6, 1.75), (9, 1.3)) for x, z in ((-2 - r, -r), (-2 + r, -r), (-2 + r, r), (-2 - r, r))], 'tomato')
    m.box((-2.3, 9, -.3), (-1.7, 9.8, .3), 'leaf')
    m.box((-1.8, 9.5, -.5), (-.5, 10, .5), 'leaf')
    bar(m, (1.4, 6.8, .6), (4.4, 8.6, 0), 1.9, 1.9, 'carrot', (0, 1, 0))
    for d in ((.9, 1.5, 0), (1.5, .8, .5), (1.4, .9, -.7)):
        bar(m, (4.2, 8.5, 0), np.array((4.4, 8.6, 0)) + np.array(d) * 1.2, .7, .5, 'leaf', (0, 0, 1))
    for s in (-1, 1):                                                            # the handle, up from both short sides
        m.box((s * 6.9, 6.1, -1.3), (s * 8, 8.2, 1.3), 'navy')
        path = [(s * 7.6, 7.4), (s * 6.8, 11.2), (s * 4, 14.3), (s * 2.4, 14.6)]
        for a, b in zip(path, path[1:]):
            bar(m, (*a, 0), (*b, 0), 1.3, 1, 'gold', (0, 0, 1))
    m.box((-2.9, 13.9, -.9), (2.9, 15.3, .9), 'navy')
    Q, o = rx(20), np.array([0, 5.6, -5.4])                                      # the guild's star in front
    m.box((-1.5, -1.4, -.55), (1.5, 1.4, .4), 'navy', Q, o)
    star(m, lambda x, y, h=0: Q @ np.array([x, y, -.6 - h]) + o, 0, 0, 1.15, .28, 'gold')
    return {'basket': mirrored(m), 'net': net}


FRUIT = {'tomato': (206, 52, 40), 'carrot': (238, 128, 54), 'leaf': (104, 156, 62), 'line': (150, 244, 250)}


def ship(out):
    home = Path(__file__).parents[2] / 'kubejs/assets/egsf'
    files = {}
    for name in (*(f'repair_terminal_{look}' for look in LOOKS), 'harvest_basket'):
        files[f'models/block/{name}.obj'] = (out / f'{name}.obj').read_text()
        files[f'models/block/{name}.mtl'] = re.sub(r'map_Kd (\w+)\.png', r'map_Kd egsf:block/\1', (out / f'{name}.mtl').read_text())
        files[f'textures/block/{name}.png'] = (out / f'{name}.png').read_bytes()
        files[f'models/block/{name}_model.json'] = json.dumps({
            'credit': 'Expedition Guild, scripts/art/build_outpost_things.py', 'parent': 'minecraft:block/block', 'loader': 'forge:obj', 'model': f'egsf:models/block/{name}.obj', 'flip_v': True,
            'automatic_culling': False, 'render_type': 'minecraft:solid', 'transform': {'translation': [.5, 0, .5]}, 'textures': {'particle': f'egsf:block/{name}'}}, indent=1)
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(data.encode() if isinstance(data, str) else data)
    print(len(files), 'files')


def main():
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    paint = dict(density=32, scale=SCALE, spill=((16, 48, 54), (0, 0, 0)), width=256, dull=DULL, **CLEAN)
    looks = {}
    for name, colours in LOOKS.items():
        parts = terminal()
        looks[name] = (*painted(parts, [tuple(parts)], {**OLD, 'soot': (18, 20, 28), **colours}, SHINES[name], **paint), SHINES[name])
        write_obj(out, f'repair_terminal_{name}', *looks[name][:2], still=tuple(parts), by='build_outpost_things.py', lift=.3)
    parts = basket()
    pic, shown = painted(parts, [tuple(parts)], {**METAL, **FRUIT}, ('line',), **paint)
    write_obj(out, 'harvest_basket', pic, shown, still=tuple(parts), by='build_outpost_things.py', lift=.3)
    if '--ship' in sys.argv:
        ship(out)
    faces = lambda s: [f for p in s.values() for f in p]
    sheet = Image.new('RGB', (2000, 1300))
    for k, (name, yaw, pitch, night) in enumerate((('wait', 180, 6, False), ('wait', 215, 28, False), ('ready', 215, 28, False), ('off', 215, 28, True))):
        p, s, lit = looks[name]
        sheet.paste(render(p, faces(s), yaw, pitch, 380, (500, 650), (0, .63, 0), night, lit, .3), (500 * k, 0))
    for k, (yaw, pitch, night) in enumerate(((180, 6, False), (215, 28, False), (60, 40, False), (215, 28, True))):
        sheet.paste(render(pic, faces(shown), yaw, pitch, 400, (500, 650), (0, .5, 0), night, ('line',), .3), (500 * k, 650))
    sheet.save(out / 'preview.png')
    print({'terminal': len(faces(looks['wait'][1])), 'basket': len(faces(shown))})


if __name__ == '__main__':
    main()
