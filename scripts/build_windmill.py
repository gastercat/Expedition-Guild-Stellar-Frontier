#!/usr/bin/env python3
"""Generate schematics/eg_windmill.nbt, a windmill in three steps.

    python3 scripts/build_windmill.py [output.nbt]

Style: docs/design/BUILD_STYLE.md; picture by rena, 2026-12-23. The sails are
plain blocks and stand still. Whoever wants them to turn takes them down and
puts a windmill bearing from Create on the axle.
"""
import argparse
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE, C = 9, 4
STEPS = ((0, 1, 5), (1, 6, 10), (2, 11, 15))         # inset, first course, beam on top
HUB = 14
PLANE = SIZE + 1                                      # z of the sails, clear of the tower
LONG = 7
CREAM = "calcite"


def build():
    b = Build()
    for x in range(-1, SIZE + 1):                     # a stone foot, one wider than the tower
        for z in range(-1, SIZE + 1):
            b.put(x, 0, z, base_block(x, z))
    b.fill(1, 0, 1, SIZE - 2, 0, SIZE - 2, "spruce_planks")

    for inset, low, top in STEPS:
        a, e = inset, SIZE - 1 - inset
        for x in range(a, e + 1):
            for z in range(a, e + 1):
                if x not in (a, e) and z not in (a, e):
                    if low > 1:
                        b.put(x, low - 1, z, "spruce_planks")
                    continue
                corner = x in (a, e) and z in (a, e)
                for y in range(low, top):
                    if corner:
                        b.log(x, y, z)
                    else:
                        b.put(x, y, z, base_block(x, z) if y == 1 else CREAM)
                b.log(x, top, z, "x" if z in (a, e) else "z")
        for x in (a, e) if top != 15 else ():         # the roof covers the last ones
            b.beam_end(x, top, e + 1, "south")
            b.beam_end(x, top, a - 1, "north")
        for z in (a, e) if top != 15 else ():
            b.beam_end(a - 1, top, z, "west")
            b.beam_end(e + 1, top, z, "east")

    # ---- roof: a pyramid of bricks
    for r, y in ((3, 15), (2, 16), (1, 17)):
        for i in range(-r, r + 1):
            for x, z, facing in ((C + i, C - r, "south"), (C + i, C + r, "north"), (C - r, C + i, "east"), (C + r, C + i, "west")):
                if abs(i) == r:
                    b.put(x, y, z, "bricks")
                else:
                    b.stairs(x, y, z, "brick_stairs", facing)
        if r < 3:
            b.fill(C - r + 1, y, C - r + 1, C + r - 1, y, C + r - 1, "spruce_planks")
    b.put(C, 18, C, "bricks")
    b.fill(C - 1, 15, C - 1, C + 1, 15, C + 1, "air")

    # ---- door, steps and windows
    front = SIZE - 1
    for half, y in (("lower", 1), ("upper", 2)):
        b.put(C, y, front, "spruce_door", facing="north", half=half, hinge="left", open="false", powered="false")
    b.put(C, 3, front, "spruce_planks")
    for x in (C - 1, C + 1):
        for y in (1, 2, 3, 4):
            b.log(x, y, front)
        b.beam_end(x, 5, front + 1, "south")
        b.lantern(x, 4, front + 1, True)
    for x in range(C - 1, C + 2):
        b.stairs(x, 0, front + 1, "stone_brick_stairs", "north")
    panes = {"south": lambda i, y, inset: (i, y, SIZE - 1 - inset), "north": lambda i, y, inset: (i, y, inset),
             "west": lambda i, y, inset: (inset, y, i), "east": lambda i, y, inset: (SIZE - 1 - inset, y, i)}
    for side, at in panes.items():
        links = ("west", "east") if side in ("south", "north") else ("north", "south")
        for inset, ys, spots in ((0, (2, 3), (1, 7) if side == "south" else (C - 2, C + 2)), (1, (7, 8), (2, 6)), (2, (12,), (C,) if side != "south" else ())):
            for i in spots:
                for y in ys:
                    b.connected(*at(i, y, inset), "glass_pane", *links)

    # ---- ladders: each stands against a post, as the walls step inwards
    for x, z, low, top in ((C, 1, 1, 5), (C + 1, 2, 6, 10)):
        for y in range(low, top + 1):
            b.log(x, y, z)
            b.put(x, y, z + 1, "ladder", facing="south", waterlogged="false")
    b.lantern(C, 4, C, True)
    b.lantern(C, 9, C + 1, True)

    # ---- axle and four sails, 3 wide: a spar with wool on both sides
    for z in range(SIZE - 3, PLANE + 1):
        b.log(C, HUB, z, "z")
    b.button(C, HUB, PLANE + 1, "south")
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for n in range(1, LONG + 1):
            x, y = C + dx * n, HUB + dy * n
            b.log(x, y, PLANE, "x" if dx else "y")
            for side in (-1, 1):
                if n > 1:
                    b.put(x + side * abs(dy), y + side * abs(dx), PLANE, "spruce_planks" if n == LONG else "white_wool")

    for inset, low, top in STEPS:
        b.air_inside(inset + 1, low, inset + 1, SIZE - 2 - inset, top - 1, SIZE - 2 - inset)
    b.join()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_windmill.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
