"""How 墜星 charges and fires, as the functions of a test data pack. Used by
build_falling_star.py. Needs numpy.

    /function egsf_probe:charge     above whoever runs it, muzzle where they look
    /function egsf_probe:fire       the same, and then one shot
    /function egsf_probe:clear

Order: the magic circle opens, the cannon grows out of it, the wings unfold one
after the other, joint and wings start to turn, the energy runs to the muzzle.
Then it goes on turning until clear. The pace of the charge is settled (Project
Maintainer, 2026-12-24). A shot: the ball at the muzzle shrinks, the beam leaves,
the cannon is pushed back, and all of it is as before at the end.

Every part is an item_display. pose() says exactly where a part is at any tick;
every STEP ticks each moving part is given its next pose, and the game fills in
the ticks between. A pose far away would not do: the game moves position and
turn apart from each other, and the hinge of a wing would come loose.
"""
from math import cos, pi, sin

import numpy as np

from cannon_sounds import SHOT_ONLY, TIMES

STEP = 3
READY = 141                        # ticks until all of it is up, a multiple of STEP
ROUND = 120                        # ticks after which every turn is back where it was
TURN, INNER, ORBITS = 9, -3, 6     # degrees per tick; ROUND times each is whole turns
FOLD = 42                          # degrees a wing leans back when closed
HINGE = 4.2                        # blocks from the axis
ENERGY = 36.5                      # blocks from the origin to where the energy starts
UP = 26                            # blocks above whoever calls it
ITEM = 'structure_void'
SHOT = 156                         # tick at which the beam leaves
FOCUS = 105                        # blocks from the origin to the ball at the muzzle
KICK = 5                           # blocks the shot pushes the cannon back
RAYS = 3                           # degrees per tick
LIGHTS = {'orb': 20, 'beam_core': 21, 'gather': 22, 'halo': 23, 'beam': 24, 'beam_glow': 25, 'shock': 26, 'pillars': 27, 'rays': 28}
# in the order they are drawn: solid ones first, see-through ones that cover much last
PARTS = {'hull': 10, 'turn': 11, **{f'wing_{i}': 11 + i for i in range(1, 7)}, 'orb': 20, 'beam_core': 21, 'outer': 2, 'inner': 3, 'orbits': 4, 'flow': 5,
         **{n: k for n, k in LIGHTS.items() if k > 21}}
GONE = .001
NEAR, FAR = 70, 190                # blocks: full loudness up to here, softer up to there


def smooth(t, start, length):
    u = min(1, max(0, (t - start) / length))
    return u * u * (3 - 2 * u)


def spring(t, start, length):
    """Goes a little too far and comes back."""
    u = min(1, max(0, (t - start) / length)) - 1
    return 1 + 2.2 * u ** 3 + 1.2 * u ** 2


def about(axis, degrees):
    a = degrees * pi / 360
    return np.array([*(np.array(axis) * sin(a)), cos(a)])


def times(p, q):
    (a, b, c, d), (x, y, z, w) = p, q
    return np.array([d * x + a * w + b * z - c * y, d * y - a * z + b * w + c * x, d * z + a * y - b * x + c * w, d * w - a * x - b * y - c * z])


def turned(q, v):
    return times(times(q, [*v, 0]), q * [-1, -1, -1, 1])[:3]


def pose(part, t, wheel, shot=False):
    """(position, turn, size) seen from the entity, which looks along +z. The
    game shows the model turned round, so x and z are the other way."""
    if part in LIGHTS:
        return light(part, t, shot)
    axis, back = (0, 0, 1), np.array([0, 0, kick(t) if shot else 0])
    if part in ('outer', 'inner', 'orbits'):
        start, speed = {'outer': (0, 0), 'inner': (6, INNER), 'orbits': (10, ORBITS)}[part]
        size = max(.01, spring(t, start, 18))
        return np.array([0, 0, -14.5 * (1 - size)]), about(axis, speed * (t - READY)), [size] * 3
    if part == 'flow':
        size = max(.001, smooth(t, 99, 36))
        return np.array([0, 0, ENERGY * (1 - size)]) + back, about(axis, 0), [1, 1, size]
    size = max(.01, spring(t, 18, 24))
    if part == 'hull':
        return back, about(axis, 0), [size] * 3
    u = min(1, max(0, (t - 60) / 80))
    angle = TURN * 80 * (u ** 3 - u ** 4 / 2) + TURN * max(0, t - 140)
    spin = about(axis, angle - TURN * (READY - 140))
    if part == 'turn':
        return back, spin, [size] * 3
    i = int(part[-1])
    a = (60 * i - 30) * pi / 180
    out = np.array([cos(a), sin(a), 0])                                      # from the axis to the tip, in the entity's view
    lean = about(np.cross(out, (0, 0, -1)), FOLD * (1 - spring(t, 39 + 3 * i, 18)))
    hinge = out * HINGE + np.array([0, 0, -wheel])
    turn = times(spin, lean)
    return turned(spin, hinge - turned(lean, hinge)) * size + back, turn, [size] * 3


def light(part, t, shot):
    """The same for the light. What is not there yet is too small to see."""
    still, front = about((0, 0, 1), 0), np.array([0, 0, FOCUS])
    if part == 'rays':
        return np.array([0, 0, -16 * (1 - max(GONE, spring(t, 12, 24)))]), about((0, 0, 1), RAYS * (t - READY)), [max(GONE, spring(t, 12, 24))] * 3
    if part == 'pillars':
        return np.zeros(3), still, [1, max(GONE, smooth(t, 21, 45)), 1]
    after = t - SHOT if shot else -99
    if part == 'shock':
        size = GONE if after < 0 or after >= 24 else .3 + 3.4 * smooth(after, 0, 21)
        far = 0 if size == GONE else 26 * smooth(after, 0, 24)
        return front * (1 - size) + np.array([0, 0, far]), still, [size] * 3
    if part.startswith('beam'):
        wide = GONE if after < 0 else (1.35 - .35 * smooth(after, 0, 6) + .05 * sin(after * pi / 3 + .5)) * (1 - smooth(after, 36, 12))
        long = GONE if after < 0 or after > 48 else 1
        return front * (1 - long), still, [max(GONE, wide)] * 2 + [long]
    size = smooth(t, 99, 42)
    if part == 'gather':
        size *= 1 - smooth(after, -9, 6) + smooth(after, 60, 42)
    else:                                                                    # orb and halo
        size *= 1 + (.07 * sin((t - READY) * pi / 15) if t > READY else 0)
        if after > -12:
            size *= 1 - .7 * smooth(after, -12, 9) if after < 0 else 2.1 * (1 - smooth(after, 6, 42)) + smooth(after, 57, 45)
    return front * (1 - max(GONE, size)), still, [max(GONE, size)] * 3


def kick(t):
    return -KICK * smooth(t, SHOT - 3, 6) * (1 - smooth(t, SHOT + 6, 36))


def nbt(p):
    put = lambda v: '[' + ','.join(f'{k + 0.:.4f}f' for k in v) + ']'
    where, turn, size = p
    return f'transformation:{{translation:{put(where)},left_rotation:{put(turn)},right_rotation:[0f,0f,0f,1f],scale:{put(size)}}}'


def functions(wheel):
    """Name to text. wheel: how far behind the origin the wings stand, in blocks."""
    last = READY + ROUND
    out = {'clear': 'kill @e[type=item_display,tag=egsf_fs]\n' + ''.join(f'stopsound @a master egsf_probe:cannon.{n}\n' for n in TIMES) + ''.join(f'schedule clear egsf_probe:{way}/{t}\n' for way in ('step', 'shot') for t in range(STEP, last + STEP, STEP))}
    summon = [f'summon item_display ~ ~ ~ {{Tags:["egsf_fs","egsf_fs_{part}"],view_range:8f,item:{{id:"{ITEM}",Count:1b,tag:{{CustomModelData:{model}}}}},{nbt(pose(part, 0, wheel))}}}'
              for part, model in PARTS.items()]
    for name, way in (('charge', 'step'), ('fire', 'shot')):
        shot = way == 'shot'
        out[name] = f'function egsf_probe:clear\nexecute at @s rotated ~ 0 positioned ~ ~{UP} ~ run function egsf_probe:{way}/start\n'
        out[f'{way}/start'] = '\n'.join(summon + ['tp @e[type=item_display,tag=egsf_fs,distance=..1] ~ ~ ~ ~ ~', *sounds(0, shot), f'schedule function egsf_probe:{way}/{STEP} 1t']) + '\n'
        for t in range(STEP, last + STEP, STEP):                             # a step sends where things are at its end
            lines = []
            for part in PARTS:
                before, now = nbt(pose(part, t - STEP, wheel, shot)), nbt(pose(part, t, wheel, shot))
                if before != now:
                    lines.append(f'data merge entity @e[type=item_display,tag=egsf_fs_{part},limit=1] {{start_interpolation:0,interpolation_duration:{STEP},{now}}}')
            lines += sounds(t, shot)
            lines.append(f'schedule function egsf_probe:{f"{way}/{t + STEP}" if t < last else f"step/{READY + STEP}"} {STEP}t')
            out[f'{way}/{t}'] = '\n'.join(lines) + '\n'
    return out


def sounds(t, shot):
    """What is heard at tick t, and the flash at the muzzle."""
    at = 'execute as @e[type=item_display,tag=egsf_fs_hull,limit=1] at @s'
    out = []
    if shot and t == SHOT - 3:                                               # nothing at all, for a moment
        out.append(f'{at} run stopsound @a[distance=..{FAR}] master egsf_probe:cannon.hum')
    for name, start in TIMES.items():
        if t == start and (shot or name not in SHOT_ONLY):
            out += [f'{at} run playsound egsf_probe:cannon.{name} master @a[distance={who}] ~ ~ ~ {loud} 1 {loud}'
                    for who, loud in ((f'..{NEAR}', 1), (f'{NEAR}.01..{FAR}', .5))]
    if shot and t == SHOT:
        out += [f'{at} positioned ^ ^ ^{FOCUS} run particle minecraft:{p} force' for p in ('flash ~ ~ ~ 1 1 1 0 6', 'end_rod ~ ~ ~ 3 3 3 .9 160')]
    return out
