"""Build the item models of 蒼雷天威 · 雷弦 (the Gunner's Ch6 bow).

The bow is iceandfire:dragonbone_bow with EgGear:"thunder_bow" and
CustomModelData 1. Concept by GPT for the Project Maintainer (2026-12-10):
storm-navy limbs with dragon scales and lightning, a violet thunder crystal
at the grip, a string of white diamond beads, tips flaring past the string.

The pull has steps, like Celestisynth's Rainfall Serenity (Project
Maintainer, 2026-12-10): vanilla's `pulling` / `pull` predicates pick one of
four models. Each step pulls the string into a deeper V, bends the limbs a
little and grows the lightning; at full draw the string, arcs and crystal
flare white.

How it is drawn: the bow is a 32 x 32 grid of half-unit pixels, laid out
diagonally like vanilla's bow texture (and Ice and Fire's), so the dragonbone
bow's hand transforms still fit. Each pixel has a colour and a thickness;
runs of equal pixels in a row become one cube. All faces sample one texel of
a small palette texture. Shapes are worked out in "front view" coordinates
(x toward the pull, y along the string, in pixels, origin at the bow's
centre) and rotated 45 degrees onto the grid.

All files are generated; do not edit the output by hand.

    python3 -I scripts/art/build_thunder_bow.py [<preview dir>]
"""
import json, math, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'kubejs/assets'
OUT_MODELS = ASSETS / 'egsf/models/item'
OUT_TEX = ASSETS / 'egsf/textures/item/thunder_bow.png'
OUT_OVERRIDE = ASSETS / 'iceandfire/models/item/dragonbone_bow.json'
CMD = 1
GRID = 32
STATES = ['thunder_bow', 'thunder_bow_pulling_0', 'thunder_bow_pulling_1', 'thunder_bow_pulling_2']
DRAW = [0.0, 3.5, 6.5, 9.5]       # how far the string's middle is pulled, in pixels
BEND = [0.0, 0.6, 1.2, 1.8]       # how far the tips bend toward the grip

NAVY = ['#0E1024', '#161A35', '#1F2547', '#2A3160', '#363E78']
SCALE = ['#2A5D9A', '#3F8ACC']
BOLT = ['#5CE1FF', '#B8F4FF', '#F2FBFF']
CRYSTAL = ['#3A1F86', '#7A4DFF', '#A98BFF', '#E6DBFF', '#FFFFFF']
MOUNT = ['#2B2F45', '#4A4F6B', '#7A809E']
STRING = ['#8FB8FF', '#D8ECFF', '#F2FBFF']
ARROW = ['#3A3550', '#6E6890', '#5CE1FF', '#7A4DFF']

# thickness in model units (z), centred on z = 8
# About 0.6 of the first version, which looked too heavy at 2x in hand
# (Project Maintainer, in game, 2026-12-10: thinner, but not too thin).
DEPTH = {'limb': 0.6, 'scale': 0.6, 'bolt': 0.9, 'mount': 0.9, 'crystal': 1.25,
         'arc': 0.6, 'string': 0.3, 'arrow': 0.3}

# How much bigger than the dragonbone bow it is in hand, on the ground and in
# a frame. 1.0 was too small next to Rainfall Serenity (Project Maintainer, in
# game, 2026-12-10). The hotbar icon stays 1.0.
HAND_SIZE = 2.0
# The crystal's centre in model units from the model's centre: front-view
# (CX, 0) = (-7, 0) pixels, turned 45 degrees onto the grid, half a unit a
# pixel (see front()). Kept in step with CX by an assert in main().
GRIP = (-7 / math.sqrt(2) * 0.5, 7 / math.sqrt(2) * 0.5, 0.0)
WORLD_SIZE = 1.5


def scaled(scale, k):
    return [round(v * k, 3) for v in scale]


def keep_grip(t, rotation, scale_from, scale_to):
    """Translation that keeps the grip where it was when the scale changes.

    Minecraft places a vertex v (model units from the centre) at
    t + R(s v), R = rotationXYZ in degrees (ItemTransform). The crystal sits
    GRIP units from the centre, so growing the model would carry the grip out
    of the hand; move t back by R(grip) times the change in scale.
    """
    rx, ry, rz = (math.radians(a) for a in rotation)
    def rot_x(v):
        return (v[0], v[1] * math.cos(rx) - v[2] * math.sin(rx), v[1] * math.sin(rx) + v[2] * math.cos(rx))
    def rot_y(v):
        return (v[0] * math.cos(ry) + v[2] * math.sin(ry), v[1], -v[0] * math.sin(ry) + v[2] * math.cos(ry))
    def rot_z(v):
        return (v[0] * math.cos(rz) - v[1] * math.sin(rz), v[0] * math.sin(rz) + v[1] * math.cos(rz), v[2])
    g = rot_x(rot_y(rot_z(GRIP)))   # rotationXYZ = Rx * Ry * Rz
    return [round(t[k] - g[k] * (scale_to[k] - scale_from[k]), 3) for k in range(3)]


def hand(rotation, translation, scale_from, k):
    scale_to = scaled(scale_from, k)
    return {'rotation': rotation, 'translation': keep_grip(translation, rotation, scale_from, scale_to), 'scale': scale_to}


# Ice and Fire's dragonbone_bow.json hand transforms (vanilla's bow, with its
# 2D texture stretched), plus vanilla item/generated's ground, head and fixed.
DISPLAY = {
    'thirdperson_righthand': hand([-80, 260, -40], [-1, -2, 2.5], [1.0, 1.0, 1.0], HAND_SIZE),
    'thirdperson_lefthand': hand([-80, -280, 40], [-1, -2, 2.5], [1.0, 1.0, 1.0], HAND_SIZE),
    'firstperson_righthand': hand([0, -90, 25], [1.13, 3.2, 1.13], [0.68, 0.68, 0.68], HAND_SIZE),
    'firstperson_lefthand': hand([0, 90, -25], [1.13, 3.2, 1.13], [0.68, 0.68, 0.68], HAND_SIZE),
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': scaled([0.5, 0.5, 0.5], WORLD_SIZE)},
    'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
    'fixed': {'rotation': [0, 180, 0], 'translation': [0, 0, 0], 'scale': scaled([1, 1, 1], WORLD_SIZE)},
    'gui': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]},
}

# While drawing, the bow lies flat in the hand like Rainfall Serenity's
# (Project Maintainer, 2026-12-10): the three pulling models roll it this
# many degrees about the arrow's line. The grip lies on that line, so it
# stays in the hand. The arms' pose is a playerAnimator animation
# (kubejs/client_scripts/eg_thunder_bow_aim.js).
FLAT_ROLL = 90.0
ARROW_AXIS = (1 / math.sqrt(2), -1 / math.sqrt(2), 0.0)   # the pull, in model x/y


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mat_xyz(rotation):
    """rotationXYZ in degrees = Rx * Ry * Rz (ItemTransform)."""
    x, y, z = (math.radians(a) for a in rotation)
    rx = [[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]
    ry = [[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]
    rz = [[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]
    return mat_mul(mat_mul(rx, ry), rz)


def euler_xyz(m):
    y = math.asin(max(-1.0, min(1.0, m[0][2])))
    x = math.atan2(-m[1][2], m[2][2])
    z = math.atan2(-m[0][1], m[0][0])
    return [round(math.degrees(a), 3) for a in (x, y, z)]


def axis_angle(axis, degrees):
    ux, uy, uz = axis
    c, s, t = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)), 1 - math.cos(math.radians(degrees))
    return [[t * ux * ux + c, t * ux * uy - s * uz, t * ux * uz + s * uy],
            [t * ux * uy + s * uz, t * uy * uy + c, t * uy * uz - s * ux],
            [t * ux * uz - s * uy, t * uy * uz + s * ux, t * uz * uz + c]]


def rolled(entry, degrees):
    """The same hand transform with the model first rolled about the arrow."""
    m = mat_mul(mat_xyz(entry['rotation']), axis_angle(ARROW_AXIS, degrees))
    return {**entry, 'rotation': euler_xyz(m)}


HANDS = ('thirdperson_righthand', 'thirdperson_lefthand', 'firstperson_righthand', 'firstperson_lefthand')
DISPLAY_DRAWN = {k: (rolled(v, FLAT_ROLL) if k in HANDS else v) for k, v in DISPLAY.items()}

HALF_LEN = 17.0
GRIP_X = -6.5    # the grip's distance behind the string's line
CX = GRIP_X - 0.5  # crystal centre
ARROW_LEN = 18.0   # tip to centre along the string, in pixels


def limb_x(y, step):
    """Centre line of the limbs: the grip at x = -9, curving out to the tips,
    which flare past the string toward the pull."""
    t = min(abs(y) / HALF_LEN, 1.0)
    x = GRIP_X * math.cos(t * math.pi / 2) - BEND[step] * t * t
    if t > 0.8:
        x += 8.0 * (t - 0.8)
    return x


def limb_half_width(y):
    t = min(abs(y) / HALF_LEN, 1.0)
    # thin by the grip, widest at mid-limb, tapering to the tips
    # (Project Maintainer, 2026-12-10: the limbs near the middle thinner)
    return 1.2 + 1.5 * math.sin(math.pi * min(t / 0.9, 1.0)) ** 1.5 * (1.0 - 0.3 * t)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy)), t


def polyline_dist(px, py, pts):
    return min(seg_dist(px, py, *pts[i], *pts[i + 1])[0] for i in range(len(pts) - 1))


def arcs(step):
    """Zigzag lightning from the crystal toward the string; longer and more
    of them as the bow is drawn."""
    rays = [(-50, 3), (50, 3), (-150, 2), (150, 2), (-20, 3), (20, 3)]
    count = [2, 2, 4, 6][step]
    grow = [0.0, 0.5, 1.0, 2.0][step]
    out = []
    for k, (deg, length) in enumerate(rays[:count]):
        a = math.radians(deg)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        n = 4
        pts = [(CX + 2.6 * ux, 2.6 * uy)]
        for i in range(1, n + 1):
            d = 2.6 + (length + grow) * i / n
            w = (0.7 if i % 2 else -0.7) * (0.0 if i == n else 1.0)
            pts.append((CX + d * ux + w * nx, d * uy + w * ny))
        out.append(pts)
    return out


def pixel(px, py, step):
    """Return (part, colour) of the pixel at front-view (px, py), or None."""
    full = step == 3
    draw = DRAW[step]
    # string anchors at 80 % of the limb, on its inner edge
    ay = 0.8 * HALF_LEN
    ax = limb_x(ay, step) + limb_half_width(ay) * 0.5
    apex = (ax + draw, 0.0)

    # crystal at the grip
    cd = abs(px - CX) + abs(py)
    if cd <= 2.6:
        shade = CRYSTAL[4] if cd < 0.7 else CRYSTAL[3] if cd < 1.3 else CRYSTAL[2] if cd < 1.9 else CRYSTAL[1]
        if full and cd >= 0.8:
            shade = CRYSTAL[min(4, CRYSTAL.index(shade) + 1)]
        return 'crystal', shade
    # lightning arcs around the crystal
    for pts in arcs(step):
        if polyline_dist(px, py, pts) <= 0.45:
            return 'arc', BOLT[2] if full else BOLT[0]
    # arrow (while drawing)
    if step > 0 and abs(py) <= 0.5 and apex[0] - ARROW_LEN <= px <= apex[0]:
        if px < apex[0] - ARROW_LEN + 2.5:
            return 'arrow', ARROW[2]
        if px > apex[0] - 2.5:
            return 'arrow', ARROW[3]
        return 'arrow', ARROW[1] if int(px) % 3 else ARROW[0]
    # arrowhead wings
    if step > 0 and apex[0] - ARROW_LEN + 0.5 <= px <= apex[0] - ARROW_LEN + 2.5 and abs(py) <= 1.5 and abs(py) <= (px - (apex[0] - ARROW_LEN)):
        return 'arrow', ARROW[2]
    # string: beads every 2 px along tip-apex-tip
    for sy in (ay, -ay):
        d, t = seg_dist(px, py, ax, sy, *apex)
        if d <= 0.5:
            along = t * math.hypot(apex[0] - ax, sy)
            if int(round(along)) % 2 == 0:
                return 'string', STRING[2] if full else STRING[1]
            return 'string', STRING[1] if full else STRING[0]
    # grip mount around the crystal
    if abs(py) <= 3.8 and CX - 3.0 <= px <= CX + 2.0:
        if abs(py) <= 3.0 and CX - 2.4 <= px <= CX + 1.4:
            return 'mount', MOUNT[2] if (int(round(px)) + int(round(py))) % 4 == 0 else MOUNT[1]
        return 'mount', MOUNT[0]
    # limbs
    if abs(py) <= HALF_LEN + 0.5:
        xc = limb_x(py, step)
        hw = limb_half_width(py)
        off = px - xc
        if abs(off) <= hw:
            t = abs(py) / HALF_LEN
            # a lightning streak running along each limb
            streak = xc + 0.5 * hw * math.sin(t * 9.0 + (0.6 if py > 0 else 2.2))
            if 0.18 < t < 0.97 and abs(px - streak) <= 0.45:
                return 'bolt', BOLT[1] if full else BOLT[0]
            # scales: a diamond lattice on the inner half
            if off > -0.2 and (int(round(py)) + int(round(px))) % 3 == 0:
                return 'scale', SCALE[1] if (int(round(py)) // 3) % 2 else SCALE[0]
            k = int((off + hw) / (2 * hw) * 4.999)
            return 'limb', NAVY[min(4, k)]
    return None


def front(i, j):
    """Grid pixel centre (i right, j down) to front-view coordinates."""
    u, v = i - (GRID - 1) / 2, j - (GRID - 1) / 2
    # the pull points to the bottom right, the string runs bottom-left to top-right
    return (u + v) / math.sqrt(2), (u - v) / math.sqrt(2)


def render(step):
    grid = {}
    for j in range(GRID):
        for i in range(GRID):
            got = pixel(*front(i, j), step)
            if got:
                grid[(i, j)] = got
    return grid


def palette():
    cols = []
    for group in (NAVY, SCALE, BOLT, CRYSTAL, MOUNT, STRING, ARROW):
        for c in group:
            if c not in cols:
                cols.append(c)
    assert len(cols) <= 256
    return cols


def hexrgb(c):
    return tuple(int(c[k:k + 2], 16) for k in (1, 3, 5))


def build_model(grid, cols):
    elements = []
    for j in range(GRID):
        i = 0
        while i < GRID:
            if (i, j) not in grid:
                i += 1
                continue
            part, col = grid[(i, j)]
            run = 1
            while (i + run, j) in grid and grid[(i + run, j)] == (part, col):
                run += 1
            k = cols.index(col)
            u, v = k % 16, k // 16
            face = {'uv': [u, v, u + 1, v + 1], 'texture': '#bow'}
            half = DEPTH[part] / 2
            elements.append({
                'from': [i * 0.5, 16 - (j + 1) * 0.5, 8 - half],
                'to': [(i + run) * 0.5, 16 - j * 0.5, 8 + half],
                'faces': {f: dict(face) for f in ('north', 'south', 'east', 'west', 'up', 'down')},
            })
            i += run
    return elements


def write_texture(cols):
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for k, c in enumerate(cols):
        img.putpixel((k % 16, k // 16), hexrgb(c) + (255,))
    OUT_TEX.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_TEX)


def preview(grids, out_dir, cols):
    """Each state at 12x: diagonal as in the hotbar, and turned upright like
    the concept art."""
    cell = 12
    tiles = []
    for grid in grids:
        img = Image.new('RGB', (GRID * cell, GRID * cell), 'white')
        for (i, j), (_, c) in grid.items():
            for y in range(cell):
                for x in range(cell):
                    img.putpixel((i * cell + x, j * cell + y), hexrgb(c))
        tiles.append(img)
    upright = [t.rotate(45, resample=Image.NEAREST, expand=True, fillcolor='white') for t in tiles]
    w = sum(t.width for t in tiles)
    sheet = Image.new('RGB', (max(w, sum(u.width for u in upright)), tiles[0].height + upright[0].height), 'white')
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0)); x += t.width
    x = 0
    for u in upright:
        sheet.paste(u, (x, tiles[0].height)); x += u.width
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet.save(out_dir / 'thunder_bow_states.png')
    print('preview', out_dir / 'thunder_bow_states.png')


# Ice and Fire's own transforms, kept for the plain dragonbone bow.
IAF_DISPLAY = {
    'thirdperson_righthand': {'rotation': [-80, 260, -40], 'translation': [-1, -2, 2.5], 'scale': [1.2, 0.9, 1.2]},
    'thirdperson_lefthand': {'rotation': [-80, -280, 40], 'translation': [-1, -2, 2.5], 'scale': [1.2, 0.9, 1.2]},
    'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.88, 0.68, 0.88]},
    'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.88, 0.68, 0.88]},
}


def write_override():
    """Ice and Fire's own model, with our CustomModelData branch after its
    overrides (the last match wins)."""
    model = {
        'parent': 'item/generated',
        'textures': {'layer0': 'iceandfire:item/dragonbone_bow'},
        'display': IAF_DISPLAY,
        'overrides': [
            {'predicate': {'pulling': 1}, 'model': 'iceandfire:item/dragonbone_bow_pulling_0'},
            {'predicate': {'pulling': 1, 'pull': 0.65}, 'model': 'iceandfire:item/dragonbone_bow_pulling_1'},
            {'predicate': {'pulling': 1, 'pull': 0.9}, 'model': 'iceandfire:item/dragonbone_bow_pulling_2'},
            {'predicate': {'custom_model_data': CMD}, 'model': 'egsf:item/thunder_bow'},
            {'predicate': {'custom_model_data': CMD, 'pulling': 1}, 'model': 'egsf:item/thunder_bow_pulling_0'},
            {'predicate': {'custom_model_data': CMD, 'pulling': 1, 'pull': 0.65}, 'model': 'egsf:item/thunder_bow_pulling_1'},
            {'predicate': {'custom_model_data': CMD, 'pulling': 1, 'pull': 0.9}, 'model': 'egsf:item/thunder_bow_pulling_2'},
        ],
    }
    OUT_OVERRIDE.parent.mkdir(parents=True, exist_ok=True)
    OUT_OVERRIDE.write_text(json.dumps(model, indent=2) + '\n', encoding='utf-8')


def main():
    assert abs(GRIP[0] - CX / math.sqrt(2) * 0.5) < 1e-9, 'GRIP is out of step with CX'
    # the grip must sit on the roll axis, or rolling would carry it out of the hand
    cross = GRIP[0] * ARROW_AXIS[1] - GRIP[1] * ARROW_AXIS[0]
    assert abs(cross) < 1e-9, 'the grip is off the arrow axis'
    for k in HANDS:   # euler_xyz must undo mat_xyz
        m = mat_xyz(DISPLAY[k]['rotation'])
        back = mat_xyz(euler_xyz(m))
        assert all(abs(m[i][j] - back[i][j]) < 1e-6 for i in range(3) for j in range(3)), k
    cols = palette()
    grids = [render(s) for s in range(4)]
    OUT_MODELS.mkdir(parents=True, exist_ok=True)
    for name, grid in zip(STATES, grids):
        model = {
            '__comment': 'Generated by scripts/art/build_thunder_bow.py; do not edit.',
            'gui_light': 'front',
            'textures': {'particle': 'egsf:item/thunder_bow', 'bow': 'egsf:item/thunder_bow'},
            'display': DISPLAY if name == STATES[0] else DISPLAY_DRAWN,
            'elements': build_model(grid, cols),
        }
        (OUT_MODELS / f'{name}.json').write_text(json.dumps(model, separators=(',', ':')) + '\n', encoding='utf-8')
        print(name, len(model['elements']), 'cubes')
    write_texture(cols)
    write_override()
    if len(sys.argv) > 1:
        preview(grids, Path(sys.argv[1]), cols)


if __name__ == '__main__':
    main()
