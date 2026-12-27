"""Pictures of 雷弦 without the game: the bow by itself, in first person and on a
player, at several ticks of the draw. Used by build_thunder_bow.py; arms and
body are plain boxes."""
import math

import numpy as np
from PIL import Image

import preview_gun
from obj_model import rx, ry

LAMPS = np.array([[.2, 1, -.7], [-.2, 1, .7]]) / np.linalg.norm([.2, 1, .7])
SKIN = {'head': (224, 178, 140), 'torso': (74, 120, 150), 'rightArm': (214, 168, 130), 'leftArm': (214, 168, 130), 'rightLeg': (70, 76, 120), 'leftLeg': (70, 76, 120)}
BOXES = {'head': ((-4, -8, -4), (4, 0, 4)), 'torso': ((-4, 0, -2), (4, 12, 2)), 'rightArm': ((-3, -2, -2), (1, 10, 2)), 'leftArm': ((-1, -2, -2), (3, 10, 2)),
         'rightLeg': ((-2, 0, -2), (2, 12, 2)), 'leftLeg': ((-2, 0, -2), (2, 12, 2))}


def box(low, high):
    low, high = np.array(low, float), np.array(high, float)
    for k in range(3):
        i, j = [n for n in range(3) if n != k]
        for e in (0, 1):
            o = low.copy()
            o[k] = high[k] if e else low[k]
            a, b = np.zeros(3), np.zeros(3)
            a[i], b[j] = (high - low)[i], (high - low)[j]
            n = np.zeros(3)
            n[k] = 1 if e else -1
            yield np.array([o, o + a, o + a + b, o + b]), n


class View:
    def __init__(self, bow, looks, full=False):
        self.bow, (picture, self.parts) = bow, looks[full]
        arc = bow.lightning()[:bow.TALL]
        h, w = picture.shape[:2]
        self.w, self.h = w, h
        self.skin = np.zeros((h + bow.TALL, w, 4), 'uint8')
        self.skin[:h] = np.dstack([picture, np.full((h, w), 255, 'uint8')])
        self.skin[h:, :bow.WIDE] = arc

    def faces(self, tick, M, o, up):
        """corners, uv, light of the bow, put in place by M and o. up: which way is up there."""
        for faces in self.bow.assembled(self.parts, tick).values():
            for p, n, mat, uv, level in faces:
                size, zero = ((self.bow.WIDE, self.bow.TALL), (0, self.h)) if level == 'arc' else ((self.w, self.h), (0, 0))
                v = M @ n
                v = v / np.linalg.norm(v)
                light = 1 if level in ('glow', 'arc') else min(1, .4 + .6 * np.maximum(0, LAMPS @ (v * up)).sum())
                yield p @ M.T + o, uv * size + zero, light, None

    def raster(self, quads, size, back, far=False):
        return preview_gun.Gun.draw(self, quads, size, back, far)

    def alone(self, tick, yaw, pitch, size, scale, middle=(.2, 0, 0), back=(44, 46, 56)):
        V = rx(pitch) @ ry(yaw)
        out = [(np.stack([size[0] / 2 + ((p - middle) @ V.T)[:, 0] * scale, size[1] / 2 - ((p - middle) @ V.T)[:, 1] * scale, 100 + ((p - middle) @ V.T)[:, 2]], 1), uv, l, a) for p, uv, l, a in self.faces(tick, np.eye(3), 0, np.ones(3))]
        return self.raster(out, size, back, True)

    def eye(self, tick, size=(480, 270), fov=70, back=(120, 160, 200)):
        R, move, k = self.bow.first(tick)
        G, o, _ = self.bow.vanilla(tick)
        f, out = size[1] / 2 / math.tan(math.radians(fov / 2)), []
        for p, uv, light, arm in self.faces(tick, G @ R * k, G @ move / 16 + o, np.ones(3)):
            if (p[:, 2] < -.06).all():
                out.append((np.stack([size[0] / 2 - p[:, 0] / p[:, 2] * f, size[1] / 2 + p[:, 1] / p[:, 2] * f, -1 / p[:, 2]], 1), uv, light, arm))
        im = np.array(self.raster(out, size, back))
        im[size[1] // 2, size[0] // 2 - 4:size[0] // 2 + 5] = im[size[1] // 2 - 4:size[1] // 2 + 5, size[0] // 2] = 255
        return Image.fromarray(im)

    def player(self, tick, yaw, pitch=8, size=(300, 360), scale=130, back=(120, 134, 120)):
        limbs = dict(self.bow.pose(tick))
        limbs['head'] = np.zeros(3), np.zeros(3)
        R, move, k = self.bow.third(tick)
        at, a = limbs['rightArm']
        arm = self.bow.turn(*a) @ self.bow.HAND
        flip = np.array([-1, -1, 1])                    # player space looks down along y
        quads = list(self.faces(tick, arm @ R * k * 16, arm @ (move + self.bow.HELD) + at, flip))
        for n, (place, a) in limbs.items():
            T = self.bow.turn(*a)
            for p, v in box(*BOXES[n]):
                quads.append((p @ T.T + place, np.zeros((4, 2)), 1, (*(np.array(SKIN[n]) * min(1, .45 + .55 * np.maximum(0, LAMPS @ (T @ v * flip)).sum())), 255)))
        V = rx(pitch) @ ry(yaw) @ np.diag(flip) / 16
        out = []
        for p, uv, light, arm_ in quads:
            q = p @ V.T
            out.append((np.stack([size[0] / 2 + q[:, 0] * scale, size[1] * .36 - q[:, 1] * scale, 100 + q[:, 2]], 1), uv, light, arm_))
        return self.raster(out, size, back, True)


def sheet(folder, bow, looks):
    folder.mkdir(parents=True, exist_ok=True)
    plain, full = View(bow, looks), View(bow, looks, True)
    v = lambda t: full if t == bow.TICKS[-1] else plain
    page = Image.new('RGB', (1500, 760))
    for i, (t, yaw, pitch) in enumerate(((0, 0, 0), (0, -38, 10), (20, 0, 0))):
        page.paste(v(t).alone(t, yaw, pitch, (500, 760), 440, (.16, 0, 0)), (500 * i, 0))
    page.save(folder / 'bow.png')
    ticks = 0, 2, 4, 8, 14, 20
    page = Image.new('RGB', (1440, 540))
    for i, t in enumerate(ticks):
        page.paste(v(t).eye(t), (i % 3 * 480, i // 3 * 270))
    page.save(folder / 'first.png')
    page = Image.new('RGB', (1500, 1080))
    for row, yaw in enumerate((90, 215, 180 - 215)):
        for i, t in enumerate((0, 2, 4, 10, 20)):
            page.paste(v(t).player(t, yaw), (300 * i, 360 * row))
    page.save(folder / 'third.png')
