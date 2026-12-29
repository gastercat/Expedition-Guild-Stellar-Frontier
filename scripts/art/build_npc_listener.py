#!/usr/bin/env python3
"""Seiin (星音), who listens at the antenna of the astral bureau: models and texture.

    python3 scripts/art/build_npc_listener.py [preview.png]

After rena's drawing of 2026-12-29, chosen by the Project Maintainer
(.claude/art-briefs/guild_npc/astral_bureau, the script does not read it). Two
things differ from it, as agreed: thinner eyebrows, and a brass punch in the
right hand where the drawing has a pencil, which belongs to Rei. One cup of the
headphones is on the right ear, the other is pushed behind the left.

x is left to right as seen from the front, the figure looks to +z (south).
"""
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
from npc_figure import D, Face, Figure, rgb  # noqa: E402

# A little lighter than the drawing: the game darkens the sides of everything.
M = {
    'hair': ('#36345A', 5), 'hair2': ('#2C2A4C', 5), 'hair3': ('#403E69', 5), 'mid': ('#3F4C9C', 7), 'mid2': ('#36418A', 7),
    'blue': ('#3C8AD0', 8), 'blue2': ('#347BC0', 8), 'tip': ('#66DDEE', 7), 'tip2': ('#55CBE2', 7),
    'skin': ('#FBDCC6', 2), 'neck': ('#E8BFA6', 3), 'shirt': ('#F4F0EE', 4), 'shirt2': ('#DCD6D8', 5),
    'coat': ('#285C66', 5), 'coat2': ('#1F4B55', 5), 'coat3': ('#306973', 5), 'gold': ('#EDB445', 7), 'gold2': ('#CB9138', 6),
    'brass': ('#CB9440', 7), 'brass2': ('#AC7830', 6), 'pad': ('#3A3444', 4), 'lamp': ('#5CE1E6', 3),
    'skirt': ('#424272', 5), 'skirt2': ('#373763', 5), 'tights': ('#3D3642', 3), 'boot': ('#6E4638', 5), 'boot2': ('#5B382D', 5), 'sole': ('#3E2822', 3),
    'paper': ('#F3E4C8', 3), 'paper2': ('#E2D0B0', 4),
}
f = Figure('listener', M)


# ---- the face: wide awake, and somewhere else
def face(kind='plain'):
    a = Face('#FBDCC6')
    line, white, iris, deep = '#29243F', '#FFFBF5', '#E39A2C', '#A9621A'
    a.both(1.25, 3.5 if kind == 'heard' else 3.75, 2.75, 3.75 if kind == 'heard' else 4.0, '#8A7C98')      # thin, and well above the eyes
    if kind == 'blink':
        a.both(1.0, 5.75, 3.0, 6.0, line)
    elif kind == 'smile':
        a.both(1.25, 5.25, 2.75, 5.5, line)
        a.both(1.0, 5.5, 1.5, 5.75, line)
        a.both(2.5, 5.5, 3.0, 5.75, line)
        a.both(1.0, 6.25, 2.0, 6.5, '#F2B3A4')
    elif kind == 'heard':                   # it stopped, or it did not
        a.both(.75, 4.5, 3.0, 4.75, line)
        a.both(1.0, 4.75, 3.0, 6.5, white)
        a.both(1.5, 5.0, 2.75, 6.25, iris)
        a.both(1.75, 5.25, 2.5, 6.0, deep)
        a.both(2.0, 5.5, 2.25, 5.75, line)
    else:
        a.both(1.0, 4.5, 3.0, 5.0, line)
        a.both(.75, 4.75, 1.25, 5.5, line)
        a.both(1.25, 5.0, 1.75, 6.5, white)
        a.both(1.75, 5.0, 3.0, 5.75, deep)
        a.both(1.75, 5.75, 3.0, 6.5, iris)
        a.both(1.75, 5.0, 2.25, 5.5, '#FFE9B8')
        a.both(1.0, 6.75, 2.0, 7.0, '#F7C4B2')
    if kind == 'heard':
        a.one(3.75, 7.0, 4.25, 7.5, '#C94F4C')
    elif kind == 'smile':
        a.one(3.5, 7.0, 4.5, 7.25, '#C97468')
    else:
        a.one(3.75, 7.0, 4.25, 7.25, '#C97468')
    return a.art


def tape(wide, high, down=True, start=0):
    """Paper with dots and dashes along its middle."""
    art = np.zeros((round(high * D), round(wide * D), 4), 'uint8')
    art[...] = (*rgb('#F3E4C8').astype(int), 255)
    long, mid = (art.shape[0], art.shape[1] // 2) if down else (art.shape[1], art.shape[0] // 2)
    at, marks = 2, [1, 1, 3, 1, 3, 3, 1]
    for k in range(40):
        size = marks[(k + start) % len(marks)]
        if at + size > long - 1:
            break
        spot = (slice(at, at + size), slice(mid - 1, mid + 1)) if down else (slice(mid - 1, mid + 1), slice(at, at + size))
        art[spot][..., :3] = rgb('#6B5044')
        at += size + 3
    return art


# ---- head
at = (f.x, f.y) if f.x + 8 * D <= 512 else (0, f.y + f.row)
f.box('head', 'skin', [4, 24, 4], [12, 32, 12], paint={'south': face()})
f.box('head', 'neck', [6.5, 23, 6.5], [9.5, 24, 9.5])
f.box('head', 'hair', [3.6, 31.3, 3.5], [12.4, 32.6, 12.3])
f.box('head', 'hair3', [4.8, 32.4, 4.4], [11.2, 33.0, 11.8])
f.box('head', 'hair2', [3.4, 24, 3], [12.6, 31.8, 4.6])
f.box('head', 'hair', [4.6, 24.4, 2.6], [11.4, 31.4, 3.4])
f.both('head', 'hair2', [3.3, 24.2, 3.4], [4.05, 31.8, 7.0])
f.both('head', 'hair', [3.2, 29.4, 6.8], [4.05, 31.9, 11.6])
# an even fringe
for x0, x1, y, z, m in [(4.0, 5.4, 28.3, 12.7, 'hair'), (5.3, 6.7, 28.7, 12.85, 'hair3'), (6.6, 8.0, 28.4, 12.7, 'hair2'), (7.9, 9.4, 28.7, 12.85, 'hair'), (9.3, 10.7, 28.4, 12.7, 'hair3'), (10.6, 12.0, 28.2, 12.85, 'hair2')]:
    f.box('head', m, [x0, y, 11.9], [x1, 32.6, z])
f.both('head', 'hair', [3.3, 24.2, 10.8], [4.5, 32, 12.75])
# the left ear is free
f.box('head', 'skin', [11.9, 26.6, 7.4], [12.6, 29.0, 9.2])
f.box('head', 'neck', [12.45, 27.2, 7.9], [12.7, 28.4, 8.8])
# the headphones: close over the hair, a large cup on the right ear
for x0, x1, y0, y1 in [(2.5, 3.5, 30.0, 32.2), (2.9, 4.4, 32.0, 33.2), (4.0, 6.2, 33.0, 33.9), (6.0, 10.0, 33.3, 34.2), (9.8, 12.0, 33.0, 33.9), (11.6, 13.1, 32.0, 33.2), (12.5, 13.5, 29.8, 32.2)]:
    f.box('head', 'brass', [x0, y0, 7.3], [x1, y1, 8.9])
for x, y in [(4.3, 33.5), (6.0, 34.0), (8.0, 34.15), (10.0, 34.0), (11.7, 33.5)]:
    f.box('head', 'brass2', [x - .3, y - .5, 7.1], [x + .3, y + .3, 9.1])
f.box('head', 'pad', [2.7, 25.0, 5.6], [3.9, 30.2, 10.8])
f.box('head', 'brass2', [1.9, 24.8, 5.9], [2.9, 30.4, 10.5])
f.box('head', 'brass2', [1.95, 25.5, 5.3], [2.85, 29.7, 11.1])
f.box('head', 'brass', [1.3, 25.5, 6.5], [2.0, 29.7, 9.9])
f.box('head', 'brass', [1.35, 26.1, 5.95], [1.95, 29.1, 10.45])
f.box('head', 'brass2', [.95, 26.6, 7.2], [1.4, 28.6, 9.2])
f.box('head', 'lamp', [.75, 27.0, 7.6], [1.0, 28.2, 8.8])
f.box('head', 'lamp', [1.7, 27.1, 10.4], [2.5, 28.1, 11.3])                  # and one that is seen from the front
# the other cup, behind the left ear
f.box('head', 'pad', [12.2, 26.2, 4.2], [13.0, 30.0, 7.2])
f.box('head', 'brass', [12.9, 25.9, 4.0], [13.8, 30.3, 7.3])
f.box('head', 'brass2', [13.7, 27.0, 4.8], [14.1, 29.2, 6.5])

# ---- the long hair, which follows the head only a third
RAMP = [(18.5, ['hair', 'hair2', 'hair3']), (16, ['mid2', 'mid']), (13.6, ['blue', 'blue2']), (0, ['tip', 'tip2'])]
f.box('hair', 'hair2', [3.4, 18.6, 3.0], [12.6, 25.4, 4.6])
f.box('hair', 'mid2', [3.3, 15.6, 3.0], [12.7, 19, 4.5])
for x, wide, bottom in [(3.1, 1.7, 13.4), (4.7, 1.6, 12.0), (6.2, 1.3, 11.0)]:
    f.lock('hair', x, 1.9, wide, 1.8, 26, bottom, RAMP, sway=.08, out=-.04, mirror=True, step=2.0)
f.lock('hair', 7.35, 1.55, 1.3, 1.8, 26, 10.2, RAMP, sway=.06, step=2.0)
f.lock('hair', 2.3, 3.0, 1.5, 2.2, 25.4, 14.2, RAMP, sway=.12, out=-.08, mirror=True, step=2.0)
f.lock('hair', 2.8, 10.9, 1.3, 1.5, 24.6, 17.6, [(0, ['hair', 'hair2'])], sway=.08, mirror=True)

# ---- body: shirt, a buttoned teal jacket with gold edges, a pleated skirt
f.box('body', 'shirt', [5.4, 17, 6.2], [10.6, 24, 9.9])
f.box('body', 'coat', [4.2, 14, 5.7], [11.8, 24.2, 10.0])
f.both('body', 'coat3', [4.2, 13.2, 9.8], [7.9, 22.6, 10.4])
f.both('body', 'coat2', [4.3, 21.2, 10.2], [6.6, 24.1, 10.7])
f.box('body', 'shirt', [6.7, 21, 9.9], [9.3, 24.1, 10.55])
f.both('body', 'shirt2', [6.4, 22.7, 10.0], [7.6, 24.3, 10.8])
f.box('body', 'gold', [8.9, 13.2, 10.3], [9.35, 21.6, 10.62])
for y in (15.0, 17.2, 19.4):
    f.box('body', 'gold', [7.5, y, 10.3], [8.4, y + .9, 10.8])
f.box('body', 'coat', [3.9, 12.4, 5.4], [12.1, 14.4, 10.5])
f.box('body', 'gold', [3.8, 12.2, 5.3], [12.2, 12.75, 10.6])
f.badge(10.25, 20.4, 10.75, 'gold', None, 1.5)
f.skirt([(10.2, 12.6, 4.0, 2.6, 'skirt2', 'skirt'), (8.0, 10.4, 4.4, 3.0, 'skirt2', 'skirt'), (6.0, 8.2, 4.8, 3.4, 'skirt2', 'skirt')])
f.both('body', 'tights', [4.8, 3.6, 6.6], [7.5, 7, 9.4])
f.both('body', 'boot', [4.6, .6, 6.3], [7.7, 4.2, 9.7])
f.both('body', 'boot2', [4.45, 3.6, 6.15], [7.85, 4.7, 9.9])
f.both('body', 'gold', [5.8, 3.8, 9.8], [6.5, 4.5, 10.15])
f.both('body', 'boot', [4.55, .6, 9.5], [7.75, 2.2, 11.1])
f.both('body', 'sole', [4.45, 0, 6.2], [7.85, .7, 11.2])
# the paper tape round the neck; one end hangs down with a roll on it
f.box('body', 'paper', [4.7, 22.7, 5.6], [11.3, 24.2, 11.0], paint={'south': tape(6.6, 1.5, False), 'north': tape(6.6, 1.5, False, 3), 'east': tape(5.4, 1.5, False, 2), 'west': tape(5.4, 1.5, False, 4)})
f.box('body', 'paper2', [5.1, 24.1, 6.0], [10.9, 24.3, 10.6])
f.box('body', 'paper', [5.1, 17.4, 10.7], [6.9, 23.6, 11.15], paint={'south': tape(1.8, 6.2, True, 1)})
f.box('body', 'paper', [4.9, 15.6, 10.6], [7.1, 17.6, 12.4])
f.box('body', 'paper2', [4.85, 16.1, 11.0], [7.15, 17.1, 12.0])

# ---- arms, hanging; the game bends them at the shoulder. The sleeves reach half over the hands
f.arms('coat', [1.2, 18.4, 6.1], [4.4, 24.1, 9.9])
f.arms('coat3', [1.0, 14.6, 5.9], [4.45, 18.6, 10.1])
f.arms('coat', [.8, 13.0, 5.7], [4.5, 14.8, 10.3])
f.arms('gold', [.7, 14.1, 5.6], [4.6, 14.7, 10.4])
f.arms('skin', [1.4, 12.0, 6.5], [4.1, 13.3, 9.5])
# a brass punch in the right hand, level when that arm is raised by 45
o = [2.75, 12.4, 8.2]
for m, low, high in [('brass2', [-.45, -.9, -1.6], [.45, -.2, 3.4]), ('brass', [-.45, .7, -1.4], [.45, 1.35, 2.6]), ('brass', [-.6, -.6, 2.4], [.6, 1.5, 3.6]),
                     ('brass2', [-.75, .1, 1.7], [.75, .8, 2.5]), ('brass', [-.7, -1.2, 3.4], [.7, -.4, 5.4]), ('brass2', [-.55, .3, 3.4], [.55, 1.1, 5.2]), ('pad', [-.25, -.5, 4.5], [.25, .4, 5.0])]:
    f.box('arm_right', m, [o[i] + low[i] for i in range(3)], [o[i] + high[i] for i in range(3)], turn=('x', 45, o))
# and the loose end of the tape in the left
o = [13.25, 12.4, 8.2]
f.box('arm_left', 'paper', [o[0] - .9, o[1] - .3, o[2] - .6], [o[0] + .9, o[1] + .05, o[2] + 4.6], turn=('x', 45, o), paint={'up': tape(1.8, 5.2, True, 2)})
f.box('arm_left', 'paper2', [o[0] - 1.0, o[1] - 1.5, o[2] + 4.2], [o[0] + 1.0, o[1] + .1, o[2] + 5.8], turn=('x', 45, o))

plain = face()
f.other_faces(at, plain, {k: face(k) for k in ('blink', 'heard', 'smile')})
if len(sys.argv) > 1:
    f.preview(sys.argv[1], (3.2, 23, 8), (-45, 0), (-45, 14))     # as in eg_guild_figures.js
