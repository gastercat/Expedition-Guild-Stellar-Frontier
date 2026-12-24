#!/usr/bin/env python3
"""Generate schematics/eg_tavern.nbt, the tavern with the contract board.

    python3 scripts/build_tavern.py [output.nbt]

Style: docs/design/BUILD_STYLE.md; picture by rena, 2026-12-23. One hall, two
storeys high and empty: the player furnishes it. The signs on the board are
blank, and there is only earth in the flower beds.
"""
import argparse
import os

from timber_house import House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1, MID = 22, 14, 11
PLATE, BEAM = 8, 4                  # the beam that seems to carry a second floor


def build():
    b = House(X1, Z1, PLATE, "red", [(MID, 5, Z1)])
    b.plinth()
    front, back, sides = (0, 6, 16, 22), (0, 7, 15, 22), (0, 7, 14)
    b.walls(front, back, sides)
    for x in range(X1 + 1):
        for z in (0, Z1):
            b.log(x, BEAM, z, "x")
    for z in range(1, Z1):
        for x in (0, X1):
            b.log(x, BEAM, z, "z")
    b.gable_front(b.gables[0])
    for x in range(MID - 4, MID + 5):                 # the gable is boarded behind the mugs
        for y in range(PLATE + 1, b.gable_height(x, Z1, b.gables[0]) - 1):
            b.put(x, y, Z1, "spruce_planks")
    b.roof()

    # ---- door, windows on both levels
    b.door(MID, 1, Z1, "south")
    b.put(MID, 3, Z1, "spruce_planks")
    for x in (MID - 1, MID + 1):
        for y in (1, 2, 3):
            b.log(x, y, Z1)
    for x in range(MID - 1, MID + 2):
        b.stairs(x, 0, Z1 + 1, "stone_brick_stairs", "north")
    upper = [(x, y, Z1) for x in (7, 8, 10, 11, 12, 14, 15) for y in (5, 6, 7)]
    b.window(upper, "south", sill=False)
    for x in (9, 13):
        for y in (5, 6, 7):
            b.log(x, y, Z1)
    for c in (3, 19):
        for low in (2, 5):
            b.window([(x, y, Z1) for x in (c - 1, c, c + 1) for y in (low, low + 1)], "south", sill=low == 5)
    for x in (8, 14):
        b.window([(x, y, Z1) for y in (2, 3)], "south", sill=False)
    for c in (3, 11, 19):
        b.window([(x, y, 0) for x in (c - 1, c, c + 1) for y in (2, 3)], "north")
        b.window([(x, y, 0) for x in (c, ) for y in (5, 6)], "north")
    for x, side in ((0, "west"), (X1, "east")):
        for z in (3, 10):
            b.window([(x, y, z + i) for i in (0, 1) for y in (2, 3)], side)
            b.window([(x, y, z + i) for i in (0, 1) for y in (5, 6)], side)

    # ---- two mugs of beer in front of the gable
    for side, away in ((-1, "east"), (1, "west")):
        for d in (1, 2):
            for y in (PLATE, PLATE + 1):
                b.put(MID + d * side, y, Z1 + 1, "yellow_wool")
            b.put(MID + d * side, PLATE + 2, Z1 + 1, "white_wool")
        for y in (PLATE, PLATE + 1):
            b.connected(MID + 3 * side, y, Z1 + 1, "birch_fence", away)

    # ---- notice board left of the door
    for x in (6, 9):
        for y in (0, 1, 2, 3):
            b.log(x, y, Z1 + 3)
    for x in (7, 8):
        for y in (2, 3):
            b.put(x, y, Z1 + 3, "spruce_planks")
            b.put(x, y, Z1 + 4, "birch_wall_sign", facing="south", waterlogged="false")
    for x in range(5, 11):
        b.slab(x, 4, Z1 + 3, "spruce_slab")
    for x in (7, 8):
        b.put(x, 0, Z1 + 3, "stone_bricks")

    # ---- flower beds
    for x in (*range(1, 5), *range(17, 22)):
        b.put(x, 0, Z1 + 1, "dirt")
        b.put(x, 0, Z1 + 2, "spruce_trapdoor", facing="south", half="bottom", open="true", powered="false", waterlogged="false")

    b.ends(front, back, sides)
    for x in front:
        b.beam_end(x, BEAM, Z1 + 1, "south")
    for x in (MID - 1, MID + 1):
        b.beam_end(x, BEAM, Z1 + 1, "south")
        b.lantern(x, BEAM - 1, Z1 + 1, True)
    b.ties((6, 11, 16), lantern_z=(4, 10))
    b.counter_spot(5, 10)                             # the hunting section, on the side of the notice board
    b.clear()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_tavern.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
