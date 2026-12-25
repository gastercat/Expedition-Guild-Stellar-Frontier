"""Builds the guild exchange's blocks (Lightman's Currency, restyled) from rena's sheets.

Usage, from the repo root, with Pillow:
  python3 -I scripts/art/build_exchange_blocks.py

The design is .claude/art-briefs/guild_exchange/rena_atm_sheet_a.png (Project
Maintainer picked A, 2026-12-26). The sheet shows front, side and back at 8
pixels to a texel and 2 texels to a model unit, so the texture is read straight
from it, and every face of the model takes the piece of the view it covers.

The files replace lightmanscurrency:block/atm*, whose front is south and whose
blockstates turn it. forge_data on a face makes the panel glow (Forge 47.4,
ForgeFaceData)."""

import json
from pathlib import Path
from PIL import Image

SHEET = Path('.claude/art-briefs/guild_exchange/rena_atm_sheet_a.png')
OUT = Path('kubejs/assets/lightmanscurrency')
CELL = 8
SIZE = 128
WOOD, WOOD_DARK, WOOD_LIGHT = (0x3D, 0x2A, 0x1C), (0x2A, 0x1A, 0x12), (0x5A, 0x3E, 0x28)
BRASS, BRASS_DARK = (0xE8, 0xAC, 0x38), (0xB0, 0x74, 0x20)
BACKGROUND = (0x40, 0x42, 0x48)
# view: (left, top) on the sheet, columns, x in the atlas. The side's front edge is left.
VIEWS = {'front': (598, 42, 32, 0), 'side': (916, 42, 32, 32), 'back': (1234, 42, 32, 64)}
GLOW = {'block_light': 15, 'sky_light': 15}


def texture():
    sheet = Image.open(SHEET).convert('RGB')
    im = Image.new('RGBA', (SIZE, SIZE), WOOD + (255,))
    for left, top, cols, at in VIEWS.values():
        for y in range(64):
            for x in range(cols):
                px = sheet.getpixel((left + x * CELL + CELL // 2, top + y * CELL + CELL // 2))
                im.putpixel((at + x, y), (WOOD_DARK if px == BACKGROUND else px) + (255,))
    # the top: boards from side to side, brass on the corners
    for y in range(32):
        for x in range(32):
            col = WOOD_DARK if y % 6 == 5 else WOOD_LIGHT if (y // 6) % 2 else WOOD
            if min(x, 31 - x) < 5 and min(y, 31 - y) < 5:
                col = BRASS_DARK if 4 in (min(x, 31 - x), min(y, 31 - y)) else BRASS
            im.putpixel((x, 64 + y), col + (255,))
    return im


def uv(face, a, b):
    """The piece of the atlas a face covers; a and b are its corners in units, y up from the floor."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    if face == 'south':
        box = (x0 * 2, 64 - y1 * 2, x1 * 2, 64 - y0 * 2)
    elif face == 'north':
        box = (64 + 32 - x1 * 2, 64 - y1 * 2, 64 + 32 - x0 * 2, 64 - y0 * 2)
    elif face == 'east':     # seen from the east the front (south) is on the left
        box = (32 + 32 - z1 * 2, 64 - y1 * 2, 32 + 32 - z0 * 2, 64 - y0 * 2)
    elif face == 'west':     # mirrored, so the front stays the front
        box = (32 + 32 - z0 * 2, 64 - y1 * 2, 32 + 32 - z1 * 2, 64 - y0 * 2)
    else:
        box = (x0 * 2, 64 + z0 * 2, x1 * 2, 64 + z1 * 2)
    return [round(v * 16 / SIZE, 4) for v in box]


def part(name, a, b, glow=False, plain=()):
    """plain: faces that take plain dark wood instead of their piece of the view."""
    faces = {}
    for face in ('north', 'south', 'east', 'west', 'up', 'down'):
        box = uv(face, a, b)
        if face in plain:
            box = [round(v * 16 / SIZE, 4) for v in (10, 69, 14, 70)]
        faces[face] = {'uv': box, 'texture': '#main'}
    if glow:
        faces = {'south': {**faces['south'], 'forge_data': GLOW}}
    return {'name': name, 'from': list(a), 'to': list(b), **({'shade': False} if glow else {}), 'faces': faces}


def atm():
    under = ('up', 'down')
    parts = [
        *[part('foot', (x, 0, z), (x + 2, 1, z + 2), plain=('down',)) for x in (0.5, 13.5) for z in (0.5, 13)],
        part('base', (0, 1, 0), (16, 2.5, 15.5), plain=('down',)),
        part('safe', (0.5, 2.5, 0.5), (15.5, 12.5, 14.5), plain=under),
        part('ledge', (0, 12.5, 0), (16, 14, 15.5), plain=('down',)),
        part('cabinet', (0.5, 14, 0.5), (15.5, 30, 14.5), plain=under),
        part('cap', (0, 30, 0), (16, 32, 15.5), plain=('down',)),
        # posts beside the doors
        *[part('post', (x, y0, 14.5), (x + 2, y1, 15), plain=under) for x in (0.5, 13.5) for y0, y1 in ((2.5, 12.5), (14, 30))],
        # the panel lies deeper than its frame
        part('panel', (3, 19.5, 14.5), (13, 28.5, 14.55), glow=True),
        part('frame_top', (2.5, 28.5, 14.5), (13.5, 29, 15)),
        part('frame_bottom', (2.5, 19, 14.5), (13.5, 19.5, 15)),
        part('frame_left', (2.5, 19.5, 14.5), (3, 28.5, 15)),
        part('frame_right', (13, 19.5, 14.5), (13.5, 28.5, 15)),
        part('coin_slot', (3, 14, 14.5), (6, 18.5, 15.25)),
        part('tray', (6.5, 14, 14.5), (13.5, 16, 16)),
        part('hinge_top', (1.5, 9, 15), (5, 11.5, 15.5)),
        part('hinge_bottom', (1.5, 3.5, 15), (5, 6, 15.5)),
        part('dial', (6.5, 4.5, 14.5), (9.5, 10.5, 15.5)),
        part('dial_left', (5, 6, 14.5), (6.5, 9, 15.5)),
        part('dial_right', (9.5, 6, 14.5), (11, 9, 15.5)),
        part('handle', (11, 5, 14.5), (12.5, 10, 15.5)),
    ]
    # brass parts show brass from the side, not the cabinet's boards behind them
    metal = ('frame', 'coin', 'tray', 'hinge', 'dial', 'handle')
    for p in parts:
        if p['name'].startswith(metal):
            for face in ('east', 'west', 'up', 'down', 'north'):
                p['faces'][face]['uv'] = [round(v * 16 / SIZE, 4) for v in ((1, 65, 3, 67) if face == 'up' else (4, 65, 5, 67))]
    return parts


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + '\n')


def main():
    out = OUT / 'textures/block/atm.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    texture().save(out)
    head = {'textures': {'main': 'lightmanscurrency:block/atm', 'particle': '#main'}}
    parts = atm()
    write(OUT / 'models/block/atm.json', {'parent': 'lightmanscurrency:block/block1_2', **head, 'elements': parts})
    # the two halves: each part belongs to the block its middle is in
    for half, low in (('atm_bottom', 0), ('atm_top', 16)):
        mine = [p for p in parts if (p['from'][1] + p['to'][1]) / 2 // 16 * 16 == low]
        moved = [{**p, 'from': [p['from'][0], p['from'][1] - low, p['from'][2]], 'to': [p['to'][0], p['to'][1] - low, p['to'][2]]} for p in mine]
        write(OUT / f'models/block/{half}.json', {'parent': 'minecraft:block/block', **head, 'elements': moved})
    print(f'atm: {len(parts)} parts')


if __name__ == '__main__':
    main()
