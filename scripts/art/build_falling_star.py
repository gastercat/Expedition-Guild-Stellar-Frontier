"""天穹裁決 · 墜星, the orbital cannon, as a mesh (OBJ).

    python3 -I scripts/art/build_falling_star.py [--preview preview.png] [--probe pack.zip]

Writes falling_star.obj, .mtl and .png to .claude/art-briefs/falling_star/, outside
the pack: the shape is settled, but nothing in the game loads it yet. What was
decided and what is left is in falling_star_brief.md in that folder. Needs
numpy, Pillow for the preview and the probe, and ffmpeg for the probe's sounds
(cannon_sounds.py).

--probe writes a resource pack that shows the model in the game, on a vanilla
item (CustomModelData 1), so that a test needs no change to the
pack. Turn it on, then:

    /summon item_display ~ ~30 ~ {view_range:8f,item:{id:"structure_void",Count:1b,tag:{CustomModelData:1}}}

CustomModelData 2, 3 and 4 are the layers of the magic circle behind it
(star_circle.py): outer, inner, orbits; 5 is the energy between the rails
(energy_flow.py). Summon them at the same place, the cannon first: the
effects are see-through, and what is drawn after them is missing behind them.

The same zip is a data pack: put it in the world's datapacks folder as well,
and /function egsf_probe:charge plays how it opens, egsf_probe:fire
also fires (charge_motion.py, light_effects.py).

The game turns it around: the muzzle points where the entity faces.

Shape: Project Maintainer, 2026-12-23, over several rounds, last after concept
art by Rena.

- The barrel lies along Z: muzzle at -Z, up is +Y. The origin is on the axis,
  at the rear end of the hull. The star stands behind it, across the barrel.
- The parts are drawn in units of their own; the file is in blocks, at full
  size (BLOCK). Every part that moves by itself is an object (Project
  Maintainer, 2026-12-24: it should unfold, and look alive): the barrel is an
  upper and a lower half, and each of them a telescope: a base (rail), five
  tubes and the muzzle; gears, scope, pistons and keel sit on the hull; two accelerator
  rings float round the barrel. prism and kit_1 to kit_6 are its attachments,
  after designs by Rena (art-briefs/falling_star/mods). Joint, wheel, wings and thrusters turn together
  around Z. How they move: kubejs/client_scripts/eg_falling_star.js.
- The parts are drawn in plain colours; mesh_paint.py turns those into one
  texture with shade, wear and brushed metal, and leaves out hidden faces.
- The energy is thin lines, never large crystals (Project Maintainer,
  2026-12-24), and shines by itself.
- A mesh and not boxes, because boxes only give stairs for the slanted edges.
  Forge 1.20.1 has an OBJ loader (net.minecraftforge.client.model.obj.ObjLoader,
  registered as "obj"); this pack has not used it so far.

No random numbers: the same script writes the same files.
"""
import argparse
import copy
import json
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cannon_sounds  # noqa: E402
import charge_motion  # noqa: E402
import energy_flow  # noqa: E402
import light_effects  # noqa: E402
import star_circle  # noqa: E402
from obj_model import I, Mesh, model, obj_files, painted, rx, ry, rz, test_pack, views, write_obj  # noqa: E402

OUT = Path('.claude/art-briefs/falling_star')
BLOCK = 2 / 3                      # blocks per unit: about 120 blocks long
COLOURS = {'steel': (84, 86, 108), 'steel_light': (98, 101, 126), 'dark': (56, 57, 74), 'seam': (40, 41, 54),
           'white': (232, 224, 212), 'gold': (220, 158, 84), 'crystal': (255, 104, 200), 'crystal_light': (255, 190, 234),
           'lamp': (255, 214, 140), 'red': (216, 50, 60), 'black': (35, 34, 43)}
STEEL, STEEL2, DARK, SEAM, WHITE, GOLD, PINK, LIGHT, LAMP, RED, BLACK = COLOURS
LIT = ('crystal', 'crystal_light', 'lamp')     # these shine by themselves
DENSITY = 2.75                     # texels per block: as fine as fits in 512x1024. Every player loads it: at 1024x1024 the game's atlas doubles
GLOSS = 1                          # polished metal (Project Maintainer, 2026-12-24): 0 is worn and matt
H3 = 3 ** .5 / 2
WHEEL = 8                          # how far the star stands behind the hull
RAIL, SLOT = 8, 2.1                # the rails' hexagon, and half the slot between them
WING_TILT = 18                     # degrees the wings lean back
THICK = 1.7                        # half the thickness of a wing
TUBES, TUBE = 5, 12.6              # the barrel is a telescope: so many tubes, each so long
JOINT = -53.95                     # tube i goes from JOINT - TUBE * i to JOINT - TUBE * (i + 1), what is behind the first is the base
BARREL = [(f'rail_{k}', *(f'tube_{k}_{i}' for i in range(1, TUBES + 1)), f'muzzle_{k}') for k in (1, 2)]
FIXED = (*BARREL[0], *BARREL[1], 'hull', 'scope', 'keel', 'piston_1', 'piston_2')     # these never turn round the barrel
TURNING = ('joint', 'wheel', 'thrusters')
MODS = ('prism', *(f'kit_{i}' for i in range(1, 7)))     # only seen when they are mounted


def side(s):
    """A frame on the hull's side s: x runs up, y out of the side, z along the barrel."""
    return np.array([[0, s, 0], [1, 0, 0], [0, 0, 1.]])


def half_hexagon(r, slot):
    return [(-r + slot / 3 ** .5, slot), (-r / 2, r * H3), (r / 2, r * H3), (r - slot / 3 ** .5, slot)]


class Cannon(Mesh):
    """The pieces that come back all over the cannon."""

    def hoop(self, r, z0, z1, n=8, o=(0, 0, 0), groove=None):
        """A gold hoop: two raised lips and a groove between them, dark or lit."""
        k, a, b = lambda t: z0 + (z1 - z0) * t, r - .3, r - .5
        self.lathe([(0, z0), (r - .18, z0), (r, k(.07)), (r, k(.22)), (a, k(.32)), (a, k(.42)), (b, k(.44))], GOLD, n, o)
        self.lathe([(b, k(.44)), (b, k(.56))], groove or SEAM, n, o)
        self.lathe([(b, k(.56)), (a, k(.58)), (a, k(.68)), (r, k(.78)), (r, k(.93)), (r - .18, z1), (0, z1)], GOLD, n, o)

    def lens(self, r, z, o=(0, 0, 0), Q=I, back=False, depth=.7, n=16):
        """A hollow end: a rim, a dark bowl, a thin ring of light and a small core."""
        Q, z = (Q @ np.diag([-1, 1, -1.]), -z) if back else (Q, z)
        put = lambda profile, mat: self.lathe([(a * r, z + b) for a, b in profile], mat, n, o, Q)
        put([(.94, 0), (1, .15), (1, depth), (.93, depth + .15), (.84, depth + .15)], GOLD)
        put([(.84, depth + .15), (.7, .12), (0, .12)], DARK)
        put([(.6, .12), (.6, .2), (.47, .2), (.47, .12)], PINK)
        put([(.3, .12), (.26, .4), (0, .4)], STEEL2)
        put([(.15, .4), (.12, .52), (0, .52)], LIGHT)

    def lamp(self, x, y, z, Q=I, o=(0, 0, 0)):
        """A small warm light in a dark holder, on a face that looks along Q's +Y."""
        self.box((x - .5, y - .1, z - .4), (x + .5, y + .16, z + .4), DARK, Q, o)
        self.box((x - .28, y + .1, z - .2), (x + .28, y + .34, z + .2), LAMP, Q, o)

    def star(self, size, Q, o, h):
        """Four sharp points with a ridge each, facing Q's +Y."""
        o = np.array(o, float)
        top, up = Q @ np.array([0, h * 2.2, 0]) + o, Q @ np.array([0, 1, 0])
        point = [Q @ (np.array([sin(i * pi / 4), 0, cos(i * pi / 4)]) * size * (.24 if i % 2 else 1)) + o for i in range(9)]
        for a, b in zip(point, point[1:]):
            n = np.cross(a - top, b - top)
            n /= np.linalg.norm(n)
            self.quad([top, a, b, b], n if n @ up > 0 else -n, GOLD)

    def shell(self, r, t, z0, z1, mat, slot, sides=(1, -1)):
        """The outer faces of a hexagon split by a slot, t thick, mitred."""
        outer, inner = half_hexagon(r, slot), half_hexagon(r - t / H3, slot)
        for s in sides:
            for k in range(3):
                self.solid([(x, s * y, z) for z in (z0, z1) for x, y in (outer[k], outer[k + 1], inner[k + 1], inner[k])], mat)

    def core(self, r, z0, z1, slot, sides=(1, -1)):
        for s in sides:
            self.solid([(x, s * y, z) for z in (z0, z1) for x, y in half_hexagon(r, slot)], DARK)

    def wedge(self, w0, z0, z1, y0, w1, z2, z3, y1, mat):
        """A block along the barrel whose top differs from its bottom."""
        self.solid([(-w0, y0, z0), (w0, y0, z0), (w0, y0, z1), (-w0, y0, z1), (-w1, y1, z2), (w1, y1, z2), (w1, y1, z3), (-w1, y1, z3)], mat)


# ---- parts ---------------------------------------------------------------
def tube(i):
    """One length of the upper half of the barrel; 0 is the base, which stays in
    the hull. The lower half is the same, turned round."""
    m, r, g = Cannon(), RAIL, SLOT
    z0, z1 = JOINT - TUBE * (i + 1), JOINT - TUBE * i if i else -44
    m.core(r - .6, z0, z1, g, (1,))
    m.shell(r, .8, z0, z1, STEEL, g, (1,))
    faces = [(0, a) for a in (0, -60, 60)]
    foot, z1 = z0, -54 - i * TUBE
    z0 = z1 - 11
    for s, a in faces:
        Q, y = rz(s + a), r * H3 - .02
        x0 = -r / 2 + .45 + (g / H3 + 1.05 if a == 60 else 0)
        x1 = r / 2 - .45 - (g / H3 + 1.05 if a == -60 else 0)
        if a:
            x = (r / 2 - g / H3 - .78) * (-1 if a == 60 else 1)
            m.box((x - .5, y, z0 + .2), (x + .5, y + .14, z1 - .2), DARK, Q)
            for k in (-1, 1):
                m.box((x + k * .5, y, z0 + .2), (x + k * .62, y + .3, z1 - .2), GOLD, Q)
            for k in range(3):
                m.box((x - .17, y + .12, z0 + .9 + k * 3.45), (x + .17, y + .26, z0 + 3.2 + k * 3.45), PINK, Q)
        if i % 2:
            m.plates(x0, x1, z0 + .2, z1 - .2, y, WHITE, Q, rows=(1.3, 5, 1.3))
            x = (x0 + x1) / 2
            for k in (-1, 1):
                m.box((x + k * 1.35, y + .34, z0 + 3), (x + k * 1.5, y + .42, z1 - 3), GOLD, Q)
            m.box((x - .5, y + .3, z0 + 4), (x + .5, y + .5, z1 - 4), STEEL, Q)
        else:
            m.plates(x0, x1, z0 + .2, z1 - .2, y, WHITE, Q, cols=(1, 3.2, 1), rows=(2.2, 1), bolts=GOLD)
    if i < TUBES:
        m.shell(r + .35, .8, z0 - 1.5, z0 - .1, GOLD, g, (1,))
        m.shell(r + .7, .8, z0 - 1.5, z0 - 1.15, GOLD, g, (1,))
        m.shell(r + .7, .8, z0 - .45, z0 - .1, GOLD, g, (1,))
        for s, a in faces:
            m.lamp(0, (r + .35) * H3, z0 - .8, rz(s + a))

    end, start = foot, (JOINT - TUBE * i if i else -56)   # a dashed line along the slot
    m.box((-1.1, g - .22, end), (1.1, g, start), STEEL2)
    m.box((-.6, g - .28, end), (.6, g - .2, start), DARK)
    for z in np.arange(end + .55, start - 1, TUBE / 4):
        m.box((-.2, g - .4, z), (.2, g - .26, z + 2), PINK)
    for x in (-5, 5):
        m.box((x - .18, g - .2, end), (x + .18, g, start), GOLD)
    return m


def muzzle():
    """Whole gold faces, cut at a slant that reaches furthest at the slot."""
    m, r, g = Cannon(), RAIL, SLOT
    m.core(r - .6, -131, JOINT - TUBE * (TUBES + 1), g, (1,))
    m.shell(r, .8, -131, JOINT - TUBE * (TUBES + 1), STEEL, g, (1,))
    back, top, tip, edge = -128.1, -138, -149, r / 2 - g / H3
    corner = r / 2 + .3
    slant = lambda x: top + (tip - top) * (x + corner) / (edge + corner)
    for s in (0,):
        for y0, y1, mat, z in ((r * H3 - .9, r * H3 - .05, DARK, -131), (r * H3 - .1, r * H3 + .95, GOLD, back)):
            m.box((-corner, y0, top), (corner, y1, z), mat, rz(s))
            for a, k in ((-60, 1), (60, -1)):
                m.solid([rz(s + a) @ np.array([k * x, y, e]) for y in (y0, y1)
                         for x, e in ((-corner, z), (edge, z), (edge, tip), (-corner, top))], mat)
        y = r * H3 + .93
        m.plates(-r / 2 + .2, r / 2 - .2, top + .6, back - .4, y, GOLD, rz(s), cols=(1, 3, 1), rows=(3, 1), h=.3)
        strips = [-r / 2 + .2, -r / 2 + 1.6, edge - 1.5, edge - .15]
        for a, k in ((-60, 1), (60, -1)):
            for x0, x1 in zip(strips, strips[1:]):
                for front, z1 in ((None, -133.4), (-133.1, back - .4)):
                    for v, h in ((0, .17), (.2, .3)):
                        xa, xb = x0 + .12 + v, x1 - .12 - v
                        end = lambda x: slant(x) + .55 + v if front is None else front + v
                        m.solid([rz(s + a) @ np.array([k * x, yy, z]) for yy in (y, y + h)
                                 for x, z in ((xa, z1 - v), (xb, z1 - v), (xb, end(xb)), (xa, end(xa)))], GOLD)

        m.lamp(0, r * H3 + 1.2, -129.6, rz(s))
    return m


def hull():
    m = Cannon()
    m.ring(1.6, -50, -43, GOLD)                        # the emitter between them
    m.ring(1.25, -54, -50, STEEL)
    for z in (-53.4, -52.3, -51.2):
        m.ring(1.38, z, z + .3, PINK)
    m.lathe([(0, -56.4), (.85, -54)], STEEL2)
    m.ring(8.4, -41, -4, DARK)
    m.ring(9.1, -9, -3.4, STEEL)
    m.ring(9, -41, -37, STEEL)
    m.hoop(9.7, -8.4, -5)
    m.hoop(9, -20.8, -18.2)
    for i in range(8):
        Q = rz(i * 45)
        if i % 2:
            m.plates(-3.3, 3.3, -18, -9.2, 8.38, STEEL, Q, cols=(1, 2.4, 1), rows=(1, 2), bolts=GOLD)
            m.plates(-3.4, 3.4, -40.8, -37.2, 8.95, STEEL, Q, cols=(1, 1))
        elif i in (2, 6):
            m.plates(-3.3, 3.3, -18, -9.2, 8.1, STEEL, Q, cols=(1, 1), rows=(1, 1), h=.2)
            m.plates(-3.4, 3.4, -40.8, -37.2, 8.95, STEEL, Q, cols=(1, 2, 1))
        m.plates(-3.6, 3.6, -4.8, -3.5, 9.05, STEEL2, Q, cols=(1,) * 4, h=.2)

    for i in range(1, 8, 2):
        m.lamp(0, 9.6, -7.9, rz(i * 45))
        m.lamp(0, 8.95, -19.5, rz(i * 45))
    # clamp that holds the rails
    m.core(9.6, -47, -41, 1.7)
    m.shell(10.4, 1, -47, -41, STEEL, 1.7)
    m.shell(10.9, 1, -47.6, -44.6, GOLD, 1.7)
    m.shell(10.9, 1, -42, -40.2, GOLD, 1.7)
    m.shell(9.2, 1, -52, -47.6, STEEL, 1.8)
    for r, z0, z1, cols in ((9.2, -51.8, -47.8, (1, 2, 1)), (10.4, -44.4, -42.2, (1,) * 5)):
        cut = 1.8 / H3 + .2
        for s in (0, 180):
            for a in (0, -60, 60):
                m.plates(-r / 2 + .4 + (cut if a == 60 else 0), r / 2 - .4 - (cut if a == -60 else 0), z0, z1, r * H3, STEEL, rz(s + a), cols=cols)

    for s in (0, 180):
        for a in (-60, 0, 60):
            m.lamp(0, 10.9 * H3, -46.1, rz(s + a))
    for s in (1, -1):
        m.lathe([(1.9, 0), (1.9, 1.5), (1.7, 1.7), (0, 1.7)], GOLD, 16, *hub(s))
        m.lathe([(1.5, 1.7), (1.5, 1.78), (1.25, 1.78), (1.25, 1.7)], PINK, 16, *hub(s))
        m.lathe([(.8, 1.7), (.65, 2.1), (0, 2.1)], STEEL2, 8, *hub(s))
        window(m, s)
        for t in (1, -1):                              # capacitors, half sunk into the hull
            o = (s * 6.6, t * 6.4, 0)
            m.ring(2.3, -36, -21, STEEL, 16, o)
            for z in (-34.6, -33.4, -26.4, -25.2, -24, -22.8):
                m.ring(2.45, z, z + .55, STEEL2, 16, o)
    tower(m)
    return m


def pistons(t):
    """The sliding part of two capacitors across from each other."""
    m = Cannon()
    for s in (1, -1):
        o = (s * 6.6, s * t * 6.4, 0)
        m.ring(1.7, -37, -31, GOLD, 12, o)             # the rod
        m.hoop(2.75, -30.5, -27.5, 16, o, PINK)
        m.hoop(2.65, -37, -35.4, 16, o)
        m.lens(2.3, -37, o, back=True)
    return m


def hub(s):
    """Where a gear sits, and its frame: z of it points out of the side."""
    return np.array([s * 8.2, 0, -13.6]), np.array([[0, 0, s], [0, 1, 0], [1, 0, 0.]])


def gears():
    m = Cannon()
    for s in (1, -1):
        gear(m, s)
    return m


def gear(m, s):
    o, S = hub(s)
    m.lathe([(0, 0), (4.2, 0), (4.2, .8), (4, 1), (0, 1)], GOLD, 40, o, S)
    m.lathe([(3.4, 1.02), (0, 1.02)], DARK, 40, o, S)
    for i in range(10):
        m.solid([S @ rz(i * 36) @ np.array(p) + o for p in ((-.95, 4, 0), (.95, 4, 0), (.6, 5.4, 0), (-.6, 5.4, 0),
                                                            (-.95, 4, .95), (.95, 4, .95), (.5, 5.2, .95), (-.5, 5.2, .95))], GOLD)
    for i in range(5):
        for y0, y1 in ((1.7, 3.5), (-3.5, -1.7)):
            m.box((-.3, y0, 1), (.3, y1, 1.5), GOLD, S @ rz(i * 36 + 18), o)


def window(m, s):
    Q = rz(-90 * s)
    m.box((s * 8, -2.6, -36), (s * 8.9, 2.6, -22), STEEL)
    m.box((s * 9, -1.9, -35), (s * 9.4, 1.9, -23), DARK)
    for x0, x1 in ((-2.6, -1.95), (1.95, 2.6)):
        m.plates(x0, x1, -36, -22, 8.9, STEEL2, Q, rows=(1,) * 5, h=.3)
    for z0, z1 in ((-22.9, -22), (-36, -35.1)):
        m.plates(-1.9, 1.9, z0, z1, 8.9, GOLD, Q, h=.35)
    for i in range(7):                                 # chevrons of light, towards the muzzle
        z = -34.5 + i * 1.5
        for t in (1, -1):
            m.solid([(x, t * y, z + e) for x in (s * 9.35, s * 9.62) for y, e in ((0, 0), (1.45, 1.3), (1.45, 1.72), (0, .42))], PINK)


def tower(m):
    """The aiming tower, a low fairing on the back of the hull."""
    m.wedge(5.6, -35, -2.6, 7.4, 4.4, -32, -5, 9.6, DARK)
    m.wedge(4.4, -32, -5, 9.6, 4.4, -31.5, -5.6, 11.3, STEEL)
    m.wedge(4.4, -31.5, -5.6, 11.3, 2.95, -28.8, -7.8, 12.7, STEEL)
    m.plates(-2.7, 2.7, -28.4, -8.2, 12.7, WHITE, cols=(1, 3.4, 1), rows=(1.4, 3, 3, 1.4), h=.5, bolts=GOLD)
    m.box((-2.6, 12.7, -20), (2.6, 13.1, -17), WHITE)
    m.star(4.4, I, (0, 13.2, -18.5), .6)
    for s in (1, -1):
        for z in np.arange(-30.6, -26.6, .9):
            m.box((s * 4.4, 9.8, z), (s * 4.75, 11.2, z + .45), STEEL2)
        m.plates(9.75, 11.25, -11.6, -5.2, 4.4, STEEL, side(s), rows=(1, 1, 1), h=.3)
        m.solid([(s * 4.3, 11.25, -31), (s * 4.7, 11.6, -30.6), (s * 4.7, 11.6, -6), (s * 4.3, 11.25, -6),
                 (s * 2.95, 12.75, -29), (s * 3.2, 13.15, -28.8), (s * 3.2, 13.15, -7.8), (s * 2.95, 12.75, -7.8)], GOLD)
        m.box((s * 4.4, 9.9, -26), (s * 4.55, 11, -12.2), DARK)
        for z in np.arange(-25.7, -12.6, 1.1):
            m.box((s * 4.5, 10.1, z), (s * 4.72, 10.8, z + .34), PINK)
        m.box((s * 4.4, 8.9, -32.4), (s * 5.4, 9.7, -4), GOLD)
        for z in (-29, -18.2, -7.4):
            m.lamp(9.3, 5.4, z, side(s))


def scope():
    m, o = Cannon(), (0, 10.4, 0)
    m.ring(2.7, -37, -27, STEEL, 16, o)
    m.hoop(3.2, -38, -35.4, 16, o)
    m.ring(2.85, -34.4, -33.8, STEEL2, 16, o)
    m.ring(2.85, -33, -32.4, STEEL2, 16, o)
    m.lens(2.75, -38, o, back=True)
    return m


def keel():
    """The energy magazine along the belly, four cells a side."""
    m = Cannon()
    m.wedge(4.6, -42, -7, -7.4, 4.6, -42, -7, -10, DARK)
    m.wedge(4, -43, -9, -10, 4, -43, -9, -12.4, STEEL)
    m.wedge(4, -43, -9, -12.4, 1.8, -38, -15, -14.4, DARK)
    for w0, a, b, z0, w1, c, d, z1, mat in ((4, -10, -12.4, -43, .7, -10.2, -10.9, -52, STEEL), (1.6, -9.9, -11.5, -49.4, .4, -10.2, -10.7, -54.5, GOLD)):
        m.solid([(-w0, a, z0), (w0, a, z0), (w0, b, z0), (-w0, b, z0), (-w1, c, z1), (w1, c, z1), (w1, d, z1), (-w1, d, z1)], mat)
    for s in (1, -1):
        m.box((s * 4, -10.3, -43), (s * 4.8, -9.5, -8), GOLD)
        m.box((s * 3.2, -12.9, -41), (s * 4.2, -12.2, -12), GOLD)
        m.box((s * 4.7, -10, -42.6), (s * 5, -9.8, -8.4), STEEL)
        for z in (-40, -25.2, -10.6):
            m.lamp(-9.9, 5, z, side(s))
        m.plates(-9.4, -7.8, -40.6, -7.4, 4.6, STEEL, side(s), rows=(2, 1, 3, 1, 3, 1, 2), h=.25)
        for i in range(4):
            z, y = -39 + i * 6.4, -11.25
            m.box((s * 3.8, -12.1, z - .15), (s * 4.3, -10.4, z + 5.75), SEAM)
            for k in range(6):                         # one cell is six thin bars
                m.box((s * 4.25, -11.85, z + .32 + k * .9), (s * 4.5, -10.65, z + .62 + k * .9), PINK)
        m.star(2.2, rz(-90 * s), (s * 4.6, -11.2, -26.5), .5)
    return m


def accelerator():
    """A ring in three pieces that floats round the barrel. Its middle is the origin."""
    m = Cannon()
    at = lambda r, a, z: (r * sin(a * pi / 180), r * cos(a * pi / 180), z)

    def arc(a0, a1, r0, r1, z, mat, lean=0):
        """From angle to angle; lean slants the far end."""
        m.solid([at(r, a, e * z * k) for r in (r0, r1) for a, e, k in ((a0, -1, 1), (a1, -1, 1 - lean), (a1, 1, 1 - lean), (a0, 1, 1))], mat)

    for i in range(3):
        for k in range(4):
            a = i * 120 + k * 20
            arc(a, a + 20, 10.6, 11.9, 1.5, STEEL if k % 2 else STEEL2)
            arc(a + .8, a + 19.2, 11.8, 12.3, .95, WHITE)
            arc(a + 3, a + 17, 12.2, 12.42, .2, PINK)
            arc(a + 3, a + 17, 10.42, 10.7, .25, PINK)
        for a, d in ((i * 120, -9), (i * 120 + 80, 9)):      # gold claws at both ends
            arc(a, a - d * .35, 10.3, 12.7, 2.1, GOLD)
            arc(a, a + d, 10.7, 12.3, 1.9, GOLD, .85)
    return m


def joint():
    """Turntable, bearing with twelve lights, and a brace to each wing."""
    m = Cannon()
    m.ring(8.6, -3.4, -1.8, STEEL)
    m.hoop(7.9, -1.9, -.2)
    m.ring(6.4, -.4, 4, DARK, 12)
    m.ring(7.6, 3.2, 4.8, STEEL, 12)
    for i in range(12):
        m.box((-.6, 6, .3), (.6, 6.5, 2.8), STEEL2, rz(15 + i * 30))
        m.box((-.16, 6.4, .6), (.16, 6.66, 2.5), PINK, rz(15 + i * 30))
    for i in range(6):
        Q = rz(i * 60)
        for w, outline, mat in ((1.5, ((7, -5), (9.6, -5), (12.6, 8), (7, 8)), STEEL), (.8, ((9.5, -5.2), (10.2, -5.2), (13.3, 8), (12.5, 8)), GOLD)):
            m.solid([Q @ np.array([x, y, z]) for x in (-w, w) for y, z in outline], mat)
        for t in (1, -1):
            for w, y0, y1, z0, z1, mat in ((1.75, 7.4, 9.8, 1.2, 6.8, STEEL2),
                                           *((1.88, 7.9, 9.3, z, z + .3, PINK) for z in (1.9, 3, 4.1, 5.2)), (1.75, 7.4, 9.2, -3.4, .6, STEEL2)):
                m.box((t * 1.5, y0, z0), (t * w, y1, z1), mat, Q)
    return m


def wheel():
    m = Cannon()
    m.ring(8, WHEEL - 3.4, WHEEL + 3, DARK, 6)
    m.hoop(8.5, WHEEL + 1.2, WHEEL + 3.3, 6)
    m.ring(6.6, WHEEL + 3, WHEEL + 3.8, STEEL, 6)
    return m


def blade(angle):
    """The frame of a wing, a point in it, and half its width at r."""
    Q = ry(90) @ rx(angle) @ ry(WING_TILT)
    return Q, lambda x, y, r: Q @ np.array([y, x, -r]) + np.array([0, 0, WHEEL]), lambda r: float(np.interp(r, [6, 12.5, 28.5], [2.8, 6.3, 1.3]))


NOZZLE = 25.4                      # how far out on a wing


def kit(angle):
    """What the recoil wings add to one wing: a warning stripe along one edge and a nozzle that looks back."""
    m, h = Cannon(), THICK
    Q, at, width = blade(angle)
    back = 1 if (Q @ np.array([1, 0, 0]))[2] > 0 else -1

    def slab(r0, r1, inner, outer, y, mat, slant=0):
        m.solid([at(x, k * y, r) for k in (-1, 1) for x, r in ((width(r0) + inner, r0), (width(r0 + slant) + outer, r0 + slant),
                                                               (width(r1 + slant) + outer, r1 + slant), (width(r1) + inner, r1))], mat)

    slab(12.6, 24.2, -1.2, 1.05, h + .25, STEEL)
    for i in range(9):
        slab(13.5 + i * 1.12, 14.62 + i * 1.12, -1.0, 1.3, h + .55, BLACK if i % 2 else RED, -.9)
    slab(11.9, 13.3, -1.5, 1.5, h + .8, GOLD)
    slab(23.2, 24.3, -1.2, 1.4, h + .7, GOLD)
    m.box((-h - .5, -1.7, -NOZZLE - 1.7), (h + .5, 1.7, -NOZZLE + 1.7), STEEL, Q, (0, 0, WHEEL))
    m.box((-h - .8, -1.2, -NOZZLE - 1.2), (h + .8, 1.2, -NOZZLE + 1.2), GOLD, Q, (0, 0, WHEEL))
    N = Q @ ry(90 * back)                                                     # z of N points out of the back of the wing
    o = at(0, 0, NOZZLE)
    put = lambda profile, mat: m.lathe(profile, mat, 12, o, N)
    put([(0, h + .7), (1.9, h + .7), (1.9, h + 1.5), (0, h + 1.5)], GOLD)
    put([(1.45, h + 1.4), (1.45, h + 3.6)], STEEL2)
    for z in (1.8, 2.5, 3.2):
        put([(1.45, h + z), (1.65, h + z + .1), (1.65, h + z + .3), (1.45, h + z + .4)], DARK)
    put([(1.4, h + 3.5), (1.9, h + 3.5), (1.9, h + 4.1), (1.7, h + 4.1), (2.6, h + 7), (3, h + 7), (3, h + 7.9), (2.5, h + 7.9)], GOLD)
    put([(2.5, h + 7.9), (1.5, h + 5.4), (0, h + 5.4)], DARK)
    put([(2.15, h + 7.2), (1.75, h + 6.2)][::-1], PINK)
    put([(.9, h + 5.45), (.7, h + 5.7), (0, h + 5.7)], LIGHT)
    return m


def prism():
    """A hexagon that floats round the ball at the muzzle, with a star of thin light in it. Its middle is the origin."""
    m = Cannon()
    for i in range(6):
        Q = rz(60 * i)                                                       # a corner, and the line of light across from it
        for f in (1, -1):
            m.box((-12.1, 6.65, f * .1), (12.1, 7.35, f * .55), DARK, Q)
            m.box((-12, 6.82, f * .5), (12, 7.18, f * .8), PINK, Q)
        m.box((-1.9, 13.6, -2.7), (1.9, 20.2, 2.7), STEEL, Q)
        m.box((-1.5, 15.6, -3), (1.5, 20.5, 3), GOLD, Q)
        m.box((-1.1, 13.1, -1.4), (1.1, 14, 1.4), DARK, Q)
        for f in (1, -1):
            m.box((-1.05, 14.3, f * 2.9), (1.05, 19.4, f * 3.2), DARK, Q)
            for k, mat in enumerate((PINK, LIGHT, PINK)):
                m.box((-.62, 14.9 + 1.5 * k, f * 3.1), (.62, 15.6 + 1.5 * k, f * 3.4), mat, Q)
        m.box((-1, 14, 2.6), (1, 15.8, 5), DARK, Q)                          # it is held from the muzzle's side
        m.box((-.6, 14.4, 5), (.6, 15.4, 5.3), PINK, Q)
        E = rz(60 * i + 30)                                                  # an edge, and where two lines of light cross
        m.box((-8.2, 14.4, -1.7), (8.2, 16.5, 1.7), DARK, E)
        m.box((-3.4, 14.1, -2.1), (3.4, 16.9, 2.1), STEEL2, E)
        for x in (1, -1):
            m.box((x * 3.8, 16.1, -2.2), (x * 7.7, 17.2, 2.2), GOLD, E)
            m.box((x * 4, 14.5, -2.05), (x * 6.6, 15.7, 2.05), WHITE, E)
        for f in (1, -1):
            m.box((-2.7, 14.35, f * 2.05), (2.7, 14.65, f * 2.3), PINK, E)
            for k in range(5):
                m.box((-2.4 + k * 1.05, 15.1, f * 2.05), (-1.8 + k * 1.05, 16.4, f * 2.3), LAMP if k == 2 else GOLD, E)
            m.box((-.75, 7.35, f * .1), (.75, 8.85, f * .95), DARK, E)
            m.box((-.35, 7.75, f * .9), (.35, 8.45, f * 1.15), LAMP, E)
    return m


def wing(angle):
    """One blade. In its own frame x runs across it, y out of its face, r from
    the axis to the tip."""
    m, h = Cannon(), THICK
    Q, at, width = blade(angle)

    def panel(r0, r1, a, b, y0, y1, mat, v=0):
        """Between two slanted lines a(r) and b(r), bevelled by v."""
        k = v if b(r0) > a(r0) else -v
        m.solid([at(x, y0, r) for x, r in ((a(r0), r0), (b(r0), r0), (b(r1), r1), (a(r1), r1))]
                + [at(x, y1, r) for x, r in ((a(r0) + k, r0 + v), (b(r0) - k, r0 + v), (b(r1) - k, r1 - v), (a(r1) + k, r1 - v))], mat)

    def ridge(r0, r1, w0, w1, y0, t0, t1, y1, mat):
        m.solid([at(x, y0, r) for x, r in ((-w0, r0), (w0, r0), (w1, r1), (-w1, r1))]
                + [at(x, y1, r) for x, r in ((-t0, r0), (t0, r0), (t1, r1), (-t1, r1))], mat)

    for r0, r1 in ((6, 12.5), (12.5, 28.5)):           # the blade thins towards its edge
        panel(r0, r1, lambda r: -width(r), width, -.4, .4, STEEL)
        for f in (1, -1):
            w0, w1 = width(r0), width(r1)
            ridge(r0, r1, w0, w1, f * .4, max(.3, w0 - 1.1), max(.3, w1 - 1.1), f * h, STEEL)
    for t in (1, -1):
        # gold: the edge in two lengths, a clasp on the shoulder, a cap at the tip
        for r0, r1, out, inside, y in ((6.4, 12.5, .35, .35, .55), (12.5, 28.5, .35, .35, .55), (12.9, 17.2, .75, 1.1, .95), (24.6, 28.4, .6, 1.1, 1.25)):
            panel(r0, r1, lambda r: t * (width(r) - inside), lambda r: t * (width(r) + out), -y, y, GOLD)
        for f in (1, -1):
            for r0, r1 in ((8.6, 12.35), (12.65, 17.8), (18.1, 23.6)):
                panel(r0, r1, lambda r: t * 1.45, lambda r: t * max(1.75, width(r) - 1.55), f * (h - .05), f * (h + .4), WHITE, .2)
    for f in (1, -1):                                  # a thin broken line in a dark channel
        half = lambda r: float(np.interp(r, (7.2, 26), (.8, .5)))
        panel(7.2, 26, lambda r: -half(r), half, f * (h - .1), f * (h + .14), DARK)
        for t in (1, -1):
            panel(7.2, 26, lambda r: t * half(r), lambda r: t * (half(r) + .16), f * (h - .1), f * (h + .32), GOLD)
        for r0, r1 in ((8, 14.4), (15, 19.6), (20.2, 23), (23.6, 25.2)):
            panel(r0, r1, lambda r: -.2, lambda r: .2, f * (h + .1), f * (h + .28), PINK)
    for f in (1, -1):
        panel(26.5, 27.6, lambda r: -.55, lambda r: .55, f * (h - .1), f * (h + .16), DARK)
        panel(26.8, 27.3, lambda r: -.3, lambda r: .3, f * (h + .1), f * (h + .34), LAMP)
    for r0, r1, a, b, mat in ((28.2, 29.5, 1.25, 1.75, GOLD), (29.5, 29.85, 1.55, 1.5, PINK), (29.85, 30.7, 1.7, 1.55, STEEL2),   # the tip
                              (30.7, 31.05, 1.35, 1.3, PINK), (31.05, 34.2, 1.5, .06, STEEL)):
        m.solid([at(x * w, y * w, r) for r, w in ((r0, a), (r1, b)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat)
    return m


def thrusters():
    m = Cannon()
    for i in range(4):
        o = rz(45 + i * 90) @ np.array([0, 4.3, 0]) + np.array([0, 0, WHEEL])
        end = 17 if i % 2 else 13
        m.ring(2.3, 3, end, STEEL, 16, o)
        m.hoop(2.8, end - 5.6, end - 3.2, 16, o)
        m.hoop(2.8, end - 1, end + .6, 16, o)
        for z in np.arange(4.4, end - 6, 1.1):
            m.ring(2.5, z, z + .5, STEEL2, 16, o)
        m.lens(2.75, end + .6, o, depth=2.2)
    return m


def build():
    low = lambda m: copy.deepcopy(m).turned(rz(180))
    ring, half = accelerator(), [*(tube(i) for i in range(TUBES + 1)), muzzle()]
    parts = {**dict(zip(BARREL[0], half)), **{n: low(m) for n, m in zip(BARREL[1], half)}, 'hull': hull(), 'gears': gears(), 'scope': scope(),
             'keel': keel(), 'piston_1': pistons(1), 'piston_2': pistons(-1), 'ring_1': ring, 'ring_2': copy.deepcopy(ring), 'joint': joint(), 'wheel': wheel()}
    for i in range(6):
        parts[f'wing_{i + 1}'] = wing(30 + i * 60)
    for i in range(6):
        parts[f'kit_{i + 1}'] = kit(30 + i * 60)
    parts['prism'] = prism()
    parts['thrusters'] = thrusters()
    return parts


# ---- output --------------------------------------------------------------
def write_effects():
    from PIL import Image
    text, materials, count = energy_flow.obj()
    (OUT / 'energy_flow.obj').write_text(text)
    (OUT / 'energy_flow.mtl').write_text(materials)
    (OUT / 'energy_flow.png.mcmeta').write_text(energy_flow.mcmeta())
    Image.fromarray(energy_flow.picture()).save(OUT / 'energy_flow.png', optimize=True)
    print('energy faces', count)
    text, materials, count = light_effects.obj()
    (OUT / 'light_effects.obj').write_text(text)
    (OUT / 'light_effects.mtl').write_text(materials)
    Image.fromarray(light_effects.picture()).save(OUT / 'light_effects.png', optimize=True)
    print('light faces', count)
    layers = star_circle.circle()
    text, materials = star_circle.obj(layers, 'star_circle.png')
    (OUT / 'star_circle.obj').write_text(text)
    (OUT / 'star_circle.mtl').write_text(materials)
    Image.fromarray(star_circle.gradient()).save(OUT / 'star_circle.png', optimize=True)
    print('circle faces', {n: 2 * len(k.faces) for n, k in layers.items()})


def probe(path):
    """Everything in one zip that is resource pack and data pack."""
    names = (*FIXED, 'gears', 'ring_1', 'ring_2', *TURNING, *(f'wing_{i}' for i in range(1, 7)), *MODS)
    layers, lights = ('outer', 'inner', 'orbits'), charge_motion.LIGHTS
    models = {1: ('falling_star', model('falling_star')), 5: ('energy_flow', model('energy_flow', glass=True))}
    for i, layer in enumerate(layers):
        models[i + 2] = f'star_circle_{layer}', model('star_circle', show=(layer,), every=layers, glass=True)
    for part, number in charge_motion.PARTS.items():                         # the cannon again, in the parts that move
        if 10 <= number < 20:
            shown = {'hull': (*FIXED, 'gears'), 'turn': TURNING}.get(part, (part,))
            models[number] = f'falling_star_{part}', model('falling_star', show=shown, every=names)
    for part, number in lights.items():
        models[number] = f'light_{part}', model('light_effects', show=(part,), every=lights, glass=part not in light_effects.SOLID)
    files = {k: v for n in ('falling_star', 'star_circle', 'energy_flow', 'light_effects') for k, v in obj_files(OUT, n).items()}
    for n, text in charge_motion.functions(WHEEL * BLOCK).items():
        files[f'data/egsf_probe/functions/{n}.mcfunction'] = text
    for n, x in cannon_sounds.sounds().items():
        files[f'assets/egsf_probe/sounds/cannon/{n}.ogg'] = cannon_sounds.ogg(x)
    files['assets/egsf_probe/sounds.json'] = json.dumps({f'cannon.{n}': {'sounds': [f'egsf_probe:cannon/{n}']} for n in (*cannon_sounds.TIMES, *cannon_sounds.UNFOLD, *cannon_sounds.HELD)})
    test_pack(path, models, files, 'EGSF probe: falling star. Test only.')


SHIPPED = Path('kubejs/assets/egsf')
SOUNDS = ('open', 'emerge', 'unfold', 'stow', 'wings', 'spin', 'hum', 'strike', 'burn', 'fade')


def ship():
    """What the game needs of it, into the pack: one model for each part that
    moves by itself. Their order is FS_PARTS in kubejs/startup_scripts/eg_falling_star.js."""
    names = (*FIXED, 'gears', 'ring_1', 'ring_2', *TURNING, *(f'wing_{i}' for i in range(1, 7)), *MODS)
    layers, lights = ('outer', 'inner', 'orbits'), charge_motion.LIGHTS
    models = {'turn': model('falling_star', show=TURNING, every=names),
              **{f'barrel_{k + 1}': model('falling_star', show=BARREL[k], every=names) for k in (0, 1)},      # once it is out, one piece
              **{n: model('falling_star', show=(n,), every=names) for n in names if n not in TURNING},
              **{n: model('star_circle', show=(n,), every=layers, glass=True) for n in layers}, 'flow': model('energy_flow', glass=True),
              **{n: model('light_effects', show=(n,), every=lights, glass=n not in light_effects.SOLID) for n in lights if n != 'pillars'}}
    here = lambda text: text.replace('egsf_probe:models/item/', 'egsf:models/item/falling_star/').replace('egsf_probe:item/', 'egsf:item/falling_star/')
    files = {f'models/item/falling_star/{n}.json': here(json.dumps(m, indent=1)) for n, m in models.items()}
    for n in ('falling_star', 'star_circle', 'energy_flow', 'light_effects'):
        for path, data in obj_files(OUT, n).items():
            files[path.replace('assets/egsf_probe/', '').replace('/item/', '/item/falling_star/')] = here(data) if isinstance(data, str) else data
    made = cannon_sounds.sounds()
    for n in SOUNDS:
        files[f'sounds/falling_star/{n}.ogg'] = cannon_sounds.ogg(made[n])
    files['sounds.json'] = json.dumps({f'falling_star.{n}': {'sounds': [f'egsf:falling_star/{n}']} for n in SOUNDS}, indent=2) + '\n'
    for path, data in files.items():
        path = SHIPPED / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode() if isinstance(data, str) else data)
    print('shipped', len(files), 'files,', sum(len(d) for d in files.values()) // 1024, 'KB')


SHOTS = ((0, 0, 2000, 640, -90, 0, 10.2, (0, 0, -56), 0), (0, 640, 1000, 640, -38, 14, 7.4, (0, 0, -52), 0), (1000, 640, 1000, 640, -118, 14, 20, (0, 0, -22), 0),
         (0, 1280, 1000, 640, -150, 14, 21, (0, 0, -122), 0), (1000, 1280, 1000, 640, -28, 10, 9.5, (0, 0, 0), 0), (0, 1920, 2000, 640, -90, 0, 10.2, (0, 0, -56), 1))


def main():
    args = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    args.add_argument('--preview', help='also draw the model from five sides, and at night')
    args.add_argument('--probe', help='also write a resource pack that shows the model in the game')
    args.add_argument('--ship', action='store_true', help='also write the parts and sounds into kubejs/assets/egsf')
    args.add_argument('--effects', action='store_true', help='only the magic circle and the energy; the cannon stays as it is on disk')
    args = args.parse_args()
    if args.effects:
        write_effects()
        if args.ship:
            ship()
        return probe(args.probe) if args.probe else None
    parts = build()
    same = {**{f'wing_{i}': 'wing_1' for i in range(1, 7)}, **{f'kit_{i}': 'kit_1' for i in range(1, 7)}, **{f'tube_1_{i}': f'tube_1_{i - 2}' for i in (3, 4)}}
    same = {**same, **{b: same.get(a, a) for a, b in zip(*BARREL)}, 'piston_2': 'piston_1', 'ring_2': 'ring_1'}     # painted once
    groups = [(n,) for n in parts if n not in TURNING and same.get(n, n) == n]
    picture, shown = painted(parts, [*groups, TURNING], COLOURS, LIT, DENSITY, ('lamp',), BLOCK, same, width=512, gloss=GLOSS)
    write_obj(OUT, 'falling_star', picture, shown, FIXED, 'build_falling_star.py')
    write_effects()
    points = np.concatenate([f[0] for m in parts.values() for f in m.faces]) * BLOCK
    print('faces', sum(map(len, shown.values())), {n: len(f) for n, f in shown.items()})
    print('blocks', np.ptp(points, 0).round(1))
    if args.preview:
        shown = {n: faces for n, faces in shown.items() if n not in MODS}
        for n, z in (('ring_1', -72), ('ring_2', -114)):                      # where the rings float in the game
            shown[n] = [(q + np.array([0, 0, z * BLOCK]), *rest) for q, *rest in shown[n]]
        views(picture, shown, args.preview, [(*a, scale / BLOCK, np.array(at) * BLOCK, night) for *a, scale, at, night in SHOTS], LIT)
    if args.ship:
        ship()
    if args.probe:
        probe(args.probe)


if __name__ == '__main__':
    main()
