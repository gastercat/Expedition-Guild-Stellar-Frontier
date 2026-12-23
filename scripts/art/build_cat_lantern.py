"""Builds the other shape of 守靈燈, the cat (docs/design/11 §6): egsf:soul_lantern
with EgCat, its head on springs.

    python3 scripts/art/build_cat_lantern.py

Design: rena, 2026-12-24 (.claude/art-briefs/cat_lantern/rena_cat_lantern_sheet.png),
8 pixels a texel; pole and hook are those of the first lantern, drawn from its
sheet. Head and foot are drums: each row as wide as the front art and as deep as
the side art. Three models, the head down, half up and up: the client goes
through them when the souls are let go (startup_scripts/eg_soul_lantern.js).
Run build_soul_lantern.py for the lantern itself."""
from pathlib import Path

import numpy as np
from PIL import Image

from weapon_model import D, WeaponModel, components

ART = Path('.claude/art-briefs')
PAPER = [64, 65, 72]


def load(path, phase):
    image = np.array(Image.open(path).convert('RGB')).astype(int)
    texels = image[4::8, phase + 4::8]
    return texels, np.abs(texels - PAPER).max(2) > 9


old, old_solid = load(ART / 'arcanist_relics/rena_lantern_sheet.png', 3)
cat, cat_solid = load(ART / 'cat_lantern/rena_cat_lantern_sheet.png', 0)
#        sheet, x, y, w, h and where on the texture
PARTS = {'pole': (old, old_solid, 64, 4, 13, 121, 0, 0), 'hook': (old, old_solid, 74, 4, 30, 18, 14, 0),
         'head': (cat, cat_solid, 130, 12, 32, 38, 14, 20), 'head_side': (cat, cat_solid, 165, 12, 22, 38, 48, 20),
         'foot': (cat, cat_solid, 130, 78, 32, 26, 14, 60), 'foot_side': (cat, cat_solid, 165, 78, 22, 26, 48, 60),
         'spring': (cat, cat_solid, 134, 59, 6, 10, 72, 20)}
texture = np.zeros((128, 128, 4))
for sheet, mask, x, y, w, h, u, v in PARTS.values():
    texture[v:v + h, u:u + w, :3] = sheet[y:y + h, x:x + w]
    texture[v:v + h, u:u + w, 3] = 255 * mask[y:y + h, x:x + w]
green = (texture[..., 1] > texture[..., 2] + 60) & (texture[..., 3] > 0) | (texture[..., :3].min(2) > 243)

BOTTOM, LOW = -2, 125                                        # as in build_soul_lantern.py
POLE_X, LAMP_X = 8, 8 + 24 / D
RING = 22                                                    # the row where the lantern hangs
y_of = lambda row: BOTTOM + (LOW - row) / D


def solid(part):
    sheet, mask, x, y, w, h, _, _ = PARTS[part]
    return mask[y:y + h, x:x + w]


def uv(m, part, x0, y0, x1, y1):
    u, v = PARTS[part][6:]
    return m.face('#0', u + x0, v + y0, u + x1, v + y1)


def run(row, middle):
    """How far the drawing goes from its middle in this row, to both sides alike."""
    n = 0
    while n < middle and row[middle + n] and row[middle - 1 - n]:
        n += 1
    return n


def drum(m, name, front, side, rows, top, x, glow=False):
    """Rows of a part, the first at model row `top`, as boxes of equal width and depth."""
    f, s = solid(front), solid(side)
    a, b = f.shape[1] // 2, s.shape[1] // 2
    sizes = [(run(f[r], a), run(s[r], b)) for r in range(*rows)] + [None]
    start = 0
    for i in range(1, len(sizes)):
        if sizes[i] == sizes[start]:
            continue
        (w, d), r0, r1 = sizes[start], rows[0] + start, rows[0] + i
        start = i
        if not w or not d:
            continue
        lo = (x - w / D, y_of(top + r1 - rows[0]), 8 - d / D)
        hi = (x + w / D, y_of(top + r0 - rows[0]), 8 + d / D)
        faces = {'south': (front, a - w, r0, a + w, r1), 'north': (front, a - w, r0, a + w, r1),
                 'west': (side, b + d, r0, b - d, r1), 'east': (side, b - d, r0, b + d, r1),
                 'up': (front, a - w, r0, a + w, r0 + 1), 'down': (front, a - w, r1 - 1, a + w, r1)}
        if front == 'head':                                  # it has one face only: the back is the side of its head
            faces['north'] = (side, b, r0, b + min(b, w), r1)
        m.add(f'{name}_{r0}', lo, hi, {k: uv(m, *v) for k, v in faces.items()})
        if glow:
            shine(m, f'{name}_{r0}', front, (a - w, r0, a + w, r1), lo, hi, 'south')
            if front == 'foot':
                shine(m, f'{name}_{r0}', front, (a - w, r0, a + w, r1), lo, hi, 'north')


def shine(m, name, part, art, lo, hi, side):
    """The green of a face again, full bright, a hair in front of it."""
    u, v = PARTS[part][6:]
    x0, y0, x1, y1 = art
    for i, spot in enumerate(components(green[v + y0:v + y1, u + x0:u + x1].copy())):
        (b0, a0), (b1, a1) = spot.min(0), spot.max(0) + 1
        wide, high = (hi[0] - lo[0]) / (x1 - x0), (hi[1] - lo[1]) / (y1 - y0)
        left, right = (lo[0] + a0 * wide, lo[0] + a1 * wide) if side == 'south' else (lo[0] + a0 * wide, lo[0] + a1 * wide)
        z = hi[2] + .03 if side == 'south' else lo[2] - .03
        face = (part, x0 + a0, y0 + b0, x0 + a1, y0 + b1)
        m.add(f'{name}_{side}_{i}', (left, hi[1] - b1 * high, z), (right, hi[1] - b0 * high, z), {side: uv(m, *face)}, True)


def build(lift):
    m = WeaponModel('soul_lantern_cat')
    m.sheets['#0'] = np.rint(texture).astype('uint8')
    # pole: its own four sides alike
    f = solid('pole')
    widths = [run(f[r], 6) for r in range(4, 121)] + [None]
    start = 0
    for i in range(1, len(widths)):
        if widths[i] != widths[start]:
            w, r0, r1 = widths[start], 4 + start, 4 + i
            start = i
            if w:
                face = uv(m, 'pole', 6 - w, r0, 6 + w, r1)
                m.add(f'pole_{r0}', (8 - w / D, y_of(4 + r1), 8 - w / D), (8 + w / D, y_of(4 + r0), 8 + w / D),
                      {**{k: face for k in ('north', 'south', 'east', 'west')}, 'up': uv(m, 'pole', 6 - w, r0, 6 + w, r0 + 1), 'down': uv(m, 'pole', 6 - w, r1 - 1, 6 + w, r1)})
    m.relief('hook', solid('hook'), .6, PARTS['hook'][6:], 8 + 4 / D, y_of(4), cell=1)
    hangs = len(m.elements)
    # head: ring, neck and ears flat, the rest a drum. It is up by `lift`; ring and hook stay, so the foot goes down instead
    head = solid('head')
    full = next(r for r in range(12, 38) if run(head[r], 16) >= 12)
    top = RING
    m.relief('ring', head[:10, 8:24], .6, (PARTS['head'][6] + 8, PARTS['head'][7]), LAMP_X - 8 / D, y_of(top), cell=1)
    drum(m, 'neck', 'head', 'head_side', (10, full), top + 10, LAMP_X)
    for name, a, b in (('ear_left', 0, 13), ('ear_right', 19, 32)):
        ear = head[9:full, a:b].copy()
        middle = head[9:full]
        for r in range(ear.shape[0]):                        # not what belongs to the neck
            n = run(middle[r], 16)
            ear[r, [c for c in range(b - a) if abs(a + c + .5 - 16) < n]] = False
        m.relief(name, ear, .8, (PARTS['head'][6] + a, PARTS['head'][7] + 9), LAMP_X + (a - 16) / D, y_of(top + 9), cell=1)
    drum(m, 'head', 'head', 'head_side', (full, 38), top + full, LAMP_X, glow=True)
    # springs: three in front, three behind
    at, tall = top + 38, 2 + lift
    for i, x in enumerate((-9, 0, 9)):
        for k, z in enumerate((-5, 5)):
            face = uv(m, 'spring', 0, 0, 6, tall)
            m.add(f'spring_{i}_{k}', (LAMP_X + (x - 1.5) / D, y_of(at + tall), 8 + (z - 1.5) / D), (LAMP_X + (x + 1.5) / D, y_of(at), 8 + (z + 1.5) / D),
                  {s: face for s in ('north', 'south', 'east', 'west')})
    drum(m, 'foot', 'foot', 'foot_side', (0, 26), at + tall, LAMP_X, glow=True)
    for e in m.elements[hangs:]:
        turn(e)
    return m


def turn(e):
    """A quarter turn about the lantern's own axis: the face looks away from the
    pole, so ahead of whoever carries it."""
    (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
    e['from'], e['to'] = [round(LAMP_X + z0 - 8, 3), y0, round(8 - (x1 - LAMP_X), 3)], [round(LAMP_X + z1 - 8, 3), y1, round(8 - (x0 - LAMP_X), 3)]
    e['faces'] = {{'south': 'east', 'east': 'north', 'north': 'west', 'west': 'south'}.get(k, k): v for k, v in e['faces'].items()}


if __name__ == '__main__':
    import json
    display = json.loads(Path('kubejs/assets/egsf/models/item/soul_lantern_model.json').read_text())['display']
    # its face, not its back; in first person it looks round at the one who carries it
    display['gui'] = {'rotation': [12, 305, 0], 'translation': [-1.6, -2.6, 0], 'scale': [.5, .5, .5]}
    display['fixed'] = {'rotation': [0, 300, 0], 'translation': [-1.5, -2.4, -1], 'scale': [.5, .5, .5]}
    for hand in ('right', 'left'):
        display[f'firstperson_{hand}hand'] = {'rotation': [0, 222, 0], 'translation': [3.5, 0, -3.5], 'scale': [.6, .6, .6]}
    for name, lift in (('', 0), ('_half', 4), ('_up', 8)):
        build(lift).write(display, 'Expedition Guild: Stellar Frontier, design by rena, generated by scripts/art/build_cat_lantern.py', model=f'soul_lantern_cat{name}_model')
    out = Path('kubejs/assets/egsf/textures/effect')
    for a, b in (('rena_cat_wisp_anim', 'cat_wisp'), ('rena_cat_big_anim', 'cat_big'), ('rena_cat_burst', 'cat_burst')):
        Image.open(ART / f'cat_lantern/{a}.png').save(out / f'{b}.png', optimize=True)
