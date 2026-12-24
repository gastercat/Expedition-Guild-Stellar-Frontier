"""Boxes and paint for the guild's people (NPC figures).

A figure is a set of parts, each an item model of its own, so the game can turn
the head and move the arms (kubejs/client_scripts/eg_guild_figures.js draws
them). One model unit is one player pixel, 4 texels, like the guild's weapons.

Plain faces share one swatch per material: patches of a slightly different
shade, as in the drawings. Only painted faces (a face, a stain) get a place of
their own on the sheet. No random numbers: the same script writes the same
files.
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

MODELS = Path('kubejs/assets/egsf/models/item/npc')
TEXTURES = Path('kubejs/assets/egsf/textures/item/npc')
D = 4                   # texels per unit
# A drawing after somebody else's character says so in every model: see kubejs/assets/egsf/credits.txt.
ZIP = 'Expedition Guild, after a character by ZipZipPipe, fan work, not for commercial use'
WHALE = 'Expedition Guild, after Mingyue by Shangshan Wuxing and her maid version by ZipZipPipe, CC BY-NC-SA 4.0'
SWATCH = 12             # units a swatch is wide and high
SHEET = 512
DOWN = 4                # the feet are at -4: a model may not go above 32
HIGH = {'top': 12}       # what stands on the head (a bun) goes higher: a part of its own, moved down further
SIDES = {'north': (0, 1), 'south': (0, 1), 'east': (2, 1), 'west': (2, 1), 'up': (0, 2), 'down': (0, 2)}


def rgb(text):
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(*key):
    """0 to 1, always the same for the same key."""
    h = 2166136261
    for k in key:
        for c in str(k):
            h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    h ^= h >> 13
    return (h * 1274126177 & 0xffffffff) / 0xffffffff


class Face:
    """8 by 8 units of face. Positions are in units from the top left."""
    def __init__(self, skin):
        self.art = np.zeros((8 * D, 8 * D, 4), 'uint8')
        self.art[..., 3] = 255
        self.art[..., :3] = rgb(skin)

    def one(self, x0, y0, x1, y1, colour):
        self.art[round(y0 * D):round(y1 * D), round(x0 * D):round(x1 * D), :3] = rgb(colour)

    def both(self, x0, y0, x1, y1, colour):
        self.one(x0, y0, x1, y1, colour)
        self.one(8 - x1, y0, 8 - x0, y1, colour)


class Figure:
    def __init__(self, name, materials, credit='Expedition Guild'):
        self.name, self.parts, self.credit = name, {}, credit
        self.sheet = np.zeros((SHEET, SHEET, 4), 'uint8')
        self.x = self.y = self.row = 0
        self.swatches = {}
        for key, (colour, spread) in materials.items():
            self.swatches[key] = self.place(self.patches(key, rgb(colour), spread))

    @staticmethod
    def patches(key, colour, spread):
        art = np.zeros((SWATCH * D, SWATCH * D, 4), 'uint8')
        art[..., 3] = 255
        for j in range(SWATCH):
            for i in range(SWATCH):
                lift = (noise(key, i, j // 2) - .5) * 2 * spread
                art[j * D:(j + 1) * D, i * D:(i + 1) * D, :3] = np.clip(colour + lift, 0, 255)
        return art

    def place(self, art):
        h, w = art.shape[:2]
        if self.x + w > SHEET:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h <= SHEET, 'the sheet is full'
        self.sheet[self.y:self.y + h, self.x:self.x + w] = art
        at = (self.x, self.y)
        self.x += w
        self.row = max(self.row, h)
        return at

    def box(self, part, material, low, high, turn=None, paint=None):
        """turn: (axis, degrees[, origin]). paint: {side: (w, h) texel art}."""
        boxes = self.parts.setdefault(part, [])
        faces = {}
        for side, (a, b) in SIDES.items():
            w, h = high[a] - low[a], high[b] - low[b]
            if paint and side in paint:
                art = paint[side]
                x, y = self.place(art)
                uv = [x, y, x + art.shape[1], y + art.shape[0]]
            else:
                sx, sy = self.swatches[material]
                w, h = min(w, SWATCH), min(h, SWATCH)
                ox = math.floor(noise(part, len(boxes), side) * (SWATCH - w)) if w < SWATCH - 1 else 0
                oy = math.floor(noise(side, len(boxes), part) * (SWATCH - h)) if h < SWATCH - 1 else 0
                uv = [sx + ox * D, sy + oy * D, sx + (ox + w) * D, sy + (oy + h) * D]
            faces[side] = {'uv': [round(v * 16 / SHEET, 4) for v in uv], 'texture': '#0'}
        lift = lambda p: [round(p[0], 3), round(p[1] - HIGH.get(part, DOWN), 3), round(p[2], 3)]
        e = {'from': lift(low), 'to': lift(high), 'faces': faces}
        for v in e['from'] + e['to']:
            assert -16 <= v <= 32, (part, low, high)
        if turn:
            origin = turn[2] if len(turn) > 2 else [(l + h) / 2 for l, h in zip(low, high)]
            e['rotation'] = {'axis': turn[0], 'angle': turn[1], 'origin': lift(origin)}
        boxes.append(e)

    # ---- what several figures share. The mirror is x -> 16 - x.
    def both(self, part, material, low, high, turn=None, paint=None):
        self.box(part, material, low, high, turn=turn, paint=paint)
        if turn:
            turn = (turn[0], turn[1] if turn[0] == 'x' else -turn[1]) + tuple([16 - o[0], o[1], o[2]] for o in turn[2:])
        self.box(part, material, [16 - high[0], low[1], low[2]], [16 - low[0], high[1], high[2]], turn=turn,
                 paint=paint and {side: art[:, ::-1] for side, art in paint.items()})

    def arms(self, material, low, high, paint=None):
        """Low and high are the right arm's, at the left of the front view."""
        self.box('arm_right', material, low, high, paint=paint)
        self.box('arm_left', material, [16 - high[0], low[1], low[2]], [16 - low[0], high[1], high[2]],
                 paint=paint and {side: art[:, ::-1] for side, art in paint.items()})

    def lock(self, part, x, z, wide, deep, top, bottom, ramp, sway=.35, out=0., back=0., mirror=False, step=2.3):
        """A wavy lock of hair hanging down: x and z are its left back edge at the
        top, out and back how far each step moves on. ramp: [(down to y, [shades])]."""
        n = max(1, round((top - bottom) / step))
        high = (top - bottom) / n
        for i in range(n):
            y = top - i * high
            shades = next((m for low, m in ramp if y - high / 2 >= low), ramp[-1][1])
            thin = .2 * wide if i == n - 1 and n > 1 else 0
            a, b = x + out * i + (sway if i % 2 else -sway), z - back * i + (.15 if i % 2 else 0)
            (self.both if mirror else self.box)(part, shades[(i + int(x * 2)) % len(shades)],
                                                [a + thin, y - high - (0 if i == n - 1 else .25), b], [a + wide - thin, y, b + deep])

    def skirt(self, steps):
        """Pleats: (from y, to y, half width, half depth, dark, light), from the top."""
        for y0, y1, w, d, a, b in steps:
            self.box('body', a, [8 - w, y0, 8 - d], [8 + w, y1, 8 + d])
            step = 2 * w / 5
            for i in range(0, 5, 2):
                x = 8 - w + i * step
                self.box('body', b, [x, y0, 8 - d - .3], [x + step, y1, 8 + d + .3])
            self.box('body', b, [8 - w - .3, y0, 6.9], [8 + w + .3, y1, 9.1])

    def coat(self, steps, edge=None, back=True):
        """An open coat below the belt: (from y, to y, half width, half depth, half
        gap in front, material), from the top. edge: hem and front edge."""
        for i, (y0, y1, w, d, gap, m) in enumerate(steps):
            if back:
                self.box('body', m, [8 - w, y0, 8 - d], [8 + w, y1, 9 - d])
            self.both('body', m, [8 - w, y0, 8 - d + .05], [9 - w, y1, 8 + d - .05])
            self.both('body', m, [8 - w + .05, y0, 7 + d], [8 - gap, y1, 8 + d])
            if edge:
                self.both('body', edge, [8 - gap - .55, y0, 7.1 + d], [8 - gap + .06, y1, 8.12 + d])
            if edge and i == len(steps) - 1:
                if back:
                    self.box('body', edge, [7.9 - w, y0 - .05, 7.9 - d], [8.1 + w, y0 + .55, 9.1 - d])
                self.both('body', edge, [7.88 - w, y0 - .06, 7.92 - d], [9.1 - w, y0 + .54, 7.95 + d])
                self.both('body', edge, [7.93 - w, y0 - .07, 6.9 + d], [8.04 - gap, y0 + .53, 8.08 + d])

    def cross(self, part, material, x, y, z, size=.6, thick=.2, thin=.22):
        """A small plus sign that faces the front, z its back."""
        self.box(part, material, [x - thin, y - size, z], [x + thin, y + size, z + thick])
        self.box(part, material, [x - size, y - thin, z], [x + size, y + thin, z + thick - .03])

    def badge(self, x, y, z, gold, stone=None, size=1.25):
        """The guild's star with eight points."""
        s = [x, y, z]
        for angle, long, thick in ((0, size, .45), (45, size * .68, .35)):
            for w, h in ((.24, long), (long, .24)):
                self.box('body', gold, [x - w, y - h, z], [x + w, y + h, z + thick - (.04 if w > h else 0)], turn=('z', angle, s) if angle else None)
        self.box('body', stone or gold, [x - .42, y - .42, z], [x + .42, y + .42, z + .62])

    def model(self, part, texture=None):
        t = f'egsf:item/npc/{texture or self.name}'
        return {'credit': self.credit, 'texture_size': [SHEET, SHEET], 'textures': {'0': t, 'particle': t}, 'elements': self.parts[part]}

    def write(self, extra=()):
        """extra: (part, model name, texture name) that differ in the sheet only."""
        MODELS.mkdir(parents=True, exist_ok=True)
        TEXTURES.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.sheet).save(TEXTURES / f'{self.name}.png')
        for part, name, texture in [(p, f'{self.name}_{p}', None) for p in self.parts] + list(extra):
            (MODELS / f'{name}.json').write_text(json.dumps(self.model(part, texture), separators=(',', ':')) + '\n')
        print(self.name, {p: len(b) for p, b in self.parts.items()}, 'sheet used to row', self.y + self.row)

    def other_faces(self, at, plain, faces):
        """The head again with another face: {'blink': art}. at: where plain, the usual one, was put."""
        self.write([('head', f'{self.name}_head_{key}', f'{self.name}_{key}') for key in faces])
        h, w = plain.shape[:2]
        for key, art in faces.items():
            sheet = self.sheet.copy()
            assert (sheet[at[1]:at[1] + h, at[0]:at[0] + w] == plain).all()
            sheet[at[1]:at[1] + h, at[0]:at[0] + w] = art
            Image.fromarray(sheet).save(TEXTURES / f'{self.name}_{key}.png')

    def preview(self, path, shoulder, right, left):
        """Front, back, side with hanging arms, and a bust with the arms as in
        game: right and left are (forward, inward) in degrees."""
        from preview_weapon import render, rot

        def posed(part, turn=np.eye(3), pivot=(8, 20, 8)):
            pivot = np.array(pivot, float)
            return [dict(e, pose=(turn.tolist(), (pivot - turn @ pivot).tolist())) for e in self.model(part)['elements']]
        still = sum([posed(p) for p in self.parts if not p.startswith('arm') and p not in HIGH], [])
        still += [dict(e, pose=(np.eye(3).tolist(), [0, HIGH[p] - DOWN, 0])) for p in self.parts if p in HIGH for e in self.model(p)['elements']]
        x, y, z = shoulder
        busy = still + posed('arm_right', rot('y', right[1]) @ rot('x', right[0]), (x, y - DOWN, z)) + posed('arm_left', rot('y', -left[1]) @ rot('x', left[0]), (16 - x, y - DOWN, z))
        plain = still + posed('arm_right') + posed('arm_left')
        look = lambda elements, *a: render({'textures': self.model('head')['textures'], 'elements': elements}, *a, (225, 225, 228))
        whole, bust = np.array([8, 13.6, 8]), np.array([8, 21, 8])
        views = [look(plain, np.eye(3), 24, (440, 900), whole), look(plain, rot('y', 180), 24, (440, 900), whole),
                 look(plain, rot('y', 90), 24, (520, 900), whole), look(busy, rot('x', 6) @ rot('y', -28), 38, (760, 900), bust)]
        sheet = Image.new('RGB', (sum(v.width for v in views), 900))
        x = 0
        for v in views:
            sheet.paste(v, (x, 0))
            x += v.width
        sheet.save(path)
