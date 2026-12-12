"""Shared tools for the guild's 3D weapon models, at the standard of 凜冬.

Project Maintainer, 2026-12-13: every staff and custom weapon from now on uses
the standard and resolution of 霜淵聖諭 · 凜冬. The steps around this file are
in .claude/skills/weapon-model/SKILL.md; build_frost_staff.py is the example.

The standard, kept by the code here:
- D = 4 texels per model unit, so a 16-unit weapon part is 64 texels.
- Boxes sit on a half-unit grid (CELL = 2 texels), in layers of different
  thickness, so edges step like a bevel.
- A 128x128 sheet (#0), and a 32x32 sheet of 4 frames (#1) for what glows.
  Both can be larger in a power of two when a weapon needs it.
- Every coordinate between -16 and 32, and at most MAX_ELEMENTS boxes.

Not a script. Import it from a build script next to it, and run that one
without -I, which would hide this folder from Python:
  python3 scripts/art/build_<id>.py <concept sheet>
"""
import json
import numpy as np
from PIL import Image

MODELS = 'kubejs/assets/egsf/models/item'
TEXTURES = 'kubejs/assets/egsf/textures/item'
D = 4                # texels per model unit
CELL = 2             # texels per box grid cell (half a unit)
MAX_ELEMENTS = 200   # 凜冬 has 115; the most detailed bow frame has 178
OPPOSITE = {'east': (1, 0), 'west': (-1, 0), 'up': (0, -1), 'down': (0, 1)}
AROUND = ['south', 'east', 'north', 'west']   # left to right, seen from outside


# ---- reading the concept sheet -------------------------------------------
def components(mask):
    """4-connected components as arrays of (y, x)."""
    seen = ~mask
    for sy, sx in zip(*np.nonzero(mask)):
        if seen[sy, sx]:
            continue
        seen[sy, sx] = True
        stack, found = [(sy, sx)], []
        while stack:
            y, x = stack.pop()
            found.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        yield np.array(found)


def largest(mask):
    """Only the biggest connected shape: no loose sparkles."""
    out = np.zeros_like(mask)
    part = max(components(mask), key=len)
    out[part[:, 0], part[:, 1]] = True
    return out


def cut(rgb, solid, region, hole=2500):
    """Colour and filled mask of region (x0, y0, x1, y1) of the sheet. solid
    is the weapon's own mask for the whole sheet; holes smaller than hole
    pixels (highlights as white as the paper) count as solid."""
    x0, y0, x1, y1 = region
    mask = solid[y0:y1, x0:x1].copy()
    for part in components(~mask):
        edge = (part == 0).any() or (part[:, 0] == y1 - y0 - 1).any() or (part[:, 1] == x1 - x0 - 1).any()
        if not edge and len(part) < hole:
            mask[part[:, 0], part[:, 1]] = True
    return rgb[y0:y1, x0:x1], mask


def sample(colour, mask, w, h, contrast=1.12, gamma=0.82):
    """Average the solid pixels into w x h texels; returns colour, coverage."""
    m = Image.fromarray((mask * 255).astype('uint8')).resize((w, h), Image.BOX)
    cover = np.array(m) / 255
    out = np.zeros((h, w, 3))
    for c in range(3):
        chan = Image.fromarray((colour[..., c] * mask).astype('float32'))
        out[..., c] = np.array(chan.resize((w, h), Image.BOX)) / np.maximum(cover, 0.01)
    # a little more contrast: averaging flattens the facets
    mean = out[cover > 0.5].mean(0)
    out = np.clip(mean + (out - mean) * contrast, 0, 255)
    # the game shades item faces, so lift the dark half a little
    return 255 * (out / 255) ** gamma, cover


def bleed(colour, cover):
    """Give uncovered texels the colour of their nearest covered one."""
    ys, xs = np.nonzero(cover > 0.35)
    out = colour.copy()
    for y, x in zip(*np.nonzero(cover <= 0.35)):
        k = np.argmin((ys - y) ** 2 + (xs - x) ** 2)
        out[y, x] = colour[ys[k], xs[k]]
    return out


# ---- cell masks ----------------------------------------------------------
def cells(cover, share=0.5):
    """Texel coverage to a mask of CELL-sized grid cells."""
    h, w = cover.shape[0] // CELL, cover.shape[1] // CELL
    return cover[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean((1, 3)) >= share


def shrink(mask):
    """The mask without its outermost cells, for a thicker inner layer."""
    p = np.pad(mask, 1)
    return mask & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


def rectangles(mask):
    """Greedy split of a cell mask into rectangles (x0, y0, x1, y1)."""
    left = mask.copy()
    for y in range(mask.shape[0]):
        for x in range(mask.shape[1]):
            if not left[y, x]:
                continue
            x1 = x
            while x1 < mask.shape[1] and left[y, x1]:
                x1 += 1
            y1 = y + 1
            while y1 < mask.shape[0] and left[y1, x:x1].all():
                y1 += 1
            left[y:y1, x:x1] = False
            yield x, y, x1, y1


# ---- the model -----------------------------------------------------------
class WeaponModel:
    """One weapon: its boxes, the still sheet (#0) and the glowing one (#1)."""

    def __init__(self, name, sheet=128, core=32):
        self.name = name
        self.sheets = {'#0': np.zeros((sheet, sheet, 4), 'uint8'),
                       '#1': np.zeros((core, core, 4), 'uint8')}
        self.elements = []

    def put(self, tex, art, x, y):
        """Paste art (h x w x 3 or 4) on a sheet, never over other art."""
        target = self.sheets[tex]
        h, w = art.shape[:2]
        assert x + w <= target.shape[1] and y + h <= target.shape[0], f'{tex} full: {(x, y, w, h)}'
        assert not target[y:y + h, x:x + w, 3].any(), f'{tex} overlaps other art at {(x, y, w, h)}'
        target[y:y + h, x:x + w, :3] = np.rint(art[..., :3])
        target[y:y + h, x:x + w, 3] = art[..., 3] if art.shape[2] == 4 else 255

    def face(self, tex, x0, y0, x1, y1):
        k = 16 / self.sheets[tex].shape[0]
        return {'uv': [round(v * k, 4) for v in (x0, y0, x1, y1)], 'texture': tex}

    def add(self, name, f, t, faces, glow=False):
        f, t = [round(float(v), 3) for v in f], [round(float(v), 3) for v in t]
        # Minecraft refuses the whole model if any value is outside -16..32
        # (missing-model cube in game, 2026-12-10).
        assert all(-16 <= v <= 32 for v in f + t), (name, f, t)
        e = {'name': name, 'from': f, 'to': t}
        if glow:
            # full bright: ForgeFaceData, read in BlockElement$Deserializer (Forge 47.4.10)
            e['forge_data'] = {'block_light': 15, 'sky_light': 15}
        e['faces'] = faces
        self.elements.append(e)

    def relief(self, name, mask, half, at, left, top, tex='#0', glow=False, cell=CELL, z=8):
        """Boxes for a cell mask, half units thick each way around z. at: the
        art's place on its sheet; left, top: the art's corner in the model.
        Side faces stretch the colour of the pixel they touch."""
        h, w = mask.shape
        for i, (x0, y0, x1, y1) in enumerate(rectangles(mask)):
            u0, v0, u1, v1 = at[0] + x0 * cell, at[1] + y0 * cell, at[0] + x1 * cell, at[1] + y1 * cell
            faces = {'south': self.face(tex, u0, v0, u1, v1), 'north': self.face(tex, u1, v0, u0, v1)}
            strip = {'east': (u1 - 1, v0, u1, v1), 'west': (u0, v0, u0 + 1, v1),
                     'up': (u0, v0, u1, v0 + 1), 'down': (u0, v1 - 1, u1, v1)}
            for side, (dx, dy) in OPPOSITE.items():
                if dx:
                    x = x1 if dx > 0 else x0 - 1
                    open_ = x < 0 or x >= w or not mask[y0:y1, x].all()
                else:
                    y = y1 if dy > 0 else y0 - 1
                    open_ = y < 0 or y >= h or not mask[y, x0:x1].all()
                if open_:
                    faces[side] = self.face(tex, *strip[side])
            s = cell / D
            self.add(f'{name}_{i}', [left + x0 * s, top - y1 * s, z - half],
                     [left + x1 * s, top - y0 * s, z + half], faces, glow)

    def gem(self, name, w, h, at, left, top, flat=0.6, tex='#1', glow=True, swell=1):
        """An octahedron of stacked boxes around w x h texels of art. swell
        above 1 cuts its side corners off, for a rounder gem."""
        for i in range(h // 2):
            mid = (i * 2 + 1) / h
            half = max(1, round(w / 2 * min(1, swell * (1 - abs(2 * mid - 1)))))
            a, b, v0, v1 = w // 2 - half, w // 2 + half, i * 2, i * 2 + 2
            u0, u1, t0, t1 = at[0] + a, at[0] + b, at[1] + v0, at[1] + v1
            depth = half / D * flat
            faces = {'south': self.face(tex, u0, t0, u1, t1), 'north': self.face(tex, u1, t0, u0, t1),
                     'east': self.face(tex, u1 - 1, t0, u1, t1), 'west': self.face(tex, u0, t0, u0 + 1, t1),
                     'up': self.face(tex, u0, t0, u1, t0 + 1), 'down': self.face(tex, u0, t1 - 1, u1, t1)}
            self.add(f'{name}_{i}', [left + a / D, top - v1 / D, 8 - depth],
                     [left + b / D, top - v0 / D, 8 + depth], faces, glow)

    def column(self, name, x, low, high, grow=0.0):
        """A 1x1 shaft from y low to high; its four sides are side by side on
        #0 from texel x, D wide each, in the order of AROUND."""
        length = (high - low) * D
        faces = {s: self.face('#0', x + i * D, 0, x + (i + 1) * D, length) for i, s in enumerate(AROUND)}
        self.add(name, [7.5 - grow, low, 7.5 - grow], [8.5 + grow, high, 8.5 + grow], faces)

    def write(self, display, credit, breath=(0, 10, 22, 10), frametime=6, model=None, limit=MAX_ELEMENTS):
        """Writes the model and its textures. breath: how much brighter each
        frame of #1 is. Without anything on #1 there is no animated texture.
        model: the file's name, <name>_model unless the game looks for another."""
        assert len(self.elements) <= limit, f'{len(self.elements)} boxes, the limit is {limit}'
        textures = {'0': f'egsf:item/{self.name}'}
        Image.fromarray(self.sheets['#0']).save(f'{TEXTURES}/{self.name}.png')
        core = self.sheets['#1']
        if core[..., 3].any():
            textures['1'] = f'egsf:item/{self.name}_core'
            frames = []
            for lift in breath:
                f = core.copy()
                f[..., :3] = np.clip(f[..., :3].astype(int) + (f[..., 3:] > 0) * lift, 0, 255)
                frames.append(f)
            Image.fromarray(np.vstack(frames)).save(f'{TEXTURES}/{self.name}_core.png')
            with open(f'{TEXTURES}/{self.name}_core.png.mcmeta', 'w') as out:
                json.dump({'animation': {'frametime': frametime, 'interpolate': True}}, out, indent=2)
        textures['particle'] = f'egsf:item/{self.name}'
        size = self.sheets['#0'].shape[0]
        data = {'credit': credit, 'texture_size': [size, size], 'textures': textures,
                'elements': self.elements, 'display': display}
        with open(f'{MODELS}/{model or self.name + "_model"}.json', 'w') as out:
            json.dump(data, out, separators=(',', ':'))
        print('elements', len(self.elements), 'faces', sum(len(e['faces']) for e in self.elements))
