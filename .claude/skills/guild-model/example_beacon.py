"""A small model to start from: a beacon with a crystal head that can turn.
    python3 .claude/skills/guild-model/example_beacon.py <folder>
Writes beacon.obj/.mtl/.png, a picture of it by day and by night, and probe.zip
for the game. Copy it to scripts/art/build_<name>.py and replace the shapes."""
import sys
from pathlib import Path

sys.path.insert(0, 'scripts/art')
from obj_model import Mesh, model, obj_files, painted, rx, rz, test_pack, views, write_obj  # noqa: E402

COLOURS = {'steel': (84, 86, 108), 'dark': (56, 57, 74), 'white': (232, 224, 212), 'gold': (220, 158, 84),
           'lamp': (255, 214, 140), 'crystal': (96, 190, 255)}
LIT = ('lamp', 'crystal')


def base():
    m = Mesh()                                                               # drawn lying along z, stood up at the end
    m.ring(3, -1, 0, 'dark')
    m.ring(2.4, 0, .8, 'steel')
    m.lathe([(1, .8), (.7, 1.2), (.6, 6), (1, 6.5), (1.5, 7), (0, 7)], 'steel')
    for i in range(4):
        m.box((-.5, 1.6, .8), (.5, 2.2, 2.4), 'gold', rz(i * 90))
        m.plates(-.45, .45, 2.4, 5.6, .62, 'white', rz(i * 90), h=.12)
        m.box((-.2, 2.3, .3), (.2, 2.55, .6), 'lamp', rz(i * 90 + 45))
    return m.turned(rx(-90))


def head():
    m = Mesh()
    m.lathe([(0, 7.4), (.9, 8.2), (.7, 9.4), (0, 10.6)], 'crystal', 6)
    for i in range(3):
        m.box((-.15, 1.4, 7.2), (.15, 1.8, 10), 'gold', rz(i * 120))
    return m.turned(rx(-90))


if __name__ == '__main__':
    out = Path(sys.argv[1])
    parts = {'base': base(), 'head': head()}
    picture, shown = painted(parts, [('base',), ('head',)], COLOURS, LIT, density=12, warm=('lamp',), scale=.5, spill=((20, 70, 120), (92, 52, 14)), width=128)
    write_obj(out, 'beacon', picture, shown, still=('base', 'head'))          # the head turns round an upright axis: that counts as still
    views(picture, shown, out / 'beacon_view.png', [(k * 500, 0, 500, 700, 30, 20, 90, (0, 2.4, 0), k) for k in (0, 1)], LIT, width=1000)
    test_pack(out / 'probe.zip', {1: ('beacon', model('beacon', gui=.1)), 2: ('beacon_head', model('beacon', show=('head',), every=parts))}, obj_files(out, 'beacon'))
