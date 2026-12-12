"""Builds the Ch6 Arcanist staff 霜淵聖諭 · 凜冬 (egsf:ice_dragonsteel_staff).

Writes the block model (kubejs/assets/egsf/models/item/ice_dragonsteel_staff_model.json),
a static texture (#0) and a 4-frame animated texture for the glowing heart and
shards (#1, with its .mcmeta).

Usage, from the repo root (needs Pillow and numpy):
  python3 scripts/art/build_frost_staff.py <concept sheet>

Design: GPT detail sheet from the Project Maintainer (2026-12-13), 1536x1024
on white: the head close up, the whole staff, and the winding on the shaft.
The sheet is not in the repo. It refines the concept approved 2026-12-10; the
length, the 1x1 shaft and the display transforms are unchanged, so the staff
sits in the hand as before.

How it is made (the shared steps are in weapon_model.py):
- Head and pommel are sampled from the sheet at D texels per model unit, cut
  out, and turned into boxes on a half-unit grid: one layer for the whole
  outline and thicker ones for its inside, so edges step like a bevel. Side
  faces stretch the colour of the pixel they touch.
- The shaft is painted here: one ribbon running around all four faces, on a
  second, slightly larger box that is transparent elsewhere (like the outer
  layer of a player skin), so the ice stands off the shaft.
- The heart is a stack of boxes forming an octahedron. Heart and shards are
  full bright through forge_data (ForgeFaceData: block_light, sky_light; read
  for elements in BlockElement$Deserializer, Forge 47.4.10, javap).

Edit this file and re-run it; do not hand-edit the generated files."""
import sys
import numpy as np
from PIL import Image
from weapon_model import D, CELL, WeaponModel, bleed, cells, cut, largest, sample, shrink

NAME = 'ice_dragonsteel_staff'
NAVY = [(13, 22, 52), (22, 38, 84), (34, 58, 118), (50, 82, 152)]
ICE = [(38, 78, 160), (74, 130, 214), (120, 180, 242), (172, 218, 252), (232, 248, 255)]
model = WeaponModel(NAME)

# ---- the sheet -----------------------------------------------------------
img = Image.open(sys.argv[1]).convert('RGB')
assert img.size == (1536, 1024), img.size
rgb = np.array(img).astype(int)
yy, xx = np.mgrid[:1024, :1536]
low = rgb.min(2)
HEART = (428, 281, 112, 170)   # centre x, y and half width, height
heart_mask = abs(xx - HEART[0]) / HEART[2] + abs(yy - HEART[1]) / HEART[3] <= 1
# White paper and the violet glow are light with red close to blue.
solid = (low < 200) | (rgb[..., 2] - rgb[..., 0] > 38)
paint = solid & (low < 232)

# ---- head: claws, crown and rings ----------------------------------------
TOP = 26                         # model y of the claw tips
SCALE = 55                       # sheet pixels per unit
HX, HY = 438 - 5.5 * SCALE, 62   # 11 x 16 units around the crown's middle
x0, y0 = int(HX), int(HY)
colour, mask = cut(rgb, paint & ~heart_mask, (x0, y0, x0 + 11 * SCALE, y0 + 16 * SCALE))
# only the big connected shape: no loose shards, no sparkles, and no shaft
keep = largest(mask)
keep[898 - y0:] = False
head, cover = sample(colour, keep, 11 * D, 16 * D)
model.put('#0', bleed(head, cover), 0, 0)
grid = cells(cover)
left = 8 - 5.5
model.relief('head', grid, 0.55, (0, 0), left, TOP)
inner = shrink(grid)
model.relief('head_in', inner, 0.85, (0, 0), left, TOP)
# crown plate and rings are round, so they get real depth
row = np.arange(grid.shape[0])[:, None] * CELL / D
col = abs((np.arange(grid.shape[1])[None, :] + 0.5) * CELL / D - 5.5)
model.relief('crown', grid & (row >= 8.5) & (row < 12) & (col < 2), 1.5, (0, 0), left, TOP)
model.relief('crown_front', grid & (row >= 9) & (row < 11.5) & (col < 1), 1.8, (0, 0), left, TOP)
model.relief('ring', grid & (row >= 13) & (col < 1.5), 1.2, (0, 0), left, TOP)

# ---- heart: a glowing octahedron -----------------------------------------
cx, cy, hw, hh = HEART
hl, ht = 8 + (cx - hw - 438) / SCALE, TOP - (cy - hh - HY) / SCALE
w, h = 16, 24                    # texels: 4 x 6 units
box = (cx - hw, cy - hh, cx + hw, cy + hh)
heart = rgb[box[1]:box[3], box[0]:box[2]]
hart, hcov = sample(heart, heart_mask[box[1]:box[3], box[0]:box[2]], w, h)
model.put('#1', bleed(hart, hcov), 0, 0)
hl, ht = round(hl * 4) / 4, round(ht * 4) / 4
model.gem('heart', w, h, (0, 0), hl, ht)

# ---- loose shards, also glowing ------------------------------------------
SHARDS = [(56, 276, 140, 422), (128, 446, 198, 574), (722, 212, 760, 280), (706, 400, 776, 518)]
for i, region in enumerate(SHARDS):
    colour, mask = cut(rgb, paint, region)
    uw, uh = (max(3, round((region[k + 2] - region[k]) / SCALE * D)) for k in (0, 1))
    piece, pc = sample(colour, mask, uw, uh)
    at = (16 + (i % 2) * 8, (i // 2) * 14)
    model.put('#1', bleed(piece, pc), *at)
    model.relief(f'shard_{i}', pc >= 0.5, 0.3, at, 8 + (region[0] - 438) / SCALE, TOP - (region[1] - HY) / SCALE, '#1', True, cell=1)

# ---- pommel, from the whole staff on the sheet ---------------------------
PW, PH = 4, 6
px = (938 + 1030) / 2
ps = 169 / 5.5
region = (int(px - PW / 2 * ps), 828, int(px + PW / 2 * ps), int(828 + PH * ps))
colour, mask = cut(rgb, paint, region)
pommel, pcov = sample(colour, mask, PW * D, PH * D)
model.put('#0', bleed(pommel, pcov), 48, 0)
pgrid = cells(pcov)
POMMEL_TOP = -10
model.relief('pommel', pgrid, 0.55, (48, 0), 8 - PW / 2, POMMEL_TOP)
model.relief('pommel_in', shrink(pgrid), 0.95, (48, 0), 8 - PW / 2, POMMEL_TOP)

# ---- shaft ---------------------------------------------------------------
SHAFT_LOW, SHAFT_HIGH = -11, 11
length = (SHAFT_HIGH - SHAFT_LOW) * D
wood = np.zeros((length, 4 * D, 3))
ribbon = np.zeros((length, 4 * D, 4))
COLUMNS = [NAVY[2], NAVY[1], NAVY[1], NAVY[0]]
TURN = 20                        # texels of length per turn
BANDS = [ICE[4], ICE[3], ICE[3], ICE[2], ICE[1], ICE[0]]
for v in range(length):
    for u in range(4 * D):
        wood[v, u] = COLUMNS[u % D]
        t = (v + u * TURN / (4 * D)) % TURN
        if t < len(BANDS):
            c = np.array(BANDS[int(t)], float)
            # facets: each half of a face catches the light differently
            ribbon[v, u, :3] = np.clip(c * (1.06 if u % D < D // 2 else 0.9), 0, 255)
            ribbon[v, u, 3] = 255
        elif t < len(BANDS) + 2:
            wood[v, u] = NAVY[0]     # shadow under the ribbon
model.put('#0', wood, 64, 0)
model.put('#0', ribbon, 84, 0)
model.column('shaft', 64, SHAFT_LOW, SHAFT_HIGH)
model.column('shaft_ice', 84, SHAFT_LOW, SHAFT_HIGH, 0.2)

# ---- write ---------------------------------------------------------------
model.write({
    'thirdperson_righthand': {'translation': [0, 3, 1.25]},
    'thirdperson_lefthand': {'translation': [0, 3, 1.25]},
    'firstperson_righthand': {'translation': [1.5, 0, -2.75]},
    'firstperson_lefthand': {'translation': [1.5, 0, -2.75]},
    'ground': {'translation': [0, 9.5, 0], 'scale': [0.5, 0.5, 0.5]},
    'gui': {'rotation': [-13, 128, 65], 'translation': [0.75, 0.5, 0], 'scale': [0.7, 0.7, 0.7]},
    'fixed': {'translation': [0, 1.75, -0.75], 'scale': [0.55, 0.55, 0.55]},
}, 'Expedition Guild: Stellar Frontier, generated by scripts/art/build_frost_staff.py')
