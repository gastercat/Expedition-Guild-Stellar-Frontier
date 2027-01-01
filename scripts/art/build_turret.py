"""The turret of the outpost on the moon, its socket and the power coupler, after rena's model B
(.claude/art-briefs/outpost_turret/b, picked by the Project Maintainer 2027-01-02).

    python3 scripts/art/build_turret.py

Writes into kubejs/assets/egsf. base stands still and is the block; yoke turns round the upright
axis, barrel leans round PIVOT, both drawn by client_scripts/eg_outpost_turrets.js from models of
egsf:machine_part. barrel is moved so that PIVOT is its origin, and the crystal round its own middle.
Units are sixteenths of a block; the muzzles look to -z.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from guild_crystal import grown  # noqa: E402
from obj_model import write_obj  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC, HOME = ROOT / '.claude/art-briefs/outpost_turret/b', ROOT / 'kubejs/assets/egsf'
SAY = 'Expedition Guild, scripts/art/build_turret.py'
PIVOT = np.array([0, 12.65, 0])             # the same in the client script, as are the muzzles and the crystal's place
CRYSTAL = .38


def read(name, look):
    """Parts of an OBJ as obj_model has them: corners in blocks, normal, colour, uv from the top, and whether it shines."""
    light = np.array(Image.open(SRC / f'{look}_glow.png').convert('RGBA'))[..., 3]
    h, w = light.shape
    v, t, n, parts, faces = [], [], [], {}, None
    for line in (SRC / f'{name}.obj').read_text().splitlines():
        kind, *rest = line.split() or ['']
        if kind == 'o':
            faces = parts.setdefault(rest[0], [])
        elif kind in ('v', 'vt', 'vn'):
            {'v': v, 'vt': t, 'vn': n}[kind].append([float(k) for k in rest])
        elif kind == 'f':
            at = [[int(k) - 1 for k in c.split('/')] for c in rest]
            uv = np.array([[t[c[1]][0], 1 - t[c[1]][1]] for c in at])
            x, y = uv.mean(0)
            shines = light[min(h - 1, int(y * h)), min(w - 1, int(x * w))] > 40
            corners = np.array([v[c[0]] for c in at])
            faces.append((corners[[0, 1, 2, 2]] / 16, np.array(n[at[0][2]]), look, uv[[0, 1, 2, 2]], 'glow' if shines else 'body'))
    return parts


def moved(faces, by):
    return [(q + np.array(by) / 16, *rest) for q, *rest in faces]


def save(path, what):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(what, indent=1) + '\n')


def put(file, picture, parts):
    """An OBJ with its picture, as the other machines have them."""
    folder = HOME / 'models/item/machine'
    write_obj(folder, file, picture, parts, still=tuple(parts), by='build_turret.py', lift=.3)
    (folder / f'{file}.png').replace(HOME / f'textures/item/machine/{file}.png')
    mtl = folder / f'{file}.mtl'
    mtl.write_text(mtl.read_text().replace(f'map_Kd {file}.png', f'map_Kd egsf:item/machine/{file}'))


def one(file, show, every, middle, kind='solid', **more):
    return {'credit': SAY, **more, 'loader': 'forge:obj', 'model': f'egsf:models/item/machine/{file}.obj', 'flip_v': True, 'automatic_culling': False,
            'render_type': f'minecraft:{kind}', 'transform': {'translation': middle}, 'textures': {'particle': f'egsf:item/machine/{file}'},
            'visibility': {n: n in show for n in every}}


def main():
    block = {'parent': 'minecraft:block/block'}
    for look, colour in (('on', 'cyan'), ('off', 'off')):
        file, picture = f'turret_{look}', np.array(Image.open(SRC / f'turret_{look}.png').convert('RGB'))
        parts = read('turret', file)
        parts['barrel'] = moved(parts['barrel'], -PIVOT)
        picture, glass, parts = grown(picture, parts, colour, [(n, n, CRYSTAL, (0, 0, 0)) for n in ('crystal', 'heart')])
        every = tuple(parts)
        put(file, picture, parts)
        obj = (HOME / f'models/item/machine/{file}.obj').read_text()
        mtl = (HOME / f'models/item/machine/{file}.mtl').read_text()
        (HOME / f'models/item/machine/{file}_glass.obj').write_text(obj.replace(f'{file}.mtl', f'{file}_glass.mtl'))
        (HOME / f'models/item/machine/{file}_glass.mtl').write_text(mtl.replace(f'machine/{file}', f'machine/{file}_glass'))
        Image.fromarray(glass).save(HOME / f'textures/item/machine/{file}_glass.png', optimize=True)
        save(HOME / f'models/block/turret_base_{look}.json', one(file, ('base',), every, [.5, 0, .5], **block))
        for part in ('yoke', 'barrel', 'heart'):
            save(HOME / f'models/item/machine/turret_{part}_{look}.json', one(file, (part,), every, [.5, .5, .5]))
        save(HOME / f'models/item/machine/turret_crystal_{look}.json', one(f'{file}_glass', ('crystal',), every, [.5, .5, .5], 'translucent'))
        put(f'turret_socket_{look}', np.array(Image.open(SRC / f'socket_{look}.png').convert('RGB')), read('socket', f'socket_{look}'))
        save(HOME / f'models/block/turret_socket_{look}.json', one(f'turret_socket_{look}', ('socket',), ('socket',), [.5, 1, .5], **block))
    put('power_coupler', np.array(Image.open(SRC / 'coupler.png').convert('RGB')), read('coupler', 'coupler'))
    save(HOME / 'models/block/power_coupler_model.json', one('power_coupler', ('coupler',), ('coupler',), [.5, 0, .5], **block))
    # in the hand, all of it: the barrel is back at its height
    on = read('turret', 'turret_on')
    picture, _, on = grown(np.array(Image.open(SRC / 'turret_on.png').convert('RGB')), on, 'cyan', [('crystal', 'crystal', CRYSTAL, (0, 18.75, 1.3))])
    put('turret_item', picture, on)
    hand = {'rotation': [10, 160, 0], 'translation': [0, 1, 0], 'scale': [.32] * 3}
    save(HOME / 'models/item/outpost_turret_whole.json', one('turret_item', tuple(on), tuple(on), [.5, 0, .5], **block, display={
        'gui': {'rotation': [20, 215, 0], 'translation': [0, -3, 0], 'scale': [.55] * 3}, 'ground': {'translation': [0, 2, 0], 'scale': [.25] * 3}, 'fixed': {'translation': [0, -3, 0], 'scale': [.5] * 3},
        'firstperson_righthand': hand, 'firstperson_lefthand': hand, 'thirdperson_righthand': {**hand, 'rotation': [75, 200, 0]}, 'thirdperson_lefthand': {**hand, 'rotation': [75, 200, 0]}}))


if __name__ == '__main__':
    main()
