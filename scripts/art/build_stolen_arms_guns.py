"""Paint the two guild guns of 失竊軍械 from their design sheets.

- egsf:mg3         Daffa's Arsenal `migraine3`, lava powered (the Prowler)
- egsf:dual_mac10  Daffa's Arsenal `uji`, soulfire (Tyros)

Both models are Daffa's Arsenal by DaffaTheOne (CC BY-NC 4.0). This repaints
their textures and writes them into our own TaCZ gun pack, tacz/egsf_armory.

Design: GPT sheets given by the Project Maintainer on 2026-12-14 (not in the
repo), drawn over a grey side view of each model, so the outlines match. The
paint is a projection: every texel is mapped back to the 3D point it covers
(tacz_geo.faces) and takes the sheet's colour at the same place in the side
view. Faces that do not look sideways sample a little inside the outline, where
the sheet has no dark line. Points that land on the sheet's background fall
back to a ramp by the original brightness.

The textures are 1024x1024, twice the original. The game reads UVs against the
texture_width the model declares (128 for the MAC10, whose original texture is
512), so any size works without touching the model; texel() does the same.

    python3 -I scripts/art/build_stolen_arms_guns.py <daffas_arsenal-3.8.0.2.jar> <mg3 sheet> <mac10 sheet> [preview dir]

Needs Pillow and numpy.
"""
import io, json, math, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tacz_geo as geo
from build_corona_decree import ramp

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'tacz/egsf_armory/assets/egsf/textures/gun'
JAR_BASE = 'addon/daffas/assets/daffas_arsenal/'


def under(bones, name, test):
    while name:
        if test(name):
            return True
        name = bones[name].get('parent')
    return False


# Parts outside the side view: the loose belt far away, muzzle flash quads, hands.
def mg3_hidden(bones, n):
    return under(bones, n, lambda b: b.startswith(('thefogis', 'subbass', 'bass', 'belt')) or b in ('onichan2', 'lefthand', 'righthand', 'on', 'geisha'))


def mac_hidden(bones, n):
    return under(bones, n, lambda b: 'bass' in b or 'bullet' in b or b in ('lefthand', 'righthand', 'eh'))


GUNS = {
    # art: the gun's outline on the sheet (left, top, right, bottom)
    'mg3': {'geo': 'gun/migraine3_geo', 'uv': 'gun/uv/migraine3', 'hidden': mg3_hidden, 'size': 1024, 'view': 24, 'art': (56, 171, 1509, 478),
            # the sheet is not drawn to scale everywhere: pull these parts onto their own
            # drawing. bone: (box on the sheet, also wrap the front and back with it)
            'fit': {'mag_standard': ((602, 251, 759, 478), True), 'stock': ((56, 197, 283, 400), False)}, 'shift': 6,
            'fallback': ramp(['#0E0F14', '#1E2029', '#33363F', '#565B68']), 'trim': ramp(['#4A2E14', '#A06C2C', '#E0A84C', '#FFE0A0'])},
    'dual_mac10': {'geo': 'gun/makten_geo', 'uv': 'gun/uv/makten', 'hidden': mac_hidden, 'size': 1024, 'view': 48, 'fit': {}, 'shift': 0, 'art': (67, 217, 1489, 815),
                   'fallback': ramp(['#0C0B10', '#1B1920', '#2D2A33', '#4C4752']), 'trim': ramp(['#3A373F', '#6C6670', '#A49CA2', '#D8D0D2'])},
}


def bounds(g, bones, hidden):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for name, bc, c, fn, o, eu, ev, _ in geo.faces(g, bones, True):
        if hidden(bones, name):
            continue
        for s in (0, 1):
            for t in (0, 1):
                p = geo.xf(np.array(o, float) + s * np.array(eu) + t * np.array(ev), c, bc)
                lo, hi = np.minimum(lo, p), np.maximum(hi, p)
    return lo, hi


def fit_boxes(g, bones, gun, lo, hi, kx, ky):
    """bone -> (its box in sheet pixels, its x range in the model, target box, wrap)."""
    out = {}
    for bone, (target, wrap) in gun['fit'].items():
        blo, bhi = bounds(g, bones, lambda b, n: n != bone)
        x0, y0 = gun['art'][:2]
        out[bone] = ((x0 + (hi[2] - bhi[2]) * kx, y0 + (hi[1] - bhi[1]) * ky, x0 + (hi[2] - blo[2]) * kx, y0 + (hi[1] - blo[1]) * ky),
                     (blo[0], bhi[0]), target, wrap)
    return out


def read_art(path):
    """(colours with the pixel noise taken out, mask of where the sheet has a gun)."""
    img = Image.open(path).convert('RGB')
    raw = np.array(img).astype(float)
    ground = (np.abs(raw - [61, 62, 71]) < [9, 9, 10]).all(axis=2)
    solid = np.array(Image.fromarray((~ground * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))) > 128
    return np.array(img.filter(ImageFilter.MedianFilter(3))).astype(float), solid


def texel(g, gun):
    """Pixels of the new texture for one UV unit of the model."""
    return gun['size'] // g['description']['texture_width']


def paint(g, bones, src, gun, art, solid):
    k = texel(g, gun)
    lo, hi = bounds(g, bones, gun['hidden'])
    x0, y0, x1, y1 = gun['art']
    kx, ky = (x1 - x0) / (hi[2] - lo[2]), (y1 - y0) / (hi[1] - lo[1])
    grow = gun['size'] // src.shape[0]
    fits = fit_boxes(g, bones, gun, lo, hi, kx, ky)
    src = src.repeat(grow, axis=0).repeat(grow, axis=1)
    H, W = src.shape[:2]
    out, done = src.copy(), np.zeros((H, W))
    light = src[:, :, :3] @ np.array([.299, .587, .114]) / 255
    for name, bc, c, fn, o, eu, ev, (u0, v0, uw, vh) in geo.faces(g, bones, True):
        o, eu, ev = np.array(o, float), np.array(eu, float), np.array(ev, float)
        a = geo.xf(o, c, bc)
        du, dv = geo.xf(o + eu, c, bc) - a, geo.xf(o + ev, c, bc) - a
        n = np.cross(du, dv)
        nl = np.linalg.norm(n)
        if nl == 0 or not uw or not vh:
            continue
        # point it out of the cube, whichever way the face is wound
        centre = geo.xf(np.array(c['origin'], float) + np.array(c['size'], float) / 2, c, bc)
        n = n / nl * (1 if np.dot(n, a + du / 2 + dv / 2 - centre) >= 0 else -1)
        side, far = abs(n[0]), gun['hidden'](bones, name)
        # a texel shared by several faces goes to the one that looks most sideways
        rank = 0.1 if far else 0.2 + side
        ua, ub = sorted((u0 * k, (u0 + uw) * k)); va, vb = sorted((v0 * k, (v0 + vh) * k))
        iu = np.arange(max(0, math.floor(ua)), min(W, math.ceil(ub)))
        iv = np.arange(max(0, math.floor(va)), min(H, math.ceil(vb)))
        if not len(iu) or not len(iv):
            continue
        iu, iv = np.meshgrid(iu, iv)
        take = (done[iv, iu] < rank) & (src[iv, iu, 3] >= 10)
        iu, iv = iu[take], iv[take]
        lum = light[iv, iu][:, None]
        colour = np.array([gun['trim'](l * 1.6) if far and l > 0.35 else gun['fallback'](l * 1.5) for l in lum[:, 0]]).reshape(-1, 3)
        if not far:
            s = np.clip(((iu + 0.5) / k - u0) / uw, 0, 1)[:, None]
            v = np.clip(((iv + 0.5) / k - v0) / vh, 0, 1)[:, None]
            p = a + s * du + v * dv
            if side < 0.6:                            # step in from the sheet's dark outline
                p = p - n * 0.45
            x, y = x0 + (hi[2] - p[:, 2]) * kx, y0 + (hi[1] - p[:, 1]) * ky
            if name in fits:
                (bx0, by0, bx1, by1), (wx0, wx1), (tx0, ty0, tx1, ty1), wrap = fits[name]
                across = (x - bx0) / (bx1 - bx0)
                if wrap and abs(n[2]) > 0.6:          # looks at the muzzle or the stock
                    across = (p[:, 0] - wx0) / (wx1 - wx0)
                x, y = tx0 + across * (tx1 - tx0), ty0 + (y - by0) / (by1 - by0) * (ty1 - ty0)
            else:
                y = y + gun['shift']
            x = np.clip(x, 0, art.shape[1] - 1).astype(int)
            y = np.clip(y, 0, art.shape[0] - 1).astype(int)
            hit = solid[y, x]
            shade = 1.0 if side >= 0.6 else 1.06 if n[1] > 0.5 else 0.8 if n[1] < -0.5 else 0.92
            # keep a hint of the model's own shading
            colour[hit] = (art[y, x] * (0.9 + 0.2 * np.minimum(1, lum * 2)) * shade)[hit]
        out[iv, iu, :3] = np.clip(colour, 0, 255)
        done[iv, iu] = rank
    return out.astype(np.uint8)


def view(g, bones, tex, k, scale, mirror):
    def col(n, f, x, y):
        c = tex[min(max(int(y * k), 0), tex.shape[0] - 1), min(max(int(x * k), 0), tex.shape[1] - 1)]
        return None if c[3] < 10 else c
    return Image.fromarray(geo.render(g, bones, col, scale=scale, mirror=mirror, true_sides=True))


def icon(im, pair):
    """slot_icon of build_corona_decree.py, from a finished side view."""
    im = im.rotate(-28, resample=Image.NEAREST, expand=True)
    im = im.crop(im.getbbox())
    r = 120 / max(im.size)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.BOX)
    if pair:                                          # the second gun, darker, behind the first
        back = Image.eval(im, lambda v: int(v * 0.62))
        back.putalpha(im.getchannel('A'))
        both = Image.new('RGBA', (im.width + 16, im.height + 30), (0, 0, 0, 0))
        both.alpha_composite(back, (16, 0))
        both.alpha_composite(im, (0, 30))
        r = 120 / max(both.size)
        im = both.resize((round(both.width * r), round(both.height * r)), Image.BOX)
    out = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    out.alpha_composite(im, ((128 - im.width) // 2, (128 - im.height) // 2))
    return out


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    preview = Path(sys.argv[4]) if len(sys.argv) > 4 else None
    for (gid, gun), sheet in zip(GUNS.items(), sys.argv[2:4]):
        g = json.loads(jar.read(JAR_BASE + 'geo_models/' + gun['geo'] + '.json'))['minecraft:geometry'][0]
        bones = {b['name']: b for b in g['bones']}
        src = np.array(Image.open(io.BytesIO(jar.read(JAR_BASE + 'textures/' + gun['uv'] + '.png'))).convert('RGBA')).astype(float)
        tex = paint(g, bones, src, gun, *read_art(sheet))
        Image.fromarray(tex).save(ASSETS / f'uv/{gid}.png', optimize=True)
        # one of the pair is enough for the pictures
        other = lambda n: gid == 'dual_mac10' and under(bones, n, lambda x: x in ('ma_ca_dom_dom2', 'magazine3'))
        shown = {n: ({**b, 'cubes': []} if gun['hidden'](bones, n) or other(n) else b) for n, b in bones.items()}
        right = view(g, shown, tex, texel(g, gun), gun['view'], True)
        icon(right, gid == 'dual_mac10').save(ASSETS / f'slot/{gid}.png')
        print('wrote', gid, tex.shape[:2])
        if preview:
            right.save(preview / f'{gid}_right.png')
            view(g, shown, tex, texel(g, gun), gun['view'], False).save(preview / f'{gid}_left.png')


if __name__ == '__main__':
    main()
