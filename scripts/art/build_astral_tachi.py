"""The Vanguard's astral tachi 望舒, 熒惑 and 星漢 (docs/design/11 §2) as items for Epic Fight.

    python3 scripts/art/build_astral_tachi.py

Reads rena's models and paint (.claude/art-briefs/astral_tachi/rena*, rules in
BRIEF.md there) and writes, under kubejs/: models and textures of the four
blades and their sheaths, their inventory icons, Epic Fight's item_skins and
weapon capabilities, and the trail of 星漢. Do not edit those by hand.

Shape space: the blade points to -z, its back is +y, the guard ends at z = 0.
Epic Fight draws a held item with its third person transform; B and S put blade
and sheath where its own katana pictures are (seen in game, 2027-01-01).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).parent))
from obj_model import render  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / '.claude/art-briefs/astral_tachi'
ASSETS, DATA = ROOT / 'kubejs/assets/egsf', ROOT / 'kubejs/data/egsf'
MODELS, PAINT, SKINS = ASSETS / 'models/item', ASSETS / 'textures/item/astral_tachi', ASSETS / 'item_skins'

SIZE = .53                              # px a unit
HAND = 4.5                              # the hand, just behind the guard
MOUTH = 1.3                             # where the sheath begins
LEAN, DEEP = -2.6, .6                   # the sheath turned (degrees) and pushed in (px), so the blade goes home in it

# model: folder, its look (the first model has three), Nightfall's move set, own light of the blade, trail colour and life
BLADES = {
    'wangshu': ('rena', 1, 'efn:hf_blade', .2, (214, 222, 236), 4),
    'wangshu_forerunner': ('rena', 2, 'efn:hf_blade', .6, (150, 236, 240), 5),
    'yinghuo': ('rena_ch8', 0, 'efn:murasama', 1, (255, 84, 84), 6),
    'xinghan': ('rena_ch9', 0, 'efn:hf_blade', 1, (255, 255, 255), 9),      # its trail is a picture of its own: no tint
}
RINGS = (-10, -23, -36)                 # where the circles sit on 星漢's blade


# ---- where things are held -------------------------------------------------
def places():
    """For blade and sheath: turn and place, shape units to px around the hand."""
    blade = Rotation.from_euler('x', -8.5, degrees=True).as_matrix() @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    turn = Rotation.from_euler('XYZ', [71.91, 87.25, -10.41], degrees=True)      # display of epicfight:item/uchigatana_sheath
    seen = lambda p: np.array([-.45, -9.7, -2.7]) + turn.apply((np.array(p, float) - 8) * [1.8, 1.8, 1.3])
    mouth, tip = seen([11.75, 12.75, 8]), seen([6.25, 6.25, 8])                   # the ends of that picture
    way = (tip - mouth) / np.linalg.norm(tip - mouth)
    side = turn.apply([0, 0, 1.])
    lean = Rotation.from_rotvec(np.radians(LEAN) * side)
    sheath, way = lean.as_matrix() @ np.stack([-side, np.cross(way, side), -way], 1), lean.apply(way)
    return {'blade': (blade, lambda p: (blade @ (p - [0, 0, HAND])) * SIZE + [0, 0, .7]),
            'sheath': (sheath, lambda p: mouth + way * DEEP + sheath @ (p + [0, 0, MOUTH]) * SIZE)}


HELD = places()
assert all(np.linalg.det(m) > .99 for m, _ in HELD.values())                       # a mirrored part would be seen from inside


# ---- reading ---------------------------------------------------------------
def read(folder, name):
    """(part, corners, normals, uv, glows) of every face; it glows if tachi_glow.png is lit in its middle."""
    light = np.array(Image.open(folder / 'tachi_glow.png').convert('RGBA')).astype(float)
    light = light[..., 3] / 255 * (light[..., :3].max(2) > 40)
    h, w = light.shape
    v, t, n, faces, part = [], [], [], [], ''
    for line in (folder / f'{name}.obj').read_text().splitlines():
        kind, *rest = line.split() or ['']
        if kind == 'o':
            part = rest[0]
        elif kind in ('v', 'vt', 'vn'):
            {'v': v, 'vt': t, 'vn': n}[kind].append(np.array(rest, float))
        elif kind == 'f':
            at = [[int(i) - 1 for i in c.split('/')] for c in rest]
            uv = np.array([t[c[1]] for c in at])
            x, y = uv.mean(0)
            faces.append((part, np.array([v[c[0]] for c in at]), np.array([n[c[2]] for c in at]), uv, light[min(h - 1, int((1 - y) * h)), min(w - 1, int(x * w))] > .5))
    return faces


# ---- writing ---------------------------------------------------------------
def write(blade, file, faces, hold, own=.2, kind='solid'):
    """One OBJ on this blade's paint; returns its entry in a composite model."""
    turn, put = HELD[hold]
    lines, n, last = [f'# Written by scripts/art/build_astral_tachi.py. Do not edit.\nmtllib {file}.mtl\no {file}'], 0, None
    for _, points, normals, uv, glows in faces:
        if glows != last:
            lines.append('usemtl ' + ('glow' if glows else 'body'))
            last = glows
        for p, m, t in zip(points, normals, uv):
            lines += ['v %.4f %.4f %.4f' % tuple(put(p) / 16), 'vt %.5f %.5f' % tuple(t[:2]), 'vn %.3f %.3f %.3f' % tuple(turn @ m)]
        lines.append('f ' + ' '.join(f'{n + i + 1}/{n + i + 1}/{n + i + 1}' for i in range(len(points))))
        n += len(points)
    assert n, file
    folder = MODELS / 'astral_tachi'
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f'{file}.obj').write_text('\n'.join(lines) + '\n')
    (folder / f'{file}.mtl').write_text(''.join(f'newmtl {m}\nKa {a} {a} {a}\nKd 1 1 1\nmap_Kd egsf:item/astral_tachi/{blade}\n' for m, a in (('body', own), ('glow', 1))))
    return {'loader': 'forge:obj', 'model': f'egsf:models/item/astral_tachi/{file}.obj', 'flip_v': True, 'automatic_culling': False, 'render_type': f'minecraft:{kind}',
            'transform': {'translation': [.5, .5, .5]}, 'textures': {'particle': f'egsf:item/astral_tachi/{blade}'}}


def save(path, what):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(what, indent=1, ensure_ascii=False) + '\n')


def flat(blade):
    return {'parent': 'item/generated', 'textures': {'layer0': f'egsf:item/astral_tachi/{blade}_icon'}}


def item(name, blade, children):
    save(MODELS / f'{name}.json', {'loader': 'forge:separate_transforms', 'gui_light': 'front',
                                   'base': {'loader': 'forge:composite', 'textures': {'particle': f'egsf:item/astral_tachi/{blade}'}, 'children': children, 'item_render_order': list(children)},
                                   'perspectives': dict.fromkeys(('gui', 'fixed', 'ground'), flat(blade))})


def circles(folder, name, shifts=(0,)):
    """Light seen from both sides: every face twice."""
    out = []
    for part, p, n, uv, _ in read(folder, name):
        for z in shifts:
            out += [(part, p + [0, 0, z], n, uv, True), (part, (p + [0, 0, z])[::-1], -n[::-1], uv[::-1], True)]
    return out


def icon(blade, faces, paint):
    """The drawn blade from its side, corner to corner."""
    unit = [(p[[0, 1, 2, 3 if len(p) > 3 else 2]] / 16, n.mean(0) / np.linalg.norm(n.mean(0)), 'light' if g else 'body', np.stack([uv[:, 0], 1 - uv[:, 1]], 1)[[0, 1, 2, 3 if len(uv) > 3 else 2]], 'glow' if g else 'body')
            for _, p, n, uv, g in faces]
    big = 1024
    picture, depth = render(paint[..., :3], unit, -90, 0, big / (66 / 16), (big, big), np.array([0, 0, -14.1]) / 16, lit=('light',), deep=True)
    seen = np.dstack([np.array(picture), np.where(depth > -1e8, 255, 0).astype('uint8')])
    turned = Image.fromarray(seen).rotate(45, resample=Image.BICUBIC)
    turned.crop(turned.getbbox()).resize((64, 64), Image.LANCZOS).save(PAINT / f'{blade}_icon.png', optimize=True)


def main():
    PAINT.mkdir(parents=True, exist_ok=True)
    for blade, (folder, look, moves, own, colour, life) in BLADES.items():
        src = ART / folder
        paint = Image.open(src / (f'tachi_{look}.png' if look else 'tachi.png')).convert('RGBA')
        paint.save(PAINT / f'{blade}.png', optimize=True)
        parts = read(src, 'blade')
        core = f'core_{look}' if look else 'core'
        # the dark groove beside 望舒's line, one pixel high from behind, broke the line into dashes
        groove = lambda f: f[0] == 'core_1' and not f[4] and np.ptp(f[1][:, 0]) < 1e-3 and abs(f[1][0, 0]) > .262
        solid, shell = [f for f in parts if f[0] in ('hilt', core) and not groove(f)], [f for f in parts if f[0] == 'shell']
        drawn = {'solid': write(blade, f'{blade}_solid', solid, 'blade'), 'shell': write(blade, f'{blade}_shell', shell, 'blade', own, 'solid' if blade == 'wangshu' else 'translucent')}
        if blade == 'xinghan':
            # one circle at the guard; three more on the blade while its owner is in the middle of a move (egsf:lit, eg_astral_tachi.js)
            for state, more in (('calm', []), ('lit', circles(src, 'ring_blade', RINGS))):
                item(f'{blade}_{state}', blade, {'ring': write(blade, f'{blade}_ring_{state}', circles(src, 'ring_guard') + more, 'blade', kind='cutout'), **drawn})
            save(MODELS / f'{blade}.json', {**flat(blade), 'overrides': [{'predicate': {'egsf:lit': v}, 'model': f'egsf:item/{blade}_{w}'} for v, w in ((0, 'calm'), (1, 'lit'))]})
        else:
            item(blade, blade, drawn)
        item(f'{blade}_sheath', blade, {'sheath': write(blade, f'{blade}_sheath', read(src, 'sheath') + read(src, 'star'), 'sheath')})
        icon(blade, solid + shell, np.array(paint))
        save(DATA / f'capabilities/weapons/{blade}.json', {'type': moves, 'attributes': {'common': {'impact': 1.2, 'max_strikes': 6}}, 'collider': {'number': 5, 'center': [0., 0., -.95], 'size': [.4, .4, .95]}})
        save(SKINS / f'{blade}.json', {'renderer': 'epicfight:uchigatana', 'sheath': f'egsf:{blade}_sheath',
                                       'trail': {'color': colour, 'begin_pos': [0, 0, -.25], 'end_pos': [0, -.3, -1.65], 'lifetime': life, 'interpolations': 6, 'particle_type': 'epicfight:swing_trail',
                                                 'texture_path': 'egsf:textures/particle/star_trail.png' if blade == 'xinghan' else 'epicfight:textures/particle/swing_trail.png'},
                                       'transforms': {'offhand': {'Chest': {'translation': [.155, .165, .145], 'rotation': [-50., -86., 3.], 'scale': [1, 1, 1]}}}})
    trail = np.array(Image.open(ART / 'rena_ch9/star_trail.png').convert('RGBA'))
    trail[:, 236:] = trail[:, 226:236].mean(1, keepdims=True).astype('uint8')         # the newest bit of a trail is this edge drawn long: its bright rim became a white wedge
    (ASSETS / 'textures/particle').mkdir(parents=True, exist_ok=True)
    Image.fromarray(trail).save(ASSETS / 'textures/particle/star_trail.png', optimize=True)


if __name__ == '__main__':
    main()
