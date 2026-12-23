#!/usr/bin/env python3
"""Miyuki (深雪), the head of the kitchen: models and texture.

    python3 scripts/art/build_npc_cook.py [preview.png]

After the Project Maintainer's drawing of 2026-12-23 (not in the repo, the
script does not read it). The ladle of the drawing is in the right hand, the
bowl of rice in the left; the bowl is level when that arm is raised by 45.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#3F4F96', 9), 'hair2': ('#343F80', 8), 'hair3': ('#4A5CA6', 8), 'mid': ('#3C6C9C', 8), 'teal': ('#4A93A8', 9), 'teal2': ('#6CBDBB', 8),
    'skin': ('#FFDCC4', 2), 'neck': ('#EFC3A8', 3), 'cloth': ('#F4ECEB', 6), 'cloth2': ('#E2D7D8', 6), 'shirt': ('#FBF1E6', 5), 'shirt2': ('#EBDDCF', 5),
    'orange': ('#C0633A', 7), 'orange2': ('#A9532F', 6), 'navy': ('#3D4680', 6), 'navy2': ('#313868', 5), 'gold': ('#EDB443', 7),
    'ribbon': ('#456FD8', 7), 'shoe': ('#363D6C', 4), 'sole': ('#272C50', 3), 'wood': ('#9A6236', 8), 'wood2': ('#7C4B29', 7), 'rice': ('#FFFCF4', 4),
}
f = Figure('cook', M)
MID = 16                # mirror: x -> 16 - x


def both(part, material, low, high, **k):
    f.box(part, material, low, high, **k)
    f.box(part, material, [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]], **k)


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
    art[..., :3] = rgb('#FFDCC4')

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
        put(1.25, 5.75, 3.0, 6.0, '#262C5C')
        put(1.0, 5.5, 1.25, 5.75, '#262C5C')
    else:
        put(1.25, 4.75, 3.0, 5.25, '#262C5C')
        put(1.25, 5.25, 2.0, 6.5, '#FBF6F4')
        put(2.0, 5.25, 3.0, 5.75, '#1E5FB8')
        put(2.0, 5.75, 3.0, 6.5, '#2F8DE0')
        put(2.25, 5.5, 2.5, 5.75, '#BFE2FF')
    if puff:                                # brows down in the middle, a pout
        put(2.0, 5.25, 3.0, 5.5, '#262C5C')
        put(1.25, 4.0, 2.25, 4.25, '#343F80')
        put(2.25, 4.25, 3.25, 4.5, '#343F80')
        one(3.5, 7.0, 4.5, 7.25, '#B4524A')
        put(3.25, 7.25, 3.5, 7.5, '#B4524A')
    else:                                   # a wide laugh
        put(2.25, 3.25, 3.25, 3.5, '#343F80')
        put(2.75, 6.5, 3.0, 6.75, '#B5605A')
        one(3.0, 6.75, 5.0, 7.0, '#A34740')
        one(3.0, 7.0, 5.0, 7.25, '#B4504A')
        one(3.25, 7.25, 4.75, 7.75, '#F29A8C')
    return art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.2, 3.6], [12.4, 32.6, 12.4])
f.box('head', 'hair3', [5, 32.4, 8.6], [11, 33.1, 12.6])
f.box('head', 'hair2', [3.4, 24.1, 3], [12.6, 31.6, 5.6])
f.box('head', 'hair', [4.4, 23.5, 2.6], [11.6, 26.6, 4.6])
f.box('head', 'hair2', [6, 22.9, 2.3], [10, 24.2, 4.2])
both('head', 'hair', [3.2, 28, 5], [4.05, 31.8, 11.6])
both('head', 'hair2', [3.1, 24.6, 4.4], [4.05, 28.2, 7.4])
both('head', 'hair3', [2.9, 29, 8.4], [3.6, 31.2, 10.8])
both('head', 'hair2', [3.3, 25.4, 9.2], [4.05, 28.4, 11.6])
both('head', 'skin', [2.9, 26.3, 7.4], [4, 28.2, 8.9])
# the fringe: x from, x to, lower end, how far forward, material
for x0, x1, y, z, m in [(4.6, 5.8, 27.5, 12.9, 'hair'), (5.7, 6.8, 28.3, 12.75, 'hair3'), (6.7, 7.8, 27.0, 13.0, 'hair2'), (7.7, 8.7, 28.8, 12.85, 'hair'),
                        (8.6, 9.6, 29.7, 12.7, 'hair3'), (9.5, 10.6, 28.4, 12.9, 'hair'), (10.5, 11.5, 27.5, 12.75, 'hair2')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.6, z])
f.box('head', 'hair3', [5.2, 29.6, 12.8], [6.6, 31.8, 13.2])
f.box('head', 'hair3', [9.9, 29.8, 12.8], [11.2, 31.8, 13.15])
both('head', 'hair', [3.2, 24.4, 11], [4.7, 32, 12.9])
both('head', 'hair3', [3.0, 26.8, 11.4], [4.0, 30, 13.1])
# the kerchief: a band over the head, stepping down at the sides, full at the back
f.box('head', 'cloth', [3.9, 32.3, 4], [12.1, 34, 9.6])
f.box('head', 'cloth2', [5, 33.8, 4.6], [11, 34.5, 8.8])
f.box('head', 'cloth', [3.2, 29, 2], [12.8, 33.2, 5.4])
f.box('head', 'cloth2', [4.3, 29.6, 1.3], [11.7, 32.5, 2.3])
f.box('head', 'cloth', [3.9, 27.1, 1.8], [12.1, 29.4, 4.2])
f.box('head', 'cloth2', [6.8, 25.9, 1.7], [9.2, 27.5, 3.2])
both('head', 'cloth2', [2.8, 31.2, 4.2], [4.2, 33.2, 9.2])
both('head', 'cloth', [2.4, 29.6, 3.2], [3.7, 31.8, 7.8])
both('head', 'cloth2', [2.2, 28, 2.8], [3.4, 30, 5.8])

# ---- the tail and the locks in front, which follow the head only a third
both('hair', 'ribbon', [5.3, 22.6, 1.3], [7.3, 24.2, 2.6])
f.box('hair', 'ribbon', [7.1, 22.8, 1.1], [8.9, 24, 2.9])
f.box('hair', 'hair2', [6.2, 20.4, 1.2], [9.8, 23, 3.6])
f.box('hair', 'hair', [5.4, 18.4, .8], [10.6, 21.4, 3.7])
f.box('hair', 'mid', [5.6, 16.8, .7], [10.4, 18.9, 3.5])
f.box('hair', 'teal', [6.1, 15.2, .8], [9.9, 17.1, 3.3])
f.box('hair', 'teal2', [6.8, 13.6, 1], [9.2, 15.5, 3])
for x, y, wide, high, m, z in [(5, 18.9, 1.5, 2.2, 'hair3', .5), (7.2, 19.6, 1.6, 2.8, 'hair3', .5), (9.4, 18.5, 1.5, 2.4, 'hair2', .6), (6.2, 17.5, 1.4, 2.2, 'hair', .4),
                               (8.4, 17.1, 1.4, 2.2, 'mid', .4), (5.2, 15.9, 1.3, 1.9, 'teal', .6), (7.3, 15.5, 1.4, 2, 'teal2', .5), (9.3, 15.6, 1.2, 2, 'teal', .6), (7.5, 12.7, 1, 1.6, 'teal2', 1.3)]:
    f.box('hair', m, [x, y, z], [x + wide, y + high, z + 1.4])
both('hair', 'hair', [3.4, 21.8, 10.6], [4.9, 24.7, 12.3])
both('hair', 'hair3', [3.9, 20.2, 10.7], [5.3, 22.6, 12.0])
both('hair', 'mid', [3.5, 18.9, 10.8], [4.8, 20.8, 11.9])
both('hair', 'teal', [4.1, 17.7, 10.9], [5.2, 19.4, 11.8])

# ---- body
f.box('body', 'shirt', [4.4, 18, 6.1], [11.6, 24, 9.9])
f.box('body', 'orange', [4.2, 15, 5.9], [11.8, 22.4, 10.1])
both('body', 'orange', [4.3, 22.2, 5.9], [5.7, 24.15, 10.15])
f.box('body', 'orange2', [5.6, 22.2, 5.9], [10.4, 23.7, 6.5])
f.box('body', 'shirt2', [6, 23.4, 6.1], [10, 24.4, 9.9])
for x, a in ((6.8, 22.5), (9.2, -22.5)):
    f.box('body', 'shirt', [x - .8, 22.7, 9.8], [x + .8, 24.2, 10.6], turn=('z', a))
f.box('body', 'gold', [7.6, 21.5, 10.5], [8.4, 23.7, 11.15])
f.box('body', 'gold', [6.95, 22.2, 10.5], [9.05, 23, 11.1])
f.box('body', 'orange2', [3.8, 14.4, 5.5], [12.2, 16.8, 10.5])
# the apron: bib, straps, band and bow
f.box('body', 'cloth', [5.7, 17.6, 10], [10.3, 21.6, 10.75])
both('body', 'cloth', [5.5, 21, 10], [6.3, 24.3, 10.5])
both('body', 'cloth2', [5.5, 24, 5.7], [6.3, 24.4, 10.5])
both('body', 'cloth2', [5.5, 17.6, 5.6], [6.3, 24.3, 6])
f.box('body', 'cloth2', [4, 16.6, 5.6], [12, 18, 10.95])
both('body', 'cloth', [5.1, 16.4, 4.7], [7.4, 18.3, 5.7], turn=None)
f.box('body', 'cloth2', [7.3, 16.5, 4.5], [8.7, 18, 5.7])
f.box('body', 'cloth', [6, 11, 3.6], [7.3, 16.8, 5.4])
f.box('body', 'cloth', [8.8, 9.8, 3.6], [10.1, 16.8, 5.4])
# the skirt in steps, with pleats, over a darker one
for y0, y1, w, d, a, b in [(13.8, 15.4, 4.1, 2.5, 'navy2', 'navy'), (11.6, 13.85, 4.6, 2.9, 'navy2', 'navy'), (8.8, 11.65, 5.0, 3.4, 'navy2', 'navy'), (6.9, 9.1, 5.2, 3.7, 'sole', 'navy2')]:
    f.box('body', a, [8 - w, y0, 8 - d], [8 + w, y1, 8 + d])
    step = 2 * w / 5
    for i in range(0, 5, 2):
        x = 8 - w + i * step
        f.box('body', b, [x, y0, 8 - d - .3], [x + step, y1, 8 + d + .3])
    f.box('body', b, [8 - w - .3, y0, 6.9], [8 + w + .3, y1, 9.1])
# the apron over it
f.box('body', 'cloth', [4.6, 13.7, 10.2], [11.4, 17, 11.25])
f.box('body', 'cloth', [4.2, 11.4, 10.6], [11.8, 13.9, 11.7])
hem = [(.6, 2.2, 1.6, .7, '#D9C4B2'), (1.2, 1.6, .8, 1.6, '#D9C4B2'), (4.8, 2.4, 1.8, .7, '#DCC9B6'), (5.6, 1.8, .7, 1.5, '#D3B9A2'), (.3, .5, .6, .5, '#E6D6C8'), (3, 3, .8, .5, '#E6D6C8')]
f.box('body', 'cloth', [3.9, 7.9, 11.0], [12.1, 11.6, 12.15], paint={'south': spotted('cloth', 8.2, 3.7, hem)})
WHALE = ['..............', '...s..s.......', '....ss........', '....s.....b.b.', '..........bbb.', '..bbbbb....b..', '.bbbbbbb..bb..', '.bebbbbbbbbb..', '.bbbbbbbbbb...', '..llllbbbb....', '...llllbb.....', '..............']
whale = np.zeros((len(WHALE), len(WHALE[0]), 4), 'uint8')
whale[..., 3] = 255
for j, row in enumerate(WHALE):
    for i, c in enumerate(row):
        whale[j, i, :3] = rgb({'.': '#FBF6F4', 's': '#6FB4EC', 'b': '#3F62B8', 'e': '#1B2450', 'l': '#7C9BDB'}[c])
f.box('body', 'cloth2', [8.1, 10.4, 11.6], [11.6, 13.4, 12.5], paint={'south': whale})
# legs
both('body', 'skin', [4.8, 4.4, 6.6], [7.6, 7.6, 9.4])
both('body', 'cloth', [4.7, 1.8, 6.5], [7.7, 4.9, 9.5])
both('body', 'shoe', [4.45, .5, 6.1], [7.85, 2, 10.9])
both('body', 'sole', [4.4, 0, 6], [7.9, .6, 11])
both('body', 'shoe', [4.55, 1.8, 7.9], [7.8, 2.6, 9.8])
both('body', 'cloth2', [5.3, 1.9, 9.6], [7, 2.1, 10.5])

# ---- arms, hanging; the game bends them at the shoulder
floury = spotted('shirt', 3.1, 5.4, [(1.4, 2.6, 1, 1.1, '#E2CDB4'), (.8, 3.3, 1.1, .8, '#EBDAC6'), (2, 1.2, .6, .6, '#EBDAC6')])
hand = spotted('skin', 2.7, 4.8, [(.6, 1, .8, .6, '#F7C9AE'), (1.4, 2.4, .7, .8, '#F7C9AE')])
for part, flip in (('arm_right', False), ('arm_left', True)):
    def arm(material, low, high, **k):
        if flip:
            low, high = [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]]
        f.box(part, material, low, high, **k)
    arm('shirt', [1.3, 18.6, 6.2], [4.4, 24, 9.8], paint={'south': floury[:, ::-1] if flip else floury})
    arm('shirt2', [.8, 17, 5.8], [4.5, 19, 10.2])
    arm('shirt', [.95, 18.7, 5.95], [4.45, 19.5, 10.05])
    arm('skin', [1.4, 12.4, 6.4], [4.1, 17.2, 9.6], paint={'south': hand[:, ::-1] if flip else hand})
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
for m, x, y0, y1, z in [('wood2', 1.3, -.2, .6, 1.3), ('wood', 2.0, .4, 1.3, 2.0), ('wood', 2.4, 1.2, 2.2, 1.7), ('wood2', 1.7, 1.2, 2.2, 2.4),
                        ('rice', 1.9, 2.0, 2.6, 1.9), ('rice', 1.4, 2.5, 3.2, 1.3), ('rice', .8, 3.1, 3.7, .7)]:
    f.box('arm_left', m, [o[0] - x, o[1] + y0, o[2] - z], [o[0] + x, o[1] + y1, o[2] + z], turn=('x', 45, o))
f.box('arm_left', 'skin', [11.8, 12.1, 8.6], [14.8, 13.4, 10.1])

f.other_faces(at, face(), {'blink': face('closed'), 'puff': face(puff=True)})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-42, 0), (-45, 14))     # as in eg_guild_figures.js
