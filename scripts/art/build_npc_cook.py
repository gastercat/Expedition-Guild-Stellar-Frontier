#!/usr/bin/env python3
"""Miyuki (深雪), the head of the kitchen: models and texture.

    python3 scripts/art/build_npc_cook.py [preview.png]

After the Project Maintainer's drawing of 2026-12-24, the maid's dress (not in
the repo, the script does not read it). The ladle of the drawing is in the right
hand, the bowl of rice in the left; the bowl is level when that arm is raised
by 45.

The character is after Mingyue (溟月) by 上善无形 and her maid version by
ZipZipPipe, so this figure is CC BY-NC-SA 4.0 like them:
kubejs/assets/egsf/credits.txt.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import WHALE as CREDIT, D, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#4C78E0', 8), 'hair2': ('#3E66CC', 8), 'hair3': ('#5E8CF0', 8), 'mid': ('#6E9CF6', 7), 'mid2': ('#5C8AEC', 7), 'tip': ('#9CC2FF', 6), 'tip2': ('#86B0FA', 6),
    'skin': ('#FFE4D6', 2), 'neck': ('#F0C8B6', 3), 'cloth': ('#FBF7FA', 4), 'cloth2': ('#E6E0EC', 5), 'navy': ('#2E3570', 5), 'navy2': ('#252B5E', 5), 'blue': ('#3F68D6', 6), 'blue2': ('#3558BE', 6),
    'pale': ('#A9C4F4', 4), 'gold': ('#EDB848', 7), 'wood': ('#A06A3A', 8), 'wood2': ('#84532D', 7), 'rice': ('#FFFCF4', 4), 'fin': ('#2C3268', 5),
}
f = Figure('cook', M, CREDIT)
both = f.both


def spotted(material, w, h, spots):
    """A face of w by h units with flour and gravy on it: spots in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b, colour in spots:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb(colour)
    return art


# ---- the face, 8 by 8 units
def face(eyes='open', puff=False):
    art = np.zeros((8 * D, 8 * D, 4), 'uint8')
    art[..., 3] = 255
    art[..., :3] = rgb('#FFE4D6')

    def one(x0, y0, x1, y1, colour):        # in units from the top left
        art[round(y0 * D):round(y1 * D), round(x0 * D):round(x1 * D), :3] = rgb(colour)

    def put(x0, y0, x1, y1, colour):        # on both sides
        one(x0, y0, x1, y1, colour)
        one(8 - x1, y0, 8 - x0, y1, colour)
    if puff:                                # cheeks full of air, and red
        put(0.75, 6.25, 2.5, 7.25, '#FFB3A6')
        put(1.0, 6.5, 2.0, 7.0, '#FF9C92')
    else:
        put(1.0, 6.5, 2.0, 7.0, '#FFC1B3')
    if eyes == 'closed':
        put(1.25, 5.75, 3.0, 6.0, '#1E2458')
        put(1.0, 5.5, 1.25, 5.75, '#1E2458')
    else:
        put(1.25, 4.75, 3.0, 5.25, '#1E2458')
        put(1.25, 5.25, 2.0, 6.5, '#FBF6F4')
        put(2.0, 5.25, 3.0, 5.75, '#1F4FC0')
        put(2.0, 5.75, 3.0, 6.5, '#4C97F2')
        put(2.25, 5.5, 2.5, 5.75, '#BFE2FF')
    if puff:                                # brows down in the middle, a pout
        put(2.0, 5.25, 3.0, 5.5, '#1E2458')
        put(1.25, 4.0, 2.25, 4.25, '#3A55B0')
        put(2.25, 4.25, 3.25, 4.5, '#3A55B0')
        one(3.75, 6.75, 4.25, 7.25, '#C9474A')
    else:                                   # a laugh: red all over, a dark line on top reads as a moustache
        put(2.25, 3.25, 3.25, 3.5, '#3A55B0')
        one(3.25, 6.75, 4.75, 7.25, '#C9474A')
        one(3.75, 7.0, 4.25, 7.25, '#F27F78')
        one(3.5, 7.25, 4.5, 7.5, '#F27F78')
    return art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.3, 3.5], [12.4, 32.6, 12.3])
f.box('head', 'hair3', [5, 32.4, 4.4], [11, 33, 12])
f.box('head', 'hair2', [3.4, 24, 3], [12.6, 31.8, 4.6])
f.box('head', 'hair', [4.8, 24.4, 2.6], [11.2, 31.6, 3.3])
both('head', 'hair2', [3.2, 24.2, 3.4], [4.05, 31.8, 8.4])
both('head', 'hair', [3.1, 26.6, 7.6], [4.05, 31.9, 11.6])
for x0, x1, y, z, m in [(4.6, 5.7, 28.0, 12.85, 'hair'), (5.6, 6.6, 28.6, 12.65, 'hair2'), (6.5, 7.6, 28.1, 12.95, 'hair3'), (7.5, 8.5, 27.4, 13.05, 'hair'),
                        (8.4, 9.4, 28.4, 12.85, 'hair3'), (9.3, 10.4, 28.8, 12.65, 'hair2'), (10.3, 11.4, 28.0, 12.85, 'hair')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.6, z])
both('head', 'hair', [3.3, 24.4, 11], [4.75, 32, 12.8])
both('head', 'hair3', [2.9, 26.4, 11.3], [3.9, 30.4, 13.0])
both('head', 'hair2', [3.5, 23.2, 11.3], [4.7, 24.7, 12.6])
# the frilled band over the head
f.box('head', 'navy2', [3.7, 32.4, 9.2], [12.3, 33.4, 10.6])
both('head', 'navy2', [2.9, 29.6, 9.2], [3.8, 33, 10.6])
for x0, y0, x1, y1, m in [(6.9, 33.3, 9.1, 34.7, 'cloth'), (5.0, 33.1, 7.0, 34.4, 'cloth2'), (3.6, 32.5, 5.2, 33.9, 'cloth'), (2.7, 31.4, 3.9, 33.1, 'cloth2'), (2.3, 30.2, 3.3, 31.7, 'cloth')]:
    (f.box if x1 > 8 else both)('head', m, [x0, y0, 8.8], [x1, y1, 11.0])
# the curl on top
for low, high, m in [([7.6, 34.2, 7.0], [8.3, 35.4, 7.8], 'hair2'), ([7.9, 35.2, 7.0], [10.2, 35.95, 7.8], 'hair'), ([9.8, 34.5, 7.0], [10.5, 35.6, 7.8], 'hair3'), ([7.5, 32.8, 6.9], [8.4, 34.4, 7.9], 'hair2')]:
    f.box('head', m, low, high)
# the fins of a whale where ears would be, bows and a flower
for low, high, m in [([1.7, 27.4, 7.6], [3.3, 30, 9.8], 'fin'), ([.4, 27.0, 7.4], [1.9, 29.2, 9.6], 'fin'), ([-.8, 26.7, 7.2], [.6, 28.2, 9.2], 'fin'), ([-1.7, 26.6, 7.1], [-.6, 27.4, 8.8], 'fin'),
                     ([1.5, 26.6, 7.7], [2.9, 27.5, 9.6], 'cloth'), ([.2, 26.1, 7.5], [1.7, 27.1, 9.4], 'cloth2'), ([-1.0, 25.9, 7.3], [.4, 26.8, 9.0], 'cloth')]:
    both('head', m, low, high)
both('head', 'navy', [2.0, 29.3, 10.2], [3.3, 31.3, 11.5])
both('head', 'navy', [2.1, 29.5, 7.8], [3.2, 31.1, 9.2])
both('head', 'navy2', [2.2, 24.8, 9.8], [3.0, 29.5, 10.9])
for u, v in ((0, .95), (0, -.95), (.95, 0), (-.95, 0)):
    both('head', 'cloth', [1.5, 30.2 + v - .55, 11.2 + u - .55], [2.2, 30.2 + v + .55, 11.2 + u + .55])
both('head', 'gold', [1.3, 29.75, 10.75], [2.1, 30.65, 11.65])

# ---- the long hair, which follows the head only a third
RAMP = [(19, ['hair', 'hair2', 'hair3']), (14.5, ['mid', 'mid2', 'hair3']), (0, ['tip', 'tip2', 'mid'])]
f.box('hair', 'hair2', [3.5, 17, 3.0], [12.5, 25.4, 4.6])
for x, z, wide, bottom, out in [(3.2, 2.0, 2.0, 13.0, -.25), (4.9, 1.6, 1.9, 13.4, -.12), (6.5, 1.35, 1.6, 14, 0)]:
    f.lock('hair', x, z, wide, 1.9, 26, bottom, RAMP, out=out, mirror=True, step=2.0)
f.lock('hair', 7.2, 1.0, 1.6, 1.8, 25, 13.6, RAMP, sway=.25, step=2.0)
f.lock('hair', 1.9, 3.4, 1.9, 2.6, 25, 11.6, RAMP, sway=.5, out=-.3, mirror=True, step=2.0)
f.lock('hair', 2.0, 5.8, 1.5, 2.0, 24.4, 12.4, RAMP, sway=.45, out=-.3, mirror=True, step=2.0)
f.lock('hair', 2.9, 10.4, 1.4, 1.3, 24, 16.4, RAMP, sway=.25, mirror=True)

# ---- body: a white blouse, a navy band, a bow
f.box('body', 'cloth', [4.4, 17.6, 6.1], [11.6, 24, 9.9])
f.box('body', 'cloth2', [6, 23.2, 6.1], [10, 24.5, 10.1])
for y in (20.8, 22.2):
    both('body', 'cloth2', [5, y - .3, 9.8], [7.4, y + .2, 10.2])
for y in (18.6, 20.0):
    f.box('body', 'navy', [7.65, y, 9.8], [8.35, y + .6, 10.25])
both('body', 'navy', [5.7, 22.1, 10.1], [7.6, 23.9, 11.1])
both('body', 'navy2', [6.2, 20.6, 10.1], [7.4, 22.4, 10.7])
f.box('body', 'navy2', [7.4, 22.4, 10.2], [8.6, 23.6, 11.3])
f.badge(10.7, 21.6, 10.3, 'gold', size=1.35)
f.box('body', 'navy', [4.1, 15.4, 5.8], [11.9, 18.2, 10.2])
for y in (15.7, 17.0):
    f.box('body', 'gold', [7.1, y, 10], [8.9, y + 1.1, 10.6])
    f.box('body', 'navy2', [7.55, y + .3, 10.2], [8.45, y + .8, 10.67])
# the skirt: navy over blue over white frills
f.skirt([(13, 15.6, 4.2, 2.6, 'blue2', 'blue'), (9.8, 13.1, 4.8, 3.3, 'blue2', 'blue'), (6.4, 9.9, 5.4, 4.0, 'blue2', 'blue')])
f.box('body', 'cloth2', [2.2, 5.6, 3.6], [13.8, 6.9, 12.4])
f.box('body', 'cloth', [1.9, 4.6, 3.3], [14.1, 5.8, 12.7])
f.coat([(12.8, 15.7, 4.7, 3.1, 1.7, 'navy'), (9.8, 12.9, 5.4, 3.9, 2.5, 'navy'), (7.0, 9.9, 6.1, 4.6, 3.3, 'navy')], edge='pale')
for x, y in [(2.9, 9.2), (3.7, 8.4), (2.9, 8.4 - .8)]:
    both('body', 'cloth', [x, y, 12.45], [x + .6, y + .6, 12.75])
for x in (4.2, 7.6, 11.0):
    f.box('body', 'cloth', [x, 8.2, 3.2], [x + .8, 9, 3.6])
# the apron with the whale, a tassel beside it
f.box('body', 'cloth', [4.9, 12.6, 10.4], [11.1, 15.6, 11.5])
f.box('body', 'cloth', [4.4, 10.6, 11.0], [11.6, 12.9, 12.4])
SPOTS = [(1.0, .6, 1.0, .8, '#E9D3B4'), (1.8, 1.2, .8, .7, '#EFDCC2'), (.7, 1.6, .6, .5, '#F0E0CA')]
f.box('body', 'cloth', [4.2, 8.0, 11.6], [11.8, 10.9, 12.9], paint={'south': spotted('cloth', 7.6, 2.9, SPOTS)})
f.box('body', 'cloth2', [4.9, 7.2, 11.6], [11.1, 8.2, 12.8])
both('body', 'cloth2', [3.7, 8.4, 11.5], [4.4, 11.6, 12.7])
both('body', 'cloth2', [4.1, 11.4, 10.9], [4.8, 14, 12.1])
WHALE = ['..............', '...s..s.......', '....ss........', '....s.....b.b.', '..........bbb.', '..bbbbb....b..', '.bbbbbbb..bb..', '.bebbbbbbbbb..', '.bbbbbbbbbb...', '..llllbbbb....', '...llllbb.....', '..............']


def whale(back, colours):
    art = np.zeros((len(WHALE), len(WHALE[0]), 4), 'uint8')
    art[..., 3] = 255
    for j, row in enumerate(WHALE):
        for i, c in enumerate(row):
            art[j, i, :3] = rgb(back if c == '.' else colours[c])
    return art


f.box('body', 'cloth', [7.9, 8.2, 12.3], [11.4, 11.2, 13.15], paint={'south': whale('#FBF7FA', {'s': '#5B93EC', 'b': '#2F56C4', 'e': '#FFFFFF', 'l': '#6F93E4'})})
f.box('body', 'gold', [11.7, 10.2, 12.2], [12.3, 11.2, 12.9])
f.box('body', 'cloth2', [11.6, 8.4, 12.3], [12.4, 10.3, 13.0])
# the bow of the apron behind
both('body', 'navy', [4.4, 14.4, 3.9], [7.4, 17.4, 5.6])
f.box('body', 'navy2', [7.2, 14.9, 3.6], [8.8, 16.9, 5.6])
both('body', 'navy', [5.8, 9.6, 3.0], [7.6, 14.8, 4.4])
f.box('body', 'cloth', [5.2, 7.8, 3.05], [10.8, 13.4, 4.3])
both('body', 'cloth2', [4.0, 9.8, 3.3], [5.4, 13.8, 4.5])
# the tail of a whale, curling up on her left, with two flukes
for low, high, m in [([8.6, 6.8, 1.6], [11, 8.8, 4.2], 'fin'), ([10.2, 6.0, .4], [12.6, 8, 2.8], 'fin'), ([12.0, 6.2, -.6], [14.2, 8.4, 1.6], 'fin'), ([13.4, 7.6, -1.2], [15.4, 10.4, .8], 'fin'), ([14.2, 9.8, -1.5], [16.0, 13.0, .3], 'fin'),
                     ([14.4, 12.4, -1.6], [16.2, 14.6, .1], 'navy'), ([15.6, 13.4, -1.6], [18.2, 15.8, 0], 'fin'), ([17.6, 14.6, -1.5], [19.6, 17.2, -.1], 'fin'), ([19, 16, -1.4], [20.2, 18.2, -.2], 'fin'),
                     ([12.6, 13.6, -1.6], [14.8, 15.6, 0], 'fin'), ([11.2, 14.6, -1.5], [13, 16.6, -.1], 'fin'), ([16.6, 12.8, -1.4], [18.6, 13.7, -.2], 'cloth2'), ([12.4, 12.9, -1.4], [14.0, 13.8, -.2], 'cloth2')]:
    f.box('body', m, low, high)
# legs: white socks, buckled shoes
both('body', 'skin', [4.8, 3.4, 6.6], [7.5, 5, 9.4])
both('body', 'cloth', [4.6, 2.9, 6.4], [7.7, 4.0, 9.6])
both('body', 'cloth2', [4.75, 1.4, 6.5], [7.6, 3, 9.5])
both('body', 'navy2', [4.55, 2.6, 6.3], [7.75, 3.0, 9.7])
both('body', 'navy', [4.6, .4, 6.2], [7.7, 1.7, 10.9])
both('body', 'cloth', [5.6, 1.6, 9.8], [6.7, 2.1, 10.7])
both('body', 'navy2', [4.55, 0, 6.1], [7.75, .6, 11])

# ---- arms: puffed sleeves with a band and a bow
f.arms('cloth', [1.0, 19.8, 5.9], [4.5, 24.1, 10.1])
f.arms('cloth2', [.8, 19.4, 5.7], [4.55, 20.4, 10.3])
f.arms('navy', [1.2, 18.6, 6.0], [4.4, 19.6, 10.0])
f.arms('cloth', [.9, 15.6, 5.8], [4.5, 18.7, 10.2])
f.arms('navy', [1.2, 15.0, 6.0], [4.4, 15.8, 10.0])
f.arms('navy2', [1.9, 14.8, 9.9], [3.7, 16.0, 10.5])
f.arms('cloth', [.7, 13.9, 5.6], [4.6, 15.1, 10.4])
f.arms('skin', [1.4, 12.2, 6.5], [4.1, 14.1, 9.5])
# the ladle lies across the hand, so it stands up when the arm is raised
f.box('arm_right', 'wood', [2.35, 12.8, 4.2], [3.25, 13.7, 14.4])
f.box('arm_right', 'wood2', [2.15, 12.6, 3], [3.45, 14.2, 4.4])
f.box('arm_right', 'wood2', [2.0, 11.7, 14.6], [3.6, 12.3, 16.2])
f.box('arm_right', 'wood', [1.6, 12.1, 14.2], [4.0, 12.8, 16.6])
f.box('arm_right', 'wood', [1.4, 12.7, 13.9], [4.2, 14, 14.4])
f.box('arm_right', 'wood', [1.4, 12.7, 16.4], [4.2, 14, 16.9])
f.box('arm_right', 'wood2', [1.1, 12.7, 14.3], [1.7, 14, 16.5])
f.box('arm_right', 'wood2', [3.9, 12.7, 14.3], [4.5, 14, 16.5])
f.box('arm_right', 'skin', [1.2, 12.1, 8.6], [4.2, 14.1, 10.2])
# the bowl of rice, turned back against the raised arm
o = [13.1, 13.4, 10.2]
for m, x, y0, y1, z in [('navy2', 1.3, -.2, .6, 1.3), ('navy', 2.0, .4, 1.3, 2.0), ('navy', 2.4, 1.2, 2.2, 1.7), ('navy', 1.7, 1.2, 2.2, 2.4),
                        ('rice', 1.9, 2.0, 2.6, 1.9), ('rice', 1.4, 2.5, 3.2, 1.3), ('rice', .8, 3.1, 3.7, .7)]:
    f.box('arm_left', m, [o[0] - x, o[1] + y0, o[2] - z], [o[0] + x, o[1] + y1, o[2] + z], turn=('x', 45, o))
f.box('arm_left', 'skin', [11.8, 12.1, 8.6], [14.8, 13.4, 10.1])

f.other_faces(at, face(), {'blink': face('closed'), 'puff': face(puff=True)})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-42, 0), (-45, 14))     # as in eg_guild_figures.js
