#!/usr/bin/env python3
"""The alarm bell and the warning lamp of the outpost on the moon (grade D), after rena's bell A and
lamp A (.claude/art-briefs/outpost_grade_d, picked by the Project Maintainer 2026-12-30).

    python3 scripts/art/build_alarm.py <folder> [--ship]

Units are sixteenths of a block; x and z are 0 in the middle, y is 0 on the ground, the front looks
to -z. Each has two looks on one shape: calm (cyan) and red, while the outpost is attacked. The
frame of the bell and the foot of the lamp are blocks; what swings and what turns are models of
egsf:machine_part (kubejs/client_scripts/eg_moon_alarm.js), round HANG and the upright axis.
--ship also writes the models into kubejs/assets/egsf.
"""
import json
import re
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from build_outpost_things import mirrored, star  # noqa: E402
from build_star_printer import CLEAN, METAL, SCALE, disc, frustum  # noqa: E402
from guild_crystal import grown  # noqa: E402
from obj_model import Mesh, painted, render, rx, ry, write_obj  # noqa: E402

HANG = 18.6                                 # where the bell hangs from; also in the client script
LOOKS = {
    'calm': {'glow': (150, 244, 250), 'line': (92, 225, 230), 'ice1': (226, 252, 253), 'ice2': (146, 226, 232), 'ice3': (84, 188, 200), 'ice4': (44, 140, 158)},
    'red': {'glow': (255, 120, 104), 'line': (255, 74, 62), 'ice1': (255, 214, 204), 'ice2': (255, 146, 130), 'ice3': (240, 84, 72), 'ice4': (188, 44, 44)}}
LIT = tuple(LOOKS['calm'])
SPILL = {'calm': ((16, 48, 54), (0, 0, 0)), 'red': ((58, 16, 14), (0, 0, 0))}


def bell():
    frame, hung = Mesh(), Mesh()
    frame.box((-7.6, 0, -6), (7.6, 2.2, 6), 'navy')
    frame.box((-7.4, 2.2, -5.8), (7.4, 2.8, 5.8), 'gold')
    frame.solid([(x * a, y, z * b) for y, a, b in ((2.8, 7, 5.4), (4.6, 5.6, 4)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'shell')
    frame.box((-2.6, .6, -6.2), (2.6, 1.7, -5.8), 'dark')
    frame.box((-2.1, .85, -6.35), (2.1, 1.45, -6.1), 'glow')
    for s in (-1, 1):
        x = 6.1 * s
        frame.box((x - 1.5, 2.8, -1.9), (x + 1.5, 6, 1.9), 'navy')
        frame.box((x - 1.15, 6, -1.5), (x + 1.15, 17.6, 1.5), 'shell')
        for z in (-1, 1):
            frame.box((x - .6, 6, 1.5 * z - .15), (x + .6, 17.6, 1.5 * z + .15), 'navy')
            frame.box((x - .18, 7, 1.7 * z - .12), (x + .18, 16.4, 1.7 * z + .12), 'gold')
        frame.box((x - 1.6, 17.6, -1.9), (x + 1.6, 19.6, 1.9), 'gold')
    frame.box((-7.4, 19.6, -1.7), (7.4, 21.4, 1.7), 'navy')
    frame.box((-5.4, 21.4, -1.4), (5.4, 22.1, 1.4), 'gold')
    disc(frame, 1.4, 18.4, 19.7, 'dark', 8)
    up = rx(-90)
    hung.lathe([(0, 18.5), (1.1, 18.5), (1.1, 17.7), (2.3, 17.3), (3, 15.9)][::-1], 'gold', 10, (0, 0, 0), up)
    hung.lathe([(3.02, 15.9), (3.35, 15.7), (3.4, 14.9), (3.15, 14.7)][::-1], 'navy', 10, (0, 0, 0), up)
    hung.lathe([(3.15, 14.7), (3.75, 10.9)][::-1], 'gold', 10, (0, 0, 0), up)
    hung.lathe([(3.75, 10.9), (4.35, 10.7), (4.4, 9.9), (4.2, 9.8)][::-1], 'line', 10, (0, 0, 0), up)
    hung.lathe([(4.2, 9.8), (4.7, 9.5), (4.7, 8.6), (3.9, 8.4), (0, 9.4)][::-1], 'gold', 10, (0, 0, 0), up)
    lean = rx(9)
    star(hung, lambda x, y, h=0: lean @ np.array([x, y, -.2 - h]) + np.array([0, 12.9, -3.4]), 0, 0, 1.6, .4, 'navy')
    return {'frame': mirrored(frame), 'bell': mirrored(hung)}


def lamp():
    foot, head = Mesh(), Mesh()
    disc(foot, 7.4, 0, 2.2, 'navy', 10)
    disc(foot, 7.1, 2.2, 2.9, 'gold', 10)
    foot.lathe([(6.6, 2.9), (4.6, 6.2)], 'shell', 10, (0, 0, 0), rx(-90))
    disc(foot, 5.3, 6.1, 7.1, 'navy', 10)
    disc(foot, 4.8, 7.1, 7.7, 'glow', 10)
    disc(foot, 2.6, 7.6, 8.4, 'steel', 10)
    disc(head, 4.4, 8.4, 9.2, 'dark', 10)
    disc(head, 4.1, 9.2, 9.9, 'gold', 10)
    for s in (-1, 1):
        head.box((5.1 * s - .7, 9.3, -1.6), (5.1 * s + .7, 14.6, 1.6), 'navy')
        head.box((5.3 * s - 1.1, 13.6, -1.8), (5.3 * s + 1.1, 16.4, 1.8), 'gold')
    head.box((-5.6, 9.2, -1.6), (5.6, 10, 1.6), 'navy')
    o, to = (0, 15.2, 0), ry(180)                                                # a drum whose open end looks to the front
    head.lathe([(0, -3.6), (3.4, -3.6), (4.7, -2.2), (4.7, 1.4)], 'shell', 10, o, to)
    head.lathe([(4.7, 1.4), (5.3, 1.5), (5.3, 2.9), (4.8, 3.2)], 'navy', 10, o, to)
    head.lathe([(4.8, 3.2), (4.2, 3.4), (4, 2.9)], 'gold', 10, o, to)
    for k in range(10):                                                          # the lens, in large facets
        a, b = (2 * pi * (k + e) / 10 for e in (0, 1))
        p = lambda t, r, z: np.array([sin(t) * r, 15.2 + cos(t) * r, -z])
        for r0, z0, r1, z1, mats in ((4.45, 2.6, 2.2, 3.5, ('ice3', 'ice2')), (2.2, 3.5, 0, 3.8, ('ice1', 'glow'))):
            q = [p(a, r0, z0), p(b, r0, z0), p(b, r1, z1), p(a, r1, z1)]
            n = np.cross(q[1] - q[0], q[3] - q[0]) if r1 else np.cross(q[1] - q[0], q[2] - q[0])
            n /= np.linalg.norm(n)
            head.quad(q, n if n[2] < 0 else -n, mats[k % 2])
    return {'foot': mirrored(foot), 'head': mirrored(head)}


PARTS = {f'{part}_{look}': (f'{file}_{look}', part) for look in LOOKS for file, part in (('alarm_bell', 'bell'), ('alarm_beacon', 'head'))}


def ship(out, names):
    home = Path(__file__).parents[2] / 'kubejs/assets/egsf'
    files = {}

    def one(file, show, middle, **more):
        return {'credit': 'Expedition Guild, scripts/art/build_alarm.py', **more, 'loader': 'forge:obj', 'model': f'egsf:models/item/machine/{file}.obj', 'flip_v': True, 'automatic_culling': False,
                'render_type': 'minecraft:solid', 'transform': {'translation': middle}, 'textures': {'particle': f'egsf:item/machine/{file}'}, 'visibility': {n: n in show for n in names[file]}}
    for file in names:
        files[f'models/item/machine/{file}.obj'] = (out / f'{file}.obj').read_text()
        files[f'models/item/machine/{file}.mtl'] = re.sub(r'map_Kd (\w+)\.png', r'map_Kd egsf:item/machine/\1', (out / f'{file}.mtl').read_text())
        files[f'textures/item/machine/{file}.png'] = (out / f'{file}.png').read_bytes()
        files[f'models/block/{file}.json'] = one(file, names[file][:1], [.5, 0, .5], parent='minecraft:block/block')
    for name, (file, part) in PARTS.items():
        files[f'models/item/machine/alarm_{name}.json'] = one(file, (part,), [.5, .5, .5])
    for name in ('alarm_bell', 'alarm_beacon'):
        files[f'models/item/{name}.json'] = one(name + '_calm', names[name + '_calm'], [.5, 0, .5], parent='minecraft:block/block', display={
            'gui': {'rotation': [20, 205, 0], 'translation': [0, -2.4, 0], 'scale': [.58] * 3}, 'ground': {'translation': [0, 2, 0], 'scale': [.25] * 3}, 'fixed': {'translation': [0, -3, 0], 'scale': [.5] * 3}})
    for path, data in files.items():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        (home / path).write_bytes(json.dumps(data, indent=1).encode() if isinstance(data, dict) else data.encode() if isinstance(data, str) else data)
    print(len(files), 'files')


def main():
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    sheet, names, count = Image.new('RGB', (2000, 1300)), {}, {}
    for row, (file, make) in enumerate((('alarm_bell', bell), ('alarm_beacon', lamp))):
        looks = {}
        for look, colours in LOOKS.items():
            parts = make()
            looks[look] = painted(parts, [(n,) for n in parts], {**METAL, **colours}, LIT, density=32, scale=SCALE, spill=SPILL[look], width=256, dull=('dark',), **CLEAN)
            if file == 'alarm_bell':                                             # the clapper: small, so the shell alone, and solid
                pic, _, made = grown(*looks[look], {'calm': 'cyan', 'red': 'red'}[look], [('bell', 'crystal', .32, (0, 7.02, 0))])
                looks[look] = (pic, made)
            write_obj(out, f'{file}_{look}', *looks[look], still=tuple(parts), by='build_alarm.py', lift=.3)
            names[f'{file}_{look}'] = tuple(parts)
        for k, (look, yaw, pitch, night) in enumerate((('calm', 180, 6, False), ('calm', 215, 24, False), ('calm', 60, 30, False), ('red', 215, 24, True))):
            faces = [f for p in looks[look][1].values() for f in p]
            count[file] = len(faces)
            sheet.paste(render(looks[look][0], faces, yaw, pitch, 380, (500, 650), (0, .68 if row == 0 else .62, 0), night, LIT, .3), (500 * k, 650 * row))
    sheet.save(out / 'preview.png')
    print(count)
    if '--ship' in sys.argv:
        ship(out, names)


if __name__ == '__main__':
    main()
