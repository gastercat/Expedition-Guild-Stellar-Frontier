"""Builds the worn model, its texture and the icons of 曜星龍魂鎧甲 (Ch6 armor).

Usage, from the repo root:
  python3 scripts/art/build_dragon_soul_armor.py <icon sheet> [preview dir]

Design: two GPT concept sheets from the Project Maintainer, 2026-12-13: the
four item icons and the armor worn from four sides. Three dragons in one set:
ice on the wearer's right, fire on the left, lightning in the gold lines, and
the guild's violet star where they meet.
- Icons: the sheet is close to a real pixel grid (about 12 x 13 px a cell), so
  they are sampled cell by cell from it, 48x48.
- Worn model: drawn here at 2 texels a unit with geo_armor.py. Most faces are
  written as their left half; the right half is mirrored and swaps ice for
  fire.
"""
import os, sys
from collections import deque
import numpy as np
from PIL import Image
from geo_armor import Armor, FACES, face_size

ICONS = 'kubejs/assets/egsf/textures/item'
GEO = 'kubejs/assets/lrarmor/geo/item/armor/dragon_soul.geo.json'
TEXTURE = 'kubejs/assets/lrarmor/textures/item/armor/dragon_soul.png'

PALETTE = {
    ' ': None,
    'k': '#0E0B1C', 'd': '#1B1733', 'n': '#2A2449', 'm': '#40376F',                    # night steel
    's': '#6C679E', 'S': '#A5A1D1', 'L': '#D9D7F5', 'W': '#FFFFFF',                    # silver
    'g': '#8E5230', 'G': '#E0A04A', 'Y': '#FFE08A',                                    # gold
    'p': '#4B2BA4', 'P': '#8450EC', 'V': '#C4A2FF',                                    # star violet
    'i': '#1A4FB8', 'I': '#3BA2FA', 'C': '#97E7FF', 'c': '#E4FAFF',                    # ice
    'r': '#A32410', 'R': '#EC5420', 'O': '#FF9A30', 'F': '#FFDF70', 'f': '#FFF6C4',    # fire
}
ICE_TO_FIRE = str.maketrans({'i': 'r', 'I': 'O', 'C': 'F', 'c': 'f'})
DARKER = {'W': 'L', 'L': 'S', 'S': 's', 's': 'm', 'm': 'n', 'n': 'd', 'd': 'k', 'Y': 'G', 'G': 'g', 'V': 'P', 'P': 'p',
          'p': 'n', 'c': 'C', 'C': 'I', 'I': 'i', 'f': 'F', 'F': 'O', 'O': 'R', 'R': 'r'}


def pixels(rows):
    out = np.zeros((len(rows), len(rows[0]), 4), np.uint8)
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), row
        for x, ch in enumerate(row):
            if PALETTE[ch]:
                h = PALETTE[ch]
                out[y, x] = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
    return out


def flip(rows, fire=True):
    rows = [r[::-1] for r in rows]
    return [r.translate(ICE_TO_FIRE) for r in rows] if fire else rows


def both(half, fire=True):
    """A whole face from its left half."""
    return [a + b for a, b in zip(half, flip(half, fire))]


def bands(colours, width):
    """Horizontal bands, a step darker towards both edges."""
    if width < 3:
        return [c * width for c in colours]
    return [DARKER.get(c, c) + c * (width - 2) + DARKER.get(c, c) for c in colours]


def plate(size, colours, top='m', under='k', **faces):
    """A whole box: bands around it (colours, one per texel row), a plain top
    and bottom, and the faces given by name on top of that."""
    paint = {}
    for face in FACES:
        w, h = face_size(size, face)
        if face in faces:
            rows = faces[face]
        elif face == 'up':
            rows = bands([DARKER.get(top, top)] + [top] * (h - 2) + [DARKER.get(top, top)], w) if h > 2 else [top * w] * h
        elif face == 'down':
            rows = [under * w] * h
        else:
            rows = bands(colours, w)
        if rows is not None:
            paint[face] = pixels(rows)
    return paint


FLAME = [
    '        C   ',
    '       CI   ',
    '      CCI   ',
    '  C   CIi   ',
    '  CI ICIi   ',
    ' ICI ICCIi  ',
    ' ICCIicCCI  ',
    'iCcCIICcCIi ',
    'iCcCCICccCI ',
    ' iCcCCICcCIi',
    ' iICcCCCcCCI',
    '  iICccCcCCI',
    '   iICCccCIi',
    '    iICCCCI ',
    '     iICCIi ',
    '      iiIi  ',
]
SMALL_FLAME = [
    '    C ',
    '   CI ',
    ' C CIi',
    ' CICCI',
    'iCcCCI',
    'iCcCCi',
    ' iCcCI',
    ' iICCi',
    '  iIi ',
    '   i  ',
]
BOLT = [
    'Y     ',
    'YY  Y ',
    ' YG YY',
    ' GYYGY',
    '  YG  ',
    ' YY   ',
    ' YG   ',
    'YY    ',
    'G     ',
    'Y     ',
]


def flame(armor, bone, art, origin, yaw, fire, roll=0):
    """A cut-out flame on one thin plane, seen from both sides."""
    rows = flip(art) if fire else art
    w, h = len(rows[0]) / 2, len(rows) / 2
    x, y, z = origin
    if fire:
        x, yaw, roll = -x - w, -yaw, -roll
    armor.box(bone, (x, y, z), (w, h, 0), {'north': pixels(rows)}, pivot=(x if fire else x + w, y, z), rotation=(0, yaw, roll))


# ---- the pieces -----------------------------------------------------------
CROWN_FRONT = [
    'kddnnnnmm',
    'dnnnmmmms',
    'dnIinmmms',
    'dICInnmmm',
    'nICCInnmm',
    'iICIInnnm',
    'kiIinnndd',
    'sSsssnndd',
    'GYGGGggkk',
]
EMBLEM = [
    '  kS',
    '  SL',
    ' kSL',
    ' SLL',
    ' GYY',
    'GYpV',
    'YppW',
    'YVWW',
    'YppW',
    'GYpV',
    ' GYp',
    '  GY',
    '   G',
]
CHEEK = [   # the wearer's right cheek guard, front edge on the right
    'nnnnmmssSS',
    'dnnnmsSLLS',
    'kdnPPpsSLG',
    ' kdpPVPsSY',
    '  kdpPVPsG',
    '   kdpPPsY',
    '    kdppSG',
    '     kddsG',
]
HEAD_SIDE = [   # back edge on the left
    'kddnnnmmmmmnnnnnddd',
    'dnnnmmmmssmmmmnnnnd',
    'dnnmmsSSLLSSsmmnIid',
    'nnmsSLSssssSLSsICIi',
    'nnsSssmmmmmmssSLCCI',
    'nmsmmnnnnnnnnmmsLCI',
    'dnnnnnnnnnnnnnnnSLs',
    'sssssssssssssssssSL',
    'GGYGGGGGYGGGGYGGGYY',
]
HEAD_BACK = [
    'kdnnnmmmm',
    'dnnmmmmms',
    'dnmmsssSS',
    'nnmsSSSLL',
    'nmsSsssss',
    'nnsmmmmmm',
    'dnnnnnnnn',
    'sssssssss',
    'GGGYGGGGY',
]
NAPE = ['nnnnmmmms', 'dnnnnmmmm', 'dnnnnnmms', 'kdnnnnnms', 'kddnnnnnS', 'kGGGggggG']
CHEST = [
    'kdnnmsSkk',
    'dnnnmSLsk',
    'dnnmmmSLs',
    'dICnmmsSL',
    'iCcInnpsS',
    'dICcInpPV',
    'dnICCspVW',
    'ddnICsPVW',
    'kdnniSpVW',
    'kddnnsSpP',
    'kkddnnsSp',
    'kgkddnnsS',
    'kGgkddnns',
    'ddGgkdnnd',
    'dddGkdnII',
    'dnddkdnnn',
    'dnnddknII',
    'ddnSkdnnn',
    'ddSLskddd',
    'kpPSLsddk',
    'kPVPSsddd',
    'kiPPpkddm',
    'iIiPpkdmm',
    'kkiipkkdd',
]
BACK = [
    'kdnnmmsSL',
    'dGnnmmmsS',
    'dYGnnmmms',
    'dnYGnnmmm',
    'dnnYGnnpp',
    'dnnnYGpPV',
    'dInnnYpVW',
    'dCInnnYPV',
    'dICInnnYp',
    'ddICnnndG',
    'kddnnnnds',
    'kdnnnnnds',
    'ddnnnnnds',
    'dInnnnnds',
    'dIInnnnds',
    'ddInnnsds',
    'dpnnnsSsd',
    'dPpnnnsSs',
    'kdPpnnnsS',
    'kddPpPpPp',
    'kdddpPVPV',
    'ddnnnpPpP',
    'ddnnnnnnn',
    'kkddddddd',
]
PAULDRON_OUT = [   # outward side of the right pauldron
    'kdnnSLLSnndk',
    'dnsSLCCLSsnd',
    'nsSLIccILSsn',
    'sSLIICCIILSs',
    'SLnIIiiIInLS',
    'sSnniVVinnSs',
    'nsSnnVVnnSsn',
    'GnsSSSSSSsnG',
    'YGGYGGGGYGGY',
]
PAULDRON_FRONT = [
    ' kdnnmmssSS',
    'kdnIInmsSLL',
    'dnICcInmsSL',
    'nICccCInnsS',
    'dnICCIInnms',
    'kdnIIinnnnm',
    'sssnnnnnnnd',
    'SLLSSssssss',
    'GYGGYGGGYGG',
]
BRACER_FRONT = [
    'sSLLSSss',
    'SLssssSs',
    'dnnmmnnd',
    'InnpPnnd',
    'CInPVPnn',
    'ICnpPpnd',
    'iInnpnnd',
    'GYGgnnnd',
    'dnYGGnnd',
    'SSSSLLSS',
    'ssssssss',
]
BRACER_OUT = [
    'SLLSSSSLLS',
    'ssSLLLLSss',
    'dnnmIImnnd',
    'dIimCCmiId',
    'iCIICcIICi',
    'dICCccCCId',
    'ndICWWCIdn',
    'GYniCCinYG',
    'ngYGIIGYgn',
    'SSSSLLSSSS',
    'sssSSSSsss',
]
LEG_FRONT = [
    'kdnnmsSLL',
    'dsSnmSVWW',
    'dSLsnSPVW',
    'dISsddsSL',
    'CIiGdddkk',
    'ICiGYdnnd',
    'iCIgGdnnd',
    'kIidgPnnd',
    'kidnnPpnd',
    'ddnnmPpnd',
    'dnnmnPpnd',
    'dnnnnPpnd',
    'idnnnVpdd',
    'IidnnPpdd',
    'CIinGPddd',
    'ICIGYGddd',
    'CIGYkgGdd',
    'iIYknngGd',
]
LEG_OUT = [
    'kdnnmmnndk',
    'dnsSSSSsnd',
    'nsSLLLLSsn',
    'dnsSICSsnd',
    'dnnICcInnd',
    'dniIcCIind',
    'dnICcCIind',
    'dniICcCInd',
    'ddniICIidd',
    'dnnniIinnd',
    'GnnnnInnnG',
    'YGnnnnnnGY',
    'nYGnnnnGYn',
    'dnYGnnGYnd',
    'ddnYGGYndd',
    'dInnYYnnId',
    'CIinnnniIC',
    'ICIinniICI',
]
BOOT_FRONT = [
    'knICmmnnk',
    'kICnpmmnk',
    'knCmpPnGk',
    'SLknppnYG',
    'sSLkddnGk',
    'dsSLsdddd',
    'kkGSSGkkk',
    'dGYICgGdd',
]
BOOT_OUT = [
    'kdnICInnndk',
    'dnICcCInnnd',
    'dnniCCInnnd',
    'SsnniIinnsS',
    'sLSsnnnsSLs',
    'dsSLSSSLSsd',
    'kGgsSSSsgGk',
    'dnYGggggYnd',
]


def build_armor():
    armor = Armor('geometry.egsf.dragon_soul', 128)

    # helmet
    size = (9.5, 4.5, 9.5)
    front = [half + half[-1] + other for half, other in zip(CROWN_FRONT, flip(CROWN_FRONT))]
    back = [half + half[-1] + other for half, other in zip(HEAD_BACK, flip(HEAD_BACK, False))]
    armor.box('armorHead', (-4.75, 28.5, -4.75), size, plate(size, 'n' * 9, north=front, south=back, east=HEAD_SIDE, west=flip(HEAD_SIDE), down=None))
    size = (4, 6.5, .5)
    armor.box('armorHead', (-2, 27, -5.25), size, {'north': pixels(both(EMBLEM, False)), 'south': pixels(flip(both(EMBLEM, False), False))})
    size = (2, 1.5, 7)
    armor.box('armorHead', (-1, 33, -4.5), size, plate(size, 'LSs', top='L', down=None))
    size = (1, 1, 4)
    armor.box('armorHead', (-.5, 34.5, -3.5), size, plate(size, 'LS', top='L', down=None))
    for fire in (False, True):
        size = (.5, 4, 5)
        x = -5.25 if not fire else 4.75
        armor.box('armorHead', (x, 24.5, -5), size, plate(size, 'SssmmmmG', top='S', under='G',
                  **{'east' if not fire else 'west': CHEEK if not fire else flip(CHEEK), 'west' if not fire else 'east': flip(CHEEK, False) if not fire else CHEEK}))
        # the horn, from the temple up and back in at the tip
        for hx, hy, hz, hw, hh, hd, colour in ((-6.25, 30, -3, 2, 2, 2.5, 's'), (-7.25, 31.5, -2.75, 2, 2, 2, 'S'), (-7.75, 33.25, -2.5, 1.5, 2.5, 1.5, 'S'),
                                               (-7.25, 35.5, -2.5, 1.5, 1, 1.5, 'L'), (-6.25, 36, -2.25, 1.5, 1, 1, 'L')):
            size = (hw, hh, hd)
            armor.box('armorHead', (hx if not fire else -hx - hw, hy, hz), size,
                      plate(size, colour * (round(hh * 2) - 1) + DARKER[colour], top='L', under='s'))
        flame(armor, 'armorHead', FLAME, (-11, 27.5, -1.5), 25, fire)
        flame(armor, 'armorHead', SMALL_FLAME, (-7.5, 27, 1.5), 60, fire)
    size = (9.5, 3, 5)
    nape = [a + a[-1] + b for a, b in zip(NAPE, flip(NAPE, False))]
    armor.box('armorHead', (-4.75, 25.5, -.25), size, plate(size, 'nnnddG', north=None, up=None, down=None, south=nape))

    # chestplate
    size = (9, 12, 5)
    armor.box('armorBody', (-4.5, 12, -2.5), size, plate(size, 'msnnnnnnnnnnnnGnnnnSspnk', north=both(CHEST), south=both(BACK)))
    size = (5, 3, .5)
    breast = ['  SSWWSS  ', ' SLpVVpLS ', 'SLpVWWVpLS', 'SVWWWWWWVS', ' SLpVVpLS ', '  SSWWSS  ']
    armor.box('armorBody', (-2.5, 19, -3), size, {'north': pixels(breast), 'south': pixels(flip(breast, False))})
    for fire in (False, True):
        # the collar wings
        for wx, wy, ww, wh, colour in ((-4.5, 22.5, 1.5, 2, 'S'), (-5.25, 24, 1.5, 1.5, 'L')):
            size = (ww, wh, 1)
            armor.box('armorBody', (wx if not fire else -wx - ww, wy, -3.25), size, plate(size, colour * (round(wh * 2) - 1) + 's', top='L', under='s'))

        arm = 'armorLeftArm' if fire else 'armorRightArm'
        put = (lambda x, w: -x - w) if fire else (lambda x, w: x)
        out, inner = ('west', 'east') if fire else ('east', 'west')
        turn = (lambda r: flip(r)) if fire else (lambda r: r)
        size = (5.5, 4.5, 6)
        armor.box(arm, (put(-9.25, 5.5), 20.5, -3), size, plate(size, 'nnnnnnsSG', top='m',
                  **{'north': turn(PAULDRON_FRONT), 'south': turn(flip(PAULDRON_FRONT, False)), out: turn(PAULDRON_OUT)}))
        size = (2, 1.5, 4)
        armor.box(arm, (put(-9.75, 2), 24.5, -2), size, plate(size, 'LSs', top='L', under='s'))
        size = (4.5, 3, 4.5)
        armor.box(arm, (put(-8.25, 4.5), 17.5, -2.25), size, plate(size, 'ddnnnd', top='d'))
        size = (4, 5.5, 5)
        armor.box(arm, (put(-8.5, 4), 12.25, -2.5), size, plate(size, 'SsnnnnnGnSs', top='s',
                  **{'north': turn(BRACER_FRONT), 'south': turn(flip(BRACER_FRONT, False)), out: turn(BRACER_OUT)}))
        flame(armor, arm, FLAME, (-14.75, 20, .5), 30, fire)
        flame(armor, arm, SMALL_FLAME, (-11.25, 14, 1), 35, fire)

        # leggings
        leg = 'armorLeftLeg' if fire else 'armorRightLeg'
        size = (4.5, 9, 5)
        armor.box(leg, (put(-4.5, 4.5), 3.5, -2.5), size, plate(size, 'msSsnnnnnnGYGnnnnn', top='d',
                  **{'north': turn(LEG_FRONT), 'south': turn(flip(LEG_FRONT, False)), out: turn(LEG_OUT)}))
        size = (1, 4, 4)
        guard = ['dsSSSSsd', 'sSLLLLSs', 'SLPVVPLS', 'SLpPPpLS', 'sSLppLSs', 'dsSLLSsd', 'kdsSSsdk', ' GYYYYG ']
        armor.box(leg, (put(-5.25, 1), 7.5, -2), size, plate(size, 'SSsssssG', top='S', **{out: turn(guard), inner: None}))
        flame(armor, leg, SMALL_FLAME, (-7.75, 8, 1.5), 40, fire)

        # boots
        boot = 'armorLeftBoot' if fire else 'armorRightBoot'
        size = (4.5, 4, 5.5)
        armor.box(boot, (put(-4.5, 4.5), 2, -2.75), size, plate(size, 'nnnsSsGn', top='d',
                  **{'north': turn(BOOT_FRONT), 'south': turn(flip(BOOT_FRONT, False)), out: turn(BOOT_OUT)}))
        size = (4.5, 2, 7)
        toe = ['nICcInGYG', 'ICInnnnGY', 'SLLLLLSSS', 'sSSSSssss']
        side = ['nnnnnnniICcCIn', 'dnnnnnnniICCIG', 'ssSSSSSSLLLLLS', 'mmsssssssSSSSs']
        top = ['nnnnnnnnn'] * 8 + ['nnniInnnn', 'nniICInnn', 'niICcCInn', 'iICcCIinG', 'ICcCInnGY', 'nICInnGYG']
        armor.box(boot, (put(-4.5, 4.5), 0, -4.25), size, plate(size, 'nnSs', **{'north': turn(toe), 'up': turn(top), out: turn(side), inner: flip(side, False) if not fire else flip(turn(side), False)}))
        # the ankle wing
        for ax, ay, az, aw, ah, ad, colour in ((-5.25, 4, -1, 1, 2, 3, 'S'), (-5.75, 5.5, .5, 1, 2, 2.5, 'L')):
            size = (aw, ah, ad)
            armor.box(boot, (put(ax, aw), ay, az), size, plate(size, colour * 3 + 's', top='L', under='s'))
        flame(armor, boot, SMALL_FLAME, (-8.25, 3, 2), 50, fire)
    return armor


# ---- icons ----------------------------------------------------------------
REGIONS = {'helmet': (190, 40, 730, 500), 'chestplate': (780, 40, 1340, 500),
           'leggings': (280, 515, 720, 985), 'boots': (780, 560, 1300, 985)}


def grid(edges, guess):
    """Cell size and offset of the sheet's grid from its edge strengths."""
    edges = np.maximum(edges - np.percentile(edges, 60), 0)
    i = np.arange(len(edges))
    best = max(((abs(z), p, np.angle(z)) for p in np.arange(guess - .5, guess + .5, .01)
                for z in [(edges * np.exp(2j * np.pi * i / p)).sum()]))
    return best[1], best[2] / (2 * np.pi) * best[1] % best[1]


def groups(mask, diagonal):
    seen, steps = np.zeros_like(mask), [(0, 1), (1, 0), (0, -1), (-1, 0)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if diagonal else [])
    for start in zip(*np.nonzero(mask)):
        if seen[start]:
            continue
        seen[start], todo, found = True, deque([start]), []
        while todo:
            y, x = todo.popleft()
            found.append((y, x))
            for dy, dx in steps:
                p = (y + dy, x + dx)
                if 0 <= p[0] < mask.shape[0] and 0 <= p[1] < mask.shape[1] and mask[p] and not seen[p]:
                    seen[p] = True
                    todo.append(p)
        yield found


def icon(sheet, region):
    x0, y0, x1, y1 = region
    part = sheet[y0:y1, x0:x1].astype(int)
    px, ox = grid(np.abs(np.diff(part, axis=1)).sum((0, 2)).astype(float), 11.94)
    py, oy = grid(np.abs(np.diff(part, axis=0)).sum((1, 2)).astype(float), 13.06)
    nx, ny = int((x1 - x0 - ox) / px), int((y1 - y0 - oy) / py)
    cells = np.zeros((ny, nx, 3), int)
    for j in range(ny):
        for i in range(nx):
            X, Y = ox + 1 + i * px, oy + 1 + j * py
            cells[j, i] = np.median(part[int(Y + py * .25):int(Y + py * .75) + 1, int(X + px * .25):int(X + px * .75) + 1].reshape(-1, 3), axis=0)
    # the background is a dim blue that runs in from the border
    dim = (cells.max(2) < 118) & (cells @ np.array([.3, .59, .11]) > 24)
    solid = np.ones_like(dim)
    for found in groups(dim, False):
        if len(found) > 12 and any(y in (0, ny - 1) or x in (0, nx - 1) for y, x in found):
            for p in found:
                solid[p] = False
    for found in list(groups(solid, True)):
        if len(found) < 40:
            for p in found:
                solid[p] = False
    ys, xs = np.nonzero(solid)
    cells, solid = cells[ys.min():ys.max() + 1, xs.min():xs.max() + 1], solid[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = solid.shape
    out = np.zeros((48, 48, 4), np.uint8)
    top, left = (48 - h) // 2, (48 - w) // 2
    out[top:top + h, left:left + w][solid] = np.dstack([cells, np.full((h, w), 255)])[solid]
    # one dark outline around everything, like the rest of the guild's icons
    a = out[..., 3] > 0
    edge = np.zeros_like(a)
    edge[1:] |= a[:-1]; edge[:-1] |= a[1:]; edge[:, 1:] |= a[:, :-1]; edge[:, :-1] |= a[:, 1:]
    out[edge & ~a] = (0x0E, 0x0B, 0x1C, 255)
    for hole in groups(out[..., 3] == 0, False):
        if len(hole) < 8:
            for p in hole:
                out[p] = (0x0E, 0x0B, 0x1C, 255)
    return Image.fromarray(out)


def main():
    sheet = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
    preview = sys.argv[2] if len(sys.argv) > 2 else None
    icons = {slot: icon(sheet, region) for slot, region in REGIONS.items()}
    for slot, im in icons.items():
        im.save(os.path.join(ICONS, f'dragon_soul_{slot}.png'))
    armor = build_armor()
    for path in (GEO, TEXTURE):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    print(armor.save(GEO, TEXTURE), 'cubes')
    if preview:
        os.makedirs(preview, exist_ok=True)
        row = Image.new('RGBA', (4 * 384, 400), (139, 139, 139, 255))
        for i, im in enumerate(icons.values()):
            row.alpha_composite(im.resize((384, 384), Image.NEAREST), (i * 384, 8))
        row.save(os.path.join(preview, 'icons.png'))
        views = [armor.render(yaw, pitch) for yaw, pitch in ((0, 0), (-35, 15), (90, 0), (180, 0))]
        w, h = views[0].size
        page = Image.new('RGBA', (w * len(views), h), (52, 54, 78, 255))
        for i, view in enumerate(views):
            page.alpha_composite(view, (i * w, 0))
        page.save(os.path.join(preview, 'worn.png'))


if __name__ == '__main__':
    main()
