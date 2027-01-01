"""The Vanguard's tachi 斷潮 (LesRaisins Tactical melee weapon): grey shape and moves.

    python3 scripts/art/build_astral_tachi.py <out folder>

Writes tachi_geo.json, tachi.animation.json and tachi.png. Design: the proposal
EGSF_Astral_Tachi.md (PR 449) and .claude/art-briefs/astral_tachi/BRIEF.md.
Still grey: colours and details come after the Project Maintainer picks a design.

Blade, grip and sheath lie on one circle (R), so the blade slides out along it
without touching the sheath. Every move is written as the eye sees it: x right,
y up, -z ahead, the eye at 0. bake() turns that into the keys of the bones.

Sources: the layout of LR 0.4.4's baseball_bat (bones righthand_pos,
lefthand_pos, idle_view, camera; the hand is the upper end of the arm box).
1p_effect is drawn in first person only (CustomBedrockModel).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

LONG = 45.                              # and quite straight (Project Maintainer, 2027-01-01)
R = 1e5                                 # the circle everything lies on; this large it is a line
CAM = np.array([0., 16, 8])
AWAY = np.array([0., -.4, -5.5])         # everything this much further from the eye, or the arms fill the screen
MIRROR = np.diag([-1., 1, 1])           # the file's x is mirrored on loading
STEP = 1 / 40
STAR = -2.85                            # along the curve, 0 is where the blade leaves the guard
HOLD = -10.                             # right hand
MOUTH = 1.3
LEFT = 9.8                              # left hand on the sheath
SHADES = {'steel': (205, 210, 216), 'edge': (246, 248, 250), 'dark': (78, 82, 92), 'mid': (132, 137, 147), 'wrap': (104, 98, 98),
          'sheath': (92, 98, 112), 'frame': (176, 172, 160), 'star': (150, 236, 240), 'arm': (0, 0, 0)}
NAMES = list(SHADES)


# ---- shape -----------------------------------------------------------------
def on_curve(a, up=0.):
    """A point at length a, up from the middle line; the way ahead there, in degrees upward."""
    t = a / R
    return np.array([0, R - (R - up) * math.cos(t), -(R - up) * math.sin(t)]), math.degrees(t)


def paint(shade):
    u = NAMES.index(shade) * 4 + 1
    return {side: {'uv': [u, 1], 'uv_size': [2, 2]} for side in ('north', 'south', 'east', 'west', 'up', 'down')}


def box(a0, a1, low, high, wide, shade, x=0., turn=0., grow=0.):
    """A box along the curve from a0 to a1, from low to high across it. turn tilts it more, around its middle."""
    middle, slope = on_curve((a0 + a1) / 2, (low + high) / 2)
    length, tall = abs(a1 - a0) * (1 + grow), high - low
    return {'origin': [round(float(v), 4) for v in (x - wide / 2, middle[1] - tall / 2, middle[2] - length / 2)],
            'size': [round(wide, 4), round(tall, 4), round(length, 4)], 'pivot': [round(float(v), 4) for v in (x, middle[1], middle[2])],
            'rotation': [round(-(slope + turn), 4), 0, 0], 'uv': paint(shade)}


def run(a0, a1, n, low, high, wide, shade, x=0.):
    cuts = np.linspace(a0, a1, n + 1)
    return [box(p, q, low, high, wide, shade, x, grow=.012) for p, q in zip(cuts, cuts[1:])]


def katana():
    c = []
    end = LONG - 2.6                                                                # where the slanted point begins
    c += run(1.0, end, 1, .22, 1.0, .56, 'steel') + run(1.0, end, 1, -.55, -.02, .5, 'steel')   # back and front
    c += run(1.0, end, 1, -.05, .25, .3, 'star')                                    # the channel between them
    c += run(1.0, end, 1, -1.0, -.5, .2, 'edge')
    c += [box(3.6, 4.2, -.62, 1.06, .62, 'dark'), box(end - 5, end - 4.7, -.62, 1.06, .62, 'dark')]
    for q in range(9):                                                              # filled in under one straight slanted cut
        a0 = end + q * .3
        low = -1 + (a0 + .3 - end) * .709 + .12
        c += [box(a0, a0 + .31, max(low, -.5), 1.0, .44 - q * .02, 'steel')] + ([box(a0, a0 + .31, low, 0, .18, 'edge')] if low < -.1 else [])
    c += [box(end - .455, end + 2.5, -.21, .29, .2, 'edge', turn=math.degrees(math.atan(.709)))]
    c += [box(-.6, 1.5, -1.25, 1.2, .95, 'mid'), box(-.9, -.1, -1.9, 1.75, 1.35, 'frame'), box(-.2, .9, -1.75, -1.2, .7, 'mid', turn=-18), box(-.2, .9, 1.1, 1.6, .7, 'mid', turn=18)]   # a small guard with corners
    c += [box(-4.9, -.8, s * 1.55 - .16, s * 1.55 + .16, .5, 'frame') for s in (-1, 1)]  # two rails, the star floats between
    c += [box(-5.5, -4.8, -1.75, 1.75, 1.3, 'mid')]
    c += run(-15.4, -5.5, 2, -.85, .85, 1.25, 'wrap')
    c += [box(a, a + .28, -.93, .93, 1.36, 'dark') for a in np.arange(-14.8, -5.9, 1.25)]
    c += [box(-16.4, -15.4, -1.02, 1.02, 1.5, 'mid'), box(-16.8, -16.4, -.6, .6, .9, 'frame')]
    return c


def star():
    """Four points, the long ones along the blade."""
    c = []
    for half, wide in ((1.4, .2), (1., .4), (.6, .62)):
        c.append(box(STAR - half, STAR + half, -wide / 2, wide / 2, wide, 'star'))
    for half, wide in ((.95, .2), (.62, .38)):
        c.append(box(STAR - wide / 2, STAR + wide / 2, -half, half, wide, 'star'))
    return c


def sheath():
    c = []
    c += run(9.2, LONG + .9, 1, -1.3, 1.3, 1.25, 'sheath')
    c += [box(LONG + .9, LONG + 1.9, -1.4, 1.4, 1.45, 'mid'), box(LONG + .6, LONG + 1., -1.45, 1.45, 1.5, 'frame')]
    for s in (-1, 1):                                                               # the machine: two cheeks, open at the mouth
        c += run(MOUTH, 9.2, 1, -1.45, 1.55, .5, 'mid', s * .68)
        c += [box(2.6, 8.4, -.25, .25, .2, 'dark', s * .98)]
    c += run(MOUTH, 9.2, 1, 1.3, 1.85, .9, 'steel') + run(MOUTH, 9.2, 1, -1.75, -1.3, .9, 'mid')
    c += [box(MOUTH - .1, MOUTH + .6, 1.5, 2.25, 1.1, 'frame'), box(8.8, 9.7, -1.7, 1.9, 1.9, 'frame')]
    c += [box(2.9, 5.4, 1.85, 2.2, .5, 'dark')]                                     # the slide, moved by its own bone later
    c += [box(5.9, 6.25, -2.8, -1.7, .4, 'star', turn=20), box(4.9, 7.4, -3.05, -2.85, .5, 'mid'), box(7.2, 7.4, -3., -1.7, .5, 'mid'), box(4.8, 5., -3., -1.7, .5, 'mid')]
    c += [box(6.2, 6.7, 1.9, 2.1, .35, 'star')]                                     # loaded light
    return c


def streak():
    """The light a cut leaves: a thin line, pointed at both ends, 2 long; bake() stretches it across the view."""
    return [{'origin': [-half, -tall / 2, -deep], 'size': [2 * half, tall, 2 * deep], 'uv': paint('star' if tall > .3 else 'edge')} for half, tall, deep in ((1., .1, .3), (.82, .22, .15), (.6, .36, .05))]


def arm(x):
    return [{'origin': [x, 0, -2], 'size': [4, 12, 4], 'uv': paint('arm')}]


def model():
    at = lambda a: [round(float(v), 4) for v in on_curve(a)[0]]
    bones = [
        {'name': 'root', 'pivot': [0, 0, 0]},
        {'name': 'blade', 'parent': 'root', 'pivot': [0, 0, 0], 'cubes': katana()},
        {'name': 'star', 'parent': 'blade', 'pivot': at(STAR), 'cubes': star()},
        {'name': '1p_effect', 'parent': 'root', 'pivot': [0, 0, 0]},
        {'name': 'sheath', 'parent': '1p_effect', 'pivot': [0, 0, 0], 'cubes': sheath()},
        {'name': 'slash_illuminated', 'parent': '1p_effect', 'pivot': [0, 0, 0], 'cubes': streak()},
        {'name': 'right', 'parent': 'root', 'pivot': [6, 11, 0]}, {'name': 'righthand_pos', 'parent': 'right', 'pivot': [0, 0, 0], 'cubes': arm(4)},
        {'name': 'left', 'parent': 'root', 'pivot': [-6, 11, 0]}, {'name': 'lefthand_pos', 'parent': 'left', 'pivot': [0, 0, 0], 'cubes': arm(-8)},
        {'name': 'camera', 'pivot': CAM.tolist()}, {'name': 'views', 'pivot': [0, 0, 0]},
        {'name': 'idle_view', 'parent': 'views', 'pivot': CAM.tolist()}, {'name': 'iron_view', 'parent': 'views', 'pivot': CAM.tolist()},
        {'name': 'positioning', 'pivot': [0, 0, 0]}, {'name': 'ground', 'parent': 'positioning', 'pivot': [0, 0, 0]},
        {'name': 'fixed', 'parent': 'positioning', 'pivot': [0, 0, 0]}, {'name': 'thirdperson_hand', 'parent': 'positioning', 'pivot': at(HOLD)}]
    return {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.tachi', 'texture_width': 64, 'texture_height': 16,
            'visible_bounds_width': 8, 'visible_bounds_height': 8, 'visible_bounds_offset': [0, 1, 0]}, 'bones': bones}]}


# ---- poses: a hand's place, where the blade points, where its edge looks ------
def frame(tip, edge):
    """The turn that takes the shape's own axes (blade -z, edge -y) to these."""
    z = -np.array(tip, float) / np.linalg.norm(tip)
    y = -np.array(edge, float)
    y = y - z * (y @ z)
    y /= np.linalg.norm(y)
    return Rotation.from_matrix(np.stack([np.cross(y, z), y, z], 1))


class Pose:
    """turn and move of a part: a point p of the shape is seen at turn p + move."""
    def __init__(self, hold, tip, edge, a):
        self.turn = frame(tip, edge)
        self.move = np.array(hold, float) - self.turn.apply(on_curve(a)[0])


def out_of(sheath, s):
    """The blade s units out of this sheath, along the curve. 0: home."""
    middle = np.array([0, R, 0])
    slide = Rotation.from_euler('x', -s / R)
    p = Pose.__new__(Pose)
    p.turn = sheath.turn * slide
    p.move = sheath.move + sheath.turn.apply(middle - slide.apply(middle))
    return p


# upright on the right, the sheath out of sight
IDLE = Pose((12., -12.6, -12.), (-.13, .97, -.2), (-.85, -.15, -.5), HOLD)
IDLE_S = Pose((-15., -25., -6.), (-.7, -.4, .6), (.1, -1, -.3), LEFT)
# guard: the bare blade lifted across the view, below the crosshair, its edge ahead (Project Maintainer, 2027-01-01)
GUARD = Pose((14.5, -12.5, -13.5), (-.93, .33, -.16), (.25, .8, -.55), HOLD)
# before the draw cut: the sheath lies back along the left hip, the grip points ahead to the right
GUARD_S = Pose((-6.2, -7.6, -9.6), (-.86, -.28, .44), (.1, -1, -.25), LEFT)


def between(keys, t):
    """Smooth path through (time, Pose) keys."""
    times = [k[0] for k in keys]
    t = min(max(t, times[0]), times[-1])
    p = Pose.__new__(Pose)
    hands = np.array([k[1].turn.apply(on_curve(k[2])[0]) + k[1].move for k in keys])
    p.turn = Slerp(times, Rotation.concatenate([k[1].turn for k in keys]))([float(ease(keys, t))])[0]
    hand = PchipInterpolator(times, hands)(t)
    a = keys[0][2]
    p.move = hand - p.turn.apply(on_curve(a)[0])
    return p


def ease(keys, t):
    """Keys marked 'soft' are left and reached slowly; the others are passed at full speed."""
    for (t0, _, _, s0), (t1, _, _, s1) in zip(keys, keys[1:]):
        if t <= t1:
            q = (t - t0) / (t1 - t0)
            if s0 and s1:
                q = q * q * (3 - 2 * q)
            elif s0:
                q = q * q
            elif s1:
                q = 1 - (1 - q) ** 2
            return t0 + q * (t1 - t0)
    return t


def k(t, pose, a, soft=False):
    return (t, pose, a, soft)


def B(t, hold, tip, edge, soft=False):
    return k(t, Pose(hold, tip, edge, HOLD), HOLD, soft)


def S(t, hold, tip, edge, soft=False):
    return k(t, Pose(hold, tip, edge, LEFT), LEFT, soft)


def moves():
    """clip: (length, loops, blade at t, sheath at t). Blows land where the rules say: 0.20, 0.25 and 0.25 s."""
    still = lambda t: IDLE_S
    b_idle, s_idle = lambda t, soft=True: k(t, IDLE, HOLD, soft), lambda t, soft=True: k(t, IDLE_S, LEFT, soft)
    m = {}
    m['static_idle'] = (.1, True, lambda t: IDLE, still)
    # Cuts after the Project Maintainer's example (2027-01-01): the hand leaves, one long line of light crosses the
    # crosshair, the blade is gone for a moment and comes back. The two of the left click make an X.
    # 落弦: from the upper right to the lower left
    one = [b_idle(0), B(.11, (16., -8., -11.), (.5, .85, .1), (-.5, .1, -1), True), B(.165, (15., -11., -12.), (.35, .8, -.5), (-.8, -.5, -.3)),
           B(.20, (4., -14.5, -12.), (-.2, .5, -.85), (-.8, -.6, .1)), B(.245, (-13., -18., -11.), (-.9, -.35, -.3), (-.2, -.9, .3)),
           B(.32, (-21., -26., -8.), (-.9, -.5, 0), (0, -.9, .5), True), B(.47, (-21., -27., -8.), (-.8, .5, 0), (-.3, -.9, -.3), True),
           B(.6, (-4., -20., -11.), (-.3, .93, -.3), (-.6, -.2, -.75)), b_idle(.78)]
    m['melee_1'] = (.78, False, lambda t: between(one, t), still)
    # 回月: the wrist turns over on the left, from the upper left to the lower right
    two = [b_idle(0), B(.13, (-10., -12., -12.), (-.45, .88, -.1), (.6, .1, -.8), True), B(.205, (-10., -13., -12.), (-.45, .75, -.5), (.75, -.5, -.4)),
           B(.25, (1., -14.5, -12.), (.15, .5, -.85), (.8, -.6, .1)), B(.295, (16., -18., -11.), (.9, -.3, -.35), (.3, -.9, .3)),
           B(.37, (23., -25., -8.), (.95, -.4, .1), (.1, -.9, .4), True), B(.52, (23., -25., -8.), (.7, .7, 0), (.5, -.6, -.6), True),
           B(.68, (16., -13., -11.5), (.15, .97, -.2), (-.3, -.2, -.9)), b_idle(.86)]
    m['melee_2'] = (.86, False, lambda t: between(two, t), still)
    # inspect: the blade slanting up across the view, the wrist turns, then level from edge to edge
    look = [b_idle(0), B(.4, (-11., -15.5, -13.), (.72, .69, -.06), (.69, -.72, -.05), True), B(1.5, (-11.3, -15.2, -13.), (.71, .7, -.06), (.7, -.71, -.05), True),
            B(1.72, (9., -14., -12.), (.02, 1, -.12), (-.1, -.1, -1)), B(2.05, (17., -4.6, -12.), (-1, .03, -.06), (.03, -1, .12), True),
            B(3.9, (19.5, -4.4, -12.), (-1, .01, -.06), (.01, -1, .12), True), b_idle(4.4)]
    m['inspect'] = (4.4, False, lambda t: between(look, t), still)
    # guard: up in one short move, down again
    up = [b_idle(0), B(.07, (14.5, -11., -12.5), (-.6, .8, -.2), (-.2, .1, -.97)), k(.14, GUARD, HOLD, True)]
    m['guard_in'] = (.14, False, lambda t: between(up, t), still)
    down = [k(0, GUARD, HOLD, True), b_idle(.24)]
    m['guard_out'] = (.24, False, lambda t: between(down, t), still)
    breath = lambda t: .16 * math.sin(2 * math.pi * t / 2.4)

    def lifted(pose, y, x=0., z=0.):
        p = Pose.__new__(Pose)
        p.turn, p.move = pose.turn, pose.move + [x, y, z]
        return p
    m['guard_hold'] = (2.4, True, lambda t: lifted(GUARD, breath(t)), still)
    jolt = lambda t: math.exp(-t * 16) * math.sin(t * 60)
    m['guard_hit'] = (.25, False, lambda t: lifted(GUARD, -.7 * jolt(t), .3 * jolt(t), 1.6 * jolt(t)), still)
    # 斷潮, its own key: the sheath comes up to meet the blade, is pulled back while the blade springs out, level across the eye at 0.25
    home = .1
    to_sheath = [s_idle(0), k(.065, GUARD_S, LEFT, True)]
    back = [k(home, GUARD_S, LEFT), S(home + .08, (-10.5, -8.6, -7.6), (-.86, -.28, .5), (.1, -1, -.25)), S(home + .2, (-14., -12., -6.5), (-.8, -.35, .6), (.05, -1, -.3)), s_idle(home + .42)]
    holds = lambda t: between(to_sheath, t) if t < home else between(back, t)
    leaves = out_of(between(back, home + .06), 17)
    cut = [k(home + .06, leaves, HOLD), B(home + .11, (0., -7.6, -13.), (-.9, .12, -.45), (.45, -.3, -.85)), B(home + .15, (11., -12.5, -12.), (.0, .42, -.9), (1, -.25, 0)),
           B(home + .19, (20., -13., -11.), (.9, .05, -.45), (.45, -.35, .85)), B(home + .27, (25., -14., -8.), (1, .1, .15), (0, -.5, 1), True), B(home + .55, (25., -16., -8.), (.9, .45, .1), (.1, -.5, .9), True),
           B(home + .85, (17., -13.5, -11.), (.2, .97, -.15), (-.1, -.2, .95)), b_idle(home + 1.15)]

    def springs(t):
        if t < .04:                                      # the blade finds the mouth, then goes in along the curve
            return between([b_idle(0, False), k(.04, out_of(between(to_sheath, .04), 20), HOLD)], t)
        if t < home:
            q = (t - .04) / (home - .04)
            return out_of(holds(t), 20 + (2.6 - 20) * (1 - (1 - q) ** 2))
        return out_of(holds(t), 2.6 + (17 - 2.6) * ((t - home) / .06) ** 1.5) if t < home + .06 else between(cut, t)
    m['melee_3'] = (home + 1.15, False, springs, holds)
    low = [B(0, (9.5, -17., -7.), (-.1, .8, -.5), (0, -.5, -1), True), b_idle(.45)]
    low_s = [S(0, (-9., -18., -6.), (-.5, -.5, .8), (0, -1, -.4), True), s_idle(.5)]
    m['draw'] = (.5, False, lambda t: between(low, t), lambda t: between(low_s, t))
    m['put_away'] = (.3, False, lambda t: between(low, .45 - t * 1.5), lambda t: between(low_s, .5 - t * 1.66))
    return m


# The line of light: when it starts, when the blow lands, when it is gone, its slope, which way it runs, how long it is
STREAK = {'melee_1': (.165, .20, .29, 33, -1, 34), 'melee_2': (.215, .25, .34, -31, 1, 34), 'melee_3': (.21, .25, .36, 3, 1, 44)}


def light(name, t):
    """Where the line is and how large: it shoots out from one side, then runs out on the other."""
    start, lands, gone, slope, way, long = STREAK.get(name, (9, 10, 11, 0, 1, 1))
    turn = Rotation.from_euler('z', slope, degrees=True)
    if not start < t < gone:
        return turn, np.array([0, 0, -22.]), [0, 0, 0]
    q = min(1, (t - start) / (lands - start))
    left = min(1, max(0, (gone - t) / (gone - lands)))
    size = max(q * left, .01)
    side = -way * (1 - q) if t < lands else way * (1 - left)
    return turn, turn.apply([side * long, 0, 0]) + [0, 0, -22.], [round(size * long, 3), round(.5 + 1.9 * left, 3), 1]


# ---- keys ------------------------------------------------------------------
def euler(m):
    """geo.rotm backwards: m = Z(z) Y(-y) X(-x)."""
    return [-math.degrees(math.atan2(m[2, 1], m[2, 2])), math.degrees(math.asin(max(-1, min(1, m[2, 0])))), math.degrees(math.atan2(m[1, 0], m[0, 0]))]


def near(now, last):
    """The same turn, written so that it is close to the last one."""
    if last is None:
        return now
    ways = (now, [now[0] + 180, 180 - now[1], now[2] + 180])
    ways = [[v - 360 * round((v - l) / 360) for v, l in zip(w, last)] for w in ways]
    return min(ways, key=lambda w: sum((v - l) ** 2 for v, l in zip(w, last)))


def keyed(pose_turn, pose_move, pivot):
    """turn and place, as seen -> rotation and position of a bone with this pivot."""
    m = MIRROR @ pose_turn.as_matrix() @ MIRROR
    place = MIRROR @ (pose_move + AWAY) + CAM
    return euler(m), m @ np.array(pivot, float) + place - pivot


SHOULDERS = {'right': np.array([15., -23., 5.]), 'left': np.array([-17., -22., 5.])}


def reach(side, hand, grip):
    """The arm from this hand to the shoulder out of sight; its box turned with the grip."""
    y = hand - SHOULDERS[side]                          # the hand is the upper end
    y /= np.linalg.norm(y)
    x = grip - y * (grip @ y)
    x = x / np.linalg.norm(x) if np.linalg.norm(x) > .15 else np.cross(y, [0, 0, 1.])
    return Rotation.from_matrix(np.stack([x, y, np.cross(x, y)], 1))


def bake():
    clips = {}
    for name, (length, loops, blade, sheath_at) in moves().items():
        n = max(1, round(length / STEP))
        times = [length * i / n for i in range(n + 1)]
        if name == 'static_idle':
            times = [0.]
        bones = {b: {'rotation': {}, 'position': {}} for b in ('blade', 'sheath', 'right', 'left')}
        bones['slash_illuminated'] = {'rotation': {}, 'position': {}, 'scale': {}}
        last = dict.fromkeys(bones)
        for t in times:
            b, s = blade(t), sheath_at(t)
            # the grips sit on the side of the part that faces the arm
            hands = {'right': (b.turn.apply(on_curve(HOLD)[0] + [.5, -.2, 0]) + b.move, b.turn.apply([0, 0, 1.])),
                     'left': (s.turn.apply(on_curve(LEFT)[0] + [0, -1.6, 0]) + s.move, s.turn.apply([0, 0, 1.]))}
            parts = {'blade': (b.turn, b.move, [0, 0, 0]), 'sheath': (s.turn, s.move, [0, 0, 0])}
            for side, (hand, grip) in hands.items():
                turn = reach(side, hand, grip)
                pivot = np.array([6. if side == 'right' else -6., 11, 0])
                parts[side] = (turn, hand - turn.apply(MIRROR @ pivot), pivot)
            turn, move, size = light(name, t)
            parts['slash_illuminated'] = (turn, move - AWAY, [0, 0, 0])
            bones['slash_illuminated']['scale'][f'{t:.4f}'] = size
            for bone, (turn, move, pivot) in parts.items():
                angles, place = keyed(turn, move, pivot)
                last[bone] = near(angles, last[bone])
                bones[bone]['rotation'][f'{t:.4f}'] = [round(v, 3) for v in last[bone]]
                bones[bone]['position'][f'{t:.4f}'] = [round(float(v), 3) for v in place]
        for side in ('right', 'left'):
            bones[side]['scale'] = [1, 1.5, 1]
        clips[name] = {'animation_length': length, 'bones': bones}
        if loops:
            clips[name]['loop'] = True
    clips.update(steps())
    return {'format_version': '1.8.0', 'animations': clips}


def steps():
    """Walking and running move the root a little, on top of whatever the hands do."""
    def sway(length, x, y, roll, low=0., tilt=0., n=12):
        keys = {'position': {}, 'rotation': {}}
        for i in range(n + 1):
            g = 2 * math.pi * i / n
            keys['position'][f'{length * i / n:.4f}'] = [round(x * math.sin(g), 3), round(low - y * abs(math.sin(g)), 3), 0]
            keys['rotation'][f'{length * i / n:.4f}'] = [tilt, 0, round(roll * math.sin(g), 3)]
        return {'loop': True, 'animation_length': length, 'bones': {'root': keys}}

    def still(low=0., tilt=0., since=None, length=.2):
        at0, at1 = (since or (low, tilt)), (low, tilt)
        keys = {'position': {'0.0': [0, at0[0], 0], str(length): [0, at1[0], 0]}, 'rotation': {'0.0': [at0[1], 0, 0], str(length): [at1[1], 0, 0]}}
        return {'animation_length': length, 'bones': {'root': keys}}
    run_ = (-1.2, -7.)
    return {'idle': {**sway(3.2, .06, .12, .15), 'loop': True}, 'walk_forward': sway(1., .35, .3, .5), 'walk_backward': sway(1., .3, .25, .4), 'walk_sideway': sway(1., .25, .25, .6),
            'run_start': still(*run_, since=(0., 0.)), 'run': sway(.8, .9, .7, 1.4, *run_), 'run_hold': {**still(*run_, length=.5), 'loop': True}, 'run_end': still(since=run_)}


def for_game(clips):
    """The game turns an animated bone the other way round y and z than preview_gun.py draws it (seen in game, 2027-01-01)."""
    flip = lambda v: [v[0], -v[1], -v[2]] if isinstance(v, list) else v
    return {**clips, 'animations': {n: {**c, 'bones': {b: {k: ({t: flip(v) for t, v in keys.items()} if isinstance(keys, dict) else flip(keys)) if k == 'rotation' else keys
                                                           for k, keys in bone.items()} for b, bone in c['bones'].items()}} for n, c in clips['animations'].items()}}


def clean(k):
    """No -0.0: GeckoLib reads every animation file too and stumbles over it."""
    if isinstance(k, dict):
        return {a: clean(b) for a, b in k.items()}
    return [clean(v) for v in k] if isinstance(k, list) else k + 0. if isinstance(k, float) else k


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    skin = Image.new('RGBA', (64, 16))
    for i, n in enumerate(NAMES):
        skin.paste((*SHADES[n], 255), (i * 4, 0, i * 4 + 4, 4))
    skin.save(out / 'tachi.png')
    (out / 'tachi_geo.json').write_text(json.dumps(model(), indent=1))
    clips = clean(bake())
    (out / 'preview.animation.json').write_text(json.dumps(clips, indent=1))        # for preview_gun.py
    (out / 'tachi.animation.json').write_text(json.dumps(clean(for_game(clips)), indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main()
