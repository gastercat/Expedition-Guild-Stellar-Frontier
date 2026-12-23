"""Renders item models to a PNG, to look at them without starting the game.

Usage, from the repo root (needs Pillow and numpy):
  python3 -I scripts/art/preview_weapon.py <out.png> <model.json> [<model.json> ...]

One row per model, all at the same scale, so an old and a new model can be
compared. Left to right: front, turned, side, the top close up, and the
inventory slot (64 pixels, enlarged; uses the model's own gui display).

It knows boxes, box and face rotation, the first frame of animated textures and
unshaded boxes ("shade": false, blocks only). Full bright faces (forge_data)
are still drawn darker on their sides: the game does that too, because
forge_data only sets the light level (seen in game, 2026-12-19). The light is only close to the game's, and it does
not show how a player holds the weapon.
"""
import json
import math
import sys
import numpy as np
from PIL import Image

ASSETS = 'kubejs/assets'
PAPER = (96, 96, 96)
SLOT = (139, 139, 139)


def rot(axis, degrees):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]],
                     'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def corners(box, side):
    """Top left, top right and bottom left of a face, seen from outside."""
    x0, y0, z0, x1, y1, z1 = box
    return {'south': [(x0, y1, z1), (x1, y1, z1), (x0, y0, z1)], 'north': [(x1, y1, z0), (x0, y1, z0), (x1, y0, z0)],
            'east': [(x1, y1, z1), (x1, y1, z0), (x1, y0, z1)], 'west': [(x0, y1, z0), (x0, y1, z1), (x0, y0, z0)],
            'up': [(x0, y1, z0), (x1, y1, z0), (x0, y1, z1)], 'down': [(x0, y0, z1), (x1, y0, z1), (x0, y0, z0)]}[side]


def texture(model, key):
    while key.startswith('#'):
        key = model['textures'][key[1:]]
    space, path = key.split(':') if ':' in key else ('minecraft', key)
    t = np.array(Image.open(f'{ASSETS}/{space}/textures/{path}.png').convert('RGBA'))
    return t[:t.shape[1]]       # the first frame


def render(model, turn, scale, size, centre, paper=PAPER, light=(.3, .7, .65)):
    w, h = size
    img = np.zeros((h, w, 3))
    img[:] = paper
    depth = np.full((h, w), -1e9)
    light = np.array(light) / np.linalg.norm(light)
    loaded = {}
    for e in model['elements']:
        own, origin = np.eye(3), np.zeros(3)
        if 'rotation' in e:
            own = rot(e['rotation']['axis'], e['rotation']['angle'])
            origin = np.array(e['rotation']['origin'], float)
        for side, f in e['faces'].items():
            q = [own @ (np.array(p, float) - origin) + origin for p in corners(e['from'] + e['to'], side)]
            if 'pose' in e:         # a part of a figure, moved (build_npc_rei.py)
                q = [np.array(e['pose'][0]) @ p + np.array(e['pose'][1]) for p in q]
            q = [turn @ (p - centre) for p in q]
            along, down = q[1] - q[0], q[2] - q[0]
            normal = np.cross(down, along)
            if np.linalg.norm(normal) < 1e-9:
                continue
            normal /= np.linalg.norm(normal)
            if normal[2] <= 1e-6:
                continue
            flat = [np.array([w / 2 + p[0] * scale, h / 2 - p[1] * scale]) for p in q]
            a, u, v = flat[0], flat[1] - flat[0], flat[2] - flat[0]
            c = np.array([a, a + u, a + v, a + u + v])
            x0, y0 = np.maximum(np.floor(c.min(0)).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(c.max(0)).astype(int), (w, h))
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1]
            s, t = np.tensordot(np.linalg.inv(np.array([u, v]).T), np.stack([xx + .5 - a[0], yy + .5 - a[1]]), 1)
            inside = (s >= -1e-6) & (s < 1) & (t >= -1e-6) & (t < 1)
            if f['texture'] not in loaded:
                loaded[f['texture']] = texture(model, f['texture'])
            art, uv = loaded[f['texture']], f['uv']
            su, sv = s, t
            for _ in range(f.get('rotation', 0) // 90):     # texture turned clockwise
                su, sv = sv, 1 - su
            th, tw = art.shape[:2]
            tx = np.clip((uv[0] + (uv[2] - uv[0]) * su) / 16 * tw, 0, tw - 1e-3).astype(int)
            ty = np.clip((uv[1] + (uv[3] - uv[1]) * sv) / 16 * th, 0, th - 1e-3).astype(int)
            colour = art[ty, tx]
            z = q[0][2] + s * along[2] + t * down[2]
            inside &= (colour[..., 3] > 25) & (z > depth[y0:y1, x0:x1])
            shade = 1 if e.get('shade') is False else min(.55 + .45 * max(0, normal @ light) / .8, 1.05)
            depth[y0:y1, x0:x1][inside] = z[inside]
            img[y0:y1, x0:x1][inside] = np.clip(colour[..., :3][inside] * shade, 0, 255)
    return Image.fromarray(img.astype('uint8'))


def row(model):
    low = np.min([e['from'] for e in model['elements']], 0)
    high = np.max([e['to'] for e in model['elements']], 0)
    mid = (low + high) / 2
    top = np.array([mid[0], high[1] - 7.5, mid[2]])
    wide = max(300, int((high[0] - low[0]) * 16) + 40)
    parts = [render(model, np.eye(3), 16, (wide, 720), mid),
             render(model, rot('x', 12) @ rot('y', -38), 16, (wide, 720), mid),
             render(model, rot('y', -90), 16, (180, 720), mid),
             render(model, rot('x', 10) @ rot('y', -25), 42, (620, 720), top)]
    gui = model.get('display', {}).get('gui', {})
    turn = np.eye(3)
    for axis, degrees in zip('xyz', gui.get('rotation', (0, 0, 0))):
        turn = turn @ rot(axis, degrees)
    scale = gui.get('scale', (1, 1, 1))[0]
    centre = 8 - np.linalg.inv(turn) @ (np.array(gui.get('translation', (0, 0, 0)), float) / scale)
    parts.append(render(model, turn, scale * 4, (64, 64), centre, SLOT, (.2, .5, .85)).resize((320, 320), Image.NEAREST))
    out = Image.new('RGB', (sum(p.width for p in parts), 720), PAPER)
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width
    return out


def main():
    rows = [row(json.load(open(path, encoding='utf-8'))) for path in sys.argv[2:]]
    out = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 8 for r in rows) - 8), (0, 0, 0))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + 8
    out.save(sys.argv[1])


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main()
