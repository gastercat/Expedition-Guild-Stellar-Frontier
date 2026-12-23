#!/usr/bin/env python3
"""Every face of a guild NPC side by side, large and as small as in game.

    python3 .claude/skills/guild-npc/preview_faces.py <out.png> cook [rei ...]

One row for each name, one column for each face (plain, blink, the special
one). The small ones are how a face looks from the counter and from across the
room: a line that is a mouth when large can be a moustache there. Run it from
the root of the repo, after scripts/art/build_npc_<name>.py.
"""
import json
import sys
from pathlib import Path

from PIL import Image

MODELS = Path('kubejs/assets/egsf/models/item/npc')
TEXTURES = Path('kubejs/assets/egsf/textures/item/npc')
FACE = 32               # texels: 8 units of 4
LARGE, SMALL = 256, (64, 32, 20)


def face(model):
    """The first front of the head that is a whole face."""
    texture = Image.open(TEXTURES / (model['textures']['0'].split('/')[-1] + '.png')).convert('RGB')
    k = texture.width / 16
    for element in model['elements']:
        box = [round(v * k) for v in element['faces']['south']['uv']]
        if (box[2] - box[0], box[3] - box[1]) == (FACE, FACE):
            return texture.crop(box)
    sys.exit('no face of 8 by 8 units in this head')


def main(out, names):
    rows = [[face(json.loads(p.read_text())) for p in sorted(MODELS.glob(f'{name}_head*.json'))] for name in names]
    if not all(rows):
        sys.exit(f'no {MODELS}/<name>_head*.json for one of {names}')
    wide, high = LARGE + SMALL[0] + 24, LARGE + 12
    sheet = Image.new('RGB', (wide * max(map(len, rows)), high * len(rows)), (90, 130, 70))
    for j, row in enumerate(rows):
        for i, art in enumerate(row):
            sheet.paste(art.resize((LARGE, LARGE), Image.NEAREST), (i * wide, j * high))
            y = j * high
            for size in SMALL:
                small = art.resize((size, size), Image.NEAREST if size >= FACE else Image.BOX)
                sheet.paste(small, (i * wide + LARGE + 8, y))
                y += size + 10
    sheet.save(out)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
