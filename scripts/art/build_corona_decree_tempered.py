"""Paint the texture and inventory icon of the 日冕軍令 easter egg,
日冕軍令 · 淬火 (egsf:corona_decree_tempered).

Same model and stats as 日冕軍令 · 貫日 (build_corona_decree_model.py), new
finish: colour case hardening, the straw-gold / purple / blue oxide mottling
real gunsmiths get by quenching steel packed in bone charcoal. The pattern is
our own procedural noise, not traced from any game's skin.

Style (Project Maintainer, 2026-12-09): variant "A" (gold, purple and blue
about evenly), and the top of the receiver stays bright blue. v2 the same
day: brighter, more contrast and a sheen, because v1 looked matte in game.

Like build_corona_decree.py, the pattern is a solid texture: every texel is
mapped to the 3D point it covers on our model (geo_models/gun/
corona_decree_geo.json) and coloured from that point, so the many small UV
islands line up.

    python3 -I scripts/art/build_corona_decree_tempered.py <daffas_arsenal-3.8.0.2.jar> [preview dir]

The jar gives the base texture (Daffa's gun/uv/ak47.png), whose brightness is
kept as shading. Needs Pillow and numpy.
"""
import io, math, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tacz_geo as geo
from build_corona_decree import hexc, ramp, slot_icon, side_view, JAR_UV

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'tacz/egsf_armory/assets/egsf'
GEO = PACK / 'geo_models/gun/corona_decree_geo.json'
OUT_UV = PACK / 'textures/gun/uv/corona_decree_tempered.png'
OUT_SLOT = PACK / 'textures/gun/slot/corona_decree_tempered.png'

# Oxide colours from cool to hot: straw, bronze, purple, blue, pale blue.
# v2 (Project Maintainer, 2026-12-09, in game: v1 looked matte): brighter and
# more saturated stops, the brown middle stop dropped.
OXIDE = ramp(['#FFE89A', '#F0C055', '#C8843A', '#9A55D8', '#4A6CF0', '#3FA4FF', '#A8E4FF'])
CONTRAST = 1.8           # >1 pushes the pattern away from the muddy middle of the ramp
SHADE = (0.95, 1.1)      # colour * (SHADE[0] + SHADE[1] * (lum - 0.25)): base texture shading
SHEEN = 0.16             # white added on faces turned up or sideways, for a polished look
PATTERN_SCALE = 0.28     # bigger = smaller patches
WARP = 2.6               # how much the patches swirl
# Receiver and dust cover, where the top stays blue (model units).
RECEIVER_Z = (-9.5, 5.5)
RECEIVER_MIN_Y = 22.5
TOP_FADE = 1.6           # side faces turn blue over this distance under the top edge


def _hash(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 2246822519 + seed * 3266489917) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h & 0xFFFF) / 65535.0


def vnoise3(x, y, z, seed):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    sx, sy, sz = [t * t * (3 - 2 * t) for t in (x - ix, y - iy, z - iz)]
    def lerp(a, b, t):
        return a + (b - a) * t
    c = [[[_hash(ix + i, iy + j, iz + k, seed) for k in (0, 1)] for j in (0, 1)] for i in (0, 1)]
    return lerp(lerp(lerp(c[0][0][0], c[0][0][1], sz), lerp(c[0][1][0], c[0][1][1], sz), sy),
                lerp(lerp(c[1][0][0], c[1][0][1], sz), lerp(c[1][1][0], c[1][1][1], sz), sy), sx)


def fbm3(p, seed):
    x, y, z = p
    return (0.55 * vnoise3(x, y, z, seed) + 0.3 * vnoise3(x * 2.03, y * 2.03, z * 2.03, seed + 5)
            + 0.15 * vnoise3(x * 4.1, y * 4.1, z * 4.1, seed + 9))


def case_hardened(p, lum, top):
    """top 0..1: how far this texel is pulled into the blue end of the ramp."""
    q = np.array(p) * PATTERN_SCALE
    warp = np.array([fbm3(q, 11), fbm3(q + 7.3, 12), fbm3(q + 3.1, 13)]) * WARP
    t = 0.7 * fbm3(q + warp, 21) + 0.3 * fbm3(np.array(p) * 0.8 + warp, 22)
    t = min(max((t - 0.28) / 0.44, 0), 1)
    t = min(max(0.5 + (t - 0.5) * CONTRAST, 0), 1)
    t = t * (1 - top) + (0.72 + 0.28 * t) * top
    return OXIDE(t) * (SHADE[0] + SHADE[1] * (lum - 0.25))


def top_heights(g, bones):
    """Highest point of the model in each 1-unit slice along z."""
    tops = {}
    for name, bc, c, fn, o, eu, ev, uvr in geo.faces(g, bones):
        for s in (0, 1):
            for t in (0, 1):
                q = geo.xf(np.array(o) + s * np.array(eu) + t * np.array(ev), c, bc)
                k = int(math.floor(q[2]))
                tops[k] = max(tops.get(k, -1e9), q[1])
    return tops


def blue_top(p, n, tops):
    if not (RECEIVER_Z[0] < p[2] < RECEIVER_Z[1] and p[1] > RECEIVER_MIN_Y):
        return 0.0
    if n[1] > 0.6:
        return 1.0
    if abs(n[1]) < 0.6:
        ytop = tops.get(int(math.floor(p[2])), p[1])
        return 0.85 * min(max(1 - (ytop - p[1]) / TOP_FADE, 0), 1)
    return 0.0


def paint(g, bones, src):
    out = src.copy()
    H, W = src.shape[:2]
    done = np.zeros((H, W), bool)
    tops = top_heights(g, bones)
    for name, bc, c, fn, o, eu, ev, (u0, v0, uw, vh) in geo.faces(g, bones):
        o, eu, ev = np.array(o, float), np.array(eu, float), np.array(ev, float)
        n = geo.xf(o + np.cross(eu, ev), c, bc) - geo.xf(o, c, bc)
        nl = np.linalg.norm(n)
        n = n / nl if nl > 0 else np.array([0, 1, 0])
        ua, ub = sorted((u0, u0 + uw)); va, vb = sorted((v0, v0 + vh))
        for iv in range(int(math.floor(va)), int(math.ceil(vb))):
            for iu in range(int(math.floor(ua)), int(math.ceil(ub))):
                if not (0 <= iu < W and 0 <= iv < H) or done[iv, iu]:
                    continue
                px = src[iv, iu]
                if px[3] < 10:
                    continue
                s = min(max((iu + 0.5 - u0) / uw if uw else 0.5, 0), 1)
                t = min(max((iv + 0.5 - v0) / vh if vh else 0.5, 0), 1)
                p = geo.xf(o + s * eu + t * ev, c, bc)
                lum = (0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]) / 255.0
                col = case_hardened(p, lum, blue_top(p, n, tops))
                gloss = SHEEN * max(n[1], 0) + SHEEN * 0.25 * abs(n[0])
                col = col + (255 - col) * gloss
                out[iv, iu, :3] = np.clip(col, 0, 255)
                done[iv, iu] = True
    return out.astype(np.uint8)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    jar = zipfile.ZipFile(sys.argv[1])
    g, bones = geo.load(GEO)
    src = np.array(Image.open(io.BytesIO(jar.read(JAR_UV))).convert('RGBA')).astype(float)
    tex = paint(g, bones, src)
    OUT_UV.parent.mkdir(parents=True, exist_ok=True)
    OUT_SLOT.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(tex).save(OUT_UV)
    slot_icon(g, bones, tex).save(OUT_SLOT)
    print('wrote', OUT_UV.relative_to(ROOT), 'and', OUT_SLOT.relative_to(ROOT))
    if len(sys.argv) > 2:
        d = Path(sys.argv[2])
        d.mkdir(parents=True, exist_ok=True)
        for mirror, name in ((False, 'left'), (True, 'right')):
            im = side_view(g, bones, tex, 10, mirror)
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(d / f'corona_decree_tempered_{name}.png')
        print('previews in', d)


if __name__ == '__main__':
    main()
