#!/usr/bin/env python3
"""The gunsmith: models and texture.

    python3 scripts/art/build_npc_gunsmith.py [preview.png]

After rena's drawing of 2026-12-24, chosen by the Project Maintainer (not in the
repo, the script does not read it). The eyeglass is on the right eye. The brush
of the drawing is in the right hand, a case held up to the light in the left.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Face, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#A9C9A6', 8), 'hair2': ('#93B592', 8), 'hair3': ('#BFDBB9', 7), 'under': ('#3B6E72', 6), 'under2': ('#325F64', 5), 'skin': ('#F6C39A', 2), 'neck': ('#DDA57E', 3),
    'shirt': ('#F1E0C8', 5), 'shirt2': ('#E0CBB0', 5), 'vest': ('#37593A', 5), 'vest2': ('#2D4A31', 5), 'tie': ('#3A2C30', 4), 'gold': ('#E8B048', 7), 'gold2': ('#BF8733', 6),
    'leather': ('#7A4730', 6), 'leather2': ('#633726', 5), 'boot': ('#6E4330', 6), 'sole': ('#4A2B20', 4), 'glass': ('#8FB4E8', 9), 'steel': ('#9AA0A8', 6), 'cloth': ('#F3E7D2', 5), 'bristle': ('#FFF1D6', 5),
}
f = Figure('gunsmith', M)


def spotted(material, w, h, spots):
    """A face of w by h units with stains on it: spots in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b, colour in spots:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb(colour)
    return art


# ---- the face; the eyeglass lies over the right eye
def face(kind='plain'):
    art = bare(kind)                        # what is behind the glass turns blue
    seen = art[round(4.75 * D):round(6.75 * D), 1 * D:round(3.25 * D), :3]
    seen[:] = (seen * .62 + rgb('#8FB4E8') * .38).astype('uint8')
    art[5 * D:round(5.5 * D), round(1.25 * D):round(1.75 * D), :3] = rgb('#E6F0FF')
    return art


def bare(kind):
    a = Face('#F6C39A')
    lid = '#33242A'
    if kind == 'blink':
        a.both(1.25, 5.75, 3.0, 6.0, lid)
        a.one(5.0, 3.75, 6.75, 4.25, lid)
    elif kind == 'aim':                     # one eye shut, taking aim
        a.one(4.75, 4.5, 5.75, 5.0, lid)
        a.one(5.5, 4.0, 7.0, 4.5, lid)
        a.one(5.0, 5.5, 7.0, 6.0, lid)
        a.one(1.25, 5.25, 3.0, 6.5, '#C77B22')
        a.one(1.75, 5.5, 2.5, 6.25, '#5A3010')
        a.one(3.75, 7.0, 4.25, 7.5, '#C9474A')
        return a.art
    else:
        a.one(5.0, 3.75, 6.75, 4.25, lid)
        a.both(1.25, 4.75, 3.25, 5.25, lid)
        a.both(1.25, 5.25, 2.25, 6.25, '#FBF4EA')
        a.both(2.25, 5.25, 3.0, 5.75, '#8E4F14')
        a.both(2.25, 5.75, 3.0, 6.25, '#D58A2A')
    a.one(3.5, 7.0, 4.75, 7.25, '#A8604A')
    a.one(4.75, 6.75, 5.0, 7.0, '#A8604A')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
# short: long on top, cut close and teal below
f.box('head', 'under', [3.6, 25, 3.4], [12.4, 30, 5])
f.both('head', 'under', [3.5, 26.6, 4], [4.05, 30, 7.4])
f.both('head', 'under2', [3.55, 28, 7], [4.05, 30.4, 11.6])
f.both('head', 'skin', [3.0, 26.4, 7.2], [4, 28.6, 9])
f.box('head', 'hair', [3.2, 30.2, 3], [12.8, 32.8, 12.6])
f.box('head', 'hair3', [4.4, 32.6, 3.8], [11.6, 33.8, 12])
f.box('head', 'hair', [5.8, 33.6, 5], [10.2, 34.5, 10.8])
f.box('head', 'hair2', [3.0, 29, 2.6], [13, 31.6, 4.6])
for x, y, m in [(3.6, 27.8, 'hair'), (5.4, 27.2, 'hair2'), (7.2, 26.8, 'hair3'), (9.0, 27.4, 'hair'), (10.8, 28, 'hair2')]:
    f.box('head', m, [x, y, 2.3], [x + 1.7, y + 4, 3.4])
for x, y, m in [(4.2, 30.4, 'hair3'), (6.4, 31, 'hair'), (8.6, 30.6, 'hair3'), (10.2, 31.2, 'hair')]:
    f.box('head', m, [x, y, 2.0], [x + 1.8, y + 2.2, 3.2])
for z, y, m in [(3.6, 28.8, 'hair'), (5.6, 29.3, 'hair3'), (7.6, 29.6, 'hair2'), (9.4, 29.2, 'hair')]:
    f.both('head', m, [2.6, y, z], [3.6, y + 3, z + 1.9])
# the fringe falls over the eyeglass
for x0, x1, y, z, m in [(3.3, 4.6, 27.2, 12.9, 'hair'), (4.4, 5.7, 28.3, 13.1, 'hair3'), (5.5, 6.8, 28.6, 13.3, 'hair'), (6.6, 7.7, 29.6, 13.1, 'hair3'), (7.5, 8.8, 30.0, 12.95, 'hair2'), (8.6, 10.2, 30.6, 13.1, 'hair'), (10, 12.6, 30.2, 12.9, 'hair3')]:
    f.box('head', m, [x0, y, 11.8], [x1, 33, z])
f.both('head', 'hair2', [2.9, 28.4, 11], [3.7, 31.8, 12.8])
f.box('head', 'under2', [11.9, 26.4, 11], [12.5, 30.4, 12.3])
# the eyeglass and its chain
for low, high in [([4.7, 25.0, 12.3], [7.3, 25.5, 12.95]), ([4.7, 27.4, 12.3], [7.3, 27.9, 12.95]), ([4.5, 25.4, 12.3], [5.0, 27.5, 12.95]), ([7.0, 25.4, 12.3], [7.5, 27.5, 12.95])]:
    f.box('head', 'gold', low, high)
for x, y in [(4.3, 24.8), (4.1, 24.2), (3.9, 23.6), (3.7, 24.3), (3.5, 25.0), (3.3, 25.7)]:
    f.box('head', 'gold2', [x - .2, y - .25, 12.2 - (4.3 - x) * 2.5], [x + .2, y + .3, 12.7 - (4.3 - x) * 2.5])

# ---- body: waistcoat, shirt and tie
f.box('body', 'shirt', [4.4, 20, 6.1], [11.6, 24, 9.9])
f.both('body', 'shirt', [5.7, 23, 6], [7.5, 24.6, 10.4])
f.box('body', 'vest', [4.2, 13.4, 5.9], [11.8, 21.4, 10.1])
f.both('body', 'vest', [4.3, 21, 5.9], [6.2, 24.2, 10.2])
f.box('body', 'vest', [5.8, 21, 5.8], [10.2, 24.1, 6.6])
f.both('body', 'vest2', [5.0, 20.4, 10], [6.8, 23.4, 10.6])
f.both('body', 'vest2', [6.2, 18.8, 10], [7.6, 21.0, 10.55])
f.box('body', 'tie', [7.3, 22.4, 10.1], [8.7, 23.6, 10.9])
f.box('body', 'tie', [7.45, 19.6, 10], [8.55, 22.6, 10.5])
for y in (14.4, 16.2, 18):
    f.box('body', 'gold', [6.9, y, 10], [7.7, y + .8, 10.45])
f.badge(10.4, 21.4, 10.4, 'gold', size=1.5)
f.box('body', 'vest2', [4.1, 15.2, 5.6], [11.9, 16.2, 6.4])
f.box('body', 'gold', [7.2, 14.9, 5.3], [8.8, 16.4, 5.8])
# the belt: tools in pouches on the right, cases in a row on the left
f.box('body', 'leather', [3.9, 12.2, 5.5], [12.1, 14.0, 10.5])
f.box('body', 'gold', [7.0, 12.0, 10.3], [9.0, 14.2, 10.95])
f.box('body', 'leather2', [7.55, 12.5, 10.5], [8.45, 13.7, 11.02])
f.box('body', 'leather2', [3.2, 9.4, 8.8], [6.6, 12.4, 11.4])
f.both('body', 'leather', [3.4, 9.2, 4.6], [6.0, 13.0, 6.2])
f.both('body', 'gold', [4.4, 10.8, 4.4], [5.0, 11.4, 4.8])
for x in (3.7, 5.3):
    f.box('body', 'gold', [x + .1, 10.6, 11.3], [x + .7, 11.2, 11.65])
f.box('body', 'steel', [3.6, 12.2, 9.8], [4.4, 14.8, 10.4])
f.box('body', 'leather2', [4.9, 12.2, 9.9], [5.4, 13.4, 10.5])
f.box('body', 'bristle', [4.7, 13.3, 9.7], [5.6, 14.5, 10.7])
f.box('body', 'leather2', [9.2, 11.4, 10.2], [12.3, 12.6, 11.3])
for i in range(4):
    f.box('body', 'gold', [9.4 + i * .75, 12.4, 10.4], [9.9 + i * .75, 13.7, 11.0])
f.box('body', 'cloth', [10.0, 7.6, 10.3], [12.2, 11.8, 11.1])
f.box('body', 'cloth', [10.6, 6.8, 10.5], [12.4, 11.0, 11.4])
f.box('body', 'vest', [10.55, 7.6, 10.45], [12.45, 8.1, 11.45])
# trousers with a turn-up, laced boots
f.both('body', 'vest2', [4.1, 5.0, 6], [7.95, 12.4, 10])
f.both('body', 'vest', [3.85, 3.8, 5.8], [8.0 - .03, 5.4, 10.2])
f.both('body', 'boot', [4.3, .7, 6.1], [7.8, 4, 9.9])
f.both('body', 'boot', [4.2, .7, 9.6], [7.85, 2.2, 11.4])
f.both('body', 'sole', [4.1, 0, 5.9], [7.9, .8, 11.5])
for y in (2.4, 3.2):
    f.both('body', 'gold2', [5.2, y, 9.8], [6.9, y + .3, 10.1])

# ---- arms: sleeves rolled up
f.arms('shirt', [1.4, 18.2, 6.2], [4.4, 24, 9.8])
f.arms('shirt2', [1.1, 16.6, 5.9], [4.5, 18.6, 10.1])
f.arms('shirt', [1.2, 18.4, 6.05], [4.45, 19.0, 9.95])
f.arms('skin', [1.5, 12.2, 6.4], [4.2, 16.8, 9.6])
# a brush upright in the right hand, a case in the left: turned back against the arms
o = [2.8, 12.7, 10.0]
for m, w, y0, y1 in [('leather2', .3, -1.6, 2.6), ('gold', .5, 2.4, 3.4), ('bristle', .8, 3.3, 5.6), ('bristle', .6, 5.4, 6.2)]:
    f.box('arm_right', m, [o[0] - w, o[1] + y0, o[2] - w], [o[0] + w, o[1] + y1, o[2] + w], turn=('x', 45, o))
f.box('arm_right', 'skin', [1.3, 11.8, 8.6], [4.3, 13.5, 10.6])
o = [13.2, 12.7, 10.0]
for m, w, y0, y1 in [('gold2', .7, .2, .8), ('gold', .6, .7, 3.4), ('gold2', .4, 3.3, 3.5)]:
    f.box('arm_left', m, [o[0] - w, o[1] + y0, o[2] - w], [o[0] + w, o[1] + y1, o[2] + w], turn=('x', 45, o))
f.box('arm_left', 'skin', [11.7, 11.8, 8.6], [14.7, 13.3, 10.6])

f.other_faces(at, face(), {'blink': face('blink'), 'aim': face('aim')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-45, 4), (-45, 12))     # as in eg_guild_figures.js
