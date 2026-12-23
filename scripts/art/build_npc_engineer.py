#!/usr/bin/env python3
"""The head of the engineering department: models and texture.

    python3 scripts/art/build_npc_engineer.py [preview.png]

After the Project Maintainer's GPT drawing of 2026-12-23 (not in the repo, the
script does not read it). The big wrench of the drawing is in the right hand.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#613328', 8), 'hair2': ('#522A22', 7), 'hair3': ('#6E3A2C', 8), 'skin': ('#FFCBA6', 3), 'neck': ('#EDB28B', 4),
    'shirt': ('#E3CCA4', 7), 'shirt2': ('#D3BA90', 7), 'leather': ('#AE5F2C', 8), 'leather2': ('#9C5226', 7),
    'dark': ('#58332A', 5), 'dark2': ('#482923', 4), 'pants': ('#614034', 6), 'copper': ('#E58B55', 8), 'copper2': ('#C97443', 7),
    'gold': ('#EDBB48', 7), 'steel': ('#B9B9C0', 7), 'steel2': ('#93939B', 6), 'glass': ('#70859A', 5), 'sole': ('#3C2620', 3),
}
OIL = ('#8B6A50', '#74543F')
f = Figure('engineer', M)
MID = 16                # mirror: x -> 16 - x


def both(part, material, low, high, **k):
    f.box(part, material, low, high, **k)
    f.box(part, material, [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]], **k)


def stained(material, w, h, spots):
    """A face of w by h units with oil on it: spots in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b, k in spots:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb(OIL[k]) if material != 'leather' else rgb(('#6B3A22', '#54301F')[k])
    return art


# ---- the face, 8 by 8 units
def face(eyes='open', serious=False):
    art = np.zeros((8 * D, 8 * D, 4), 'uint8')
    art[..., 3] = 255
    art[..., :3] = rgb('#FFCBA6')

    def one(x0, y0, x1, y1, colour):        # in units from the top left
        art[round(y0 * D):round(y1 * D), round(x0 * D):round(x1 * D), :3] = rgb(colour)

    def put(x0, y0, x1, y1, colour):        # on both sides
        one(x0, y0, x1, y1, colour)
        one(8 - x1, y0, 8 - x0, y1, colour)
    if eyes == 'closed':
        put(1.0, 5.75, 3.0, 6.0, '#3A1F1A')
    else:
        put(1.0, 5.0, 3.0, 5.25, '#3A1F1A')
        put(1.0, 4.75, 2.25, 5.0, '#3A1F1A')
        put(1.25, 5.25, 2.0, 6.25, '#FBF3EC')
        put(2.0, 5.25, 3.0, 6.25, '#B5673A')
        put(2.0, 5.25, 3.0, 5.5, '#5A2C1C')
        put(2.25, 5.5, 2.75, 5.75, '#5A2C1C')
    if serious:                             # the brows come down in the middle
        put(1.0, 3.75, 2.0, 4.25, '#4A261F')
        put(2.0, 4.0, 3.25, 4.5, '#4A261F')
        one(3.25, 7.0, 4.75, 7.25, '#A8573C')
    else:                                   # one brow up, half a smile
        one(1.0, 3.75, 3.0, 4.25, '#4A261F')
        one(4.75, 3.75, 5.75, 4.25, '#4A261F')
        one(5.5, 3.5, 6.75, 4.0, '#4A261F')
        one(6.5, 3.25, 7.25, 3.75, '#4A261F')
        one(3.0, 7.0, 4.75, 7.25, '#A8573C')
        one(4.75, 6.75, 5.25, 7.0, '#A8573C')
        one(5.25, 6.5, 5.5, 6.75, '#C98062')
        one(2.75, 6.75, 3.0, 7.0, '#C98062')
    one(5.75, 6.75, 6.5, 7.25, '#CF9C7C')   # oil on the cheeks
    one(6.25, 7.0, 7.0, 7.75, '#B98768')
    one(1.0, 7.0, 1.75, 7.5, '#CF9C7C')
    return art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.2, 22.8, 6.2], [9.8, 24, 9.8])
f.box('head', 'hair', [3.4, 30.6, 3.2], [12.6, 32.8, 12.5])
f.box('head', 'hair3', [4.6, 32.6, 4.2], [11.4, 33.3, 11.8])
f.box('head', 'hair2', [3.4, 25.2, 3], [12.6, 31, 5.4])
both('head', 'hair2', [3.1, 27.9, 4], [4.05, 31.6, 11.6])
both('head', 'hair', [2.9, 25, 3.8], [4.05, 28.4, 7.7])
both('head', 'skin', [2.8, 26.3, 7.7], [4, 28.2, 9.2])
# shaggy ends: back, then the sides
for i in range(8):
    x = 2.9 + i * 1.28
    low = 24.1 + (.9, 0, .5, -.3, .2, -.2, .6, 1)[i]
    f.box('head', ('hair', 'hair3', 'hair2')[i % 3], [x, low, 2.3 + (i % 2) * .35], [x + 1.24, low + 4.6, 4.3])
    f.box('head', ('hair2', 'hair', 'hair3')[i % 3], [x + .1, 28.4 - (i % 3) * .4, 2.5 - (i % 2) * .3], [x + 1.2, 31.9, 4])
for i, (z, low) in enumerate([(3.6, 24.7), (4.9, 24.2), (6.1, 25)]):
    both('head', ('hair3', 'hair', 'hair2')[i], [2.4 + (i % 2) * .3, low, z], [3.6, low + 3.2, z + 1.25])
both('head', 'hair3', [2.7, 28.2, 5], [3.4, 30.2, 7.2])
both('head', 'hair', [2.8, 27.7, 9.2], [4.05, 30, 10.6])
both('head', 'hair2', [3.3, 25, 9], [4.05, 28, 10.6])
# the fringe is parted: x from, x to, lower end, how far forward, material
for x0, x1, y, z, m in [(3.3, 4.6, 24.8, 12.9, 'hair2'), (4.5, 5.6, 26.9, 13.0, 'hair'), (5.5, 6.6, 28.1, 12.85, 'hair3'), (6.5, 7.6, 29.2, 12.7, 'hair'),
                        (9.2, 10.4, 30, 12.7, 'hair2'), (10.3, 11.5, 29.3, 13.0, 'hair'), (11.4, 12.7, 24.9, 12.9, 'hair2')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32, z])
f.box('head', 'hair', [2.9, 24.5, 10.4], [3.9, 28.6, 12.3])
f.box('head', 'hair3', [12.1, 24.6, 10.4], [13.1, 28.6, 12.3])
f.box('head', 'hair3', [11.7, 25.4, 12.7], [12.4, 28.6, 13.2])
f.box('head', 'hair3', [3.7, 25.6, 12.7], [4.3, 28.8, 13.2])
# goggles, pushed up
f.box('head', 'dark2', [2.75, 29.6, 2.1], [13.25, 30.9, 13.1])
for x in (3.6, 10.8):
    f.box('head', 'gold', [x, 29.45, 1.95], [x + .9, 31.05, 2.3])
both('head', 'gold', [2.6, 29.45, 9.6], [2.95, 31.05, 10.5])
shine = np.zeros((round(1.5 * D), round(1.7 * D), 4), 'uint8')
shine[..., 3] = 255
shine[..., :3] = rgb('#70859A')
for x, y in ((4, 0), (3, 1), (4, 1), (2, 2), (3, 2), (1, 3), (5, 3)):
    shine[y, x, :3] = rgb('#A9BFD0')
shine[-1, :, :3] = rgb('#5C7084')
for x in (4.9, 8.6):
    y, z = 29.5, 13
    f.box('head', 'glass', [x + .4, y + .4, z], [x + 2.1, y + 1.9, z + .9], paint={'south': shine})
    f.box('head', 'copper', [x, y, z], [x + 2.5, y + .45, z + 1.2])
    f.box('head', 'copper', [x, y + 1.85, z], [x + 2.5, y + 2.3, z + 1.2])
    f.box('head', 'copper2', [x, y + .4, z], [x + .45, y + 1.9, z + 1.2])
    f.box('head', 'copper2', [x + 2.05, y + .4, z], [x + 2.5, y + 1.9, z + 1.2])
    for a, b in ((0, 0), (2.15, 0), (0, 1.95), (2.15, 1.95)):
        f.box('head', 'gold', [x + a, y + b, z + 1.1], [x + a + .35, y + b + .35, z + 1.35])
f.box('head', 'copper2', [7.3, 30.4, 13.1], [8.7, 30.9, 13.8])

# ---- body
f.box('body', 'shirt', [4.2, 12, 6.1], [11.8, 24, 9.9])
f.box('body', 'neck', [7.1, 22.5, 9.8], [8.9, 24.1, 10.05])
f.box('body', 'shirt2', [5.9, 23.6, 5.8], [10.1, 24.5, 6.6])
both('body', 'shirt2', [5.7, 23.6, 6.2], [6.3, 24.5, 10])
for x, a in ((6.55, 22.5), (9.45, -22.5)):
    f.box('body', 'shirt', [x - .55, 22.3, 9.8], [x + .55, 24.4, 10.45], turn=('z', a))
both('body', 'dark', [4.9, 21.4, 9.8], [6.0, 24.1, 10.45])
both('body', 'dark', [4.9, 24, 5.7], [6.0, 24.35, 10.45])
both('body', 'dark', [4.9, 16, 5.6], [6.0, 24.1, 6.2])
f.box('body', 'dark', [5.2, 19.6, 5.45], [10.8, 20.7, 6.2])
both('body', 'copper', [5.2, 19.85, 5.25], [5.8, 20.45, 5.6])
f.box('body', 'leather', [5, 17, 9.9], [11, 21.9, 10.6])
both('body', 'copper', [5.1, 21.3, 10.5], [5.8, 22, 10.85])
f.box('body', 'leather2', [6.2, 18, 10.5], [9.8, 20.7, 10.95])
f.box('body', 'leather', [6.1, 20.1, 10.5], [9.9, 20.8, 11.05])
both('body', 'gold', [6.3, 20.25, 11], [6.75, 20.7, 11.2])
s = [9.35, 22.75, 10.6]                 # the guild's star, on the left
for angle, long in ((0, .95), (45, .7)):
    for w, h in ((.2, long), (long, .2)):
        f.box('body', 'gold', [s[0] - w, s[1] - h, 10.4], [s[0] + w, s[1] + h, 10.8 if angle == 0 else 10.72], turn=('z', angle, s) if angle else None)
f.box('body', 'gold', [s[0] - .32, s[1] - .32, 10.4], [s[0] + .32, s[1] + .32, 10.95])
# belt
f.box('body', 'dark2', [3.9, 15.8, 5.7], [12.1, 17.3, 10.8])
both('body', 'dark', [5, 15.6, 10.6], [5.7, 17.5, 11.05])
f.box('body', 'copper', [7.1, 15.6, 10.7], [8.9, 17.5, 11.15])
f.box('body', 'dark2', [7.55, 16.05, 11.05], [8.45, 17.05, 11.25])
# the apron below it
oil = [(4.4, 3.6, 1.5, 1.7, 1), (5.4, 3, 1, 2.6, 1), (3.9, 4.6, 1, 1, 0), (1.4, 3.6, .7, .7, 0), (6.2, 4.6, .7, .8, 0)]
f.box('body', 'leather', [4, 8.6, 9.8], [12, 16, 10.9], paint={'south': stained('leather', 8, 7.4, oil)})
both('body', 'leather2', [3.5, 8.9, 5.5], [4.4, 15.9, 10.6])
both('body', 'leather2', [3.5, 9, 5.3], [5.3, 15.9, 6])
f.box('body', 'leather', [5.9, 10, 5], [10.1, 15.9, 5.8])
both('body', 'gold', [4.4, 9, 10.8], [4.9, 9.5, 11.1])
# pouches and what is in them
f.box('body', 'dark', [2.9, 12.4, 9.2], [5.5, 15.2, 11.7])
f.box('body', 'dark2', [2.8, 14.4, 9.1], [5.6, 15.3, 11.9])
f.box('body', 'dark', [10.9, 12.6, 9.2], [13.1, 15.2, 11.6])
f.box('body', 'dark2', [10.8, 14.4, 9.1], [13.2, 15.3, 11.8])
for x, y, z in ((3.2, 14.6, 11.8), (4.7, 14.6, 11.8), (4, 13.2, 11.6), (11.8, 14.6, 11.7)):
    f.box('body', 'gold', [x, y, z], [x + .45, y + .45, z + .25])
f.box('body', 'steel', [3.35, 15, 10.2], [4.05, 16.9, 10.8])
f.box('body', 'steel', [2.95, 16.7, 10.1], [3.45, 17.9, 10.9])
f.box('body', 'steel', [3.95, 16.7, 10.1], [4.45, 17.9, 10.9])
f.box('body', 'gold', [4.75, 15, 10.4], [5.35, 17, 11], turn=('z', -22.5))
f.box('body', 'steel', [11.2, 15, 10.2], [11.8, 17.7, 10.6])
f.box('body', 'steel2', [11.2, 17.1, 10.2], [12.8, 17.7, 10.6])
# legs
f.box('body', 'pants', [4.1, 11.8, 6], [11.9, 16, 10])
both('body', 'pants', [4.4, 5, 6.2], [7.85, 12.2, 9.8])
both('body', 'dark', [4.1, 4.8, 5.9], [7.95, 6.7, 10.1])
both('body', 'dark', [4.4, 1.6, 6.2], [7.85, 5, 9.8])
both('body', 'dark2', [4.25, 2.7, 6.05], [7.9, 3.6, 9.95])
for x in (4.6, 6.9):
    both('body', 'copper', [x, 2.9, 9.9], [x + .4, 3.35, 10.15])
both('body', 'dark', [4.2, .6, 6], [7.9, 2.2, 11.1])
both('body', 'sole', [4.1, 0, 5.9], [7.95, .7, 11.3])

# ---- arms, hanging; the game bends them at the shoulder
sleeve = stained('shirt', 3.2, 5.2, [(.6, 2.4, 1.2, 1.2, 0), (1.2, 2, 1, .9, 1), (.3, 3.2, .7, .5, 0)])
hand = stained('skin', 2.7, 4.7, [(.4, 2.2, .8, .8, 0), (.9, 2.7, 1, .9, 1), (1.7, 1.2, .6, .6, 0), (0, 3.7, .7, .6, 0)])
back = stained('skin', 3.2, 4.7, [(.8, 1.4, .9, .8, 0), (1.4, 1.9, .9, 1.1, 1), (.2, 3.6, .8, .6, 0)])
for part, flip in (('arm_right', False), ('arm_left', True)):
    def arm(material, low, high, **k):
        if flip:
            low, high = [MID - high[0], low[1], low[2]], [MID - low[0], high[1], high[2]]
        f.box(part, material, low, high, **k)
    arm('shirt', [1.2, 18.8, 6.1], [4.4, 24, 9.9], paint=None if flip else {'south': sleeve})
    arm('shirt2', [.8, 16.9, 5.8], [4.5, 19.1, 10.2])
    arm('shirt', [.95, 18.6, 5.95], [4.45, 19.5, 10.05])
    arm('skin', [1.4, 12.3, 6.4], [4.1, 17, 9.6], paint={'south': hand[:, ::-1] if flip else hand, 'east' if flip else 'west': back})
# the big wrench: across the hand, so it stands up when the arm is raised
y = 12.7
f.box('arm_right', 'steel', [2.1, y, 4.6], [3.3, y + 1.2, 14])
f.box('arm_right', 'steel2', [2.0, y + .35, 9.8], [3.4, y + .85, 13.2])
f.box('arm_right', 'steel', [1.6, y - .1, 13.8], [3.8, y + 1.3, 15.2])
f.box('arm_right', 'steel', [1.1, y - .1, 14.8], [2.0, y + 1.3, 17])
f.box('arm_right', 'steel', [3.4, y - .1, 14.8], [4.3, y + 1.3, 17])
f.box('arm_right', 'skin', [1.2, 12.1, 8.6], [4.2, 14.2, 10.3])

f.other_faces(at, face(), {'blink': face('closed'), 'serious': face(serious=True)})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-42, 0), (-40, 16))     # as in eg_guild_figures.js
