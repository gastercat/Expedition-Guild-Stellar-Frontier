#!/usr/bin/env python3
"""The head of the hunting section: models and texture.

    python3 scripts/art/build_npc_hunt.py [preview.png]

After the Project Maintainer's drawing of 2026-12-24 (not in the repo, the
script does not read it). The wanted posters of the drawing are in the left
hand, and lean back a little when that arm is raised by 40.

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
    'hair': ('#FBD98F', 7), 'hair2': ('#EDC274', 8), 'hair3': ('#FFE6A8', 6), 'skin': ('#FFE4D6', 2), 'neck': ('#F0C6B4', 3),
    'coat': ('#46364A', 5), 'coat2': ('#392B3E', 5), 'gold': ('#E3B255', 7), 'gold2': ('#C08F40', 6), 'red': ('#A83248', 7), 'red2': ('#8C273C', 6),
    'shirt': ('#FAF1EA', 4), 'wing': ('#54405A', 5), 'wing2': ('#433248', 5), 'leather': ('#6E4837', 6), 'sock': ('#765C5C', 4), 'boot': ('#4A3A4C', 5),
    'sole': ('#352938', 3), 'gem': ('#D83A56', 8), 'paper': ('#F5E4C4', 5), 'paper2': ('#D9BF94', 6),
}
f = Figure('hunt', M, ZIP)


# ---- the face: a grin, and a scar on the left cheek
def face(kind='plain'):
    a = Face('#FFE4D6')
    lid = '#3A2230'
    if kind == 'ouch':                      # "just a scratch": eyes pressed shut, > <
        for i, y in enumerate((4.75, 5.25, 5.75)):
            x = (1.25, 2.25, 1.25)[i]
            a.both(x, y, x + 1.0, y + .5, lid)
        a.one(3.5, 6.75, 4.5, 7.25, '#C9474A')
        a.one(6.75, 3.75, 7.25, 4.5, '#9CD3F5')
    else:
        if kind == 'blink':
            a.both(1.0, 5.75, 3.0, 6.0, lid)
            a.both(.75, 5.5, 1.0, 5.75, lid)
        else:
            a.both(1.0, 4.75, 3.0, 5.25, lid)
            a.both(.75, 5.0, 1.0, 5.5, lid)
            a.both(1.25, 5.25, 2.0, 6.25, '#FBF4F2')
            a.both(2.0, 5.25, 3.0, 5.75, '#A81F45')
            a.both(2.0, 5.75, 3.0, 6.25, '#EE4C74')
            a.both(2.25, 5.5, 2.5, 5.75, '#FFC4D2')
        a.one(3.25, 6.75, 4.75, 7.25, '#C9474A')
        a.one(3.5, 7.25, 4.5, 7.5, '#F27F78')
    a.one(5.75, 6.75, 7.0, 7.0, '#D9776A')
    a.one(6.25, 6.5, 6.5, 7.25, '#D9776A')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.3, 3.5], [12.4, 32.7, 12.3])
f.box('head', 'hair3', [5, 32.5, 4.4], [11, 33.2, 12])
f.box('head', 'hair', [3.5, 24.2, 3], [12.5, 31.8, 4.5])
f.box('head', 'hair3', [5.2, 25.4, 2.6], [10.8, 32, 3.3])
f.both('head', 'hair2', [3.3, 24.6, 3.4], [4.05, 31.9, 8.2])
f.both('head', 'hair', [3.2, 27.6, 7.6], [4.05, 31.9, 11.6])
f.both('head', 'skin', [3.0, 26.2, 7.6], [4, 27.9, 9])
for x0, x1, y, z, m in [(4.6, 5.7, 28.2, 12.85, 'hair'), (5.6, 6.6, 28.8, 12.65, 'hair2'), (6.5, 7.5, 28.2, 12.95, 'hair3'), (7.4, 8.4, 27.4, 13.05, 'hair'),
                        (8.3, 9.4, 28.5, 12.85, 'hair3'), (9.3, 10.4, 29.0, 12.65, 'hair2'), (10.3, 11.4, 28.2, 12.85, 'hair')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.7, z])
f.both('head', 'hair', [3.3, 24.2, 11], [4.75, 32, 12.8])
f.both('head', 'hair3', [2.95, 26.2, 11.3], [3.9, 30.6, 13.0])
f.both('head', 'hair2', [3.6, 23.4, 11.4], [4.6, 24.6, 12.5])
# a small crown with a cross
f.box('head', 'coat2', [5.4, 32.9, 6.2], [10.6, 34, 10.6])
f.box('head', 'gold2', [6, 33.7, 6.8], [10, 34.3, 10.2])
f.both('head', 'coat2', [5.2, 33.6, 7.8], [6.1, 34.7, 9])
f.box('head', 'gold', [7.6, 34.2, 8], [8.4, 36, 8.8])
f.box('head', 'gold', [7, 34.8, 8.05], [9, 35.4, 8.75])
# bat wings on the hair: an arm, and skin hanging from it in steps
for low, high, m in [([2.4, 31.9, 7.4], [4.2, 33.6, 8.6], 'wing2'), ([1.4, 33.2, 7.5], [3.2, 35.2, 8.5], 'wing'), ([.4, 34.4, 7.55], [2.4, 35.7, 8.45], 'wing'), ([-1.0, 33.4, 7.6], [1.2, 34.9, 8.4], 'wing'),
                     ([-2.0, 32.2, 7.65], [-.2, 33.9, 8.35], 'wing2'), ([-2.5, 31.2, 7.7], [-1.2, 32.6, 8.3], 'wing2'), ([-.1, 32.4, 7.75], [1.6, 33.8, 8.25], 'wing2'), ([.6, 31.6, 7.8], [1.4, 32.8, 8.2], 'wing2')]:
    f.both('head', m, low, high)
# bows with a cross
f.both('head', 'coat', [1.9, 29.0, 7.6], [3.3, 31.2, 9.2])
f.both('head', 'coat', [1.9, 29.0, 10.4], [3.3, 31.2, 12.0])
f.both('head', 'coat2', [2.0, 29.4, 9.1], [3.2, 30.8, 10.5])
f.both('head', 'gold', [1.5, 28.9, 9.5], [2.0, 31.3, 10.1])
f.both('head', 'gold', [1.45, 29.8, 8.6], [1.95, 30.4, 11.0])
f.both('head', 'red', [2.0, 25.2, 9.0], [2.8, 29.2, 10.2])
f.both('head', 'red2', [2.1, 25.8, 10.3], [2.9, 29.2, 11.4])

# ---- the two tails, which follow the head only a third
RAMP = [(0, ['hair', 'hair2', 'hair3'])]
f.lock('hair', 1.0, 5.2, 2.6, 3.0, 28.4, 10.6, RAMP, sway=.45, out=-.12, mirror=True, step=2.2)
f.lock('hair', .4, 6.8, 2.2, 2.6, 27, 12.6, RAMP, sway=-.5, out=-.1, mirror=True, step=2.2)
f.lock('hair', 1.9, 3.8, 2.2, 2.4, 27, 12, RAMP, sway=-.4, mirror=True, step=2.2)
f.both('hair', 'hair', [3.4, 22.4, 2.9], [6.4, 25.4, 4.4])
f.box('hair', 'hair2', [6.2, 23, 3.0], [9.8, 25.4, 4.3])
f.both('hair', 'coat', [5, 23.4, 1.7], [7.4, 25.8, 3.2])
f.box('hair', 'coat2', [7.2, 23.7, 1.5], [8.8, 25.5, 3.2])
f.both('hair', 'red', [5.9, 19.2, 1.9], [7.3, 23.6, 2.6])
for w, h in ((.35, 1.3), (1.2, .35)):
    f.box('hair', 'gold', [8 - w, 24.6 - h, 1.1 if w < 1 else 1.15], [8 + w, 24.6 + h, 1.7])

# ---- body: a short coat with tails, a red skirt
f.box('body', 'coat', [4.3, 15.6, 5.9], [11.7, 24.2, 10.1])
f.box('body', 'shirt', [6.6, 20.6, 10], [9.4, 24.3, 10.35])
f.both('body', 'coat2', [4.6, 22, 5.8], [6.6, 25, 10.3])
f.both('body', 'coat2', [5.5, 18.9, 10], [6.9, 23.8, 10.75])
f.both('body', 'gold', [6.75, 19.6, 10], [7.15, 22.6, 10.85])
f.both('body', 'gold2', [5.1, 21.8, 10], [5.7, 23.6, 10.9])
f.both('body', 'gold2', [6.1, 16, 10], [6.45, 19.6, 10.4])
f.box('body', 'red', [6.9, 21.2, 10.3], [9.1, 23.2, 10.95])
f.box('body', 'red2', [7.4, 19.9, 10.3], [8.6, 21.4, 10.8])
f.box('body', 'gold', [7.45, 22.6, 10.6], [8.55, 23.7, 11.3])
f.box('body', 'gem', [7.75, 22.9, 11], [8.25, 23.4, 11.42])
for y in (17.2, 18.6):
    f.box('body', 'gold', [7.6, y, 10], [8.4, y + .7, 10.5])
f.badge(10.6, 20.6, 10.8, 'gold', 'gem', 1.6)
for x, y in [(9.4, 18.6), (10.0, 18.0), (10.7, 17.8), (11.4, 18.1), (11.8, 18.7)]:
    f.box('body', 'gold2', [x, y, 10.1], [x + .6, y + .6, 10.6])
f.box('body', 'leather', [4.1, 14.7, 5.7], [11.9, 16.1, 10.4])
f.box('body', 'gold', [7.1, 14.4, 10.3], [8.9, 16.4, 10.9])
f.box('body', 'leather', [7.6, 14.9, 10.5], [8.4, 15.9, 10.97])
f.skirt([(12.8, 15, 4.1, 2.5, 'red2', 'red'), (10.6, 12.9, 4.5, 2.9, 'red2', 'red')])
f.coat([(12.4, 15, 4.7, 3.2, 3.3, 'coat'), (10.2, 12.5, 5.2, 3.7, 3.9, 'coat')], edge='gold')
# the tails behind: red lining below, dark on top, a long star
for y0, y1, w, z, m in [(8.6, 14.8, 5.4, 3.9, 'red2'), (6.0, 8.8, 6.0, 3.4, 'red')]:
    f.box('body', m, [8 - w, y0, z], [8 + w, y1, z + 1.1])
f.both('body', 'red2', [1.7, 7.4, 3.6], [2.9, 11, 8.6])
f.both('body', 'coat', [1.9, 9.0, 3.3], [5.4, 14.8, 4.1])
f.both('body', 'gold', [1.8, 8.6, 3.2], [5.5, 9.2, 4.2])
f.both('body', 'coat', [1.8, 9.2, 3.8], [2.8, 12.4, 8.4])
f.both('body', 'gold', [1.7, 8.8, 4.1], [2.9, 9.4, 8.5])
f.both('body', 'red', [2.0, 4.8, 3.2], [4.0, 6.2, 4.2])
f.box('body', 'red', [5.7, 5.2, 2.8], [10.3, 15, 4.0])
f.box('body', 'gold', [5.6, 4.8, 2.7], [10.4, 5.4, 4.1])
f.box('body', 'gold', [7.2, 4.1, 2.72], [8.8, 4.9, 4.0])
for w, h in ((.25, 2.6), (1.2, .25)):
    f.box('body', 'gold', [8 - w, 9.4 - h, 2.45 if w < 1 else 2.5], [8 + w, 9.4 + h, 2.9])
f.box('body', 'gem', [7.55, 8.95, 2.35], [8.45, 9.85, 2.9])
# the pouch
f.box('body', 'leather', [3.0, 11, 10.4], [5.6, 14.2, 12.2])
f.box('body', 'leather', [2.85, 12.8, 10.5], [5.75, 14.6, 12.45])
f.box('body', 'gold', [3.7, 12.3, 12.3], [4.9, 13.6, 12.7])
# legs: stockings with a strap, high boots
f.both('body', 'skin', [4.75, 8.6, 6.4], [7.6, 11.4, 9.6])
f.both('body', 'coat2', [4.65, 9.4, 6.3], [7.7, 10, 9.7])
f.both('body', 'sock', [4.65, 4, 6.3], [7.7, 8.9, 9.7])
f.box('body', 'gold2', [5.6, 8.2, 9.6], [6.4, 9.6, 10])
f.both('body', 'boot', [4.45, .6, 6.1], [7.85, 5.4, 9.95])
f.both('body', 'boot', [4.4, .6, 9.6], [7.9, 1.9, 11.2])
f.both('body', 'sole', [4.3, 5, 6], [7.95, 5.7, 10.1])
f.both('body', 'sole', [4.35, 3.7, 6], [7.95, 4.3, 10.1])
f.both('body', 'sole', [4.35, 2, 6], [7.95, 2.6, 10.1])
f.both('body', 'gold', [5.6, 1.8, 9.9], [6.8, 2.9, 10.35])
for w, h in ((.22, .9), (.65, .22)):
    f.both('body', 'gold', [6.2 - w, 4 - h, 9.9], [6.2 + w, 4 + h, 10.35 if w < .5 else 10.3])
f.both('body', 'sole', [4.35, 0, 6], [7.95, .7, 11.3])

# ---- arms, hanging
f.arms('coat', [1.4, 15.2, 6.2], [4.4, 24, 9.8])
f.arms('coat2', [.9, 19.8, 5.8], [4.5, 24.1, 10.2])
f.arms('gold', [.8, 19.4, 5.7], [4.55, 20, 10.3])
f.arms('coat2', [1.1, 14.6, 5.9], [4.45, 16.4, 10.1])
f.arms('gold', [1.0, 16.2, 5.8], [4.5, 16.7, 10.2])
f.arms('shirt', [1.0, 13.7, 5.8], [4.45, 14.8, 10.2])
f.arms('skin', [1.5, 12, 6.5], [4.1, 13.9, 9.5])
# the posters: a horned face, a red stamp
POSTER = ['pppppppppppppppp', 'pbbbbppppppppppp', 'ppppppppdppppdpp', 'pbbbppppddppddpp', 'pppppppppddddppp', 'pbbbbpppdwddwdpp', 'ppppppppddddddpp', 'pbbpppppdwwwwdpp',
          'pppppppppddddppp', 'prrrrrrppppppppp', 'prpppprpbbbbbbpp', 'prpppprppppppppp', 'prrrrrrpbbbbpppp', 'pppppppppppppppp', 'pbbbbbbbbbbbbbpp', 'pppppppppppppppp']
poster = np.zeros((16, 16, 4), 'uint8')
poster[..., 3] = 255
for j, row in enumerate(POSTER):
    for i, c in enumerate(row):
        poster[j, i, :3] = rgb({'p': '#F8E8CA', 'b': '#A98C66', 'd': '#5A3B33', 'w': '#F8E8CA', 'r': '#C23A44'}[c])
o = [13.1, 12.6, 10.6]
for m, a, b, y, dx, dz in [('paper2', 2.1, 2.6, 0, .25, -.1), ('paper', 2.1, 2.6, .28, -.2, .1), ('paper2', 2.0, 2.5, .54, .15, .15), ('paper', 2.0, 2.5, .8, 0, 0)]:
    f.box('arm_left', m, [o[0] - a + dx, o[1] + y, o[2] - b + dz], [o[0] + a + dx, o[1] + y + .26, o[2] + b + dz], turn=('x', 22.5, o), paint={'up': poster} if y == .8 else None)
f.box('arm_left', 'gold', [o[0] - .8, o[1] + 1, o[2] - 2.6], [o[0] + .8, o[1] + 1.35, o[2] - 1.9], turn=('x', 22.5, o))
f.box('arm_left', 'skin', [11.8, 11.7, 8.6], [14.7, 12.6, 10.6])

f.other_faces(at, face(), {'blink': face('blink'), 'ouch': face('ouch')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-40, 14), (-40, 14))     # as in eg_guild_figures.js
