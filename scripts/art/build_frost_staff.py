"""Builds the Ch6 Arcanist staff 霜淵聖諭 · 凜冬 (egsf:ice_dragonsteel_staff).

Writes the block model (kubejs/assets/egsf/models/item/ice_dragonsteel_staff_model.json),
a static 64x64 texture (#0), a 4-frame animated 16x16 core/shard texture (#1)
with its .mcmeta, and a front/side preview render.

Usage, from the repo root:
  python3 -I scripts/art/build_frost_staff.py <preview dir>

Shape from a GPT concept image the Project Maintainer approved (2026-12-10):
a dark navy 1x1 shaft wound with a pale ice spiral, a ringed spike pommel with
a small gem, a spiked crown with a gem, two stepped ice-dragonsteel claws per
side holding a tall diamond ice dragon heart, and loose ice shards beside it.
Built the same way as scripts/art/build_corona_staff.py (the Ch5 staff it
replaces), and with the same display transforms, so it sits in the hand like
the other staves. Element rotations follow the Minecraft model rule
(right-handed, counter-clockwise seen from +z, multiples of 22.5 degrees);
the preview uses the same rule. Edit this file and re-run it; do not
hand-edit the generated files."""
import json, math, os, sys
from PIL import Image

PREVIEW = sys.argv[1] if len(sys.argv) > 1 else '.'
NAME = 'ice_dragonsteel_staff'
MODELS = 'kubejs/assets/egsf/models/item'
TEXTURES = 'kubejs/assets/egsf/textures/item'
SHEET = 64
PX = 1  # texels per model unit

PAL = {
    'navy':  [(10,26,51),(22,44,92),(34,66,130),(52,92,160)],     # 夜藍 #0A1A33 to 深冰藍
    'steel': [(47,125,209),(70,160,230),(95,211,255),(170,232,255)],  # 深冰藍 #2F7DD1, 冰龍鋼藍 #5FD3FF
    'frost': [(120,170,230),(170,214,250),(214,238,255),(242,251,255)],  # to 霜白 #F2FBFF
    'violet':[(70,70,170),(100,120,230),(122,156,255),(200,210,255)],    # #7A9CFF
}
OUTLINE = (10,26,51)

# ---- elements: name, from, to, material, rotation(optional) -------------
E = []
def box(name, f, t, mat, rot=None):
    E.append(dict(name=name, f=f, t=t, mat=mat, rot=rot))

Z45 = lambda cx, cy: {'angle': 45, 'axis': 'z', 'origin': [cx, cy, 8]}
# bottom: ice spike, gem housing, ring
box('pommel_tip',   [7.5,-16,7.5],[8.5,-14,8.5],'frost')
box('pommel_gem',   [7,-14,7],    [9,-12,9],    'steel_gem', Z45(8,-13))
box('pommel_ring',  [7,-12,7],    [9,-11,9],    'steel')
# shaft 1x1 with a painted ice spiral
box('shaft',        [7.5,-11,7.5],[8.5,13,8.5], 'shaft')
box('upper_ring',   [7,10,7],     [9,12,9],     'steel')
# crown: band, spiked plate with a gem, side spikes
box('neck_band',    [7,12,7],     [9,13,9],     'steel')
box('crown',        [5.5,13,6.5], [10.5,16,9.5],'steel_gem')
box('crown_spike_l',[4,14,7.5],   [5.5,15,8.5], 'steel', {'angle':22.5,'axis':'z','origin':[5.5,14.5,8]})
box('crown_spike_r',[10.5,14,7.5],[12,15,8.5],  'steel', {'angle':-22.5,'axis':'z','origin':[10.5,14.5,8]})
box('crown_tip',    [7.5,16,7.5], [8.5,17,8.5], 'steel')
# claws: two per side, stepped, curling out then in over the heart
box('claw_l1',      [4,16,7.5],   [6,18,8.5],   'steel')
box('claw_l2',      [3,18,7.5],   [5,22,8.5],   'steel')
box('claw_l3',      [4,22,7.5],   [6,24,8.5],   'frost')
box('claw_l4',      [6,24,7.5],   [7,25,8.5],   'frost')
box('claw_li',      [6,17,7],     [7,20,7.5],   'navy')
box('claw_r1',      [10,16,7.5],  [12,18,8.5],  'steel')
box('claw_r2',      [11,18,7.5],  [13,22,8.5],  'steel')
box('claw_r3',      [10,22,7.5],  [12,24,8.5],  'frost')
box('claw_r4',      [9,24,7.5],   [10,25,8.5],  'frost')
box('claw_ri',      [9,17,7],     [10,20,7.5],  'navy')
# the ice dragon heart (animated texture #1): a diamond made of a cube turned
# 45 degrees, with a tip above and below to stretch it
box('heart',        [6,18,7],     [10,22,9],    'CORE', Z45(8,20))
box('heart_top',    [7.5,22.5,7.5],[8.5,24.5,8.5],'SHARD')
box('heart_bottom', [7.5,16.5,7.5],[8.5,17.5,8.5],'SHARD')
# loose shards, turned 45 degrees
box('shard_l',      [1,19,7.5],   [2,21,8.5],   'SHARD', Z45(1.5,20))
box('shard_l2',     [2,15,7.5],   [3,16,8.5],   'SHARD', Z45(2.5,15.5))
box('shard_r',      [14,20,7.5],  [15,22,8.5],  'SHARD', Z45(14.5,21))
box('shard_r2',     [13,16,7.5],  [14,17,8.5],  'SHARD', Z45(13.5,16.5))

# Minecraft refuses the whole model if any from/to is outside -16..32
# (BlockElement$Deserializer: "'from' specifier exceeds the allowed
# boundaries"); the first build had the pommel tip at y -17 and the staff
# showed as the missing-model cube in game (2026-12-10).
for e in E:
    for v in e['f'] + e['t']:
        assert -16 <= v <= 32, f"{e['name']} is outside -16..32: {e['f']} {e['t']}"

# ---- static texture painting --------------------------------------------
sheet = Image.new('RGBA', (SHEET, SHEET), (0,0,0,0))
cursor = [0, 0, 0]  # x, y, row height

def alloc(w, h):
    w, h = max(1, w), max(1, h)
    if cursor[0] + w > SHEET:
        cursor[0] = 0; cursor[1] += cursor[2]; cursor[2] = 0
    x, y = cursor[0], cursor[1]
    cursor[0] += w; cursor[2] = max(cursor[2], h)
    assert y + h <= SHEET, 'texture sheet full'
    return x, y

def paint(mat, face, w, h, x0, y0):
    for v in range(h):
        for u in range(w):
            edge = u == 0 or v == 0 or u == w-1 or v == h-1
            if mat == 'shaft':
                fi = 'nesw'.index(face[0]) if face[0] in 'nesw' else 0
                k = (v + u + fi * 2) % 6
                if k == 0:
                    c = PAL['frost'][3]
                elif k == 1:
                    c = PAL['steel'][2]
                else:
                    c = PAL['navy'][2 if u == 0 else 1] if w > 1 else PAL['navy'][2]
            elif mat == 'steel_gem':
                c = PAL['steel'][1] if edge else PAL['steel'][2]
                if face in ('north','south') and abs(u - (w-1)/2) <= 0.5 and abs(v - (h-1)/2) <= 0.5:
                    c = PAL['violet'][3]
                elif face in ('north','south') and abs(u - (w-1)/2) + abs(v - (h-1)/2) <= 1.5 and w > 2:
                    c = PAL['violet'][1]
            else:
                p = PAL[mat]
                c = p[1] if edge else p[2]
                if not edge and (u + v) % 5 == 0:
                    c = p[3]
            sheet.putpixel((x0 + u, y0 + v), c if len(c) == 4 else c + (255,))

FACE_DIMS = {  # face -> (width axis, height axis)
    'north': (0, 1), 'south': (0, 1), 'east': (2, 1), 'west': (2, 1),
    'up': (0, 2), 'down': (0, 2),
}

model_elements = []
uvmap = {}
for e in E:
    size = [e['t'][i] - e['f'][i] for i in range(3)]
    faces = {}
    for face, (a, b) in FACE_DIMS.items():
        w, h = round(size[a] * PX), round(size[b] * PX)
        if e['mat'] in ('CORE', 'SHARD'):
            region = {'CORE': (0, 0), 'SHARD': (4, 0)}[e['mat']]
            w, h = min(w, 4 if e['mat'] == 'CORE' else 1), min(h, 4 if e['mat'] == 'CORE' else 2)
            uv = [region[0], region[1], region[0] + w, region[1] + h]
            faces[face] = {'uv': uv, 'texture': '#1'}
            uvmap[(e['name'], face)] = ('anim', uv)
            continue
        x, y = alloc(w, h)
        paint(e['mat'], face, w, h, x, y)
        uv = [x * 16 / SHEET, y * 16 / SHEET, (x + w) * 16 / SHEET, (y + h) * 16 / SHEET]
        faces[face] = {'uv': uv, 'texture': '#0'}
        uvmap[(e['name'], face)] = ('static', (x, y, w, h))
    el = {'name': e['name'], 'from': e['f'], 'to': e['t'], 'faces': faces}
    if e['rot']:
        el['rotation'] = e['rot']
    model_elements.append(el)

# ---- animated heart / shard texture (#1): 16x16, 4 frames ----------------
ICE = [(60,70,170),(122,156,255),(150,210,255),(214,238,255),(255,255,255)]
frames = []
for f in range(4):
    fr = Image.new('RGBA', (16, 16), (0,0,0,0))
    # heart 4x4 at (0,0): white core that pulses, violet rim
    for v in range(4):
        for u in range(4):
            d = abs(u - 1.5) + abs(v - 1.5)
            lvl = 4 if d <= 1 else 2 if d <= 2 else 1
            if d <= 1 and f in (1, 3) and (u + v + f) % 2: lvl = 3
            if d > 2 and f == 2: lvl = 0
            fr.putpixel((u, v), ICE[lvl] + (255,))
    # shard 1x2 at (4,0): glints
    for v in range(2):
        fr.putpixel((4, v), ICE[[3, 2][v] if f % 2 else [2, 3][v]] + (255,))
    frames.append(fr)
anim = Image.new('RGBA', (16, 64), (0,0,0,0))
for i, fr in enumerate(frames):
    anim.paste(fr, (0, i * 16))

# ---- write assets --------------------------------------------------------
model = {
    'credit': 'Expedition Guild: Stellar Frontier, generated by scripts/art/build_frost_staff.py',
    'texture_size': [SHEET, SHEET],
    'textures': {'0': f'egsf:item/{NAME}', '1': f'egsf:item/{NAME}_core', 'particle': f'egsf:item/{NAME}'},
    'elements': model_elements,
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
for d in (MODELS, TEXTURES, PREVIEW):
    os.makedirs(d, exist_ok=True)
json.dump(model, open(f'{MODELS}/{NAME}_model.json', 'w'), indent=2)
sheet.save(f'{TEXTURES}/{NAME}.png')
anim.save(f'{TEXTURES}/{NAME}_core.png')
json.dump({'animation': {'frametime': 3, 'interpolate': False}}, open(f'{TEXTURES}/{NAME}_core.png.mcmeta', 'w'), indent=2)

# ---- preview: orthographic front (from +z) and side (from +x) -------------
S = 10                      # screen pixels per model unit
X0, Y0, Y1 = -1, -18, 27    # model-space window
def face_texel(e, face, u, v, frame=0):
    kind, info = uvmap[(e['name'], face)]
    if kind == 'anim':
        x0, y0 = info[0], info[1]
        return frames[frame].getpixel((x0 + u, y0 + v))
    x, y, w, h = info
    return sheet.getpixel((x + u, y + v))

def render(view):
    W = (18 if view == 'front' else 14) * S
    H = (Y1 - Y0) * S
    img = Image.new('RGBA', (W, H), (96, 96, 96, 255))
    zbuf = [[-1e9] * W for _ in range(H)]
    for e in E:
        f, t = e['f'], e['t']
        face = 'south' if view == 'front' else 'east'
        wa = 0 if view == 'front' else 2
        depth_axis = 2 if view == 'front' else 0
        w, h = round((t[wa] - f[wa]) * PX), round((t[1] - f[1]) * PX)
        depth = t[depth_axis]
        rot = e['rot']
        for v in range(h):
            for u in range(w):
                c = face_texel(e, face, u, v)
                if c[3] == 0: continue
                for sy in range(4):
                    for sx in range(4):
                        mx = f[wa] + (u + (sx + .5) / 4) / PX
                        my = t[1] - (v + (sy + .5) / 4) / PX
                        if view == 'front' and rot and rot['axis'] == 'z':
                            ox, oy = rot['origin'][0], rot['origin'][1]
                            a = math.radians(rot['angle'])
                            dx, dy = mx - ox, my - oy
                            mx, my = ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a)
                        if view == 'side' and rot and rot['axis'] == 'z':
                            oy = rot['origin'][1]
                            my = oy + (my - oy) * math.cos(math.radians(rot['angle']))
                        px = int((mx - X0) * S) if view == 'front' else int((mx + 2) * S)
                        py = int((Y1 - my) * S)
                        for yy in range(py, py + S // 4 + 1):
                            for xx in range(px, px + S // 4 + 1):
                                if 0 <= xx < W and 0 <= yy < H and depth >= zbuf[yy][xx]:
                                    zbuf[yy][xx] = depth
                                    img.putpixel((xx, yy), c)
    return img

front, side = render('front'), render('side')
prev = Image.new('RGBA', (front.width + side.width + 20, front.height), (96, 96, 96, 255))
prev.paste(front, (0, 0)); prev.paste(side, (front.width + 20, 0))
prev.save(f'{PREVIEW}/{NAME}_preview.png')
print('elements', len(E))
