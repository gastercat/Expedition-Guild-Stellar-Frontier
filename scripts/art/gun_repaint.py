"""Repainting another pack's gun texture: shared by build_thunder_guns.py and
build_stolen_arms_guns.py. Came from the first 日冕軍令 · 貫日, which was a repaint too
until it got a model of its own (build_corona_gun.py, 2026-12-27).

Patterns are solid textures: every texel is mapped back to the point it covers,
so neighbouring islands match even when they lie far apart on the sheet.
"""
import math

import numpy as np
from PIL import Image

import tacz_geo as geo


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(stops):
    cols = [hexc(s) for s in stops]
    def f(t):
        t = min(max(t, 0.0), 1.0) * (len(cols) - 1)
        i = min(int(t), len(cols) - 2)
        return cols[i] + (cols[i + 1] - cols[i]) * (t - i)
    return f


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy


def fbm(x, y, seed=0):
    return 0.6 * vnoise(x, y, seed) + 0.3 * vnoise(x * 2.1, y * 2.1, seed + 7) + 0.1 * vnoise(x * 4.3, y * 4.3, seed + 13)


def surface_uv(normal, p):
    """2D coordinates on the surface: side faces use (z, y), top/bottom (z, x),
    front/back (x, y). Offsets keep the three families from repeating each other."""
    x, y, z = p
    if abs(normal[0]) > 0.6:
        return z, y
    if abs(normal[1]) > 0.6:
        return z, x * 1.3 + 40.0
    return x * 1.3 + 80.0, y


def side_view(g, bones, tex, scale, mirror=False):
    def col(n, f, x, y):
        c = tex[min(max(int(y), 0), tex.shape[0] - 1), min(max(int(x), 0), tex.shape[1] - 1)]
        return None if c[3] < 10 else c
    return Image.fromarray(geo.render(g, bones, col, scale=scale, mirror=mirror))


def slot_icon(g, bones, tex):
    """128x128 inventory icon, angled like Daffa's own: stock upper left, muzzle lower right."""
    im = side_view(g, bones, tex, 12, mirror=True).rotate(-28, resample=Image.NEAREST, expand=True)
    im = im.crop(im.getbbox())
    k = 120 / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BOX)
    icon = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    icon.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2))
    return icon
