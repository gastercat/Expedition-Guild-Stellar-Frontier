"""Builds the transform bench, where a Vanguard picks the four forms their
weapon carries (kubejs/server_scripts/eg_vanguard_forms_bench.js).

  python3 scripts/art/build_transform_bench.py [preview.png]

The frame uses the guild repair bench's painted metal, so the two stand well
together. On the table lies the transform wheel with its four parts lighting up
one after another, and over it floats the weapon itself: the greatsword model of
scripts/art/build_triform.py, smaller, with its own textures.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preview_weapon                                              # noqa: E402
from build_repair_bench import ATLAS, DISPLAY, MODELS, TEXTURES, TOP, Bench, mirrored, save_animation, sideways, turned  # noqa: E402

NAME = 'transform_bench'
WEAPON = 'kubejs/assets/egsf/models/item/triform/greatsword.json'
SMALL, HOVER = .44, 13.2                        # the weapon's size, and its lowest point
FRAMES, FRAMETIME, N = 24, 3, 64


def chart_frames():
    """The wheel seen from above; the light goes round its four parts."""
    y, x = np.mgrid[:N, :N] - (N - 1) / 2
    r, angle = np.hypot(x, y), (np.degrees(np.arctan2(x, -y)) + 45) % 360
    part, edge = angle // 90, np.minimum(angle % 90, -angle % 90)
    side = r * np.sin(np.radians(edge))
    plate = (r > 8) & (r < 26) & (side > 1)
    rim = plate & ((r < 9.3) | (r > 24.6) | (side < 2.1))
    out = []
    for i in range(FRAMES):
        a = np.zeros((N, N, 4), 'uint8')
        a[plate] = (34, 32, 62, 255)
        for p in range(4):
            near = math.cos(2 * math.pi * (i / FRAMES - p / 4))
            glow = max(0, near) ** 2
            own = plate & (part == p)
            shade = (.45 + .55 * (r / 26))[..., None] * glow
            a[own, :3] = np.clip(np.array([34, 32, 62]) + shade * np.array([70, 170, 190]), 0, 255)[own]
            a[own & rim, :3] = np.array([196, 150, 78]) * (1 - glow) + np.array([190, 250, 255]) * glow
        core = r < 5
        pulse = .5 + .5 * math.cos(4 * math.pi * i / FRAMES)
        a[core] = (*(np.array([120, 200, 235]) * (1 - pulse) + np.array([235, 252, 255]) * pulse).astype('uint8'), 255)
        a[(r >= 5) & (r < 6.4)] = (232, 146, 36, 255)
        out.append(Image.fromarray(a))
    return out


def build_frame(b):
    for f, t in mirrored((0, 0, 0), (3, 2.5, 3)):
        b.box(f, t, 'steel')
    for f, t in mirrored((.6, 2.5, .6), (2.4, 8.5, 2.4)):
        b.box(f, t, 'glass', skip=('up', 'down'), glow=True)
    for low in (2.5, 7.3):
        for f, t in mirrored((.4, low, .4), (2.6, low + 1.1, 2.6)):
            b.box(f, t, 'gold')
    b.box((3, .5, 3), (13, 2, 13), 'beam')
    b.box((5, 2, 5), (11, 8.5, 11), 'planks', skip=('up', 'down'))
    for f, t, _ in turned((6.4, 3, 4.6), (9.6, 7.4, 5)):            # gold plates on all four sides
        b.box(f, t, 'gold')
    for f, t, _ in sideways((4.6, 3, 6.4), (5, 7.4, 9.6)):
        b.box(f, t, 'gold')
    b.box((1, 8.4, 1), (15, 9.4, 15), 'dark')
    b.box((.5, 9.4, .5), (15.5, TOP, 15.5), 'beam')
    for f, t in mirrored((0, 9.4, 0), (2.2, TOP + .6, 2.2)):
        b.box(f, t, 'gold')
    b.add((1.5, TOP + .08, 1.5), (14.5, TOP + .08, 14.5), {'up': {'uv': [1.5, 1.5, 14.5, 14.5], 'texture': '#1'}}, True)


def add_weapon(b):
    model = json.load(open(WEAPON))
    low = min(e['from'][1] for e in model['elements'])
    for e in model['elements']:
        assert 'rotation' not in e
        put = [[8 + (p[0] - 8) * SMALL, HOVER + (p[1] - low) * SMALL, 8 + (p[2] - 8) * SMALL] for p in (e['from'], e['to'])]
        faces = {s: {**f, 'texture': {'#0': '#2', '#1': '#3'}[f['texture']]} for s, f in e['faces'].items()}
        b.add(*put, faces, 'forge_data' in e)


def main():
    b = Bench()
    build_frame(b)
    add_weapon(b)
    Image.fromarray(b.sheet).save(f'{TEXTURES}/{NAME}.png')
    frames = chart_frames()
    with Image.new('RGBA', (N, N * FRAMES)) as strip:
        for i, f in enumerate(frames):
            strip.paste(f, (0, N * i))
        strip.save(f'{TEXTURES}/{NAME}_wheel.png')
    with open(f'{TEXTURES}/{NAME}_wheel.png.mcmeta', 'w') as f:
        json.dump({'animation': {'frametime': FRAMETIME, 'interpolate': True}}, f)
    tex = {'0': f'egsf:block/{NAME}', '1': f'egsf:block/{NAME}_wheel', '2': 'egsf:item/vanguard_triform_c', '3': 'egsf:item/vanguard_triform_c_light', 'particle': f'egsf:block/{NAME}'}
    model = {'credit': 'Expedition Guild, scripts/art/build_transform_bench.py', 'parent': 'minecraft:block/block',
             'texture_size': [ATLAS, ATLAS], 'textures': tex, 'elements': b.elements, 'display': DISPLAY}
    with open(f'{MODELS}/{NAME}_model.json', 'w') as f:
        json.dump(model, f, separators=(',', ':'))
    print('elements', len(b.elements), 'top', max(e['to'][1] for e in b.elements))
    if len(sys.argv) > 1:
        sheets = {'#0': b.sheet, '#1': np.asarray(frames[3])}
        for key, name in (('#2', 'vanguard_triform_c'), ('#3', 'vanguard_triform_c_light')):
            sheets[key] = np.asarray(Image.open(f'kubejs/assets/egsf/textures/item/{name}.png').convert('RGBA'))[:256]
        preview_weapon.texture = lambda m, k: sheets[k]
        out = Image.new('RGB', (1300, 760), (38, 36, 56))
        for i, (x, y) in enumerate(((28, 205), (10, 180))):
            turn = preview_weapon.rot('x', x) @ preview_weapon.rot('y', y)
            out.paste(preview_weapon.render(model, turn, 22, (650, 760), np.array([8, 14, 8.]), (38, 36, 56)), (i * 650, 0))
        out.save(sys.argv[1])


if __name__ == '__main__':
    main()
