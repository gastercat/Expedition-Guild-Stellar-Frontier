#!/usr/bin/env python3
"""The keeper of the guild's warehouse: models and texture.

    python3 scripts/art/build_npc_keeper.py [preview.png]

After the Project Maintainer's drawing of 2026-12-24 (not in the repo, the
script does not read it). The lantern of the drawing is in the right hand
and stands upright when that arm is raised by 45.

The character is after one by ZipZipPipe, so this figure is CC BY-NC-SA 4.0 like
it: kubejs/assets/egsf/credits.txt.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

sys.path.insert(0, 'scripts/art')
from npc_figure import ZIP, D, Face, Figure  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#A07FF0', 7), 'hair2': ('#8A69DD', 7), 'hair3': ('#B08EF2', 7), 'mid': ('#BD86EA', 7), 'mid2': ('#AE78E0', 7), 'tip': ('#E2A2F4', 7), 'tip2': ('#D391EC', 7),
    'ear': ('#F6E4DA', 5), 'pink': ('#C98FE0', 6), 'skin': ('#FBDFD0', 2), 'neck': ('#EBC4B4', 3), 'shirt': ('#FAF4EE', 4), 'shirt2': ('#E6DBD6', 5),
    'coat': ('#443872', 5), 'coat2': ('#382D61', 5), 'gold': ('#E3B25E', 7), 'gold2': ('#C4924A', 6), 'violet': ('#7F58B8', 6),
    'skirt': ('#75527E', 6), 'skirt2': ('#64456E', 5), 'leather': ('#74492F', 6), 'boot': ('#453959', 4), 'sole': ('#30273F', 3),
    'brass': ('#9C6A35', 6), 'glow': ('#FFE79A', 5), 'gem': ('#B59CF2', 8), 'dark': ('#2A2144', 3),
}
f = Figure('keeper', M, ZIP)


# ---- the face: eyes half shut, and shadows under them
def face(kind='plain'):
    a = Face('#FBDFD0')
    lid, shade = '#2B2142', '#E3B2B4'
    if kind == 'yawn':                      # a yawn, with a tear
        a.both(1.0, 5.5, 3.0, 5.75, lid)
        a.both(.75, 5.25, 1.25, 5.5, lid)
        a.both(1.25, 6.0, 2.75, 6.25, shade)
        a.one(6.75, 5.75, 7.25, 6.25, '#9CD3F5')
        a.one(3.5, 6.5, 4.5, 7.5, '#C9474A')
        a.one(3.5, 7.0, 4.5, 7.5, '#F27F78')
        return a.art
    if kind == 'blink':
        a.both(1.0, 5.75, 3.0, 6.0, lid)
        a.both(.75, 5.5, 1.0, 5.75, lid)
    else:
        a.both(.75, 5.0, 3.0, 5.5, lid)
        a.both(1.25, 5.5, 2.0, 6.25, '#F8F0F0')
        a.both(2.0, 5.5, 3.0, 5.75, '#5B2F86')
        a.both(2.0, 5.75, 3.0, 6.25, '#9A5BC4')
    a.both(1.25, 6.5, 2.75, 6.75, shade)
    a.one(3.75, 7.0, 4.25, 7.25, '#CF8583')
    return a.art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.3, 3.5], [12.4, 32.6, 12.3])
f.box('head', 'hair3', [5, 32.4, 4.4], [11, 33.1, 12])
f.box('head', 'hair2', [3.4, 24, 3], [12.6, 31.8, 4.6])
f.box('head', 'hair', [4.6, 24.4, 2.6], [11.4, 31, 3.4])
f.both('head', 'hair2', [3.2, 24.2, 3.4], [4.05, 31.8, 8.4])
f.both('head', 'hair', [3.1, 27.4, 7.6], [4.05, 31.9, 11.6])
f.both('head', 'hair3', [2.7, 25.2, 4], [3.4, 29.6, 7])
for x0, x1, y, z, m in [(4.6, 5.7, 28.0, 12.85, 'hair'), (5.6, 6.6, 27.4, 12.65, 'hair2'), (6.5, 7.6, 28.0, 12.95, 'hair3'), (7.5, 8.5, 27.1, 12.75, 'hair'),
                        (8.4, 9.4, 27.9, 12.95, 'hair3'), (9.3, 10.4, 27.5, 12.65, 'hair2'), (10.3, 11.4, 28.1, 12.85, 'hair')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.6, z])
f.box('head', 'mid', [7.55, 26.7, 12], [8.4, 27.4, 12.7])
f.both('head', 'hair', [3.3, 24.4, 11], [4.75, 32, 12.8])
f.both('head', 'hair3', [2.9, 26.4, 11.3], [3.9, 30.4, 13.0])
f.both('head', 'mid', [3.6, 23.4, 11.3], [4.7, 24.9, 12.6])
# the cat's ears: steps that lean out
for low, high, m in [([3.3, 32.2, 6.6], [6.5, 33.5, 9.2], 'hair2'), ([3.2, 33.3, 6.8], [5.7, 34.4, 9], 'hair'), ([3.1, 34.2, 7], [4.7, 35.2, 8.8], 'pink'), ([3.05, 35, 7.2], [3.9, 35.8, 8.6], 'pink')]:
    f.both('head', m, low, high)
f.both('head', 'ear', [3.9, 32.6, 8.8], [5.7, 33.6, 9.45])
f.both('head', 'ear', [3.75, 33.5, 8.7], [4.9, 34.4, 9.25])
# the curl on top
for low, high, m in [([7.6, 32.8, 7.6], [8.3, 33.9, 8.4], 'hair2'), ([7.9, 33.7, 7.6], [9.3, 34.3, 8.4], 'hair2'), ([8.8, 34.1, 7.6], [9.5, 35.4, 8.4], 'hair'),
                     ([7.3, 35.2, 7.6], [9.2, 35.9, 8.4], 'hair'), ([6.8, 34.6, 7.6], [7.5, 35.5, 8.4], 'hair')]:
    f.box('head', m, low, high)
# a bow with a star on each side
f.both('head', 'coat', [2.2, 28.9, 8.2], [3.3, 30.9, 9.9])
f.both('head', 'coat', [2.2, 28.7, 11.0], [3.3, 30.9, 12.6])
f.both('head', 'coat2', [2.3, 29.2, 9.8], [3.2, 30.6, 11.1])
f.both('head', 'gold', [1.85, 28.7, 10.2], [2.35, 31.1, 10.7])
f.both('head', 'gold', [1.8, 29.6, 9.4], [2.3, 30.2, 11.5])
f.both('head', 'coat2', [2.4, 26.4, 9.6], [3.0, 29, 10.6])
f.both('head', 'gold', [2.1, 25.0, 10.8], [2.4, 28.8, 11.1])
f.both('head', 'gold', [1.95, 24.6, 10.5], [2.55, 25.4, 11.4])

# ---- the long hair, which follows the head only a third
RAMP = [(19, ['hair', 'hair2', 'hair3']), (14.5, ['mid', 'mid2', 'hair3']), (0, ['tip', 'tip2'])]
f.box('hair', 'hair2', [3.4, 18.6, 3.0], [12.6, 25.4, 4.6])
f.box('hair', 'mid2', [3, 14.4, 3.0], [13, 19, 4.6])
for x, z, wide, bottom, out in [(3.2, 2.0, 2.0, 11.6, -.25), (4.9, 1.6, 1.9, 10.4, -.1), (6.5, 1.35, 1.6, 9.2, 0)]:
    f.lock('hair', x, z, wide, 1.9, 26, bottom, RAMP, out=out, back=.05, mirror=True)
f.lock('hair', 7.2, 1.0, 1.6, 1.8, 25, 8.4, RAMP, sway=.25)
f.lock('hair', 1.9, 3.4, 1.9, 2.6, 25, 12.2, RAMP, sway=.45, out=-.3, mirror=True)
f.lock('hair', 2.0, 5.6, 1.5, 2.0, 24.4, 13.6, RAMP, sway=.4, out=-.32, mirror=True)
f.lock('hair', 2.9, 10.4, 1.4, 1.3, 24, 17.4, RAMP, sway=.25, mirror=True)
f.both('hair', 'coat', [4.6, 26.4, .7], [7.3, 29.2, 2.6])
f.both('hair', 'gold2', [4.7, 27.5, .55], [7.3, 28.1, .75])
f.both('hair', 'coat2', [5.4, 20.6, .75], [7.0, 26.6, 1.4])
f.both('hair', 'gold2', [5.3, 20.3, .65], [7.1, 20.9, 1.5])
f.box('hair', 'coat2', [7.1, 26.7, .5], [8.9, 28.9, 2.6])
for w, h in ((.3, 1.7), (1.7, .3)):
    f.box('hair', 'gold', [8 - w, 27.8 - h, .1 if w < 1 else .15], [8 + w, 27.8 + h, .6])
f.box('hair', 'gem', [7.5, 27.3, -.1], [8.5, 28.3, .6])

# ---- body: shirt, open coat with gold edges, a long skirt
f.box('body', 'shirt', [4.6, 16, 6.2], [11.4, 24, 9.9])
f.box('body', 'shirt2', [6, 23.3, 6.2], [10, 24.5, 10.1])
for y in (17.3, 18.9, 20.4):
    f.box('body', 'gold2', [7.65, y, 9.8], [8.35, y + .6, 10.2])
f.both('body', 'shirt2', [6.2, 16.6, 9.8], [7.2, 21.4, 10.12])
f.box('body', 'coat', [4.2, 15.6, 5.7], [11.8, 24.2, 6.9])
f.both('body', 'coat', [4.2, 15.6, 6.5], [6.1, 24.2, 10.4])
f.both('body', 'gold', [5.9, 15.6, 9.9], [6.35, 22.4, 10.55])
f.both('body', 'coat2', [4.4, 22, 10.2], [6.6, 24.1, 10.75])
f.both('body', 'gold2', [6.3, 21.7, 10.1], [6.8, 23.9, 10.85])
f.both('body', 'coat', [6.1, 22.3, 10.1], [7.7, 23.6, 11.0])
f.both('body', 'coat2', [6.8, 19.8, 10.1], [7.7, 22.4, 10.6])
f.box('body', 'gold', [7.45, 22.4, 10.6], [8.55, 23.5, 11.3])
f.badge(10.8, 20.4, 10.7, 'gold', 'gem', 1.6)
for x, y in [(9.6, 18.4), (10.2, 17.8), (10.9, 17.6), (11.6, 17.9), (12.0, 18.5)]:
    f.box('body', 'gold2', [x, y, 10.3], [x + .6, y + .6, 10.75])
f.box('body', 'skirt2', [4.4, 14.8, 5.9], [11.6, 16.6, 10.2])
f.box('body', 'leather', [4.3, 15.2, 10], [8, 16.4, 10.7])
f.box('body', 'gold', [5, 14.9, 10.4], [6.6, 16.7, 11.05])
f.box('body', 'leather', [5.4, 15.3, 10.6], [6.2, 16.3, 11.12])
f.skirt([(13, 15, 4.0, 2.5, 'skirt2', 'skirt'), (10.4, 13.1, 4.3, 2.9, 'skirt2', 'skirt'), (7.9, 10.5, 4.7, 3.3, 'skirt2', 'skirt'), (6.2, 8, 5.0, 3.6, 'skirt2', 'skirt')])
f.coat([(13.2, 15.8, 4.5, 3.1, 2.6, 'coat'), (10.6, 13.3, 5.0, 3.6, 2.8, 'coat'), (7.6, 10.7, 5.6, 4.2, 3.0, 'coat')], edge='gold')
for x, y, s in [(3.9, 11.4, .55), (4.4, 9.6, .4), (12.4, 11.8, .5), (11.6, 10.2, .4)]:
    f.cross('body', 'gold', x, y, 12.15 if y < 10.7 else 11.6, s, thin=.17)
for low, high in [([11.6, 8.5, 12.1], [12.1, 9.9, 12.4]), ([11.9, 8.3, 12.1], [12.9, 8.75, 12.4])]:
    f.box('body', 'gold', low, high)
for x, y in [(5, 12.2), (10.6, 9.2), (6.6, 10.0)]:
    f.box('body', 'gold2', [x - .55, y - .17, 3.4], [x + .55, y + .17, 4.5])
    f.box('body', 'gold2', [x - .17, y - .55, 3.42], [x + .17, y + .55, 4.5])
# the pouch on the hip
f.box('body', 'leather', [2.7, 10.7, 10.6], [5.1, 13.8, 12.3])
f.box('body', 'leather', [2.55, 12.5, 10.7], [5.25, 14.1, 12.55])
f.box('body', 'gold', [3.5, 12.1, 12.4], [4.3, 13.1, 12.8])
# legs
f.both('body', 'skin', [4.8, 4, 6.6], [7.5, 7, 9.4])
f.both('body', 'shirt', [4.5, 3.6, 6.3], [7.8, 5.4, 9.7])
f.both('body', 'boot', [4.65, .6, 6.4], [7.7, 3.8, 9.7])
f.both('body', 'boot', [4.6, .6, 9.4], [7.75, 2, 11])
f.both('body', 'leather', [4.55, 2.2, 6.3], [7.8, 2.9, 9.85])
f.both('body', 'gold', [5.5, 2, 9.7], [6.9, 3.1, 10.1])
f.both('body', 'sole', [4.5, 0, 6.2], [7.85, .7, 11.1])
# the tail, from under the coat
for low, high, m in [([7, 11.6, 2.0], [9, 13.4, 4.6], 'hair2'), ([7.2, 11.4, .4], [9.4, 13.4, 2.4], 'hair'), ([7.6, 10.4, -1.2], [9.8, 12.8, .8], 'hair3'), ([8.0, 8.4, -1.9], [10.3, 11, .1], 'hair'),
                     ([8.4, 6.4, -1.8], [10.8, 8.8, .2], 'hair3'), ([8.9, 4.7, -1.2], [11.4, 6.9, .9], 'mid'), ([9.6, 3.9, -.6], [12.2, 5.9, 1.8], 'tip'), ([10.6, 4.1, .2], [13.0, 6.2, 2.4], 'tip2'), ([11.8, 4.9, .6], [13.6, 6.6, 2.2], 'tip')]:
    f.box('body', m, low, high)

# ---- arms, hanging; the game bends them at the shoulder
f.arms('coat', [1.2, 18.6, 6.1], [4.5, 24.1, 9.9])
f.arms('violet', [1.0, 18.4, 5.9], [4.45, 19.3, 10.1])
f.arms('coat', [1.1, 15.4, 5.9], [4.4, 18.5, 10.1])
f.arms('gold', [.9, 15.9, 5.7], [4.5, 16.4, 10.3])
f.arms('violet', [.95, 14.6, 5.75], [4.45, 16, 10.25])
f.arms('shirt', [.8, 13.6, 5.6], [4.55, 14.9, 10.4])
f.arms('skin', [1.4, 12.2, 6.5], [4.1, 13.8, 9.5])
f.arms('gold', [.95, 21.2, 7.8], [1.3, 21.65, 9.2])
f.arms('gold', [.95, 20.75, 8.27], [1.3, 22.1, 8.72])
# the lantern stands on the counter and the hand lies round its foot: turned
# back against the raised arm, so it is upright
o = [2.75, 12.9, 8.4]
for m, x, y0, y1, z in [('brass', 1.0, 5.0, 6.0, 1.0), ('brass', 1.9, 4.2, 5.1, 1.9), ('glow', 1.45, .9, 4.3, 1.45), ('brass', 1.85, 0, 1.0, 1.85)]:
    f.box('arm_right', m, [o[0] - x, o[1] + y0, o[2] - z + 2.2], [o[0] + x, o[1] + y1, o[2] + z + 2.2], turn=('x', 45, o))
for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    f.box('arm_right', 'brass', [o[0] + a * 1.45 - .25, o[1] + .9, o[2] + b * 1.45 + 1.95], [o[0] + a * 1.45 + .25, o[1] + 4.3, o[2] + b * 1.45 + 2.45], turn=('x', 45, o))
for low, high in (((-.95, 5.9), (-.6, 7.3)), ((.6, 5.9), (.95, 7.3)), ((-.95, 7.1), (.95, 7.5))):
    f.box('arm_right', 'brass', [o[0] + low[0], o[1] + low[1], o[2] + 1.95], [o[0] + high[0], o[1] + high[1], o[2] + 2.45], turn=('x', 45, o))

f.other_faces(at, face(), {'blink': face('blink'), 'yawn': face('yawn')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-45, 0), (-40, 14))     # as in eg_guild_figures.js
