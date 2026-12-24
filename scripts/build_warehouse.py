#!/usr/bin/env python3
"""Generate schematics/eg_warehouse.nbt, the guild warehouse.

    python3 scripts/build_warehouse.py [output.nbt]

Style: docs/design/BUILD_STYLE.md; picture by rena, 2026-12-23. The hall is one
room, empty but for a few barrels by the door: the player brings the storage.
The platform in front, right of the gate, is free for a frogport.
"""
import argparse
import os

from timber_house import House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1, MID = 26, 14, 13
REACH, FACE = 5, Z1 + 1             # the gate's gable stands one block before the wall


def build():
    b = House(X1, Z1, 5, "grey", [(MID, REACH, FACE)])
    b.plinth("polished_andesite")
    front, back, sides = (0, 4, 8, 18, 22, 26), (0, 5, 10, 16, 21, 26), (0, 4, 10, 14)
    b.walls(front, back, sides)

    # ---- gate: 9 wide, 4 high, right through the wall
    for x in range(MID - REACH, MID + REACH + 1):
        b.put(x, 0, FACE, "stone_bricks")
    b.fill(MID - 4, 0, Z1, MID + 4, 0, FACE, "polished_andesite")
    b.fill(MID - 4, 1, Z1, MID + 4, 4, FACE, "air")
    for x in range(MID - 4, MID + 5):
        b.stairs(x, 0, FACE + 1, "stone_brick_stairs", "north")
    for x in (MID - REACH, MID + REACH):
        b.put(x, 1, FACE, "cobblestone")
        for y in range(2, 5):
            b.log(x, y, FACE)
    b.gable_front(b.gables[0])
    b.roof()

    # ---- windows
    for x in (1, 5, 20, 24):
        b.window([(x + i, y, Z1) for i in (0, 1) for y in (2, 3)], "south")
    for x in (2, 12, 23):
        b.window([(x + i, y, 0) for i in (0, 1) for y in (2, 3)], "north")
    for z in (7,):
        for x, side in ((0, "west"), (X1, "east")):
            b.window([(x, 3, z - 1), (x, 3, z), (x, 3, z + 1)], side)

    # ---- flags, beam ends, lanterns
    for x in (MID - 1, MID, MID + 1):                 # one higher and the eaves cut a corner off
        b.guild_flag(x, 7, FACE + 1, "south")
    b.ends((0, 4, 22, 26), back, sides, lanterns=(4, 22))
    for x in (MID - REACH, MID + REACH):
        b.beam_end(x, 5, FACE + 1, "south")
        b.lantern(x, 4, FACE + 1, True)
    b.ties((5, 9, 17, 21), lantern_z=(4, 10))

    # ---- loading platform and a little stock
    for x in range(20, 23):
        for z in range(Z1 + 1, Z1 + 4):
            b.slab(x, 0, z, "spruce_slab", "top")
    for x, z, high in ((9, 12, 2), (9, 11, 1), (17, 12, 1)):
        for y in range(1, high + 1):
            b.put(x, y, z, "barrel", facing="up", open="false")
    b.counter_spot(19, 8)                             # the keeper, beside the way in from the gate
    b.clear()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_warehouse.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
