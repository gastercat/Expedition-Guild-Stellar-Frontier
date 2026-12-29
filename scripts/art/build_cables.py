"""Ad Astra's two cables in the guild's look: a white and a blue one with light running along them.

    python3 scripts/art/build_cables.py [folder with the pictures] [assets folder]

Reads rena's pictures from .claude/art-briefs/star_printer/cable (BRIEF.md there says which part of
the 32x32 is what) and writes into kubejs/assets: models under Ad Astra's own names, so its block
states find them, and the textures. The light is a layer of its own that shines by itself
(forge_data, Forge 47.4.10 ExtraFaceData) and is animated here: a pulse from each end to the middle.

Unlike Ad Astra's, a plain joint has no collar, so a row of cables is one line. Only an end that was
set with the wrench has one: green and in, red and out.
"""
import json
import sys
from math import cos, pi
from pathlib import Path

import numpy as np
from PIL import Image

HOME = Path(__file__).parents[2]
FRAMES, EACH = 16, 2             # of the light, and ticks for each
HALF = {'steel': 2.5, 'desh': 3}
SHINE = {'block_light': 15, 'sky_light': 15}


def sides(z0, z1, uv, texture):
    """The four long faces of a box that runs north, the picture's left at the north end."""
    u0, v0, u1, v1 = uv
    return {'west': {'uv': [u0, v0, u1, v1], 'texture': texture}, 'east': {'uv': [u1, v0, u0, v1], 'texture': texture},
            'up': {'uv': [u0, v0, u1, v1], 'rotation': 90, 'texture': texture}, 'down': {'uv': [u0, v0, u1, v1], 'rotation': 270, 'texture': texture}}


def box(half, z0, z1, faces, out=0., shine=False):
    a, b = 8 - half - out, 8 + half + out
    element = {'from': [a, a, z0], 'to': [b, b, z1], 'faces': faces}
    return {**element, 'shade': False, 'forge_data': SHINE} if shine else element


def model(name, elements, end=None):
    textures = {'0': f'egsf:block/cable/{name}', '1': f'egsf:block/cable/{name}_glow', 'particle': f'egsf:block/cable/{name}'}
    if end:
        textures['2'] = f'egsf:block/cable/{end}'
    return {'credit': 'Expedition Guild, scripts/art/build_cables.py', 'render_type': 'minecraft:cutout', 'textures': textures, 'elements': elements}


def models(name):
    half = HALF[name]
    middle = {side: {'uv': [6, 0, 12, 6], 'texture': '#0'} for side in ('north', 'south', 'east', 'west', 'up', 'down')}
    lit = {side: {**face, 'texture': '#1'} for side, face in middle.items()}
    arm = [box(half, 0, 8 - half, {**sides(0, 8 - half, (0, 0, 6, 6), '#0'), 'north': {'uv': [6, 0, 12, 6], 'texture': '#0'}}),
           box(half, 0, 8 - half, sides(0, 8 - half, (0, 0, 6, 6), '#1'), .02, True)]
    collar = box(half + 1, 0, 2, {**sides(0, 2, (12, 0, 14, 8), '#2'), **{side: {'uv': [0, 8, 8, 16], 'texture': '#2'} for side in ('north', 'south')}})
    a, b = 8 - half - .02, 8 + half + .02
    core = [box(half, 8 - half, 8 + half, middle), {'from': [a] * 3, 'to': [b] * 3, 'shade': False, 'forge_data': SHINE, 'faces': lit}]
    out = {f'{name}_cable_core': model(name, core), f'{name}_cable': model(name, arm)}
    a, b = 8 - half, 8 + half                                                    # no knot where the line goes straight on
    out[f'{name}_cable_straight'] = model(name, [box(half, a, b, sides(a, b, (0, 0, 6, 6), '#0')), box(half, a, b, sides(a, b, (0, 0, 6, 6), '#1'), .02, True)])
    for end in ('insert', 'extract'):
        out[f'{name}_cable_{end}'] = model(name, arm + [collar], end)
    return out


AXES = {'z': ('north', 'south'), 'x': ('east', 'west'), 'y': ('up', 'down')}
TURNS = {'north': {}, 'east': {'y': 90}, 'south': {'y': 180}, 'west': {'y': 270}, 'up': {'x': 270}, 'down': {'x': 90}}      # as in Ad Astra's own


def states(name):
    """Ad Astra's block states, but the middle is a knot only at an end, a bend or a fork."""
    at = lambda side, value: {f'connected_{side}': value}
    parts = []
    for axis, turn in (('z', {}), ('x', {'y': 90}), ('y', {'x': 90})):
        ends = AXES[axis]
        parts.append({'when': {f'connected_{side}': '!none' if side in ends else 'none' for side in TURNS}, 'apply': {'model': f'ad_astra:block/{name}_cable_straight', **turn}})
    bends = [{**at(a, '!none'), **at(b, '!none')} for one, other in (('z', 'x'), ('z', 'y'), ('x', 'y')) for a in AXES[one] for b in AXES[other]]
    ending = {'AND': [{'OR': [at(a, 'none'), at(b, 'none')]} for a, b in AXES.values()]}
    parts.append({'when': {'OR': [ending, *bends]}, 'apply': {'model': f'ad_astra:block/{name}_cable_core'}})
    for side, turn in TURNS.items():
        for value, end in (('normal', ''), ('insert', '_insert'), ('extract', '_extract')):
            parts.append({'when': at(side, value), 'apply': {'model': f'ad_astra:block/{name}_cable{end}', **turn}})
    return {'multipart': parts}


def pulse(glow):
    """Frames one under the other. A place further from the end is later, the middle is the last."""
    pixels = np.asarray(glow.convert('RGBA')).astype(float)
    late = np.zeros((32, 32))
    late[:12, :12] = np.arange(12) / 24
    late[:12, 12:24] = .5
    frames = []
    for k in range(FRAMES):
        wave = np.array([[max(0, cos(2 * pi * (k / FRAMES - v))) ** 2 for v in row] for row in late])[..., None]
        colour = pixels[..., :3] * (.62 + .38 * wave)
        colour = colour + (255 - colour) * .45 * wave
        frames.append(np.dstack([colour, pixels[..., 3]]))
    return Image.fromarray(np.concatenate(frames).round().clip(0, 255).astype('uint8'), 'RGBA')


def main():
    art = Path(sys.argv[1]) if len(sys.argv) > 1 else HOME / '.claude/art-briefs/star_printer/cable'
    assets = Path(sys.argv[2]) if len(sys.argv) > 2 else HOME / 'kubejs/assets'
    look, block, item = assets / 'egsf/textures/block/cable', assets / 'ad_astra/models/block', assets / 'ad_astra/textures/item'
    for folder in (look, block, item):
        folder.mkdir(parents=True, exist_ok=True)
    (assets / 'ad_astra/blockstates').mkdir(parents=True, exist_ok=True)
    for name in HALF:
        (assets / f'ad_astra/blockstates/{name}_cable.json').write_text(json.dumps(states(name), indent=1) + '\n')
        for file, data in models(name).items():
            (block / f'{file}.json').write_text(json.dumps(data, indent=1) + '\n')
        Image.open(art / f'{name}.png').convert('RGBA').save(look / f'{name}.png', optimize=True)
        pulse(Image.open(art / f'{name}_glow.png')).save(look / f'{name}_glow.png', optimize=True)
        (look / f'{name}_glow.png.mcmeta').write_text(json.dumps({'animation': {'frametime': EACH, 'interpolate': True}}) + '\n')
        Image.open(art / f'icon_{name}.png').convert('RGBA').save(item / f'{name}_cable.png', optimize=True)
    for end in ('insert', 'extract'):
        Image.open(art / f'{end}.png').convert('RGBA').save(look / f'{end}.png', optimize=True)
    print('cables:', ', '.join(HALF))


if __name__ == '__main__':
    main()
