"""The Vanguard's tachi 斷潮, Claude's model of design A (.claude/art-briefs/astral_tachi/BRIEF.md, 第三輪).

    python3 scripts/art/build_undertow.py <out folder>

Writes blade.obj, star.obj and sheath.obj on one tachi.png, tachi_glow.png (only
what gives light) and view.png. Point to -z, back +y, edge -y; the guard ends at
z = 0. Another model of the same design is made apart from this one, to compare.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from build_star_printer import bar, polished  # noqa: E402
from obj_model import Mesh, painted, render, write_obj  # noqa: E402

COLOURS = {'pale': (214, 221, 236), 'flat': (168, 180, 206), 'edge': (255, 255, 255), 'steel': (104, 112, 134), 'ink': (40, 38, 52), 'hole': (18, 20, 32), 'wrap': (150, 40, 60),
           'navy': (38, 66, 142), 'brass': (240, 178, 92), 'light': (92, 225, 230), 'star': (196, 252, 255)}
LIT = ('light', 'star')
SCALE = .53 / 16                                            # blocks per unit, as the game shows it
LIFT = .7                                                   # upright sides lean towards the sky, or the light leaves them grey
TIP, LEAN = -42.5, 1.25                                     # the point is one straight slanted cut, longest at the back


def rod(m, outline, z0, z1, mats, thin=1.):
    """A convex outline (x, y) pulled from z0 back to z1 (numbers, or functions of y). thin: how wide the far end still is."""
    at = lambda z, y: z(y) if callable(z) else z
    near, far = [np.array([(x * k, y, at(z, y)) for x, y in outline]) for z, k in ((z0, 1), (z1, thin))]
    middle = (near.mean(0) + far.mean(0)) / 2
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        face(m, [near[i], near[j], far[j], far[i]], mats[i] if isinstance(mats, (list, tuple)) else mats, middle)
    for ring in (near, far):
        cap(m, ring, mats[0] if isinstance(mats, (list, tuple)) else mats, middle)


def face(m, points, mat, middle):
    p = np.array(points, float)
    n = np.cross(p[2] - p[0], p[3] - p[1])
    if np.linalg.norm(n) < 1e-7:
        return
    n /= np.linalg.norm(n)
    m.quad(p, n if n @ (p.mean(0) - middle) > 0 else -n, mat)


def cap(m, ring, mat, middle):
    for i in range(1, len(ring) - 1, 2):
        face(m, [ring[0], ring[i], ring[i + 1], ring[min(i + 2, len(ring) - 1)]], mat, middle)


def slab(m, side, half, mat, bevel=.28):
    """A convex side view (z, y) as a block across x, its rims cut off."""
    s = np.array(side, float)
    c = s.mean(0)
    inner = c + (s - c) * (1 - bevel / np.abs(s - c).max(0).clip(.6))
    rings = [np.array([(x, y, z) for z, y in k]) for x, k in ((-half, inner), (-half + bevel, s), (half - bevel, s), (half, inner))]
    middle = np.array([0, c[1], c[0]])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(s)):
            j = (i + 1) % len(s)
            face(m, [a[i], a[j], b[j], b[i]], mat, middle)
    for r in (rings[0], rings[-1]):
        cap(m, r, mat, middle)


def blade():
    m = Mesh()
    end = lambda y: TIP - (y + 1) * LEAN
    before = lambda y: end(y) + 1.5
    back = [(-.3, .24), (-.3, .62), (-.15, 1.), (.15, 1.), (.3, .62), (.3, .24)]
    front = [(-.3, -.06), (.3, -.06), (.3, -.3), (0, -1.), (-.3, -.3)]                # the bevel is a third of the blade
    for outline, mats in ((back, ['flat', 'pale', 'pale', 'pale', 'flat', 'flat']), (front, ['flat', 'flat', 'edge', 'edge', 'flat'])):
        rod(m, outline, -1.2, before, mats)
        rod(m, outline, before, end, 'edge', .12)
    m.box((-.17, -.06, -1.2), (.17, .24, -40.2), 'light')                            # the channel, sunk between the two
    rod(m, [(-.27, -.1), (-.27, .28), (.27, .28), (.27, -.1)], -40.2, before, 'flat')
    rod(m, [(-.27, -.1), (-.27, .28), (.27, .28), (.27, -.1)], before, end, 'edge', .12)
    slab(m, [(.1, 1.15), (-1.5, 1.12), (-2.9, .5), (-1.5, -1.12), (.1, -1.15)], .52, 'steel', .14)       # where it grips the blade
    slab(m, [(.95, 1.7), (.1, 1.95), (-.75, 1.35), (-.75, -1.35), (.1, -1.95), (.95, -1.7)], .92, 'steel')
    for s in (-1, 1):
        m.box((-.34, s * 1.26, .8), (.34, s * 1.62, 5.), 'pale')                       # two rails, the star floats between
        m.box((-.1, s * 1.22, 1.3), (.1, s * 1.28, 4.5), 'light')
    slab(m, [(5.9, 1.3), (5.5, 1.62), (4.8, 1.7), (4.8, -1.7), (5.5, -1.62), (5.9, -1.3)], .8, 'pale')
    o = [(-.62, -.5), (-.62, .5), (-.32, .88), (.32, .88), (.62, .5), (.62, -.5), (.32, -.88), (-.32, -.88)]
    rod(m, o, 15.4, 5.8, 'ink')
    step = 9.4 / 5
    for i in range(5):                                                                # the wrapping: crossed bands, dark diamonds between
        a, b = 5.95 + i * step, 5.95 + (i + 1) * step
        for s in (-1, 1):
            for p, q in ((a, b), (b, a)):
                bar(m, (s * .62, -.72, p), (s * .62, .72, q), .62, .2, 'wrap', (0, 0, 1))
            m.box((-.5, s * .84, a - .25), (.5, s * 1.02, a + .45), 'wrap')
    slab(m, [(16.9, .75), (16.5, 1.2), (15.3, 1.2), (15.3, -1.2), (16.5, -1.2), (16.9, -.75)], .86, 'pale', .22)
    return m


def star(z=2.85):
    m, r = Mesh(), lambda i: (1. if i % 2 == 0 else .24)
    rim = [np.array([0, r(i) * np.sin(i * np.pi / 4), z + r(i) * np.cos(i * np.pi / 4)]) for i in range(8)]
    for x in (-.3, .3):
        top = np.array([x, 0, z])
        for i in range(8):
            face(m, [rim[i], rim[(i + 1) % 8], top, top], 'star', np.array([0, 0, z]))
    return m


def sheath():
    m = Mesh()
    o = [(-.72, -.85), (-.72, .85), (-.36, 1.42), (.36, 1.42), (.72, .85), (.72, -.85), (.36, -1.42), (-.36, -1.42)]
    rod(m, o, -8.6, -45.6, 'navy')
    slab(m, [(-45.2, 1.6), (-47.5, 1.55), (-46.4, -1.6), (-44.2, -1.6)], .92, 'pale', .2)
    slab(m, [(-1.3, 1.25), (-2., 1.8), (-4.1, 1.7), (-4.9, .9), (-4.4, -1.75), (-2., -1.75), (-1.3, -1.25)], 1.02, 'pale', .34)     # the mouth
    m.box((-.5, -1.02, -1.2), (.5, 1.02, -1.5), 'hole')
    m.box((-.46, -1.2, -3.6), (.46, 1.2, -9.), 'hole')                                 # open between the rails
    m.box((-.74, .98, -4.), (.74, 1.5, -9.), 'pale')
    m.box((-.74, -1.52, -4.), (.74, -1.02, -9.), 'steel')
    for s in (-1, 1):
        m.box((s * .44, .12, -4.3), (s * .6, .42, -8.8), 'steel')                       # the piston
        m.box((s * 1., -.42, -2.3), (s * 1.06, -.06, -3.9), 'light')                    # loaded
    slab(m, [(-7.6, -1.75), (-9.3, -1.75), (-10.9, 1.75), (-9.2, 1.75)], .98, 'pale', .24)
    return m


def slide():
    m = Mesh()
    m.box((-.92, .62, -5.5), (.92, 1.62, -7.6), 'brass')
    for k in range(4):
        m.box((-1., .72, -5.75 - k * .46), (1., 1.72, -5.97 - k * .46), 'brass')
    return m


def trigger():
    m = Mesh()
    path = [(-7.4, -1.6, .6), (-6.3, -1.72, .58), (-5.5, -2.05, .5), (-4.95, -2.6, .4), (-4.7, -3.3, .22)]
    for (z0, y0, w), (z1, y1, _) in zip(path, path[1:]):
        bar(m, (0, y0, z0), (0, y1, z1), w, .42, 'brass', (0, 1, 0))
    return m


def main(out):
    parts = {'blade': blade(), 'star': star(), 'sheath': sheath(), 'slide': slide(), 'trigger': trigger()}
    shine = lambda p, n: polished(p / SCALE * .075, n)                                 # one broad sweep every 12 units
    picture, shown = painted(parts, [('blade',), ('star',), ('sheath', 'slide', 'trigger')], COLOURS, LIT, density=150, scale=SCALE,
                             near=9, spill=((0, 0, 0), (0, 0, 0)), width=256, gloss=1, bake=.3, spark=0, shine=shine, dull=('hole', 'ink', 'wrap'))
    assert picture.shape[0] <= 256, picture.shape
    bright = lambda n: np.array([.6 * np.sign(n[0]), .8, 0]) if abs(n[0]) > .3 else n      # the cutting edge catches the light, though it looks down
    shown['blade'] = [(q, bright(n) if mat == 'edge' else n, mat, uv, k) for q, n, mat, uv, k in shown['blade']]
    out.mkdir(parents=True, exist_ok=True)
    for name, of in (('blade', ('blade',)), ('star', ('star',)), ('sheath', ('sheath', 'slide', 'trigger'))):
        write_obj(out, name, picture, {k: [(f[0] / SCALE, *f[1:]) for f in shown[k]] for k in of}, still=of, by='build_undertow.py', lift=LIFT)
        (out / f'{name}.mtl').write_text((out / f'{name}.mtl').read_text().replace(f'{name}.png', 'tachi.png'))
        (out / f'{name}.png').unlink()
    Image.fromarray(picture).save(out / 'tachi.png', optimize=True)
    glow, h, w = Image.new('L', picture.shape[1::-1]), *picture.shape[:2]
    for f in [f for p in shown.values() for f in p if f[4] == 'glow']:
        ImageDraw.Draw(glow).polygon([(u * w, v * h) for u, v in f[3]], fill=255, outline=255)
    Image.fromarray(np.dstack([picture[..., :3], np.array(glow)])).save(out / 'tachi_glow.png', optimize=True)
    print(picture.shape, {k: len(v) for k, v in shown.items()}, 'triangles', sum(2 if np.abs(f[0][2] - f[0][3]).max() > 1e-9 else 1 for p in shown.values() for f in p))
    drawn = [f for k in ('blade', 'star') for f in shown[k]]
    cover = [f for k in ('sheath', 'slide', 'trigger') for f in shown[k]]
    sheet = Image.new('RGB', (1800, 1240))
    at = lambda z, y=0: np.array([0, y, z]) * SCALE
    for (x, y, w, h), faces, yaw, pitch, zoom, middle, night in (
            ((0, 0, 1800, 150), drawn, 90, 0, 26, at(-14), False), ((0, 150, 1800, 150), cover + drawn, 90, 0, 26, at(-14), False),
            ((0, 300, 900, 300), drawn, 90, 0, 62, at(4), False), ((900, 300, 900, 300), cover + drawn, 90, 0, 62, at(-4), False),
            ((0, 600, 900, 320), drawn, 125, 22, 62, at(3), False), ((900, 600, 900, 320), cover + drawn, 125, 22, 62, at(-4), False),
            ((0, 920, 900, 320), drawn, 60, 15, 62, at(-38), False), ((900, 920, 900, 320), cover + drawn, 125, 22, 62, at(-4), True)):
        sheet.paste(render(picture, faces, yaw, pitch, zoom / SCALE, (w, h), middle, night, LIT, LIFT), (x, y))
    sheet.save(out / 'view.png')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
