#!/usr/bin/env python3
"""The quartermaster: models and texture.

    python3 scripts/art/build_npc_quartermaster.py [preview.png]

After rena's drawing of 2026-12-24, chosen by the Project Maintainer (not in the
repo, the script does not read it). The ledger lies on the left arm.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Face, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#46393F', 5), 'hair2': ('#392E34', 5), 'hair3': ('#54464C', 5), 'skin': ('#FBD3B4', 2), 'neck': ('#E3B496', 3), 'coat': ('#A89E9F', 5), 'coat2': ('#968C8E', 5), 'dark': ('#463C42', 4), 'dark2': ('#372F35', 4),
    'red': ('#93303F', 6), 'red2': ('#7A2533', 5), 'gold': ('#E8B048', 7), 'gold2': ('#BC8736', 6), 'shoe': ('#443A40', 4), 'sole': ('#2D262B', 3), 'page': ('#F2E2C2', 5), 'seal': ('#C24A4A', 6),
}
f = Figure('quartermaster', M)


def spotted(material, w, h, spots):
    """A face of w by h units with stains on it: spots in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b, colour in spots:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb(colour)
    return art


# ---- the face
def face(kind='plain'):
    a = Face('#FBD3B4')
    lid = '#2C2228'
    if kind == 'worry':                     # looks away: something is on the mind
        a.one(1.0, 4.25, 2.0, 4.5, lid)
        a.one(2.0, 4.0, 3.0, 4.25, lid)
        a.one(5.0, 4.0, 6.0, 4.25, lid)
        a.one(6.0, 4.25, 7.0, 4.5, lid)
        for x in (1.0, 5.0):
            a.one(x, 5.0, x + 2, 5.25, lid)
            a.one(x, 5.25, x + 2, 6.25, '#FFF8F2')
            a.one(x, 5.25, x + .75, 6.25, '#9C2433')
        a.one(3.5, 7.0, 4.5, 7.25, '#B8574E')
        a.one(6.75, 5.75, 7.25, 6.5, '#BFE0F5')
        return a.art
    a.both(1.0, 4.0, 2.25, 4.25, lid)
    a.both(2.25, 4.25, 3.0, 4.5, lid)
    if kind == 'blink':
        a.both(1.25, 5.75, 3.0, 6.0, lid)
        a.both(1.0, 5.5, 1.25, 5.75, lid)
    else:
        a.both(1.0, 4.75, 3.0, 5.25, lid)
        a.both(1.25, 5.25, 2.0, 6.25, '#FFF8F2')
        a.both(2.0, 5.25, 3.0, 5.75, '#7E1826')
        a.both(2.0, 5.75, 3.0, 6.25, '#C03546')
    a.one(3.5, 7.0, 4.5, 7.25, '#B8574E')
    a.one(4.5, 6.75, 4.75, 7.0, '#B8574E')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 30.8, 3.5], [12.4, 32.4, 12.3])
f.box('head', 'hair2', [3.3, 25, 2.9], [12.7, 31.8, 5])
f.box('head', 'hair', [4.2, 24, 3.2], [11.8, 26, 4.8])
f.box('head', 'hair3', [5, 26, 2.4], [11, 31, 3.2])
f.both('head', 'hair', [3.0, 28, 4], [4.05, 32, 11.4])
f.both('head', 'hair2', [2.7, 27, 4], [4.0, 30.6, 7])
f.both('head', 'skin', [3.1, 26, 7.2], [4, 28.2, 9])
for x0, x1, y, z, m in [(4.7, 5.9, 28.9, 12.85, 'hair'), (5.8, 7.0, 28.5, 13.0, 'hair3'), (6.9, 8.1, 28.8, 12.85, 'hair2'), (8.0, 9.2, 28.4, 13.0, 'hair'), (9.1, 10.3, 28.8, 12.85, 'hair3'), (10.2, 11.3, 29.0, 12.95, 'hair')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.2, z])
f.both('head', 'hair', [3.4, 24.0, 11], [4.8, 32, 12.9])
f.both('head', 'hair2', [3.0, 27.6, 10.8], [3.7, 31.4, 13.0])
# the bun, tied with a red band: higher than one model may be, so a part of its own
f.box('top', 'red', [5.7, 32.2, 3.8], [10.3, 33.3, 8.6])
for low, high, m in [([5.2, 33.1, 3.2], [10.8, 34.2, 9.2], 'hair2'), ([4.6, 33.9, 2.4], [11.4, 37.0, 9.8], 'hair'), ([5.4, 36.8, 3.2], [10.6, 38.0, 9.0], 'hair3'), ([6.6, 37.8, 4.4], [9.4, 38.5, 7.8], 'hair'),
                     ([4.0, 34.6, 3.6], [12.0, 36.3, 8.6], 'hair2'), ([5.6, 34.5, 1.8], [10.4, 36.4, 10.4], 'hair2')]:
    f.box('top', m, low, high)
for x, y, z in [(4.9, 35.3, 9.7), (7.4, 35.6, 10.3), (9.0, 34.2, 9.7), (6.2, 36.9, 8.9)]:
    f.box('top', 'hair3', [x, y, z], [x + 1.6, y + 1.1, z + .3])

# ---- body: a grey coat with two rows of buttons
f.box('body', 'coat', [4.3, 15.4, 5.9], [11.7, 24.1, 10.1])
f.both('body', 'dark', [5.2, 23.4, 5.8], [7.2, 25.2, 10.4])
f.both('body', 'coat2', [5.0, 23.2, 5.7], [6.6, 25.0, 10.6])
f.box('body', 'dark', [6, 23.2, 5.7], [10, 25, 6.6])
f.both('body', 'dark', [5.2, 16, 10], [5.6, 23.4, 10.35])
f.both('body', 'dark', [4.9, 16, 5.6], [5.4, 22, 6])
f.box('body', 'red', [7.2, 22.8, 10.1], [8.8, 24.0, 10.9])
f.both('body', 'red2', [6.6, 21.0, 10.1], [7.9, 22.9, 10.6])
for y in (17.4, 19.2):
    f.both('body', 'gold', [6.2, y, 10], [6.9, y + .7, 10.4])
f.badge(10.4, 21.8, 10.3, 'gold', size=1.45)
f.box('body', 'dark2', [4.0, 14.6, 5.6], [12.0, 16.0, 10.5])
f.box('body', 'gold', [7.1, 14.4, 10.3], [8.9, 16.2, 10.9])
f.box('body', 'dark2', [7.6, 14.9, 10.5], [8.4, 15.7, 10.97])
f.skirt([(11, 14.8, 4.0, 2.5, 'dark2', 'dark'), (7, 11.2, 4.5, 3.1, 'dark2', 'dark'), (4.4, 7.2, 5.0, 3.7, 'dark2', 'dark')])
f.coat([(12.4, 14.8, 4.5, 3.0, .15, 'coat'), (9.0, 12.5, 5.0, 3.6, .5, 'coat'), (5.4, 9.1, 5.5, 4.2, 1.0, 'coat')])
for y0, y1, w, d in [(12.4, 14.8, 4.5, 3.0), (9.0, 12.5, 5.0, 3.6), (6.2, 9.1, 5.5, 4.2)]:
    f.both('body', 'dark', [9.6 - w, y0, 7.6 + d], [10.1 - w, y1, 8.16 + d])
    f.both('body', 'dark', [9.6 - w, y0, 7.84 - d], [10.1 - w, y1, 8.4 - d])
f.both('body', 'dark', [2.45, 6.2, 3.7], [6.2, 6.9, 12.32])
f.both('body', 'gold', [3.9, 6.2, 12.2], [4.6, 6.9, 12.6])
for y in (11.0, 13.0):
    f.both('body', 'gold', [6.3, y, 10.8], [7.0, y + .7, 11.75 if y < 12 else 11.35])
# the ring of keys on the left hip
for low, high in [([10.2, 13.8, 11.4], [11.9, 14.2, 11.8]), ([10.2, 11.8, 11.4], [11.9, 12.2, 11.8]), ([10.0, 12, 11.4], [10.4, 14, 11.8]), ([11.7, 12, 11.4], [12.1, 14, 11.8]), ([10.8, 14, 10.4], [11.3, 15.2, 11.7])]:
    f.box('body', 'gold2', low, high)
for x, y, z in [(9.8, 8.8, 11.8), (10.6, 8.2, 12.1), (11.4, 8.6, 11.8), (12.1, 9.2, 11.6)]:
    f.box('body', 'gold2', [x, y, z], [x + .4, 12, z + .4])
    f.box('body', 'gold2', [x + .3, y, z + .02], [x + .95, y + .8, z + .38])
# legs
f.both('body', 'dark2', [4.6, 2, 6.5], [7.6, 5, 9.5])
f.both('body', 'shoe', [4.4, 2.4, 6.2], [7.8, 3.6, 9.8])
f.both('body', 'gold', [5.8, 2.7, 9.7], [6.5, 3.3, 10.05])
f.both('body', 'shoe', [4.4, .6, 6.2], [7.8, 1.9, 11])
f.both('body', 'sole', [4.35, 0, 6.1], [7.85, .7, 11.1])

# ---- arms: shoulder pieces and red cuffs
f.arms('coat', [1.4, 16.6, 6.2], [4.4, 24, 9.8])
f.arms('coat2', [.9, 22, 5.8], [4.6, 24.4, 10.2])
f.arms('coat', [1.1, 15.8, 5.95], [4.45, 17.6, 10.05])
f.arms('red', [.8, 13.8, 5.7], [4.55, 16.0, 10.3])
f.arms('gold', [2.3, 14.5, 10.2], [3.1, 15.3, 10.6])
f.arms('skin', [1.4, 12.0, 6.5], [4.1, 14.0, 9.5])
# the ledger flat on the left hand, six old slips between its pages
o = [13.0, 12.6, 10.4]
for m, a, b, c, y0, y1 in [('dark', 2.6, 2.6, 3.2, 0, .35), ('page', 2.4, 2.4, 3.0, .3, 1.3), ('dark', 2.6, 2.6, 3.2, 1.25, 1.6), ('red', -2.2, 2.75, 3.25, -.05, 1.65)]:
    f.box('arm_left', m, [o[0] - a, o[1] + y0, o[2] - c], [o[0] + b, o[1] + y1, o[2] + c], turn=('x', 45, o))
for i in range(6):
    f.box('arm_left', 'page', [o[0] - 2.2 + i * .62, o[1] + .5 + i % 2 * .3, o[2] + 2.8], [o[0] - 1.75 + i * .62, o[1] + .72 + i % 2 * .3, o[2] + 3.9], turn=('x', 45, o))
for a, b in ((-2.65, 2.4), (-2.65, -3.25)):
    f.box('arm_left', 'gold', [o[0] + a, o[1] + 1.2, o[2] + b], [o[0] + a + .9, o[1] + 1.7, o[2] + b + .85], turn=('x', 45, o))
f.box('arm_left', 'skin', [11.8, 11.5, 8.4], [14.6, 12.7, 10.4])

f.other_faces(at, face(), {'blink': face('blink'), 'worry': face('worry')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-40, 14), (-45, 14))     # as in eg_guild_figures.js
