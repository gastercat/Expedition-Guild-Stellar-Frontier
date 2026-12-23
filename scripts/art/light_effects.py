"""The light of 墜星 while it charges and fires. Used by build_falling_star.py.
Needs numpy.

- rays:     shafts that shoot out of the magic circle, gold and magenta.
- pillars:  upright shafts behind it, as in the concept art by Rena.
- gather:   threads of light drawn into the muzzle.
- orb, halo:  the ball at the muzzle, and the glow and flare around it.
- beam_core, beam, beam_glow:  the shot, from the inside out.
- shock:    a ring thrown off by the shot.

What is see-through hides what the game draws after it, so the solid inside of
the ball and of the beam are parts of their own that come first, and rays and
pillars come last of all. In blocks, muzzle at -Z, no random numbers.
"""
from math import cos, pi, sin

import numpy as np

FOCUS = -105                       # where the ball is, just past the muzzle
BEAM = 170                         # how far the shot goes
TURNING = ('rays',)                # these turn: see star_circle.py about their normals
SOLID = ('orb', 'beam_core')
N = 64
WHITE, STRONG, WEAK = .125, .375, .625     # rows of plain colour in the fourth column


def picture():
    """Four columns: magenta shaft, gold shaft, both clear at the far end;
    a shaft clear at both ends; plain colours. RGBA."""
    image = np.zeros((N, N, 4))
    x = np.abs((np.arange(16) + .5) / 8 - 1)[None]
    y = ((np.arange(N) + .5) / N)[:, None]
    core, soft = np.clip(1 - x / .3, 0, 1), (1 - x) ** 1.4
    for k, (rgb, along) in enumerate((((255, 92, 214), (1 - y) ** 1.3), ((255, 196, 96), (1 - y) ** 1.3), ((214, 112, 255), np.sin(pi * y) ** 1.2))):
        heat = (core * along)[..., None] * .75
        image[:, k * 16:(k + 1) * 16, :3] = np.array(rgb) * (1 - heat) + np.array([255, 244, 250]) * heat
        image[:, k * 16:(k + 1) * 16, 3] = 255 * np.clip(along * (.8 * soft + .3 * core), 0, 1)
    for k, rgba in enumerate(((255, 252, 255, 255), (255, 150, 230, 72), (236, 92, 226, 60), (255, 214, 140, 255))):
        image[k * 16:(k + 1) * 16, 48:] = rgba
    return image.astype('uint8')


class Light:
    def __init__(self):
        self.faces = []                                                      # corners, (u, v) of each, animated or not, both sides or not

    def strip(self, a, b, wa, wb, column, up, v=(0, 1), flow=False):
        """From a to b, wa wide there and wb here, facing along up."""
        a, b = np.array(a, float), np.array(b, float)
        s = np.cross(np.array(up, float), b - a)
        s /= 2 * np.linalg.norm(s)
        u0, u1 = ((column + .03) / 3, (column + .97) / 3) if flow else ((column + .02) / 4, (column + .98) / 4)
        self.faces.append(([a - s * wa, b - s * wb, b + s * wb, a + s * wa], [(u0, v[0]), (u0, v[1]), (u1, v[1]), (u1, v[0])], flow, True))

    def shaft(self, a, b, wa, wb, column, **more):
        """Two strips across each other, to be seen from anywhere."""
        d = np.array(b, float) - a
        up = np.cross(d, [0, 0, 1] if abs(d[2]) < .8 * np.linalg.norm(d) else [0, 1, 0])
        self.strip(a, b, wa, wb, column, up, **more)
        self.strip(a, b, wa, wb, column, np.cross(d, up), **more)

    def tube(self, profile, row, n=12):
        """(radius, z) turned round the axis, seen from outside, in one plain colour."""
        t = np.arange(n + 1) * 2 * pi / n
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for a, b in zip(t, t[1:]):
                q = [np.array([cos(k) * r, sin(k) * r, z]) for k, r, z in ((a, r0, z0), (b, r0, z0), (b, r1, z1), (a, r1, z1))]
                out = np.array([cos((a + b) / 2) * (z0 - z1), sin((a + b) / 2) * (z0 - z1), r1 - r0])
                if np.cross(q[2] - q[0], q[3] - q[1]) @ out < 0:
                    q = q[::-1]
                self.faces.append((q, [(.875, row)] * 4, False, False))


def ball(r, n=6):
    return [(r * sin(k * pi / n), FOCUS + r * cos(k * pi / n)) for k in range(n + 1)]


def lights():
    out = {n: Light() for n in ('orb', 'beam_core', 'gather', 'halo', 'beam', 'beam_glow', 'shock', 'rays', 'pillars')}
    for i in range(24):
        a = i * pi / 12 + .06
        d = np.array([cos(a), sin(a), 0])
        reach = (58, 40, 49, 36)[i % 4]
        out['rays'].strip(d * 11 + [0, 0, 16], d * reach + [0, 0, 16 + .12 * reach], 1, (8.5, 4.4, 6.2, 3.6)[i % 4], i % 2, (0, 0, 1))
    for i, (x, z, low, high, w) in enumerate(((-46, 20, -34, 58, 3), (-37, 27, -26, 40, 1.6), (-25, 31, -40, 66, 2.4), (-9, 35, -30, 74, 2), (10, 33, -42, 60, 3),
                                              (24, 30, -28, 78, 1.8), (36, 26, -38, 50, 2.6), (47, 19, -30, 64, 2.2))):
        out['pillars'].shaft((x, low, z), (x, high, z), w, w, 2)
    for i in range(32):                                                      # threads, evenly over a wide cone round the muzzle
        a, lean = i * pi * (3 - 5 ** .5), .35 + 1.5 * (i + .5) / 32
        d = np.array([cos(a) * sin(lean), sin(a) * sin(lean), -cos(lean)])
        start = np.array([0, 0, FOCUS]) + d * (22 + 6 * (i % 3))
        out['gather'].shaft(start, np.array([0, 0, FOCUS]) + d * 2.6, 1.5, .5, i % 3, flow=True, v=(.06, .9))
    out['orb'].tube(ball(3.1, 10), WHITE, 20)
    out['halo'].tube(ball(4.7, 10), STRONG, 20)
    for d, length in (((0, 1, 0), 27), ((0, -1, 0), 27), ((1, 0, 0), 20), ((-1, 0, 0), 20), ((0, 0, -1), 22)):
        out['halo'].shaft((0, 0, FOCUS), np.array([0, 0, FOCUS]) + np.array(d) * length, 3.4, .1, 0)
    end = FOCUS - BEAM
    out['beam_core'].tube([(0, FOCUS + 1), (2.7, FOCUS), (2.7, end), (0, end - 9)], WHITE, 16)
    out['beam'].tube([(2.8, FOCUS + 1), (4.3, FOCUS - 3), (4.3, end), (0, end - 12)], STRONG, 16)
    out['beam_glow'].tube([(4.4, FOCUS + 1), (6.4, FOCUS - 6), (6.4, end), (0, end - 15)], WEAK, 16)
    steps = 68
    for k in range(3):                                                       # threads round it, running away from the muzzle
        at = lambda i: np.array([cos(i * .33 + k * 2 * pi / 3) * 7.4, sin(i * .33 + k * 2 * pi / 3) * 7.4, FOCUS - BEAM * i / steps])
        for i in range(steps):
            v0 = (i % 17) / 17 * .8 + .1
            middle = (at(i) + at(i + 1)) / 2 * [1, 1, 0]
            out['beam_glow'].strip(at(i), at(i + 1), 2, 2, k, middle, flow=True, v=(v0, v0 + .8 / 17))
    for r, w, column in ((7.6, 3.4, 0), (11, 1.6, 1)):
        t = np.arange(49) * 2 * pi / 48
        for a, b in zip(t, t[1:]):
            p, q = np.array([cos(a), sin(a), 0]), np.array([cos(b), sin(b), 0])
            u = (column + .5) / 4
            z = np.array([0, 0, FOCUS])
            out['shock'].faces.append(([p * r + z, q * r + z, q * (r + w) + z, p * (r + w) + z], [(u, .05), (u, .05), (u, .8), (u, .8)], False, True))
    return out


def obj():
    lines, n, count = ['# Written by scripts/art/light_effects.py. Do not edit.', 'mtllib light_effects.mtl', 'vn 0 1 0', 'vn 0 0 1'], 0, {}
    for name, light in lights().items():
        lines.append(f'o {name}')
        count[name] = sum(1 + both for _, _, _, both in light.faces)
        for flow in (False, True):
            some = [f for f in light.faces if f[2] == flow]
            lines += ['usemtl ' + ('flow' if flow else 'light')] if some else []
            for p, uv, _, both in some:
                for (x, y, z), (u, v) in zip(p, uv):
                    lines += [f'v {x:.4f} {y:.4f} {z:.4f}', f'vt {u:.4f} {1 - v:.4f}']
                ids = [f'{n + k}/{n + k}/{2 if name in TURNING else 1}' for k in (1, 2, 3, 4)]
                lines += ['f ' + ' '.join(ids)] + (['f ' + ' '.join(ids[::-1])] if both else [])
                n += 4
    return '\n'.join(lines) + '\n', ''.join(f'newmtl {m}\nKa 1 1 1\nKd 1 1 1\nmap_Kd {f}\n' for m, f in (('light', 'light_effects.png'), ('flow', 'energy_flow.png'))), count
