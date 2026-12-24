#!/usr/bin/env python3
"""The appraiser of relics: models and texture.

    python3 scripts/art/build_npc_appraiser.py [preview.png]

After the Project Maintainer's drawing of 2026-12-24 (not in the repo, the
script does not read it). The crystal of the drawing is in the right hand; the
small blue spirit floats beside the left shoulder and belongs to the hair, so
it drifts when the head turns. The lamp stands on the counter.

The character is after one by ZipZipPipe, so this figure is CC BY-NC-SA 4.0 like
it: kubejs/assets/egsf/credits.txt.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import ZIP, D, Face, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#F2EAFB', 5), 'hair2': ('#DFD2F2', 6), 'hair3': ('#FAF5FF', 4), 'tip': ('#CDBAE9', 6), 'tip2': ('#BFA9E2', 6), 'skin': ('#FCE2D4', 2), 'neck': ('#EDC6B6', 3),
    'robe': ('#FBF3EA', 4), 'robe2': ('#EBDFD6', 5), 'lilac': ('#CDB6EC', 6), 'lilac2': ('#B69BDD', 6), 'violet': ('#6D4AA6', 6), 'violet2': ('#583A8C', 5),
    'gold': ('#E6B650', 7), 'gold2': ('#C89A50', 6), 'sand': ('#EAC68E', 5), 'horn': ('#F1E4D8', 5), 'horn2': ('#7550AE', 7), 'horn3': ('#8E68C4', 7),
    'crystal': ('#B07CF0', 10), 'crystal2': ('#9460DC', 9), 'leather': ('#74483F', 6), 'glove': ('#FFFDFB', 3), 'spirit': ('#9CC2F6', 5), 'spirit2': ('#7FA9E8', 5),
}
f = Figure('appraiser', M, ZIP)


# ---- the face
def face(kind='plain'):
    a = Face('#FCE2D4')
    lid = '#38264E'
    if kind == 'careful':                   # somebody touched something: eyes wide open
        a.both(1.0, 4.0, 3.0, 4.25, '#A995C6')
        a.both(1.0, 4.75, 3.0, 5.0, lid)
        a.both(1.0, 5.0, 3.0, 6.5, '#FFFAFC')
        a.both(1.75, 5.25, 2.5, 6.25, '#8A5FC4')
        a.both(2.0, 5.5, 2.25, 6.0, '#3E2468')
        a.one(3.75, 7.0, 4.25, 7.5, '#C9605A')
        a.one(6.75, 3.5, 7.25, 4.25, '#9CD3F5')
        return a.art
    if kind == 'blink':
        a.both(1.0, 5.75, 3.0, 6.0, lid)
        a.both(.75, 5.5, 1.0, 5.75, lid)
    else:
        a.both(.75, 5.0, 3.0, 5.5, lid)
        a.both(1.25, 5.5, 2.0, 6.5, '#FBF6FA')
        a.both(2.0, 5.5, 3.0, 6.0, '#7A50B4')
        a.both(2.0, 6.0, 3.0, 6.5, '#B08CE4')
    a.both(1.0, 6.75, 1.75, 7.0, '#FBCDC2')
    a.one(3.5, 7.0, 4.25, 7.25, '#CF8078')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.3, 3.5], [12.4, 32.6, 12.3])
f.box('head', 'hair3', [5, 32.4, 4.4], [11, 33.1, 12])
f.box('head', 'hair2', [3.4, 24, 3], [12.6, 31.8, 4.6])
f.box('head', 'hair', [4.8, 24.4, 2.6], [11.2, 31.6, 3.3])
f.both('head', 'hair2', [3.2, 24.2, 3.4], [4.05, 31.8, 8.4])
f.both('head', 'hair', [3.1, 26, 7.6], [4.05, 31.9, 11.6])
for x0, x1, y, z, m in [(4.6, 5.7, 27.8, 12.85, 'hair'), (5.6, 6.7, 28.7, 12.65, 'hair2'), (6.6, 7.6, 28.2, 12.95, 'hair3'), (7.5, 8.5, 27.3, 13.05, 'hair'),
                        (8.4, 9.4, 28.6, 12.85, 'hair2'), (9.3, 10.4, 28.2, 12.95, 'hair3'), (10.3, 11.4, 27.6, 12.7, 'hair')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.6, z])
f.both('head', 'hair', [3.3, 24.4, 11], [4.75, 32, 12.8])
f.both('head', 'hair3', [2.9, 26.4, 11.3], [3.9, 30.4, 13.0])
f.both('head', 'hair2', [3.5, 23.2, 11.3], [4.7, 24.7, 12.6])
# the horns: thick and pale below, thin and violet at the end
for low, high, m in [([2.2, 30.7, 6.4], [4.6, 32.9, 9.2], 'horn'), ([1.5, 32.0, 6.0], [3.8, 33.9, 8.6], 'horn'), ([1.6, 33.4, 5.6], [3.4, 34.6, 7.8], 'horn3'),
                     ([2.3, 34.2, 5.4], [3.9, 35.2, 7.2], 'horn2'), ([3.2, 34.8, 5.3], [4.4, 36, 6.7], 'horn2')]:
    f.both('head', m, low, high)


def flower(x, y, z, side):
    """side: 1 faces out to the sides, 0 to the back."""
    for u, v, w, h in ((-.7, .5, .7, 1.7), (-.7, -1.7, .7, -.5), (.5, -.7, 1.7, .7), (-1.7, -.7, -.5, .7)):
        if side:
            f.both('head', 'glove', [x, y + v, z + u], [x + .6, y + h, z + w])
        else:
            f.both('head', 'glove', [x + u, y + v, z], [x + w, y + h, z + .6])
    if side:
        f.both('head', 'gold', [x - .25, y - .5, z - .5], [x + .6, y + .5, z + .5])
    else:
        f.both('head', 'gold', [x - .5, y - .5, z - .25], [x + .5, y + .5, z + .6])


flower(2.6, 29.6, 10.2, 1)
flower(2.65, 28.4, 6.6, 1)
flower(4.5, 28.6, 2.2, 0)
f.both('head', 'gold2', [2.6, 26.8, 10], [2.9, 28, 10.4])
f.both('head', 'violet', [2.3, 24.4, 9.7], [3.1, 27, 10.7])
f.both('head', 'gold2', [2.6, 26, 6.5], [2.9, 27, 6.9])
f.both('head', 'violet2', [2.4, 24.2, 6.2], [3.1, 26.2, 7.1])

# ---- the long hair, which follows the head only a third
RAMP = [(17, ['hair', 'hair3', 'hair2']), (12.5, ['hair2', 'hair', 'tip']), (0, ['tip', 'tip2'])]
f.box('hair', 'hair2', [3.6, 15.6, 3.0], [12.4, 25.4, 4.4])
for x, z, wide, bottom, out in [(3.4, 2.0, 2.0, 12.6, -.16), (5.0, 1.6, 1.9, 11.2, -.08), (6.5, 1.35, 1.6, 10, 0)]:
    f.lock('hair', x, z, wide, 1.9, 26, bottom, RAMP, sway=.28, out=out, mirror=True)
f.lock('hair', 7.2, 1.1, 1.6, 1.8, 25, 9.2, RAMP, sway=.25)
f.lock('hair', 2.0, 3.6, 1.8, 2.6, 25, 12.6, RAMP, sway=.35, out=-.16, mirror=True)
f.lock('hair', 2.8, 10.4, 1.4, 1.3, 24, 16.4, RAMP, sway=.25, mirror=True)
f.box('hair', 'glove', [7.4, 28.5, 1.7], [8.6, 29.6, 2.6])
f.both('hair', 'glove', [6.4, 27.4, 1.7], [7.5, 28.6, 2.6])
f.box('hair', 'glove', [7.4, 26.4, 1.7], [8.6, 27.5, 2.6])
f.box('hair', 'gold', [7.5, 27.5, 1.5], [8.5, 28.5, 2.4])
for low, high in [([7.0, 23.0, .8], [9.0, 23.5, 1.2]), ([7.0, 25.4, .8], [9.0, 25.9, 1.2])]:
    f.box('hair', 'gold2', low, high)
f.both('hair', 'gold2', [6.5, 23.4, .8], [7.0, 25.5, 1.2])
f.box('hair', 'gold2', [7.7, 23.4, .75], [8.3, 26.6, 1.15])
f.both('hair', 'violet', [6.4, 18.8, .7], [7.4, 22.4, 1.4])
f.both('hair', 'gold2', [6.7, 22.2, .8], [7.1, 23.2, 1.2])
# the spirit: round, two eyes, a wisp above and below
eyes = np.zeros((round(2.6 * D), round(3.2 * D), 4), 'uint8')
eyes[..., 3] = 255
eyes[..., :3] = rgb('#A9CBF8')
for x in (3, 8):
    eyes[3:7, x:x + 2, :3] = rgb('#2A3C78')
o = [18.6, 24.6, 9.4]
f.box('hair', 'spirit', [o[0] - 1.6, o[1] - 1.3, o[2] - 1.3], [o[0] + 1.6, o[1] + 1.3, o[2] + 1.6], paint={'south': eyes})
f.box('hair', 'spirit', [o[0] - 1.3, o[1] - 1.6, o[2] - 1.2], [o[0] + 1.3, o[1] + 1.6, o[2] + 1.5])
f.box('hair', 'spirit2', [o[0] - 1.25, o[1] - 1.2, o[2] - 1.6], [o[0] + 1.25, o[1] + 1.2, o[2] + 1.4])
f.box('hair', 'spirit2', [o[0] + .5, o[1] + 2.2, o[2] - .3], [o[0] + 1.9, o[1] + 2.7, o[2] + .3])
f.box('hair', 'spirit2', [o[0] + 1.6, o[1] + 1.4, o[2] - .3], [o[0] + 2.2, o[1] + 2.4, o[2] + .3])
f.box('hair', 'spirit2', [o[0] - 1.9, o[1] - 2.7, o[2] - .3], [o[0] - .5, o[1] - 2.2, o[2] + .3])

# ---- body: a white robe over lilac
f.box('body', 'robe', [4.4, 16, 6], [11.6, 24, 10])
f.box('body', 'robe2', [6, 23.2, 6], [10, 24.7, 10.2])
f.both('body', 'violet2', [6.6, 23, 10], [7.7, 23.9, 10.6])
f.box('body', 'gold', [7.5, 22.9, 10.2], [8.5, 23.8, 10.9])
f.box('body', 'crystal', [7.4, 20.6, 10.4], [8.6, 22.6, 11.1])
f.box('body', 'crystal2', [7.65, 19.9, 10.45], [8.35, 23, 11.0])
f.both('body', 'robe2', [5, 20.6, 9.9], [7.2, 23.4, 10.4])
f.both('body', 'sand', [5.2, 20.2, 9.9], [7.0, 20.7, 10.5])
f.both('body', 'robe', [6.2, 17.8, 9.9], [7.6, 20.4, 10.25])
f.box('body', 'violet', [4.2, 15.4, 5.8], [11.8, 17.6, 10.3])
f.box('body', 'violet2', [4.1, 15.8, 5.7], [11.9, 16.7, 10.5])
f.box('body', 'gold', [7.0, 15.4, 10.4], [8.6, 17.1, 10.9])
f.box('body', 'violet', [7.4, 15.8, 10.5], [8.2, 16.7, 10.97])
f.badge(10.6, 21.4, 10.5, 'gold', size=1.6)
f.box('body', 'violet', [9.8, 17.2, 10.1], [11.4, 21, 10.6])
f.box('body', 'sand', [9.7, 17, 10.05], [11.5, 17.6, 10.7])
f.skirt([(12.6, 15.6, 4.1, 2.6, 'robe2', 'robe'), (9.6, 12.7, 4.5, 3.0, 'robe2', 'robe'), (7, 9.7, 4.9, 3.5, 'lilac2', 'lilac'), (4.6, 7.1, 5.3, 3.9, 'lilac2', 'lilac')])
f.coat([(12.4, 15.8, 4.6, 3.2, 1.5, 'robe'), (9.6, 12.5, 5.1, 3.8, 1.9, 'robe'), (6.6, 9.7, 5.7, 4.4, 2.3, 'robe')], edge='sand')
for x in (3.6, 5.0):
    f.both('body', 'lilac', [x, 7.6, 12.3], [x + .6, 8.2, 12.56])
    f.both('body', 'lilac', [x - .4, 8.3, 12.3], [x + 1.0, 8.8, 12.55])
f.box('body', 'robe', [6.4, 8.2, 11.0], [9.6, 14.8, 11.9])
f.box('body', 'lilac', [6.3, 7.8, 10.9], [9.7, 8.4, 12])
f.cross('body', 'lilac2', 8, 9.8, 11.8, .8)
f.box('body', 'robe', [5.8, 8.4, 3.0], [10.2, 15.4, 4.2])
f.box('body', 'sand', [5.7, 8, 2.9], [10.3, 8.6, 4.3])
for x, y in [(8, 12.4), (8, 10), (6.8, 11.2), (9.2, 11.2)]:
    f.box('body', 'lilac2', [x - .75, y - .75, 2.85], [x + .75, y + .75, 3.2])
    f.box('body', 'robe', [x - .35, y - .35, 2.75], [x + .35, y + .35, 3.1])
# the sash on her left with a knot and a tassel, the pouch on her right
f.box('body', 'violet', [10.2, 6.6, 12.2], [11.8, 15.4, 12.8])
f.box('body', 'violet', [10.2, 14.6, 10.2], [11.8, 15.8, 12.8])
f.box('body', 'gold2', [10.1, 6.2, 12.15], [11.9, 7.4, 12.9])
for x, y in [(11, 14.6), (11, 12.6), (10.0, 13.6), (12.0, 13.6)]:
    f.box('body', 'horn', [x - .8, y - .8, 12.7], [x + .8, y + .8, 13.2])
    f.box('body', 'violet2', [x - .35, y - .35, 12.8], [x + .35, y + .35, 13.24])
f.box('body', 'gold', [10.75, 10.4, 12.75], [11.25, 12, 13.1])
f.box('body', 'violet2', [10.5, 8.2, 12.7], [11.5, 10.6, 13.3])
f.box('body', 'leather', [3.4, 11.4, 11.4], [6.0, 15.0, 13])
f.box('body', 'leather', [3.25, 13.2, 11.5], [6.15, 15.2, 13.25])
f.box('body', 'gold', [4.2, 12.8, 13.1], [5.2, 13.9, 13.55])
# legs
f.both('body', 'skin', [4.8, 3.6, 6.6], [7.5, 5.4, 9.4])
f.both('body', 'robe', [4.4, 2.9, 6.2], [7.8, 4.3, 9.8])
f.both('body', 'robe2', [4.65, .8, 6.4], [7.7, 3, 9.7])
f.both('body', 'robe', [4.6, .8, 9.4], [7.75, 2, 11])
f.both('body', 'gold', [5.9, 1.4, 9.6], [6.4, 3.2, 10])
f.both('body', 'violet', [4.5, 0, 6.2], [7.85, .9, 11.1])
# the wings: a pale bone above, lilac skin in steps below
for low, high, m in [([1.6, 21.6, 4.0], [4.6, 22.8, 5.0], 'horn'), ([-1.0, 22.4, 3.6], [2.0, 23.6, 4.6], 'horn'), ([-3.4, 21.4, 3.2], [-.6, 22.8, 4.2], 'horn'), ([-4.8, 18.8, 2.9], [-3.0, 21.8, 3.9], 'horn'),
                     ([-5.4, 15.6, 2.7], [-4.2, 19.2, 3.6], 'horn'), ([-.8, 18.4, 3.8], [3.0, 22.6, 4.4], 'lilac'), ([-3.2, 17.2, 3.4], [-.6, 21.6, 4.0], 'lilac2'), ([-4.6, 16.4, 3.1], [-3.0, 19.6, 3.6], 'lilac'), ([-.2, 16.8, 3.85], [.6, 18.6, 4.35], 'lilac')]:
    f.both('body', m, low, high)
# the tail with its scales
for low, high, m in [([6.8, 9.6, 1.0], [9.4, 12.2, 4.0], 'hair'), ([7, 8, -.8], [9.8, 10.8, 1.8], 'hair3'), ([7.4, 6, -2.2], [10.2, 9, .4], 'hair'), ([8, 4, -2.9], [10.8, 7, -.4], 'hair3'),
                     ([8.8, 2.4, -2.9], [11.6, 5, -.4], 'hair2'), ([10.2, 1.4, -2.4], [12.8, 3.8, 0], 'hair'), ([11.8, 1.2, -1.4], [14.2, 3.2, .8], 'hair3'), ([13.4, 1.4, -.2], [15.2, 2.9, 1.6], 'hair2')]:
    f.box('body', m, low, high)
for x, y, z in [(7.6, 9.4, -1.3), (8.2, 7.2, -2.7), (8.9, 5.2, -3.3), (9.8, 3.2, -3.3), (11.2, 2.2, -2.8)]:
    f.box('body', 'tip', [x, y, z], [x + 1.3, y + 1.3, z + .7])

# ---- arms, hanging; white gloves
f.arms('robe', [1.4, 18, 6.2], [4.4, 24, 9.8])
f.arms('robe2', [.9, 19.2, 5.7], [4.5, 20.6, 10.3])
f.arms('sand', [.85, 18.8, 5.65], [4.55, 19.3, 10.35])
f.arms('robe', [1.0, 15.6, 5.8], [4.5, 18.9, 10.2])
f.arms('robe', [.5, 13.8, 5.4], [4.7, 15.8, 10.6])
f.arms('sand', [.4, 13.5, 5.3], [4.75, 14.0, 10.7])
f.arms('lilac', [2.2, 14.4, 10.5], [3.1, 15.3, 10.72])
f.arms('glove', [1.4, 11.8, 6.5], [4.1, 13.8, 9.5])
# the crystal on its stand, turned back against the raised arm
o = [2.8, 12.8, 10.2]
for m, x, y0, y1, z in [('gold2', 1.6, 0, .6, 1.6), ('gold', 1.3, .5, 1.0, 1.3), ('crystal2', .75, .9, 4.6, .75), ('crystal', .45, 4.5, 5.4, .45)]:
    f.box('arm_right', m, [o[0] - x, o[1] + y0, o[2] - z], [o[0] + x, o[1] + y1, o[2] + z], turn=('x', 45, o))
for a, b, high in ((-1, .3, 2.6), (1, -.3, 3.0), (.2, 1, 2.2)):
    f.box('arm_right', 'crystal', [o[0] + a * .9 - .4, o[1] + .9, o[2] + b * .9 - .4], [o[0] + a * .9 + .4, o[1] + high, o[2] + b * .9 + .4], turn=('x', 45, o))
f.box('arm_right', 'glove', [1.2, 11.5, 8.6], [4.3, 12.9, 10.3])

f.other_faces(at, face(), {'blink': face('blink'), 'careful': face('careful')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-45, 10), (-40, 16))     # as in eg_guild_figures.js
