"""Guns put together from solid parts, the way the guns of other packs are made.

A drawing laid on a flat side stays a sticker: its shadows do not move when the
gun turns. Measured on five guns of TaCZ and its packs (2026-12-27): for every
unit of flat side they have 0.8 to 1.0 units of slanted faces, about ten depths,
and nearly one colour per face. So the drawing is only the plan here:
- a slab is an outline from the drawing with its own width, slants and material
- a tube is really round
- a face's colour comes from its material and from where it looks
- a part that stands out throws a soft shadow on what lies lower
"""
import numpy as np
from scipy import ndimage as nd

from gun_mesh import NAMES, RAMPS, fill, flat, turned

LEVEL = {'gold': .58, 'bronze': .55, 'silver': .56, 'copper': .55, 'wood': .6, 'navy': .47, 'steel': .56, 'glow': .5, 'iron': .5, 'dark': .35, 'amber': .5, 'cyan': .5, 'violet': .5, 'coal': .45, 'gem': .5, 'hide': .5, 'ice': .5, 'dusk': .4, 'dragon': .55}      # the tone of a face that looks sideways


def tone(name, t):
    """A material's colour from 0, away from the light, to 1."""
    ramp = RAMPS[NAMES.index(name)]
    v = np.clip(t, 0, 1) * (len(ramp) - 1)
    low = np.minimum(np.asarray(v).astype(int), len(ramp) - 2)
    part = (v - low)[..., None]
    return ramp[low] * (1 - part) + ramp[low + 1] * part


def smooth(points, steps=4, closed=False):
    """A curve through the points (Catmull and Rom); every column is one of its values."""
    p = np.array(points, float)
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in np.arange(steps) / steps:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [p[-1]])


def ribbon(points, steps=4):
    """The outline of a band along a curve: points of x, y and half its width."""
    p = smooth(points, steps)
    d = np.gradient(p[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    side = np.stack([-d[:, 1], d[:, 0]], 1) * np.maximum(p[:, 2:], .4)
    return np.vstack([p[:, :2] + side, (p[:, :2] - side)[::-1]])


def ring(x, y, r, n=20):
    a = np.arange(n) * 2 * np.pi / n
    return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)


MAGS = 'mag_standard', 'mag_extended_1', 'mag_extended_2', 'mag_extended_3'      # TaCZ shows one of them, far away too


def let_down(top, bottom, dx, dy):
    """Stretches a magazine: what lies above row top stays, row bottom moves by
    dx, dy and everything between them by its share. For points and for bands."""
    def move(*points):
        out = []
        for x, y, *more in points:
            t = min(1, max(0, (y - top) / (bottom - top)))
            out.append((x + dx * t, y + dy * t, *more))
        return out
    return move


class Finish:
    """The surface of one part: what gun_mesh.Gun asks while it is .solid."""

    def __init__(self, name, shade, grain, dye):
        self.dye = dye                                  # (tone, x, y) -> colours
        self.name, self.shade, self.grain, self.level = name, shade, nd.uniform_filter1d(grain, 46, axis=1) * 9 if name == 'wood' else grain, LEVEL[name]

    def at(self, of, x, y):
        h, w = of.shape
        return of[np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)]

    def side(self, x, y, on):
        """The flat side: a bright line where it turns up, a dark one where it turns down."""
        thick = nd.binary_opening(np.pad(on, ((4, 4), (0, 0))), np.ones((5, 1)))[4:-4]
        up, down = thick & ~np.roll(on, 1, 0), thick & ~np.roll(on, -1, 0)
        t = self.level + self.at(self.grain, x, y) + .2 * up - .14 * down
        return self.dye(t, x, y) * self.at(self.shade, x, y)[..., None]

    def slant(self, x, y, normal, r):
        """r: 0 at the rim, 1 at the flat side."""
        up = normal[1] / np.linalg.norm(normal)
        t = self.level + .36 * up + self.at(self.grain, x, y) + (.12 if up > .2 else .03) * (r < 1 / max(2, r.shape[0]))
        return self.dye(t, x, y) * self.at(self.shade, x, y)[..., None]

    def wall(self, normal, at):
        return self.dye(np.full((1, len(at)), self.level + .4 * normal[1]), at[None, :, 0], at[None, :, 1])


class Parts:
    """Collects the parts of a gun, then builds them all: shadows need to know
    every neighbour. Outlines in pixels of the drawing, widths in units."""

    def __init__(self, kit):
        self.kit, self.g, self.fine, self.list = kit, kit.g, kit.fine, []

    def slab(self, material, half, slant, *outline, bone=None, low=0, holes=(), small=False, steps=1, fade=None, fold=None):
        """slant: (pixels wide, units deep). Wider than the part: it becomes a
        roof. low: only from there out, on both sides. small: not seen from afar.
        fade: for dye(). fold: see gun_mesh.Gun."""
        outline = outline[0] if len(outline) == 1 else outline
        many = isinstance(outline, list)
        if self.fine or not small:
            self.list.append(dict(material=material, half=half, slant=slant, low=low, bone=bone or self.kit.body, fade=fade, fold=fold, steps=steps if self.fine else 1,
                                  shape=[np.array(p, float) for p in (outline if many else [outline])] + [np.array(h, float) for h in holes]))

    def dye(self, material, t, x, y, fade=None):
        """The colour of a tone at a place of the drawing; a gun may have its own."""
        return tone(material, t)

    def band(self, material, half, slant, *points, **more):
        """A slab along a curve, see ribbon()."""
        self.slab(material, half, slant, ribbon(points, 4 if self.fine else 2), **more)

    def pin(self, x, y, r, half, material='silver', bone=None):
        self.slab(material, half, (r * .45, .05), *[(x + r * np.cos(a), y + r * np.sin(a)) for a in np.arange(8) * np.pi / 4 + np.pi / 8], low=half - .2, small=True, bone=bone)

    def laurel(self, x, y, r, half, material='gold', first=80, last=-45):
        """The guild's wreath: leaves in pairs up both sides, open at the top."""
        for side in (1, -1):
            for n in range(6):
                a = np.radians(first + (last - first) * n / 5)             # from the bottom upwards
                c, up = np.array([np.cos(a), np.sin(a)]), np.array([np.sin(a), -np.cos(a)])
                for out in (1, -1):
                    way = up * .8 + c * out * .6
                    across = np.array([-way[1], way[0]])
                    root = c * r + up * (0 if out > 0 else r * .12)
                    leaf = [root, root + way * r * .2 + across * r * .115, root + way * r * .42, root + way * r * .2 - across * r * .115]
                    self.slab(material, half, (r * .09, .05), *[(x + side * p[0], y + p[1]) for p in leaf], low=half - .12, small=True)

    def star(self, tips, middle, half, up=.16):
        """The guild's star, cut like a jewel: every half point its own shade."""
        g, bone = self.g, self.kit.body
        for n, (a, b) in enumerate(zip(tips, tips[1:] + tips[:1])) if self.fine else ():
            for x in (1, -1):
                p = [g.there(middle, x * (half + up)), g.there(a, x * half), g.there(b, x * half)]
                v = np.cross(p[1] - p[0], p[2] - p[0])
                v = v / np.linalg.norm(v) * np.sign(v[0] * x)
                flat(g, bone, p, (x, 0, 0), lambda e, s, t, c=.74 + .5 * v[1] + (.12 if n % 2 else -.08): tone('gold', np.full(e.shape, c)), 26)

    def tube(self, material, y, *rings, bone=None, sides=10, alpha=255):
        """Round an axis along the gun. rings: (pixel x, radius in units)."""
        def paint(edge, along, angle, up):
            return tone(material, LEVEL[material] + .36 * np.cos(up) + .14 * (edge < .05) * (up < 1.7))
        turned(self.g, bone or self.kit.body, self.g.point(0, y)[0], [(self.g.point(x, y)[1], r) for x, r in rings], sides if self.fine else max(6, sides // 3), paint, alpha)

    def shadow(self, over, f):
        """What stands higher throws it down on the rest."""
        return nd.shift(nd.gaussian_filter(over, 4 * f), (3 * f, 0))

    def build(self):
        g = self.g
        h, w = g.d.gun.shape
        high = np.zeros((h, w))
        for p in self.list:
            on = fill(p['shape'], 0, 0, w, h, 1, 1) > .5
            high = np.where(on, np.maximum(high, p['half']), high)
        rng = np.random.default_rng(7)
        grain = nd.zoom(rng.normal(0, .016, (h // 4 + 1, w // 8 + 1)), (4, 8), order=0)[:h, :w]       # brushed along the gun
        f = g.unit / 40
        for p in self.list:
            over = np.clip((high - p['half'] - .01) / .09, 0, 1)
            shade = 1 - .5 * np.clip(1.5 * self.shadow(over, f), 0, 1)
            g.solid = Finish(p['material'], shade, grain, lambda t, x, y, p=p: self.dye(p['material'], t, x, y, p['fade']))
            g.fold = p['fold']
            wide, deep = p['slant']
            g.shape(p['bone'], p['shape'], p['half'], p['low'], wide * f, deep, steps=p['steps'])
        g.solid = g.fold = None
