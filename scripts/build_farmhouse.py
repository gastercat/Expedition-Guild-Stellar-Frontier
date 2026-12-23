#!/usr/bin/env python3
"""Generate schematics/eg_farmhouse.nbt, a farmhouse with a fenced field in front.

    python3 scripts/build_farmhouse.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. The field is plain dirt around an empty
ditch: the player pours the water, tills and plants (a schematicannon cannot
place water).
"""
import argparse
import os

from timber_house import House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1 = 10, 8
DOOR = 5
WEST, EAST, NEAR, FAR = -2, 12, Z1 + 3, Z1 + 13      # the fence around the field
DITCH = 5


def build():
    b = House(X1, Z1, 4, "red", [(DOOR, 2, Z1)])
    b.plinth()
    front, back = (0, 3, 7, 10), (0, 5, 10)
    b.walls(front, back, (4,))
    b.gable_front(b.gables[0])
    b.roof()
    b.door(DOOR, 1, Z1, "south")
    b.stairs(DOOR, 0, Z1 + 1, "stone_brick_stairs", "north")
    for x in (1, 8):
        b.window([(x + i, y, Z1) for i in (0, 1) for y in (2, 3)], "south")
    b.window([(x, y, 0) for x in (2, 3, 7, 8) for y in (2, 3)], "north")
    for x, side in ((0, "west"), (X1, "east")):
        b.window([(x, y, z) for z in (2, 6) for y in (2, 3)], side)
    b.ends(front, back, (0, 4, 8), lanterns=(3, 7))
    b.ties((5,), lantern_z=(4,))
    b.chimney(1, 2, 12, bottom=5, fire=True)
    b.clear()

    # ---- field: dirt, a ditch one block deep down the middle, a fence with a gate
    for x in range(WEST, EAST + 1):
        for z in range(NEAR, FAR + 1):
            edge = x in (WEST, EAST) or z in (NEAR, FAR)
            b.put(x, -1, z, "cobblestone" if x == DITCH and not edge else "dirt")
            if x == DITCH and not edge:                 # one plank to cross by, in the middle
                b.slab(x, 0, z, "spruce_slab", "top") if z == (NEAR + FAR) // 2 else b.put(x, 0, z, "air")
            else:
                b.put(x, 0, z, base(x, z) if edge else "dirt")
            if edge and x != DOOR:
                sides = [s for s, (i, k) in (("west", (x - 1, z)), ("east", (x + 1, z)), ("north", (x, z - 1)), ("south", (x, z + 1)))
                         if (i in (WEST, EAST) and NEAR <= k <= FAR) or (k in (NEAR, FAR) and WEST <= i <= EAST)]
                b.connected(x, 1, z, "spruce_fence", *sides)
    for z in (NEAR, FAR):
        b.put(DOOR, 1, z, "spruce_fence_gate", facing="south", in_wall="false", open="false", powered="false")
    for x, z in ((WEST, NEAR), (EAST, NEAR), (WEST, FAR), (EAST, FAR)):
        b.connected(x, 2, z, "spruce_fence")
        b.lantern(x, 3, z, False)
    b.put(0, 1, Z1 + 1, "barrel", facing="up", open="false")
    b.put(-1, 1, Z1 + 1, "composter", level="0")
    b.fill(-1, 0, Z1 + 1, 0, 0, Z1 + 1, "cobblestone")
    return b


def base(x, z):
    return "cobblestone" if (x * 7 + z * 13) % 5 else "stone_bricks"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_farmhouse.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
