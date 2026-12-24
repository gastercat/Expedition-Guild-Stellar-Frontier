#!/usr/bin/env python3
"""Generate schematics/eg_kitchen.nbt, the catering department's kitchen and dining hall.

    python3 scripts/build_kitchen.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. The dining hall (15x11 inside) is left empty
for the player's furniture. The hearth under the hood (5 wide, 2 deep, 3 high)
is empty too, because the facility quest asks the player to place a cooking pot.
"""
import argparse
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))

X1, Z1 = 26, 12                 # outer walls run 0..X1 and 0..Z1
MID = 6                         # z of the ridge, which runs along x
PLATE = 5                       # top of the walls
RIDGE = 12
OPEN = (4, 12)                  # front opening of the dining hall
COUNTER = 16                    # partition between dining hall and kitchen
HOOD = (19, 23)
DORMERS = (5, 13, 21)
CREAM = "calcite"


def build():
    b = Build()

    # ---- plinth and floors (y = 0; players walk at y = 1)
    for x in range(X1 + 1):
        for z in range(Z1 + 1):
            b.put(x, 0, z, base_block(x, z))
    b.fill(1, 0, 1, COUNTER, 0, Z1 - 1, "spruce_planks")
    b.fill(COUNTER + 1, 0, 1, X1 - 1, 0, Z1 - 1, "polished_andesite")
    b.fill(OPEN[0], 0, Z1, OPEN[1], 0, Z1, "spruce_planks")
    for x in range(OPEN[0] - 1, OPEN[1] + 2):
        b.stairs(x, 0, Z1 + 1, "stone_brick_stairs", "north")

    # ---- walls
    def wall(x, z, post, axis):
        b.put(x, 1, z, "cobblestone" if post else base_block(x, z))
        for y in range(2, PLATE):
            if post:
                b.log(x, y, z)
            else:
                b.put(x, y, z, CREAM)
        b.log(x, PLATE, z, axis)

    front_posts, back_posts = (0, 3, 13, 16, 19, 24, 26), (0, 4, 8, 12, 16, 26)
    for x in range(X1 + 1):
        wall(x, 0, x in back_posts, "x")
        if OPEN[0] <= x <= OPEN[1]:
            b.log(x, PLATE, Z1, "x")
        else:
            wall(x, Z1, x in front_posts, "x")
    for z in range(1, Z1):
        for x in (0, X1):
            wall(x, z, z in (4, 8), "z")

    # ---- gables
    for x in (0, X1):
        for z in range(Z1 + 1):
            d = abs(z - MID)
            for y in range(PLATE + 1, RIDGE - 1 - d):
                if y == 8:
                    b.log(x, y, z, "z")
                elif d == 0 or (d == 3 and y < 8):
                    b.log(x, y, z)
                else:
                    b.put(x, y, z, CREAM)

    # ---- roof: bricks over spruce, with spruce along the eaves and the rakes
    for x in range(-1, X1 + 2):
        rake = x in (-1, X1 + 1)
        for d in range(0, 8):
            y = RIDGE - d
            wood = rake or d == 7
            if d == 0:
                b.put(x, y, MID, "spruce_planks" if wood else "bricks")
                b.put(x, y - 1, MID, "spruce_planks")
                continue
            for z, inward, outward in ((MID - d, "south", "north"), (MID + d, "north", "south")):
                b.stairs(x, y, z, "spruce_stairs" if wood else "brick_stairs", inward)
                if d <= 5 and x in (0, X1):           # a stair here would leave a hole in the gable
                    b.put(x, y - 1, z, "spruce_planks")
                elif d <= 5 or rake:
                    b.stairs(x, y - 1, z, "spruce_stairs", outward, "top")
    for z in range(MID - 2, MID + 3):                 # collar beam between the west rakes
        b.log(-1, 8, z, "z")

    # ---- dormers: 3 wide, face at z = 11, open to the hall behind the window
    for c in DORMERS:
        f = Z1 - 1
        for x in (c - 1, c, c + 1):
            b.put(x, 7, f, "spruce_planks")
        for x in (c - 1, c + 1):
            for y in (8, 9):
                b.put(x, y, f, CREAM)
                b.put(x, y, f - 1, "spruce_planks")
            b.put(x, 9, f - 2, "spruce_planks")       # full blocks close the notches of the main roof
        for y in (8, 9):
            b.connected(c, y, f, "glass_pane", "west", "east")
            b.put(c, y, f - 1, "air")
            b.put(c, y, f - 2, "air")
        b.put(c, 10, f, CREAM)
        b.put(c, 10, f - 1, "air")
        b.put(c, 10, f - 2, "air")
        b.put(c, 10, f - 3, "bricks")
        for z in range(f - 3, f + 2):
            kind = "spruce_stairs" if z == f + 1 else "brick_stairs"
            b.put(c, 11, z, "spruce_planks" if z == f + 1 else "bricks")
            if z >= f - 2:
                b.stairs(c - 1, 10, z, kind, "east")
                b.stairs(c + 1, 10, z, kind, "west")
            if z >= f - 1:
                b.stairs(c - 2, 9, z, kind, "east")
                b.stairs(c + 2, 9, z, kind, "west")

    # ---- partition: cabinets as the serving counter, passage at z = 7..8
    for z in (6, 9):
        for y in range(1, PLATE):
            b.log(COUNTER, y, z)
    for z in (1, 2, 3, 4, 5, 10, 11):
        b.put(COUNTER, 1, z, "farmersdelight:spruce_cabinet", facing="east", open="false")

    # ---- hearth: stone back wall and a hood; everything under the hood stays empty
    h0, h1 = HOOD
    for x in range(h0, h1 + 1):
        for y in (1, 2, 3, 4):
            b.put(x, y, 0, "stone_bricks")
        b.stairs(x, 4, 2, "stone_brick_stairs", "north", "top")
        b.put(x, 4, 1, "stone_bricks")
    for x in range(h0 + 1, h1):
        b.put(x, PLATE, 1, "stone_bricks")
        b.stairs(x, PLATE, 2, "stone_brick_stairs", "north")
    b.stairs(h0, PLATE, 1, "stone_brick_stairs", "east")
    b.stairs(h1, PLATE, 1, "stone_brick_stairs", "west")

    # ---- kitchen storage along the east wall
    for z, top in ((1, 3), (2, 2), (3, 1)):
        for y in range(1, top + 1):
            b.put(X1 - 1, y, z, "barrel", facing="west" if y == top else "up", open="false")
    for z in range(4, 9):
        b.put(X1 - 1, 1, z, "farmersdelight:spruce_cabinet", facing="west", open="false")

    # ---- kitchen window with a sill; the pot is empty because Create cannot place planted pots
    for x, sides in ((21, ("west", "east")), (22, ("west", "east"))):
        for y in (2, 3):
            b.connected(x, y, Z1, "glass_pane", *sides)
        b.slab(x, 1, Z1 + 1, "stone_brick_slab", "top")
    b.put(22, 2, Z1 + 1, "flower_pot")

    # ---- tie beams, each with a lantern in the middle
    for x in (4, 8, 12, COUNTER, 21):
        for z in range(1, Z1):
            if (x, PLATE, z) not in b.blocks:
                b.log(x, PLATE, z, "z")
        if x != COUNTER:
            b.lantern(x, PLATE - 1, MID, True)

    # ---- beam ends on the outside
    for x in front_posts:
        b.beam_end(x, 4, Z1 + 1, "south")
        if x != 24 and x != 19:
            b.lantern(x, 3, Z1 + 1, True)
    for x in back_posts:
        b.beam_end(x, 4, -1, "north")
    for z in (0, 4, 8, Z1):
        b.beam_end(-1, 4, z, "west")

    # ---- chimney against the east wall, with a lit campfire inside the top for the smoke
    cx, top = X1 + 2, 16
    for x in range(cx - 1, cx + 2):
        for z in range(MID - 1, MID + 2):
            for y in range(0, top + 1):
                if x == cx and z == MID and y > 14:
                    continue
                if y >= top - 1:
                    name = "bricks"
                else:
                    name = "cobblestone" if (x * 5 + y * 3 + z * 7 + x * y) % 6 == 0 else "stone_bricks"
                b.put(x, y, z, name)
    b.put(cx, 15, MID, "campfire", facing="north", lit="true", signal_fire="false", waterlogged="false")
    b.put(cx, 16, MID, "air")

    # ---- place for the kitchen's counter: in the hall, seen from the opening
    b.counter_spot(13, 3)

    # ---- clear the inside
    b.air_inside(OPEN[0], 1, Z1, OPEN[1], PLATE - 1, Z1)
    for z in range(1, Z1):
        b.air_inside(1, 1, z, X1 - 1, RIDGE - 2 - abs(z - MID), z)
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_kitchen.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
