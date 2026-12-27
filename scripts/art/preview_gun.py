"""Look at a TaCZ gun model without the game: poses of its animation, seen by the
player and from outside.

    python3 scripts/art/preview_gun.py <out.png> <geo> <texture> <animation> [<clip>:<seconds> ...]

Draws the held gun, the aim over its sights, side, top and two slanted views,
then one first person view per clip. Arms are plain boxes. Boxes are
drawn in the game's order, half transparent ones too.
"""
import json
import math
import sys

import numpy as np
from PIL import Image

import tacz_geo as geo

MIRROR = np.diag([-1, 1, 1])     # geo.rotm is right in the game's space, whose x is the file's mirrored (BedrockModel, javap)
LAMPS = np.array([[.2, 1, -.7], [-.2, 1, .7]]) / np.linalg.norm([.2, 1, .7])        # as the game lights items


def value(k, side):
    v = (k.get(side) or k.get('post') or k.get('pre')) if isinstance(k, dict) else k
    return np.array(v if isinstance(v, list) else [v] * 3, float)


def at(keys, time, rest):
    if keys is None:
        return np.array(rest, float)
    if not isinstance(keys, dict) or not all(k[:1].isdigit() for k in keys):
        return value(keys, 'post')
    order = sorted(keys, key=float)
    low, high = [k for k in order if float(k) <= time], [k for k in order if float(k) > time]
    if not low or not high:
        return value(keys[(low or high)[-1 if low else 0]], 'post')
    a, b = low[-1], high[0]
    q = (time - float(a)) / (float(b) - float(a))
    return value(keys[a], 'post') * (1 - q) + value(keys[b], 'pre') * q


class Gun:
    def __init__(self, shape, skin, clips, hide=('mag_extended', 'sight_folded')):
        self.g = json.load(open(shape))['minecraft:geometry'][0]
        self.bones = {}
        for b in self.g['bones']:                       # what hangs on a hidden bone is hidden with it; parents come first
            if not b['name'].startswith(hide) and (not b.get('parent') or b['parent'] in self.bones):
                self.bones[b['name']] = b
        self.skin = np.array(Image.open(skin).convert('RGBA'))
        self.clips = json.load(open(clips))['animations'] if clips else {}

    def pose(self, layers, arms):
        """The quads in the order the game draws them: corners, uv, light, colour if it is an arm."""
        geo.SKIP, found, out = (), {}, []

        def matrix(name):
            if name not in found:
                b = self.bones[name]
                pivot, move, size = np.array(b.get('pivot', [0] * 3), float), np.zeros(3), np.ones(3)
                turn = np.zeros(3)
                for clip, time in layers:
                    t = self.clips[clip]['bones'].get(name, {})
                    turn, move, size = turn + at(t.get('rotation'), time, [0] * 3), move + at(t.get('position'), time, [0] * 3), size * at(t.get('scale'), time, [1] * 3)
                m = np.eye(4)
                m[:3, :3] = MIRROR @ geo.rotm(b.get('rotation', [0] * 3)) @ MIRROR @ geo.rotm(turn) @ np.diag(size)
                m[:3, 3] = pivot + move - m[:3, :3] @ pivot
                found[name] = matrix(b['parent']) @ m if b.get('parent') else m
            return found[name]

        children = {}
        for b in self.bones.values():
            children.setdefault(b.get('parent'), []).append(b['name'])
        order = []
        stack = children.get(None, [])[::-1]
        while stack:                                    # a bone's own boxes, then its children
            order.append(stack.pop())
            stack += children.get(order[-1], [])[::-1]
        rank = {n: i for i, n in enumerate(order)}
        for name, _, cube, side, o, u, v, (u0, v0, w, h) in geo.faces(self.g, self.bones, True):
            arm = name in ('lefthand_pos', 'righthand_pos')
            if arm and not arms:
                continue
            m = matrix(name)
            o, u, v = (np.array(k, float) for k in (o, u, v))
            p = np.array([o, o + u, o + u + v, o + v])
            normal = {'up': (0, 1, 0), 'down': (0, -1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (1, 0, 0), 'east': (-1, 0, 0)}[side]
            if cube.get('rotation'):
                pivot, r = np.array(cube['pivot'], float), MIRROR @ geo.rotm(cube['rotation']) @ MIRROR
                p, normal = (p - pivot) @ r.T + pivot, r @ normal
            p = (p @ m[:3, :3].T + m[:3, 3]) @ MIRROR        # x is mirrored on loading
            n = MIRROR @ m[:3, :3] @ normal
            n /= max(np.linalg.norm(n), 1e-9)
            light = 1 if '_illuminated' in name else min(1, .4 + .6 * np.maximum(0, LAMPS @ n).sum())
            out.append((rank[name], p, np.array([[u0, v0], [u0 + w, v0], [u0 + w, v0 + h], [u0, v0 + h]], float), light, (205., 150, 110, 255) if arm else None))
        return [q[1:] for q in sorted(out, key=lambda q: q[0])]

    def draw(self, quads, size, back, far=False):
        """corners as (x, y on the picture, one over the distance), see-through as entity_translucent: whatever is drawn first hides what comes behind it.
        far: seen without perspective, the third number is just nearness."""
        im, depth = np.full((size[1], size[0], 3), back, float), np.zeros((size[1], size[0]))
        sh, sw = self.skin.shape[:2]
        for p, uv, light, arm in quads:
            for t in range(1, len(p) - 1):
                (xa, ya, wa), (xb, yb, wb), (xc, yc, wc) = p[0], p[t], p[t + 1]
                x0, x1 = max(0, int(min(xa, xb, xc))), min(size[0] - 1, int(max(xa, xb, xc)) + 1)
                y0, y1 = max(0, int(min(ya, yb, yc))), min(size[1] - 1, int(max(ya, yb, yc)) + 1)
                d = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
                if x0 > x1 or y0 > y1 or abs(d) < 1e-9:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
                a = ((yb - yc) * (gx - xc) + (xc - xb) * (gy - yc)) / d
                b = ((yc - ya) * (gx - xc) + (xa - xc) * (gy - yc)) / d
                c = 1 - a - b
                near = a * wa + b * wb + c * wc
                seen = depth[y0:y1 + 1, x0:x1 + 1]
                on = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (near >= seen)
                if not on.any():
                    continue
                if arm:
                    c4 = np.tile(np.array(arm), (int(on.sum()), 1))
                else:
                    ka, kb, kc, all_ = (1, 1, 1, 1) if far else (wa, wb, wc, near[on][:, None])
                    spot = (a[on][:, None] * uv[0] * ka + b[on][:, None] * uv[t] * kb + c[on][:, None] * uv[t + 1] * kc) / all_
                    low, high = np.minimum.reduce([uv[0], uv[t], uv[t + 1]]), np.maximum.reduce([uv[0], uv[t], uv[t + 1]])
                    spot = np.clip(spot, low + 1e-3, high - 1e-3)
                    c4 = self.skin[spot[:, 1].astype(int).clip(0, sh - 1), spot[:, 0].astype(int).clip(0, sw - 1)].astype(float)
                show = c4[:, 3] >= 25.5
                ys, xs = np.nonzero(on)
                ys, xs, c4 = ys[show] + y0, xs[show] + x0, c4[show]
                k = c4[:, 3:] / 255
                im[ys, xs] = im[ys, xs] * (1 - k) + c4[:, :3] * light * k
                depth[ys, xs] = near[on][show]
        return Image.fromarray(im.clip(0, 255).astype('uint8'))

    def eye(self, layers=(), view='idle_view', size=(720, 405), fov=70, back=(120, 160, 200)):
        cam, f, out = np.array(self.bones[view]['pivot'], float) * [-1, 1, 1], size[1] / 2 / math.tan(math.radians(fov / 2)), []
        for p, uv, light, arm in self.pose(layers, True):
            q = p - cam
            keep, kuv = [], []
            for i in range(4):                          # cut off what is behind the eye
                a, b = q[i], q[(i + 1) % 4]
                if a[2] < -.8:
                    keep.append(a)
                    kuv.append(uv[i])
                if (a[2] < -.8) != (b[2] < -.8):
                    s = (-.8 - a[2]) / (b[2] - a[2])
                    keep.append(a + (b - a) * s)
                    kuv.append(uv[i] + (uv[(i + 1) % 4] - uv[i]) * s)
            if len(keep) > 2:
                k = np.array(keep)
                out.append((np.stack([size[0] / 2 - k[:, 0] / k[:, 2] * f, size[1] / 2 + k[:, 1] / k[:, 2] * f, -1 / k[:, 2]], 1), kuv, light, arm))
        im = np.array(self.draw(out, size, back))
        im[size[1] // 2, size[0] // 2 - 4:size[0] // 2 + 5] = im[size[1] // 2 - 4:size[1] // 2 + 5, size[0] // 2] = 255
        return Image.fromarray(im)

    def outside(self, yaw, pitch, size=(720, 405), layers=(), back=(58, 60, 66), zoom=1, middle=None):
        quads = self.pose(layers, False)
        a, b = math.radians(yaw), math.radians(pitch)
        turn = np.array([[math.cos(a), 0, math.sin(a)], [math.sin(a) * math.sin(b), math.cos(b), -math.cos(a) * math.sin(b)], [-math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]])
        every = np.vstack([p for p, *_ in quads if np.ptp(p, 0).max() > .2]) @ turn.T
        low, high = every.min(0), every.max(0)
        k = min((size[0] - 30) / (high[0] - low[0]), (size[1] - 30) / (high[1] - low[1]), 24) * zoom
        cx, cy = ((low + high) / 2)[:2] if middle is None else (turn @ (np.array(middle, float) * [-1, 1, 1]))[:2]
        out = []
        for p, uv, light, arm in quads:
            q = p @ turn.T
            out.append((np.stack([size[0] / 2 + (q[:, 0] - cx) * k, size[1] / 2 - (q[:, 1] - cy) * k, 100 + q[:, 2]], 1), uv, light, arm))
        return self.draw(out, size, back, True)


def main():
    out, shape, skin, clips, *poses = sys.argv[1:]
    gun = Gun(shape, skin, clips)
    idle = [('static_idle', 0)]
    ims = [gun.eye(idle), gun.eye(idle, 'iron_view', fov=45), gun.outside(90, 0), gun.outside(0, 89), gun.outside(125, 20), gun.outside(-40, 22)]
    ims += [gun.eye(idle + [(n, float(t))]) for n, t in (p.split(':') for p in poses)]
    w, h = ims[0].size
    page = Image.new('RGB', (w * 2, h * ((len(ims) + 1) // 2)))
    for i, im in enumerate(ims):
        page.paste(im, (i % 2 * w, i // 2 * h))
    page.save(out)


if __name__ == '__main__':
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    main()
