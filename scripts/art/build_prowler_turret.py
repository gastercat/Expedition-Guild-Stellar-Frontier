"""Builds the Arcanist's 徘徊者砲台 (egsf:prowler_turret): base, turning head, a lit
loading lamp and a missile, and the whole of it for the inventory.

    python3 scripts/art/build_prowler_turret.py [design sheet]

Design: rena, 2026-12-24 (.claude/art-briefs/arcanist_relics/rena_turret_sheet.png).
One texel of the drawing is 4 pixels and 4 texels are a unit, so the turret is 1.5
blocks wide and 2 high, and the views go onto the texture as they were drawn.

Every part is a few boxes measured on the front, side and top view. The front of
the turret is north. What is violet in the drawing glows: the same patch of the
texture once more, full bright, a hair in front of its face. The texture is no
larger than it has to be: at 256x256 with a second one for the light, the game's
atlas doubled for every player (2026-12-24). The eight loading lamps are painted out on
the base; the client draws a lit one over each that is loaded.
Sizes the client has to know are in global.EG_TURRET (startup_scripts/eg_prowler_turret.js):
HEAD_Y, LAMP_STEP. Edit this file and run it again; do not edit what it writes."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from weapon_model import D, WeaponModel, components

ART = Path('.claude/art-briefs/arcanist_relics')
image = np.array(Image.open(sys.argv[1] if len(sys.argv) > 1 else ART / 'rena_turret_sheet.png').convert('RGB')).astype(int)
assert image.shape == (1024, 1536, 3)
texels = image[2::4, 2::4]
WIDTH, HEIGHT = 192, 160
#         x, y, w, h on the drawing, and where it goes on the texture
VIEWS = {'front': (16, 36, 96, 55, 0, 0), 'side': (143, 36, 93, 55, 96, 0), 'top': (272, 15, 96, 92, 0, 56),
         'base': (16, 155, 96, 75, 96, 56)}
DARK = (20, 22, 28)
paper = np.abs(texels - [64, 65, 72]).max(2) <= 9
views = {}
sheet = np.zeros((HEIGHT, WIDTH, 4))
for name, (x, y, w, h, u, v) in VIEWS.items():
    views[name] = np.where(paper[y:y + h, x:x + w, None], DARK, texels[y:y + h, x:x + w])
    sheet[v:v + h, u:u + w, :3], sheet[v:v + h, u:u + w, 3] = views[name], 255

violet = lambda a: (a[..., 2] > a[..., 1] + 60) & (a[..., 2] > 150) | (a[..., 2] > a[..., 1] + 25) & (a[..., 2] > 230)

# ---- the lamps on the base: where they are, then painted out
lamp = violet(views['base'])
lamp[30:] = False
rows, cols = np.nonzero(lamp.any(1))[0], np.nonzero(lamp.any(0))[0]
starts = [int(c) for c in cols if c - 1 not in cols]
assert len(starts) == 8 and len({b - a for a, b in zip(starts, starts[1:])}) == 1, starts
STEP, WIDE = starts[1] - starts[0], int(cols[-1]) + 1 - starts[-1]
LAMP = (starts[0], int(rows[0]), WIDE, int(rows[-1] + 1 - rows[0]))
lit = views['base'][LAMP[1]:LAMP[1] + LAMP[3], LAMP[0]:LAMP[0] + WIDE].copy()
bu, bv = VIEWS['base'][4:]
sheet[bv:bv + 75, bu:bu + 96, :3][lamp] = (34, 26, 58)

# ---- lamp and missile, painted here
sheet[148:148 + LAMP[3], 4:4 + WIDE] = np.dstack([lit, np.full(lit.shape[:2], 255)])
SHELL = [(235, 217, 255), (166, 107, 255), (91, 47, 184), (217, 162, 74), (76, 83, 98), (76, 83, 98), (42, 46, 56), (42, 46, 56), (138, 90, 43), (42, 46, 56)]
for i, c in enumerate(SHELL):
    for k, shade in enumerate((1.12, 1, .78)):
        sheet[149 + k, 16 + i] = (*np.clip(np.array(c) * shade, 0, 255), 255)

bright = violet(sheet)


def model():
    m = WeaponModel('prowler_turret')
    m.sheets['#0'] = np.rint(sheet).astype('uint8')
    # not square: a uv counts to 16 along each side of its own
    m.face = lambda tex, x0, y0, x1, y1: {'uv': [round(v * 16 / n, 4) for v, n in zip((x0, y0, x1, y1), (WIDTH, HEIGHT) * 2)], 'texture': tex}
    return m


def patch(view, x0, y0, x1, y1):
    u, v = VIEWS[view][4:] if view in VIEWS else (0, 0)
    return u + x0, v + y0, u + x1, v + y1


def box(m, name, x, y, z, faces, origin):
    """x, y, z: (from, to) in texels of the drawing, y downward, z from the front.
    origin: which texel is x 8, y 0 and z 8 of the model."""
    ox, oy, oz = origin
    f = (8 + (x[0] - ox) / D, (oy - y[1]) / D, 8 + (z[0] - oz) / D)
    t = (8 + (x[1] - ox) / D, (oy - y[0]) / D, 8 + (z[1] - oz) / D)
    m.add(name, f, t, {k: m.face('#0', *uv) for k, uv in faces.items()})
    for side, (u0, v0, u1, v1) in faces.items():
        if side != 'down' and 'lamp' not in name:
            shine(m, name, side, f, t, (u0, v0, u1, v1))


def shine(m, name, side, f, t, uv):
    """The violet patches of one face again, full bright."""
    u0, v0, u1, v1 = uv
    left, right, top, low = int(min(u0, u1)), int(max(u0, u1)), int(min(v0, v1)), int(max(v0, v1))
    for i, part in enumerate(components(bright[top:low, left:right].copy())):
        (y0, x0), (y1, x1) = part.min(0), part.max(0) + 1
        if len(part) < 4:
            continue
        a, b = sorted(((left + x0 - u0) / (u1 - u0), (left + x1 - u0) / (u1 - u0)))         # along the face as it is seen
        c, d = y0 / (low - top), y1 / (low - top)
        lo, hi = list(f), list(t)
        span = lambda axis, p, q: (f[axis] + (t[axis] - f[axis]) * p, f[axis] + (t[axis] - f[axis]) * q)
        axis = {'north': 2, 'south': 2, 'west': 0, 'east': 0, 'up': 1}[side]
        if side in ('north', 'south'):
            lo[0], hi[0] = span(0, 1 - b, 1 - a) if side == 'north' else span(0, a, b)
        elif side in ('west', 'east'):
            lo[2], hi[2] = span(2, a, b) if side == 'west' else span(2, 1 - b, 1 - a)
        else:
            lo[0], hi[0] = span(0, a, b)
            lo[2], hi[2] = span(2, c, d)
        if side != 'up':
            lo[1], hi[1] = span(1, 1 - d, 1 - c)
        near = f[axis] - .02 if side in ('north', 'west') else t[axis] + .02
        lo[axis] = hi[axis] = near
        flip = u1 < u0
        art = (left + x1, top + y0, left + x0, top + y1) if flip else (left + x0, top + y0, left + x1, top + y1)
        m.add(f'{name}_{side}_{i}', lo, hi, {side: m.face('#0', *art)}, True)


def head(m, lift=0):
    at = (48, 55 + lift, 48)                                     # turns about the middle of its collar

    def part(name, x, y, z):
        s = z
        faces = {'north': patch('front', x[1], y[0], x[0], y[1]),
                 'south': patch('side', 40, y[0], 40 + min(40, x[1] - x[0]), y[1]),
                 'west': patch('side', s[0], y[0], s[1], y[1]), 'east': patch('side', s[1], y[0], s[0], y[1]),
                 'up': patch('top', x[0], z[0], x[1], z[1]), 'down': patch('side', s[0], y[1] - 2, s[1], y[1] - 1)}
        box(m, name, x, y, z, faces, at)

    part('body', (31, 65), (1, 46), (32, 89))
    part('pod_left', (0, 31), (4, 44), (33, 87))
    part('pod_right', (65, 96), (4, 44), (33, 87))
    part('barrel', (36, 60), (12, 37), (10, 32))
    part('muzzle', (32, 64), (8, 41), (0, 10))
    part('neck', (31, 65), (46, 50), (42, 76))
    part('collar', (34, 63), (49, 55), (44, 74))
    fins = patch('side', 89, 14, 93, 34)
    box(m, 'vents', (40, 56), (14, 34), (89, 93), {k: fins for k in ('south', 'west', 'east', 'up', 'down')}, at)


def base(m, lift=0):
    at = (48, 75 + lift, 46)

    def part(name, x, y, z, art=None):
        ax, ay = art or (x, y)
        front, deep = patch('base', ax[1], ay[0], ax[0], ay[1]), z[1] - z[0]
        wide = min(deep, ax[1] - ax[0])
        side = patch('base', ax[0], ay[0], ax[0] + wide, ay[1])
        lid = patch('base', ax[0], ay[0], ax[1], ay[0] + 1)
        box(m, name, x, y, z, {'north': front, 'south': patch('base', ax[0], ay[0], ax[0] + min(8, ax[1] - ax[0]), ay[1]) if name == 'bar' else front,
                               'west': side, 'east': side, 'up': lid, 'down': patch('base', ax[0], ay[1] - 1, ax[1], ay[1])}, at)

    part('plate', (31, 66), (0, 6), (29, 63))
    part('ring', (22, 74), (6, 12), (24, 70))
    part('hub', (22, 75), (12, 27), (28, 73))
    part('bar', (17, 79), (12, 29), (18, 28))
    # three legs of five steps each, brass at the knee, and a foot
    for name, (x0, z0), (x1, z1) in (('front', (48, 26), (48, 8)), ('left', (27, 62), (10, 73)), ('right', (69, 62), (86, 73))):
        for i in range(5):
            k, r = (i + .5) / 5, 7 if i < 2 else 5
            x, z, y = x0 + (x1 - x0) * k, z0 + (z1 - z0) * k, 27 + i * 7
            art = ((41, 41 + 2 * r), (38, 46)) if i < 2 else ((43, 43 + 2 * r), (50, 58))
            part(f'{name}_{i}', (x - r, x + r), (y, y + 8), (z - r, z + r), art=art)
        part(f'{name}_joint', (x1 - 6, x1 + 6), (58, 65), (z1 - 6, z1 + 6), art=((43, 53), (60, 65)))
        part(f'{name}_foot', (x1 - 10, x1 + 10), (65, 75), (z1 - 8, z1 + 8), art=((38, 58), (65, 75)))


def lamps(m, count, lift=0):
    x, y, w, h = LAMP
    for i in range(count):
        at = (48, 75 + lift, 46)
        left = 8 + (x + i * STEP - at[0]) / D
        m.add(f'lamp_{i}', (left, (at[1] - y - h) / D, 8 + (17.8 - at[2]) / D), (left + w / D, (at[1] - y) / D, 8 + (17.8 - at[2]) / D),
              {'north': m.face('#0', 4, 148, 4 + w, 148 + h)}, True)


def missile(m):
    faces = {'north': (16, 149, 18, 151), 'south': (24, 149, 26, 151), 'west': (16, 149, 26, 152), 'east': (26, 149, 16, 152),
             'up': (16, 149, 26, 150), 'down': (16, 151, 26, 152)}
    box(m, 'missile', (0, 5), (0, 5), (0, 14), faces, (2.5, 2.5, 7))


if __name__ == '__main__':
    display = {'gui': {'rotation': [22, 215, 0], 'translation': [0, -3.4, 0], 'scale': [.42, .42, .42]},
               'ground': {'translation': [0, 2, 0], 'scale': [.3, .3, .3]}, 'fixed': {'translation': [0, -3, 0], 'scale': [.4, .4, .4]},
               'thirdperson_righthand': {'rotation': [60, 0, 0], 'translation': [0, 1, 1], 'scale': [.28, .28, .28]},
               'firstperson_righthand': {'rotation': [0, 200, 0], 'translation': [2, 0, -1], 'scale': [.32, .32, .32]}}
    for hand in ('thirdperson', 'firstperson'):
        display[f'{hand}_lefthand'] = display[f'{hand}_righthand']
    credit = 'Expedition Guild: Stellar Frontier, design by rena, generated by scripts/art/build_prowler_turret.py'
    build = {'_base': lambda m: base(m), '_head': lambda m: head(m), '_lamp': lambda m: lamps(m, 1), '_missile': missile,
             '': lambda m: (base(m, -10), head(m, -10 + 75), lamps(m, 8, -10))}
    for name, make in build.items():
        m = model()
        make(m)
        m.write(display if name == '' else {}, credit, model=f'prowler_turret{name}_model')
    print('HEAD_Y', 75 / D / 16, 'LAMP_STEP', STEP / D / 16)
