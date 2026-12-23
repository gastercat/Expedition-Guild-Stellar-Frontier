"""Writes the arm and body animations of the transforming weapon's skills
(kubejs/assets/egsf/player_animation/triform_{sweep,spin,haul,whirl,plant,reap,dash,counter,starburst}.json, played by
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
import re
import sys

import numpy as np

STAR = 'kubejs/startup_scripts/eg_vanguard_forms_star.js'
OUT = 'kubejs/assets/egsf/player_animation/triform_{}.json'
MODEL = 'kubejs/assets/egsf/models/item/triform/{}.json'
REACH = (-6, 14, .25)                                  # along the shaft, from the right hand
GRIP = {'greatsword': -9.5, 'claw_spear': -4.5, 'banner_spear': -4.5, 'scythe': -9, 'twin': -9.5, 'twin_dusk': -9.5, 'chain_blade_out_4': None}   # None: the bar called grip       # GAME_FORMS in build_triform.py
BOXES = {'torso': ((-4, 0, -2), (4, 12, 2)), 'head': ((-4, -8, -4), (4, 0, 4)),
         'leftLeg': ((-2, 0, -2), (2, 12, 2)), 'rightLeg': ((-2, 0, -2), (2, 12, 2))}

# tick: turn of the body, lean forward, right arm (side, down), blade (side,
# down), step (front leg, back leg). The blow lands at tick 10 (SK_WINDUP).
# In every move that turns, the blade goes first and the body follows, upright:
# a body that leans while it turns carries the head round in a circle (Project
# Maintainer, 2026-12-20). Leaning is for the wind-up and the end.
SWEEP = ('greatsword', {
    6: (48, -4, (63, 1), (128, -16), (0.15, 0.15)),
    8: (56, 4, (84, 5), (150, -12), (0.25, 0.25)),
    9: (42, 2, (64, 12), (96, -2), (0.5, 0.45)),
    10: (9, 0, (12, 4), (36, 4), (0.65, 0.55)),
    11: (-20, 0, (-17, 17), (-34, 6), (0.65, 0.55)),
    13: (-54, 0, (-52, 12), (-100, 0), (0.6, 0.5)),
    17: (-66, 4, (-58, 4), (-122, -10), (0.5, 0.4)),
    22: (-25, 3, (-15, 30), (-50, -20), (0.2, 0.2))}, 22, 28)
SPIN = ('greatsword', {
    6: (50, 0, (64, 8), (130, -14), (0.2, 0.2)),
    8: (48, 4, (74, 8), (150, -8), (0.3, 0.3)),
    **{9 + i: (min(50, 76 - 62 * i), 0, (57 - 62 * i, 13), (100 - 62 * i, 2),
               (round(.4 * math.cos(math.pi * i / 3), 3),) * 2) for i in range(7)},
    16: (-340, 0, (-334, 12), (-351, -1), (0.1, 0)),
    17: (-380, 0, (-392, 10), (-430, -4), (0.45, 0.4)),
    23: (-372, 2, (-372, 23), (-405, -20), (0.2, 0.2))}, 23, 29)
HAUL = ('claw_spear', {
    5: (36, -4, (75, 48), (2, 0), (0.2, 0.2)),
    8: (46, -6, (96, 51), (0, -2), (0.3, 0.35)),
    10: (-14, 16, (22, 4), (-3, 2), (0.75, 0.6)),
    12: (-16, 17, (22, 3), (-3, 3), (0.75, 0.6)),
    14: (14, 2, (52, 40), (-2, -12), (0.55, 0.45)),
    16: (44, -12, (90, 50), (0, -26), (0.4, 0.45)),
    19: (48, -12, (88, 50), (0, -28), (0.4, 0.4)),
    24: (20, 0, (62, 53), (2, -20), (0.15, 0.15))}, 24, 30)
# Two turns with the chain out, 51 degrees a tick. The feet step along.
WHIRL = ('chain_blade_out_4', {
    5: (48, 0, (62, 8), (128, -12), (0.2, 0.2)),
    8: (60, 4, (84, 8), (150, -6), (0.3, 0.3)),
    **{9 + i: (min(62, 78 - 51.43 * i), 0, (56 - 51.43 * i, 14), (100 - 51.43 * i, 2),
               (round(.4 * math.cos(math.pi * i / 3.5), 3),) * 2) for i in range(14)},
    24: (-690, 0, (-690, 10), (-735, -4), (0.4, 0.35)),
    28: (-728, 2, (-728, 23), (-765, -20), (0.2, 0.2))}, 28, 34)
# Lifts the banner high and drives its foot into the ground.
PLANT = ('banner_spear', {
    4: (12, -4, (30, 0), (0, -78), (0.15, 0.15)),
    8: (16, -10, (34, -52), (0, -84), (0.1, 0.3)),
    10: (-6, 16, (26, 34), (0, -86), (0.5, 0.45)),
    15: (-6, 18, (26, 36), (0, -86), (0.5, 0.45)),
    22: (4, 2, (30, 40), (0, -70), (0.15, 0.15))}, 22, 28)
# Low and far back, then one long cut that rises to the left. Upright from the
# cut until the body has stopped turning, and behind the blade, as in WHIRL.
REAP = ('scythe', {
    5: (38, 2, (42, 2), (122, 0), (0.2, 0.2)),
    8: (48, 6, (72, 10), (152, 8), (0.35, 0.35)),
    9: (36, 2, (76, 14), (112, 8), (0.6, 0.5)),
    10: (14, 0, (34, 16), (56, 6), (0.75, 0.6)),
    11: (-12, 0, (18, 3), (0, 2), (0.75, 0.6)),
    12: (-34, 0, (-24, 10), (-56, -5), (0.65, 0.55)),
    14: (-54, 0, (-54, -6), (-118, -20), (0.5, 0.45)),
    18: (-58, 3, (-62, -2), (-132, -26), (0.45, 0.4)),
    24: (-19, 2, (-14, 30), (-50, -24), (0.15, 0.15))}, 24, 30)
# The twin swords: two more pairs, left arm and left blade. The dash goes from
# tick 3 to 8 (SK_DASH): both blades trail behind a body that leans far ahead,
# then cross in front, the right one over the left.
DASH = ('twin', {
    1: (0, 4, (48, 30), (70, -10), (0.1, 0.1), (-48, 30), (-70, -10)),
    3: (0, 26, (106, 26), (158, -4), (0.8, 0.6), (-106, 26), (-158, -4)),
    7: (0, 30, (110, 22), (160, -6), (0.95, 0.75), (-110, 22), (-160, -6)),
    8: (0, 22, (80, 14), (112, -4), (0.8, 0.6), (-80, 30), (-112, 6)),
    9: (0, 14, (24, 10), (38, -2), (0.65, 0.5), (-24, 36), (-38, 12)),
    10: (0, 10, (-14, 14), (-38, 0), (0.6, 0.45), (14, 42), (38, 14)),
    13: (0, 6, (-22, 22), (-66, 2), (0.4, 0.3), (22, 48), (66, 16)),
    18: (0, 2, (24, 56), (10, -30), (0.1, 0.1), (-24, 56), (-10, -30))}, 18, 24)
# 碎星's counter-cut after a guarded hit (2026-12-21): the sweep's cut, but it
# lands at tick 3 (SK_QUICK.counter), straight out of the guard.
COUNTER = ('greatsword', {
    0: (20, 0, (40, -6), (70, -40), (0.1, 0.1)),
    2: (48, 2, (78, 6), (140, -12), (0.3, 0.3)),
    3: (9, 0, (12, 4), (36, 4), (0.6, 0.5)),
    4: (-20, 0, (-17, 17), (-34, 6), (0.65, 0.55)),
    6: (-54, 0, (-52, 12), (-100, 0), (0.6, 0.5)),
    10: (-60, 4, (-56, 6), (-118, -10), (0.5, 0.4)),
    15: (-25, 3, (-15, 30), (-50, -20), (0.2, 0.2))}, 15, 21)


def timeline():
    """EG_STAR: the ticks the game goes by, written down once."""
    text = open(STAR).read()
    hits = [int(n) for n in re.search(r'hits: \[([\d, ]+)\]', text)[1].split(',')]
    return hits, *(int(re.search(rf'\b{key}: (\d+)', text)[1]) for key in ('end', 'stop'))


def starburst():
    """晨昏絕響 (design 11, 2026-12-23): 16 cuts, right and left blade in turn,
    in four parts with their own rhythm.

    1. Four slow, steep ones: an X down, an X back up the same lines.
    2. Six fast, narrower ones on the same X, from a lower stance.
    3. Four flat ones: out to the sides, and back in.
    4. Both blades high over the shoulders, then down one after the other.

    A blade starts each cut where its last one ended, so nothing has to be
    carried back. The body leads: one slow turn to each side over the whole
    move, never with each cut, or the blades seem to throw the player about; and
    the feet stay planted, the move is made on the spot (Project Maintainer,
    2026-12-23)."""
    hits, end, stop = timeline()
    # arm, blade, and how far the blade's width leans into the cut; outwards and down positive
    high, wide = ((42, -28), (58, -58), (40,)), ((52, -46), (74, -76), (40,))
    side = ((66, 12), (84, -6), (8,))
    # low, the blades cross: the right hand under the left one, or they touch
    low = ((20, 47), (-48, 17), (40,)), ((23, 6), (-31, 13), (40,))

    def hand(left):
        mine, down = hits[left::2], low[left]
        flat = (*down[:2], (8,))
        near = tuple(tuple(b + (a - b) * .75 for a, b in zip(*two)) for two in zip(high, down))    # on the same line
        ways = [(high, down), (down, high), (high, down), (down, near), (near, down), (flat, side), (side, flat), (wide, down)]
        track = {1: ((30, 30), (50, -10), (0,)), mine[0] - 2: high, hits[-1] + 2: down, end: ((30, 40), (40, -20), (0,))}
        for tick, (a, b) in zip(mine, ways):
            track |= {tick - 1: a, tick + 1: b}
        track[mine[-2] + 3] = ((60, 24), (80, 0), (40,))      # up again for the last one, round the outside
        return {t: np.array([n for part in v for n in part], float) for t, v in track.items()}

    def at(track, t):
        a, b = max(q for q in track if q <= t), min(q for q in track if q >= t)
        return track[a] + (track[b] - track[a]) * ((t - a) / (b - a) if b > a else 0)

    right, left, keys = hand(0), hand(1), {}
    leans = {1: 4, 5: 7, 17: 8, 20: 14, 31: 14, 34: 8, 43: 8, 47: 1, 49: 10, 52: 8, 54: 16, end: 4}
    for t in range(1, end + 1):
        body = 8 * math.sin(2 * math.pi * max(0, t - 5) / (end - 5))
        lean = np.interp(t, list(leans), list(leans.values()))
        step = np.interp(t, (1, 5, 17, 20, hits[-1] + 2, end), (.1, .3, .3, .4, .4, .1))
        r, l = at(right, t), at(left, t) * (-1, 1, -1, 1, 1)
        keys[t] = (body, lean, tuple(r[:2]), tuple(r[2:]), (step, step), tuple(l[:2]), tuple(l[2:]))
    return ('twin', keys, end, stop)


STARBURST = starburst()
SKILLS = {'dash': DASH, 'sweep': SWEEP, 'spin': SPIN, 'haul': HAUL, 'whirl': WHIRL, 'plant': PLANT, 'reap': REAP,
          'counter': COUNTER, 'starburst': STARBURST}
FEET = {'whirl': (60, -728, -720), 'spin': (60, -372, -360)}     # the body's first and last turn, and the feet's: they go round with it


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
    # the light is a sheet as big as the whole weapon, mostly see-through: not what can touch the body
    solid = [e for e in model['elements'] if not any(f['texture'] in ('#1', '#3') for f in e['faces'].values())]
    box = [[x, y, z] for e in solid for x in (e['from'][0], e['to'][0])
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


def mirrored(place, turned):
    """The same on the player's other side."""
    return np.array(place) * [-1, 1, 1], [turned[0], -turned[1], -turned[2]]


def solve(key, weapon, feet=None):
    if len(key) == 7:               # a weapon in each hand; the game holds the left one mirrored
        body, lean, arm, blade, step, left_arm, left_blade = key
        out = solve((body, lean, arm, blade, step), weapon)
        other = solve((-body, lean, (-left_arm[0], left_arm[1]), (-left_blade[0], *left_blade[1:]), step), weapon)
        return {**out, 'leftArm': mirrored(*other['rightArm']), 'leftItem': mirrored(*other['rightItem'])}
    body, lean, arm, blade, step = key
    yaw, pitch = math.radians(body), math.radians(lean)
    trunk = ry(yaw) @ rx(pitch)
    neck = np.array([0, 12, 0]) - trunk @ [0, 12, 0]          # the hips stay where they are
    right, left = (neck + trunk @ [x, 2, 0] for x in (-5, 5))
    r = [0, math.radians(arm[0]), 0]
    r[0] = -math.acos(np.clip(math.sin(math.radians(arm[1])), -1, 1))
    m = turn(*r)
    # the weapon: its length along the blade's direction, its width along the swing
    length = towards(*blade[:2])
    width = towards(blade[0] + 90, 0)
    if len(blade) > 2:                                        # a slanting cut: the edge leans with it
        tilt = math.radians(blade[2])
        width = width * math.cos(tilt) + towards(blade[0], blade[1] - 90) * math.sin(tilt)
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
    if feet:                                                  # a straight line from a third of the turn to whole turns
        first, last, whole = map(math.radians, feet)
        far = whole * np.clip((first - yaw) / (first - last), 0, 1)
    part = (yaw - far) * .35 + far
    for name, x, swing in (('leftLeg', 1.9, -step[0]), ('rightLeg', -1.9, step[1])):
        out[name] = (ry(part) @ [x, 12, 0], [swing, part, 0])
    return out


def baked(keys):
    """Every tick between the keys, so angles never take a strange way round."""
    flat = {t: np.array([k[0], k[1], *k[2], *k[3], *k[4], *(k[5] + k[6] if len(k) == 7 else ())], float) for t, k in keys.items()}
    ticks = sorted(flat)
    ends = np.cumsum([2] + [len(part) for part in next(iter(keys.values()))[2:]])
    for t in range(ticks[0], ticks[-1] + 1):
        a, b = max(q for q in ticks if q <= t), min(q for q in ticks if q >= t)
        v = flat[a] + (flat[b] - flat[a]) * ((t - a) / (b - a) if b > a else 0)
        yield t, (v[0], v[1], *(v[i:j] for i, j in zip(ends, ends[1:])))


def build(name):
    form, keys, end, stop = SKILLS[name]
    weapon, moves, last = in_hand(form), [], {}
    for tick, key in baked(keys):
        for limb, (place, turned) in solve(key, weapon, FEET.get(name)).items():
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
    for limb in ('torso', 'head', 'rightArm', 'leftArm', 'rightItem', 'leftItem', 'leftLeg', 'rightLeg'):
        rows = [(m['tick'], m[limb]) for m in data['emote']['moves'] if limb in m]
        if not rows:
            continue
        lo = max([r for r in rows if r[0] <= tick], default=rows[0], key=lambda r: r[0])
        hi = min([r for r in rows if r[0] >= tick], default=rows[-1], key=lambda r: r[0])
        k = (tick - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
        v = {n: lo[1][n] + (hi[1][n] - lo[1][n]) * k for n in lo[1]}
        out[limb] = np.array([v['x'], v['y'], v['z']]), turn(v.get('pitch', 0), v.get('yaw', 0), v.get('roll', 0))
    return out


def held(limbs, weapon):
    """The points of what is in each hand."""
    if 'leftItem' not in limbs:
        return [placed(limbs, weapon)]
    flip = np.diag([-1, 1, 1])
    other = {a: (flip @ limbs[b][0], flip @ limbs[b][1] @ flip) for a, b in (('rightArm', 'leftArm'), ('rightItem', 'leftItem'))}
    return [placed(limbs, weapon), placed(other, weapon) @ flip]


def clearance(limbs, weapon):
    points, worst = np.vstack(held(limbs, weapon)), (99, '')
    for name, (lo, hi) in BOXES.items():
        at, r = limbs[name]
        v = (points - at) @ r
        gap = np.maximum(np.array(lo) - v, v - np.array(hi))
        far = np.where(gap.max(1) > 0, np.linalg.norm(np.maximum(gap, 0), axis=1), gap.max(1)).min()
        worst = min(worst, (round(float(far), 2), name))
    return worst


def picture(path, made):
    from PIL import Image, ImageDraw
    ticks = (3, 8, 9, 10, 11, 12, 13, 16, 19, 22)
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
                for ends, colour in zip(held(limbs, weapon), ((120, 225, 240), (190, 130, 255))):
                    pen.line([at(ends[0]), at(ends[1])], fill=colour, width=3)
            pen.text((col * 190 + 4, row * 380 + 4), f'{name} {tick}', fill=(255, 255, 255))
    img.save(path)


def main():
    made = {name: build(name) for name in SKILLS}
    for name, data in made.items():
        form, keys, end, _ = SKILLS[name]
        gaps = [(clearance(sample(data, t), in_hand(form)), t) for t in np.arange(min(keys), end + .1, .5)]
        miss = []
        for t in range(min(keys), end + 1):
            limbs = sample(data, t)
            if 'leftItem' in limbs:
                continue
            ends = placed(limbs, in_hand(form))
            shaft = unit(ends[1] - ends[0])
            palm = limbs['leftArm'][0] + limbs['leftArm'][1] @ [0, 10, 0]
            k = np.clip((palm - ends[0]) @ shaft, *REACH[:2])
            miss.append(np.linalg.norm(ends[0] + shaft * k - palm))
        print(name, 'closest to the body', sorted(gaps)[:2], *(('left hand off the shaft by up to', round(max(miss), 1)) if miss else ()))
    if len(sys.argv) > 1:
        picture(sys.argv[1], made)


if __name__ == '__main__':
    main()
