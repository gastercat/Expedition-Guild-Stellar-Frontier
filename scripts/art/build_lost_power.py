#!/usr/bin/env python3
"""What helps on the moon until the power is back, after rena's bow A, beacon B and battery A
(.claude/art-briefs/lost_power, picked by the Project Maintainer 2026-12-30).

    python3 scripts/art/build_lost_power.py <folder> [--ship]

The bow is drawn on the sheet of build_thunder_bow.py (its units, grip, string and full draw), so
that the hand and the arms of that bow fit this one tick by tick: kubejs/client_scripts/
eg_thunder_bow_aim.js plays them for both. The beacon is a block; its crystal is a model of
egsf:machine_part (kubejs/client_scripts/eg_mana_beacon.js). The pictures of the battery and
of the bow in a slot are rena's.
--ship also writes everything into kubejs/assets/egsf.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import build_thunder_bow as tb  # noqa: E402
from build_outpost_things import mirrored  # noqa: E402
from build_star_printer import CLEAN, CLEAR, METAL, SCALE, bar, gem  # noqa: E402
from obj_model import Mesh, painted, render, write_obj  # noqa: E402

HOME = Path(__file__).parents[2] / 'kubejs/assets/egsf'
BRIEF = Path(__file__).parents[2] / '.claude/art-briefs/lost_power'
AXLE, POCKET = (684, 146), (358, 312)       # on the sheet; the wheel's back is where the string hangs
RIM = 1.65                                  # units
INK = {**METAL, 'grip': (34, 36, 48), 'cord': (30, 34, 46), 'line': (92, 225, 230), 'glow': (150, 244, 250)}


# ---- the bow: the upper half, and the middle
def riser():
    m = Mesh()
    tb.bar(m, [(338, 652, 19), (300, 600, 20), (262, 528, 21), (258, 420, 21), (300, 356, 20), (352, 312, 18)], .52, 'shell', bevel=(.14, .14), steps=1)
    for y in (512, 432):                                                         # holes that make it light
        tb.plate(m, [(252, y - 12), (268, y - 12), (268, y + 12), (252, y + 12)], .55, 'dark', low=.5, bevel=(.02, .02))
    tb.bar(m, [(352, 640, 8), (376, 500, 8), (380, 400, 8), (366, 330, 8)], .3, 'navy', steps=2)
    tb.bar(m, [(379, 420, 10), (374, 352, 10)], .36, 'gold', steps=1)
    tb.plate(m, [(322, 334), (366, 350), (402, 312), (384, 280), (334, 284)], .7, 'navy', bevel=(.12, .14))       # the pocket that holds the limb
    return m


def limb():
    m = Mesh()
    for low, high in ((.32, .62),):                                              # two rails, a gap between them
        tb.bar(m, [(356, 306, 12), (430, 254, 12), (520, 186, 12), (600, 158, 12), (AXLE[0], AXLE[1], 13)], high, 'navy', low=low, bevel=(.08, .1), steps=2)
    tb.disc(m, *AXLE, .34, .6, .74, 'gold')
    tb.disc(m, *AXLE, .16, .72, .84, 'steel', 6)
    return m


def wheel():
    m, (x, y) = Mesh(), AXLE
    tb.ringed(m, x, y, RIM - .28, RIM, .24, 'cord', 16)
    tb.ringed(m, x, y, RIM - .52, RIM - .28, .28, 'gold', 16)
    tb.ringed(m, x, y, 0.3, RIM - .52, .2, 'navy', 16)
    for a in (40, 160, 280):                                                     # so that one sees it turn
        t = np.radians(a)
        at = (x + np.cos(t) * .8 * tb.UNIT, y - np.sin(t) * .8 * tb.UNIT)
        tb.disc(m, *at, .17, .18, .24, 'steel', 6)
    return m


def handle():
    m = Mesh()
    tb.plate(m, [(318, 640), (364, 640), (360, 690), (356, 731), (360, 772), (364, 822), (318, 822), (314, 772), (316, 731), (314, 690)], .62, 'grip', bevel=(.22, .22))
    for y in (636, 826):
        tb.plate(m, [(312, y - 9), (370, y - 9), (370, y + 9), (312, y + 9)], .66, 'gold', bevel=(.06, .08))
    m.box((*tb.pt(372, 684), -.3), (*tb.pt(326, 677), 1.0), 'gold')              # the arrow rests here
    m.box((*tb.pt(204, 596), .74), (*tb.pt(384, 586), 1.06), 'steel')            # the sight: a rod, a post, one small light
    m.box((*tb.pt(206, 590), .74), (*tb.pt(196, 552), 1.06), 'gold')
    m.box((*tb.pt(208, 552), .68), (*tb.pt(194, 538), 1.12), 'glow')
    return m


def arrow():
    m, Q = Mesh(), tb.ry(-90)
    long = tb.ARROW
    m.lathe([(0, .3), (.12, .3), (.12, long - 1.2), (0, long - 1.2)], 'steel', 6, Q=Q)
    m.lathe([(0, -.1), (.2, 0), (.2, .5), (.12, .6)], 'gold', 6, Q=Q)
    m.lathe([(0, long - 1.5), (.4, long - 1.3), (0, long + .6)], 'steel', 4, Q=Q)
    for k in range(3):
        R = tb.rx(120 * k)
        m.solid([R @ np.array(p) for p in ((-.8, .1, -.04), (-3.4, .1, -.04), (-2.9, .8, -.04), (-.9, .8, -.04), (-.8, .1, .04), (-3.4, .1, .04), (-2.9, .8, .04), (-.9, .8, .04))], 'navy')
    return m


def bow_parts():
    m = Mesh()
    m.lathe([(0, -.3), (.2, 0), (0, .3)], 'gold', 4, Q=tb.rx(90))
    parts = {'riser': riser(), 'limb': limb(), 'wheel': wheel(), 'handle': handle(), 'arrow': arrow(), 'nock': m,
             'string': tb.rod([(0, 0), (.1, 0), (.1, 1), (0, 1)], 'cord'), 'cable': tb.rod([(0, 0), (.06, 0), (.06, 1), (0, 1)], 'cord', 4)}
    for part in parts.values():
        part.faces = [f for f in part.faces if max(np.linalg.norm(np.cross(f[0][1] - f[0][0], f[0][2] - f[0][0])), np.linalg.norm(np.cross(f[0][2] - f[0][0], f[0][3] - f[0][0]))) > 1e-5]
    return parts


def star_parts():
    """What a star at the altar adds: the string and a ring round each wheel, of light, over those of the bow
    (rena's bow A of .claude/art-briefs/grade_d_powers)."""
    parts = {n: Mesh() for n in ('riser', 'limb', 'handle', 'arrow', 'nock', 'cable')}
    m, (x, y) = Mesh(), AXLE
    tb.ringed(m, x, y, RIM - .5, RIM - .22, .34, 'halo', 20)
    tb.ringed(m, x, y, RIM - .02, RIM + .1, .3, 'halo', 20)
    parts['wheel'] = m
    parts['string'] = tb.rod([(0, 0), (.125, 0), (.125, 1), (0, 1)], 'beam')
    return parts


def bow_at(parts, tick):
    """All of it at a tick of the draw, in blocks."""
    p = tb.draw_of(tick)
    nock = np.array([*tb.pt(tb.STRING + (tb.DRAWN - tb.STRING) * p, tb.NOCK_Y), 0])
    bend = tb.about(POCKET, -tb.BEND * p)
    axle = bend[0] @ np.array([*tb.pt(*AXLE), 0]) + bend[1]
    out = {'riser': list(parts['riser']), 'handle': list(parts['handle']), 'limb': tb.apply(bend, parts['limb']), 'wheel': tb.apply(tb.then(tb.about(AXLE, -tb.ROLL * p), bend), parts['wheel'])}
    for n in ('riser', 'limb', 'wheel'):
        out[n + '_low'] = tb.apply((tb.FLIP, 0), out[n])
    for s, n in ((1, 'up'), (-1, 'low')):
        hub = axle * (1, s, 1)
        to = nock - hub                                                          # the string leaves the wheel where it is a tangent
        far, a = np.hypot(to[0], to[1]), np.arctan2(to[1], to[0])
        t = a + s * np.arccos(min(1, RIM / far))
        out['string_' + n] = tb.apply(tb.between(hub + RIM * np.array([np.cos(t), np.sin(t), 0]), nock), parts['string'])
        z = np.array([0, 0, .42 * s * tb.DEEP])
        out['cable_' + n] = tb.apply(tb.between(hub + (-RIM * .8, -.3 * s, 0) + z, axle * (1, -s, 1) + (-.2, 0, 0) + z), parts['cable'])
    out['nock'] = tb.apply((np.eye(3), nock), parts['nock'])
    if tick:
        out['arrow'] = tb.apply((np.eye(3), nock), parts['arrow'])
    return {n: [(q * tb.SIZE, *more) for q, *more in faces] for n, faces in out.items()}


# ---- the beacon, in sixteenths of a block
LOOKS = {
    'on': {'line': (92, 225, 230), 'glow': (150, 244, 250), 'ice1': (226, 252, 253), 'ice2': (146, 226, 232), 'ice3': (84, 188, 200), 'ice4': (44, 140, 158)},
    'off': {'line': (38, 62, 76), 'glow': (44, 70, 84), 'ice1': (96, 128, 142), 'ice2': (74, 104, 120), 'ice3': (56, 82, 98), 'ice4': (40, 60, 76)}}
SHINES = {'on': tuple(LOOKS['on']), 'off': ()}


def beacon():
    m, crystal, heart = Mesh(), Mesh(), Mesh()
    m.box((-6.6, 0, -6.6), (6.6, 1.8, 6.6), 'navy')
    m.box((-6.3, 1.8, -6.3), (6.3, 2.4, 6.3), 'gold')
    m.box((-5, 2.4, -5), (5, 4.6, 5), 'shell')
    m.box((-1.9, 2.8, -5.3), (1.9, 4.2, -4.9), 'dark')
    m.box((-1.4, 3.2, -5.45), (1.4, 3.8, -5.2), 'glow')
    m.box((-1.3, 4.6, -1.3), (1.3, 11, 1.3), 'steel')
    m.box((-.55, 11, -.55), (.55, 16.4, .55), 'glow')
    m.box((-2.6, 16.2, -2.6), (2.6, 18, 2.6), 'navy')
    m.box((-2.3, 18, -2.3), (2.3, 18.7, 2.3), 'gold')
    m.box((-1.5, 18.7, -1.5), (1.5, 19, 1.5), 'line')
    for s in (-1, 1):                                                            # the two arms that hold it up
        bar(m, (2.3 * s, 4.4, 0), (4.9 * s, 12, 0), 2, 1.5, 'navy', (0, 0, 1))
        bar(m, (4.9 * s, 11.6, 0), (3.4 * s, 22.4, 0), 2.24, 1.76, 'shell', (0, 0, 1))
        bar(m, (3.85 * s, 15.2, 0), (2.85 * s, 22, 0), 1.2, .5, 'gold', (0, 0, 1))
    gem(crystal, [(0, -3.8), (2.5, 0), (2, 2), (0, 6)])                          # round its own middle; the client lifts it
    gem(heart, [(0, -1.7), (1.05, .3), (.85, 1.4), (0, 3.2)])                    # the light in it, seen through the shell
    return {'body': mirrored(m), 'crystal': crystal, 'heart': heart}


HANG = {'on': 24.4, 'off': 22.2}            # how high the middle of the crystal is; also in the client script


def glow(path):
    """A soft round light, white on nothing: the client gives it its colour and turns it to the camera."""
    from PIL import Image
    y, x = np.mgrid[0:32, 0:32]
    far = np.hypot(x - 15.5, y - 15.5) / 16
    alpha = np.clip(1 - far, 0, 1) ** 2.2 * 255
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.dstack([np.full((32, 32, 3), 255), alpha]).astype('uint8'), 'RGBA').save(path)


def files_for(out, names):
    from PIL import Image
    files = {}
    say = 'Expedition Guild, scripts/art/build_lost_power.py'
    for i, tick in enumerate(tb.TICKS):
        files[f'models/item/lunar_bow/star_{i}.obj'] = (out / f'lunar_bow_star_{i}.obj').read_text().replace(f'mtllib lunar_bow_star_{i}.mtl', 'mtllib star.mtl')
        files[f'models/item/lunar_bow/{i}.obj'] = (out / f'lunar_bow_{i}.obj').read_text().replace(f'mtllib lunar_bow_{i}.mtl', 'mtllib lunar_bow.mtl')
        files[f'models/item/lunar_bow/{i}.json'] = {'credit': say, 'loader': 'forge:obj', 'model': f'egsf:models/item/lunar_bow/{i}.obj', 'flip_v': True, 'automatic_culling': False, 'gui_light': 'front',
                                                    'render_type': 'minecraft:solid', 'transform': {'translation': [.5, .5, .5]}, 'textures': {'particle': 'egsf:item/lunar_bow'}, 'display': tb.display(tick)}
    files['models/item/lunar_bow/lunar_bow.mtl'] = (out / 'lunar_bow_0.mtl').read_text().replace('map_Kd lunar_bow_0.png', 'map_Kd egsf:item/lunar_bow')
    files['models/item/lunar_bow/star.mtl'] = (out / 'lunar_bow_star_0.mtl').read_text().replace('map_Kd lunar_bow_star_0.png', 'map_Kd egsf:item/lunar_bow_star')
    files['textures/item/lunar_bow_star.png'] = (out / 'lunar_bow_star_0.png').read_bytes()
    files['textures/item/star_bow_icon.png'] = (BRIEF.parent / 'grade_d_powers/star_bow_icon.png').read_bytes()
    files['textures/item/lunar_bow.png'] = (out / 'lunar_bow_0.png').read_bytes()
    glow(out / 'crystal_glow.png')
    files['textures/effect/crystal_glow.png'] = (out / 'crystal_glow.png').read_bytes()
    files['textures/item/lunar_bow_icon.png'] = (BRIEF / 'lunar_bow_icon.png').read_bytes()
    for i in range(len(tb.TICKS)):                                               # in a slot the bow is only lines: there a picture of it
        name = f'models/item/lunar_bow/{i}.json'
        bow = files[name]
        light = {**{k: v for k, v in bow.items() if k not in ('credit', 'display')}, 'model': f'egsf:models/item/lunar_bow/star_{i}.obj', 'textures': {'particle': 'egsf:item/lunar_bow_star'}}
        both = {'loader': 'forge:composite', 'gui_light': 'front', 'textures': {'particle': 'egsf:item/lunar_bow'}, 'children': {'bow': {k: v for k, v in bow.items() if k not in ('credit', 'display')}, 'light': light}, 'display': bow['display']}
        files[f'models/item/lunar_bow/star_{i}.json'] = {'credit': say, 'loader': 'forge:separate_transforms', 'gui_light': 'front', 'base': both, 'perspectives': {'gui': {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'egsf:item/star_bow_icon'}}}}
        files[name] = {'credit': say, 'loader': 'forge:separate_transforms', 'gui_light': 'front', 'base': files[name], 'perspectives': {'gui': {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'egsf:item/lunar_bow_icon'}}}}
    files['models/item/lunar_bow.json'] = {**files['models/item/lunar_bow/0.json'], 'overrides': [
        {'predicate': {'pulling': 1, **({'pull': round(t / 20 - .02, 3)} if t > 1 else {})}, 'model': f'egsf:item/lunar_bow/{i}'} for i, t in enumerate(tb.TICKS) if i] + [
        {'predicate': {'egsf:star': 1, **({'pulling': 1} if i else {}), **({'pull': round(t / 20 - .02, 3)} if t > 1 else {})}, 'model': f'egsf:item/lunar_bow/star_{i}'} for i, t in enumerate(tb.TICKS)]}

    def one(file, show, middle, kind='solid', skin='', **more):
        return {'credit': say, **more, 'loader': 'forge:obj', 'model': f'egsf:models/item/machine/{file}{skin}.obj', 'flip_v': True, 'automatic_culling': False, 'render_type': 'minecraft:' + kind,
                'transform': {'translation': middle}, 'textures': {'particle': f'egsf:item/machine/{file}'}, 'visibility': {n: n in show for n in names}}
    for look in LOOKS:
        file = 'mana_beacon_' + look
        obj, mtl = (out / f'{file}.obj').read_text(), re.sub(r'map_Kd (\w+)\.png', r'map_Kd egsf:item/machine/\1', (out / f'{file}.mtl').read_text())
        files[f'models/item/machine/{file}.obj'], files[f'models/item/machine/{file}.mtl'] = obj, mtl
        files[f'models/item/machine/{file}_glass.obj'], files[f'models/item/machine/{file}_glass.mtl'] = obj.replace(f'{file}.mtl', f'{file}_glass.mtl'), mtl.replace('machine/' + file, f'machine/{file}_glass')
        files[f'textures/item/machine/{file}.png'] = (out / f'{file}.png').read_bytes()
        clear = Image.open(out / f'{file}.png').convert('RGBA')
        clear.putalpha(CLEAR)
        clear.save(out / f'{file}_glass.png')
        files[f'textures/item/machine/{file}_glass.png'] = (out / f'{file}_glass.png').read_bytes()
        files[f'models/block/{file}.json'] = one(file, ('body',), [.5, 0, .5], parent='minecraft:block/block')
        files[f'models/item/machine/mana_crystal_{look}.json'] = one(file, ('crystal',), [.5, .5, .5], 'translucent', '_glass')
        files[f'models/item/machine/mana_heart_{look}.json'] = one(file, ('heart',), [.5, .5, .5])
    files['models/item/mana_beacon.json'] = one('mana_beacon_on', ('body',), [.5, 0, .5], parent='minecraft:block/block', display={
        'gui': {'rotation': [20, 205, 0], 'translation': [0, -2.6, 0], 'scale': [.58] * 3}, 'ground': {'translation': [0, 2, 0], 'scale': [.25] * 3}, 'fixed': {'translation': [0, -3, 0], 'scale': [.5] * 3}})
    levels = ('empty', 'half', 'full')
    for kind, folder in (('mana', BRIEF), ('star', BRIEF.parent / 'grade_d_powers')):      # star: with a star in it, after grade D
        for level in levels:
            files[f'textures/item/{kind}_battery_{level}.png'] = (folder / f'{kind}_battery_{level}.png').read_bytes()
            files[f'models/item/{kind}_battery_{level}.json'] = {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'egsf:item/{kind}_battery_{level}'}}
    del files['models/item/mana_battery_empty.json']
    files['models/item/mana_battery.json'] = {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'egsf:item/mana_battery_empty'}, 'overrides': [
        {'predicate': {**({'egsf:star': 1} if kind == 'star' else {}), 'egsf:mana': at}, 'model': f'egsf:item/{kind}_battery_{level}'}
        for kind in ('mana', 'star') for level, at in zip(levels, (0, .02, .6)) if (kind, level) != ('mana', 'empty')]}
    return files


def main():
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    parts = bow_parts()
    pic, shown = painted(parts, [(n,) for n in parts], INK, ('glow',), density=36, scale=tb.FINE, spill=((16, 48, 54), (0, 0, 0)), width=512, dull=('grip', 'cord', 'dark'), **CLEAN)
    shown = {n: [(q / tb.FINE, *more) for q, *more in faces] for n, faces in shown.items()}
    for i, tick in enumerate(tb.TICKS):
        at = bow_at(shown, tick)
        write_obj(out, f'lunar_bow_{i}', pic, at, still=tuple(at), by='build_lost_power.py', lift=.3)
    parts = star_parts()
    lit = [n for n in parts if n in ('wheel', 'string')]
    star_pic, light = painted({n: parts[n] for n in lit}, [(n,) for n in lit], {**INK, 'halo': (92, 225, 230), 'beam': (190, 250, 253)}, ('halo', 'beam'), density=16, scale=tb.FINE, width=128, **CLEAN)
    light = {**{n: [] for n in parts}, **{n: [(q / tb.FINE, *more) for q, *more in faces] for n, faces in light.items()}}
    for i, tick in enumerate(tb.TICKS):
        at = {n: faces for n, faces in bow_at(light, tick).items() if faces}
        write_obj(out, f'lunar_bow_star_{i}', star_pic, at, still=tuple(at), by='build_lost_power.py')
    look = Image.new('RGB', (1000, 700))
    for k, tick in enumerate((0, 20)):
        look.paste(render(star_pic, [f for p in bow_at(light, tick).values() for f in p], 0, 0, 420, (500, 700), (.1, 0, 0), False, ('halo', 'beam')), (500 * k, 0))
    look.save(out / 'star.png')
    sheet = Image.new('RGB', (2000, 1400))
    for k, (tick, yaw, pitch) in enumerate(((0, 0, 0), (0, 40, 12), (20, 0, 0), (20, 40, 12))):
        sheet.paste(render(pic, [f for p in bow_at(shown, tick).values() for f in p], yaw, pitch, 420, (500, 700), (.1, 0, 0), False, ('glow',), .3), (500 * k, 0))
    names, count = None, {'bow': sum(map(len, bow_at(shown, 20).values()))}
    for k, look in enumerate(('on', 'off')):
        parts = beacon()
        names = tuple(parts)
        p, s = painted(parts, [(n,) for n in parts], {**METAL, **LOOKS[look]}, SHINES[look], density=32, scale=SCALE, spill=((16, 48, 54), (0, 0, 0)), width=256, dull=('dark',), **CLEAN)
        write_obj(out, 'mana_beacon_' + look, p, s, still=names, by='build_lost_power.py', lift=.3)
        faces = s['body'] + [(q + np.array([0, HANG[look] * SCALE, 0]), *more) for part in ('crystal', 'heart') for q, *more in s[part]]
        count[look] = len(faces)
        for j, (yaw, pitch) in enumerate(((180, 6), (215, 24))):
            sheet.paste(render(p, faces, yaw, pitch, 330, (500, 700), (0, .9, 0), look == 'off' and j == 1, SHINES[look], .3), (1000 * k + 500 * j, 700))
    sheet.save(out / 'preview.png')
    print(count)
    if '--ship' in sys.argv:
        files = files_for(out, names)
        for path, data in files.items():
            (HOME / path).parent.mkdir(parents=True, exist_ok=True)
            (HOME / path).write_bytes((json.dumps(data, indent=1) + '\n').encode() if isinstance(data, dict) else data.encode() if isinstance(data, str) else data)
        print(len(files), 'files,', sum((HOME / path).stat().st_size for path in files) // 1024, 'KB')


if __name__ == '__main__':
    main()
