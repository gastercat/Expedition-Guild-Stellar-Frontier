#!/usr/bin/env python3
"""Generate schematics/eg_relic_house.nbt, where relics are appraised.

    python3 scripts/build_relic_house.py [output.nbt]

Style: docs/design/BUILD_STYLE.md; picture by rena, 2026-12-23. The purple roof
is Macaw's purple concrete, of the same family as the guild hall's blue one, so
it needs nothing from the End. The room is empty.
"""
import argparse
import os

from timber_house import House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1, MID = 16, 12, 8
GLASS = "purple_stained_glass_pane"
CRYSTALS = {0: 4, 1: 3, 2: 1, 3: 3, 4: 2, 5: 1, 6: 2}      # height on the ridge, by distance from the middle


def build():
    b = House(X1, Z1, 5, "purple", [(MID, 4, Z1)])
    b.plinth("polished_andesite")
    front, back, sides = (0, 4, 12, 16), (0, 5, 11, 16), (0, 6, 12)
    b.walls(front, back, sides)
    b.gable_front(b.gables[0])
    b.roof()

    # ---- crystals: along the ridge, and smaller ones down both slopes
    for x in range(MID - 6, MID + 7):
        d = abs(x - MID)
        for h in range(CRYSTALS[d]):
            b.put(x, b.ridge + 1 + h, b.mz, "amethyst_block")
        if d in (0, 1, 3, 4, 6):
            for z in (b.mz - 1, b.mz + 1):
                for h in range(2 if d in (0, 3) else 1):
                    b.put(x, b.main_height(z) + 1 + h, z, "amethyst_block")

    # ---- door between two narrow windows, purple glass everywhere
    b.door(MID, 1, Z1, "south")
    b.window([(x, y, Z1) for x in (MID - 1, MID + 1) for y in (2, 3)], "south", GLASS, sill=False)
    for x in range(MID - 1, MID + 2):
        b.stairs(x, 0, Z1 + 1, "stone_brick_stairs", "north")
    b.put(MID, 7, Z1, "purple_stained_glass")
    for x in (2, 14):
        b.window([(x + i, y, Z1) for i in (-1, 0) for y in (2, 3)] if x == 2 else [(x + i, y, Z1) for i in (0, 1) for y in (2, 3)], "south", GLASS)
    for x in (2, 8, 13):
        b.window([(x + i, y, 0) for i in (0, 1) for y in (2, 3)], "north", GLASS)
    for x, side in ((0, "west"), (X1, "east")):
        b.window([(x, y, z) for z in (3, 9) for y in (2, 3)], side, GLASS)

    b.ends(front, back, sides, lanterns=(4, 12))
    b.ties((4, 12), lantern_z=(4, 8))
    b.counter_spot(8, 4)                              # the appraiser, straight ahead of the door
    b.clear()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_relic_house.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
