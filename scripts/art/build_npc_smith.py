#!/usr/bin/env python3
"""The old master of the forge (老師傅): models and texture.

    python3 scripts/art/build_npc_smith.py [preview.png]

After the Project Maintainer's drawing of 2026-12-23 (not in the repo, the
script does not read it). The hammer of the drawing is in the right hand.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#7D7576', 9), 'hair2': ('#5B5557', 8), 'white': ('#D5CCC5', 7), 'beard': ('#ABA29D', 8), 'beard2': ('#928A87', 7), 'brow': ('#524C50', 4),
    'skin': ('#E6B08C', 5), 'neck': ('#CB946F', 5), 'shirt': ('#524D52', 6), 'shirt2': ('#444045', 5), 'cuff': ('#918888', 7),
    'apron': ('#5C4438', 7), 'apron2': ('#4D392F', 6), 'edge': ('#A87B55', 9), 'strap': ('#7A5540', 7), 'belt': ('#644534', 6), 'gold': ('#D3A24C', 8),
    'pants': ('#403A3D', 5), 'boot': ('#614838', 6), 'sole': ('#3C2C24', 3), 'steel': ('#67636B', 7), 'steel2': ('#817D86', 6), 'wood': ('#8A5B38', 7), 'dark': ('#2C2526', 3),
}
f = Figure('smith', M)
MID = 16                # mirror: x -> 16 - x


def both(part, material, low, high, **k):
    f.box(part, material, low, high, **k)
    f.box(part, material, [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]], **k)


def marked(material, w, h, marks):
    """A face of w by h units with burns on it: marks in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b, colour in marks:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb(colour)
    return art


# ---- the face, 8 by 8 units; brows and beard are boxes in front of it
def face(eyes='open', listen=False):
    art = Figure.patches('face', rgb('#E6B08C'), 4)[:8 * D, :8 * D].copy()

    def one(x0, y0, x1, y1, colour):        # in units from the top left
        art[round(y0 * D):round(y1 * D), round(x0 * D):round(x1 * D), :3] = rgb(colour)

    def put(x0, y0, x1, y1, colour):        # on both sides
        one(x0, y0, x1, y1, colour)
        one(8 - x1, y0, 8 - x0, y1, colour)
    put(2.75, 5.25, 3.0, 5.5, '#C68F6B')    # bags under the eyes
    put(1.75, 5.5, 2.75, 5.75, '#C68F6B')
    one(3.5, 4.25, 4.5, 5.5, '#DDA47F')     # the nose
    one(3.25, 5.25, 4.75, 5.5, '#CB9470')
    put(1.25, 2.25, 3.25, 2.5, '#D59E7A')   # lines on the forehead
    if eyes == 'closed':
        put(1.0, 4.5, 3.0, 4.75, '#5A3C30')
    else:                                   # half shut, always
        put(1.0, 4.25, 3.0, 4.75, '#EFE8E2')
        put(1.75, 4.25, 2.75, 4.75, '#2B2424')
        put(1.0, 4.75, 3.0, 5.0, '#D09A76')
    if listen:                              # eyes shut, all of the face at work
        put(3.25, 3.0, 3.5, 4.0, '#B67F5D')
        put(0.5, 4.25, 0.75, 4.5, '#C08A67')
        put(0.5, 4.75, 0.75, 5.0, '#C08A67')
        one(1.5, 1.75, 6.5, 2.0, '#CC9571')
    one(2.75, 6.25, 5.25, 7.25, '#B98262')  # the mouth, between the beards
    one(3.0, 6.5, 5.0, 6.75, '#5F3D32')
    return art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [5.4, 22.6, 5.4], [10.6, 24, 9.95])
both('head', 'brow', [4.7, 27.75, 11.9], [7.2, 28.65, 12.7])
both('head', 'skin', [2.95, 26.4, 7.2], [4.05, 28.7, 9])
both('head', 'neck', [2.85, 27, 7.7], [3.1, 28, 8.5])
f.box('head', 'hair', [3.5, 31.2, 3.5], [12.5, 32.8, 12.5])
f.box('head', 'hair2', [4.8, 32.6, 4.4], [11.2, 33.2, 11.4])
f.box('head', 'hair', [7, 33, 6], [9.2, 33.6, 9.6])
f.box('head', 'hair2', [3.4, 25.6, 3.1], [12.6, 31.8, 4.8])
both('head', 'hair2', [3.15, 25.8, 3.8], [4.05, 29, 7.2])
both('head', 'hair', [3.1, 28.7, 3.8], [4.05, 32.2, 12])
both('head', 'white', [2.95, 30.2, 5.4], [3.5, 31.2, 11.8])
both('head', 'hair2', [3, 26.2, 9], [4.05, 29, 10.4])
for i in range(7):                          # the back, in locks
    x = 3.3 + i * 1.35
    f.box('head', ('hair', 'hair2', 'hair')[i % 3], [x, 28.6 - (i * 5 % 4) * .4, 2.6 - (i % 2) * .25], [x + 1.3, 32.5, 3.6])
    f.box('head', ('hair2', 'hair')[i % 2], [x + .05, 25.3 + (i * 3 % 4) * .4, 2.8], [x + 1.25, 28.8, 3.7])
for x, y in ((4.8, 29.6), (7.4, 30.4), (9.7, 29.2)):
    f.box('head', 'white', [x, y, 2.2], [x + 1.1, y + 1.7, 3.2])
# the front: x from, x to, lower end, how far forward, material
for x0, x1, y, z, m in [(3.3, 5.0, 29.7, 12.9, 'hair'), (4.9, 6.4, 30.7, 12.8, 'hair'), (6.3, 7.4, 30.5, 13.0, 'hair2'), (7.3, 8.4, 29.7, 13.15, 'white'),
                        (8.3, 9.7, 30.8, 13.0, 'white'), (9.6, 11.2, 30.5, 13.1, 'white'), (11.1, 12.7, 29.6, 12.9, 'hair')]:
    f.box('head', m, [x0, y, 11.8], [x1, 32.9, z])
both('head', 'hair', [3.15, 28.6, 11], [4.05, 30.4, 12.4])
# the beard
both('head', 'beard2', [3.7, 24, 8.8], [4.4, 26.4, 12.3])
f.box('head', 'beard', [3.9, 23.7, 11.7], [12.1, 24.9, 12.7])
both('head', 'beard2', [3.9, 24.8, 11.8], [5.0, 26.3, 12.55])
both('head', 'beard', [4.9, 24.6, 11.8], [6.8, 25.7, 12.8])
both('head', 'beard2', [5.8, 25.2, 11.8], [6.8, 26.3, 12.95])
f.box('head', 'white', [6.4, 25.75, 11.8], [9.6, 26.5, 13.05])
f.box('head', 'white', [6.5, 23.1, 11.6], [9.5, 24.85, 13.0])
f.box('head', 'beard2', [4.4, 23.4, 9.2], [11.6, 24.2, 12])

# ---- body
f.box('body', 'shirt', [3.8, 12, 5.9], [12.2, 24, 10.1])
f.box('body', 'neck', [6.9, 22.2, 10], [9.1, 24.1, 10.3])
f.box('body', 'shirt2', [5.4, 23.5, 5.7], [10.6, 24.5, 6.5])
for x, a in ((6.35, 22.5), (9.65, -22.5)):
    f.box('body', 'shirt2', [x - .7, 21.7, 9.9], [x + .7, 24.3, 10.6], turn=('z', a))
f.box('body', 'apron', [4.9, 14.8, 10], [11.1, 21, 10.9], paint={'south': marked('apron', 6.2, 6.2, [(1, 1.6, 1.4, .3, '#46332A'), (2.8, 3, 1.6, .3, '#46332A'), (.6, 4, 1, .8, '#4A372D'), (4.4, 4.4, 1, .6, '#46332A')])})
both('body', 'strap', [4.5, 20.4, 10], [5.8, 24.2, 10.7])
both('body', 'strap', [4.5, 24, 5.6], [5.8, 24.5, 10.7])
both('body', 'strap', [4.7, 14.6, 5.4], [6, 24.3, 6])
f.box('body', 'strap', [5.9, 19.6, 5.35], [10.1, 20.7, 5.95])
both('body', 'gold', [4.3, 20.2, 10.6], [6, 21.7, 11.15])
both('body', 'strap', [4.75, 20.6, 11], [5.55, 21.3, 11.25])
s = [10, 19.2, 10.9]                        # the guild's star, on the left
for angle, long in ((0, 1.05), (45, .75)):
    for w, h in ((.22, long), (long, .22)):
        f.box('body', 'gold', [s[0] - w, s[1] - h, 10.7], [s[0] + w, s[1] + h, 11.15 if angle == 0 else 11.07], turn=('z', angle, s) if angle else None)
f.box('body', 'gold', [s[0] - .36, s[1] - .36, 10.7], [s[0] + .36, s[1] + .36, 11.3])
# belt
f.box('body', 'belt', [3.4, 13.6, 5.4], [12.6, 15.1, 11.2])
for low, high in (([6.8, 13.3], [9.2, 13.8]), ([6.8, 14.9], [9.2, 15.4]), ([6.8, 13.7], [7.3, 15]), ([8.7, 13.7], [9.2, 15])):
    f.box('body', 'gold', low + [11.1], high + [11.65])
f.box('body', 'gold', [8.2, 14.15, 11.1], [9.7, 14.55, 11.75])
both('body', 'apron2', [5, 13.4, 11.1], [5.7, 15.3, 11.5])
# the apron below it: burnt, torn, lighter where it frays
low = marked('apron', 9.2, 3.8, [(3.6, .3, 2, 2, '#3A2B25'), (4.2, 0, .9, 2.8, '#33261F'), (1.2, .4, .7, .7, '#221B1A'), (7, 2.1, .8, .8, '#221B1A'), (6.6, .5, 1.2, .4, '#46332A'),
                                 (.4, 2.4, 1, .6, '#7C5B45'), (2.4, 2.9, 1.2, .5, '#7C5B45'), (5.6, 3, 1.2, .5, '#7C5B45'), (8, 3.1, .8, .5, '#8E6A4E')])
f.box('body', 'apron', [3.7, 9.4, 10], [12.3, 13.9, 11.25])
f.box('body', 'apron', [3.4, 5.9, 10.2], [12.6, 9.7, 11.5], paint={'south': low})
for x0, x1, y in [(3.4, 4.6, 5.5), (4.6, 5.3, 5.2), (5.9, 8.2, 4.9), (8.2, 9.8, 5.3), (10.4, 11.4, 5.1), (11.4, 12.6, 5.6)]:
    f.box('body', 'edge', [x0, y, 10.3], [x1, 6.1, 11.4])
both('body', 'apron2', [3.2, 6.6, 5.5], [4.3, 13.8, 10.6])
both('body', 'apron2', [3.3, 6.8, 5.1], [5.8, 13.8, 6])
both('body', 'edge', [3.35, 6.4, 5.2], [5.7, 6.9, 5.9])
f.box('body', 'shirt2', [5.6, 8.8, 5.4], [10.4, 13.9, 6.2])
f.box('body', 'apron2', [3, 10, 10.6], [5.4, 13, 12.3])
f.box('body', 'strap', [2.9, 12.2, 10.5], [5.5, 13.3, 12.5])
f.box('body', 'strap', [10.7, 12.2, 11], [12.3, 13.3, 12.1])
f.box('body', 'gold', [10.6, 11.7, 11], [12.4, 12.3, 12.2])
f.box('body', 'apron2', [11, 9, 11.1], [12, 11.8, 11.9])
# legs
both('body', 'pants', [4.1, 4.4, 6.1], [7.9, 12.2, 9.9])
both('body', 'shirt', [3.8, 3.4, 5.8], [8, 5, 10.2])
both('body', 'boot', [4, 1.4, 6], [7.95, 3.6, 10])
both('body', 'boot', [3.8, .6, 5.8], [8, 2.2, 11.6])
both('body', 'sole', [3.75, 0, 5.75], [8, .7, 11.7])

# ---- arms, hanging; the game bends them at the shoulder
torn = marked('shirt', 3.7, 5.2, [(1.2, 2.6, .8, .8, '#2A2527'), (1.6, 3, .7, .7, '#8A6248')])
for part, flip in (('arm_right', False), ('arm_left', True)):
    def arm(material, low, high, **k):
        if flip:
            low, high = [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]]
        f.box(part, material, low, high, **k)
    arm('shirt', [.5, 18.8, 5.9], [4.2, 24, 10.1], paint=None if flip else {'south': torn, 'west': torn[:, ::-1]})
    arm('cuff', [.1, 17, 5.5], [4.3, 19.1, 10.5])
    arm('skin', [.6, 14.6, 6], [4.1, 17.2, 10])
    arm('strap', [.3, 12.7, 5.7], [4.25, 15.5, 10.3])
    arm('belt', [.2, 14.6, 5.6], [4.3, 15.1, 10.4])
    arm('skin', [.5, 10.9, 6], [4.1, 13, 10])
# the hammer lies across the fist, so it stands up when the arm is raised
f.box('arm_right', 'wood', [1.75, 11.4, 3.2], [2.95, 12.6, 14.6])
f.box('arm_right', 'belt', [1.6, 11.25, 3.8], [3.1, 12.75, 6.2])
f.box('arm_right', 'steel', [.9, 9.4, 13.4], [3.8, 14.6, 16.6])
f.box('arm_right', 'steel2', [.7, 9.0, 13.2], [4, 10, 16.8])
f.box('arm_right', 'steel2', [.7, 14, 13.2], [4, 15, 16.8])
f.box('arm_right', 'steel2', [1.7, 11.35, 16.4], [3, 12.65, 17.1])
f.box('arm_right', 'skin', [.4, 10.8, 9.2], [4.2, 13.1, 10.7])

f.other_faces(at, face(), {'blink': face('closed'), 'listen': face('closed', listen=True)})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3, 23, 8), (-46, 0), (-40, 12))     # as in eg_guild_figures.js
