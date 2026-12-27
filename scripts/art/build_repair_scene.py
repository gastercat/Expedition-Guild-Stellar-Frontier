"""The repair bench's scene: the hammer and the arms that swing it.

  python3 scripts/art/build_repair_scene.py [preview.png]

Writes kubejs/assets/egsf/models/item/repair_hammer.json (our own boxes with
vanilla textures) and player_animation/repair_hammer.json, played by
kubejs/client_scripts/eg_repair_bench_scene.js. Space and helpers are those of
build_triform_poses.py. The numbers in SCENE are shared with that script and
with server_scripts/eg_guild_repair.js; keep them in step.
"""
import itertools
import json
import math
import sys

import numpy as np

import build_triform_poses as poses

ITEM = 'kubejs/assets/egsf/models/item/repair_hammer.json'
OUT = 'kubejs/assets/egsf/player_animation/repair_hammer.json'
# blocks: where the player stands and the weapon lies, from the bench's middle,
# and the height of the weapon
SCENE = {'stand': .95, 'weapon': .18, 'height': .76}
HITS = (12, 19, 26)
END, STOP = 31, 36
UNIT = 16 / .9375                                   # model units in a block
TARGET = np.array([0, 24 - SCENE['height'] * UNIT, -(SCENE['stand'] - SCENE['weapon']) * UNIT])
LEAN = 30


def box(a, b, texture):
    return {'from': a, 'to': b, 'faces': {s: {'texture': texture, 'uv': [0, 0, min(16, round(u, 2)), min(16, round(v, 2))]} for s, u, v in (
        ('north', b[0] - a[0], b[1] - a[1]), ('south', b[0] - a[0], b[1] - a[1]), ('east', b[2] - a[2], b[1] - a[1]),
        ('west', b[2] - a[2], b[1] - a[1]), ('up', b[0] - a[0], b[2] - a[2]), ('down', b[0] - a[0], b[2] - a[2]))}}


def hammer():
    """Upright, its head along z."""
    return {'textures': {'wood': 'minecraft:block/stripped_spruce_log', 'iron': 'minecraft:block/iron_block', 'gold': 'minecraft:block/gold_block', 'particle': 'minecraft:block/iron_block'},
            'elements': [box([7.25, 0, 7.25], [8.75, 12, 8.75], '#wood'), box([7, 0, 7], [9, 1.5, 9], '#gold'), box([6, 11, 5.5], [10, 15, 10.5], '#gold'),
                         box([5.5, 10.5, 3.5], [10.5, 15.5, 5.5], '#iron'), box([5.5, 10.5, 10.5], [10.5, 15.5, 12.5], '#iron')],
            'display': {'thirdperson_righthand': {'rotation': [0, 0, 0], 'translation': [0, 4, 0], 'scale': [.7, .7, .7]},
                        'firstperson_righthand': {'rotation': [0, 0, 0], 'translation': [0, 3, 0], 'scale': [.6, .6, .6]},
                        'gui': {'rotation': [30, 135, 0], 'translation': [0, 0, 0], 'scale': [.9, .9, .9]},
                        'ground': {'rotation': [0, 0, 0], 'translation': [0, 3, 0], 'scale': [.4, .4, .4]}}}


def held():
    """As poses.in_hand, for the hammer: grip and middle of the head first."""
    d = hammer()['display']['thirdperson_righthand']
    points = np.array([[8, 2.5, 8], [8, 13, 8], [8, 13, 3.5], [8, 13, 12.5]], float) - 8
    return np.eye(3), points * d['scale'][0] + d['translation']


WEAPON = held()


def limbs(arm, blade):
    """Body leaning over the bench, hammer as given, left hand on the weapon."""
    out = poses.solve((0, LEAN, arm, blade, (.15, .35)), WEAPON)
    left = out['leftArm'][0]
    out['leftArm'] = (left, poses.aim(TARGET + [4.5, -1, 2] - left))
    return out


def head_of(arm, blade):
    out = limbs(arm, blade)
    m = {k: (np.array(p), poses.turn(*a) if a is not None else np.eye(3)) for k, (p, a) in out.items()}
    return poses.placed(m, WEAPON)


def strike():
    """The arm that brings the hammer's face down on the weapon."""
    best = None
    for side, down, blade_side, blade_down in itertools.product(range(-40, 41, 4), range(0, 76, 4), range(-50, 21, 5), range(-20, 41, 5)):
        points = head_of((side, down), (blade_side, blade_down))
        face = max(points[2], points[3], key=lambda p: p[1])
        miss = np.linalg.norm(face - (TARGET + [0, -.6, 0])) + .02 * abs(blade_side) + .02 * abs(blade_down)
        if best is None or miss < best[0]:
            best = (miss, (side, down), (blade_side, blade_down), face)
    return best


def build():
    miss, arm, blade, face = strike()
    print('strike: arm', arm, 'hammer', blade, 'face misses the weapon by', np.round(face - TARGET, 1), 'units')
    raised = ((arm[0] + 12, arm[1] - 34), (blade[0] + 16, blade[1] - 34))
    rest = ((arm[0] + 18, arm[1] - 14), (blade[0] + 14, blade[1] - 24))
    keys = {6: raised, HITS[0] - 2: raised}
    for i, hit in enumerate(HITS):
        keys[hit] = (arm, blade)
        if i + 1 < len(HITS):
            keys[hit + 2] = ((arm[0] + 5, arm[1] - 16), (blade[0] + 6, blade[1] - 16))
            keys[hit + 5] = raised
    keys[END] = rest
    moves, last, frames = [], {}, {}
    ticks = sorted(keys)
    for t in range(ticks[0], ticks[-1] + 1):
        a, b = max(q for q in ticks if q <= t), min(q for q in ticks if q >= t)
        k = (t - a) / (b - a) if b > a else 0
        k = k * k if b in HITS else k                       # the blow gathers speed
        now = [tuple(np.array(x) + (np.array(y) - np.array(x)) * k) for x, y in zip(keys[a], keys[b])]
        frames[t] = limbs(*now)
        for limb, (place, turned) in frames[t].items():
            value = dict(zip('xyz', (round(float(v), 3) for v in place)))
            if turned is not None:
                if limb in last:
                    old = last[limb]
                    other = [turned[0] + math.pi, math.pi - turned[1], turned[2] + math.pi]
                    near = [[v + 2 * math.pi * round((o - v) / (2 * math.pi)) for v, o in zip(q, old)] for q in (turned, other)]
                    turned = min(near, key=lambda q: sum((x - y) ** 2 for x, y in zip(q, old)))
                last[limb] = turned
                value |= dict(zip(('pitch', 'yaw', 'roll'), (round(float(v), 4) for v in turned)))
            moves.append({'tick': t, 'easing': 'LINEAR', 'turn': 0, limb: value})
    with open(ITEM, 'w') as f:
        json.dump(hammer(), f, indent=2); f.write('\n')
    with open(OUT, 'w') as f:
        # 3: up to 2 a torso means the whole body, in blocks (AnimationJson in player-animation-lib 1.0.2)
        json.dump({'version': 3, 'name': 'repair_hammer', 'author': 'Expedition Guild', 'description': 'Made by scripts/art/build_repair_scene.py. The blows land at ticks 12, 19 and 26.',
                   'emote': {'isLoop': 'false', 'returnTick': 0, 'beginTick': 6, 'endTick': END, 'stopTick': STOP, 'degrees': False, 'moves': moves}}, f, indent=2); f.write('\n')
    return frames


def camera(eye, look):
    f = poses.unit(np.array(look) - eye); right = poses.unit(np.cross([0, 1, 0], f)); up = np.cross(f, right)
    return np.array(eye), np.stack([right, up, f])


def picture(path, frames):
    """First person from the scene's camera and over the shoulder; blocks, the player looks along +z."""
    from PIL import Image, ImageDraw
    w, h, ticks = 360, 240, (6, 12, 14, 17, 19, 31)
    img = Image.new('RGB', (w * len(ticks), h * 2), (38, 36, 56)); pen = ImageDraw.Draw(img)
    def world(p): return np.array([-p[0] / UNIT, (24 - p[1]) / UNIT, -p[2] / UNIT - SCENE['stand']])
    views = (camera([0, 1.42, -.62], [0, .74, -.18]), camera([.8, 1.85, -1.35], [0, .95, -.3]))
    bench = [(x, .72, z) for x in (-.5, .5) for z in (-.5, .5)]
    for row, (eye, axes) in enumerate(views):
        for col, t in enumerate(ticks):
            def at(p):
                q = axes @ (np.array(p) - eye)
                return None if q[2] < .05 else (col * w + w / 2 + q[0] / q[2] * h * .71, row * h + h / 2 - q[1] / q[2] * h * .71)
            def line(a, b, c, n):
                pts = [at(a + (np.array(b) - a) * k) for k in np.linspace(0, 1, 12)]
                for u, v in zip(pts, pts[1:]):
                    if u and v and col * w <= u[0] < (col + 1) * w and row * h <= u[1] < (row + 1) * h: pen.line([u, v], fill=c, width=n)
            for a, b in ((0, 1), (1, 3), (3, 2), (2, 0)): line(np.array(bench[a]), bench[b], (110, 90, 170), 3)
            star = np.array([0, 1.16, 0])
            for d in ((.28, 0, 0), (0, .28, 0), (0, 0, .28)): line(star - d, star + d, (190, 130, 255), 2)
            for i in range(24):
                line(star + [.37 * math.cos(i * .262), 0, .37 * math.sin(i * .262)], star + [.37 * math.cos(i * .262 + .262), 0, .37 * math.sin(i * .262 + .262)], (230, 170, 70), 1)
            spot = np.array([0, SCENE['height'], -SCENE['weapon']])
            line(spot + [-.2, 0, -.2], spot + [.2, 0, .2], (120, 225, 240), 7)
            m = {k: (np.array(p), poses.turn(*a) if a is not None else np.eye(3)) for k, (p, a) in frames[t].items()}
            for limb, c in (('leftArm', (240, 200, 90)), ('rightArm', (240, 130, 80))):
                p, r = m[limb]; line(world(p), world(p + r @ [0, 10, 0]), c, 14 if row == 0 else 8)
            if row: line(world(m['torso'][0]), world(m['torso'][0] + m['torso'][1] @ [0, 12, 0]), (90, 170, 120), 16)
            q = poses.placed(m, WEAPON); line(world(q[0]), world(q[1]), (150, 110, 70), 5); line(world(q[2]), world(q[3]), (215, 215, 225), 12)
            pen.text((col * w + 5, row * h + 4), f'tick {t}', fill=(255, 255, 255))
    img.save(path)


if __name__ == '__main__':
    made = build()
    if len(sys.argv) > 1:
        picture(sys.argv[1], made)
