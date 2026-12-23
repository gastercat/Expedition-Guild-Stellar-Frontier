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
SWATCH = 12             # units a swatch is wide and high
SHEET = 512
DOWN = 4                # the feet are at -4: a model may not go above 32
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


class Figure:
    def __init__(self, name, materials):
        self.name, self.parts = name, {}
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
        lift = lambda p: [round(p[0], 3), round(p[1] - DOWN, 3), round(p[2], 3)]
        e = {'from': lift(low), 'to': lift(high), 'faces': faces}
        for v in e['from'] + e['to']:
            assert -16 <= v <= 32, (part, low, high)
        if turn:
            origin = turn[2] if len(turn) > 2 else [(l + h) / 2 for l, h in zip(low, high)]
            e['rotation'] = {'axis': turn[0], 'angle': turn[1], 'origin': lift(origin)}
        boxes.append(e)

    def model(self, part, texture=None):
        t = f'egsf:item/npc/{texture or self.name}'
        return {'credit': 'Expedition Guild', 'texture_size': [SHEET, SHEET], 'textures': {'0': t, 'particle': t}, 'elements': self.parts[part]}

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
        still = sum([posed(p) for p in self.parts if not p.startswith('arm')], [])
        x, y, z = shoulder
        busy = still + posed('arm_right', rot('y', right[1]) @ rot('x', right[0]), (x, y - DOWN, z)) + posed('arm_left', rot('y', -left[1]) @ rot('x', left[0]), (16 - x, y - DOWN, z))
        plain = still + posed('arm_right') + posed('arm_left')
        look = lambda elements, *a: render({'textures': self.model('head')['textures'], 'elements': elements}, *a, (225, 225, 228))
        whole, bust = np.array([8, 12.3, 8]), np.array([8, 21, 8])
        views = [look(plain, np.eye(3), 26, (420, 900), whole), look(plain, rot('y', 180), 26, (420, 900), whole),
                 look(plain, rot('y', 90), 26, (330, 900), whole), look(busy, rot('x', 6) @ rot('y', -28), 44, (760, 900), bust)]
        sheet = Image.new('RGB', (sum(v.width for v in views), 900))
        x = 0
        for v in views:
            sheet.paste(v, (x, 0))
            x += v.width
        sheet.save(path)
