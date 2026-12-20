"""Moves a skill's arms until the weapon clears the body, between ticks too, and
writes the angles back into scripts/art/build_triform_poses.py.

  python3 .claude/skills/transforming-weapon/tune_pose.py <skill>

Run build_triform_poses.py afterwards. Needs numpy. It tries the arm angles
first, then the same with the body turned less: its corner is often in the way.
"""
import itertools
import math
import multiprocessing as mp
import re
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
import build_triform_poses as poses                                # noqa: E402

LIMIT = -.6
SOURCE = 'scripts/art/build_triform_poses.py'
name = sys.argv[1]
form, base, end, _ = poses.SKILLS[name]
weapon = poses.in_hand(form)


def moves(keys):
    """What build() writes, without the file."""
    out, last = [], {}
    for tick, key in poses.baked(keys):
        for limb, (place, turned) in poses.solve(key, weapon, poses.FEET.get(name)).items():
            value = dict(zip('xyz', map(float, place)))
            if turned:
                if limb in last:
                    old = last[limb]
                    other = [turned[0] + math.pi, math.pi - turned[1], turned[2] + math.pi]
                    near = [[v + 2 * math.pi * round((o - v) / (2 * math.pi)) for v, o in zip(t, old)] for t in (turned, other)]
                    turned = min(near, key=lambda t: sum((a - b) ** 2 for a, b in zip(t, old)))
                last[limb] = turned
                value |= dict(zip(('pitch', 'yaw', 'roll'), map(float, turned)))
            out.append({'tick': tick, limb: value})
    return {'emote': {'moves': out}}


def closest(job):
    keys, tick = job
    data = moves(keys)
    low, high = (min(keys), end) if tick is None else (max(min(keys), tick - 2.5), min(end, tick + 2.5))
    return min(poses.clearance(poses.sample(data, t), weapon)[0] for t in np.arange(low, high + .1, .5))


def arms(pool, keys):
    steps = list(itertools.product((-16, -8, -4, 0, 4, 8, 16), (-12, -6, 0, 6)))
    for _ in range(2):
        for tick in sorted(keys):
            body, lean, (side, down), blade, step = keys[tick]
            tries = [{**keys, tick: (body, lean, (side + a, down + d), blade, step)} for a, d in steps]
            gaps = pool.map(closest, [(k, tick) for k in tries])
            keys = tries[max(range(len(tries)), key=lambda i: min(gaps[i], .5) - .01 * (abs(steps[i][0]) + abs(steps[i][1])))]
    return keys


def write(keys):
    text = open(SOURCE).read()
    i = text.index(name.upper() + ' = (')
    j = re.search(r'\n(?=# |[A-Z]+ = )', text[i:]).start() + i
    part = text[i:j]
    for tick, key in keys.items():
        row = f'    {tick}: ({key[0]}, {key[1]}, {key[2]}, {key[3]}, {key[4]})'
        part, found = re.subn(r'    %d: \(.*?\)\)(?=[,}])' % tick, lambda m: row, part, count=1)
        assert found == 1, tick
    open(SOURCE, 'w').write(text[:i] + part + text[j:])


def main():
    print('before', closest((base, None)))
    best = None
    with mp.get_context('fork').Pool(5) as pool:
        for share in (1, .8, .6):
            keys = arms(pool, {t: (round(k[0] * share), *k[1:]) for t, k in base.items()})
            gap = closest((keys, None))
            print('body turned', share, 'closest', gap)
            if best is None or gap > best[0]:
                best = (gap, keys)
            if gap >= LIMIT:
                break
    write(best[1])
    print('written' if best[0] >= LIMIT else 'written, but it still touches the body')


if __name__ == '__main__':
    main()
