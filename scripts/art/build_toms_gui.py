"""Recolours the two terminal screens of Tom's Simple Storage into the plates of the
guild exchange, for kubejs/client_scripts/eg_shop_scene.js to float.

Usage, from the repo root:
  python3 -I scripts/art/build_toms_gui.py <toms_storage jar> [preview.png]

The jar is the one pinned in mods/toms-storage.pw.toml. Its textures are MIT, so they
may be changed; the resource pack that dresses the blocks (resourcepacks/) may not.

Nothing moves, only colours change (Project Maintainer, 2026-12-28: the golden frames
and pale slots of the packs were hard on the eyes). Colours and the see-through plate
come from build_lc_gui.py."""

import io, sys, zipfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from build_lc_gui import FLOAT_EDGE, FLOAT_INTERIOR, FLOAT_PLATE, SLOT_LIGHT, edge_distance

OUT = Path('kubejs/assets/egsf/textures/gui')
WIDE = 194                                      # the panel; what is right of it on the sheet are buttons
CLEAR = (WIDE, 10, 11)                          # three crosses, 11 by 11
PICTURES = range(110, 142)                      # rows with small pictures instead of signs: light stays light
ARROW = (84, 128, 112, 146)                      # on the crafting terminal
BUTTON = {'face': (30, 42, 74), 'edge': (74, 85, 116), 'sign': (214, 200, 160)}


def panel(im, crafting):
    alone = im.crop((0, 0, WIDE, 256))
    dist, px = edge_distance(alone), alone.load()
    for y in range(256):
        for x in range(WIDE):
            if px[x, y][3]:
                d = dist[y][x]
                px[x, y] = FLOAT_EDGE if d == 1 else FLOAT_PLATE if d <= 4 else FLOAT_INTERIOR.get(px[x, y][:3], px[x, y])
            if crafting and ARROW[0] <= x < ARROW[2] and ARROW[1] <= y < ARROW[3] and px[x, y][:3] == FLOAT_INTERIOR[(139, 139, 139)][:3]:
                px[x, y] = SLOT_LIGHT + (255,)
    im.paste(alone, (0, 0))


def buttons(im, crafting):
    """16 by 16 each: a grey face with a bevel. Its grey signs become pale gold, coloured
    ones stay."""
    px = im.load()
    for y in range(256):
        for x in range(WIDE, 256):
            r, g, b, a = px[x, y]
            blue = b > 120 and r < 60                       # the cross under the mouse
            if not a or max(r, g, b) - min(r, g, b) > 14 and not blue:
                continue
            face = 125 <= r <= 205
            sign = (255, 226, 130) if blue else BUTTON['sign']
            if y in PICTURES and r < 125:
                sign = tuple(int(v * (.32 + r / 300)) for v in sign)
            px[x, y] = (BUTTON['face'] if face else sign) + (a,)
    for top in range(30, 142, 16):                          # the bevel of every button that is there
        for left in range(WIDE, 242, 16):
            if all(px[left + i, top + 8][3] and px[left + 8, top + i][3] for i in (0, 15)):
                for i in range(16):
                    for p in ((left + i, top), (left + i, top + 15), (left, top + i), (left + 15, top + i)):
                        px[p] = BUTTON['edge'] + (255,)
    x0, y0, n = CLEAR
    for left in range(x0, x0 + 3 * n, n) if crafting else ():
        for i in range(n):
            for p in ((left + i, y0), (left + i, y0 + n - 1), (left, y0 + i), (left + n - 1, y0 + i)):
                px[p] = BUTTON['edge'] + (255,)


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    sheets = []
    for name in ('storage_terminal', 'crafting_terminal'):
        im = Image.open(io.BytesIO(jar.read(f'assets/toms_storage/textures/gui/{name}.png'))).convert('RGBA')
        panel(im, name == 'crafting_terminal')
        buttons(im, name == 'crafting_terminal')
        im.save(OUT / f'{name}.png', optimize=True)
        sheets.append(im)
    if len(sys.argv) > 2:
        out = Image.new('RGBA', (512, 256), (104, 138, 84, 255))
        for i, im in enumerate(sheets):
            out.alpha_composite(im, (i * 256, 0))
        out.resize((1536, 768), Image.NEAREST).convert('RGB').save(sys.argv[2])


if __name__ == '__main__':
    main()
