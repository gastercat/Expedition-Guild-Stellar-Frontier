"""Bedrock geo helpers for TaCZ gun models: walk cube faces with their UV rect
and bone, and render an orthographic side view (z-buffer, point sampling).

Rotations: Bedrock geo stores x and y angles negated relative to the usual
right-handed rotation, so rotm() flips them (checked by rendering aksopmod:
without the flip its magazine and grip bend the wrong way).

East and west: Bedrock mirrors x when it loads a model, so the face called east
lies on the file's low x side. faces() puts it on the high side unless
true_sides is set (found 2026-12-14: the suppressor of makten has slanted
plates with only one face each, and they ended up inside the tube). Guns
painted before that use the old way, where it never showed because both sides
get the same pattern; rerunning them must not change their textures.
"""
import json, math
import numpy as np

SKIP = ('lefthand', 'righthand', 'additional_magazine', 'bullet_in_mag', 'bullet', 'camera')

def load(path):
    g = json.load(open(path))['minecraft:geometry'][0]
    return g, {b['name']: b for b in g['bones']}

def rotm(r):
    rx, ry, rz = [math.radians(a) for a in r]
    rx, ry = -rx, -ry   # bedrock: x and y angles are negated
    X = np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]])
    Y = np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]])
    Z = np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]])
    return Z @ Y @ X

def chain(bones, name):
    out = []
    while name:
        b = bones[name]; out.append(b); name = b.get('parent')
    return out

def faces(g, bones, true_sides=False):
    """Yield (bone_name, chain, cube, face_name, origin, edge_u, edge_v, (u0, v0, uw, vh))."""
    for name, b in bones.items():
        bc = chain(bones, name)
        if any(x['name'] in SKIP for x in bc) or not b.get('cubes'):
            continue
        for c in b['cubes']:
            (x1, y1, z1), (w, h, d) = c['origin'], c['size']
            inf = c.get('inflate', 0)
            x1 -= inf; y1 -= inf; z1 -= inf; w += 2*inf; h += 2*inf; d += 2*inf
            x2, y2, z2 = x1 + w, y1 + h, z1 + d
            fs = {
                'north': ((x2,y2,z1), (-w,0,0), (0,-h,0)),
                'south': ((x1,y2,z2), (w,0,0), (0,-h,0)),
                'east':  ((x2,y2,z2), (0,0,-d), (0,-h,0)),
                'west':  ((x1,y2,z1), (0,0,d), (0,-h,0)),
                'up':    ((x1,y2,z1), (w,0,0), (0,0,d)),
                'down':  ((x1,y1,z2), (w,0,0), (0,0,-d)),
            }
            if true_sides:
                fs['east'] = ((x1,y2,z2), (0,0,-d), (0,-h,0))
                fs['west'] = ((x2,y2,z1), (0,0,d), (0,-h,0))
            for fn, (o, eu, ev) in fs.items():
                fu = c['uv'].get(fn)
                if not fu: continue
                yield name, bc, c, fn, o, eu, ev, (fu['uv'][0], fu['uv'][1], fu['uv_size'][0], fu['uv_size'][1])

def xf(p, cube, bc):
    p = np.array(p, float)
    if cube.get('rotation'):
        pv = np.array(cube.get('pivot', [0,0,0]), float)
        p = rotm(cube['rotation']) @ (p - pv) + pv
    for b in bc:
        if b.get('rotation'):
            pv = np.array(b.get('pivot', [0,0,0]), float)
            p = rotm(b['rotation']) @ (p - pv) + pv
    return p

def render(g, bones, color_fn, scale=10, mirror=False, true_sides=False):
    """color_fn(bone, face, tex_x, tex_y) -> rgba or None. Returns RGBA array (side view from +x)."""
    pts, cols = [], []
    for name, bc, c, fn, o, eu, ev, (u0, v0, uw, vh) in faces(g, bones, true_sides):
        nu = max(2, int(math.hypot(*eu) * scale * 1.6) + 2)
        nv = max(2, int(math.hypot(*ev) * scale * 1.6) + 2)
        o, eu, ev = np.array(o), np.array(eu), np.array(ev)
        for i in range(nu):
            s = (i + .5) / nu
            for j in range(nv):
                t = (j + .5) / nv
                col = color_fn(name, fn, u0 + s * uw, v0 + t * vh)
                if col is None: continue
                pts.append(xf(o + s * eu + t * ev, c, bc)); cols.append(col)
    pts = np.array(pts)
    sgn = -1 if mirror else 1
    sx, sy, dep = sgn * pts[:,2], -pts[:,1], sgn * pts[:,0]
    sx = ((sx - sx.min()) * scale).astype(int); sy = ((sy - sy.min()) * scale).astype(int)
    img = np.zeros((sy.max()+1, sx.max()+1, 4), np.uint8); zb = np.full(img.shape[:2], -1e9)
    for k in np.argsort(dep):
        if dep[k] >= zb[sy[k], sx[k]]:
            zb[sy[k], sx[k]] = dep[k]; img[sy[k], sx[k]] = cols[k]
    return img
