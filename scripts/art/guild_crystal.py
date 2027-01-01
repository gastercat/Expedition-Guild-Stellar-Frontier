"""The guild's crystal, one for every machine: rena's model A (.claude/art-briefs/guild_crystal),
picked by the Project Maintainer on 2027-01-02. Rules: docs/design/ART_STYLE.md §6.

Its picture has its own light and its own see-through edges, so it is not painted by mesh_paint:
grown() puts it below the picture of a machine that is painted already, and its faces beside the
machine's. Colours: cyan, red, gold, off.

Units are those of the machine, sixteenths of a block. The crystal is 15.4 high (-6 to 9.4) and
3.6 from its axis at 0. 'crystal' is the shell, 'heart' the light in it.
"""
from pathlib import Path

import numpy as np
from PIL import Image

HOME = Path(__file__).resolve().parents[2] / '.claude/art-briefs/guild_crystal/a'


def read(piece):
    """Its faces: corners, normal and where they are on the picture, in pixels from the top."""
    size = Image.open(HOME / 'crystal.png').size[0]
    v, t, n, out, part = [], [], [], [], ''
    for line in (HOME / 'crystal.obj').read_text().splitlines():
        kind, *rest = line.split() or ['']
        if kind == 'o':
            part = rest[0]
        elif kind in ('v', 'vt', 'vn'):
            {'v': v, 'vt': t, 'vn': n}[kind].append([float(k) for k in rest])
        elif kind == 'f' and part == piece:
            at = [[int(k) - 1 for k in c.split('/')] for c in rest]
            out.append((np.array([v[c[0]] for c in at]), np.array(n[at[0][2]]), np.array([[t[c[1]][0] * size, (1 - t[c[1]][1]) * size] for c in at])))
    return out


def grown(picture, shown, colour, where, unit=1 / 16):
    """picture, shown: from obj_model.painted. where: (part, 'crystal' or 'heart', how large, its middle, how it is turned).
    Returns the picture with the crystal's below it, the same with its alpha, and the parts."""
    own = np.array(Image.open(HOME / f'crystal_{colour}.png').convert('RGBA'))
    tall, wide = picture.shape[:2]
    assert wide == own.shape[1], wide
    height = next(h for h in (512, 1024, 2048) if h >= tall + len(own))
    whole = np.zeros((height, wide, 4), 'uint8')
    whole[..., 3] = 255
    whole[:tall, :, :3] = picture
    whole[tall:tall + len(own)] = own
    out = {n: [(q, f, mat, uv * [1, tall / height], level) for q, f, mat, uv, level in faces] for n, faces in shown.items()}
    for part, piece, size, middle, *turn in where:
        Q = turn[0] if turn else np.eye(3)
        for q, n, uv in read(piece):
            corners = (q * size @ Q.T + middle) * unit
            at = (uv + [0, tall]) / [wide, height]
            out.setdefault(part, []).append((corners[[0, 1, 2, 2]], Q @ n, piece, at[[0, 1, 2, 2]], 'body' if colour == 'off' else 'glow'))
    return whole[..., :3], whole, out
