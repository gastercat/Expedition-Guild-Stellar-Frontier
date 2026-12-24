#!/usr/bin/env python3
"""The dean of the arcane college: models and texture.

    python3 scripts/art/build_npc_dean.py [preview.png]

After the Project Maintainer's drawing of 2026-12-24 (not in the repo, the
script does not read it). The quill of the drawing is in the right hand, the
notes that fall apart lie on the counter.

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
    'hair': ('#E8702E', 9), 'hair2': ('#D35E22', 8), 'hair3': ('#F28344', 8), 'skin': ('#FFE3D2', 2), 'neck': ('#F0C6B0', 3),
    'shirt': ('#FBF1E4', 5), 'shirt2': ('#EBDDCB', 5), 'brown': ('#5E4038', 5), 'brown2': ('#4D332D', 5), 'orange': ('#DE7630', 7),
    'gold': ('#EBB146', 7), 'gold2': ('#C98F35', 6), 'plum': ('#6E3F66', 6), 'plum2': ('#5B3355', 5), 'bow': ('#4A3338', 5), 'leather': ('#855334', 7),
    'shoe': ('#6A4234', 5), 'sole': ('#43291F', 3), 'ink': ('#6B4587', 6), 'feather': ('#FFF0CC', 6), 'paper': ('#F3E3C6', 5),
}
f = Figure('dean', M, ZIP)


def inked(material, w, h, spots):
    """A face of w by h units with ink on it: spots in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b in spots:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb('#6B4587')
    return art


# ---- the face
def face(kind='plain'):
    a = Face('#FFE3D2')
    lid, brow = '#3B241F', '#A8481C'
    a.both(1.0, 6.5, 2.0, 7.0, '#FFCDB9')
    if kind == 'blink':
        a.both(1.25, 5.75, 3.0, 6.0, lid)
        a.both(1.0, 5.5, 1.25, 5.75, lid)
    elif kind == 'stuck':                   # one word that will not come out: eyes to the side, one brow up
        a.one(1.25, 4.5, 3.0, 4.75, brow)
        a.one(5.0, 3.75, 6.75, 4.0, brow)
        for x in (1.0, 5.0):
            a.one(x, 5.0, x + 2, 5.25, lid)
            a.one(x, 5.25, x + 1.25, 6.5, '#FBF6F0')
            a.one(x + 1.25, 5.25, x + 2, 6.0, '#C4721A')
            a.one(x + 1.25, 5.25, x + 2, 5.5, '#8A4A12')
        a.one(3.5, 7.0, 4.0, 7.25, '#C9605A')
        a.one(4.0, 6.75, 4.75, 7.0, '#C9605A')
        a.one(6.25, 6.5, 6.75, 7.0, '#6B4587')     # ink on the cheek
        return a.art
    else:
        a.both(1.0, 4.75, 3.0, 5.25, lid)
        a.both(1.25, 5.25, 2.0, 6.5, '#FBF6F0')
        a.both(2.0, 5.25, 3.0, 5.75, '#A85D12')
        a.both(2.0, 5.75, 3.0, 6.5, '#EDA02F')
        a.both(2.25, 5.5, 2.5, 5.75, '#FFE7B0')
    a.one(3.5, 7.0, 4.5, 7.25, '#CF7A6E')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.5, 31.2, 3.4], [12.5, 32.8, 12.4])
f.box('head', 'hair3', [4.8, 32.6, 4.2], [11.2, 33.6, 12.2])
f.box('head', 'hair2', [6, 33.4, 5.4], [10, 34, 10.6])
f.box('head', 'hair2', [3.3, 24, 2.9], [12.7, 32, 4.6])
f.box('head', 'hair', [4.5, 24.6, 2.4], [11.5, 32.2, 3.3])
f.both('head', 'hair2', [3.0, 24.2, 3.4], [4.05, 32, 8.6])
f.both('head', 'hair', [2.9, 27.6, 7.8], [4.05, 32, 11.8])
f.both('head', 'hair3', [2.6, 28.6, 5], [3.2, 31.4, 9.4])
# the fringe is parted on her left and falls over her right eye
for x0, x1, y, z, m in [(4.4, 5.5, 26.3, 12.95, 'hair'), (5.4, 6.4, 27.4, 12.8, 'hair3'), (6.3, 7.4, 28.2, 13.05, 'hair2'), (7.3, 8.4, 28.9, 12.9, 'hair'),
                        (8.3, 9.2, 29.8, 13.05, 'hair3'), (9.1, 10.2, 29.5, 12.8, 'hair2'), (10.1, 11.5, 28.4, 12.95, 'hair')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.8, z])
f.box('head', 'hair3', [5, 30, 12.9], [8.8, 32.2, 13.35])
f.box('head', 'hair2', [4.6, 28.6, 12.9], [6.0, 30.4, 13.25])
f.both('head', 'hair', [3.1, 24.2, 11], [4.55, 32.2, 13])
f.both('head', 'hair2', [2.8, 27, 11.4], [3.7, 31, 13.2])
f.box('head', 'skin', [11.95, 26.3, 7.6], [12.9, 28.2, 9])
# the bow on her left
for low, high, m in [([12.6, 28.9, 6.2], [13.8, 32, 8.5], 'bow'), ([12.6, 28.7, 9.7], [13.8, 31.8, 12], 'bow'), ([12.7, 29.4, 8.3], [13.9, 31.2, 9.9], 'bow'),
                     ([12.8, 25.4, 7], [13.6, 29.2, 8.4], 'bow'), ([12.8, 26, 9.8], [13.6, 29, 11], 'bow'), ([13.8, 28.6, 8.7], [14.3, 32.2, 9.5], 'gold'), ([13.8, 29.9, 7.4], [14.35, 30.8, 10.8], 'gold'),
                     ([13.8, 27.6, 8.85], [14.2, 28.8, 9.35], 'gold2'), ([13.7, 25.6, 8.6], [14.35, 27.7, 9.6], 'feather')]:
    f.box('head', m, low, high)

# ---- the long hair, which follows the head only a third
RAMP = [(0, ['hair', 'hair2', 'hair3'])]
f.box('hair', 'hair2', [3.4, 14.6, 3.0], [12.6, 25.4, 4.4])
for x, z, wide, bottom, out in [(3.0, 1.9, 2.1, 10.8, -.2), (4.8, 1.5, 2.0, 9.8, -.08), (6.4, 1.2, 1.7, 8.8, 0)]:
    f.lock('hair', x, z, wide, 2.0, 26, bottom, RAMP, sway=.4, out=out, mirror=True, step=1.9)
f.lock('hair', 7.1, .9, 1.8, 1.8, 25, 7.8, RAMP, sway=.35, step=1.9)
f.lock('hair', 1.6, 3.2, 2.0, 2.8, 25.4, 10.8, RAMP, sway=.5, out=-.14, mirror=True, step=1.9)
f.lock('hair', 1.5, 5.6, 1.6, 2.2, 24.6, 11.8, RAMP, sway=.5, out=-.16, mirror=True, step=1.8)
f.lock('hair', 2.8, 10.4, 1.5, 1.5, 24.2, 15.8, RAMP, sway=.3, mirror=True, step=1.8)
f.both('hair', 'bow', [4.2, 26.2, .5], [7.3, 29.4, 2.6])
f.box('hair', 'bow', [7.1, 26.8, .3], [8.9, 29, 2.6])
f.both('hair', 'bow', [5.2, 20.4, .6], [6.9, 26.6, 1.3])
for w, h in ((.45, 1.9), (1.7, .45)):
    f.box('hair', 'gold', [8 - w, 28 - h, -.05 if w < 1 else 0], [8 + w, 28 + h, .5])
f.box('hair', 'gold2', [7.75, 24.4, .1], [8.25, 26.2, .5])
f.box('hair', 'feather', [7.45, 21.8, -.1], [8.55, 24.6, .7])

# ---- body: blouse, corset, stole over her left shoulder
f.box('body', 'shirt', [4.4, 18, 6.1], [11.6, 24, 9.9])
f.box('body', 'shirt2', [6, 23.3, 6.1], [10, 24.5, 10.1])
f.box('body', 'shirt', [6.3, 21.4, 9.8], [9.7, 23.4, 10.6])
f.box('body', 'shirt2', [5.7, 20.3, 9.8], [10.3, 21.8, 10.4])
f.both('body', 'bow', [6.4, 21.9, 10.4], [7.8, 23, 11])
f.both('body', 'bow', [6.9, 20.2, 10.4], [7.7, 22, 10.8])
f.box('body', 'gold', [7.45, 22.6, 10.4], [8.55, 23.7, 11.2])
f.box('body', 'brown', [4.3, 15, 5.9], [11.7, 20.6, 10.1])
f.box('body', 'brown2', [5.6, 15, 10], [9.4, 20.3, 10.35])
for y in (15.4, 17.1, 18.8):
    f.box('body', 'leather', [5.4, y + .1, 10.1], [9.6, y + 1.1, 10.6])
    f.box('body', 'gold', [6.7, y - .1, 10.5], [8.3, y + 1.3, 10.85])
    f.box('body', 'leather', [7.1, y + .25, 10.6], [7.9, y + .95, 10.92])
f.box('body', 'plum', [9.7, 14.6, 10.05], [11.5, 24.4, 10.75])
f.box('body', 'gold2', [9.4, 14.5, 10], [9.75, 24.3, 10.85])
f.box('body', 'gold2', [11.45, 14.5, 9.95], [11.8, 24.3, 10.85])
f.box('body', 'plum', [9.6, 24, 5.6], [11.6, 24.6, 10.7])
f.box('body', 'plum2', [9.6, 15, 5.4], [11.6, 24.4, 6.0])
f.box('body', 'gold2', [9.3, 14.1, 10], [11.9, 14.7, 10.9])
f.cross('body', 'gold', 10.6, 16, 10.7, .75)
f.badge(10.6, 21, 10.7, 'gold', size=1.5)
# the skirt: white below, orange and brown over it, open in front
f.skirt([(12.6, 15.2, 4.1, 2.5, 'shirt2', 'shirt'), (9.4, 12.7, 4.4, 2.9, 'shirt2', 'shirt'), (5.6, 9.5, 4.8, 3.3, 'shirt2', 'shirt'), (2.9, 5.8, 5.3, 3.9, 'shirt2', 'shirt')])
f.box('body', 'shirt2', [2.5, 2.4, 4.0], [13.5, 3.5, 12.0])
f.coat([(12.4, 15.3, 4.5, 3.0, 1.7, 'orange'), (9.4, 12.5, 5.0, 3.6, 1.9, 'orange'), (6.4, 9.5, 5.4, 4.1, 2.2, 'orange')], edge='gold2')
f.coat([(12.2, 15.4, 4.75, 3.25, 3.0, 'brown'), (9.2, 12.3, 5.4, 3.95, 3.3, 'brown')], edge='gold')
f.coat([(7.4, 9.4, 5.7, 4.3, 3.6, 'brown2'), (4.6, 7.5, 6.1, 4.7, 3.9, 'brown')], edge='gold')
f.box('body', 'orange', [5.4, 5, 3.0], [10.6, 15, 4.3])
f.box('body', 'gold', [5.3, 4.7, 2.9], [10.7, 5.4, 4.4])
f.box('body', 'gold', [7.7, 6.2, 2.8], [8.3, 8.4, 3.3])
f.box('body', 'gold', [6.9, 7, 2.82], [9.1, 7.6, 3.3])
f.both('body', 'plum', [3.6, 8.4, 3.0], [5.4, 15, 3.9])
f.both('body', 'gold2', [3.5, 8.1, 2.95], [5.5, 8.7, 4])
f.box('body', 'plum', [10.4, 6.8, 12.3], [12.6, 14.4, 12.9])
f.box('body', 'gold2', [10.3, 6.4, 12.25], [12.7, 7.1, 12.95])
f.cross('body', 'gold', 11.5, 8.7, 12.8, .75)
f.box('body', 'plum', [9.9, 12.6, 10.6], [12.0, 14.9, 12.7])
f.box('body', 'leather', [2.9, 10.2, 11.0], [5.6, 14, 12.9])
f.box('body', 'leather', [2.7, 12.6, 11.1], [5.8, 14.4, 13.2])
f.box('body', 'gold', [3.8, 11.9, 13], [4.8, 13.3, 13.45])
f.box('body', 'paper', [3.2, 14, 11.3], [4.6, 15.2, 12.4])
# legs
f.both('body', 'shirt2', [4.8, 1.6, 6.5], [7.6, 3.4, 9.5])
f.both('body', 'shoe', [4.6, .5, 6.2], [7.8, 2.0, 11])
f.both('body', 'sole', [4.5, 0, 6.1], [7.9, .6, 11.1])

# ---- arms, hanging; ink on the hands
sleeve = inked('shirt', 3.7, 4.2, [(1.9, 1.8, .7, .8), (2.4, 2.4, .5, .6)])
hand = inked('skin', 2.7, 2.2, [(.5, .8, .8, .6), (1.6, .3, .5, .9), (1.2, 1.5, .8, .5)])
f.arms('shirt', [1.3, 19.4, 6.2], [4.4, 24, 9.8])
f.arms('shirt2', [.7, 18.6, 5.7], [4.6, 20.4, 10.3])
f.arms('shirt', [.8, 14.6, 5.9], [4.5, 18.8, 10.1], paint={'south': sleeve})
f.arms('shirt2', [.4, 13.9, 5.5], [4.7, 15.1, 10.5])
f.arms('skin', [1.4, 11.9, 6.5], [4.1, 14.1, 9.5], paint={'south': hand})
# the quill, turned back against the raised arm so it stands upright
o = [2.8, 12.6, 10.0]
for m, x0, x1, y0, y1, thin in [('gold', -.15, .15, -2.6, -1.8, .15), ('bow', -.2, .2, -1.9, .8, .2), ('gold', -.3, .3, .5, 1.1, .3), ('feather', -.7, .6, 1.0, 2.6, .2), ('feather', -1.1, .9, 2.4, 4.4, .22),
                               ('feather', -1.2, .7, 4.2, 6.0, .2), ('ink', -1.1, .4, 5.8, 7.2, .22), ('ink', -.9, -.1, 7.0, 8.3, .2), ('gold2', -.12, .12, 1.0, 6.4, .3)]:
    f.box('arm_right', m, [o[0] + x0, o[1] + y0, o[2] - thin], [o[0] + x1, o[1] + y1, o[2] + thin], turn=('x', 45, o))
f.box('arm_right', 'skin', [1.2, 11.7, 8.6], [4.2, 13.4, 10.4])

f.other_faces(at, face(), {'blink': face('blink'), 'stuck': face('stuck')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-45, 6), (-40, 16))     # as in eg_guild_figures.js
