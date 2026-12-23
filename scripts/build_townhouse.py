#!/usr/bin/env python3
"""Generate schematics/eg_townhouse.nbt, a house with two floors.

    python3 scripts/build_townhouse.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. The upper floor juts one block over the
front, with a balcony in the middle. Both floors are empty but for the stairs.
"""
import argparse
import os

from schematic_lib import base_block
from timber_house import CREAM, House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1, MID = 14, 10, 7
FLOOR = 5                            # of the upper storey: its beams; the player walks at 6
PLATE = 9
SET_BACK = Z1 - 1                    # the front wall of the ground floor


def build():
    b = House(X1, Z1, PLATE, "red", [(MID, 3, Z1)])
    for x in range(X1 + 1):
        for z in range(SET_BACK + 1):
            b.put(x, 0, z, base_block(x, z))
    b.fill(1, 0, 1, X1 - 1, 0, SET_BACK - 1, "spruce_planks")
    front, back, sides = (0, 4, 10, 14), (0, 5, 9, 14), (0, 5, Z1)

    # ---- two storeys; the upper one starts on the beams of the lower
    def storey(low, top, z_front, stone):
        def column(x, z, post, axis):
            for y in range(low, top):
                if stone and y == low:
                    b.put(x, y, z, "cobblestone" if post else base_block(x, z))
                elif post:
                    b.log(x, y, z)
                else:
                    b.put(x, y, z, CREAM)
            b.log(x, top, z, axis)
        for x in range(X1 + 1):
            column(x, 0, x in back, "x")
            column(x, z_front, x in front, "x")
        for z in range(1, z_front):
            for x in (0, X1):
                column(x, z, z == 5, "z")

    storey(1, FLOOR, SET_BACK, True)
    for x in range(X1 + 1):
        b.log(x, FLOOR, Z1, "x")
    b.fill(1, FLOOR, 1, X1 - 1, FLOOR, SET_BACK, "spruce_planks")
    storey(FLOOR + 1, PLATE, Z1, False)
    for x in (0, X1):
        b.log(x, FLOOR, Z1, "z")
        for z in range(Z1 + 1):
            b.gable_wall(x, z, abs(z - b.mz), b.main_height(z), "z")
    b.gable_front(b.gables[0])
    b.roof()

    # ---- ground floor front
    b.door(MID, 1, SET_BACK, "south")
    b.stairs(MID, 0, SET_BACK + 1, "stone_brick_stairs", "north")
    for x in (2, 11):
        b.window([(x + i, y, SET_BACK) for i in (0, 1) for y in (2, 3)] if x == 11 else [(x - 1 + i, y, SET_BACK) for i in (0, 1, 2) for y in (2, 3)], "south")
    for x in front:                                   # brackets under the jetty
        b.stairs(x, FLOOR - 1, Z1, "spruce_stairs", "north", "top")
        b.beam_end(x, FLOOR, Z1 + 1, "south")
    for x in (4, 10):
        b.lantern(x, FLOOR - 1, Z1 + 1, True)

    # ---- balcony: two doors, a floor of slabs and a rail
    b.door(MID, 6, Z1, "south")
    for x in range(MID - 2, MID + 3):
        b.slab(x, FLOOR, Z1 + 1, "spruce_slab", "top")
        b.slab(x, FLOOR, Z1 + 2, "spruce_slab", "top")
    for x in range(MID - 2, MID + 3):
        sides = [s for s, ok in (("west", x > MID - 2), ("east", x < MID + 2), ("north", abs(x - MID) == 2)) if ok]
        b.connected(x, 6, Z1 + 2, "spruce_fence", *sides)
    for x in (MID - 2, MID + 2):
        b.connected(x, 6, Z1 + 1, "spruce_fence", "south", "north")
    for x in (1, 11):
        b.window([(x + i, y, Z1) for i in (0, 1, 2) for y in (7, 8)], "south")
    for x in (2, 7, 11):
        b.window([(x + i, y, 0) for i in (0, 1) for y in ((2, 3) if x != 11 else ())] + [(x + i, y, 0) for i in (0, 1) for y in (7, 8)], "north")
    for x, side in ((0, "west"), (X1, "east")):
        b.window([(x, y, z) for z in (2, 3, 7) for y in (7, 8)], side)
        b.window([(x, y, z) for z in (7,) for y in (2, 3)], side)

    # ---- stairs along the back wall, going up to the east, with a rail around the opening
    for i in range(5):
        b.stairs(8 + i, 1 + i, 1, "spruce_stairs", "east")
        if i:
            b.stairs(8 + i, i, 1, "spruce_stairs", "west", "top")
        if i < 4:
            b.put(8 + i, FLOOR, 1, "air")
    for x in range(8, 12):
        b.connected(x, FLOOR + 1, 2, "spruce_fence", *(["west", "east"] if 8 < x < 11 else ["east"] if x == 8 else ["west"]))
    b.connected(7, FLOOR + 1, 1, "spruce_fence")

    b.ends((0, 14), back, (0, 5, 10), lanterns=())
    b.ties((3, 11), lantern_z=(5,))
    for x in (3, 11):
        b.lantern(x, FLOOR - 1, 5, True)
    b.chimney(3, 1, 18, bottom=PLATE + 1, half=0, fire=False)
    b.air_inside(1, 1, 1, X1 - 1, FLOOR - 1, SET_BACK - 1)
    b.clear()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_townhouse.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
