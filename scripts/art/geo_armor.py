"""Shared tools for worn 3D armor in the Bedrock geometry format (GeckoLib).

Not a script. Import it from a build script next to it, and run that one
without -I: python3 scripts/art/build_<id>.py

Space (geckolib-forge-1.20.1-4.8.4, BakedModelFactory and GeoQuad, javap):
- Units are model pixels, y up, feet at 0. The wearer faces -z (north) and
  their right hand is at -x. GeckoLib negates x when it bakes the model, so
  the "east" face of a cube is its -x side.
- Every side face reads left to right as seen from outside. "up" has the
  front of the wearer at the bottom edge, "down" has it at the top edge.
- A cube is turned around its pivot by x, then y, then z.

Textures: D texels per unit, so sizes must be multiples of 1 / D. A face is a
numpy array (height, width, RGBA); alpha 0 is cut out when worn.
"""
import json, math
import numpy as np
from PIL import Image

D = 2
FACES = ('north', 'south', 'east', 'west', 'up', 'down')
BONES = {   # name: pivot, the same ones LesRaisins Armor uses
    'armorHead': (0, 24, 0), 'armorBody': (0, 24, 0),
    'armorRightArm': (-5, 22, 0), 'armorLeftArm': (5, 22, 0),
    'armorRightLeg': (-1.9, 12, 0), 'armorLeftLeg': (1.9, 12, 0),
    'armorRightBoot': (-1.9, 12, 0), 'armorLeftBoot': (1.9, 12, 0),
}


def face_size(size, face):
    w, h, d = size
    a, b = {'north': (w, h), 'south': (w, h), 'east': (d, h), 'west': (d, h), 'up': (w, d), 'down': (w, d)}[face]
    return round(a * D), round(b * D)


class Armor:
    def __init__(self, identifier, sheet):
        self.identifier, self.sheet = identifier, sheet
        self.cubes = []          # (bone, origin, size, {face: pixels}, pivot, rotation)

    def box(self, bone, origin, size, paint, pivot=None, rotation=None):
        """paint: {face: pixels}; faces left out are not drawn."""
        for face, px in paint.items():
            want = face_size(size, face)
            assert (px.shape[1], px.shape[0]) == want, (bone, origin, face, px.shape, want)
        self.cubes.append((bone, tuple(origin), tuple(size), paint, pivot or BONES[bone], rotation or (0, 0, 0)))

    def _pack(self):
        """Shelf packing, tallest first. Equal faces share their place."""
        unique = {}
        for c, cube in enumerate(self.cubes):
            for face, px in cube[3].items():
                unique.setdefault((px.shape, px.tobytes()), []).append((c, face, px))
        sheet = np.zeros((self.sheet, self.sheet, 4), np.uint8)
        places, x, y, shelf = {}, 0, 0, 0
        for group in sorted(unique.values(), key=lambda g: (-g[0][2].shape[0], -g[0][2].shape[1])):
            h, w = group[0][2].shape[:2]
            if x + w > self.sheet:
                x, y, shelf = 0, y + shelf, 0
            assert y + h <= self.sheet, 'the sheet is full'
            sheet[y:y + h, x:x + w] = group[0][2]
            for c, face, _ in group:
                places[c, face] = (x, y, w, h)
            x, shelf = x + w, max(shelf, h)
        return sheet, places

    def save(self, geo_path, texture_path):
        sheet, places = self._pack()
        bones = [{'name': 'bone', 'pivot': [0, 0, 0]}]
        for name, pivot in BONES.items():
            cubes = []
            for c, (bone, origin, size, paint, piv, rot) in enumerate(self.cubes):
                if bone != name:
                    continue
                cube = {'origin': list(origin), 'size': list(size)}
                if any(rot):
                    cube.update(pivot=list(piv), rotation=list(rot))
                cube['uv'] = {f: {'uv': list(places[c, f][:2]), 'uv_size': list(places[c, f][2:])} for f in paint}
                cubes.append(cube)
            bones.append({'name': name, 'parent': 'bone', 'pivot': list(pivot), 'cubes': cubes})
        geo = {'format_version': '1.12.0', 'minecraft:geometry': [{
            'description': {'identifier': self.identifier, 'texture_width': self.sheet, 'texture_height': self.sheet,
                            'visible_bounds_width': 4, 'visible_bounds_height': 4, 'visible_bounds_offset': [0, 1.5, 0]},
            'bones': bones}]}
        with open(geo_path, 'w') as f:
            json.dump(geo, f, separators=(',', ':'))
            f.write('\n')
        Image.fromarray(sheet).save(texture_path)
        return len(self.cubes)

    # ---- preview, without the game ---------------------------------------
    def render(self, yaw, pitch=0, scale=14, bones=None, body=True):
        """An orthographic picture. yaw 0 looks at the front, 90 at the
        wearer's right side, 180 at the back."""
        cubes = list(self.cubes)
        if body:
            cubes = mannequin() + cubes
        size = (round(30 * scale), round(42 * scale))
        image = np.zeros((size[1], size[0], 4), np.uint8)
        depth = np.full((size[1], size[0]), -1e9)
        a, b = math.radians(yaw), math.radians(pitch)
        for bone, origin, dims, paint, pivot, rot in cubes:
            if bones and bone not in bones and bone != 'mannequin':
                continue
            for face, px in paint.items():
                self._raster(image, depth, quad(origin, dims, face, pivot, rot), px, face, a, b, scale)
        return Image.fromarray(image)

    @staticmethod
    def _raster(image, depth, corners, px, face, yaw, pitch, scale):
        # screen x = wearer's left when yaw is 0; larger z is nearer
        x, y, z = corners[:, 0], corners[:, 1] - 18, corners[:, 2]
        sx = x * math.cos(yaw) - z * math.sin(yaw)
        near = -z * math.cos(yaw) - x * math.sin(yaw)
        sy = y * math.cos(pitch) - near * math.sin(pitch)
        near = near * math.cos(pitch) + y * math.sin(pitch)
        h, w = image.shape[:2]
        pts = np.stack([sx * scale + w / 2, h / 2 - sy * scale], 1)
        o, u, v = pts[0], pts[1] - pts[0], pts[3] - pts[0]
        det = u[0] * v[1] - u[1] * v[0]
        if abs(det) < 1e-6:
            return
        x0, x1 = int(max(0, pts[:, 0].min())), int(min(w - 1, pts[:, 0].max() + 1))
        y0, y1 = int(max(0, pts[:, 1].min())), int(min(h - 1, pts[:, 1].max() + 1))
        if x1 <= x0 or y1 <= y0:
            return
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5 - o[0], np.arange(y0, y1 + 1) + .5 - o[1])
        s, t = (gx * v[1] - gy * v[0]) / det, (gy * u[0] - gx * u[1]) / det
        inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
        d = near[0] + s * (near[1] - near[0]) + t * (near[3] - near[0])
        col = px[np.clip((t * px.shape[0]).astype(int), 0, px.shape[0] - 1), np.clip((s * px.shape[1]).astype(int), 0, px.shape[1] - 1)]
        part = depth[y0:y1 + 1, x0:x1 + 1]
        hit = inside & (d > part + 1e-4) & (col[..., 3] > 25)
        light = {'up': 1.0, 'north': .95, 'south': .9, 'east': .78, 'west': .78, 'down': .55}[face]
        out = col.copy()
        out[..., :3] = (col[..., :3] * light).astype(np.uint8)
        out[..., 3] = 255
        image[y0:y1 + 1, x0:x1 + 1][hit] = out[hit]
        part[hit] = d[hit]


def quad(origin, size, face, pivot, rot):
    """The four corners of a face: top left, top right, bottom right, bottom
    left of its texture."""
    (x, y, z), (w, h, d) = origin, size
    X, Y, Z = x + w, y + h, z + d
    p = {
        'north': [(x, Y, z), (X, Y, z), (X, y, z), (x, y, z)],
        'south': [(X, Y, Z), (x, Y, Z), (x, y, Z), (X, y, Z)],
        'east': [(x, Y, Z), (x, Y, z), (x, y, z), (x, y, Z)],
        'west': [(X, Y, z), (X, Y, Z), (X, y, Z), (X, y, z)],
        'up': [(x, Y, Z), (X, Y, Z), (X, Y, z), (x, Y, z)],
        'down': [(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)],
    }[face]
    v = np.array(p, float) - pivot
    # GeckoLib turns the mirrored model by (-x, -y, z); in this space that is
    # (-x, y, -z).
    ax, ay, az = math.radians(-rot[0]), math.radians(rot[1]), math.radians(-rot[2])
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return v @ (rz @ ry @ rx).T + pivot


def mannequin():
    skin, cloth = (0xC8, 0x9A, 0x7C, 255), (0x5A, 0x6A, 0x70, 255)
    parts = [((-4, 24, -4), (8, 8, 8), skin), ((-4, 12, -2), (8, 12, 4), cloth), ((-8, 12, -2), (4, 12, 4), skin),
             ((4, 12, -2), (4, 12, 4), skin), ((-4, 0, -2), (4, 12, 4), cloth), ((0, 0, -2), (4, 12, 4), cloth)]
    return [('mannequin', o, s, {f: np.full((2, 2, 4), c, np.uint8) for f in FACES}, (0, 0, 0), (0, 0, 0)) for o, s, c in parts]
