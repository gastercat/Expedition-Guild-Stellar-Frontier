#!/usr/bin/env python3
"""Generate schematics/eg_workshop.nbt, the engineering department's workshop.

    python3 scripts/build_workshop.py [output.nbt] [--cream block]

Style: docs/design/BUILD_STYLE.md. From west to east: a dry water channel with
room for a Large Water Wheel, the machine hall (empty, 11x13 inside), and a
lower side house. No water and no wheel are included: the player pours one
bucket into the flume and hangs the wheel at WHEEL.
"""
import argparse
import os

from schematic_lib import Build

HERE = os.path.dirname(os.path.abspath(__file__))

HX0, HX1, HZ0, HZ1 = 4, 16, 0, 14      # hall, outer walls
MID = 10                               # ridge and the middle of the opening
PLATE = 7                              # top of the hall walls
RIDGE = 14
SX1, SZ0, SZ1 = 22, 3, 13              # side house; its west wall is the hall's
WHEEL = (2, 3, 12)                     # centre of the wheel, axle along x

ROOF = "deepslate_tile"
WOOD = "spruce"
CREAM_PROPS = {                        # blocks that need more than their name
    "bone_block": {"axis": "y"},
    "mushroom_stem": {s: "true" for s in ("down", "east", "north", "south", "up", "west")},
}


def base_block(x, z):
    """Mostly stone bricks, with a few worn ones so the plinth is not flat."""
    n = (x * 7 + z * 13 + x * z) % 17
    return "cracked_stone_bricks" if n == 0 else "andesite" if n == 5 else "stone_bricks"


def build(cream):
    b = Build()

    # ---- plinth and floors (y = 0; players walk at y = 1)
    for x in range(HX0, SX1 + 1):
        for z in range(HZ0, HZ1 + 2):
            if x <= HX1 or SZ0 <= z <= SZ1 + 1:
                b.put(x, 0, z, base_block(x, z))
    b.fill(HX0 + 1, 0, HZ0 + 1, HX1 - 1, 0, HZ1 - 1, "polished_andesite")
    b.fill(MID - 3, 0, 3, MID + 3, 0, 11, "polished_deepslate")
    b.fill(MID - 3, 0, HZ1, MID + 3, 0, HZ1, "polished_andesite")
    for x in range(MID - 3, MID + 4):
        b.stairs(x, 0, HZ1 + 2, "stone_brick_stairs", "north")

    # ---- hall side walls
    posts = (0, 4, 7, 10, 14)
    for x in (HX0, HX1):
        for z in range(HZ0, HZ1 + 1):
            if z in posts:
                b.put(x, 1, z, "cobblestone")
                for y in range(2, PLATE):
                    b.log(x, y, z)
            else:
                b.put(x, 1, z, base_block(x, z + 1))
                for y in (2, 3, 4, 6):
                    b.put(x, y, z, cream, **CREAM_PROPS.get(cream, {}))
                b.log(x, 5, z, "z")
            b.log(x, PLATE, z, "z")

    # ---- front and back walls with their gables
    for z in (HZ0, HZ1):
        front = z == HZ1
        for x in range(HX0 + 1, HX1):
            d = abs(x - MID)
            if front and d <= 3:
                continue
            post = d == 4 if front else d in (0, 3)
            b.put(x, 1, z, "cobblestone" if post else base_block(x, z))
            for y in range(2, PLATE):
                if post:
                    b.log(x, y, z)
                elif y == 5 and not front:
                    b.log(x, y, z, "x")
                else:
                    b.put(x, y, z, cream, **CREAM_PROPS.get(cream, {}))
        for x in range(HX0, HX1 + 1):
            d = abs(x - MID)
            b.log(x, PLATE, z, "x")
            for y in range(PLATE + 1, RIDGE - 1 - d):
                if y == 10:
                    b.log(x, y, z, "x")
                elif (y < 10 and d in (0, 2)) or (y == 11 and d == 1):
                    b.log(x, y, z)
                else:
                    b.put(x, y, z, cream, **CREAM_PROPS.get(cream, {}))

    # ---- copper on the opening and the gable (12 blocks)
    copper = [(x, PLATE) for x in (5, 6, 14, 15)] + [(x, y) for x in (6, 14) for y in (2, 3)]
    copper += [(9, 8), (10, 8), (11, 8), (10, 9)]
    for x, y in copper:
        b.put(x, y, HZ1, "waxed_cut_copper")   # waxed, so it never turns green

    # ---- hall roof: a tile layer over a spruce layer, both one step per block
    for z in range(HZ0 - 1, HZ1 + 2):
        rake = z in (HZ0 - 1, HZ1 + 1)
        for d in range(0, 8):
            y = RIDGE - d
            if d == 0:
                b.put(MID, y, z, ROOF + "s")
                b.put(MID, y - 1, z, WOOD + "_planks")
                continue
            for x, inward, outward in ((MID - d, "east", "west"), (MID + d, "west", "east")):
                b.stairs(x, y, z, ROOF + "_stairs", inward)
                if d <= 5 and z in (HZ0, HZ1):    # a stair here would leave a hole in the gable
                    b.put(x, y - 1, z, WOOD + "_planks")
                elif d <= 5 or rake:
                    b.stairs(x, y - 1, z, WOOD + "_stairs", outward, "top")

    # ---- tie beams above the clear height, with lanterns standing on them
    for z in (3, 7, 11):
        for x in range(HX0 + 1, HX1):
            b.log(x, PLATE + 1, z, "x")
        for x in (MID - 3, MID + 3):
            b.lantern(x, PLATE + 2, z, False)

    # ---- side house: walls, then a lean-to roof dropping half a block per block
    def roof_at(x):
        half_steps = 23 - x                       # x = 23 is the lowest course, at y = 4
        return 4 + half_steps // 2, "bottom" if half_steps % 2 == 0 else "top"

    for x in range(HX1 + 1, SX1 + 1):
        for z in range(SZ0, SZ1 + 1):
            edge = z in (SZ0, SZ1)
            if not edge and x != SX1:
                b.put(x, 0, z, "polished_andesite")
                continue
            post = (x in (18, SX1)) if edge else z == 8
            b.put(x, 1, z, "cobblestone" if post else base_block(x, z))
            ry, _ = roof_at(x)
            for y in range(2, ry):
                if post:
                    b.log(x, y, z)
                elif y == 4 and edge:
                    b.log(x, y, z, "x")
                else:
                    b.put(x, y, z, cream, **CREAM_PROPS.get(cream, {}))
    for x in range(HX1 + 2, SX1 + 2):
        ry, kind = roof_at(x)
        for z in range(SZ0 - 1, SZ1 + 2):
            on_wall = x <= SX1 and (z in (SZ0, SZ1) or x == SX1) and SZ0 <= z <= SZ1
            b.slab(x, ry, z, ROOF + "_slab", "double" if on_wall and kind == "top" else kind)
    for x, sides in ((19, ("west", "east")), (20, ("west", "east"))):
        for y in (2, 3):
            b.connected(x, y, SZ1, "glass_pane", *sides)
    for z in (5, 6, 10, 11):
        for y in (2, 3):
            b.connected(SX1, y, z, "glass_pane", "north", "south")

    # ---- doorway between the hall and the house
    for z in (8, 9):
        for y in (1, 2, 3):
            b.put(HX1, y, z, "air")
        b.log(HX1, 4, z, "z")

    # ---- house furniture; the east side stays free for the guild repair bench
    b.put(17, 1, 11, "crafting_table")
    for y, xs in ((1, (17, 18, 19, 20)), (2, (17, 18))):
        for x in xs:
            b.put(x, y, 4, "barrel", facing="south", open="false")
    for x in (19, 20, 21):
        b.slab(x, 3, 4, "spruce_slab", "top")
    b.put(17, 1, 5, "barrel", facing="up", open="false")
    b.lantern(19, 5, 8, True)

    # ---- beams standing proud of the walls
    for x, y in ((HX0, 5), (6, 6), (14, 6), (HX1, 5)):     # front, each carrying a lantern
        b.beam_end(x, y, HZ1 + 1, "south")
        b.lantern(x, y - 1, HZ1 + 1, True)
    for x in (HX0, MID - 3, MID, MID + 3, HX1):
        b.beam_end(x, 5, HZ0 - 1, "north")
    b.beam_end(18, 4, SZ1 + 1, "south")
    for z in (SZ0, 8, SZ1):
        b.beam_end(SX1 + 1, 3, z, "east")
    for x in range(MID - 3, MID + 4):                      # lintel over the opening
        b.log(x, PLATE, HZ1 + 1, "x")
    b.button(MID - 4, PLATE, HZ1 + 1, "west")
    b.button(MID + 4, PLATE, HZ1 + 1, "east")
    for z in (HZ0 - 1, HZ1 + 1):                           # collar beams between the rakes
        for x in range(MID - 2, MID + 3):
            b.log(x, 10, z, "x")
    b.lantern(21, 4, SZ1 + 1, True)

    # ---- opening for the axle
    wx, wy, wz = WHEEL
    b.fill(HX0, wy - 1, wz - 1, HX0, wy + 1, wz + 1, "air")

    # ---- channel: curbs around a dry bed two wide, water level y = 1
    b.fill(0, 0, 2, 3, 0, 15, "stone_bricks")
    for z in range(2, 16):
        b.put(0, 1, z, base_block(0, z))
        b.put(3, 1, z, base_block(3, z))
    for z in (2, 15):
        for x in (1, 2):
            b.put(x, 1, z, base_block(x, z))
    # pier for the outer end of the axle
    b.fill(0, 1, wz - 1, 0, 2, wz + 1, "cobblestone")
    b.put(0, wy, wz, "stone_bricks")
    b.stairs(0, wy, wz - 1, "stone_brick_stairs", "south")
    b.stairs(0, wy, wz + 1, "stone_brick_stairs", "north")

    # ---- flume: one bucket at its closed north end runs south and falls at z = wz - 2
    end = wz - 3
    b.fill(1, 5, 4, 3, 5, end, "stone_bricks")
    for z in range(4, end + 1):
        b.put(1, 6, z, "stone_bricks")
        b.put(3, 6, z, "stone_bricks")
    b.put(2, 6, 4, "stone_bricks")
    for z in range(4, end + 1):
        sides = [s for s, ok in (("north", z > 4), ("south", z < end)) if ok]
        b.connected(1, 7, z, "spruce_fence", *sides)
    for z in (4, 8):
        b.fill(1, 1, z, 1, 4, z, "stripped_spruce_log", axis="y")
        b.fill(3, 2, z, 3, 4, z, "stripped_spruce_log", axis="y")

    # ---- clear the inside
    b.air_inside(1, 1, 3, 2, 6, 14)
    b.air_inside(2, 6, 5, 2, 7, 10)
    b.air_inside(MID - 3, 1, HZ1, MID + 3, 6, HZ1)
    for d in range(0, 6):
        for x in {MID - d, MID + d}:
            b.air_inside(x, 1, HZ0 + 1, x, RIDGE - 2 - d, HZ1 - 1)
    for x in range(HX1 + 1, SX1):
        b.air_inside(x, 1, SZ0 + 1, x, roof_at(x)[0] - 1, SZ1 - 1)
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_workshop.nbt"))
    ap.add_argument("--cream", default="calcite", help="block between the timber")
    args = ap.parse_args()
    build(args.cream).save(os.path.normpath(args.output))
