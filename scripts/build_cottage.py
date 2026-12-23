#!/usr/bin/env python3
"""Generate schematics/eg_cottage.nbt, a one-room house for one or two players.

    python3 scripts/build_cottage.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. The room (9x7 inside) is empty: the player
furnishes it. The flower boxes are empty too, Create cannot place planted pots.
"""
import argparse
import os

from timber_house import House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1, MID = 10, 8, 5


def build():
    b = House(X1, Z1, 4, "red")
    b.plinth()
    posts = (0, 3, 7, 10)
    b.walls(posts, (0, 5, 10), (4,))
    b.roof()

    b.put(MID, 1, Z1, "air")
    b.door(MID, 1, Z1, "south")
    b.stairs(MID, 0, Z1 + 1, "stone_brick_stairs", "north")
    for x in (1, 8):
        b.window([(x + i, y, Z1) for i in (0, 1) for y in (2, 3)], "south")
        for i in (0, 1):                              # a bed for flowers under the window
            b.put(x + i, 0, Z1 + 1, "dirt")
            b.put(x + i, 0, Z1 + 2, "spruce_trapdoor", facing="south", half="bottom", open="true", powered="false", waterlogged="false")
    for x in (2, 8):
        b.window([(x, y, 0) for y in (2, 3)], "north")
    for x, side in ((0, "west"), (X1, "east")):
        b.window([(x, y, z) for z in (2, 6) for y in (2, 3)], side)

    b.ends(posts, (0, 5, 10), (0, 4, 8), lanterns=(3, 7))
    b.ties((5,), lantern_z=(4,))
    b.chimney(X1 - 2, 1, 11, bottom=5, half=0, fire=False)
    b.clear()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_cottage.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
