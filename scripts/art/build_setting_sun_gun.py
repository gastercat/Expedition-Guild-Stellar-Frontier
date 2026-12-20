"""PROTOTYPE: 變形神兵 · 落日 as a TaCZ gun, egsf:setting_sun.

Usage, from the repo root (needs Pillow and numpy; run without -I):
  python3 scripts/art/build_setting_sun_gun.py <forms sheet> <crossbow sheet> <Helldivers gun pack zip>

The look is the form's own model (build_triform.py, FORMS['crossbow']), so the
change from the greatsword ends in the same weapon. Skeleton, hands, animations
and sounds are those of the CB-9 (zeta:crossbow) of "[TaCZ]Helldivers:Escalation
of freedom" by zeta1918 (CC BY-NC-SA 4.0): the model written here keeps its
bones and pivots and drops its boxes; the animation file is only referenced. So
this gun needs that pack. The model file is shared under the same licence.

What sits on which bone:
- crossbow: body, hilt, sun. Lava on <bone>_illuminated, which TaCZ draws
  full bright.
- sight and sight_folded: the iron sights, and the block a scope stands on.
- l and r: the bow's arms with their string; they spring forward with a shot.
- bullet_in_barrel: the bolt, which TaCZ hides when there is none.
- mag: the case of bolts, drawn here. Its five lava cells are arrow1 to arrow5,
  which the CB-9's state machine hides one by one, so the case shows what is
  left; arrow6 to arrow10 are the same cells of the fresh case in a reload.

Our model stands upright with its front at +y and its face at +z. In the geo
file the front is -z and up is +y. Faces get their own patches on a new sheet,
because a Bedrock face cannot turn its texture.
"""
import json
import os
import re
import sys
import zipfile

import numpy as np
from PIL import Image

import build_triform as forms
import preview_weapon
import tacz_geo

SIZE = 512
ROOT = 'tacz/egsf_armory/assets/egsf/'
K, FRONT, FRONT_AT, MIDDLE = .55, 24, -12.3, 6.6      # size, our y at the prongs, their z, height of the centre line
SIDES = {'south': 'up', 'north': 'down', 'up': 'north', 'down': 'south', 'east': 'west', 'west': 'east'}    # x is mirrored on loading
SCOPE, LASER = 8.75, (0, 5.77, -9)                     # top of the scope's rail; under the front of the body
BONES = {'stock': 'crossbow', 'hilt': 'crossbow', 'core': 'crossbow', 'arm_right': 'l', 'string_right': 'l', 'arm_left': 'r', 'string_left': 'r',
         'bolt': 'bullet_in_barrel'}
BRASS, STEEL, LAVA = [(134, 84, 40), (194, 128, 54), (230, 172, 86)], [(34, 37, 47), (54, 59, 73), (84, 91, 110)], [(226, 74, 24), (255, 150, 40), (255, 222, 124)]


class Sheet:
    """Patches, the same one only once, packed in rows by pack()."""

    def __init__(self):
        self.seen = {}

    def put(self, patch):
        if (patch == patch[0, 0]).all():
            patch = patch[:1, :1]
        return self.seen.setdefault((patch.shape, patch.tobytes()), (patch, {}))[1]       # filled in by pack()

    def pack(self):
        art, x, y, row = np.zeros((SIZE, SIZE, 4), 'uint8'), 0, 0, 0
        for patch, uv in sorted(self.seen.values(), key=lambda p: p[0].shape, reverse=True):
            h, w = patch.shape[:2]
            if x + w > SIZE:
                x, y, row = 0, y + row, 0
            assert y + h <= SIZE, 'the sheet is full'
            art[y:y + h, x:x + w] = patch
            uv.update(uv=[x, y], uv_size=[w, h])
            x, row = x + w, max(row, h)
        print('patches', len(self.seen), 'rows', y + row)
        return art


def there(p):
    """Our model's point in the geo file."""
    return np.array([(p[0] - 8) * K, (p[2] - 8) * K + MIDDLE, FRONT_AT - (p[1] - FRONT) * K])


def back(p):
    return np.array([p[0] / K + 8, FRONT - (p[2] - FRONT_AT) / K, (p[1] - MIDDLE) / K + 8])


def edges(cube):
    """face -> corner and the two edges its texture runs along."""
    bones = {'b': {'name': 'b', 'cubes': [{**cube, 'uv': {s: {'uv': [0, 0], 'uv_size': [1, 1]} for s in SIDES}}]}}
    return {face: [np.array(v, float) for v in (o, u, w)] for _, _, _, face, o, u, w, _ in tacz_geo.faces(None, bones, True)}


def convert(model, art, sheet):
    """bone -> cubes of our own model."""
    out = {}
    for e in model['elements']:
        ends = np.array([there(e['from']), there(e['to'])])
        low, high = ends.min(0), ends.max(0)
        cube = {'origin': [round(float(v), 4) for v in low], 'size': [round(float(v), 4) for v in high - low]}
        around, uv = edges(cube), {}
        for side, f in e['faces'].items():
            q = [np.array(p, float) for p in preview_weapon.corners(e['from'] + e['to'], side)]
            u, v = q[1] - q[0], q[2] - q[0]
            o, eu, ev = around[SIDES[side]]
            nu, nv = (max(1, round(np.linalg.norm(k) / K * forms.D)) for k in (eu, ev))
            s, t = np.meshgrid((np.arange(nu) + .5) / nu, (np.arange(nv) + .5) / nv)
            spot = o + s[..., None] * eu + t[..., None] * ev
            p = np.stack(back(np.moveaxis(spot, -1, 0)), -1) - q[0]
            su, sv = p @ u / (u @ u), p @ v / (v @ v)
            box, pic = [w * forms.ATLAS / 16 for w in f['uv']], art[f['texture']]
            x = np.clip(box[0] + (box[2] - box[0]) * np.clip(su, 0, .999), 0, forms.ATLAS - 1).astype(int)
            y = np.clip(box[1] + (box[3] - box[1]) * np.clip(sv, 0, .999), 0, forms.ATLAS - 1).astype(int)
            uv[SIDES[side]] = sheet.put(pic[y, x])
        cube['uv'] = uv
        glow = '_illuminated' if 'forge_data' in e else ''
        out.setdefault(BONES[e['name']] + glow, []).append(cube)
    return out


def box(sheet, low, high, ramp):
    """A plain box: light above, dark below."""
    tone = {'up': ramp[2], 'down': ramp[0]}
    return {'origin': [round(v, 4) for v in low], 'size': [round(b - a, 4) for a, b in zip(low, high)],
            'uv': {s: sheet.put(np.array([[[*tone.get(s, ramp[1]), 255]]], 'uint8')) for s in SIDES}}


def extras(sheet):
    """Sights and the case of bolts on top of the body."""
    b = lambda low, high, ramp: box(sheet, low, high, ramp)
    top = MIDDLE + 1.5 * K
    # TaCZ shows sight without a scope and sight_folded with one: the scope stands
    # on a block, over the case of bolts
    parts = {'sight_folded': [b((-.45, top, 1.75), (.45, SCOPE - .3, 4), STEEL), b((-.55, SCOPE - .35, 1.5), (.55, SCOPE, 4.2), BRASS)],
             'sight': [b((-.15, top, -9.9), (.15, 9.1, -9.5), BRASS), b((-.4, top, -10), (.4, top + .35, -9.4), STEEL),
                          b((-.75, top, 2.6), (-.55, 9.2, 2.9), BRASS), b((.55, top, 2.6), (.75, 9.2, 2.9), BRASS), b((-.8, top, 2.5), (.8, top + .5, 3), STEEL)]}
    z0, z1 = -3.9, 1.6
    parts['mag'] = [b((-.62, top - .1, z0), (.62, 8.55, z1), STEEL), b((-.72, top - .12, z0 - .1), (.72, 8.65, z0 + .35), BRASS), b((-.72, top - .12, z1 - .35), (.72, 8.65, z1 + .1), BRASS),
                    b((-.72, 8.4, z0), (-.45, 8.65, z1), BRASS), b((.45, 8.4, z0), (.72, 8.65, z1), BRASS)]
    for n in range(5):                          # the front cell empties last
        z = z1 - .55 - n * .95
        for first in (1, 6):
            parts[f'arrow{first + n}_illuminated'] = [b((-.68, top + .12, z - .7), (.68, 8.3, z), LAVA), b((-.3, 8.4, z - .7), (.3, 8.62, z), LAVA)]
    return parts


def geo(pack, parts):
    """The CB-9's bones with our boxes."""
    g = json.loads(pack.read('assets/zeta/geo_models/gun/crossbow_geo.json').decode('utf-8-sig'))
    shape = g['minecraft:geometry'][0]
    pivots = {b['name']: b['pivot'] for b in shape['bones']}
    for b in shape['bones']:
        if b['name'] not in ('lefthand_pos', 'righthand_pos'):      # where TaCZ draws the player's arms
            b.pop('cubes', None)
        if b['name'] in parts:
            b['cubes'] = parts[b['name']]
        if b['name'] == 'iron_view':
            b['pivot'] = [0, 9.2, 9.5]
        if b['name'] == 'scope_pos':
            b['pivot'] = [0, SCOPE, 2.85]
        if b['name'] == 'laser_pos':
            b['pivot'] = list(LASER)
    for name in ('sight', 'sight_folded'):
        shape['bones'].append({'name': name, 'parent': 'crossbow', 'pivot': [0, MIDDLE, 0], 'cubes': parts[name]})
    for name, cubes in parts.items():
        if name.endswith('_illuminated'):
            parent = name[:-len('_illuminated')]
            shape['bones'].append({'name': name, 'parent': parent, 'pivot': pivots[parent], 'cubes': cubes})
    shape['description'].update(identifier='geometry.setting_sun', texture_width=SIZE, texture_height=SIZE)
    return g


PIERCE = [(112, 120, 138), (222, 230, 240)]             # bare steel tips, no lava


def case_icon(path, lava, long, improved=False):
    """A case of bolts in its slot, 32 pixels: flat shapes, light from above."""
    im = np.zeros((32, 32, 4), 'uint8')
    def put(x0, y0, x1, y1, c):
        im[y0:y1, x0:x1] = (*c, 255)
    wide = 15 if long else 11
    put(16 - wide, 9, 16 + wide, 24, (18, 19, 25))
    put(17 - wide, 10, 15 + wide, 23, STEEL[1])
    put(17 - wide, 10, 15 + wide, 12, STEEL[2])
    for x in (17 - wide, 12 + wide):
        put(x, 8, x + 3, 25, BRASS[1])
        put(x, 8, x + 3, 10, BRASS[2])
        put(x, 23, x + 3, 25, BRASS[0])
    count = 6 if long else 3
    step = (2 * wide - 8) / count
    for i in range(count):
        x = round(20 - wide + i * step + .5)
        put(x, 13, x + max(2, int(step) - 1), 21, lava[0])
        put(x, 15, x + max(2, int(step) - 1), 19, lava[1])
    if improved:                                      # more brass, and a star of it on the front
        put(17 - wide, 20, 15 + wide, 21, BRASS[2])
        put(17 - wide, 12, 15 + wide, 13, BRASS[2])
        for x0, y0, x1, y1 in ((15, 13, 17, 21), (12, 16, 20, 18), (13, 15, 19, 19)):
            put(x0, y0, x1, y1, BRASS[2])
        put(15, 16, 17, 18, (255, 244, 210))
    Image.fromarray(im).save(path)


def icons(model, art):
    """The slot picture and the white outline next to the ammo count, from above."""
    preview_weapon.texture = lambda _, key: art[key]
    paper = (255, 0, 255)
    body = np.array(preview_weapon.render(model, np.eye(3), 12, (400, 620), np.array([8, 6, 8.]), paper).convert('RGBA'))
    body[(body[..., :3] == paper).all(-1)] = 0
    body = Image.fromarray(body)
    body = body.crop(body.getbbox())
    for size, turn, place in (((256, 256), 45, 'slot'), ((256, 128), 90, 'hud')):
        im, part = Image.new('RGBA', size), body.rotate(turn, expand=True, resample=Image.BICUBIC)
        part = part.crop(part.getbbox())
        part.thumbnail((size[0] - 8, size[1] - 8), Image.LANCZOS)
        if place == 'hud':
            white = Image.new('RGBA', part.size, (255, 255, 255, 0))
            white.putalpha(part.getchannel('A').point(lambda a: 255 if a > 90 else 0))
            part = white
        im.paste(part, ((size[0] - part.width) // 2, (size[1] - part.height) // 2))
        os.makedirs(f'{ROOT}textures/gun/{place}', exist_ok=True)
        im.save(f'{ROOT}textures/gun/{place}/setting_sun.png')


def main():
    first, second, pack = sys.argv[1:4]
    b = forms.build(first, second)
    model = forms.to_model(b, forms.FORMS['crossbow'])
    art = {'#0': forms.tier_sheet(b, 'MAGMA'), '#1': forms.light_frames(b, 'MAGMA')[2]}
    sheet = Sheet()
    parts = convert(model, art, sheet)
    for name, cubes in extras(sheet).items():
        parts.setdefault(name, []).extend(cubes)
    skin = sheet.pack()
    g = geo(zipfile.ZipFile(pack), parts)
    text = json.dumps(g, separators=(',', ':'))
    with open(ROOT + 'geo_models/gun/setting_sun_geo.json', 'w') as f:
        f.write(re.sub(r'(\{"name")', r'\n\1', text) + '\n')
    Image.fromarray(skin).save(ROOT + 'textures/gun/uv/setting_sun.png')
    icons(model, art)
    os.makedirs(ROOT + 'textures/attachment/slot', exist_ok=True)
    case_icon(ROOT + 'textures/attachment/slot/pin_bolt_case.png', [(150, 30, 22), (255, 92, 40)], False)
    case_icon(ROOT + 'textures/attachment/slot/large_bolt_case.png', LAVA[:2], True)
    case_icon(ROOT + 'textures/attachment/slot/pin_bolt_case_2.png', [(150, 30, 22), (255, 92, 40)], False, True)
    case_icon(ROOT + 'textures/attachment/slot/large_bolt_case_2.png', LAVA[:2], True, True)
    case_icon(ROOT + 'textures/attachment/slot/pierce_bolt_case.png', PIERCE, False)
    print('cubes', sum(len(c) for c in parts.values()))


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main()
