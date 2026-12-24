#!/usr/bin/env python3
"""Generate schematics/eg_forge.nbt, the smithy with the guild repair room.

    python3 scripts/build_forge.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. From west to east: the repair room, an open
smithy under a large front gable, and a store room. The middle of the repair
room's back wall is left empty, because the facility quest asks the player to
place a guild repair bench. The smithy floor is empty for the player's anvil,
furnaces and crafting tables.
"""
import argparse
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))

X1, Z1 = 28, 14                 # outer walls run 0..X1 and 0..Z1
MID, MZ = 14, 7                 # middle of the front gable, ridge of the main roof
PLATE = 6                       # top of the walls
RIDGE = 14                      # main roof, running east to west
GABLE = 13                      # ridge of the front gable, running north to south
FRONT = 16                      # plane of the front gable's posts and truss
HALL = 6                        # the smithy's walls stand this far from MID
CREAM = "calcite"
TILE, WOOD = "deepslate_tile", "spruce"


def stone(x, y, z):
    n = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % 9
    return "cobblestone" if n == 0 else "andesite" if n == 4 else "stone_bricks"


def main_height(z):
    return RIDGE - abs(z - MZ)


def gable_height(x, z):
    d = abs(x - MID)
    return GABLE - d if d <= HALL + 1 and z >= MZ else -1


def roof(b):
    """Both roofs: a tile layer over a spruce layer. The higher roof wins; valleys are full blocks."""
    for z in range(-1, FRONT + 2):
        for x in range(-1, X1 + 2):
            main = main_height(z) if z <= Z1 + 1 else -1
            gable = gable_height(x, z)
            if max(main, gable) < 0:
                continue
            if main == gable:
                b.put(x, main, z, TILE + "s")
                if abs(x - MID) < HALL:
                    b.put(x, main - 1, z, WOOD + "_planks")
            elif main > gable:
                if z == MZ:
                    b.put(x, main, z, TILE + "s")
                    b.put(x, main - 1, z, WOOD + "_planks")
                    continue
                inward, outward = ("south", "north") if z < MZ else ("north", "south")
                b.stairs(x, main, z, TILE + "_stairs", inward)
                if abs(z - MZ) <= 6:
                    if x in (0, X1):                  # a stair here would leave a hole in the wall
                        b.put(x, main - 1, z, WOOD + "_planks")
                    else:
                        b.stairs(x, main - 1, z, WOOD + "_stairs", outward, "top")
                elif x in (-1, X1 + 1):
                    b.stairs(x, main - 1, z, WOOD + "_stairs", outward, "top")
            else:
                trim = z == FRONT + 1                 # the front edge is wood, not tile
                if x == MID:
                    b.put(x, gable, z, WOOD + "_planks" if trim else TILE + "s")
                    b.put(x, gable - 1, z, WOOD + "_planks")
                    continue
                inward, outward = ("east", "west") if x < MID else ("west", "east")
                b.stairs(x, gable, z, (WOOD if trim else TILE) + "_stairs", inward)
                if abs(x - MID) <= HALL - 1:
                    b.stairs(x, gable - 1, z, WOOD + "_stairs", outward, "top")


def build():
    b = Build()
    west, east = MID - HALL, MID + HALL

    # ---- plinth and floors (y = 0; players walk at y = 1)
    for x in range(X1 + 1):
        for z in range(Z1 + 1):
            b.put(x, 0, z, base_block(x, z))
    b.fill(1, 0, 1, X1 - 1, 0, Z1 - 1, "spruce_planks")
    for x in range(west, east + 1):
        for z in range(1, FRONT + 1):
            b.put(x, 0, z, stone(x, 0, z))
    for x in range(west + 1, east):
        b.stairs(x, 0, FRONT + 1, "stone_brick_stairs", "north")

    # ---- walls
    def wall(x, z, post, axis):
        b.put(x, 1, z, "cobblestone" if post else base_block(x, z))
        for y in range(2, PLATE):
            if post:
                b.log(x, y, z)
            else:
                b.put(x, y, z, CREAM)
        b.log(x, PLATE, z, axis)

    side_posts, back_posts = (0, 5, 9, 14), (0, 4, 8, 20, 24, 28)
    for x in range(X1 + 1):
        wall(x, 0, x in back_posts, "x")
    for z in range(Z1 + 1):
        for x in (0, X1):
            wall(x, z, z in side_posts, "z")
        for x in (west, east):
            wall(x, z, z in (0, 5, 9, 12, 14), "z")
    for x in (0, X1):                                 # gables of the main roof
        for z in range(1, Z1):
            d = abs(z - MZ)
            for y in range(PLATE + 1, RIDGE - 1 - d):
                if y == 9:
                    b.log(x, y, z, "z")
                elif d == 0 or (y < 9 and d == 3):
                    b.log(x, y, z)
                else:
                    b.put(x, y, z, CREAM)
    for x in (west, east):                            # doorways, 2 wide and 3 high
        b.fill(x, 1, 10, x, 3, 11, "air")
        for z in (10, 11):
            b.log(x, 4, z, "z")
            b.put(x, 0, z, "spruce_planks")

    # ---- front of the side rooms: a serving window with a counter
    for x in range(1, X1):
        d = abs(x - MID)
        if d <= HALL:
            continue
        b.put(x, 1, Z1, base_block(x, Z1))
        for y in range(2, PLATE):
            b.put(x, y, Z1, CREAM)
        b.log(x, 4, Z1, "x")
        b.log(x, PLATE, Z1, "x")
        if 9 <= d <= 12:
            b.put(x, 1, Z1, "spruce_planks")
            b.fill(x, 2, Z1, x, 3, Z1, "air")
            b.stairs(x, 1, Z1 + 1, "spruce_stairs", "north", "top")

    # ---- front gable: posts on stone feet, tie beam and open truss
    for x in (west, east):
        for y in (0, 1):
            b.put(x, y, FRONT, "stone_bricks")
        for y in range(2, PLATE):
            b.log(x, y, FRONT)
        b.log(x, PLATE, FRONT - 1, "z")
    for x in range(west, east + 1):
        b.log(x, PLATE, FRONT, "x")

    roof(b)

    for y in range(PLATE + 1, GABLE - 1):
        b.log(MID, y, FRONT)
    for d in (1, 2):
        for x in (MID - d, MID + d):
            b.log(x, 9, FRONT, "x")
    for d, y in ((4, 7), (3, 8)):
        b.stairs(MID - d, y, FRONT, "spruce_stairs", "east")
        b.stairs(MID + d, y, FRONT, "spruce_stairs", "west")

    # ---- tie beams and lanterns
    for z in (5, 10):
        for x in range(west + 1, east):
            b.log(x, PLATE, z, "x")
        for x in (MID - 3, MID + 3):
            b.lantern(x, PLATE - 1, z, True)
    for x in (4, 24):
        for z in range(1, Z1):
            b.log(x, PLATE, z, "z")
        for z in (4, 10):
            b.lantern(x, PLATE - 1, z, True)

    # ---- forge: three lit campfires behind iron bars, chimney above
    for x in range(MID - 3, MID + 4):
        for z in range(0, 4):
            for y in range(1, 5):
                b.put(x, y, z, stone(x, y, z))
    for x in range(MID - 1, MID + 2):
        b.put(x, 2, 2, "campfire", facing="south", lit="true", signal_fire="false", waterlogged="false")
        b.put(x, 3, 2, "air")
        for y in (2, 3):
            b.connected(x, y, 3, "iron_bars", "west", "east")
    top = RIDGE + 2
    for x in range(MID - 2, MID + 3):
        for z in range(0, 3):
            for y in range(5, top + 1):
                b.put(x, y, z, stone(x, y, z))
    for x in range(MID - 1, MID + 2):                 # flue; the middle fire makes the smoke
        b.put(x, top, 1, "air")
    b.put(MID, top - 1, 1, "campfire", facing="south", lit="true", signal_fire="false", waterlogged="false")
    for x in (MID - 4, MID + 4):
        b.put(x, 1, 2, "cauldron")

    # ---- store room: barrels and stacked logs on the outer wall
    for z in (2, 6, 10):
        for y in range(1, 5):
            b.log(X1 - 1, y, z)
    for z in (3, 4, 5, 7, 8, 9):
        for y in (1, 2, 3):
            if z < 6:
                b.put(X1 - 1, y, z, "barrel", facing="up" if y == 2 else "west", open="false")
            else:
                b.log(X1 - 1, y, z, "x")
        b.slab(X1 - 1, 4, z, "spruce_slab")

    # ---- beam ends, lanterns and flags
    for x in (0, 4, 24, 28):
        b.beam_end(x, 5, Z1 + 1, "south")
        b.lantern(x, 4, Z1 + 1, True)
    for z in side_posts:
        b.beam_end(-1, 5, z, "west")
        b.beam_end(X1 + 1, 5, z, "east")
    for x in back_posts:
        b.beam_end(x, 5, -1, "north")
    for x in (west, MID, east):
        b.button(x, PLATE, FRONT + 1, "south")
    b.button(MID, 9, FRONT + 1, "south")
    b.lantern(MID, PLATE - 1, FRONT, True)
    for x in (west, east):
        b.guild_flag(x, 4, FRONT + 1, "south")

    # ---- place for the forge's counter: at the edge of the smithy, clear of the side doors
    b.counter_spot(17, 8)

    # ---- clear the inside, up to the underside of the roof
    for x in range(1, X1):
        for z in range(1, FRONT + 1):
            if z > Z1 - 1 and not west < x < east:
                continue
            height = max(main_height(z) if z <= Z1 + 1 else -1, gable_height(x, z))
            b.air_inside(x, 1, z, x, height - 2, z)
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_forge.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
