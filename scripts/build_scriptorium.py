#!/usr/bin/env python3
"""Generate schematics/eg_scriptorium.nbt, the arcane academy's scriptorium.

    python3 scripts/build_scriptorium.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. A flat-roofed stone building with a large
copper telescope on the roof. The space against the middle of the back wall
(5 wide, 3 deep) is left empty, because the facility quest asks the player to
place an inscription table.
"""
import argparse
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))

X1, Z1 = 22, 14                 # outer walls run 0..X1 and 0..Z1
MID = 11                        # middle of the front, the roof and the telescope
PLATE = 7                       # top of the walls
ROOF = 8                        # roof floor; players walk at y = 9
CREAM = "calcite"
COPPER = "waxed_cut_copper"


def stone(x, y, z):
    n = (x * 5 + y * 3 + z * 7 + x * y) % 13
    return "cobblestone" if n == 0 else "andesite" if n == 6 else "stone_bricks"


def build():
    b = Build()

    # ---- plinth and floor (y = 0; players walk at y = 1)
    for x in range(X1 + 1):
        for z in range(Z1 + 1):
            b.put(x, 0, z, base_block(x, z))
    b.fill(1, 0, 1, X1 - 1, 0, Z1 - 1, "spruce_planks")
    b.fill(MID - 1, 0, Z1, MID + 1, 0, Z1, "spruce_planks")
    for x in range(MID - 2, MID + 3):
        b.put(x, 0, Z1 + 1, "stone_bricks")
        b.stairs(x, 0, Z1 + 2, "stone_brick_stairs", "north")

    # ---- side and back walls
    def wall(x, z, post, axis):
        b.put(x, 1, z, "cobblestone" if post else base_block(x, z))
        for y in range(2, PLATE):
            if post:
                b.log(x, y, z)
            else:
                b.put(x, y, z, CREAM)
        b.log(x, PLATE, z, axis)

    side_posts, back_posts = (3, 7, 11), (4, 9, 13, 18)
    for z in range(Z1):
        for x in (0, X1):
            wall(x, z, z in side_posts, "z")
    for x in range(1, X1):
        wall(x, 0, x in back_posts, "x")
    for x, z in ((0, 0), (1, 0), (0, 1), (X1, 0), (X1 - 1, 0), (X1, 1)):
        for y in range(0, PLATE + 1):                 # stone corners at the back
            b.put(x, y, z, stone(x, y, z))

    # ---- front: window, entrance, window
    for x in range(3, X1 - 2):
        d = abs(x - MID)
        b.log(x, PLATE, Z1, "x")
        if d <= 1:                                    # entrance, 3 wide and 4 high
            b.log(x, 5, Z1, "x")
            b.put(x, 6, Z1, CREAM)
        elif d == 2:
            b.put(x, 1, Z1, "cobblestone")
            for y in range(2, PLATE):
                b.log(x, y, Z1)
        else:
            b.put(x, 1, Z1, base_block(x, Z1))
            for y in range(2, PLATE):
                if 4 <= d <= 7 and y <= 5:
                    b.connected(x, y, Z1, "glass_pane", "west", "east")
                else:
                    b.put(x, y, Z1, CREAM)

    # ---- roof floor, with a beam frame around it
    b.fill(0, ROOF, 0, X1, ROOF, Z1, "polished_andesite")
    for x in range(X1 + 1):
        for z in (0, Z1):
            b.put(x, ROOF, z, "stone_bricks")
    for z in range(Z1 + 1):
        for x in (0, X1):
            b.put(x, ROOF, z, "stone_bricks")

    # ---- battlements: two high, two low; fences in the front so the view stays open
    ring = [(x, 0) for x in range(X1 + 1)] + [(x, Z1) for x in range(X1 + 1)]
    ring += [(x, z) for x in (0, X1) for z in range(1, Z1)]
    for x, z in ring:
        along = abs(x - MID) if z in (0, Z1) else abs(z - 7)
        if along % 4 in (0, 3):
            b.put(x, ROOF + 1, z, "stone_bricks")
        else:
            b.slab(x, ROOF + 1, z, "stone_brick_slab")
    for x0 in (5, 14):                                # outer ends join the merlon next to them
        for x in range(x0, x0 + 4):
            sides = [s for s, ok in (("west", x != 14), ("east", x != 8)) if ok]
            b.connected(x, ROOF + 1, Z1, "spruce_fence", *sides)

    # ---- front pillars, one block proud of the wall, each with a lantern and a flag
    for x0 in (0, X1 - 2):
        for x in range(x0, x0 + 3):
            for z in range(Z1 - 1, Z1 + 2):
                for y in range(0, ROOF + 3):
                    b.put(x, y, z, stone(x, y, z))
        b.lantern(x0 + 1, ROOF + 3, Z1, False)
        b.guild_flag(x0 + 1, 6, Z1 + 2, "south")

    # ---- beam across the front between the pillars, with buttons and lanterns
    for x in range(3, X1 - 2):
        b.log(x, PLATE, Z1 + 1, "x")
    for d in (2, 5, 8):
        for x in (MID - d, MID + d):
            if d != 5:
                b.lantern(x, PLATE - 1, Z1 + 1, True)
            b.button(x, PLATE, Z1 + 2, "south")
    for z in side_posts:
        b.beam_end(-1, 6, z, "west")
        b.beam_end(X1 + 1, 6, z, "east")
    for x in back_posts:
        b.beam_end(x, 6, -1, "north")

    # ---- ceiling beams and lanterns; none over the upper flight of the stairs
    for x in back_posts:
        for z in range(1, Z1):
            b.log(x, PLATE, z, "z")
        for z in (4, 10):
            b.lantern(x, PLATE - 1, z, True)

    # ---- stairs: 4 steps east along the back wall, a landing in the corner, 4 steps south
    def step(x, k, z, up, down):
        b.stairs(x, k, z, "spruce_stairs", up)
        if k > 1:
            b.stairs(x, k - 1, z, "spruce_stairs", down, "top")

    for k in range(1, 5):
        for z in (1, 2):
            step(15 + k, k, z, "east", "west")
    b.fill(20, 4, 1, 21, 4, 2, "spruce_planks")
    for k in range(5, 9):
        for x in (20, 21):
            step(x, k, k - 2, "south", "north")
    for x in (20, 21):                                # headroom over the upper flight
        for z in (3, 4, 5):
            b.put(x, ROOF, z, "air")
    for y in (1, 2, 3):                               # post under the open corner of the landing
        b.log(20, y, 2)
    rail = [(19, z) for z in range(2, 7)]             # rail around the opening, open to the south
    for x, z in rail:
        sides = [s for s, ok in (("north", z > 2), ("south", z < 6), ("east", z == 2)) if ok]
        b.connected(x, ROOF + 1, z, "spruce_fence", *sides)
    b.connected(20, ROOF + 1, 2, "spruce_fence", "west", "east")
    b.connected(21, ROOF + 1, 2, "spruce_fence", "west")

    # ---- bookshelves, 30 in all, framed by uprights
    def shelves(x, z0, z1):
        for z in range(z0, z1 + 1):
            b.fill(x, 1, z, x, 3, z, "bookshelf")
            b.slab(x, 4, z, "spruce_slab")

    shelves(1, 4, 6)
    shelves(1, 8, 10)
    shelves(X1 - 1, 8, 11)
    for x, z in ((1, 3), (1, 7), (1, 11), (X1 - 1, 7), (X1 - 1, 12)):
        for y in range(1, 5):
            b.log(x, y, z)

    # ---- carpet
    b.fill(MID - 3, 1, 6, MID + 3, 1, 10, "blue_carpet")

    # ---- telescope: round stone base, wooden mount, copper tube rising half a block per block
    def disc(y, r, cut):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) <= 2 * r - cut:
                    b.put(MID + dx, y, 7 + dz, "stone_bricks")

    disc(ROOF + 1, 3, 2)
    disc(ROOF + 2, 2, 1)
    for y in (11, 12):
        b.log(10, y, 7)
    for y in (11, 12, 13):
        b.log(12, y, 7)
    for z in (6, 8):                                  # fork holding the tube from both sides
        for y in (11, 12, 13, 14):
            b.log(12, y, z)
    for i in range(0, 11):
        x, c = 6 + i, 12 + i // 2
        if i % 2 == 0:
            for y in (c - 1, c, c + 1):
                b.put(x, y, 7, COPPER)
            for z in (6, 8):
                b.put(x, c, z, COPPER)
        else:
            b.slab(x, c - 1, 7, COPPER + "_slab", "top")
            b.put(x, c, 7, COPPER)
            b.put(x, c + 1, 7, COPPER)
            b.slab(x, c + 2, 7, COPPER + "_slab")
            for z in (6, 8):
                b.slab(x, c, z, COPPER + "_slab", "top")
                b.slab(x, c + 1, z, COPPER + "_slab")
    b.log(5, 12, 7, "x")                              # eyepiece
    for y in (16, 17, 18):                            # wider front end
        for z in (6, 7, 8):
            b.put(16, y, z, COPPER)
            b.put(17, y, z, COPPER)
    b.put(17, 17, 7, "black_concrete")                # lens

    # ---- clear the inside
    b.air_inside(MID - 1, 1, Z1, MID + 1, 4, Z1)
    b.air_inside(1, 1, 1, X1 - 1, PLATE, Z1 - 1)
    b.air_inside(20, ROOF + 1, 3, 21, ROOF + 2, 6)
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_scriptorium.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
