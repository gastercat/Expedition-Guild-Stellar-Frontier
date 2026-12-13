"""Draws the 32x32 textures for the 公會書架印記 (guild shelf seals).

Usage, from the repo root:
  python3 -I scripts/art/build_shelf_seals.py [preview dir]

Design: GPT concept sheet from the Project Maintainer (first 2026-12-11, sent
again 2026-12-13 with the request to leave 16x16 behind). Every seal has the
same silhouette: a hand-pressed blob of wax with a thick rim, a sunken field,
the guild's four-pointed star and two ribbons below. The palette and the marks
in the field tell them apart. The sheet is not a true pixel grid (a cell is
about 10 px wide and 11 px high), so the seals are drawn here from its shapes
and colours instead of being sampled from it.

  shelf_seal_tidefire     熔潮印記  red / blue split wax, flames and waves     (Ch3)
  shelf_seal_blazecrystal 熾晶印記  orange wax, cyan crystal in the star      (Ch4)
  shelf_seal_abyss        深淵印記  navy wax, sculk-cyan echo arcs            (Ch5)
  shelf_seal_end          終界印記  violet wax, end-stone streaks, ender eye  (postgame)
"""
import math, os, sys
from PIL import Image

OUT_DIR = 'kubejs/assets/egsf/textures/item'
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None

SIZE = 32
CX, CY = 15, 12        # centre pixel of the seal and the star


def rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


def wax_radius(angle):
    """The wax edge: a circle pressed by hand, so it bulges a little."""
    return 11.6 + 0.22 * math.sin(3 * angle + 0.6) + 0.28 * math.sin(7 * angle + 2.0)


# Wax ramps, light to dark: shine, lit, body, shade, deep (the step down into
# the field), field, field shade.
RED = [rgb(c) for c in ('#FF7A6E', '#E8404A', '#C01E34', '#8E1228', '#5C0A1C', '#6E1222', '#560C1A')]
BLUE = [rgb(c) for c in ('#A8E4FF', '#4A9CF0', '#1E66C8', '#144894', '#0A2450', '#10244E', '#0B1A3C')]
ORANGE = [rgb(c) for c in ('#FFE87A', '#FFC03A', '#FA960E', '#D06A06', '#8A4004', '#D0700E', '#B45A08')]
NAVY = [rgb(c) for c in ('#6AA4E8', '#4A4E9A', '#30346E', '#22244E', '#0C0E22', '#101A34', '#0A1226')]
VIOLET = [rgb(c) for c in ('#ECA8FF', '#AC5CE4', '#8438C0', '#622894', '#341254', '#482672', '#3A1C5E')]

STAR = {'#': rgb('#FFFFFF'), '+': rgb('#C6E4FF'), '.': rgb('#86AEE0')}
CRYSTAL = {'#': rgb('#FFFFFF'), '+': rgb('#E4F2FF'), '.': rgb('#A8CCE8'),
           'a': rgb('#8CF4FF'), 'b': rgb('#28B8E4'), 'c': rgb('#1274AC')}

# 13 x 15, centred on (CX, CY).
STAR_MAP = [
    '      .      ',
    '      +      ',
    '      +      ',
    '      #      ',
    '     .#.     ',
    '     +#+     ',
    '    +###+    ',
    ' .+#######+. ',
    '    +###+    ',
    '     +#+     ',
    '     .#.     ',
    '      #      ',
    '      +      ',
    '      +      ',
    '      .      ',
]
CRYSTAL_MAP = [
    '      +      ',
    '      #      ',
    '      #      ',
    '     +#+     ',
    '     #a#     ',
    '    #aab#    ',
    '    aaabb    ',
    ' +##aa#bc##+ ',
    '    abbbc    ',
    '    #bbc#    ',
    '     #c#     ',
    '     +#+     ',
    '      #      ',
    '      #      ',
    '      +      ',
]

# Marks in the field, relative to (CX, CY).
F1, F2, F3 = rgb('#FFD04A'), rgb('#FF9420'), rgb('#E8500E')
W1, W2 = rgb('#FFFFFF'), rgb('#8CD4FF')
C1, C2 = rgb('#B4FAFF'), rgb('#4CCCE8')
S1, S2 = rgb('#54E8DC'), rgb('#2494A4')
E1, E2, E3, E4 = rgb('#FFF0B8'), rgb('#DCC07C'), rgb('#62E4A8'), rgb('#0C1C1C')


def gem(x, y):
    return [(x, y - 1, C1), (x - 1, y, C1), (x, y, rgb('#FFFFFF')), (x + 1, y, C2), (x, y + 1, C2)]


def echo_arcs():
    """Two broken rings around the star, one quarter mirrored four times."""
    quarter = [(2, 7, S1), (3, 7, S1), (5, 6, S1), (6, 5, S1), (7, 3, S1), (7, 2, S1),
               (2, 5, S2), (3, 5, S2), (4, 4, S1), (5, 3, S2), (5, 2, S2)]
    return [(sx * x, sy * y, c) for x, y, c in quarter for sx in (1, -1) for sy in (1, -1)]


MARKS = {
    'tidefire': [
        # upper and lower flame on the red side
        (-4, -6, F2), (-5, -5, F2), (-4, -5, F3), (-5, -4, F1), (-4, -4, F2), (-4, -3, F1), (-3, -3, F2), (-7, -3, F3),
        (-6, -2, F2), (-5, -2, F1), (-4, -2, F2),
        (-6, 2, F3), (-6, 3, F2), (-5, 3, F3), (-3, 3, F3), (-6, 4, F1), (-5, 4, F1), (-3, 4, F2),
        (-5, 5, F2), (-4, 5, F1), (-3, 5, F1), (-4, 6, F2), (-3, 6, F2),
        # crest and curl of the waves on the blue side
        (2, -5, W2), (3, -5, W1), (4, -5, W1), (5, -4, W1), (4, -4, W2), (6, -3, W1), (6, -2, W2),
        (4, 2, W1), (5, 2, W1), (6, 2, W2), (3, 3, W1), (7, 3, W1), (3, 4, W2), (4, 4, W1), (5, 4, W1), (7, 4, W2),
        (6, 5, W1), (5, 6, W1), (4, 6, W2), (3, 7, W2),
    ],
    'blazecrystal': gem(-4, -4) + gem(4, -4) + gem(-4, 4) + gem(4, 4),
    'abyss': echo_arcs(),
    'end': [
        (-3, -5, E1), (-5, -3, E2), (-5, 3, E1), (-3, 5, E2), (3, -5, E1), (3, 5, E1),
    ],
}
# Drawn over the star: the eye of ender at the edge of the field.
EYE = [
    ' ee ',
    'eGDe',
    'eGDe',
    'eGDe',
    ' ss ',
]

# Streaks on the rim: (from angle, to angle, light, dark), degrees, 0 = right,
# 90 = down.
STREAKS = {
    'abyss': [(-62, -8, rgb('#58E0DC'), rgb('#2494A4')), (118, 178, rgb('#48CCD0'), rgb('#1E8494'))],
    'end': [(-58, -22, rgb('#FFF0B8'), rgb('#D8B878')), (124, 168, rgb('#FFE8A8'), rgb('#C8A468')),
            (34, 54, rgb('#E8CC90'), rgb('#B89460'))],
}

# The right ribbon; the left one is its mirror image around CX.
# o outline, l light edge, b body, d shade under the wax.
RIBBON = [
    'oddddo    ',
    'olbbbdo   ',
    'olbbbblo  ',
    ' olbbbblo ',
    ' olbblbblo',
    ' olblollbo',
    '  ollo olo',
    '  olo   oo',
    '   o      ',
]
RIBBON_AT = (17, 23)

SEALS = {
    'shelf_seal_tidefire': {
        'key': 'tidefire', 'left': RED, 'right': BLUE, 'outline': (rgb('#2A0610'), rgb('#06122A')),
        'ribbons': ([rgb(c) for c in ('#FFA040', '#C0203A', '#701020')], [rgb(c) for c in ('#8CDCFF', '#1E60B8', '#103468')]),
    },
    'shelf_seal_blazecrystal': {
        'key': 'blazecrystal', 'left': ORANGE, 'right': ORANGE, 'outline': (rgb('#3A1C04'),) * 2,
        'ribbons': ([rgb(c) for c in ('#A4ECFF', '#2E86BC', '#16486E')],) * 2, 'ribbon_outline': rgb('#081A2A'),
    },
    'shelf_seal_abyss': {
        'key': 'abyss', 'left': NAVY, 'right': NAVY, 'outline': (rgb('#060612'),) * 2,
        'ribbons': ([rgb(c) for c in ('#C07CFF', '#56289A', '#2E1458')],) * 2, 'ribbon_outline': rgb('#0E0420'),
    },
    'shelf_seal_end': {
        'key': 'end', 'left': VIOLET, 'right': VIOLET, 'outline': (rgb('#1A0626'),) * 2,
        'ribbons': ([rgb(c) for c in ('#FFE2A4', '#4C2C74', '#2A1444')],) * 2, 'ribbon_outline': rgb('#140620'),
    },
}


def draw_ribbons(px, seal):
    for side, (light, body, shade) in ((-1, seal['ribbons'][0]), (1, seal['ribbons'][1])):
        outline = seal.get('ribbon_outline') or seal['outline'][0 if side < 0 else 1]
        ramp = {'o': outline, 'l': light, 'b': body, 'd': shade}
        for j, row in enumerate(RIBBON):
            for i, ch in enumerate(row):
                if ch != ' ':
                    dx = RIBBON_AT[0] + i - CX
                    px[CX + side * dx, RIBBON_AT[1] + j] = ramp[ch]


def wax_colour(dx, dy, ramp, streaks):
    """Colour of one wax pixel, or None outside of the seal."""
    r, angle = math.hypot(dx, dy), math.atan2(dy, dx)
    edge = wax_radius(angle)
    if r > edge + 1:
        return None
    if r > edge:
        return 'outline'
    shine, lit, body, shade, deep, field, field_shade = ramp
    # light from the upper left: 1 facing it, -1 facing away
    light = (-dx - dy) / (r * math.sqrt(2)) if r else 0
    inner = 7.9 + 0.25 * math.sin(4 * angle + 1)
    if r <= inner:
        if r > inner - 1.1:
            return field_shade if light > -0.2 else field
        return field
    if r <= inner + 1:
        # the step into the field: dark under the lit side, catching light opposite
        return deep if light > -0.35 else lit
    for a, b, bright, dark in streaks:
        if math.radians(a) < angle < math.radians(b) or math.radians(a) < angle + 2 * math.pi < math.radians(b):
            # a band that drifts from the outside of the rim to the inside
            t = (math.degrees(angle) - a) % 360 / (b - a)
            centre = edge - 0.6 - 1.6 * t
            if abs(r - centre) < 0.75:
                return bright if light > -0.4 else dark
    outer = r > edge - 1.2
    if light > 0.55:
        return shine if outer else lit
    if light > 0.1:
        return lit if outer else body
    if light > -0.5:
        return body
    return shade


def build(seal):
    im = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    draw_ribbons(px, seal)
    streaks = STREAKS.get(seal['key'], [])
    for y in range(SIZE):
        for x in range(SIZE):
            side = 0 if x < CX else 1
            colour = wax_colour(x - CX, y - CY, seal['left'] if side == 0 else seal['right'], streaks)
            if colour == 'outline':
                colour = seal['outline'][side]
            if colour:
                px[x, y] = colour
    for dx, dy, colour in MARKS[seal['key']]:
        px[CX + dx, CY + dy] = colour
    star, ramp = (CRYSTAL_MAP, CRYSTAL) if seal['key'] == 'blazecrystal' else (STAR_MAP, STAR)
    for j, row in enumerate(star):
        for i, ch in enumerate(row):
            if ch != ' ':
                px[CX + i - 6, CY + j - 7] = ramp[ch]
    if seal['key'] == 'end':
        for j, row in enumerate(EYE):
            for i, ch in enumerate(row):
                if ch != ' ':
                    px[CX + 5 + i, CY + j - 2] = {'e': E1, 's': E2, 'G': E3, 'D': E4}[ch]
    return im


def main():
    icons = []
    for name, seal in SEALS.items():
        im = build(seal)
        im.save(os.path.join(OUT_DIR, name + '.png'))
        icons.append(im)
    if PREVIEW:
        os.makedirs(PREVIEW, exist_ok=True)
        scale = 10
        sheet = Image.new('RGBA', (len(icons) * SIZE * scale, SIZE * scale + 80), (139, 139, 139, 255))
        for i, im in enumerate(icons):
            big = im.resize((SIZE * scale, SIZE * scale), Image.NEAREST)
            sheet.alpha_composite(big, (i * SIZE * scale, 0))
            sheet.alpha_composite(im.resize((64, 64), Image.NEAREST), (i * SIZE * scale + 20, SIZE * scale + 8))
            sheet.alpha_composite(im, (i * SIZE * scale + 110, SIZE * scale + 24))
        sheet.save(os.path.join(PREVIEW, 'shelf_seals.png'))


if __name__ == '__main__':
    main()
