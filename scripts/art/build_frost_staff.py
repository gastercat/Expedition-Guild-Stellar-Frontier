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

How it is made:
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
import json, sys
import numpy as np
from PIL import Image

NAME = 'ice_dragonsteel_staff'
MODELS = 'kubejs/assets/egsf/models/item'
TEXTURES = 'kubejs/assets/egsf/textures/item'
D = 4            # texels per model unit
CELL = 2         # texels per box grid cell (half a unit)
SHEET = 128
GAMMA = 0.82
CORE = 32        # one frame of the animated texture
NAVY = [(13, 22, 52), (22, 38, 84), (34, 58, 118), (50, 82, 152)]
ICE = [(38, 78, 160), (74, 130, 214), (120, 180, 242), (172, 218, 252), (232, 248, 255)]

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


def components(mask):
    """4-connected components as arrays of (y, x)."""
    seen = ~mask
    for sy, sx in zip(*np.nonzero(mask)):
        if seen[sy, sx]:
            continue
        seen[sy, sx] = True
        stack, found = [(sy, sx)], []
        while stack:
            y, x = stack.pop()
            found.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        yield np.array(found)


def cut(x0, y0, x1, y1, without=None, hole=2500):
    """RGB and filled mask of a region; highlights inside count as solid."""
    mask = (solid & (low < 232))[y0:y1, x0:x1].copy()
    if without is not None:
        mask &= ~without[y0:y1, x0:x1]
    for part in components(~mask):
        edge = (part == 0).any() or (part[:, 0] == y1 - y0 - 1).any() or (part[:, 1] == x1 - x0 - 1).any()
        if not edge and len(part) < hole:
            mask[part[:, 0], part[:, 1]] = True
    return rgb[y0:y1, x0:x1], mask


def sample(colour, mask, w, h):
    """Average the solid pixels into w x h texels; returns colour, coverage."""
    m = Image.fromarray((mask * 255).astype('uint8')).resize((w, h), Image.BOX)
    cover = np.array(m) / 255
    out = np.zeros((h, w, 3))
    for c in range(3):
        chan = Image.fromarray((colour[..., c] * mask).astype('float32'))
        out[..., c] = np.array(chan.resize((w, h), Image.BOX)) / np.maximum(cover, 0.01)
    # a little more contrast: averaging flattens the facets
    mean = out[cover > 0.5].mean(0)
    out = np.clip(mean + (out - mean) * 1.12, 0, 255)
    # the game shades item faces, so lift the dark half a little
    return 255 * (out / 255) ** GAMMA, cover


def bleed(colour, cover):
    """Give uncovered texels the colour of their nearest covered one."""
    ys, xs = np.nonzero(cover > 0.35)
    out = colour.copy()
    for y, x in zip(*np.nonzero(cover <= 0.35)):
        k = np.argmin((ys - y) ** 2 + (xs - x) ** 2)
        out[y, x] = colour[ys[k], xs[k]]
    return out


# ---- texture sheets and boxes --------------------------------------------
sheet = np.zeros((SHEET, SHEET, 4), 'uint8')
core = np.zeros((CORE, CORE, 4), 'uint8')
elements = []
OPPOSITE = {'east': (1, 0), 'west': (-1, 0), 'up': (0, -1), 'down': (0, 1)}


def put(target, art, x, y):
    h, w = art.shape[:2]
    assert x + w <= target.shape[1] and y + h <= target.shape[0], 'texture sheet full'
    target[y:y + h, x:x + w, :3] = np.rint(art[..., :3])
    target[y:y + h, x:x + w, 3] = art[..., 3] if art.shape[2] == 4 else 255


def add(name, f, t, faces, glow=False):
    f, t = [round(float(v), 3) for v in f], [round(float(v), 3) for v in t]
    # Minecraft refuses the whole model if any value is outside -16..32
    # (missing-model cube in game, 2026-12-10).
    assert all(-16 <= v <= 32 for v in f + t), (name, f, t)
    e = {'name': name, 'from': f, 'to': t}
    if glow:
        e['forge_data'] = {'block_light': 15, 'sky_light': 15}
    e['faces'] = faces
    elements.append(e)


def face(tex, size, x0, y0, x1, y1):
    k = 16 / size
    return {'uv': [round(v * k, 4) for v in (x0, y0, x1, y1)], 'texture': tex}


def rectangles(mask):
    """Greedy split of a cell mask into rectangles (x0, y0, x1, y1)."""
    left = mask.copy()
    for y in range(mask.shape[0]):
        for x in range(mask.shape[1]):
            if not left[y, x]:
                continue
            x1 = x
            while x1 < mask.shape[1] and left[y, x1]:
                x1 += 1
            y1 = y + 1
            while y1 < mask.shape[0] and left[y1, x:x1].all():
                y1 += 1
            left[y:y1, x:x1] = False
            yield x, y, x1, y1


def relief(name, mask, half, at, left, top, tex='#0', size=SHEET, glow=False, cell=CELL):
    """Boxes for a cell mask, half units thick each way around z 8. at: the
    art's place on its sheet; left, top: the art's corner in the model."""
    h, w = mask.shape
    for i, (x0, y0, x1, y1) in enumerate(rectangles(mask)):
        u0, v0, u1, v1 = at[0] + x0 * cell, at[1] + y0 * cell, at[0] + x1 * cell, at[1] + y1 * cell
        faces = {'south': face(tex, size, u0, v0, u1, v1), 'north': face(tex, size, u1, v0, u0, v1)}
        strip = {'east': (u1 - 1, v0, u1, v1), 'west': (u0, v0, u0 + 1, v1),
                 'up': (u0, v0, u1, v0 + 1), 'down': (u0, v1 - 1, u1, v1)}
        for side, (dx, dy) in OPPOSITE.items():
            if dx:
                x = x1 if dx > 0 else x0 - 1
                open_ = x < 0 or x >= w or not mask[y0:y1, x].all()
            else:
                y = y1 if dy > 0 else y0 - 1
                open_ = y < 0 or y >= h or not mask[y, x0:x1].all()
            if open_:
                faces[side] = face(tex, size, *strip[side])
        s = cell / D
        add(f'{name}_{i}', [left + x0 * s, top - y1 * s, 8 - half], [left + x1 * s, top - y0 * s, 8 + half], faces, glow)


def cells(cover, share=0.5):
    h, w = cover.shape[0] // CELL, cover.shape[1] // CELL
    return cover[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean((1, 3)) >= share


def shrink(mask):
    p = np.pad(mask, 1)
    return mask & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


# ---- head: claws, crown and rings ----------------------------------------
TOP = 26                         # model y of the claw tips
SCALE = 55                       # sheet pixels per unit
HX, HY = 438 - 5.5 * SCALE, 62   # 11 x 16 units around the crown's middle
x0, y0 = int(HX), int(HY)
colour, mask = cut(x0, y0, x0 + 11 * SCALE, y0 + 16 * SCALE, without=heart_mask)
# only the big connected shape: no loose shards, no sparkles, and no shaft
keep = np.zeros_like(mask)
part = max(components(mask), key=len)
keep[part[:, 0], part[:, 1]] = True
keep[898 - y0:] = False
head, cover = sample(colour, keep, 11 * D, 16 * D)
put(sheet, bleed(head, cover), 0, 0)
grid = cells(cover)
left = 8 - 5.5
relief('head', grid, 0.55, (0, 0), left, TOP)
inner = shrink(grid)
relief('head_in', inner, 0.85, (0, 0), left, TOP)
# crown plate and rings are round, so they get real depth
row = np.arange(grid.shape[0])[:, None] * CELL / D
col = abs((np.arange(grid.shape[1])[None, :] + 0.5) * CELL / D - 5.5)
relief('crown', grid & (row >= 8.5) & (row < 12) & (col < 2), 1.5, (0, 0), left, TOP)
relief('crown_front', grid & (row >= 9) & (row < 11.5) & (col < 1), 1.8, (0, 0), left, TOP)
relief('ring', grid & (row >= 13) & (col < 1.5), 1.2, (0, 0), left, TOP)

# ---- heart: a glowing octahedron -----------------------------------------
cx, cy, hw, hh = HEART
hl, ht = 8 + (cx - hw - 438) / SCALE, TOP - (cy - hh - HY) / SCALE
w, h = 16, 24                    # texels: 4 x 6 units
box = (cx - hw, cy - hh, cx + hw, cy + hh)
heart = rgb[box[1]:box[3], box[0]:box[2]]
hart, hcov = sample(heart, heart_mask[box[1]:box[3], box[0]:box[2]], w, h)
put(core, bleed(hart, hcov), 0, 0)
hl, ht = round(hl * 4) / 4, round(ht * 4) / 4
for i in range(h // 2):
    mid = (i * 2 + 1) / h
    half = max(1, round(w / 2 * (1 - abs(2 * mid - 1))))
    u0, u1, v0, v1 = w // 2 - half, w // 2 + half, i * 2, i * 2 + 2
    depth = half / D * 0.6
    faces = {'south': face('#1', CORE, u0, v0, u1, v1), 'north': face('#1', CORE, u1, v0, u0, v1),
             'east': face('#1', CORE, u1 - 1, v0, u1, v1), 'west': face('#1', CORE, u0, v0, u0 + 1, v1),
             'up': face('#1', CORE, u0, v0, u1, v0 + 1), 'down': face('#1', CORE, u0, v1 - 1, u1, v1)}
    add(f'heart_{i}', [hl + u0 / D, ht - v1 / D, 8 - depth], [hl + u1 / D, ht - v0 / D, 8 + depth], faces, True)

# ---- loose shards, also glowing ------------------------------------------
SHARDS = [(56, 276, 140, 422), (128, 446, 198, 574), (722, 212, 760, 280), (706, 400, 776, 518)]
for i, region in enumerate(SHARDS):
    colour, mask = cut(*region)
    uw, uh = (max(3, round((region[k + 2] - region[k]) / SCALE * D)) for k in (0, 1))
    piece, pc = sample(colour, mask, uw, uh)
    at = (16 + (i % 2) * 8, (i // 2) * 14)
    put(core, bleed(piece, pc), *at)
    relief(f'shard_{i}', pc >= 0.5, 0.3, at, 8 + (region[0] - 438) / SCALE, TOP - (region[1] - HY) / SCALE, '#1', CORE, True, cell=1)

# ---- pommel, from the whole staff on the sheet ---------------------------
PW, PH = 4, 6
px = (938 + 1030) / 2
ps = 169 / 5.5
region = (int(px - PW / 2 * ps), 828, int(px + PW / 2 * ps), int(828 + PH * ps))
colour, mask = cut(*region)
pommel, pcov = sample(colour, mask, PW * D, PH * D)
put(sheet, bleed(pommel, pcov), 48, 0)
pgrid = cells(pcov)
POMMEL_TOP = -10
relief('pommel', pgrid, 0.55, (48, 0), 8 - PW / 2, POMMEL_TOP)
relief('pommel_in', shrink(pgrid), 0.95, (48, 0), 8 - PW / 2, POMMEL_TOP)

# ---- shaft ---------------------------------------------------------------
SHAFT_LOW, SHAFT_HIGH = -11, 11
length = (SHAFT_HIGH - SHAFT_LOW) * D
AROUND = ['south', 'east', 'north', 'west']   # left to right, seen from outside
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
put(sheet, wood, 64, 0)
put(sheet, ribbon, 84, 0)


def column(name, x, grow):
    faces = {s: face('#0', SHEET, x + i * D, 0, x + (i + 1) * D, length) for i, s in enumerate(AROUND)}
    add(name, [7.5 - grow, SHAFT_LOW, 7.5 - grow], [8.5 + grow, SHAFT_HIGH, 8.5 + grow], faces)


column('shaft', 64, 0)
column('shaft_ice', 84, 0.2)

# ---- write ---------------------------------------------------------------
frames = []
for lift in (0, 10, 22, 10):     # the heart breathes
    f = core.copy()
    f[..., :3] = np.clip(f[..., :3].astype(int) + (f[..., 3:] > 0) * lift, 0, 255)
    frames.append(f)
Image.fromarray(sheet).save(f'{TEXTURES}/{NAME}.png')
Image.fromarray(np.vstack(frames)).save(f'{TEXTURES}/{NAME}_core.png')
json.dump({'animation': {'frametime': 6, 'interpolate': True}}, open(f'{TEXTURES}/{NAME}_core.png.mcmeta', 'w'), indent=2)
model = {
    'credit': 'Expedition Guild: Stellar Frontier, generated by scripts/art/build_frost_staff.py',
    'texture_size': [SHEET, SHEET],
    'textures': {'0': f'egsf:item/{NAME}', '1': f'egsf:item/{NAME}_core', 'particle': f'egsf:item/{NAME}'},
    'elements': elements,
    'display': {
        'thirdperson_righthand': {'translation': [0, 3, 1.25]},
        'thirdperson_lefthand': {'translation': [0, 3, 1.25]},
        'firstperson_righthand': {'translation': [1.5, 0, -2.75]},
        'firstperson_lefthand': {'translation': [1.5, 0, -2.75]},
        'ground': {'translation': [0, 9.5, 0], 'scale': [0.5, 0.5, 0.5]},
        'gui': {'rotation': [-13, 128, 65], 'translation': [0.75, 0.5, 0], 'scale': [0.7, 0.7, 0.7]},
        'fixed': {'translation': [0, 1.75, -0.75], 'scale': [0.55, 0.55, 0.55]},
    },
}
json.dump(model, open(f'{MODELS}/{NAME}_model.json', 'w'), separators=(',', ':'))
print('elements', len(elements), 'faces', sum(len(e['faces']) for e in elements))
