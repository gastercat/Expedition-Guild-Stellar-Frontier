"""Builds the Ch5 Arcanist staff 日冕聖裁 · 焚天 (egsf:corona_judgment).

Writes the block model (kubejs/assets/egsf/models/item/corona_judgment_model.json),
a static texture (#0) and a 4-frame animated texture for the sun, the flames
and the embers (#1, with its .mcmeta).

Usage, from the repo root (needs Pillow and numpy):
  python3 scripts/art/build_corona_staff.py <detail sheet>

Design: two GPT sheets from the Project Maintainer (2026-12-13), not in the
repo. The detail sheet (1536x1024, dark grey) has the head close up and the
shaft with its middle ornament and pommel; it is the one read here. The other
shows the whole staff from the front and the side, and gave the proportions,
the raised gold winding under the head and the ribbons hanging at the back.
It replaces the 23-box staff of 2026-12-08, at the standard of 凜冬
(weapon_model.py). The display transforms are unchanged, so it sits in the
hand as before.

Edit this file and re-run it; do not hand-edit the generated files."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from weapon_model import D, CELL, WeaponModel, bleed, cells, cut, sample, shrink

NAME = 'corona_judgment'
GOLD = [(112, 66, 18), (166, 100, 24), (222, 154, 46), (250, 200, 84), (255, 232, 160)]
BONE = [(196, 160, 112), (226, 200, 154), (250, 234, 196)]
RED = [(78, 14, 18), (116, 22, 26), (150, 32, 34)]
model = WeaponModel(NAME, core=64)

# ---- the sheet -----------------------------------------------------------
img = Image.open(sys.argv[1]).convert('RGB')
assert img.size == (1536, 1024), img.size
rgb = np.array(img).astype(int)
yy, xx = np.mgrid[:1024, :1536]
# The paper is a neutral dark grey; the darkest wood and cloth still lean red.
solid = (rgb.max(2) - rgb.min(2) > 34) | (rgb.min(2) > 110)

MID = 511                        # the staff's middle on the sheet
SCALE = 40                       # sheet pixels per unit
TOP, Y0 = 27, 178                # model y of the flame's tip, and its sheet row
W, H = 14, 17.5                  # units of the head
X0 = int(MID - W / 2 * SCALE)


def polygon(*points):
    m = Image.new('1', img.size)
    ImageDraw.Draw(m).polygon(points, fill=1)
    return np.array(m)


def box(x0, y0, x1, y1):
    return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)


def place(x, y):
    """Sheet pixel to model x, y, on the texel grid."""
    return round((8 + (x - MID) / SCALE) * D) / D, round((TOP - (y - Y0) / SCALE) * D) / D


# What glows, cut out by place: flame and gold share their colours.
SUN = (512, 447, 97, 100)        # centre x, y and half width, height
EMBERS = [(364, 208, 394, 238), (336, 264, 370, 296), (633, 217, 664, 248), (730, 309, 753, 332),
          (690, 336, 724, 371), (264, 336, 298, 370), (260, 549, 290, 578), (708, 549, 737, 578)]
sparks = np.zeros_like(solid)
for e in EMBERS:
    sparks |= box(*e)
star = polygon((511, 518), (530, 560), (584, 612), (528, 655), (511, 716), (494, 655), (436, 612), (492, 560))
sun = (abs(xx - SUN[0]) / SUN[2] + abs(yy - SUN[1]) / SUN[3] <= 1.3) & box(415, 347, 610, 548) & ~star
sun &= (rgb[..., 0] - rgb[..., 2] > 110) | (abs(xx - SUN[0]) + abs(yy - SUN[1]) < 90)
plume = polygon((440, 170), (625, 170), (625, 312), (588, 345), (556, 345), (556, 362), (462, 362), (462, 345), (440, 345)) & ~sun
left_fire = (box(228, 400, 334, 552) | box(300, 355, 350, 400)) & ~sparks
right_fire = box(692, 388, 780, 520) & ~sparks
glow = sun | plume | left_fire | right_fire | sparks | box(690, 370, 730, 392)

# ---- head: horns, collar, star and ribbons -------------------------------
region = (X0, Y0, X0 + int(W * SCALE), Y0 + int(H * SCALE))
colour, mask = cut(rgb, solid & ~glow, region, hole=300)
head, cover = sample(colour, mask, int(W * D), int(H * D))
model.put('#0', bleed(head, cover), 0, 0)
grid = cells(cover)
left = 8 - W / 2
px = X0 + (np.arange(grid.shape[1])[None, :] + 0.5) * CELL * SCALE / D   # sheet x, y of each cell
py = Y0 + (np.arange(grid.shape[0])[:, None] + 0.5) * CELL * SCALE / D
cloth = grid & (py > 598) & (abs(px - MID) > 88)
body = grid & ~cloth
model.relief('head', body, 0.6, (0, 0), left, TOP)
model.relief('head_in', shrink(body), 0.95, (0, 0), left, TOP)
model.relief('collar', body & (py > 640) & (py < 778) & (abs(px - MID) < 62), 1.4, (0, 0), left, TOP)
model.relief('neck', body & (py >= 778) & (abs(px - MID) < 45), 1.0, (0, 0), left, TOP)
model.relief('star', body & (abs(px - MID) / 72 + abs(py - 612) / 100 <= 1), 1.8, (0, 0), left, TOP)
model.relief('star_gem', body & (abs(px - MID) / 30 + abs(py - 610) / 46 <= 1), 2.05, (0, 0), left, TOP)
# the ribbons hang at the back, as on the side view
model.relief('ribbon', cloth, 0.4, (0, 0), left, TOP, z=7.3)

# ---- sun, flames and embers: all glowing ---------------------------------
w, h = 20, 20
area = (SUN[0] - 100, SUN[1] - 100, SUN[0] + 100, SUN[1] + 100)
art, cov = sample(*cut(rgb, sun, area, hole=0), w, h, gamma=0.95)
model.put('#1', bleed(art, cov), 0, 0)
model.gem('sun', w, h, (0, 0), *place(area[0], area[1]), swell=1.3)
FIRES = [('plume', plume, (441, 178, 631, 368), (20, 0), 0.5, 7.75),
         ('fire_l', left_fire, (230, 355, 350, 555), (40, 0), 0.4, 8),
         ('fire_r', right_fire, (690, 388, 780, 528), (0, 20), 0.4, 8)]
for name, part, area, at, half, z in FIRES:
    uw, uh = (round((area[k + 2] - area[k]) / SCALE * D) for k in (0, 1))
    art, cov = sample(*cut(rgb, solid & part, area, hole=0), uw, uh, gamma=0.95)
    model.put('#1', bleed(art, cov), *at)
    x, y = place(area[0], area[1])
    if name == 'plume':
        y -= 0.75                # into the sun: its rounded top leaves a gap otherwise
    model.relief(name, cells(cov), half, at, x, y, '#1', True, z=z)
for i, e in enumerate(EMBERS):
    cx, cy = (e[0] + e[2]) / 2, (e[1] + e[3]) / 2
    n = 3 if e[2] - e[0] > 26 else 2
    art, cov = sample(*cut(rgb, np.ones_like(solid), e), n, n, gamma=0.95)
    at = (12 + i * 4, 24)
    model.put('#1', art, *at)
    x, y = place(cx, cy)
    s = n / D / 2
    model.relief(f'ember_{i}', np.ones((n, n), bool), s, at, x - s, y + s, '#1', True, cell=1, z=8 + (-1.5, 1.25, 1, -1, 1.5, -1.25, 1.25, -1.5)[i])

# ---- middle ornament and pommel, from the shaft on the sheet -------------
PX = 1113                        # the shaft's middle
PW, PH = 3.5, 5
PS = 128 / PW                    # sheet pixels per unit, larger than the head's: the concept's own ratio
for name, top, model_top, at, clean in (('mid', 401, 2.5, (104, 0), box(1049, 418, 1177, 580)),
                                        ('pommel', 796, -10.5, (104, 24), box(1049, 796, 1177, 980))):
    area = (PX - 64, top, PX + 64, int(top + PH * PS))
    art, cov = sample(*cut(rgb, solid & clean, area, hole=300), int(PW * D), int(PH * D))
    model.put('#0', bleed(art, cov), *at)
    pgrid = cells(cov)
    pl = 8 - PW / 2
    model.relief(name, pgrid, 0.55, at, pl, model_top)
    col = abs((np.arange(pgrid.shape[1])[None, :] + 0.5) * CELL / D - PW / 2)
    model.relief(f'{name}_in', pgrid & (col < 1.1), 1.0, at, pl, model_top)
    model.relief(f'{name}_gem', shrink(pgrid) & (col < 0.5), 1.25, at, pl, model_top)

# ---- shaft: painted cloth over bone, with a raised gold winding on top ---
LOW, HIGH = -11, 12
length = (HIGH - LOW) * D
TURN = 20                        # texels of length per turn, two strips of cloth
WOUND = 10 * D                   # how far down the gold winding goes
wood = np.zeros((length, 4 * D, 3))
gold = np.zeros((length, 4 * D, 4))
for v in range(length):
    for u in range(4 * D):
        t = v + u * TURN / (4 * D)
        side = u % D
        light = 1.04 if side < 2 else 0.9 if side == 2 else 0.8
        s = t % (TURN / 2)
        pick = RED[2] if s < 1 else RED[1] if s < 4 else RED[0] if s < 5 else BONE[2] if s < 8.5 else BONE[1]
        wood[v, u] = np.clip(np.array(pick, float) * light, 0, 255)
        g = (t - 13) % TURN
        if v < WOUND and g < 4:
            gold[v, u, :3] = np.clip(np.array(GOLD[(4, 3, 2, 1)[int(g)]], float) * light, 0, 255)
            gold[v, u, 3] = 255
model.put('#0', wood, 64, 0)
model.put('#0', gold, 84, 0)
model.column('shaft', 64, LOW, HIGH)
model.column('shaft_gold', 84, LOW, HIGH, 0.2)

# ---- write ---------------------------------------------------------------
model.write({
    'thirdperson_righthand': {'translation': [0, 3, 1.25]},
    'thirdperson_lefthand': {'translation': [0, 3, 1.25]},
    'firstperson_righthand': {'translation': [1.5, 0, -2.75]},
    'firstperson_lefthand': {'translation': [1.5, 0, -2.75]},
    'ground': {'translation': [0, 9.5, 0], 'scale': [0.5, 0.5, 0.5]},
    'gui': {'rotation': [-13, 128, 65], 'translation': [0.75, 0.5, 0], 'scale': [0.7, 0.7, 0.7]},
    'fixed': {'translation': [0, 1.75, -0.75], 'scale': [0.55, 0.55, 0.55]},
}, 'Expedition Guild: Stellar Frontier, generated by scripts/art/build_corona_staff.py')
