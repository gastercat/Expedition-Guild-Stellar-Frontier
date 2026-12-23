"""Builds the Arcanist's 守靈燈 (egsf:soul_lantern): a lantern on a short crook.

    python3 scripts/art/build_soul_lantern.py [design sheet]

Design: rena, 2026-12-24 (.claude/art-briefs/arcanist_relics/rena_lantern_sheet.png).
One texel of the drawing is 8 pixels, and at 4 texels a unit that is the size of the
weapon, so the whole weapon, front and side, goes onto the texture as it was drawn.

Lantern and pole are drums with four sides: every row of the drawing is as deep as
it is wide, the front art to the front and back, the side art to the sides. The
panes stand back behind the four posts and glow (#1). Hook and ring are flat pieces.
Also copies the two pictures of the souls. Edit this file and run it again; do not
edit what it writes."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from weapon_model import D, WeaponModel

ART = Path('.claude/art-briefs/arcanist_relics')
SHEET = sys.argv[1] if len(sys.argv) > 1 else ART / 'rena_lantern_sheet.png'
model = WeaponModel('soul_lantern', sheet=128, core=64)
image = np.array(Image.open(SHEET).convert('RGB')).astype(int)
assert image.shape == (1024, 1536, 3)
texels = image[4::8, 3 + 4::8]                              # the drawing's grid starts 3 pixels in
solid = np.abs(texels - [64, 65, 72]).max(2) > 9

TOP, LOW = 4, 125                                            # rows of the weapon
FRONT, SIDE = (64, 48), (110, 33)                            # first column and width on the sheet
POLE, LAMP, FROM_SIDE = 70, 94, 126.5                        # the middles, in columns
BOTTOM = -2                                                  # model y of the tip: the grip is in the hand
PANE = (49, 71)                                              # rows of the glass
ART_SIDE = 52                                                # where the side art starts on the texture


def art(first, wide):
    block = texels[TOP:LOW, first:first + wide]
    mask = solid[TOP:LOW, first:first + wide]
    return np.dstack([block, np.where(mask, 255, 0)])


model.put('#0', art(*FRONT), 0, 0)
model.put('#0', art(*SIDE), ART_SIDE, 0)
y_of = lambda row: BOTTOM + (LOW - row) / D


def half(row, middle, reach):
    """Half the width of the drawing at this row, in texels, out from the middle."""
    n = 0
    while n < reach and solid[row, int(middle + n)] and solid[row, int(middle - 1 - n)]:
        n += 1
    return n


def box(name, x, r0, r1, w, middle, side, faces=('north', 'south', 'east', 'west', 'up', 'down')):
    """Rows r0 to r1 as a box 2w texels wide and deep around model x."""
    h = w / D
    front = model.face('#0', middle - FRONT[0] - w, r0 - TOP, middle - FRONT[0] + w, r1 - TOP)
    edge = model.face('#0', side - SIDE[0] + ART_SIDE - w, r0 - TOP, side - SIDE[0] + ART_SIDE + w, r1 - TOP)
    lid = lambda r: model.face('#0', middle - FRONT[0] - w, r - TOP, middle - FRONT[0] + w, r + 1 - TOP)
    every = {'north': front, 'south': front, 'east': edge, 'west': edge, 'up': lid(r0), 'down': lid(r1 - 1)}
    model.add(name, (x - h, y_of(r1), 8 - h), (x + h, y_of(r0), 8 + h), {k: every[k] for k in faces})


def drum(name, x, r0, r1, middle, side, reach):
    start, w = r0, half(r0, middle, reach)
    for r in range(r0 + 1, r1 + 1):
        now = half(r, middle, reach) if r < r1 else -1
        if now != w:
            if w > 0:
                box(f'{name}_{start}', x, start, r, w, middle, side)
            start, w = r, now


def flat(name, x0, x1, r0, r1, thick):
    """A piece of the front art cut out along its own outline."""
    mask = solid[r0:r1, x0:x1]
    model.relief(name, mask, thick, (x0 - FRONT[0], r0 - TOP), 8 + (x0 - POLE) / D, y_of(r0), cell=1)


X = 8 + (LAMP - POLE) / D                                    # the lantern hangs beside the pole
drum('pole', 8, 8, LOW, POLE, POLE - FRONT[0] + SIDE[0] - ART_SIDE, 5)
flat('hook', 74, 104, TOP, 22, .6)
flat('ring', 86, 102, 22, 31, .6)
drum('roof', X, 31, PANE[0], LAMP, FROM_SIDE, 17)
drum('foot', X, PANE[1], 87, LAMP, FROM_SIDE, 17)

# ---- the glass, and a post at each corner
W, POST, BACK = 15, 5, 13
for i, middle in enumerate((LAMP, FROM_SIDE)):
    c = int(middle)
    model.put('#1', texels[PANE[0]:PANE[1], c - BACK:c + BACK], i * 2 * BACK, 0)
b, rows = BACK / D, PANE[1] - PANE[0]
panes = [model.face('#1', i * 2 * BACK, 0, (i + 1) * 2 * BACK, rows) for i in (0, 1)]
model.add('glass', (X - b, y_of(PANE[1]), 8 - b), (X + b, y_of(PANE[0]), 8 + b),
          {'north': panes[0], 'south': panes[0], 'east': panes[1], 'west': panes[1]}, True)
for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    lo = lambda s: s * W / D if s < 0 else (W - POST) / D
    left = LAMP - FRONT[0] - W if sx < 0 else LAMP - FRONT[0] + W - POST
    post = model.face('#0', left, PANE[0] - TOP, left + POST, PANE[1] - TOP)
    model.add(f'post_{i}', (X + lo(sx), y_of(PANE[1]), 8 + lo(sz)), (X + lo(sx) + POST / D, y_of(PANE[0]), 8 + lo(sz) + POST / D),
              {k: post for k in ('north', 'south', 'east', 'west')})

if __name__ == '__main__':
    hand = {'rotation': [0, 90, 0], 'translation': [0, 3, 1.25], 'scale': [.85, .85, .85]}
    first = {'rotation': [0, 70, 0], 'translation': [1.5, 0, -2.75], 'scale': [.75, .75, .75]}
    model.write({'thirdperson_righthand': hand, 'thirdperson_lefthand': hand, 'firstperson_righthand': first, 'firstperson_lefthand': first,
                 'ground': {'translation': [0, 3, 0], 'scale': [.5, .5, .5]},
                 'gui': {'rotation': [12, 200, 0], 'translation': [1.6, -2.6, 0], 'scale': [.5, .5, .5]},
                 'fixed': {'translation': [-1.5, -2.4, -.75], 'scale': [.5, .5, .5]}},
                'Expedition Guild: Stellar Frontier, design by rena, generated by scripts/art/build_soul_lantern.py')
    out = Path('kubejs/assets/egsf/textures/effect')
    out.mkdir(parents=True, exist_ok=True)
    for a, b in (('rena_soul_anim', 'soul_wisp'), ('rena_soul_burst', 'soul_burst')):
        Image.open(ART / f'{a}.png').save(out / f'{b}.png', optimize=True)
