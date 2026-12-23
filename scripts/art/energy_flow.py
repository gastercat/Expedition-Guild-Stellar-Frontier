"""The energy between the rails of 墜星, after the concept art by Rena. Used by
build_falling_star.py. Needs numpy.

Three waves wind round each other from the emitter to just past the muzzle,
with small sparks on them. The mesh stands still; the picture moves: it is an
animated texture whose pulses run towards the muzzle, so the game plays it by
itself and nothing has to be scripted. One column of the picture per wave.
Sizes in blocks, no random numbers.
"""
import json
from math import cos, pi, sin

import numpy as np

START, END = -36.5, -106           # the emitter's tip, and past the muzzle (-99)
WAVES, STEPS, LENGTH = 3, 72, 23   # LENGTH: blocks per turn
FRAMES, W, H = 24, 16, 64          # frames; texels across one wave, and along it
PULSES = 2                         # on one wave at a time
SECONDS = 1.2                      # until a pulse is where the one before it was


def path(k, t):
    """Point of wave k, t from 0 to 1. It opens after the emitter and closes in front of the muzzle."""
    z = START + (END - START) * t
    open_ = min(1, t / .16, (1 - t) / .12)
    open_ = open_ * open_ * (3 - 2 * open_)
    a = (z - START) * 2 * pi / LENGTH + k * 2 * pi / WAVES
    return np.array([2.3 * open_ * cos(a), .92 * open_ * sin(a), z])


def faces():
    """(corners, (u, v) of each). u picks the wave, v runs from emitter to muzzle."""
    out = []
    for k in range(WAVES):
        u0, u1 = (k + .03) / WAVES, (k + .97) / WAVES
        for i in range(STEPS):
            t0, t1 = i / STEPS, (i + 1) / STEPS
            a, b = path(k, t0), path(k, t1)
            for side in ((0, .42, 0), (.42, 0, 0)):                          # seen from the side, and from above and below
                s = np.array(side)
                out.append(([a - s, b - s, b + s, a + s], [(u0, t0), (u0, t1), (u1, t1), (u1, t0)]))
        for i in range(5):                                                   # a spark lights up when a pulse passes it
            t = .2 + (i + k / WAVES) * .14
            p, u = path(k, t), (k + .5) / WAVES
            for a in range(4):
                tip = np.array([0, sin(a * pi / 2) * .95, cos(a * pi / 2) * .95])
                for s in (1, -1):
                    c = np.array([0, sin(a * pi / 2 + s * pi / 4) * .2, cos(a * pi / 2 + s * pi / 4) * .2])
                    out.append(([p, p + tip, p + c, p + c], [(u, t)] * 4))
    return out


def picture():
    """The frames below each other: RGBA."""
    image = np.zeros((FRAMES * H, W * WAVES, 4), 'uint8')
    across = np.abs(np.arange(W) + .5 - W / 2) / (W / 2)
    along = (np.arange(H) + .5) / H
    for f in range(FRAMES):
        for k in range(WAVES):
            behind = (f / FRAMES + k / WAVES - along * PULSES) % 1           # 0 at the head of a pulse, then its tail
            pulse = np.exp(-behind * 4.5) + .6 * np.exp(-(1 - behind) * 26)
            fade = np.clip(np.minimum(along / .05, (1 - along) / .1), 0, 1)
            core = np.clip(1 - across / .34, 0, 1)[None] ** .6
            heat = np.clip(core * (.25 + .9 * pulse[:, None]), 0, 1)[..., None]
            colour = np.array([255, 78, 208]) * (1 - heat) + np.array([255, 240, 252]) * heat
            glow = (1 - across[None]) ** 1.5
            alpha = np.clip(core * (.72 + .4 * pulse[:, None]) + glow * (.14 + .6 * pulse[:, None]), 0, 1) * fade[:, None]
            image[f * H:(f + 1) * H, k * W:(k + 1) * W] = np.concatenate([colour, alpha[..., None] * 255], 2)
    return image


def mcmeta():
    return json.dumps({'animation': {'frametime': round(SECONDS * 20 / FRAMES), 'interpolate': True, 'width': W * WAVES, 'height': H}})


def obj():
    lines, n, all_ = ['# Written by scripts/art/energy_flow.py. Do not edit.', 'mtllib energy_flow.mtl', 'vn 0 1 0', 'o flow', 'usemtl glow'], 0, faces()
    for p, uv in all_:
        for (x, y, z), (u, v) in zip(p, uv):
            lines += [f'v {x:.4f} {y:.4f} {z:.4f}', f'vt {u:.4f} {1 - v:.4f}']
        ids = [f'{n + k}/{n + k}/1' for k in (1, 2, 3, 4)]
        lines += ['f ' + ' '.join(ids), 'f ' + ' '.join(ids[::-1])]
        n += 4
    return '\n'.join(lines) + '\n', 'newmtl glow\nKa 1 1 1\nKd 1 1 1\nmap_Kd energy_flow.png\n', 2 * len(all_)
