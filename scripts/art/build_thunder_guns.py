"""Paint the textures and inventory icons of the Gunner's Ch6 lightning
dragonsteel guns:

- egsf:thunder_assault  (蒼雷天威 · 霆鳴): Daffa's Arsenal `scarhahaha` (SCAR-H)
- egsf:thunder_marksman (蒼雷天威 · 天罰): Daffa's Arsenal `wawan2000` (WA2000)

Both models are Daffa's Arsenal by DaffaTheOne (CC BY-NC 4.0). This repaints
their textures and writes them into our own TaCZ gun pack, tacz/egsf_armory.
Patterns are solid textures, as in build_corona_decree.py: each texel is
mapped back to the 3D point it covers, so neighbouring UV islands match.

Style (Project Maintainer, 2026-12-10, concept art by Gemini): storm-navy
steel, dragon scales with cyan edges on the stock and grip, violet-to-cyan
lightning. The assault rifle has many small branching bolts; the marksman
rifle has one main bolt along the barrel and cyan sight posts.

    python3 -I scripts/art/build_thunder_guns.py <daffas_arsenal-3.8.0.2.jar> [preview dir]

The jar is the one packwiz downloads (mods/daffasarsenal.pw.toml). Needs
Pillow and numpy.
"""
import io, json, math, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tacz_geo as geo
from build_corona_decree import hexc, ramp, fbm, surface_uv, side_view, slot_icon

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'tacz/egsf_armory/assets/egsf/textures/gun'
JAR_BASE = 'addon/daffas/assets/daffas_arsenal/'

STEEL = ramp(['#090B18', '#13162C', '#1B1F3B', '#2C3252', '#4A5170'])   # 暴風深藍
SILVER = ramp(['#262A34', '#4A505E', '#8E97A8', '#C9D0DC'])           # 龍鋼銀灰
CAMO = ramp(['#2A2E38', '#555B68', '#7C8392', '#A3A9B5'])             # 灰色槍托
BOLT = ramp(['#3A1E8C', '#7A4DFF', '#5CE1FF', '#F2FBFF'])             # 電光紫 -> 閃電青 -> 白熱
SCALE_EDGE = hexc('#5CE1FF')


def bolts(u, v, scale, seed, cut):
    """Thin branching lightning: 0 = none, up to 1 = bolt core (ridged noise)."""
    n = fbm(u * scale, v * scale * 1.7, seed)
    ridge = 1 - abs(2 * n - 1)
    return max(0.0, (ridge - cut) / (1 - cut))


def scales(u, v, size):
    """Fish scales on a surface: returns 0 (scale body) up to 1 (glowing edge).
    Rows overlap downward; the lowest row covering a point wins."""
    rowh = size * 0.62
    r0 = math.floor(v / rowh)
    for r in (r0 - 1, r0, r0 + 1, r0 + 2):
        off = size * 0.5 if r % 2 else 0.0
        k = round((u - off) / size)
        best = None
        for kk in (k - 1, k, k + 1):
            cu, cv = kk * size + off, r * rowh
            d = math.hypot(u - cu, (v - cv) * 1.1)
            if d < size * 0.62 and v <= cv + 1e-6:
                best = d
        if best is not None:
            edge = (best - size * 0.46) / (size * 0.16)
            return min(max(edge, 0.0), 1.0)
    return 0.0


def scaled(normal, p, lum, size, glow):
    u, v = surface_uv(normal, p)
    e = scales(u, v, size)
    base = STEEL(0.35 + lum * 0.9)
    if e > 0:
        return base * (1 - e * glow) + SCALE_EDGE * (e * glow)
    return base


def lit(normal, p, base, scale, seed, cut):
    u, v = surface_uv(normal, p)
    h = bolts(u, v, scale, seed, cut)
    return BOLT(0.15 + 0.85 * h) if h > 0 else base


# ---------------- 蒼雷天威 · 霆鳴 (SCAR-H) ----------------
SCAR_PART = {
    'stock_base2': 'stock', 'tiltor2': 'stock', 'stock_pipi2': 'stock', 'buttstock2': 'stock',
    'lower_receiver': 'lower', 'magazine2': 'mag', 'muzzle_default': 'muzzle', 'barrel2': 'barrel',
    'upper_receiver': 'upper', 'rails2': 'upper', 'lower_rail2': 'rail', 'mekanisma': 'upper',
    'front': 'sight', 'front2': 'sight', 'bone': 'sight', 'bone2': 'sight', 'selektah': 'metal', 'lefish': 'metal',
}


def scar_style(part, normal, p, lum, v):
    x, y, z = p
    side = abs(normal[0]) > 0.6
    steel = STEEL(0.3 + lum * 1.2)
    if part == 'stock':
        return scaled(normal, p, lum, v['scale_size'], v['scale_glow'])
    if part == 'lower':
        if z > 0.5 and y < 12.0:                         # pistol grip
            return scaled(normal, p, lum, v['scale_size'] * 0.8, v['scale_glow'])
        return lit(normal, p, steel, v['bolt_scale'], 11, v['bolt_cut'] + 0.04)
    if part == 'mag':
        if side and lum > 0.35:
            return SILVER(0.35 + lum * 0.4)               # ribs pick up the silver
        return STEEL(0.15 + lum * 0.9)
    if part in ('sight', 'metal'):
        return SILVER(0.2 + lum * 0.9)
    if part == 'rail':
        return SILVER(0.1 + lum * 0.8) if lum > 0.3 else steel
    if part == 'muzzle':
        return lit(normal, p, SILVER(0.15 + lum * 0.7), v['bolt_scale'] * 1.2, 29, v['bolt_cut'] - 0.04)
    if part in ('upper', 'barrel'):
        if part == 'upper' and y > 16.6 and lum > 0.3:   # top rail teeth stay silver
            return SILVER(0.2 + lum * 0.7)
        return lit(normal, p, steel, v['bolt_scale'], 7 if part == 'upper' else 19, v['bolt_cut'])
    return steel


# ---------------- 蒼雷天威 · 天罰 (WA2000) ----------------
def main_bolt(z, y, v):
    """Distance-based single bolt along the barrel: 0 = none, 1 = core."""
    if z > v['bolt_from']:
        return 0.0
    yc = 23.1 + 0.9 * (fbm(z * 0.32, 3.7, 41) - 0.5) * 2 + 0.25 * (fbm(z * 1.4, 9.1, 43) - 0.5) * 2
    d = abs(y - yc)
    w = v['bolt_width']
    if d > w:
        return 0.0
    return 1 - d / w


def wa_style(part, normal, p, lum, v):
    x, y, z = p
    side = abs(normal[0]) > 0.6
    steel = STEEL(0.3 + lum * 1.2)
    if part == 'sight':
        return BOLT(0.55 + 0.3 * lum) if lum > 0.25 else STEEL(0.4)
    if part in ('bolt', 'mekansi'):
        return SILVER(0.2 + lum * 0.8)
    if part == 'mag':
        return STEEL(0.15 + lum * 0.9)
    # part == 'main': split by position
    if z > 6.0:                                        # stock block
        if y > 23.6:
            return scaled(normal, p, lum, v['scale_size'], v['scale_glow'])
        if y < 21.0:
            return CAMO(0.15 + lum * 0.9)
        return steel
    if z > 2.5 and y < 20.5:                           # pistol grip
        return scaled(normal, p, lum, v['scale_size'] * 0.8, v['scale_glow'])
    if y > 25.3 and z < -5.0:                          # top rod
        return SILVER(0.15 + lum * 0.8)
    if z < -20.5:                                      # muzzle
        h = main_bolt(z, y, v) if side else 0
        return BOLT(0.2 + 0.8 * h) if h > 0 else SILVER(0.1 + lum * 0.6)
    if side:
        h = main_bolt(z, y, v)
        if h > 0:
            return BOLT(0.2 + 0.8 * h)
        u, vv = surface_uv(normal, p)                  # a few thin side branches
        b = bolts(u, vv, 0.7, 47, v['branch_cut'])
        if b > 0 and z < v['bolt_from'] and 21.5 < y < 24.8:
            return BOLT(0.1 + 0.6 * b)
    if y < 22.4 and z < -3.0:                          # lower tube: scales
        return scaled(normal, p, lum, v['scale_size'], v['scale_glow'])
    return steel


GUNS = {
    'thunder_assault': {
        'geo': 'gun/scarhahaha_geo', 'uv': 'gun/uv/scarhaha', 'style': scar_style,
        'part': lambda bc: next((SCAR_PART[b['name']] for b in bc if b['name'] in SCAR_PART), 'other'),
    },
    'thunder_marksman': {
        'geo': 'gun/wawan2000_geo', 'uv': 'gun/uv/wawan2000', 'style': wa_style,
        'part': lambda bc: next((n for n in [b['name'] for b in bc]
                                 if n in ('sight', 'bolt', 'mekansi', 'mag_standard')), 'main')
                           .replace('mag_standard', 'mag'),
    },
}

VARIANTS = {
    'A': {'scale_size': 2.6, 'scale_glow': 0.6, 'bolt_scale': 0.28, 'bolt_cut': 0.93,
          'bolt_from': -2.0, 'bolt_width': 0.32, 'branch_cut': 0.95},
    'B': {'scale_size': 2.1, 'scale_glow': 0.8, 'bolt_scale': 0.36, 'bolt_cut': 0.90,
          'bolt_from': 2.0, 'bolt_width': 0.42, 'branch_cut': 0.92},
}
CHOSEN = 'B'  # Project Maintainer, 2026-12-10


def paint(g, bones, src, gun, v):
    out = src.copy()
    H, W = src.shape[:2]
    done = np.zeros((H, W), bool)
    for name, bc, c, fn, o, eu, ev, (u0, v0, uw, vh) in geo.faces(g, bones):
        part = gun['part'](bc)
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
                lum = (0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]) / 255.0
                col = gun['style'](part, n, geo.xf(o + s * eu + t * ev, c, bc), lum, v)
                if col is not None:
                    out[iv, iu, :3] = np.clip(col, 0, 255)
                done[iv, iu] = True
    return out.astype(np.uint8)


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    preview = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    for gid, gun in GUNS.items():
        g = json.loads(jar.read(JAR_BASE + 'geo_models/' + gun['geo'] + '.json'))['minecraft:geometry'][0]
        bones = {b['name']: b for b in g['bones']}
        src = np.array(Image.open(io.BytesIO(jar.read(JAR_BASE + 'textures/' + gun['uv'] + '.png'))).convert('RGBA')).astype(float)
        for key in (VARIANTS if preview else [CHOSEN]):
            tex = paint(g, bones, src, gun, VARIANTS[key])
            if key == CHOSEN:
                (ASSETS / 'uv').mkdir(parents=True, exist_ok=True)
                (ASSETS / 'slot').mkdir(parents=True, exist_ok=True)
                Image.fromarray(tex).save(ASSETS / f'uv/{gid}.png')
                slot_icon(g, bones, tex).save(ASSETS / f'slot/{gid}.png')
                print('wrote', gid)
            if preview:
                preview.mkdir(parents=True, exist_ok=True)
                im = side_view(g, bones, tex, 10, True)
                im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(preview / f'{gid}_{key}.png')
    if preview:
        print('previews in', preview)


if __name__ == '__main__':
    main()
