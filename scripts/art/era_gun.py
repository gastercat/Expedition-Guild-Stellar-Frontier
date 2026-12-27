"""What the guild's issue guns share: from a drawing and a list of parts to the
files of a TaCZ gun. The five guns are in build_era_guns.py, the geometry in
gun_mesh.py.

A gun borrows the bones and animations of another one and none of its boxes.
Its own bones, all drawn after the rest of the gun in the order of LAST:
- fx_heart, fx_stone: a cut stone and the brighter one inside it
- fx_ring_*, fx_halo, fx_star_*, fx_pulse_*: light that moves by itself
- fx_charge, fx_flash: hidden inside the gun, thrown out by a shot
- glass: what lies over a lamp; fx_pane: over a stone
"""
import copy
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

from gun_mesh import Drawing, Gun, circle, disc, flat, gem, glow, outlines, spark

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'tacz/egsf_armory/assets/egsf'
ART = ROOT / '.claude/art-briefs/era_guns'
HANDS = ('lefthand_pos', 'righthand_pos')
LAST = ('glass', 'fx_pulse', 'sight', 'front_illuminated', 'rear_illuminated', 'night_illuminated', 'fx_tube', 'fx_heart', 'fx_stone', 'fx_ring', 'fx_halo', 'fx_pane', 'fx_charge',
        'fx_illuminated', 'fx_coil', 'fx_arc', 'fx_star', 'fx_flash')      # the order light is drawn in
X, Y, Z = np.eye(3)


def golden(d):
    """The gold of a drawing in quiet, whole pieces."""
    r, g, b = np.moveaxis(nd.gaussian_filter(d.art, (1.5, 1.5, 0)), -1, 0)
    m = nd.binary_closing((r - b > 24) & (r > 62) & (r >= g) & d.gun, iterations=4)
    return nd.gaussian_filter(nd.binary_opening(m, iterations=3).astype(float), 1.5) > .5


def mirrored(d, x0, x1, reach=1.):
    """Paint columns x0 to x1 over with what lies right of x1, the nearest first:
    a drawing that looks a little from the front shows the bore on the side."""
    for x in range(x0, x1):
        d.art[:, x] = d.art[:, min(int(x1 + (x1 - x) * reach), d.art.shape[1] - 1)]


def stretched(d, where, y0, y1, by, lean, foot):
    """A longer magazine: rows y0 to y1 of the polygon grow by that many pixels
    and what lies below moves along. lean: how far it runs to the side per row.
    foot: the polygon of what moves."""
    art, gun = d.art.copy(), d.gun.copy()
    body, end = d.inside(where), d.inside(foot)
    d.gun &= ~(body | end)
    height, width = gun.shape
    xs = np.arange(width)
    long = (y1 - y0 + by) / (y1 - y0)
    for y in range(y0, y1 + by):
        old = y0 + (y - y0) / long
        x = np.clip(np.round(xs - lean * (y - old)).astype(int), 0, width - 1)
        row = int(old)
        on = body[row, x] & gun[row, x]
        d.art[y, on], d.gun[y, on] = art[row, x][on], True
    dx = round(lean * by)
    ys, xs = np.nonzero(end & gun)
    d.art[ys + by, xs + dx], d.gun[ys + by, xs + dx] = art[ys, xs], True


def longer_barrel(d, pad, x0, x1, by, seam, bottom, stays):
    """A longer barrel: the picture gets pad columns on the left, columns x0 to x1
    above the row seam grow by that many pixels, and the muzzle moves ahead of
    them. What is below the seam stays, also what the polygon stays has left of x0,
    and the new barrel is closed down to bottom. Pixels right of x1 are then at x + pad, the muzzle's at x + pad - by."""
    h, w = d.gun.shape
    art, gun = np.zeros((h, w + pad, 3)) + d.art[5, 5], np.zeros((h, w + pad), bool)
    art[:, pad:], gun[:, pad:] = d.art, d.gun
    wide = x1 - x0 + by
    source = np.clip((x0 + (np.arange(wide) + .5) * (x1 - x0) / wide).astype(int), 0, w - 1)
    at = slice(x0 + pad - by, x1 + pad)
    art[:seam, at], gun[:seam, at] = d.art[:seam, source], d.gun[:seam, source]
    tip = slice(pad - by, x0 + pad - by)
    still = d.inside(stays) & d.gun
    art[:, tip], gun[:, tip] = d.art[:, :x0], (d.gun & ~still)[:, :x0]
    new = slice(x0 + pad - by, x0 + pad)                # where there was no gun before
    gun[seam:, new], art[seam:bottom, new] = False, art[seam - 1, new]
    gun[seam:bottom, new] = True
    ys, xs = np.nonzero(still)
    art[ys, xs + pad], gun[ys, xs + pad] = d.art[ys, xs], True
    d.art, d.gun = art, gun


def calm(d, blue=True):
    """Take the painted light off the edges: it would shine on every rim of the
    model. blue: also the cold light on a gun that has no blue of its own."""
    if blue:
        rim = nd.distance_transform_edt(d.gun) < 10
        cold = nd.binary_dilation(rim & ((d.art[..., 2] - d.art[..., 0] > 12) | (d.art.min(-1) > 112)), iterations=2) | ~d.gun
        near = nd.distance_transform_edt(cold, return_distances=False, return_indices=True)
        d.art = np.where((cold & d.gun)[..., None], d.art[near[0], near[1]], d.art)       # what lies beside it, instead
    deep = nd.distance_transform_edt(d.gun)
    top = np.where(deep < 7, 150, 235)[..., None]
    high = d.art.max(-1, keepdims=True)
    d.art = np.where(high > top, d.art * top / np.maximum(high, 1) * 1.04, d.art)


class Kit:
    """One gun while it is cut into parts. Sizes in pixels are meant for a drawing
    of 40 pixels per unit and grow with the unit."""

    def __init__(self, d, unit, at, body, fine, emblem=None, lit=None, texel=2, plain_gold=(), has=('steel', 'gold'), over=(), only=()):
        self.d, self.g, self.body, self.fine = d, Gun(d, unit, at, texel, has, [(d.inside(q), name) for q, name in over], {n: np.any([d.inside(q) for q in p], 0) for n, p in dict(only).items()}), body, fine
        self.f = unit / 40
        self.gold = golden(d)
        for p in ([emblem] if emblem else []) + list(plain_gold):
            self.gold &= ~d.inside(p)
        self.lit = lit if lit is not None else np.zeros_like(d.gun)
        self.left = d.gun.copy()
        self.mags = 'magazine'                          # the bone its magazines hang on
        self.slack = (1.3 if fine else 3) * self.f

    def area(self, *p):
        return self.d.inside(p)

    def take(self, *p):
        """What is left of an area; all that is left without one."""
        mask = self.left & (self.d.inside(p) if p else True)
        self.left &= ~mask
        return mask

    def rest(self):
        """All that is left, in one piece: crumbs of what was taken would hang in
        the air once an attachment hides their part."""
        mask = self.take()
        name, _ = nd.label(mask)
        return mask & (name == np.bincount(name[mask]).argmax())

    def shape(self, bone, mask, top, low=0, edge=6, drop=.2, slack=None, least=60, **more):
        more.setdefault('steps', 3 if self.fine and edge >= 5 else 1)
        return self.g.shape(bone, mask, top, low, max(1, round(edge * self.f)), drop, self.slack if slack is None else slack * self.f, least * self.f ** 2, **more)

    def part(self, bone, mask, half, edge=6, drop=.22, raised=.09, lamps=False, holes=()):
        """A part, round on top and below, with the gold on its flat side standing
        out and its lamps let in."""
        edge, drop = max(edge, .62 * half * 40), max(drop, .74 * half)
        lamp = outlines(mask & self.lit, 1.2 * self.f, 90 * self.f ** 2) if lamps else []
        self.shape(bone, mask, half, 0, edge, drop, holes=lamp + list(holes), **({'steps': 4 if half > 1.1 else 3} if self.fine else {}))
        if self.fine and raised:
            flat_side = nd.distance_transform_edt(mask) > edge * self.f * .8
            self.shape(bone, flat_side & self.gold, half + raised, half - .12, 4, .08, 1.5, 260, holes=lamp + list(holes))
        return lamp

    def star(self, tips, middle, half, up=.18):
        """The guild's star, cut like a jewel."""
        for a, b in zip(tips, tips[1:] + tips[:1]) if self.fine else ():
            for x in (1, -1):
                flat(self.g, self.body, [self.g.there(middle, x * (half + up)), self.g.there(a, x * half), self.g.there(b, x * half)], (x, 0, 0), dense=26)

    def lamps(self, polygons, half, floor, glass, tint, cover, alpha=44):
        """A bright floor let into the side, walls round it, glass over it."""
        for p in polygons:
            self.g.side(self.body + '_illuminated', [p], floor, paint=tint)
            for a, b in zip(p, np.roll(p, -1, 0)) if self.fine else ():
                e = (b - a) / max(np.hypot(*(b - a)), 1e-9)
                for side in (1, -1):
                    self.g.wall(self.body, a, b, side * np.array([e[1], -e[0]]), floor, half, 255, lambda c: c * .6)
            if self.fine:
                self.g.side('glass', [p], glass, alpha, paint=lambda a: a * .2 + np.array(cover))

    def bore(self, bone, px, top, bottom, half, edge, drop, rim, metal, inner=(16, 15, 18)):
        """The face of a muzzle: eight-sided, a rim of metal round a dark hole."""
        (y1, z), (y0, _) = self.g.point(px, top), self.g.point(px, bottom)
        e = edge / 40
        z -= .012
        points = [(half, y1 - e, z), (half - drop, y1, z), (drop - half, y1, z), (-half, y1 - e, z), (-half, y0 + e, z), (drop - half, y0, z), (half - drop, y0, z), (half, y0 + e, z)]
        metal, inner = np.array(metal, float), np.array(inner, float)

        def paint(away, s, t):
            k = np.clip(away / rim, 0, 1)[..., None]
            art = metal * (1.12 - .5 * k) * (1.08 - .3 * t[..., None])
            return np.where(k < 1, art, inner * (1 + .8 * np.clip(1 - (away[..., None] - rim) / .3, 0, 1)))
        flat(self.g, bone, points, (0, 0, -1), paint, 18)

    def hoop(self, bone, middle, radius, wide, thick, e1, e2, colours, n=24):
        """A solid ring in the plane of e1 and e2."""
        c, e1, e2 = (np.array(k, float) for k in (middle, e1, e2))
        axis = np.cross(e1, e2)
        ramp = np.array(colours, float)
        strip = lambda rows: np.dstack([ramp[np.linspace(0, len(ramp) - 1, rows).round().astype(int)][:, None].repeat(2, 1), np.full((rows, 2), 255)])
        spoke = [e1 * np.cos(a) + e2 * np.sin(a) for a in (np.arange(n + 1) + .5) * 2 * np.pi / n]
        for a, b in zip(spoke, spoke[1:]):
            out = a + b
            for r, s in ((radius, 1), (radius - thick, -1)):
                self.g.facet(bone, c + a * r - axis * wide / 2, (b - a) * r, axis * wide, out * s, strip(4))
            for s in (1, -1):
                o = c + a * (radius - thick) + axis * wide / 2 * s
                self.g.facet(bone, o, (b - a) * radius, out / np.linalg.norm(out) * thick, axis * s, strip(3))

    def stone(self, middle, rings, sides, colours, heart, alpha=176, lean=0.):
        """A half transparent stone with a bright one inside. middle: y, z."""
        if self.fine:
            gem(self.g, 'fx_heart_illuminated', (0, *middle), [(h * .55 - .03, r * .5) for h, r in rings], sides, heart)
            gem(self.g, 'fx_stone_illuminated', (0, *middle), rings, sides, colours, alpha)
        else:
            gem(self.g, 'fx_stone_illuminated', (0, *middle), rings, 4, colours)

    # ---- light
    def square(self, bone, m, e1, e2, n, r, strength, colour, both=False):
        glow(self.g, bone, m - e1 * r - e2 * r, e1 * 2 * r, e2 * 2 * r, n, strength, np.array(colour, float), both)

    def lights(self, lamp, colour, out, inside, charge, flash, stone=None, rings=(), stars=(), sparkle=(140, 214, 255), pulses=(), streak=(205, 246, 255),
               halo=(1.5, .36, 1.1, .22), extra=None):
        """Light around the lamps and the stone; all of it is drawn last.
        out, inside: how far from the middle the glow lies and where the charge
        hides. stone: y, z. rings: (name, radius, picture, colour).
        pulses: {name: (from pixel, to x, y of its top, its height, how far out)}.
        extra: more places that only shine with a shot."""
        g, u, f = self.g, self.g.unit, self.f
        t = 5
        h, w = (k // t * t for k in lamp.shape)
        cells = lambda m, blur: nd.gaussian_filter(m[:h, :w].astype(float), blur * f).reshape(h // t, t, w // t, t).mean((1, 3))
        if lamp.any():
            soft = cells(lamp, 9)
            box = self.frame(soft > .05, t)
            glow(g, 'fx_illuminated', *self.sheet_at(box, t, out), (1, 0, 0), np.clip(soft[box[0]:box[1], box[2]:box[3]] * .6, 0, .36), np.array(colour, float), True)
        if stone:
            middle = np.array([0, stone[0] - .05, stone[1]])
            self.square('fx_halo_illuminated', middle, Z, Y, X, halo[0], disc(40, 1.4) * halo[1], colour)
            self.square('fx_halo_illuminated', middle, X, Y, Z, halo[2], disc(40, 1.4) * halo[3], colour)       # faint: it faces whoever aims
            for name, r, picture, tone in rings:
                self.square(f'fx_ring_{name}_illuminated', middle, X, Z, Y, r, picture, tone)
        for k, (px, py, size) in enumerate(stars):
            self.square(f'fx_star_{k}_illuminated', g.there((px, py), out + .02), Z, Y, X, size, spark(48), sparkle, True)
        for name, (start, _, top, tall, x) in dict(pulses).items():
            s = np.exp(-((np.linspace(-1, 1, 56)[None, :] - .35) / .34) ** 2) * np.exp(-(np.linspace(-1, 1, 14)[:, None] / .8) ** 2) * 1.25
            glow(g, f'fx_pulse_{name}_illuminated', g.there((start[0] - 50 * f, top), x), (0, 0, 100 * f / u), (0, -tall / u, 0), (1, 0, 0), s[:, ::-1].clip(0, 1), np.array(streak, float), True)
        for e1, n in ((X, Z), (Z, X)):                  # hidden inside until a shot throws it out
            self.square('fx_flash_illuminated', g.there(flash, 0), e1, Y, n, .05, spark(64), charge[1])
        lamp = lamp if extra is None else lamp | extra
        soft = cells(lamp, 9)
        box = self.frame(soft > .05, t)
        glow(g, 'fx_charge_illuminated', *self.sheet_at(box, t, inside), (1, 0, 0), np.clip(cells(lamp, 4)[box[0]:box[1], box[2]:box[3]] * 1.05, 0, .92), np.array(charge[0], float), True)

    @staticmethod
    def frame(on, t):
        ys, xs = np.nonzero(on)
        return ys.min(), ys.max() + 1, xs.min(), xs.max() + 1

    def sheet_at(self, box, t, x):
        y0, y1, x0, x1 = box
        o, a, b = (self.g.there(p, x) for p in ((x0 * t, y0 * t), (x1 * t, y0 * t), (x0 * t, y1 * t)))
        return o, a - o, b - o


def moves(unit, pulses=(), stars=0, burst=3.1, flash=(26, 52), solid=()):
    """The light by itself (added on top of whatever the gun does), and what a
    shot adds. solid: bones of metal rings, (name, way, degrees in 6 seconds)."""
    turn = lambda way, tilt=0, by=90.: {f'{k * 1.5:.4f}': [0, by * k * way, 0] for k in range(5)}
    bones = {'fx_stone': {'rotation': turn(1), 'position': {'0.0': [0, 0, 0], '1.5': [0, .05, 0], '3.0': [0, 0, 0], '4.5': [0, -.05, 0], '6.0': [0, 0, 0]}},
             'fx_ring_a': {'rotation': turn(-1)}, 'fx_ring_b': {'rotation': turn(1)},
             'fx_halo': {'scale': {'0.0': [1, 1, 1], '1.5': [1.14, 1.14, 1.14], '3.0': [1, 1, 1], '4.5': [1.14, 1.14, 1.14], '6.0': [1, 1, 1]}}}
    for name, (start, end, *_) in dict(pulses).items():
        far = (end - start[0]) / unit
        bones[f'fx_pulse_{name}'] = {'position': {'0.0': [0, 0, 0], '1.4': [0, 0, far], '3.0': {'pre': [0, 0, far], 'post': [0, 0, 0]}, '4.4': [0, 0, far], '6.0': [0, 0, far]},
                                     'scale': {f'{t:.4f}': [1, 1, k] for t, k in ((0, .02), (.25, 1), (1.1, 1), (1.4, .02), (3, .02), (3.25, 1), (4.1, 1), (4.4, .02), (6, .02))}}
    for k in range(stars):
        at = .6 + 1.7 * k
        bones[f'fx_star_{k}'] = {'scale': {'0.0': [.25] * 3, f'{at:.4f}': [.25] * 3, f'{at + .25:.4f}': [1.1] * 3, f'{at + .9:.4f}': [.25] * 3, '6.0': [.25] * 3}}
    spin = lambda way: {'rotation': {'0.0': [0, 0, 0], '0.1': [0, 80 * way, 0], '0.25': [0, 140 * way, 0], '0.5': [0, 180 * way, 0]}}
    shot = {'fx_flash': {'scale': {'0.0': [flash[0]] * 3, '0.03': [flash[1]] * 3, '0.1': [1] * 3}},
            'fx_charge': {'scale': {'0.0': [burst, 1, 1], '0.05': [burst, 1, 1], '0.0501': [1, 1, 1]}},
            'fx_ring_a': spin(-1), 'fx_ring_b': spin(1),
            'fx_halo': {'scale': {'0.0': [1.15] * 3, '0.3': [1] * 3}}}
    for name, way in solid:
        bones[name], shot[name] = {'rotation': turn(way)}, spin(way)
    return {'animation_length': 6., 'loop': True, 'bones': bones}, shot


def model(name, geo, kit, moved, fx, sights=(), lean=(), parents=(), far=False):
    """moved: bone -> (y, z), its view in the refit screen follows. fx: pivots of
    our own bones, y and z. sights: those of them that hang in the sights and go
    with them when a scope is fitted. lean: bone -> a fixed lean above its turn.
    parents: bones to hang somewhere else."""
    g = json.loads(geo)
    shape = g['minecraft:geometry'][0]
    bones = {b['name']: b for b in shape['bones']}
    for b in shape['bones']:
        if b['name'] not in HANDS:
            b.pop('cubes', None)
    for bone, (y, z) in moved.items():
        old = bones[bone]['pivot']
        new = [old[0], y, old[2] if z is None else z]
        view = bones.get('refit_' + bone.replace('_pos', '_view'))
        if view:
            view['pivot'] = [round(v + n - o, 4) for v, n, o in zip(view['pivot'], new, old)]
        bones[bone]['pivot'] = new
    bones['iron_view'].pop('rotation', None)
    for bone, parent in dict(parents).items():
        bones[bone]['parent'] = parent

    def put(bone, parent, cubes):
        if bone not in bones:
            bones[bone] = {'name': bone, 'parent': parent, 'pivot': bones[parent]['pivot']}
            shape['bones'].append(bones[bone])
        bones[bone]['cubes'] = cubes

    sheet = kit.g.sheet.pack()
    parts = kit.g.cubes()
    for bone, cubes in parts.items():
        parent = bone[:-len('_illuminated')] if bone.endswith('_illuminated') else kit.mags if bone.startswith('mag_') else kit.body
        if parent not in bones:                         # what moves, and under it what shines
            bones[parent] = {'name': parent, 'parent': 'sight' if parent in sights else kit.body, 'pivot': [0, *fx[parent]]}
            shape['bones'].append(bones[parent])
        put(bone, parent, cubes)
        if bone in fx and bone not in ('fx',):
            bones[bone]['pivot'] = [0, *fx[bone]]
    late = lambda b: next((i for i, n in enumerate(LAST, 1) if (b['name'] if b['name'] != 'fx' else 'fx_illuminated').startswith(n)), 0)      # a bone draws its children with it
    rank = lambda b: max(late(b), rank(bones[b['parent']]) if b.get('parent') else 0)      # never before its parent
    shape['bones'].sort(key=rank)                       # see gun_mesh.py: glass and light come last
    for name_, angles in dict(lean).items():
        if name_ in bones:                              # lean first, then turn: the lean needs a bone of its own
            at = shape['bones'].index(bones[name_])
            shape['bones'].insert(at, {'name': name_ + '_lean', 'parent': bones[name_]['parent'], 'pivot': bones[name_]['pivot'], 'rotation': angles})
            bones[name_]['parent'] = name_ + '_lean'
    names = [b['name'] for b in shape['bones']]
    assert all(b.get('parent') is None or names.index(b['parent']) < names.index(b['name']) for b in shape['bones']), 'a bone stands before its parent'
    shape['description'].update(identifier=f'geometry.{name}', texture_width=sheet.shape[1], texture_height=sheet.shape[0])
    text = json.dumps(g, separators=(',', ':'))
    end = '_lod' if far else ''
    save(f'geo_models/gun/{name}{end}_geo.json', re.sub(r'(\{"name")', r'\n\1', text) + '\n')
    Image.fromarray(sheet).save(PACK / f'textures/gun/uv/{name}{end}.png', optimize=True)
    seen = [c for b in shape['bones'] if not b['name'].startswith('mag_extended') for c in b.get('cubes', [])]
    print(name + end, 'faces', sum(len(c['uv']) for c in seen), 'sheet', sheet.shape[1::-1])


def attachment(name, kit, origin, parents, far=False):
    """A scope of its own. origin: y and z of the gun's scope_pos, which is the
    zero of an attachment. parents: bone -> (parent, y, z of its pivot)."""
    sheet = kit.g.sheet.pack()
    if not sheet[0, 0, 3]:                              # TaCZ opens the picture with a disc that has no place on the sheet: it takes the first texel, and nothing opens if that is clear
        kit.g.sheet.put(np.full((max(p.shape[0] for p, _ in kit.g.sheet.seen.values()) + 1, 1, 4), 255, 'uint8'))
        sheet = kit.g.sheet.pack()
        assert sheet[0, 0, 3]
    parts, move = kit.g.cubes(), np.array([0, *origin])
    less = lambda p: [round(float(v), 4) for v in np.array(p) - move]
    bones = []
    for bone, (parent, *at) in parents.items():
        cubes = parts.pop(bone, [])
        for c in cubes:
            c['origin'] = less(c['origin'])
            if 'pivot' in c:
                c['pivot'] = less(c['pivot'])
        bones.append({'name': bone, **({'parent': parent} if parent else {}), 'pivot': less([0, *at]), **({'cubes': cubes} if cubes else {})})
    assert not parts, list(parts)
    end = '_lod' if far else ''
    g = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': f'geometry.{name}', 'texture_width': sheet.shape[1], 'texture_height': sheet.shape[0],
         'visible_bounds_width': 8, 'visible_bounds_height': 5, 'visible_bounds_offset': [0, 1.5, 0]}, 'bones': bones}]}
    save(f'geo_models/attachment/{name}{end}_geo.json', re.sub(r'(\{"name")', r'\n\1', json.dumps(g, separators=(',', ':'))) + '\n')
    p = PACK / f'textures/attachment/uv/{name}{end}.png'
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet).save(p, optimize=True)
    print(name + end, 'faces', sum(len(b.get('cubes', [])) for b in bones), 'sheet', sheet.shape[1::-1])


def animation(name, text, times, drop, light, names=(), copies=(), sounds=()):
    """times: clip -> new length; its keys and sounds move along. names: clip ->
    its new name. copies: new clip -> the one it is a copy of. sounds: names that
    the source gets wrong -> what to play."""
    for old, new in dict(sounds).items():
        assert old in text
        text = text.replace(f'"{old}"', f'"{new}"')
    a = json.loads(text)
    clips = a['animations']
    for clip in list(clips):
        if clip in drop or re.search(r'_xmag_\d', clip):
            del clips[clip]
    for old, new in dict(names).items():
        clips[new] = clips.pop(old)
    for clip, length in times.items():
        c = clips[clip]
        k = length / c['animation_length']
        when = lambda keys: {f'{float(t) * k:.4f}': v for t, v in keys.items()}
        c['animation_length'] = length
        for tracks in c['bones'].values():
            for channel, keys in tracks.items():
                if isinstance(keys, dict) and all(re.fullmatch(r'[\d.]+', t) for t in keys):
                    tracks[channel] = when(keys)
        if 'sound_effects' in c:
            c['sound_effects'] = when(c['sound_effects'])
    for new, old in dict(copies).items():
        clips[new] = copy.deepcopy(clips[old])
    clips['glow_loop'], shot = light
    for clip in [c for c in clips if c.startswith('shoot')]:
        clips[clip]['bones'].update(copy.deepcopy(shot))
    save(f'animations/{name}.animation.json', json.dumps(a, separators=(',', ':')) + '\n')


def lua(name, text):
    """The borrowed state machine with two changes: extended magazines play the
    normal clips, and one more state lets the light go round and round on a track
    nothing else uses."""
    new = re.sub(r'(reload_empty|reload_tactical|inspect_empty|inspect)_xmag_\d+', r'\1', text)
    assert '_xmag' not in new
    new = new.replace('local M = setmetatable({', """local glow_state = {}
function glow_state.entry(this, context)
    context:runAnimation("glow_loop", context:getTrack(default.BLENDING_TRACK_LINE, default.BLEND_TRACK_5), true, LOOP, 0)
end

local M = setmetatable({
    glow_state = glow_state,""")
    if 'self.fire_mode_state.draw' in new:
        new = new.replace('        self.fire_mode_state.draw', '        self.fire_mode_state.draw,\n        self.glow_state')
    else:
        new = new.replace('\nreturn M', """
function M:states()
    local states = default.states(self)
    states[#states + 1] = self.glow_state
    return states
end

return M""")
    assert new.count('glow_state') == 5
    save(f'scripts/{name}_state_machine.lua', new)


def pictures(name, d):
    """Slot picture and white ammo-count outline, straight from the drawing."""
    im = Image.fromarray(np.dstack([d.art, d.gun * 255]).astype('uint8'))
    im = im.crop(im.getbbox())
    for size, turn, place in (((256, 256), -35, 'slot'), ((256, 128), 0, 'hud')):
        part = im.rotate(turn, expand=True, resample=Image.BICUBIC)
        part = part.crop(part.getbbox())
        part.thumbnail((size[0] - 8, size[1] - 8), Image.LANCZOS)
        if place == 'hud':
            white = Image.new('RGBA', part.size, (255, 255, 255, 0))
            white.putalpha(part.getchannel('A').point(lambda v: 255 if v > 90 else 0))
            part = white
        out = Image.new('RGBA', size)
        out.paste(part, ((size[0] - part.width) // 2, (size[1] - part.height) // 2))
        out.save(PACK / f'textures/gun/{place}/{name}.png')


def picture(name, d, area):
    """The slot picture of an attachment: one area of the drawing."""
    im = Image.fromarray(np.dstack([d.art, (d.gun & d.inside(area)) * 255]).astype('uint8'))
    im = im.crop(im.getbbox()).rotate(-35, expand=True, resample=Image.BICUBIC)
    im = im.crop(im.getbbox())
    im.thumbnail((120, 120), Image.LANCZOS)
    out = Image.new('RGBA', (128, 128))
    out.paste(im, ((128 - im.width) // 2, (128 - im.height) // 2))
    out.save(PACK / f'textures/attachment/slot/{name}.png')


def save(path, text):
    p = PACK / path
    p.parent.mkdir(parents=True, exist_ok=True)
    # borrowed files can carry CRLF; git stores LF, and packwiz hashes the bytes on disk
    p.write_text(text.replace('\r\n', '\n'), encoding='utf-8', newline='\n')
