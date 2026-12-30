#!/usr/bin/env python3
"""The altar of the Stellar Rites and the wand for it, after rena's altar A and wand B of the second
round (.claude/art-briefs/star_altar/v2, picked by the Project Maintainer 2026-12-30).

    python3 scripts/art/build_star_altar.py <folder> [--ship]

The floor and the pillars are boxes with rena's pictures; what shines is a second face just over
the first, always bright, sixteen frames long: down the pillars and to the right along the belt.
Every face of a belt shows the same, so the light goes round the altar whichever way a block is put.
The lens on a pillar, the table and the wand are meshes.
The crystal over the table is that of the mana beacon (build_lost_power.py): the client draws it.
--ship also writes everything into kubejs/assets/egsf.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from build_star_printer import CLEAN, CLEAR, METAL, SCALE, bar, disc, gem, hoop  # noqa: E402
from obj_model import Mesh, painted, render, rx, write_obj  # noqa: E402

HOME = Path(__file__).parents[2] / 'kubejs/assets/egsf'
PICTURES = Path(__file__).parents[2] / '.claude/art-briefs/star_altar/v2'
SAY = 'Expedition Guild, scripts/art/build_star_altar.py'
LOOKS = {'on': {'line': (92, 225, 230), 'glow': (150, 244, 250)}, 'off': {'line': (38, 62, 76), 'glow': (44, 70, 84)}}
SHINES = {'on': ('line', 'glow'), 'off': ()}


def lens():
    m = Mesh()
    m.box((-8, 0, -8), (8, 2, 8), 'navy')
    m.box((-7.7, 2, -7.7), (7.7, 3.6, 7.7), 'gold')
    disc(m, 6.4, 3.6, 7, 'shell', 8)
    hoop(m, 4.7, 5.7, 6.9, 7.6, 'gold', 8)
    disc(m, 4.7, 6.8, 7.25, 'glow', 8)
    disc(m, 2.9, 7.2, 7.9, 'navy', 8)
    disc(m, 1.5, 7.8, 8.1, 'line', 8)
    return m


def table():
    m = Mesh()
    disc(m, 6.6, 0, 2, 'navy', 8)
    disc(m, 6.2, 2, 3.2, 'gold', 8)
    disc(m, 4.4, 3.2, 8, 'dark', 8)
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):                              # four lit windows in the stem
        m.box((x * 4.2 - 1.1 * abs(z) - .3 * abs(x), 4, z * 4.2 - 1.1 * abs(x) - .3 * abs(z)), (x * 4.2 + 1.1 * abs(z) + .3 * abs(x), 7.3, z * 4.2 + 1.1 * abs(x) + .3 * abs(z)), 'line')
    disc(m, 6.2, 8, 9.2, 'gold', 8)
    disc(m, 7, 9.2, 11, 'shell', 8)
    hoop(m, 4.6, 5.4, 10.9, 11.4, 'gold', 8)
    disc(m, 4.6, 10.8, 11.15, 'glow', 8)
    for x in (-1, 1):
        for z in (-1, 1):                                                        # four short posts keep what is put there
            bar(m, (x * 4.4, 10.8, z * 4.4), (x * 4.4, 14, z * 4.4), 1.7, 1.7, 'navy', (1, 0, 0))
            bar(m, (x * 4.4, 14, z * 4.4), (x * 4.4, 14.6, z * 4.4), 1.3, 1.3, 'gold', (1, 0, 0))
    return m


LIGHT = {'block_light': 15, 'sky_light': 15, 'ambient_occlusion': False}
SIDES = ('north', 'south', 'west', 'east')
AT = 'egsf:block/star_altar/'
FLOOR = 'marble_top_d'


def model(textures, parts):
    return {'credit': SAY, 'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout', 'textures': {k: AT + v for k, v in textures.items()}, 'elements': parts}


def box(low, high, side='#side', top='#top', bright=None):
    """A box whose faces show the part of the picture they lie on. bright: the picture that shines on its sides."""
    edge = {'north': low[2] == 0, 'south': high[2] == 16, 'west': low[0] == 0, 'east': high[0] == 16, 'up': high[1] == 16, 'down': low[1] == 0}
    put = lambda n, t: {'texture': t, **({'cullface': n} if edge[n] else {})}
    parts = [{'from': low, 'to': high, 'faces': {**{n: put(n, side) for n in SIDES}, 'up': put('up', top), 'down': put('down', top)}}]
    if bright:
        for axis, names in ((0, ('west', 'east')), (2, ('north', 'south'))):
            across = 2 - axis
            if low[across] > 7 or high[across] < 9:
                continue
            a, b = list(low), list(high)
            a[axis], b[axis] = a[axis] - .02, b[axis] + .02
            uv = [low[across], 16 - high[1], high[across], 16 - low[1]]
            parts.append({'from': a, 'to': b, 'shade': False, 'faces': {n: {**put(n, bright), 'uv': uv, 'forge_data': LIGHT} for n in names}})
    return parts


def cube(top, side, bright=None):
    return model({'particle': side, 'top': top, 'side': side, **({'bright': bright} if bright else {})}, box([0, 0, 0], [16, 16, 16], bright='#bright' if bright else None))


def pillar(part, bright):
    """Stepped corners make the flutes; a wider foot and head with the carved bands."""
    low, high = {'foot': (8, 16), 'shaft': (0, 16), 'head': (0, 8)}[part]
    glow = '#bright' if bright else None
    parts = box([2, low, 4], [14, high, 12], bright=glow) + box([4, low, 2], [12, high, 14], bright=glow) + box([3, low, 3], [13, high, 13])
    if part == 'foot':
        parts += box([0, 0, 0], [16, 3, 16], bright=glow) + box([1, 3, 1], [15, 8, 15], bright=glow)
    if part == 'head':
        parts += box([1, 8, 1], [15, 13, 15], bright=glow) + box([0, 13, 0], [16, 16, 16], bright=glow)
    return model({'particle': 'pillar_shaft', 'side': 'pillar_' + part, 'top': 'pillar_end', **({'bright': 'pillar_glow'} if bright else {})}, parts)


# ---- the wand, upright, the grip below; in sixteenths of a block
CRYSTALS = {'idle': (0, {'ice1': (96, 128, 162), 'ice2': (74, 104, 140), 'ice3': (56, 82, 118), 'ice4': (40, 60, 92), 'heart': (150, 172, 200)}),
            'link': (1.3, {'ice1': (226, 252, 253), 'ice2': (146, 226, 232), 'ice3': (84, 188, 200), 'ice4': (44, 140, 158), 'heart': (240, 255, 255)}),
            'pick': (1.3, {'ice1': (255, 242, 196), 'ice2': (255, 214, 92), 'ice3': (232, 172, 56), 'ice4': (176, 116, 32), 'heart': (255, 252, 236)})}


def wand(up):
    """up: how far the crystal has risen."""
    m, shell, heart = Mesh(), Mesh(), Mesh()
    disc(m, .95, -9, -2, 'navy', 6)
    disc(m, 1.1, -8.8, -8.2, 'gold', 6)
    for y in (-2.4, -1.2):
        disc(m, 1.12, y, y + .6, 'gold', 6)
    disc(m, .72, -2, 7, 'shell', 6)
    for z in (-1, 1):
        m.box((-.14, -.2, z * .6 - .12), (.14, 6.4, z * .6 + .12), 'navy')
    disc(m, .95, 6.8, 8, 'navy', 6)
    disc(m, 1.15, 8, 8.8, 'gold', 6)
    y = 8.9 + up
    gem(shell, [(0, y), (1.75, y + 2.1), (1.45, y + 3.5), (0, y + 6)])
    m2 = [(0, y + 1.2), (.8, y + 2.4), (.65, y + 3.3), (0, y + 4.5)]
    for a, b in zip(m2, m2[1:]):
        heart.lathe([a, b], 'heart', 6, (0, 0, 0), rx(-90))
    return {'body': m, 'heart': heart, 'shell': shell}


def charts():
    """The star charts as pictures for the book, read from the script that has the rules. Of the veiled one only some stars."""
    from PIL import Image, ImageDraw
    text = (Path(__file__).parents[2] / 'kubejs/server_scripts/eg_stellar_rites_list.js').read_text()
    for name, body in re.findall(r"^  (\w+): \{\n(.*?)^  \}", text, re.S | re.M):
        stars = [(float(x), float(y)) for x, y in re.findall(r"\[(-?[\d.]+), (-?[\d.]+), '", body)]
        lines = [tuple(map(int, l)) for l in re.findall(r'\[(\d+), (\d+)\]', body.split('lines:')[1])]
        veiled = 'veiled' in body
        big = Image.new('RGB', (800, 800), (13, 22, 48))                         # drawn at four times the size
        pen = ImageDraw.Draw(big)
        for k in range(70):                                                      # small far stars, always the same
            x, y = (k * 197 + 53) % 760 + 20, (k * 331 + 97) % 760 + 20
            pen.rectangle((x, y, x + 3 + k % 3, y + 3 + k % 3), fill=(70 + k % 4 * 18, 92 + k % 4 * 18, 140))
        pen.rectangle((8, 8, 791, 791), outline=(228, 168, 66), width=8)
        mid = [(min(v) + max(v)) / 2 for v in zip(*stars)]
        at = lambda i: (400 + (stars[i][0] - mid[0]) * 190, 400 - (stars[i][1] - mid[1]) * 190)
        for a, b in () if veiled else lines:
            pen.line((*at(a), *at(b)), fill=(92, 225, 230), width=8)
        for i in (0, 1, 4) if veiled else range(len(stars)):
            x, y = at(i)
            for r, w in ((44, 9), (30, 15)):
                pen.polygon([(x, y - r), (x + w, y - w), (x + r, y), (x + w, y + w), (x, y + r), (x - w, y + w), (x - r, y), (x - w, y - w)], fill=(255, 214, 92) if r == 44 else (255, 246, 214))
        page = Image.new('RGBA', (256, 256))
        page.paste(big.resize((200, 200), Image.LANCZOS), (0, 0))
        yield name, page


def wand_files(out):
    from PIL import Image
    files = {}
    show = {'thirdperson_righthand': {'rotation': [0, -90, 10], 'translation': [0, 6.4, 1.2], 'scale': [.95] * 3}, 'thirdperson_lefthand': {'rotation': [0, 90, -10], 'translation': [0, 6.4, 1.2], 'scale': [.95] * 3},
            'firstperson_righthand': {'rotation': [0, -90, 22], 'translation': [1.4, 3.2, .6], 'scale': [.56] * 3}, 'firstperson_lefthand': {'rotation': [0, 90, -22], 'translation': [1.4, 3.2, .6], 'scale': [.56] * 3},
            'ground': {'translation': [0, 3, 0], 'scale': [.5] * 3}, 'fixed': {'rotation': [0, 180, -45], 'scale': [.9] * 3}}
    for look in CRYSTALS:
        name = 'rite_wand_' + look
        obj, mtl = (out / f'{name}.obj').read_text(), re.sub(r'map_Kd (\w+)\.png', r'map_Kd egsf:item/machine/\1', (out / f'{name}.mtl').read_text())
        files[f'models/item/machine/{name}.obj'], files[f'models/item/machine/{name}.mtl'] = obj, mtl
        files[f'models/item/machine/{name}_glass.obj'], files[f'models/item/machine/{name}_glass.mtl'] = obj.replace(f'{name}.mtl', f'{name}_glass.mtl'), mtl.replace('machine/' + name, f'machine/{name}_glass')
        files[f'textures/item/machine/{name}.png'] = (out / f'{name}.png').read_bytes()
        glass = Image.open(out / f'{name}.png').convert('RGBA')
        glass.putalpha(CLEAR + 30)
        glass.save(out / f'{name}_glass.png')
        files[f'textures/item/machine/{name}_glass.png'] = (out / f'{name}_glass.png').read_bytes()

        def one(skin, parts, kind):
            return {'loader': 'forge:obj', 'model': f'egsf:models/item/machine/{name}{skin}.obj', 'flip_v': True, 'automatic_culling': False, 'render_type': 'minecraft:' + kind, 'transform': {'translation': [.5, .5, .5]},
                    'textures': {'particle': f'egsf:item/machine/{name}'}, 'visibility': {n: n in parts for n in ('body', 'heart', 'shell')}}
        base = {'loader': 'forge:composite', 'gui_light': 'front', 'textures': {'particle': f'egsf:item/machine/{name}'}, 'children': {'solid': one('', ('body', 'heart'), 'solid'), 'glass': one('_glass', ('shell',), 'translucent')}, 'item_render_order': ['solid', 'glass'], 'display': show}
        files[f'models/item/rite_wand/{look}.json'] = {'credit': SAY, 'loader': 'forge:separate_transforms', 'gui_light': 'front', 'base': base, 'perspectives': {'gui': {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'egsf:item/rite_wand_icon'}}}, 'display': show}
    files['models/item/rite_wand.json'] = {**files['models/item/rite_wand/idle.json'], 'overrides': [{'predicate': {'egsf:rite': (k + 1) / 2}, 'model': f'egsf:item/rite_wand/{look}'} for k, look in enumerate(('link', 'pick'))]}
    icon = PICTURES / 'wand_icon.png'
    if icon.exists():
        files['textures/item/rite_wand_icon.png'] = icon.read_bytes()
    return files


def bright(name):
    """rena's thin lines of light; the dark stretches lifted, so that all of it shines (Project Maintainer 2026-12-30)."""
    import io
    from PIL import Image
    pic = np.array(Image.open(PICTURES / f'glow_eighth/{name}.png').convert('RGBA')).astype(float)
    deep, pale = np.array([36, 173, 185]), np.array([104, 236, 242])
    pic[..., :3] = 255 - (255 - pic[..., :3]) * (255 - pale) / (255 - deep)
    data = io.BytesIO()
    Image.fromarray(np.clip(pic, 0, 255).astype('uint8'), 'RGBA').save(data, 'PNG', optimize=True)
    return data.getvalue()


def files_for(out):
    files = {}
    for name in (FLOOR, 'marble_side', 'belt_side', 'seat_side', 'seat_top', 'pillar_foot', 'pillar_shaft', 'pillar_head', 'pillar_end', 'belt_glow', 'seat_glow', 'pillar_glow'):
        files[f'textures/block/star_altar/{name}.png'] = bright(name) if name.endswith('_glow') else (PICTURES / f'{name}.png').read_bytes()
        if name.endswith('_glow'):
            files[f'textures/block/star_altar/{name}.png.mcmeta'] = {'animation': {'frametime': 2}}
    for name in ('star_idle', 'star_aim', 'star_set', 'star_done', 'line_guide', 'line_linked', 'line_error', 'line_done', 'altar_ring'):
        files[f'textures/effect/rites/{name}.png'] = (PICTURES / f'{name}.png').read_bytes()
    for path, pic in [(f'textures/gui/rites/{name}.png', pic) for name, pic in charts()]:
        pic.save(out / Path(path).name)
        files[path] = (out / Path(path).name).read_bytes()
    put = lambda name, one: files.update({f'models/block/star_altar/{name}.json': one})
    put('tile', cube(FLOOR, 'marble_side'))
    put('belt_off', cube(FLOOR, 'belt_side'))
    put('belt_on', cube(FLOOR, 'belt_side', 'belt_glow'))
    put('seat_off', cube('seat_top', 'seat_side'))
    put('seat_on', cube('seat_top', 'seat_side', 'seat_glow'))
    for part in ('foot', 'shaft', 'head'):
        put(f'pillar_{part}_off', pillar(part, False))
        put(f'pillar_{part}_on', pillar(part, True))
    files.update(wand_files(out))
    shown = {'gui': {'rotation': [30, 225, 0], 'translation': [0, 0, 0], 'scale': [.62] * 3}, 'ground': {'translation': [0, 3, 0], 'scale': [.25] * 3}, 'fixed': {'scale': [.5] * 3},
             'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [.375] * 3}, 'firstperson_righthand': {'rotation': [0, 45, 0], 'scale': [.4] * 3}}
    for part in ('lens', 'table'):
        for look in LOOKS:
            file = f'star_altar_{part}_{look}'
            files[f'models/item/machine/{file}.obj'] = (out / f'{file}.obj').read_text()
            files[f'models/item/machine/{file}.mtl'] = re.sub(r'map_Kd (\w+)\.png', r'map_Kd egsf:item/machine/\1', (out / f'{file}.mtl').read_text())
            files[f'textures/item/machine/{file}.png'] = (out / f'{file}.png').read_bytes()
            put(f'{part}_{look}', {'credit': SAY, 'parent': 'minecraft:block/block', 'loader': 'forge:obj', 'model': f'egsf:models/item/machine/{file}.obj', 'flip_v': True, 'automatic_culling': False,
                                   'render_type': 'minecraft:solid', 'transform': {'translation': [.5, 0, .5]}, 'textures': {'particle': f'egsf:item/machine/{file}'}, 'display': shown})
    return files


def main():
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new('RGB', (2000, 700))
    for i, (part, shape) in enumerate((('lens', lens), ('table', table))):
        for k, look in enumerate(LOOKS):
            p, s = painted({'body': shape()}, [('body',)], {**METAL, **LOOKS[look]}, SHINES[look], density=30, scale=SCALE, spill=((16, 48, 54), (0, 0, 0)), width=256, dull=('dark',), **CLEAN)
            write_obj(out, f'star_altar_{part}_{look}', p, s, still=('body',), by='build_star_altar.py', lift=.3)
            print(part, look, len(s['body']), 'faces')
            sheet.paste(render(p, s['body'], 215, 26, 430, (500, 700), (0, .4, 0), False, SHINES[look], .3), (1000 * i + 500 * k, 0))
    sheet.save(out / 'preview.png')
    look_at = Image.new('RGB', (1500, 900))
    for k, (look, (up, ice)) in enumerate(CRYSTALS.items()):
        parts = wand(up)
        p, s = painted(parts, [(n,) for n in parts], {**METAL, **ice}, () if look == 'idle' else tuple(ice), density=40, scale=SCALE, spill=((16, 48, 54), (0, 0, 0)), width=256, dull=('dark',), **CLEAN)
        write_obj(out, 'rite_wand_' + look, p, s, still=tuple(parts), by='build_star_altar.py', lift=.3)
        look_at.paste(render(p, s['body'] + s['shell'], 215, 14, 520, (500, 900), (0, .15, 0), False, () if look == 'idle' else tuple(ice), .3), (500 * k, 0))
    look_at.save(out / 'wand.png')
    if '--ship' in sys.argv:
        files = files_for(out)
        for path, data in files.items():
            (HOME / path).parent.mkdir(parents=True, exist_ok=True)
            (HOME / path).write_bytes((json.dumps(data, indent=1) + '\n').encode() if isinstance(data, dict) else data.encode() if isinstance(data, str) else data)
        print(len(files), 'files,', sum((HOME / path).stat().st_size for path in files) // 1024, 'KB')


if __name__ == '__main__':
    main()
