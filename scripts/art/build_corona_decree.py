"""Paint the texture and inventory icon of 日冕軍令 · 貫日 (egsf:corona_decree).

The gun reuses the model of Daffa's Arsenal `aksopmod` (CC BY-NC 4.0, by
DaffaTheOne); this repaints that model's texture (`gun/uv/ak47`) in the guild's
flame palette and writes it into our own TaCZ gun pack, tacz/egsf_armory.

The model is ~880 small cubes, so its UV is split into thousands of tiny
islands. Patterns are therefore painted as *solid textures*: every texel is
mapped back to the 3D point it covers, and the lava cracks, gold seams and heat
gradients are computed from that point, so neighbouring islands match even
when they lie far apart on the texture.

Style (Project Maintainer, 2026-12-08): GPT concept art, then variant "A":
large lava cracks with gold seams over dark steel, no emblem.

    python3 -I scripts/art/build_corona_decree.py <daffas_arsenal-3.8.0.2.jar> [preview dir]

The jar is the one packwiz downloads (mods/daffasarsenal.pw.toml), for example
from the packwiz cache. Needs Pillow and numpy.
"""
import io, json, math, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tacz_geo as geo

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'tacz/egsf_armory/assets/egsf/textures/gun'
OUT_UV = ASSETS / 'uv/corona_decree.png'
OUT_SLOT = ASSETS / 'slot/corona_decree.png'
JAR_BASE = 'addon/daffas/assets/daffas_arsenal/'
JAR_GEO = JAR_BASE + 'geo_models/gun/aksopmod_geo.json'
JAR_UV = JAR_BASE + 'textures/gun/uv/ak47.png'


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(stops):
    cols = [hexc(s) for s in stops]
    def f(t):
        t = min(max(t, 0.0), 1.0) * (len(cols) - 1)
        i = min(int(t), len(cols) - 2)
        return cols[i] + (cols[i + 1] - cols[i]) * (t - i)
    return f


STEEL = ramp(['#141010', '#24201F', '#3A3432', '#5E5450', '#7A6E68'])        # 焦黑鋼
GOLD = ramp(['#5A3A08', '#A8761E', '#FFD54A', '#FFF0B3'])         # 烈陽金
HEAT = ramp(['#8E1E10', '#E83A1E', '#FF8C2A', '#FFD54A', '#FFF6C8'])  # 深焰紅 -> 白熾
GRIP = ramp(['#1E0907', '#4A120B', '#8E1E10', '#B8321A'])          # 深焰紅握把


# ---- value noise in 2D (deterministic) ----
def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy


def fbm(x, y, seed=0):
    return 0.6 * vnoise(x, y, seed) + 0.3 * vnoise(x * 2.1, y * 2.1, seed + 7) + 0.1 * vnoise(x * 4.3, y * 4.3, seed + 13)


def lava(z, y, scale=0.45, seed=1, cut=0.9):
    """0 = solid rock, up to 1 = hottest crack core. Ridged noise, so cracks are thin lines."""
    n = fbm(z * scale, y * scale * 1.6, seed)
    ridge = 1 - abs(2 * n - 1)
    return max(0.0, (ridge - cut) / (1 - cut))


# ---- fracture: lava cracks plus gold seams over the steel (Project Maintainer
# 2026-12-08: "the broken look of v1, more lava and more gold", no emblem) ----
# Per part: (lava scale, lava cut, gold scale, gold cut). A lower cut = more cracks.
FRACTURE = {
    'barrel':    (0.50, 0.88, 0.30, 0.93),
    'handguard': (0.45, 0.83, 0.30, 0.92),
    'covah':     (0.55, 0.78, 0.35, 0.92),
    'rail':      (0.60, 0.90, 0.35, 0.92),
    'receiver':  (0.45, 0.83, 0.30, 0.91),
    'mag':       (0.50, 0.86, 0.30, 0.92),
    'stock':     (0.55, 0.84, 0.35, 0.91),
    'grip':      (0.60, 0.88, 0.35, 0.93),
}


def surface_uv(normal, p):
    """2D coordinates on the surface: side faces use (z, y), top/bottom (z, x),
    front/back (x, y). Offsets keep the three families from repeating each other."""
    x, y, z = p
    if abs(normal[0]) > 0.6:
        return z, y
    if abs(normal[1]) > 0.6:
        return z, x * 1.3 + 40.0
    return x * 1.3 + 80.0, y


def fracture(part, normal, p, base):
    ls, lc, gs, gc = FRACTURE[part]
    u, v = surface_uv(normal, p)
    seed = sum(map(ord, part)) % 97      # stable: str hash() is randomised per run
    h = lava(u, v, ls, 3 + seed, lc)
    if h > 0:
        return HEAT(0.1 + 0.75 * h)           # red edge -> orange-yellow core
    gk = lava(u, v, gs, 51 + seed, gc)
    if gk > 0:
        return GOLD(0.5 + 0.35 * gk)
    return base


def style(part, normal, p, lum, local):
    """Return an RGB colour for one texel, or None to keep the original."""
    x, y, z = p
    side = abs(normal[0]) > 0.6           # faces looking left/right
    steel = STEEL(lum * 1.6)

    if part == 'boled':
        return GOLD(0.35 + lum * 0.8)
    if part == 'lever':                   # charging handle: steel with a gold tip
        return GOLD(0.5) if z > 2.2 else steel

    if part == 'muzzle':
        if lum < 0.16:                    # the brake's slots stay dark
            return STEEL(0.05)
        tip = min(1.0, max(0.0, (-24.0 - z) / 4.0))     # hotter toward the muzzle
        return HEAT(0.1 + 0.6 * tip + 0.2 * lum)

    if part == 'barrel':
        # gold bands: gas block, front sight top, and one behind the front sight
        if -21.2 < z < -20.2 or -23.6 < z < -23.0 or (-25.9 < z < -24.7 and y > 25.0):
            return GOLD(0.3 + lum)
        return fracture(part, normal, p, steel)

    if part == 'rail':
        if y < 21.6:                      # lower rail: deep red
            return fracture('grip', normal, p, GRIP(0.4 + lum))
        if (int(math.floor(z * 1.0)) % 3) == 0 and lum > 0.25:
            return GOLD(0.55)             # gold teeth along the top rails
        return fracture(part, normal, p, steel)

    if part == 'receiver':
        if 4.4 < z < 5.4 or -9.2 < z < -8.6:  # gold collars at both ends
            return GOLD(0.3 + lum)
        return fracture(part, normal, p, steel)

    if part == 'mag':
        if y < 15.4 and z < -6.0:          # gold base plate
            return GOLD(0.3 + lum)
        if side:
            # stripes along the curve: the magazine is a stack of tilted cubes, so use
            # the cube's own (unrotated) z, which runs front-to-back across each slice
            band = (local[2] + 9.0) % 1.6
            if 0.6 < band < 0.9 and lum > 0.12:
                return HEAT(0.2 + 0.7 * (1 - abs(band - 0.75) / 0.15))
        return fracture(part, normal, p, steel)

    if part == 'grip':
        return fracture(part, normal, p, GRIP(lum * 1.2))

    if part == 'stock':
        if 4.4 < z < 5.4 or (z > 15.5 and abs(y - 22.4) < 0.35) or (z > 15.5 and abs(y - 17.6) < 0.35):
            return GOLD(0.3 + lum)
        return fracture(part, normal, p, steel)

    if part in ('covah', 'handguard'):
        return fracture(part, normal, p, steel)

    return steel


PART_OF = {
    'muzzle_default': 'muzzle', 'barrel': 'barrel', 'A': 'barrel',
    'base2': 'handguard',
    'left_covah': 'covah', 'right_covah': 'covah', 'right_covah2': 'covah',
    'upper_rail2': 'rail', 'left_handguard_rail2': 'rail', 'right_handguard_rail2': 'rail',
    'lower_handguard_rail2': 'rail', 'upper_handguard_rail2': 'rail',
    'upper_receiver': 'receiver', 'cover': 'receiver', 'lower_receiver': 'receiver',
    'lever': 'lever', 'boled': 'boled',
    'mag_standard': 'mag', 'bone2': 'grip', 'stock': 'stock',
}


def part_for(bc):
    for b in bc:
        if b['name'] in PART_OF:
            return PART_OF[b['name']]
    return 'other'


def paint(g, bones, src):
    """Repaint every texel the model uses; texels it does not use keep their colour."""
    out = src.copy()
    H, W = src.shape[:2]
    done = np.zeros((H, W), bool)
    for name, bc, c, fn, o, eu, ev, (u0, v0, uw, vh) in geo.faces(g, bones):
        part = part_for(bc)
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
                local = o + s * eu + t * ev
                lum = (0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]) / 255.0
                col = style(part, n, geo.xf(local, c, bc), lum, local)
                if col is not None:
                    out[iv, iu, :3] = np.clip(col, 0, 255)
                done[iv, iu] = True
    return out.astype(np.uint8)


def side_view(g, bones, tex, scale, mirror=False):
    def col(n, f, x, y):
        c = tex[min(max(int(y), 0), tex.shape[0] - 1), min(max(int(x), 0), tex.shape[1] - 1)]
        return None if c[3] < 10 else c
    return Image.fromarray(geo.render(g, bones, col, scale=scale, mirror=mirror))


def slot_icon(g, bones, tex):
    """128x128 inventory icon, angled like Daffa's own: stock upper left, muzzle lower right."""
    im = side_view(g, bones, tex, 12, mirror=True).rotate(-28, resample=Image.NEAREST, expand=True)
    im = im.crop(im.getbbox())
    k = 120 / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BOX)
    icon = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    icon.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2))
    return icon


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    g = json.loads(jar.read(JAR_GEO))['minecraft:geometry'][0]
    bones = {b['name']: b for b in g['bones']}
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
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(d / f'corona_decree_{name}.png')
        print('previews in', d)


if __name__ == '__main__':
    main()
