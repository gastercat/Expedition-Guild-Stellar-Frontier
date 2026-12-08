"""Builds the Ch5 Arcanist staff 日冕聖裁 · 焚天 (egsf:corona_judgment).

Writes the block model (kubejs/assets/egsf/models/item/corona_judgment_model.json),
a static 64x64 texture (#0), a 4-frame animated 16x16 gem/flame texture (#1)
with its .mcmeta, and a front/side preview render.

Usage, from the repo root:
  python3 -I scripts/art/build_corona_staff.py <preview dir>

Shape from a GPT concept image chosen by the Project Maintainer (2026-12-08);
trade-offs they picked: about 20 boxes, stepped horns, animated gem, 2x2 shaft,
separate ribbons. Revised the same day (variant C of three previews): the shaft
is 1x1 with the pommel, rings and neck band shrunk to match, the mid gem moved
up to about two thirds of the shaft (y 6-9), and the head gem raised from 4 to
6 units tall with the flame lifted above the horns. The display transforms copy irons_spellbooks:ice_staff
(Iron's Spells 3.16.4) so it sits in the hand like the other staves. Element
rotations follow the Minecraft model rule (right-handed, counter-clockwise
seen from +z, multiples of 22.5 degrees); the preview uses the same rule.
Edit this file and re-run it; do not hand-edit the generated files."""
import json, math, os, sys
from PIL import Image

PREVIEW = sys.argv[1] if len(sys.argv) > 1 else '.'
NAME = 'corona_judgment'
MODELS = 'kubejs/assets/egsf/models/item'
TEXTURES = 'kubejs/assets/egsf/textures/item'
SHEET = 64
PX = 1  # texels per model unit

PAL = {
    'bone':  [(150,128,98),(196,176,140),(226,212,180),(242,232,208)],
    'gold':  [(128,84,22),(196,138,36),(240,188,58),(255,226,122)],
    'red':   [(92,16,16),(150,30,24),(198,48,32),(236,92,56)],
    'wing':  [(80,14,14),(140,28,22),(196,54,30),(246,128,40)],
}
OUTLINE = (44,26,18)

# ---- elements: name, from, to, material, rotation(optional) -------------
E = []
def box(name, f, t, mat, rot=None):
    E.append(dict(name=name, f=f, t=t, mat=mat, rot=rot))

# bottom
box('pommel_gem',   [7.5,-16,7.5],[8.5,-12,8.5],'red')
box('pommel_ring',  [7,-12,7],    [9,-11,9],    'gold')
# shaft 2x2 with painted spiral
box('shaft',        [7.5,-11,7.5],[8.5,15,8.5], 'shaft')
# middle ornament
box('mid_ring',     [7,6,7],      [9,9,9],      'gold_gem')
box('mid_spikes',   [6,7,7.5],    [10,8,8.5],   'gold')
# collar under the head
box('neck_band',    [7,12,7],     [9,14,9],     'gold')
box('collar',       [5,14,5.5],   [11,16,10.5], 'gold_gem')
box('front_spike',  [7.5,12,10.5],[8.5,16,11.5],'gold')
# red ribbons hanging from the collar: two per side, different lengths,
# the outer one swept outward (Project Maintainer: separate ribbons, not one plate)
box('ribbon_l_out', [3,7,7.5],    [5,15,8.5],   'ribbon', {'angle':-22.5,'axis':'z','origin':[5,15,8]})
box('ribbon_l_in',  [5,10,8.5],   [6,15,9.5],   'ribbon')
box('ribbon_r_out', [11,7,7.5],   [13,15,8.5],  'ribbon', {'angle':22.5,'axis':'z','origin':[11,15,8]})
box('ribbon_r_in',  [10,10,8.5],  [11,15,9.5],  'ribbon')
# horns: stepped, curling outward then up
box('horn_l1',      [3,15,7.5],   [6,17,8.5],   'bone')
box('horn_l2',      [2,17,7.5],   [4,20,8.5],   'bone')
box('horn_l3',      [3,20,7.5],   [5,22,8.5],   'bone')
box('horn_l4',      [5,22,7.5],   [6,24,8.5],   'bone')
box('horn_r1',      [10,15,7.5],  [13,17,8.5],  'bone')
box('horn_r2',      [12,17,7.5],  [14,20,8.5],  'bone')
box('horn_r3',      [11,20,7.5],  [13,22,8.5],  'bone')
box('horn_r4',      [10,22,7.5],  [11,24,8.5],  'bone')
# gem and flame (animated texture #1)
box('gem',          [6,16,6],     [10,22,10],   'GEM')
box('flame',        [7,22,7],     [9,25,9],     'FLAME')
box('flame_tip',    [7.5,25,7.5], [8.5,27,8.5], 'FLAME_TIP')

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
                k = (v + u + fi * 2) % 7
                if k == 0:
                    c = PAL['gold'][3]
                elif k == 1:
                    c = PAL['gold'][1]
                elif k == 4:
                    c = PAL['red'][1]
                else:
                    c = PAL['bone'][2 if u == 0 else 1] if w > 1 else PAL['bone'][2]
            elif mat in ('gold_gem',):
                c = PAL['gold'][1] if edge else PAL['gold'][2]
                if face in ('north','south') and abs(u - (w-1)/2) <= 0.5 and abs(v - (h-1)/2) <= 0.5:
                    c = PAL['red'][3]
                elif face in ('north','south') and abs(u - (w-1)/2) + abs(v - (h-1)/2) <= 1.5 and w > 2:
                    c = PAL['red'][1]
            elif mat == 'ribbon':
                tt = v / max(1, h - 1)
                idx = 0 if tt < 0.2 else 1 if tt < 0.5 else 2 if tt < 0.85 else 3
                c = PAL['wing'][idx]
                if w == 2 and v == h - 1 and u == (1 if face in ('south', 'west', 'up') else 0):
                    c = (0, 0, 0, 0)   # swallowtail notch at the ribbon end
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
        if e['mat'] in ('GEM', 'FLAME', 'FLAME_TIP'):
            region = {'GEM': (0, 0), 'FLAME': (4, 0), 'FLAME_TIP': (6, 0)}[e['mat']]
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

# ---- animated gem / flame texture (#1): 16x16, 4 frames -----------------
FIRE = [(110,18,10),(200,50,20),(255,120,20),(255,190,60),(255,244,180)]
frames = []
for f in range(4):
    fr = Image.new('RGBA', (16, 16), (0,0,0,0))
    # gem 4x4 at (0,0): bright core that pulses
    for v in range(4):
        for u in range(4):
            d = abs(u - 1.5) + abs(v - 1.5)
            lvl = 4 if d <= 1 else 2 if d <= 2 else 0
            if d <= 1 and f in (1, 3) and (u + v + f) % 2: lvl = 3
            if d > 2 and f == 2: lvl = 1
            fr.putpixel((u, v), FIRE[lvl] + (255,))
    # flame 2x3 at (4,0) and tip 1x2 at (6,0): flicker
    for v in range(3):
        for u in range(2):
            lvl = [2, 3, 3][v] if (u + v + f) % 3 else [1, 2, 3][v]
            fr.putpixel((4 + u, v), FIRE[lvl] + (255,))
    for v in range(2):
        fr.putpixel((6, v), FIRE[[1, 2][v] if f % 2 else [2, 1][v]] + (255,))
    frames.append(fr)
anim = Image.new('RGBA', (16, 64), (0,0,0,0))
for i, fr in enumerate(frames):
    anim.paste(fr, (0, i * 16))

# ---- write assets --------------------------------------------------------
model = {
    'credit': 'Expedition Guild: Stellar Frontier, generated by scripts/art/build_corona_staff.py',
    'texture_size': [SHEET, SHEET],
    'textures': {'0': f'egsf:item/{NAME}', '1': f'egsf:item/{NAME}_ember', 'particle': f'egsf:item/{NAME}'},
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
anim.save(f'{TEXTURES}/{NAME}_ember.png')
json.dump({'animation': {'frametime': 3, 'interpolate': False}}, open(f'{TEXTURES}/{NAME}_ember.png.mcmeta', 'w'), indent=2)

# ---- preview: orthographic front (from +z) and side (from +x) -------------
S = 10                      # screen pixels per model unit
X0, Y0, Y1 = -2, -17, 27    # model-space window
def face_texel(e, face, u, v, frame=0):
    kind, info = uvmap[(e['name'], face)]
    if kind == 'anim':
        x0, y0 = info[0], info[1]
        return frames[frame].getpixel((x0 + u, y0 + v))
    x, y, w, h = info
    return sheet.getpixel((x + u, y + v))

def render(view):
    W = (20 if view == 'front' else 20) * S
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
