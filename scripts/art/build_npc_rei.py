#!/usr/bin/env python3
"""Rei, behind the counter of the guild hall: models and texture.

    python3 scripts/art/build_npc_rei.py [preview.png]

After the Project Maintainer's GPT drawing of 2026-12-23
(not in the repo, the script does not read it). The drawing puts the pencil and
the flower on different sides in its views; here it follows the front view:
pencil on her right ear, flower and braid on her left.

x is left to right as seen from the front, she looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import D, DOWN, TEXTURES, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#D6C2F0', 7), 'hair2': ('#C3ACE3', 7), 'hair3': ('#B797DA', 7), 'tip': ('#A376CB', 8), 'tip2': ('#9062BC', 7),
    'skin': ('#FFE9DB', 2), 'neck': ('#F0CDBD', 3), 'shirt': ('#FBF4EE', 4), 'shirt2': ('#EADDD4', 5),
    'navy': ('#36417A', 5), 'navy2': ('#2C3565', 4), 'gold': ('#DDB45F', 7), 'gold2': ('#C39A48', 6),
    'sock': ('#2D2A3C', 3), 'shoe': ('#45343F', 4), 'sole': ('#30242D', 3), 'white': ('#F6F0E8', 4),
    'wood': ('#7A4C32', 6), 'cut': ('#DDB07F', 5), 'lead': ('#3A2C2A', 3),
}
f = Figure('rei', M)
MID = 16                # mirror: x -> 16 - x


def both(part, material, low, high, **k):
    f.box(part, material, low, high, **k)
    f.box(part, material, [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]], **k)


# ---- the face, 8 by 8 units
def face(eyes='open', pale=False):
    art = np.zeros((8 * D, 8 * D, 4), 'uint8')
    art[..., 3] = 255
    skin = rgb('#FFE9DB') if not pale else rgb('#EFE6E4')
    art[..., :3] = skin

    def put(x0, y0, x1, y1, colour):        # in units from the top left, both sides
        for a, b in ((x0, x1), (8 - x1, 8 - x0)):
            art[round(y0 * D):round(y1 * D), round(a * D):round(b * D), :3] = rgb(colour)
    if not pale:
        put(1.25, 6.5, 2.25, 7.0, '#FFD3CA')
    if eyes == 'closed':
        put(1.25, 5.75, 3.0, 6.0, '#2F2540')
        put(0.75, 5.5, 1.25, 5.75, '#2F2540')
    else:
        put(1.5, 4.5, 3.0, 5.25, '#2B2238')
        put(0.75, 5.25, 1.5, 6.0, '#2B2238')
        put(1.5, 5.25, 2.25, 6.5, '#F4EEEA')
        put(2.25, 5.25, 3.0, 5.75, '#5B3A86')
        put(2.25, 5.75, 3.0, 6.5, '#8A5BB8' if not pale else '#6B4B92')
        put(2.25, 5.25, 2.5, 5.5, '#C9B2E6')
    if pale:                                # a small round mouth
        art[round(7.0 * D):round(7.5 * D), round(3.75 * D):round(4.25 * D), :3] = rgb('#B9807C')
    else:
        art[round(7.0 * D):round(7.25 * D), round(3.5 * D):round(4.5 * D), :3] = rgb('#DB8580')
        for x in (3.25, 4.5):           # the corners go up: a smile
            art[round(6.75 * D):round(7.0 * D), round(x * D):round((x + .25) * D), :3] = rgb('#E9A79E')
    return art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.4, 3.6], [12.4, 32.4, 12.3])
f.box('head', 'hair', [5, 32.3, 4.6], [11, 32.8, 12])
f.box('head', 'hair', [6.8, 32.6, 6], [9.2, 33, 12.4])
f.box('head', 'hair2', [3.5, 24.4, 3.2], [12.5, 32, 4.4])
f.box('head', 'hair2', [3.3, 24.4, 3.6], [4.1, 31.8, 7.4])
f.box('head', 'hair', [3.3, 28.4, 7.2], [4.1, 31.8, 11.2])
f.box('head', 'hair2', [3.4, 24.4, 9], [4.1, 28.6, 11.4])
f.box('head', 'hair3', [3.35, 24.4, 7.2], [4.1, 26.8, 9.2])
f.box('head', 'hair2', [11.9, 24.4, 3.6], [12.7, 31.8, 11.2])
f.box('head', 'hair2', [10.8, 27.9, 12], [11.4, 31.9, 12.6])
f.box('head', 'hair', [12.3, 29.2, 4.6], [12.9, 31.6, 9])
for side, y in (('hair3', 24.2), ('hair2', 25.6)):
    both('head', side, [2.9, y, 3.5], [3.6, y + 2.6, 6.2])
# the fringe: x from, x to, lower end, how far forward, material
for x0, x1, y, z, m in [(4.7, 6.1, 27.9, 12.75, 'hair'), (6.0, 6.9, 28.7, 12.5, 'hair2'), (6.8, 7.75, 27.9, 12.85, 'hair'),
                        (7.7, 9.0, 26.9, 13.0, 'hair2'), (8.9, 9.8, 28.7, 12.5, 'hair2'), (9.7, 11.0, 27.9, 12.8, 'hair')]:
    f.box('head', m, [x0, y, 12], [x1, 32.2 if z > 12.6 else 31.9, z])
f.box('head', 'hair', [6.9, 29.6, 12.8], [7.7, 31.6, 13.05])
f.box('head', 'hair', [10, 29.4, 12.7], [10.7, 31.2, 13])
both('head', 'hair2', [3.5, 24.7, 11], [4.95, 31.9, 12.9])
both('head', 'hair', [3.9, 26.8, 12.8], [4.7, 30.8, 13.1])
both('head', 'hair2', [4.5, 23.8, 11.6], [5.4, 24.9, 12.7])
# ear and pencil on her right, flower and ribbon on her left
f.box('head', 'skin', [3.0, 26.7, 7.5], [3.9, 28.4, 8.9])
tilt = ('x', 22.5, [3, 28.8, 8.6])
f.box('head', 'wood', [2.55, 28.45, 6.6], [3.25, 29.15, 9.9], turn=tilt)
f.box('head', 'cut', [2.62, 28.52, 9.9], [3.18, 29.08, 10.8], turn=tilt)
f.box('head', 'lead', [2.72, 28.62, 10.8], [3.08, 28.98, 11.3], turn=tilt)
c = [12.9, 30.2, 10.6]
for low, high in [([-.4, .55, -.75], [.4, 1.95, .75]), ([-.4, -1.95, -.75], [.4, -.55, .75]), ([-.4, -.75, .55], [.4, .75, 1.95]), ([-.4, -.75, -1.95], [.4, .75, -.55])]:
    f.box('head', 'white', [a + b for a, b in zip(c, low)], [a + b for a, b in zip(c, high)], turn=('y', -45, c))
f.box('head', 'gold', [c[0] - .5, c[1] - .55, c[2] - .55], [c[0] + .75, c[1] + .55, c[2] + .55], turn=('y', -45, c))
f.box('head', 'navy', [12.5, 26.6, 8.9], [13.2, 28.6, 10.1])
f.box('head', 'navy2', [12.6, 25.2, 9.2], [13.1, 26.7, 9.9])

# ---- the long hair, which follows the head only half
f.box('hair', 'hair2', [3.9, 19, 3.3], [12.1, 25.5, 5.2])
for i, (x, y) in enumerate([(3.6, 17.4), (4.8, 16.2), (5.9, 15.2), (7.1, 14.2), (8.9, 15.2), (10.1, 16.2), (11.2, 17.4)]):
    wide = 1.8 if i == 3 else 1.2
    out = 2.9 - (.35 if i % 2 else 0)
    f.box('hair', 'hair' if i % 2 else 'hair2', [x, 19.6, out], [x + wide, 25, 4.2])
    f.box('hair', 'tip' if i % 2 else 'tip2', [x + .05, y, out + .15], [x + wide - .05, 19.8, 4.4])
f.box('hair', 'tip', [4.4, 16.6, 4], [11.6, 19.4, 5.4])
f.box('hair', 'navy', [5.2, 27.6, 2.4], [7.4, 29.4, 3.3])
f.box('hair', 'navy', [8.6, 27.6, 2.4], [10.8, 29.4, 3.3])
f.box('hair', 'navy2', [7.3, 27.8, 2.2], [8.7, 29.2, 3.3])
f.box('hair', 'navy', [5.9, 22.8, 2.2], [7.2, 27.8, 2.7])
f.box('hair', 'navy', [8.8, 22.8, 2.2], [10.1, 27.8, 2.7])
# the lock in front on her right, the braid on her left
f.box('hair', 'hair2', [4.3, 20.9, 10.1], [5.6, 24.6, 11.2])
f.box('hair', 'tip', [4.05, 17.2, 10.2], [5.0, 21.1, 11.1])
f.box('hair', 'tip2', [4.9, 16.8, 10.1], [5.6, 21.0, 11.0])
f.box('hair', 'hair3', [10.5, 20.4, 10.2], [11.9, 24.6, 11.2])
f.box('hair', 'tip', [10.5, 17.2, 10.2], [11.9, 20.6, 11.2])
for i in range(6):
    m = ('hair', 'hair', 'hair2', 'hair3', 'tip', 'tip2')[i]
    x = 10.35 + (.75 if i % 2 else 0)
    f.box('hair', m, [x, 22.8 - i * 1.1, 10.4], [x + 1.4, 24.3 - i * 1.1, 11.9], turn=('z', -22.5 if i % 2 else 22.5))
f.box('hair', 'tip2', [10.7, 16.3, 10.5], [11.8, 17.9, 11.5])

# ---- body
f.box('body', 'shirt', [4.4, 18.8, 6.1], [11.6, 24, 9.9])
f.box('body', 'shirt2', [6, 23.2, 6.2], [10, 24.3, 10.1])
for x0, x1, y, z, m in [(7.4, 8.6, 20.6, 10.8, 'white'), (6.3, 7.5, 20.4, 10.5, 'shirt'), (8.5, 9.7, 20.4, 10.5, 'shirt'), (6.6, 7.5, 19.0, 10.35, 'shirt2'), (8.5, 9.4, 19.0, 10.35, 'shirt2'), (7.4, 8.6, 19.0, 10.6, 'shirt')]:
    f.box('body', m, [x0, y, 9.8], [x1, y + (3 if y > 20 else 1.6), z])
both('body', 'navy', [5.7, 22.2, 10.2], [7.6, 23.9, 11.2])
both('body', 'navy2', [5.9, 20.7, 10.3], [7.1, 22.4, 10.9], turn=None)
s = [8, 23, 11.2]
for angle, long in ((0, 1.35), (45, .95)):
    for w, h in ((.24, long), (long, .24)):
        f.box('body', 'gold', [s[0] - w, s[1] - h, 11], [s[0] + w, s[1] + h, 11.45 if angle == 0 else 11.35], turn=('z', angle, s) if angle else None)
f.box('body', 'gold', [7.55, 22.55, 11], [8.45, 23.45, 11.6])
f.box('body', 'navy', [4.2, 16.2, 5.9], [11.8, 19.1, 10.2])
for y in (16.6, 17.9):
    both('body', 'gold', [6.7, y, 10.1], [7.3, y + .6, 10.45])
# the skirt in three steps, with pleats
for y0, y1, w, d in [(14.6, 16.3, 4.1, 2.5), (12.4, 14.7, 4.6, 3.1), (9, 12.5, 5.1, 3.7)]:
    f.box('body', 'navy2', [8 - w, y0, 8 - d], [8 + w, y1, 8 + d])
    n = 5
    step = 2 * w / n
    for i in range(0, n, 2):
        x = 8 - w + i * step
        f.box('body', 'navy', [x, y0, 8 - d - .3], [x + step, y1, 8 + d + .3])
    f.box('body', 'navy', [8 - w - .3, y0, 6.9], [8 + w + .3, y1, 9.1])
f.box('body', 'gold2', [2.75, 9.7, 4.15], [13.25, 10.4, 11.85])
for i in range(0, 5, 2):
    x = 2.9 + i * 2.04
    f.box('body', 'gold', [x, 9.7, 3.9], [x + 2.04, 10.4, 12.1])
f.box('body', 'gold', [2.5, 9.7, 6.9], [13.5, 10.4, 9.1])
f.box('body', 'white', [3.1, 8.3, 4.5], [12.9, 9.1, 11.5])
f.box('body', 'shirt2', [3.5, 8, 4.2], [12.5, 8.6, 11.8])
# legs
both('body', 'skin', [4.7, 7.6, 6.5], [7.7, 9, 9.5])
both('body', 'sock', [4.65, 2, 6.45], [7.75, 7.8, 9.55])
both('body', 'shoe', [4.4, .6, 6], [7.85, 2.7, 10.4])
both('body', 'sole', [4.35, 0, 5.9], [7.9, .7, 10.6])
both('body', 'navy', [5.2, 2, 10.2], [7.1, 2.9, 10.9])

# ---- arms, hanging; the game bends them at the shoulder
stain = np.zeros((round(4.2 * D), round(3.6 * D), 4), 'uint8')
stain[..., 3] = 255
stain[..., :3] = rgb('#FBF4EE')
for x, y, w, h, m in [(5, 8, 5, 3, '#CDBFB6'), (6, 10, 5, 3, '#B9A99F'), (8, 7, 2, 2, '#D9CDC4')]:
    stain[y:y + h, x:x + w, :3] = rgb(m)
for part, flip in (('arm_right', False), ('arm_left', True)):
    def arm(material, low, high, **k):
        if flip:
            low, high = [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]]
        f.box(part, material, low, high, **k)
    arm('shirt', [1.4, 19.4, 6.3], [4.4, 24, 9.7])
    arm('shirt2', [1.1, 18.9, 6.1], [4.4, 19.7, 9.9])
    arm('shirt', [.8, 15.4, 5.9], [4.4, 19.2, 10.1], paint=None if flip else {'south': stain})
    arm('shirt2', [1.1, 13.7, 6.2], [4.2, 15.5, 9.8])
    arm('gold', [2.3, 14.3, 9.7], [2.9, 14.9, 10.05])
    arm('skin', [1.4, 12.6, 6.5], [4, 13.8, 9.5])

# ---- the other faces: the same sheet with another face on it
print('face at', at)
f.write([('head', 'rei_head_blink', 'rei_blink'), ('head', 'rei_head_pale', 'rei_pale')])
from PIL import Image  # noqa: E402
for name, art in (('rei_blink', face('closed')), ('rei_pale', face(pale=True))):
    sheet = f.sheet.copy()
    assert (sheet[at[1]:at[1] + 32, at[0]:at[0] + 32] == face()).all()
    sheet[at[1]:at[1] + 32, at[0]:at[0] + 32] = art
    Image.fromarray(sheet).save(TEXTURES / f'{name}.png')

if len(sys.argv) > 1:
    from preview_weapon import render, rot

    def posed(part, turn=np.eye(3), pivot=(8, 20, 8), move=(0, 0, 0), texture=None):
        pivot = np.array(pivot, float)
        out = []
        for e in f.model(part)['elements']:
            out.append(dict(e, pose=(turn.tolist(), (pivot - turn @ pivot + np.array(move, float)).tolist())))
        return out
    hold = {'arm_right': rot('y', 16) @ rot('x', -40), 'arm_left': rot('y', -16) @ rot('x', -40)}     # as in eg_guild_figures.js
    figure = posed('head') + posed('hair') + posed('body')
    figure += posed('arm_right', hold['arm_right'], (3.2, 23 - DOWN, 8)) + posed('arm_left', hold['arm_left'], (12.8, 23 - DOWN, 8))
    plain = posed('head') + posed('hair') + posed('body') + posed('arm_right') + posed('arm_left')
    tex = f.model('head')['textures']
    paper = (225, 225, 228)
    whole, bust = np.array([8, 12.3, 8]), np.array([8, 21, 8])
    views = [render({'textures': tex, 'elements': plain}, np.eye(3), 26, (420, 900), whole, paper), render({'textures': tex, 'elements': plain}, rot('y', 180), 26, (420, 900), whole, paper),
             render({'textures': tex, 'elements': plain}, rot('y', 90), 26, (330, 900), whole, paper), render({'textures': tex, 'elements': figure}, rot('x', 6) @ rot('y', -28), 44, (760, 900), bust, paper)]
    sheet = Image.new('RGB', (sum(v.width for v in views), 900))
    x = 0
    for v in views:
        sheet.paste(v, (x, 0))
        x += v.width
    sheet.save(sys.argv[1])
