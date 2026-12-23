"""Makes the slashes of 晨昏絕響 (docs/design/11, 「晨昏絕響」):

  python3 scripts/art/build_star_slash.py

- kubejs/client_scripts/eg_vanguard_forms_slash_arcs.js: where the blades go in
  each cut, read back from triform_starburst.json. Run build_triform_poses.py
  first when the move changed.
- kubejs/assets/egsf/textures/effect/star_slash_{dawn,dusk}.png: every moment of
  a slash, ready made, since there is no shader to work it out in the game.
  VARIANTS across, FRAMES down (four a tick), then one row of plain colour for
  the impact line. Drawn additively: black is nothing.

A slash is one strip of ground the blade went over. The picture runs along it,
bright at the edge, thin at the tail, and breaks up into streaks; the faint
rings outside are the wind. The way it is put together was learnt from a video
by desalichaostudio (Candletales); the pictures are our own.
Colours: Project Maintainer, 2026-12-23.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_triform_poses as poses  # noqa: E402

ARCS = 'kubejs/client_scripts/eg_vanguard_forms_slash_arcs.js'
TEXTURE = 'kubejs/assets/egsf/textures/effect/star_slash_{}.png'
COLOURS = {'dawn': ((255, 255, 235), (255, 206, 84), (214, 112, 24)),      # edge, middle, inside
           'dusk': ((250, 238, 255), (176, 98, 255), (84, 44, 214))}
WIDE, TALL, VARIANTS, FRAMES, PER_TICK = 64, 24, 4, 20, 4
INNER, OUTER = .22, 1.32               # of the way from the grip to just past the tip
PAST_TIP, LAST = 1.12, 1.18            # the last cut is a little bigger
SAMPLES = 13                           # along two ticks, one before the hit to one after
SCALE = .9375 / 16                     # vanilla draws the player at 15/16


def noise(long, seed):
    """Streaks along the slash, every value from 0 to 1 equally often."""
    r, out = np.random.default_rng(seed), np.zeros((TALL, WIDE))
    for size, weight in ((long, .6), (long // 2, .4)):
        grid = r.random((TALL, WIDE // size + 2))
        v, u = np.mgrid[0:TALL, 0:WIDE]
        part = u % size / size
        out += weight * (grid[v, u // size] * (1 - part) + grid[v, u // size + 1] * part)
    rank = np.argsort(np.argsort(out.ravel()))
    return (rank / rank.max()).reshape(TALL, WIDE)


def frame(hand, variant, age):
    """One picture, age in ticks from one tick before the hit."""
    v, u = np.mgrid[0:TALL, 0:WIDE]
    u = (u + .5) / WIDE
    reach = INNER + (OUTER - INNER) * (v + .5) / TALL
    hot, middle, deep = (np.array(c, float) for c in COLOURS[hand])
    head = min(age / 2, 1)
    back = head - u
    fat = np.clip(1 - back * .95, 0, 1) ** .8 if head < 1 else np.clip(.12 + u * .95, 0, 1) ** .8
    # the blade's own light, up to the tip
    w = (reach - INNER) / (1 - INNER)
    inside = 1 - fat * .9
    die = np.clip((age - 1.6 + 1.5 * (1 - u) ** 1.5) / 3.3, 0, 1) * (age > .9)
    lit = (back >= 0) & (w > inside) & (w < 1) & (noise(12, 20 + variant) > die * 1.02)
    lead = (w - inside) / (1 - inside + 1e-6)
    edge = (w > .84) | ((back < .07) & (head < 1))
    colour = np.where(edge[..., None], hot, np.where((lead > .45)[..., None], middle, deep))
    bright = np.where(w > .84, 1, np.where(lead > .45, .85, .5)) * (1 - .45 * die)
    out = (lit * bright)[..., None] * colour
    # the wind around it
    w = (reach - .75) / (OUTER - .75)
    windy = (back >= 0) & (w > 1 - fat) & (noise(20, 90 + variant) > .55 + .4 * min(age / 4, 1)) & (age < 4.9)
    return np.clip(out + windy[..., None] * middle * .3, 0, 255)


def texture(hand):
    sheet = np.zeros((TALL * (FRAMES + 1), WIDE * VARIANTS, 3))
    for variant in range(VARIANTS):
        for n in range(FRAMES):
            sheet[n * TALL:(n + 1) * TALL, variant * WIDE:(variant + 1) * WIDE] = frame(hand, variant, (n + .5) / PER_TICK)
    half = WIDE * VARIANTS // 2
    sheet[FRAMES * TALL:, :half], sheet[FRAMES * TALL:, half:] = COLOURS[hand][0], COLOURS[hand][1]
    return Image.fromarray(sheet.round().astype(np.uint8))


def arcs():
    """For each cut its samples: inner point, outer point; right, up and ahead
    of the player's feet, in blocks."""
    move = json.load(open(poses.OUT.format('starburst')))
    weapon, hits = poses.in_hand('twin'), poses.timeline()[0]
    out = []
    for k, hit in enumerate(hits):
        size, line = PAST_TIP * (LAST if k == len(hits) - 1 else 1), []
        for tick in np.linspace(hit - 1, hit + 1, SAMPLES):
            grip, tip = poses.held(poses.sample(move, tick), weapon)[k % 2][:2]
            for part in (INNER, OUTER):
                x, y, z = grip + (tip - grip) * size * part
                line += [round(float(n) * SCALE, 3) for n in (-x, 24 - y, -z)]
        out.append(line)
    return out


def main():
    lines = ',\n'.join('  ' + json.dumps(line) for line in arcs())
    with open(ARCS, 'w') as f:
        f.write('// Made by scripts/art/build_star_slash.py from triform_starburst.json: do not edit.\n'
                '// One line for each cut of 晨昏絕響, read by eg_vanguard_forms_slash.js:\n'
                '// inner and outer point of every sample, right, up and ahead of the feet, in blocks.\n\n'
                f'global.EG_STAR_ARCS = [\n{lines}\n]\n')
    os.makedirs(os.path.dirname(TEXTURE), exist_ok=True)
    for hand in COLOURS:
        texture(hand).save(TEXTURE.format(hand), optimize=True)


if __name__ == '__main__':
    main()
