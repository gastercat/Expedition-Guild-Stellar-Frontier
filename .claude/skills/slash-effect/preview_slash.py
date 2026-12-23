"""Shows a move of the transforming weapon with its slashes, without the game.
From the repo root, needs numpy and Pillow:

  python3 .claude/skills/slash-effect/preview_slash.py <out> --sheet 6.4 9.6 20.5     a picture of these ticks
  python3 .claude/skills/slash-effect/preview_slash.py <out> --gif 1 66               real speed
  python3 .claude/skills/slash-effect/preview_slash.py <out> --gif 30 60 --slow 3     three times slower

  --move sweep   another move of build_triform_poses.py (no slashes yet: only starburst has them)
  --side         from the player's right instead of first person: feet and blades against the ground

Left: third person. Right: first person, with the arms only. It uses the game's
own files: the move, the models, the slash pictures, and the strips of
eg_vanguard_forms_slash_arcs.js. What it cannot show: the frame rate, sparks,
shaders, and whether KubeJS draws it at all.
"""
import argparse
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, 'scripts/art')
import build_star_slash as slash  # noqa: E402
import build_triform_poses as poses  # noqa: E402

SIZE, FINE = 340, 2                    # a panel, and how much larger it is drawn
WIDE = SIZE * FINE
MOB = np.array([0, 0, -36.])           # player model space: x left, y down, z behind, 16 to a block
OWN_LIGHT = .62                        # SL_OWN_LIGHT in eg_vanguard_forms_slash.js
LIFE, LINE_LIFE = 5, 3
SKIN = {'torso': (70, 78, 112), 'head': (120, 84, 60), 'leftLeg': (48, 50, 74), 'rightLeg': (48, 50, 74),
        'leftArm': (84, 92, 130), 'rightArm': (84, 92, 130)}
BOXES = {**poses.BOXES, 'rightArm': ((-3, -2, -2), (1, 10, 2)), 'leftArm': ((-1, -2, -2), (3, 10, 2))}
DUMMY = [((-4, 0, -2), (4, 12, 2), (120, 92, 60)), ((-4, -8, -4), (4, 0, 4), (176, 142, 92)),
         ((-1.5, 12, -1.5), (1.5, 24, 1.5), (92, 68, 44)), ((-10, 2, -1.5), (10, 5, 1.5), (104, 78, 50))]


def camera(eye, at, fov):
    ahead = poses.unit(np.array(at, float) - eye)
    right = poses.unit(np.cross([0, 1, 0], ahead))
    return np.array(eye, float), np.stack([right, np.cross(ahead, right), ahead]), WIDE / 2 / math.tan(math.radians(fov / 2))


VIEWS = {'third': camera((-26, -24, 58), (-2, 2, -14), 62), 'first': camera((0, -2, 0), (0, 2.4, -20), 70),
         'side': camera((-62, 6, -6), (0, 10, -6), 50)}


# ---- everything is a cloud of coloured points
def box(low, high, dense):
    line = (np.arange(dense) + .5) / dense
    a, b = (v.ravel() for v in np.meshgrid(line, line))
    low, high, out = np.array(low, float), np.array(high, float), []
    for axis in range(3):
        i, j = (n for n in range(3) if n != axis)
        for end, light in ((low, (.72, 1.1, .85)[axis]), (high, (.8, .5, .95)[axis])):
            p = np.zeros((dense * dense, 3))
            p[:, i], p[:, j], p[:, axis] = low[i] + (high - low)[i] * a, low[j] + (high - low)[j] * b, end[axis]
            out.append((p, np.full(len(p), light)))
    return tuple(np.concatenate(part) for part in zip(*out))


def weapon(form):
    """The model's points in the hand, their colours, and which ones glow."""
    data = json.load(open(poses.MODEL.format(form)))
    shown, pictures, out = data['display']['thirdperson_righthand'], {}, []
    used = {face['texture'][1:] for part in data['elements'] for face in part['faces'].values()}
    for key, name in data['textures'].items():
        if key in used:
            picture = np.array(Image.open('kubejs/assets/' + name.replace(':', '/textures/') + '.png').convert('RGBA'))
            pictures[key] = picture[:picture.shape[1]]          # the first frame of a moving one
    sides = {'north': (0, 1, 2, 0), 'south': (0, 1, 2, 1), 'west': (2, 1, 0, 0), 'east': (2, 1, 0, 1), 'up': (0, 2, 1, 1), 'down': (0, 2, 1, 0)}
    for part in data['elements']:
        low, high = np.array(part['from'], float), np.array(part['to'], float)
        for side, face in part['faces'].items():
            i, j, axis, far = sides[side]
            picture, (u0, v0, u1, v1) = pictures[face['texture'][1:]], face['uv']
            a, b = (v.ravel() for v in np.meshgrid(*((np.arange(n) + .5) / n for n in (max(2, int(abs(high - low)[k] * 20)) for k in (i, j)))))
            p = np.zeros((len(a), 3))
            p[:, i], p[:, j], p[:, axis] = low[i] + (high - low)[i] * a, high[j] - (high - low)[j] * b, (high if far else low)[axis]
            a = 1 - a if side in ('north', 'east') else a
            if face.get('rotation') == 180:
                a, b = 1 - a, 1 - b
            tall, wide = picture.shape[:2]
            colour = picture[np.clip((v0 + (v1 - v0) * b) * tall / 16, 0, tall - 1).astype(int), np.clip((u0 + (u1 - u0) * a) * wide / 16, 0, wide - 1).astype(int)]
            if 'rotation' in part:
                about = np.array(part['rotation']['origin'], float)
                p = (p - about) @ {'x': poses.rx, 'y': poses.ry, 'z': poses.rz}[part['rotation']['axis']](math.radians(part['rotation']['angle'])).T + about
            seen = colour[:, 3] > 20
            out.append((p[seen], colour[seen], np.full(seen.sum(), face['texture'] in ('#1', '#3'))))
    p, colour, glows = (np.concatenate(part) for part in zip(*out))
    turned = poses.in_hand(form)[0]
    return (turned, (p - 8) * shown['scale'][0] @ turned.T + shown['translation']), colour, glows


def project(view, p):
    eye, axes, zoom = view
    q = (p - eye) @ axes.T
    z = np.where(q[:, 2] > 2.5, q[:, 2], 1)
    x, y = ((WIDE / 2 + q[:, n] / z * zoom).astype(int) for n in (0, 1))
    return x, y, q[:, 2], (q[:, 2] > 2.5) & (x >= 0) & (x < WIDE) & (y >= 0) & (y < WIDE)


def solid(image, depth, view, p, colour, size):
    x, y, z, ok = project(view, p)
    order = np.argsort(-z[ok])
    x, y, z, colour = (v[ok][order] for v in (x, y, z, colour))
    for dx in range(size):
        for dy in range(size):
            u, v = np.minimum(x + dx, WIDE - 1), np.minimum(y + dy, WIDE - 1)
            near = z < depth[v, u]
            depth[v[near], u[near]], image[v[near], u[near]] = z[near], colour[near]


def glow(image, depth, view, p, colour, size=1):
    """Added to what is there, as RenderType.eyes does."""
    x, y, z, ok = project(view, p)
    ok &= colour.max(1) > 0
    x, y, z, colour = (v[ok] for v in (x, y, z, colour))
    near = z < depth[y, x] + .4
    order = np.argsort(colour[near].sum(1))
    x, y, colour = x[near][order], y[near][order], colour[near][order]
    layer = np.zeros_like(image)
    for dx in range(size):
        for dy in range(size):
            layer[np.minimum(y + dy, WIDE - 1), np.minimum(x + dx, WIDE - 1)] = colour
    image += layer


def ground(view):
    eye, axes, zoom = view
    y, x = np.mgrid[0:WIDE, 0:WIDE]
    ray = np.stack([(x - WIDE / 2) / zoom, (y - WIDE / 2) / zoom, np.ones((WIDE, WIDE))], -1) @ axes
    far = np.where(ray[..., 1] > 1e-3, (24 - eye[1]) / np.maximum(ray[..., 1], 1e-3), 1e9)
    at = eye + ray * far[..., None]
    tile = (np.floor(at[..., 0] / 16) + np.floor(at[..., 2] / 16)) % 2
    fog, sky = np.clip(far * np.linalg.norm(ray, axis=-1) / 330, 0, 1)[..., None], np.array([30, 34, 54.])
    return (np.stack([36 + 7 * tile, 49 + 9 * tile, 46 + 6 * tile], -1) * (1 - fog) + sky * fog), far


# ---- the slashes, from the game's files
class Slashes:
    def __init__(self):
        text = open(slash.ARCS).read()
        self.arcs = json.loads(text[text.index('['):])
        self.hits = poses.timeline()[0]
        self.pictures = [np.array(Image.open(slash.TEXTURE.format(hand)).convert('RGB'), float) for hand in slash.COLOURS]
        self.colours = [np.array(c[:2], float) for c in slash.COLOURS.values()]
        wide, tall = 1000, 340
        self.u, self.v = (n.ravel() for n in np.meshgrid((np.arange(wide) + .5) / wide, (np.arange(tall) + .5) / tall))

    def strip(self, k):
        """Right, up and ahead of the feet in blocks, back to model space."""
        p = np.array(self.arcs[k]).reshape(-1, 2, 3) / slash.SCALE * [-1, -1, -1] + [0, 24, 0]
        s = self.u * (len(p) - 1)
        i = s.astype(int)
        part = (s - i)[:, None]
        inner, outer = (p[i, n] * (1 - part) + p[i + 1, n] * part for n in (0, 1))
        return inner + (outer - inner) * self.v[:, None]

    def draw(self, image, depth, view, tick, light):
        for k, hit in enumerate(self.hits):
            hand, age = k % 2, tick - hit + 1
            if 0 <= age < LIFE:
                row, column = int(age * slash.PER_TICK), (k >> 1) % slash.VARIANTS
                colour = self.pictures[hand][row * slash.TALL + (self.v * slash.TALL).astype(int), column * slash.WIDE + (self.u * slash.WIDE).astype(int)]
                glow(image, depth, view, self.strip(k), colour * light)
            if 0 <= tick - hit < LINE_LIFE:
                self.line(image, depth, view, k, tick - hit)

    def line(self, image, depth, view, k, age):
        """slLine: SL_LINE's sizes, in model units."""
        last = k == len(self.hits) - 1
        long = (27 if last else 15) * (1 - math.exp(-age * 2.5))
        thick = (1.6 if last else .9) * (1 - age / LINE_LIFE)
        tilt = -(1 if k % 2 == 0 else -1) * (.12 if 10 <= k < 14 else .75)
        a, b = (n.ravel() for n in np.meshgrid(np.linspace(-1, 1, 800), np.linspace(-1, 1, 30)))
        inside = abs(b) <= 1 - abs(a)
        a, b, (right, down) = a[inside], b[inside], view[1][:2]
        p = MOB + [0, 1, 6] + a[:, None] * long * (right * math.cos(tilt) + down * math.sin(tilt)) + b[:, None] * thick * (down * math.cos(tilt) - right * math.sin(tilt))
        edge, middle = self.colours[k % 2]
        glow(image, depth, view, p, np.where((abs(b) < .5 * (1 - abs(a)))[:, None], edge, middle), 2)


class Scene:
    def __init__(self, move, right):
        self.move = json.load(open(poses.OUT.format(move)))
        self.end = self.move['emote']['endTick']
        form = poses.SKILLS[move][0]
        self.weapons = [weapon(form)] + ([weapon(form + '_dusk')] if form == 'twin' else [])
        self.body = {limb: box(*BOXES[limb], 200 if 'Arm' in limb else 100) for limb in SKIN}
        self.dummy = [(box(low, high, 100), colour) for low, high, colour in DUMMY]
        self.slashes = Slashes() if move == 'starburst' else None
        self.names = ('third', right)
        self.grounds = {name: ground(VIEWS[name]) for name in self.names}

    def panel(self, tick, name):
        view, dots = VIEWS[name], 2 if name == 'third' else 4
        image, depth = (part.copy() for part in self.grounds[name])
        limbs = poses.sample(self.move, min(tick, self.end))
        for limb, (p, light) in self.body.items():
            if name != 'first' or 'Arm' in limb:
                at, turned = limbs[limb]
                solid(image, depth, view, p @ turned.T + at, np.array(SKIN[limb]) * light[:, None], dots)
        struck = self.slashes and any(0 <= tick - hit < .8 for hit in self.slashes.hits)
        for (p, light), colour in self.dummy:
            solid(image, depth, view, p + MOB, (np.array(colour) * .5 + [115, 42, 36] if struck else np.array(colour)) * light[:, None], 2)
        for hand, (points, colour, glows) in enumerate(self.weapons):
            p = poses.held(limbs, points)[hand]
            solid(image, depth, view, p[~glows], colour[~glows, :3].astype(float), dots)
            glow(image, depth, view, p[glows], colour[glows, :3] * (colour[glows, 3:] / 255) * .6, dots)
        if self.slashes:
            self.slashes.draw(image, depth, view, tick, OWN_LIGHT if name == 'first' else 1)
        small = np.clip(image, 0, 255).reshape(SIZE, FINE, SIZE, FINE, 3).mean((1, 3))
        return Image.fromarray(small.astype(np.uint8))

    def frame(self, tick):
        image = Image.new('RGB', (SIZE * 2 + 4, SIZE + 18), (14, 15, 24))
        for n, name in enumerate(self.names):
            image.paste(self.panel(tick, name), (n * (SIZE + 4), 18))
            ImageDraw.Draw(image).text((n * (SIZE + 4) + 6, 3), f'{name}   tick {tick:.1f}', fill=(235, 235, 245))
        return image


def start(*args):
    global scene
    scene = Scene(*args)


def draw(tick):
    return scene.frame(tick)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out')
    parser.add_argument('--move', default='starburst', choices=sorted(poses.SKILLS))
    parser.add_argument('--side', action='store_true')
    parser.add_argument('--slow', type=float, default=1)
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument('--sheet', type=float, nargs='+', metavar='TICK')
    what.add_argument('--gif', type=float, nargs=2, metavar=('FROM', 'TO'))
    args = parser.parse_args()
    # a GIF counts hundredths of a second; a tick is five of them
    shown = 4 if args.slow == 1 else 6
    ticks = args.sheet or list(np.arange(*args.gif, shown / 5 / args.slow))
    Scene(args.move, 'first')                                 # a missing file stops here; in a worker the pool would start it again for ever
    with Pool(max(1, (os.cpu_count() or 2) - 2), start, (args.move, 'side' if args.side else 'first')) as pool:
        frames = pool.map(draw, ticks, 1)
    wide, tall = frames[0].size
    if args.sheet:
        sheet = Image.new('RGB', (wide * 2, tall * ((len(frames) + 1) // 2)))
        for n, frame in enumerate(frames):
            sheet.paste(frame, (n % 2 * wide, n // 2 * tall))
        sheet.save(args.out)
        return
    some = Image.new('RGB', (wide, tall * 4))                 # one palette for all, or the colours flicker
    for n in range(4):
        some.paste(frames[len(frames) * (2 * n + 1) // 8], (0, n * tall))
    some = some.quantize(250)
    frames = [frame.quantize(palette=some, dither=Image.Dither.NONE) for frame in frames]
    frames[0].save(args.out, save_all=True, append_images=frames[1:], duration=shown * 10, loop=0)


if __name__ == '__main__':
    main()
