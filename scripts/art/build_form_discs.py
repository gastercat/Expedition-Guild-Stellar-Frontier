"""Draws the discs of the transform bench (kubejs/client_scripts/
eg_transform_bench_scene.js).

  python3 scripts/art/build_form_discs.py [preview.png]

One sheet: a row for each state, a column for each step of the outer ring's
turn. The ring has eight equal marks, so after STEPS steps of 45 / STEPS degrees
it looks as it did at the start. The pattern is the weapon's own: the four-part
wheel, gold rims, cyan light. Drawn four times too large and scaled down.
"""
import math
import sys

import numpy as np
from PIL import Image

SIZE, STEPS, OVER = 96, 8, 4
OUT = 'kubejs/assets/egsf/textures/gui/form_discs.png'
# plate, its opacity, rim, light, how strong the light is
STATES = {
    'idle': ((30, 28, 54), 175, (196, 150, 78), (92, 200, 225), .55),
    'carried': ((34, 52, 84), 205, (236, 190, 104), (120, 226, 245), .9),
    'hover': ((52, 96, 128), 225, (255, 236, 180), (200, 250, 255), 1),
    'locked': ((26, 26, 32), 150, (92, 92, 104), (96, 98, 112), .35),
    'slot': ((24, 22, 42), 205, (196, 150, 78), (196, 150, 78), .5),
    'chosen': ((66, 44, 24), 225, (255, 209, 102), (255, 226, 150), 1)}


def disc(plate, alpha, rim, light, strong, turn):
    n = SIZE * OVER
    y, x = (np.mgrid[0:n, 0:n] - (n - 1) / 2) / (n / 2)               # -1 to 1
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y))
    out = np.zeros((n, n, 4))
    def lay(mask, colour, opacity):
        out[mask, :3] = colour
        out[mask, 3] = np.broadcast_to(opacity, r.shape)[mask]
    lay(r < .9, plate, alpha)
    glow = np.clip(1 - r / .9, 0, 1)
    out[..., :3] += (np.array(light) * .28 * strong)[None, None] * (glow ** 1.5)[..., None] * (r < .9)[..., None]
    # the four parts of the wheel, still
    part = np.abs((a + 45) % 90 - 45)
    side = r * np.sin(np.radians(45 - part))
    lay((r > .62) & (r < .655), light, 150 * strong)
    lay((r > .30) & (r < .62) & (np.abs(side) < .012), light, 110 * strong)
    # the turning ring: eight marks, long and short in turn kept equal
    b = (a - turn) % 45
    mark = np.minimum(b, 45 - b)
    lay((r > .70) & (r < .72), light, 170 * strong)
    lay((r > .72) & (r < .83) & (r * np.sin(np.radians(mark)) < .03), light, 235 * strong)
    far = np.abs(b - 22.5)
    lay((np.abs(r - .775) < .035 - .0016 * far) & (far < 14), light, 190 * strong)
    lay((r > .86) & (r < .93), rim, 245)
    lay((r >= .93) & (r < .97), np.array(rim) * .45, 225)
    out = out.reshape(SIZE, OVER, SIZE, OVER, 4)
    weight = out[..., 3:].sum((1, 3))
    colour = (out[..., :3] * out[..., 3:]).sum((1, 3)) / np.maximum(weight, 1)
    return np.dstack([colour, weight / OVER ** 2]).clip(0, 255).astype('uint8')


def main():
    rows = [np.hstack([disc(*look, 45 * i / STEPS) for i in range(STEPS)]) for look in STATES.values()]
    sheet = Image.fromarray(np.vstack(rows))
    sheet.save(OUT, optimize=True)
    print(sheet.size, list(STATES))
    if len(sys.argv) > 1:
        paper = Image.new('RGB', (SIZE * 6, SIZE), (70, 78, 70))
        for i in range(6):
            one = sheet.crop((0, SIZE * i, SIZE, SIZE * (i + 1)))
            paper.paste(one, (SIZE * i, 0), one)
        paper.resize((SIZE * 12, SIZE * 2), 0).save(sys.argv[1])


if __name__ == '__main__':
    main()
