"""Writes the arm and body animations of the transforming weapon's skills
(kubejs/assets/egsf/player_animation/triform_{sweep,spin,haul,whirl,plant,reap,shot,pin}.json, played by
kubejs/client_scripts/eg_vanguard_forms_pose.js).

  python3 scripts/art/build_triform_poses.py [preview.png]

A key says where things point, seen from the player, in degrees: 0 is ahead,
positive is to the right, 180 is behind. From that and the weapon model's own
place in the hand this works out the limb angles playerAnimator wants. It also
says how far the weapon stays from the body, in model units (16 to a block).

Player model space: x is the player's left, y is down, z is behind. Limb
positions in the files are absolute, angles turn x first, then y, then z.
"""
import json
import math
import sys

import numpy as np

OUT = 'kubejs/assets/egsf/player_animation/triform_{}.json'
MODEL = 'kubejs/assets/egsf/models/item/triform/{}.json'
REACH = (-6, 14, .25)                                  # along the shaft, from the right hand
GRIP = {'greatsword': -9.5, 'claw_spear': -4.5, 'banner_spear': -4.5, 'scythe': -9, 'chain_blade_out_4': None}   # None: the bar called grip       # PROBE in build_triform.py
BOXES = {'torso': ((-4, 0, -2), (4, 12, 2)), 'head': ((-4, -8, -4), (4, 0, 4)),
         'leftLeg': ((-2, 0, -2), (2, 12, 2)), 'rightLeg': ((-2, 0, -2), (2, 12, 2))}

# tick: turn of the body, lean forward, right arm (side, down), blade (side,
# down), step (front leg, back leg). The blow lands at tick 10 (SK_WINDUP).
SWEEP = ('greatsword', {
    6: (48, -4, (63, 1), (128, -16), (0.15, 0.15)),
    8: (56, -2, (84, 5), (150, -12), (0.25, 0.25)),
    9: (30, 8, (62, 12), (96, -2), (0.5, 0.45)),
    10: (-2, 14, (12, 16), (36, 4), (0.65, 0.55)),
    11: (-34, 16, (-12, 18), (-34, 6), (0.65, 0.55)),
    13: (-60, 12, (-52, 12), (-100, 0), (0.6, 0.5)),
    17: (-66, 8, (-58, 4), (-122, -10), (0.5, 0.4)),
    22: (-25, 4, (-15, 30), (-50, -20), (0.2, 0.2))}, 22, 28)
SPIN = ('greatsword', {
    6: (50, 0, (64, 8), (130, -14), (0.2, 0.2)),
    8: (58, 4, (86, 8), (150, -8), (0.3, 0.3)),
    **{9 + i: (34 - 62 * i, 10, (56 - 62 * i, 14), (100 - 62 * i, 2), (0.35, 0.35)) for i in range(7)},
    17: (-385, 8, (-392, 10), (-430, -4), (0.45, 0.4)),
    23: (-372, 4, (-372, 23), (-405, -20), (0.2, 0.2))}, 23, 29)
HAUL = ('claw_spear', {
    5: (36, -4, (75, 48), (2, 0), (0.2, 0.2)),
    8: (46, -6, (96, 51), (0, -2), (0.3, 0.35)),
    10: (-14, 16, (22, 4), (-3, 2), (0.75, 0.6)),
    12: (-16, 17, (22, 3), (-3, 3), (0.75, 0.6)),
    14: (14, 2, (52, 40), (-2, -12), (0.55, 0.45)),
    16: (44, -12, (90, 50), (0, -26), (0.4, 0.45)),
    19: (48, -12, (88, 50), (0, -28), (0.4, 0.4)),
    24: (20, 0, (62, 53), (2, -20), (0.15, 0.15))}, 24, 30)
# Two turns with the chain out, 51 degrees a tick.
WHIRL = ('chain_blade_out_4', {
    5: (48, 0, (62, 8), (128, -12), (0.2, 0.2)),
    8: (56, 4, (84, 8), (150, -6), (0.3, 0.3)),
    **{9 + i: (34 - 51.43 * i, 8, (56 - 51.43 * i, 14), (100 - 51.43 * i, 2), (0.35, 0.35)) for i in range(14)},
    24: (-700, 6, (-690, 10), (-735, -4), (0.4, 0.35)),
    28: (-728, 2, (-728, 23), (-765, -20), (0.2, 0.2))}, 28, 34)
# Lifts the banner high and drives its foot into the ground.
PLANT = ('banner_spear', {
    4: (12, -4, (30, 0), (0, -78), (0.15, 0.15)),
    8: (16, -10, (34, -52), (0, -84), (0.1, 0.3)),
    10: (-6, 16, (26, 34), (0, -86), (0.5, 0.45)),
    15: (-6, 18, (26, 36), (0, -86), (0.5, 0.45)),
    22: (4, 2, (30, 40), (0, -70), (0.15, 0.15))}, 22, 28)
# Low and far back, then one long cut that rises to the left.
REAP = ('scythe', {
    5: (38, 2, (42, 2), (122, 0), (0.2, 0.2)),
    8: (48, 6, (72, 10), (152, 8), (0.35, 0.35)),
    9: (32, 12, (76, 14), (112, 8), (0.6, 0.5)),
    10: (8, 16, (34, 16), (56, 6), (0.75, 0.6)),
    11: (-18, 16, (-2, 3), (0, 2), (0.75, 0.6)),
    12: (-38, 12, (-24, 10), (-56, -5), (0.65, 0.55)),
    14: (-56, 2, (-58, -6), (-118, -20), (0.5, 0.45)),
    18: (-58, 0, (-62, -2), (-132, -26), (0.45, 0.4)),
    24: (-19, 2, (-14, 30), (-50, -24), (0.15, 0.15))}, 24, 30)
SKILLS = {'sweep': SWEEP, 'spin': SPIN, 'haul': HAUL, 'whirl': WHIRL, 'plant': PLANT, 'reap': REAP}


def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def unit(v): return np.asarray(v, float) / np.linalg.norm(v)
def turn(pitch, yaw, roll): return rz(roll) @ ry(yaw) @ rx(pitch)


def towards(side, down):
    a, d = math.radians(side), math.radians(down)
    return np.array([-math.sin(a) * math.cos(d), math.sin(d), -math.cos(a) * math.cos(d)])


def angles(m):
    return [math.atan2(m[2, 1], m[2, 2]), math.asin(np.clip(-m[2, 0], -1, 1)), math.atan2(m[1, 0], m[0, 0])]


def in_hand(form):
    """How the model sits in the hand: turn, scale, move, and its corner points
    (grip and tip first)."""
    model = json.load(open(MODEL.format(form)))
    d = model['display']['thirdperson_righthand']
    box = [[x, y, z] for e in model['elements'] for x in (e['from'][0], e['to'][0])
           for y in np.linspace(e['from'][1], e['to'][1], 5) for z in (e['from'][2], e['to'][2])]
    grip = GRIP[form]
    if grip is None:                        # stored smaller (packed() in build_triform.py): the bar in the hand
        grip = np.mean([e[k][1] for e in model['elements'] if e['name'] == 'grip' for k in ('from', 'to')])
    points = np.array([[8, grip, 8], [8, max(q[1] for q in box), 8]] + box, float) - 8
    r = [math.radians(v) for v in d['rotation']]
    turned = rx(r[0]) @ ry(r[1]) @ rz(r[2])
    return turned, points * d['scale'][0] @ turned.T + d['translation']


HAND, HELD = rx(-math.pi / 2) @ ry(math.pi), np.array([1, 2, -10.])     # vanilla ItemInHandLayer


def placed(limbs, weapon):
    """The weapon's points in player space."""
    (place, arm), (move, item) = limbs['rightArm'], limbs['rightItem']
    return (weapon[1] @ item.T + move + HELD) @ (arm @ HAND).T + place


def aim(v):
    """Pitch and yaw that point a hanging arm along v."""
    v = unit(v)
    return [-math.acos(np.clip(v[1], -1, 1)), math.atan2(-v[0], -v[2]), 0]


def solve(key, weapon):
    body, lean, arm, blade, step = key
    yaw, pitch = math.radians(body), math.radians(lean)
    trunk = ry(yaw) @ rx(pitch)
    neck = np.array([0, 12, 0]) - trunk @ [0, 12, 0]          # the hips stay where they are
    right, left = (neck + trunk @ [x, 2, 0] for x in (-5, 5))
    r = [0, math.radians(arm[0]), 0]
    r[0] = -math.acos(np.clip(math.sin(math.radians(arm[1])), -1, 1))
    m = turn(*r)
    # the weapon: its length along the blade's direction, its width along the swing
    length = towards(*blade)
    width = towards(blade[0] + 90, 0)
    want = np.stack([width, -length, np.cross(width, -length)], 1) @ np.diag([1, -1, 1])
    want[:, 2] = np.cross(want[:, 0], want[:, 1])
    item = HAND.T @ m.T @ want @ weapon[0].T
    grip = weapon[1][0]
    move = grip - item @ grip                                 # the grip stays in the hand
    hand = right + m @ HAND @ (grip + HELD)
    # the left hand takes the shaft where its arm is long enough
    spots = [hand + length * k for k in np.arange(*REACH)]
    hold = min(spots, key=lambda q: abs(np.linalg.norm(q - left) - 10))
    out = {'torso': (neck, [pitch, yaw, 0]), 'head': (neck, None), 'rightArm': (right, r),
           'leftArm': (left, aim(hold - left)), 'rightItem': (move, angles(item))}
    far = round(body / 360) * 2 * math.pi
    part = (yaw - far) * .35 + far
    for name, x, swing in (('leftLeg', 1.9, -step[0]), ('rightLeg', -1.9, step[1])):
        out[name] = (ry(part) @ [x, 12, 0], [swing, part, 0])
    return out


def baked(keys):
    """Every tick between the keys, so angles never take a strange way round."""
    flat = {t: np.array([k[0], k[1], *k[2], *k[3], *k[4]], float) for t, k in keys.items()}
    ticks = sorted(flat)
    for t in range(ticks[0], ticks[-1] + 1):
        a, b = max(q for q in ticks if q <= t), min(q for q in ticks if q >= t)
        v = flat[a] + (flat[b] - flat[a]) * ((t - a) / (b - a) if b > a else 0)
        yield t, (v[0], v[1], v[2:4], v[4:6], v[6:8])


def build(name):
    form, keys, end, stop = SKILLS[name]
    weapon, moves, last = in_hand(form), [], {}
    for tick, key in baked(keys):
        for limb, (place, turned) in solve(key, weapon).items():
            value = dict(zip('xyz', (round(float(v), 3) for v in place)))
            if turned:
                if limb in last:                              # the short way round
                    p, y, r = last[limb]
                    other = [turned[0] + math.pi, math.pi - turned[1], turned[2] + math.pi]
                    near = [[v + 2 * math.pi * round((o - v) / (2 * math.pi)) for v, o in zip(t, (p, y, r))] for t in (turned, other)]
                    turned = min(near, key=lambda t: sum((a - b) ** 2 for a, b in zip(t, (p, y, r))))
                last[limb] = turned
                value |= dict(zip(('pitch', 'yaw', 'roll'), (round(float(v), 4) for v in turned)))
            moves.append({'tick': tick, 'easing': 'LINEAR', 'turn': 0, limb: value})
    data = {'name': f'triform_{name}', 'author': 'Expedition Guild',
            'description': 'Made by scripts/art/build_triform_poses.py. The blow lands at tick 10.',
            'emote': {'isLoop': 'false', 'returnTick': 0, 'beginTick': min(keys), 'endTick': end, 'stopTick': stop, 'degrees': False, 'moves': moves}}
    with open(OUT.format(name), 'w') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    return data


def sample(data, tick):
    """The limbs at a tick, read back from the file's keys."""
    out = {}
    for limb in ('torso', 'head', 'rightArm', 'leftArm', 'rightItem', 'leftLeg', 'rightLeg'):
        rows = [(m['tick'], m[limb]) for m in data['emote']['moves'] if limb in m]
        lo = max([r for r in rows if r[0] <= tick], default=rows[0], key=lambda r: r[0])
        hi = min([r for r in rows if r[0] >= tick], default=rows[-1], key=lambda r: r[0])
        k = (tick - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
        v = {n: lo[1][n] + (hi[1][n] - lo[1][n]) * k for n in lo[1]}
        out[limb] = np.array([v['x'], v['y'], v['z']]), turn(v.get('pitch', 0), v.get('yaw', 0), v.get('roll', 0))
    return out


def clearance(limbs, weapon):
    points, worst = placed(limbs, weapon), (99, '')
    for name, (lo, hi) in BOXES.items():
        at, r = limbs[name]
        v = (points - at) @ r
        gap = np.maximum(np.array(lo) - v, v - np.array(hi))
        far = np.where(gap.max(1) > 0, np.linalg.norm(np.maximum(gap, 0), axis=1), gap.max(1)).min()
        worst = min(worst, (round(float(far), 2), name))
    return worst


def picture(path, made):
    from PIL import Image, ImageDraw
    ticks = (6, 8, 9, 10, 11, 12, 13, 16, 19, 22)
    img = Image.new('RGB', (len(ticks) * 190, len(made) * 2 * 190), (30, 30, 40))
    pen = ImageDraw.Draw(img)
    for row, (name, data) in enumerate(made.items()):
        weapon = in_hand(SKILLS[name][0])
        for col, tick in enumerate(ticks):
            limbs = sample(data, tick)
            for view, (a, b) in enumerate(((0, 2), (2, 1))):     # from above, from the player's left
                ox, oy = col * 190 + 95, (row * 2 + view) * 190 + (105 if view == 0 else 60)
                def at(p): return ox - p[a] * 2.3 if view == 0 else ox + p[a] * 2.3, oy + p[b] * 2.3
                for limb, colour in (('leftLeg', (90, 110, 160)), ('rightLeg', (70, 80, 130)), ('torso', (90, 170, 120)), ('head', (230, 190, 150)), ('leftArm', (240, 200, 90)), ('rightArm', (240, 130, 80))):
                    place, m = limbs[limb]
                    if limb in ('torso', 'head'):
                        lo, hi = BOXES[limb]
                        ring = [(lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2])] if view == 0 else [(lo[1], lo[2]), (hi[1], lo[2]), (hi[1], hi[2]), (lo[1], hi[2])]
                        pts = [place + m @ ((x, 0, z) if view == 0 else (0, x, z)) for x, z in ring]
                        pen.polygon([at(p) for p in pts], outline=colour)
                    else:
                        pen.line([at(place), at(place + m @ [0, 10, 0])], fill=colour, width=5)
                ends = placed(limbs, weapon)
                pen.line([at(ends[0]), at(ends[1])], fill=(120, 225, 240), width=3)
            pen.text((col * 190 + 4, row * 380 + 4), f'{name} {tick}', fill=(255, 255, 255))
    img.save(path)


# The crossbow's two moves lift the arms as vanilla does for a loaded crossbow
# (AnimationUtils.animateCrossbowHold); its model lies flat for that (FLAT in
# build_triform.py).
# tick: how far the shot kicks the arms up, in radians; first key: aim reached.
AIMS = {'shot': ({1: 0, 2: .32, 4: .22, 9: 0}, 10, 15), 'pin': ({4: 0, 10: 0, 11: .6, 13: .45, 18: 0}, 19, 25)}


def aimed(name):
    keys, end, stop = AIMS[name]
    moves = []
    for tick, kick in keys.items():
        for limb, value in (('rightArm', {'x': -5, 'y': 2, 'z': kick * 3, 'pitch': round(-1.47 - kick, 3), 'yaw': -.3, 'roll': 0}),
                            ('leftArm', {'x': 5, 'y': 2, 'z': kick * 3, 'pitch': round(-1.4 - kick, 3), 'yaw': .6, 'roll': 0}),
                            ('rightItem', dict.fromkeys(('x', 'y', 'z', 'pitch', 'yaw', 'roll'), 0))):
            moves.append({'tick': tick, 'easing': 'EASEOUTQUAD', 'turn': 0, limb: value})
    with open(OUT.format(name), 'w') as f:
        json.dump({'name': f'triform_{name}', 'author': 'Expedition Guild', 'description': 'Made by scripts/art/build_triform_poses.py.',
                   'emote': {'isLoop': 'false', 'returnTick': 0, 'beginTick': min(keys), 'endTick': end, 'stopTick': stop, 'degrees': False, 'moves': moves}}, f, indent=2)
        f.write('\n')


def main():
    for name in AIMS:
        aimed(name)
    made = {name: build(name) for name in SKILLS}
    for name, data in made.items():
        form, keys, end, _ = SKILLS[name]
        gaps = [(clearance(sample(data, t), in_hand(form)), t) for t in np.arange(min(keys), end + .1, .5)]
        miss = []
        for t in range(min(keys), end + 1):
            limbs = sample(data, t)
            ends = placed(limbs, in_hand(form))
            shaft = unit(ends[1] - ends[0])
            palm = limbs['leftArm'][0] + limbs['leftArm'][1] @ [0, 10, 0]
            k = np.clip((palm - ends[0]) @ shaft, *REACH[:2])
            miss.append(np.linalg.norm(ends[0] + shaft * k - palm))
        print(name, 'closest to the body', sorted(gaps)[:2], 'left hand off the shaft by up to', round(max(miss), 1))
    if len(sys.argv) > 1:
        picture(sys.argv[1], made)


if __name__ == '__main__':
    main()
