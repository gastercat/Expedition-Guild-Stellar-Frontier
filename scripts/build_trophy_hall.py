#!/usr/bin/env python3
"""Generate schematics/eg_trophy_hall.nbt, the hall of trophies.

    python3 scripts/build_trophy_hall.py [output.nbt]

Style: docs/design/BUILD_STYLE.md; picture by rena, 2026-12-23. The room is one
piece and the back wall has no post or window: that is where the player hangs
the heads. The three dragons on the roof are wool.
"""
import argparse
import os

from timber_house import House

HERE = os.path.dirname(os.path.abspath(__file__))
X1, Z1, DOOR = 28, 14, 26
BAYS = (4, 12, 20)                   # middles of the arched windows, each under its dragon
DRAGONS = (("white_wool", "light_gray_wool"), ("red_wool", "pink_wool"), ("purple_wool", "magenta_wool"))


def dragon(b, c, skin, horn):
    """A head lying on the front slope: a long snout over the eaves, eyes set wide, horns swept back up the roof."""
    y0, front = b.plate + 1, Z1

    def on_roof(x, y, z, name):
        if y >= b.height(x, z):                       # nothing may show inside the hall
            b.put(x, y, z, name)

    for x in range(c - 2, c + 3):
        for y in range(y0, y0 + 5):
            for z in range(front - 3, front + 1):
                if not (abs(x - c) == 2 and y in (y0, y0 + 4)):
                    on_roof(x, y, z, skin)
    for x in range(c - 1, c + 2):                     # snout: the lower jaw is one shorter
        for z in range(front + 1, front + 4):
            b.put(x, y0 + 1, z, skin)
            if z < front + 3:
                b.put(x, y0, z, skin)
    for side, away in ((-1, "west"), (1, "east")):
        b.put(c + 2 * side, y0 + 2, front, "black_concrete")
        b.put(c + side, y0 + 2, front + 1, skin)      # brow, shading the eye
        b.button(c + side, y0 + 1, front + 4, "south", "dark_oak_button")
        for y, z in ((2, 1), (3, 1), (3, 2)):         # jaw frill
            on_roof(c + 3 * side, y0 + y, front - z, skin)
        for x, y, z in ((2, 4, 0), (3, 5, 1), (3, 6, 2), (3, 6, 3), (4, 7, 3), (4, 7, 4), (4, 8, 4)):
            on_roof(c + x * side, y0 + y, front - z, horn)
    for y, z in ((5, 0), (5, 2), (6, 2), (6, 4), (7, 4)):      # crest down the neck
        on_roof(c, y0 + y, front - z, horn)


def build():
    b = House(X1, Z1, 6, "red")
    b.plinth()
    front = (0, 8, 16, 24, 28)
    b.walls(front, (), (4, 10))
    b.roof()

    # ---- three arched windows, 5 wide, and the door in the narrow bay
    for c in BAYS:
        b.window([(x, y, Z1) for x in range(c - 2, c + 3) for y in (2, 3, 4)] + [(x, 5, Z1) for x in (c - 1, c, c + 1)], "south", sill=False)
        for x in range(c - 3, c + 4):
            b.stairs(x, 1, Z1 + 1, "stone_brick_stairs", "north")
            if abs(x - c) == 3:
                b.log(x, 5, Z1 + 1, "z")
            elif abs(x - c) == 2:
                b.stairs(x, 5, Z1, "spruce_stairs", "west" if x < c else "east", "top")
        b.lantern(c, 5, Z1 + 1, True)
        b.log(c, 6, Z1 + 1, "z")
    b.door(DOOR, 1, Z1, "south")
    b.stairs(DOOR, 0, Z1 + 1, "stone_brick_stairs", "north")
    b.lantern(DOOR, 4, Z1 + 1, True)
    b.beam_end(DOOR, 5, Z1 + 1, "south")

    b.ends(front, (0, 28), (0, 4, 10, 14), lanterns=(8, 16))
    b.ties((8, 16, 24), lantern_z=(3, 7, 11))
    for c, (skin, horn) in zip(BAYS, DRAGONS):
        dragon(b, c, skin, horn)
    b.clear()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_trophy_hall.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
