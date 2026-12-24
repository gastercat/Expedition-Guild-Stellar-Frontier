#!/usr/bin/env python3
"""The guide of the exploration section: models and texture.

    python3 scripts/art/build_npc_guide.py [preview.png]

After rena's drawing of 2026-12-24, chosen by the Project Maintainer (not in the
repo, the script does not read it). The map with the missing page is on the
counter, a compass in the right hand.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Face, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#E8606C', 8), 'hair2': ('#D24E5C', 8), 'hair3': ('#F4767E', 7), 'skin': ('#F8C8A0', 2), 'neck': ('#DEA680', 3), 'coat': ('#E2A033', 7), 'coat2': ('#CA8A28', 6), 'shirt': ('#F2E3CB', 5), 'shirt2': ('#DECBAE', 5),
    'scarf': ('#5B90C4', 7), 'scarf2': ('#4A7CB0', 6), 'strap': ('#5D3A33', 5), 'leather': ('#7C4A36', 6), 'short': ('#5F4038', 5), 'pack': ('#B08E64', 7), 'pack2': ('#98784F', 6), 'gold': ('#ECB548', 7), 'gold2': ('#C48E38', 6),
    'sock': ('#F0DFC4', 5), 'boot': ('#75483A', 6), 'mud': ('#A66F42', 7), 'sole': ('#4B3B36', 4), 'map': ('#F0DDB6', 5), 'blue': ('#3D6C9E', 6),
}
f = Figure('guide', M)


def spotted(material, w, h, spots):
    """A face of w by h units with stains on it: spots in units from the top left."""
    art = Figure.patches(material, rgb(M[material][0]), M[material][1])[:round(h * D), :round(w * D)].copy()
    for x, y, a, b, colour in spots:
        art[round(y * D):round((y + b) * D), round(x * D):round((x + a) * D), :3] = rgb(colour)
    return art


# ---- the face: freckles
def face(kind='plain'):
    a = Face('#F8C8A0')
    lid = '#3A2228'
    for x, y in ((1.0, 6.5), (1.75, 6.75), (1.25, 7.0)):
        a.both(x, y, x + .25, y + .25, '#D98E68')
    if kind == 'oops':                      # caught: a wide smile, eyes shut
        a.both(1.25, 5.25, 2.75, 5.5, lid)
        a.both(1.0, 5.5, 1.5, 6.0, lid)
        a.both(2.5, 5.5, 3.0, 6.0, lid)
        a.one(3.25, 6.5, 4.75, 7.25, '#C9474A')
        a.one(3.5, 7.0, 4.5, 7.25, '#F27F78')
        a.one(6.75, 4.0, 7.25, 4.75, '#BFE0F5')
        return a.art
    a.both(1.0, 4.0, 2.75, 4.25, '#7E2F38')
    if kind == 'blink':
        a.both(1.25, 5.75, 3.0, 6.0, lid)
        a.both(1.0, 5.5, 1.25, 5.75, lid)
    else:
        a.both(1.0, 4.75, 3.0, 5.25, lid)
        a.both(1.25, 5.25, 2.0, 6.25, '#FFFAF2')
        a.both(2.0, 5.25, 3.0, 5.75, '#1F7178')
        a.both(2.0, 5.75, 3.0, 6.25, '#3BA6A6')
    a.one(3.5, 7.0, 4.5, 7.25, '#B85A4E')
    a.both(3.25, 6.75, 3.5, 7.0, '#B85A4E')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.4, 31.0, 3.3], [12.6, 32.8, 12.4])
f.box('head', 'hair3', [4.6, 32.6, 4], [11.4, 33.6, 12])
f.box('head', 'hair', [6, 33.4, 5.2], [10, 34.1, 10.4])
f.box('head', 'hair2', [3.1, 24.4, 2.8], [12.9, 32, 5])
f.both('head', 'hair', [2.9, 27.6, 4], [4.05, 32.2, 11.8])
f.both('head', 'hair2', [2.8, 24.8, 4], [4.0, 28, 7])
f.both('head', 'skin', [3.0, 26, 7.4], [4, 28, 9])
# tufts that stick out everywhere: [low, high] and the way they lean
for low, high, m, a in [([1.6, 30.4, 6], [3.6, 31.7, 8.4], 'hair', 22.5), ([1.2, 27.8, 4.4], [3.4, 29.1, 7], 'hair3', -22.5), ([1.4, 25.0, 4.6], [3.4, 26.4, 7], 'hair2', 22.5), ([1.8, 32.0, 7.6], [4.2, 33.2, 10], 'hair3', -22.5),
                        ([2.0, 28.4, 9.6], [3.5, 29.8, 11.8], 'hair', 22.5), ([2.2, 23.6, 3.4], [4.4, 25.2, 5.6], 'hair', 22.5)]:
    f.both('head', m, low, high, turn=('z', a))
for x, y, m in [(3.6, 24.6, 'hair'), (5.3, 23.8, 'hair3'), (7.1, 24.4, 'hair2'), (8.9, 23.7, 'hair'), (10.6, 24.5, 'hair3'), (4.4, 27.6, 'hair2'), (6.3, 27.0, 'hair'), (8.2, 27.8, 'hair3'), (10, 27.2, 'hair'), (5.4, 30.2, 'hair3'), (8.6, 30.4, 'hair')]:
    f.box('head', m, [x, y, 2.0 if y < 27 else 1.8], [x + 1.8, y + 3.2, 3.2])
for x0, x1, y, z, m in [(4.5, 5.6, 28.0, 12.9, 'hair'), (5.5, 6.6, 28.8, 13.1, 'hair3'), (6.5, 7.7, 28.4, 12.9, 'hair2'), (7.6, 8.8, 27.4, 13.2, 'hair3'), (8.7, 9.7, 29.0, 12.9, 'hair'), (9.6, 10.6, 28.4, 13.1, 'hair3'), (10.5, 11.6, 27.9, 12.9, 'hair2')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.8, z])
f.both('head', 'hair', [3.1, 25.4, 11], [4.6, 32.2, 12.9])
f.both('head', 'hair3', [2.4, 24.6, 11.2], [3.7, 26.8, 12.8], turn=('z', -22.5))
for low, high, m in [([6.4, 34.0, 7.4], [7.2, 35.2, 8.4], 'hair2'), ([6.6, 35.0, 7.4], [8.8, 35.9, 8.4], 'hair'), ([8.4, 34.7, 7.4], [9.4, 35.5, 8.4], 'hair3')]:
    f.box('head', m, low, high)

# ---- body: a yellow coat over a shirt, a scarf, straps
f.box('body', 'shirt', [4.6, 14, 6.2], [11.4, 24, 9.9])
f.box('body', 'coat', [4.2, 13.4, 5.8], [11.8, 24.1, 7])
f.both('body', 'coat', [4.2, 13.4, 6.6], [6.4, 24.1, 10.3])
f.both('body', 'coat2', [3.9, 10.8, 5.6], [6.0, 13.8, 10.5])
f.box('body', 'coat2', [4.2, 10.8, 5.3], [11.8, 13.8, 6.4])
f.both('body', 'coat2', [3.9, 22.6, 5.4], [6.2, 24.8, 10.8])
f.box('body', 'coat', [4.4, 22.8, 4.6], [11.6, 25, 6.2])
f.box('body', 'scarf', [5.0, 23.2, 5.7], [11.0, 25.0, 11.1])
f.box('body', 'scarf2', [5.5, 22.6, 9.8], [10.5, 23.8, 11.5])
f.box('body', 'scarf', [8.4, 16.4, 10.0], [10.0, 23.0, 10.9])
f.box('body', 'scarf2', [8.3, 15.8, 10.0], [10.1, 16.8, 11.0])
f.both('body', 'strap', [5.4, 15, 10.0], [6.3, 23.4, 10.6])
f.box('body', 'strap', [5.4, 19.0, 10.1], [10.6, 20.0, 10.96])
f.both('body', 'gold', [5.2, 18.8, 10.4], [6.5, 20.2, 11.05])
f.badge(11.0, 21.2, 10.7, 'gold', size=1.4)
f.box('body', 'strap', [4.0, 12.6, 5.7], [12.0, 14.2, 10.5])
f.box('body', 'gold', [7.2, 12.4, 10.3], [8.8, 14.4, 10.9])
f.box('body', 'strap', [7.6, 12.9, 10.5], [8.4, 13.9, 10.97])
f.both('body', 'leather', [2.9, 9.6, 7.2], [4.9, 13.0, 11.2])
f.both('body', 'leather', [2.75, 11.6, 7.1], [5.0, 13.2, 11.45])
f.both('body', 'gold', [3.5, 11.0, 11.3], [4.2, 11.8, 11.7])
# the pack: a bedroll above, pockets at the sides, a rolled map
f.box('body', 'pack', [3.8, 13.6, 1.4], [12.2, 21.2, 5.8])
f.box('body', 'pack2', [3.6, 17.4, 1.0], [12.4, 20.4, 5.6])
f.box('body', 'pack2', [4.6, 13.8, .5], [11.4, 17.2, 1.8])
f.both('body', 'pack2', [2.2, 13.8, 2.0], [4.0, 18.6, 5.2])
f.both('body', 'gold', [5.2, 16.4, .1], [6.0, 17.2, .8])
f.box('body', 'blue', [2.6, 20.9, 1.6], [13.4, 23.7, 5.0])
f.box('body', 'scarf2', [2.8, 21.4, 1.2], [13.2, 23.2, 5.3])
f.both('body', 'blue', [2.4, 21.9, 2.6], [2.8, 22.7, 4.0])
f.both('body', 'strap', [5.1, 13.4, .3], [6.0, 24.0, 1.4])
f.both('body', 'strap', [5.1, 23.5, 1.0], [6.0, 24.0, 5.8])
f.both('body', 'gold', [4.9, 21.4, .1], [6.2, 22.8, .9])
f.box('body', 'map', [11.8, 21.0, 2.2], [13.2, 26.6, 3.6], turn=('z', -22.5, [12.5, 21, 2.9]))
# shorts, muddy socks and boots
f.both('body', 'short', [4.0, 8.4, 5.9], [7.96, 12.8, 10.1])
f.both('body', 'strap', [3.9, 7.8, 5.8], [7.98, 8.9, 10.2])
socks = spotted('sock', 3.1, 4.2, [(.4, 2.8, .7, 1.2, '#A9825E'), (1.4, 3.3, .8, .8, '#B8926C'), (2.4, 2.2, .5, .6, '#B8926C')])
f.both('body', 'sock', [4.6, 3.8, 6.4], [7.7, 8.0, 9.6], paint={'south': socks})
f.both('body', 'boot', [4.3, 3.6, 6.1], [7.85, 5.0, 9.9])
f.both('body', 'boot', [4.45, .8, 6.2], [7.75, 3.8, 9.8])
f.both('body', 'boot', [4.3, .8, 9.6], [7.85, 2.2, 11.4])
f.both('body', 'mud', [4.2, .7, 9.0], [6.0, 1.5, 11.5])
f.both('body', 'mud', [6.6, 1.0, 10.2], [7.95, 1.8, 11.5])
f.both('body', 'sole', [4.15, 0, 6], [7.95, .8, 11.6])
for y in (2.6, 3.4, 4.2):
    f.both('body', 'gold2', [5.4, y, 9.7], [6.8, y + .3, 10.05])

# ---- arms: sleeves turned up, mud on them
sleeve = spotted('coat', 3.0, 6.0, [(.6, 3.6, 1.1, .8, '#8A5A34'), (1.4, 4.2, .9, .8, '#96643A')])
hand = spotted('skin', 2.7, 3.2, [(.5, 1.6, .6, .5, '#C98F68'), (1.6, 2.2, .5, .5, '#C98F68')])
f.arms('coat', [1.4, 17.6, 6.2], [4.4, 24, 9.8])
f.arms('coat', [1.3, 17.7, 6.1], [4.3, 23.7, 9.95], paint={'south': sleeve})
f.arms('shirt', [1.0, 15.8, 5.8], [4.5, 17.8, 10.2])
f.arms('skin', [1.5, 12.0, 6.4], [4.2, 16.0, 9.6])
f.arms('skin', [1.5, 12.4, 9.5], [4.2, 15.6, 9.65], paint={'south': hand})
# the compass stands open in the right hand
o = [2.8, 12.7, 10.0]
for m, w, h, z0, z1 in [('gold', 1.7, 1.1, -.3, .3), ('gold', 1.1, 1.7, -.28, .28), ('blue', 1.25, .85, .2, .42), ('blue', .85, 1.25, .2, .41), ('gold', .2, 1.05, .3, .56), ('gold', 1.05, .2, .3, .55)]:
    f.box('arm_right', m, [o[0] - w, o[1] + 2.6 - h, o[2] + z0], [o[0] + w, o[1] + 2.6 + h, o[2] + z1], turn=('x', 45, o))
f.box('arm_right', 'gold2', [o[0] - .4, o[1] + 4.2, o[2] - .2], [o[0] + .4, o[1] + 5.0, o[2] + .2], turn=('x', 45, o))
f.box('arm_right', 'skin', [1.3, 11.6, 8.6], [4.4, 13.4, 10.4])

f.other_faces(at, face(), {'blink': face('blink'), 'oops': face('oops')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-45, 8), (-40, 14))     # as in eg_guild_figures.js
