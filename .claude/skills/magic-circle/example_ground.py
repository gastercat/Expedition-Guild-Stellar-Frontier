"""A small magic circle to start from, meant to lie on the ground.
    python3 .claude/skills/magic-circle/example_ground.py <folder>
Writes ground.obj/.mtl/.png, a picture of it, and probe.zip for the game. The
large upright one, with signs and leaning rings, is scripts/art/star_circle.py."""
import sys
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

sys.path.insert(0, 'scripts/art')
import star_circle as sc  # noqa: E402
from obj_model import model, obj_files, test_pack  # noqa: E402


def polar(r, a):
    return cos(a) * r, sin(a) * r


def layers():
    rim, star = sc.Layer(), sc.Layer()                                       # one layer for each speed
    rim.ring(8, .5, sc.GOLD)
    rim.ring(7, .3, sc.GOLD)
    for i in range(24):
        a = i * pi / 12
        rim.line(polar(7.1, a), polar(7.8, a), .2, sc.GOLD)
    star.ring(6.4, .35, sc.PINK)
    for i in range(8):                                                       # two squares
        a = i * pi / 4
        star.line(polar(6.4, a), polar(6.4, a + pi / 2), .3, sc.PINK)
    return {'rim': rim, 'star': star}


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    made = layers()
    text, materials = sc.obj(made, 'ground.png', 'ground', plane=0, still=())      # still: none, because it will lie flat
    (out / 'ground.obj').write_text(text)
    (out / 'ground.mtl').write_text(materials)
    Image.fromarray(sc.gradient()).save(out / 'ground.png')
    sc.look(made, out / 'ground_view.png')
    test_pack(out / 'probe.zip', {i + 1: (f'ground_{n}', model('ground', show=(n,), every=made, glass=True)) for i, n in enumerate(made)}, obj_files(out, 'ground'))
