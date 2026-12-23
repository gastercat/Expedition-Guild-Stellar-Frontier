"""The magic circle behind 墜星, after the concept art by Rena. Used by
build_falling_star.py. Needs numpy.

Three layers. The outer one stands still, the others can turn at their own
speed. The game darkens what does not look at the sky, light of its own or
not: the outer layer says it looks up and is fully bright, but on a turning
layer that would flicker, so those look along the axis and stay at 74 %.


- outer:  a double gold ring with ticks like an astrolabe, and eight stars.
- inner:  a ring of small signs, and three squares turned into a twelve-pointed star.
- orbits: three magenta rings, each leaning another way.

All of it is thin strips that shine by themselves. A strip shows a gradient
across its width, clear at both rims and bright in the middle: that is the
glow. The signs are made up from strokes and mean nothing. Sizes in blocks,
centre on the barrel's axis at PLANE, no random numbers.
"""
from math import cos, pi, sin

import numpy as np

PLANE = 14.5                       # behind the wings, across the thrusters
GOLD, PINK = 0, 1
CORE = {GOLD: ((255, 246, 205), (255, 190, 84)), PINK: ((255, 226, 248), (255, 84, 204))}   # middle, glow
N = 16


def gradient():
    """Two 16-texel gradients side by side: RGBA."""
    image = np.zeros((N, 2 * N, 4), 'uint8')
    for k, (core, glow) in CORE.items():
        for y in range(N):
            d = abs(y + .5 - N / 2) / (N / 2)                                # 0 in the middle, 1 at the rim
            mix = np.clip((d - .1) / .3, 0, 1)
            image[y, k * N:(k + 1) * N, :3] = np.array(core) * (1 - mix) + np.array(glow) * mix
            image[y, k * N:(k + 1) * N, 3] = 255 if d < .22 else 210 * (1 - d) ** 1.6
    return image


class Layer:
    def __init__(self):
        self.faces = []                                                      # corners, (u, v) of each

    def quad(self, p, v, colour):
        u = (colour + .5) / 2
        self.faces.append((np.array(p, float), [(u, k) for k in v]))

    def line(self, a, b, width, colour, up=(0, 0, 1)):
        """A strip from a to b that faces along up."""
        a, b = np.array([*a, 0][:3], float), np.array([*b, 0][:3], float)
        side = np.cross(up, b - a)
        side *= width / 2 / np.linalg.norm(side)
        self.quad([a - side, b - side, b + side, a + side], (.02, .02, .98, .98), colour)

    def ring(self, r, width, colour, n=72, turn=np.eye(3)):
        t = np.arange(n + 1) * 2 * pi / n
        rim = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
        for a, b in zip(rim, rim[1:]):
            self.quad([turn @ (a * (r - width / 2)), turn @ (b * (r - width / 2)), turn @ (b * (r + width / 2)), turn @ (a * (r + width / 2))],
                      (.02, .02, .98, .98), colour)

    def star(self, x, y, size, colour, turn=0):
        """Four long points and a glow that fades towards them."""
        at = lambda a, r: (x + cos(a) * r, y + sin(a) * r, .05)
        for i in range(4):
            a = turn + i * pi / 2
            for s in (1, -1):
                self.quad([(x, y, .05), at(a, size), at(a + s * pi / 4, size * .17), at(a + s * pi / 4, size * .17)], (.5, .66, .66, .66), colour)


def circle():
    outer, inner, orbits = Layer(), Layer(), Layer()
    polar = lambda r, a: (cos(a) * r, sin(a) * r)

    outer.ring(31, 1.5, GOLD, 96)
    outer.ring(28.2, .9, GOLD, 96)
    for i in range(72):
        a = i * pi / 36
        if i % 9:
            outer.line(polar(28.4, a), polar(29.9 if i % 3 else 30.8, a), .5, GOLD)
    for i in range(8):
        a = i * pi / 4 + pi / 2
        outer.star(*polar(31 if i % 2 == 0 else 28.2, a), (6.2, 3.1)[i % 2], GOLD, a)

    inner.ring(25.4, .8, GOLD)
    inner.ring(21.8, .8, GOLD)
    strokes = ((-1, -1, -1, 1), (1, -1, 1, 1), (-1, 1, 1, 1), (-1, -1, 1, 1), (0, -1, 0, 1), (-1, 0, 1, 0), (-1, 1, 1, -1), (-1, -1, 1, -1))
    for i in range(24):                                                      # a sign is three strokes
        a = (i + .5) * pi / 12
        c, s = cos(a - pi / 2), sin(a - pi / 2)
        for k in (i * 5 % 8, (i * 3 + 2) % 8, (i * 7 + 5) % 8):
            x0, y0, x1, y1 = strokes[k]
            put = lambda x, y: (c * x * .7 - s * (y * 1.05 + 23.6), s * x * .7 + c * (y * 1.05 + 23.6))
            inner.line(put(x0, y0), put(x1, y1), .42, PINK if i % 4 == 0 else GOLD)
    for i in range(12):                                                      # three squares; not two triangles, that sign is taken
        a = i * pi / 6
        inner.line(polar(21.6, a), polar(21.6, a + pi / 2), .6, PINK)
        if i % 2:
            inner.star(*polar(21.8, a), 2.2, GOLD, a)

    for lean, way in ((24, 20), (-30, 80), (38, 140)):
        x, z = lean * pi / 180, way * pi / 180
        tip = np.array([[1, 0, 0], [0, cos(x), -sin(x)], [0, sin(x), cos(x)]])
        spin = np.array([[cos(z), -sin(z), 0], [sin(z), cos(z), 0], [0, 0, 1]])
        orbits.ring(34.5, 1.1, PINK, 72, spin @ tip)
        for a in (.6, 3.9):
            bead = spin @ tip @ np.array([cos(a) * 34.5, sin(a) * 34.5, 0])
            for up, side in (((0, 0, 1), (1, 0, 0)), ((0, 0, 1), (0, 1, 0)), ((0, 1, 0), (0, 0, 1))):
                orbits.line(bead - np.array(side) * 1.1, bead + np.array(side) * 1.1, .9, PINK, up)
    return {'outer': outer, 'inner': inner, 'orbits': orbits}


def obj(layers, picture, file='star_circle', plane=PLANE, still=('outer',)):
    """OBJ and MTL text. Every face is there twice, once for each side. still:
    layers of an upright circle that never turn, which can be fully bright. For
    one that lies on the ground: none, there all of them are, turning or not."""
    lines, n = ['# Written by scripts/art/star_circle.py. Do not edit.', f'mtllib {file}.mtl', 'vn 0 1 0', 'vn 0 0 1'], 0
    for name, layer in layers.items():
        lines += [f'o {name}', 'usemtl glow']
        for p, uv in layer.faces:
            for (x, y, z), (u, v) in zip(p, uv):
                lines += [f'v {x:.4f} {y:.4f} {z + plane:.4f}', f'vt {u:.4f} {v:.4f}']
            ids = [f'{n + k}/{n + k}/{1 if name in still else 2}' for k in (1, 2, 3, 4)]
            lines += ['f ' + ' '.join(ids), 'f ' + ' '.join(ids[::-1])]
            n += 4
    return '\n'.join(lines) + '\n', f'newmtl glow\nKa 1 1 1\nKd 1 1 1\nmap_Kd {picture}\n'


def look(layers, path, size=900):
    """The circle from the front, without the game."""
    from PIL import Image, ImageDraw
    image, colours = Image.new('RGB', (size, size), (16, 16, 30)), gradient()
    reach = max(np.abs(p[:, :2]).max() for layer in layers.values() for p, _ in layer.faces)
    pen, k = ImageDraw.Draw(image, 'RGBA'), size * .48 / reach
    for layer in layers.values():
        for p, uv in layer.faces:
            for i in range(8):                                               # eight strips across the gradient
                a, b, v = i / 8, (i + 1) / 8, uv[0][1] + (uv[3][1] - uv[0][1]) * (i + .5) / 8
                q = [p[0] + (p[3] - p[0]) * a, p[1] + (p[2] - p[1]) * a, p[1] + (p[2] - p[1]) * b, p[0] + (p[3] - p[0]) * b]
                pen.polygon([(size / 2 + x * k, size / 2 - y * k) for x, y, _ in q], fill=tuple(int(c) for c in colours[min(N - 1, int(v * N)), int(uv[0][0] * 2 * N)]))
    image.save(path)
