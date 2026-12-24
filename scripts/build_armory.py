#!/usr/bin/env python3
"""Generate schematics/eg_armory.nbt, the guild armory with its open-air shooting range.

    python3 scripts/build_armory.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. A flat-roofed stone building with a gatehouse
on the left and the range on the right. The plank panel on the back wall and the
three blocks in front of it are left empty, because the facility quest asks the
player to hang a gun pegboard.
"""
import argparse
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))

X1, Z1 = 22, 16                 # outer walls of the building run 0..X1 and 0..Z1
MID = 11                        # middle of the gatehouse
PLATE = 7                       # top of the walls
ROOF = 8                        # roof floor; players walk at y = 9
R0, R1 = 23, 33                 # the range: first column next to the building, outer fence
COUNTER = 11                    # players shoot from z > COUNTER towards the back wall
CREAM = "calcite"


def stone(x, y, z):
    n = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % 15     # no visible rows
    return "cobblestone" if n == 0 else "andesite" if n == 6 else "stone_bricks"


def stone_box(b, x0, y0, z0, x1, y1, z1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                b.put(x, y, z, stone(x, y, z))


def building(b):
    # ---- plinth and floor (y = 0; players walk at y = 1)
    for x in range(X1 + 1):
        for z in range(Z1 + 1):
            b.put(x, 0, z, base_block(x, z))
    b.fill(1, 0, 1, X1 - 1, 0, Z1 - 1, "spruce_planks")

    # ---- side and back walls
    def wall(x, z, post, axis):
        b.put(x, 1, z, "cobblestone" if post else base_block(x, z))
        for y in range(2, PLATE):
            if post:
                b.log(x, y, z)
            else:
                b.put(x, y, z, CREAM)
        b.log(x, PLATE, z, axis)

    side_posts, back_posts = (3, 7, 11), (6, 11, 16)
    for z in range(Z1):
        for x in (0, X1):
            wall(x, z, z in side_posts, "z")
    for x in range(1, X1):
        wall(x, 0, x in back_posts, "x")
    b.fill(7, 1, 0, 15, 4, 0, "spruce_planks")        # panel for the player's guns, 9 x 4
    for x in range(7, 16):
        b.log(x, 5, 0, "x")
    for x, z in ((0, 0), (1, 0), (0, 1), (X1, 0), (X1 - 1, 0), (X1, 1)):
        stone_box(b, x, 0, z, x, PLATE, z)            # stone corners at the back

    # ---- opening to the range, 3 x 3
    b.fill(X1, 0, 12, X1, 0, 14, "spruce_planks")
    b.fill(X1, 1, 12, X1, 3, 14, "air")
    for z in (12, 13, 14):
        b.log(X1, 4, z, "z")

    # ---- barred windows
    for x in range(2, X1 - 1):
        d = abs(x - MID)
        if d <= 3:
            continue
        b.put(x, 1, Z1, base_block(x, Z1))
        for y in range(2, PLATE):
            if 5 <= d <= 8 and y <= 5:
                b.connected(x, y, Z1, "iron_bars", "west", "east")
            else:
                b.put(x, y, Z1, CREAM)
        b.log(x, PLATE, Z1, "x")

    # ---- roof floor
    b.fill(0, ROOF, 0, X1, ROOF, Z1, "polished_andesite")
    ring = [(x, z) for z in (0, Z1) for x in range(X1 + 1)]
    ring += [(x, z) for x in (0, X1) for z in range(1, Z1)]
    for x, z in ring:
        b.put(x, ROOF, z, "stone_bricks")
        along = abs(x - MID) if z in (0, Z1) else abs(z - 8)
        if along % 3 == 0:
            b.put(x, ROOF + 1, z, "stone_bricks")
        else:
            b.slab(x, ROOF + 1, z, "stone_brick_slab")

    # ---- corner pillars, two high above the roof, each with a lantern
    for x0, lx in ((0, 0), (X1 - 1, X1)):
        stone_box(b, x0, 0, Z1 - 1, x0 + 1, ROOF + 2, Z1 + 1)
        b.lantern(lx, ROOF + 3, Z1, False)
        stone_box(b, x0, ROOF + 1, 0, x0 + 1, ROOF + 2, 0)
        b.lantern(lx, ROOF + 3, 0, False)

    # ---- gatehouse, one block proud of the wall, three flags over the entrance
    stone_box(b, MID - 3, 0, Z1, MID + 3, ROOF + 2, Z1 + 1)
    for x in (MID - 3, MID + 3):
        b.put(x, ROOF + 3, Z1, "stone_bricks")
        b.put(x, ROOF + 3, Z1 + 1, "stone_bricks")
    for x in (MID - 1, MID + 1):
        b.slab(x, ROOF + 3, Z1 + 1, "stone_brick_slab")
    b.fill(MID - 1, 0, Z1, MID + 1, 0, Z1 + 1, "spruce_planks")
    b.fill(MID - 1, 1, Z1, MID + 1, 3, Z1 + 1, "air")
    b.lantern(MID, 3, Z1 + 1, True)
    for x in (MID - 1, MID, MID + 1):
        b.guild_flag(x, 7, Z1 + 2, "south")
    for x in range(MID - 2, MID + 3):
        b.put(x, 0, Z1 + 2, "stone_bricks")
        b.stairs(x, 0, Z1 + 3, "stone_brick_stairs", "north")

    # ---- beams across the windows, and beam ends on the other sides
    for x0, x1 in ((2, 7), (15, 20)):
        for x in range(x0, x1 + 1):
            b.log(x, PLATE, Z1 + 1, "x")
        for x in (x0, x1):
            b.lantern(x, PLATE - 1, Z1 + 1, True)
            b.button(x, PLATE, Z1 + 2, "south")
    for z in side_posts:
        b.beam_end(-1, 6, z, "west")
        b.beam_end(X1 + 1, 6, z, "east")
    for x in back_posts:
        b.beam_end(x, 6, -1, "north")

    # ---- ceiling beams and lanterns
    for x in back_posts:
        for z in range(1, Z1):
            b.log(x, PLATE, z, "z")
        for z in (5, 11):
            b.lantern(x, PLATE - 1, z, True)

    b.corner_stairs(X1, ROOF)

    # ---- ammunition shelves on the left: empty barrels, and planks behind a trapdoor as crates
    for z in range(4, 11):
        for y in (1, 2, 3):
            if z == 7:
                continue
            if (z + y) % 3 == 0:
                b.put(1, y, z, "spruce_planks")
                b.put(2, y, z, "spruce_trapdoor", facing="east", half="bottom", open="true",
                      powered="false", waterlogged="false")
            else:
                b.put(1, y, z, "barrel", facing="up" if y == 2 else "east", open="false")
        b.slab(1, 4, z, "spruce_slab")
    for z in (3, 7, 11):
        for y in range(1, 5):
            b.log(1, y, z)

    # ---- place for the armory's counter: left of the door, off the way to the range
    b.counter_spot(6, 12)

    # ---- clear the inside
    b.air_inside(1, 1, 1, X1 - 1, PLATE, Z1 - 1)


def shooting_range(b):
    # ---- ground: planks to stand on, bare earth towards the targets
    for x in range(R0, R1 + 1):
        for z in range(Z1 + 1):
            if x == R1 or z in (0, Z1):
                b.put(x, 0, z, base_block(x, z))
            elif z >= COUNTER:
                b.put(x, 0, z, "spruce_planks")
            else:
                b.put(x, 0, z, "coarse_dirt")

    # ---- back wall that stops the bullets, and the three targets
    stone_box(b, R0, 1, 0, R1, 5, 0)
    for x in range(R0 + 1, R1):
        b.slab(x, 6, 0, "stone_brick_slab")
    stone_box(b, R1, 0, 0, R1, 7, 1)
    b.lantern(R1, 8, 0, False)
    for i, x in enumerate((25, 28, 31)):
        for y in range(1, 2 + i):
            b.log(x, y, 1)
        b.put(x, 2 + i, 1, "target", power="0")

    # ---- counter, with a gap at both ends to walk out to the targets
    for x in range(R0 + 2, R1 - 2):
        b.put(x, 1, COUNTER, "spruce_planks")

    # ---- canopy
    for x in (24, 32):
        for z in (12, 15):
            for y in (1, 2, 3):
                b.log(x, y, z)
    for x in range(R0, R1):
        for z in range(COUNTER, Z1 + 1):
            if z in (12, 15):
                b.log(x, 4, z, "x")
            else:
                b.slab(x, 4, z, "spruce_slab", "top")
    for x in (26, 30):
        b.lantern(x, 3, 15, True)

    # ---- outer fences; the way in from the front is 2 wide
    for z in range(2, Z1):
        b.put(R1, 1, z, base_block(R1, z))
        b.connected(R1, 2, z, "spruce_fence", "north", "south")
    stone_box(b, R1, 0, Z1, R1, 2, Z1)
    gate = (27, 28)
    for x in range(R0, R1):
        if x in gate:
            b.stairs(x, 0, Z1 + 1, "stone_brick_stairs", "north")
            continue
        sides = [s for s, ok in (("west", x - 1 not in gate), ("east", x + 1 not in gate)) if ok]
        b.connected(x, 1, Z1, "spruce_fence", *sides)
    b.air_inside(R0, 1, 1, R1 - 1, 6, Z1)


def build():
    b = Build()
    shooting_range(b)
    building(b)
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_armory.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
