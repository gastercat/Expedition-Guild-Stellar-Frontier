#!/usr/bin/env python3
"""Generate the small parts of the settlement: well, street lamps, stone bridge, dock.

    python3 scripts/build_town_parts.py

Style: docs/design/BUILD_STYLE.md. A schematicannon cannot place water, so the
well is empty and the bridge and the dock have to be set over water. Their
lowest course is meant to sit on the ground (y = 0 is the first course above it
for the lamps, the ground itself for the others).
"""
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))


def well():
    """9x9: a round stone rim with a hole three deep, under an eight-sided roof."""
    b = Build()
    c = 4
    for x in range(9):
        for z in range(9):
            dx, dz = abs(x - c), abs(z - c)
            if dx + dz <= 6:
                b.put(x, 0, z, base_block(x, z))
            inside = dx <= 1 and dz <= 1
            if dx <= 2 and dz <= 2 and dx + dz < 4:
                for y in range(-3, 0):
                    b.put(x, y, z, "air" if inside else "stone_bricks")
                b.put(x, 0, z, "air" if inside else "stone_bricks")
                if not inside:
                    b.put(x, 1, z, "stone_bricks" if (dx, dz) in ((2, 0), (0, 2)) else "cobblestone")
    for x in (c - 1, c, c + 1):
        for z in (c - 1, c, c + 1):
            b.put(x, -4, z, "stone_bricks")
    posts = [(c - 2, c - 2), (c + 2, c - 2), (c - 2, c + 2), (c + 2, c + 2)]
    for x, z in posts:
        b.put(x, 1, z, "stone_bricks")
        for y in (2, 3, 4):
            b.connected(x, y, z, "spruce_fence")
    for i in range(c - 1, c + 2):                     # beams between the posts
        for x, z, axis in ((i, c - 2, "x"), (i, c + 2, "x"), (c - 2, i, "z"), (c + 2, i, "z")):
            b.log(x, 5, z, axis)
    for x, z in posts:
        b.log(x, 5, z)
    # roof: three rings of tiles with the corners cut off
    for ring, y in ((4, 5), (3, 6), (2, 7), (1, 8)):
        for i in range(-ring, ring + 1):
            cut = abs(i) == ring and ring > 1
            for x, z, facing in ((c + i, c - ring, "south"), (c + i, c + ring, "north"), (c - ring, c + i, "east"), (c + ring, c + i, "west")):
                if cut and ring == 4:
                    continue
                if abs(i) == ring:
                    b.put(x, y, z, "deepslate_tiles")
                elif (x, y, z) not in b.blocks:
                    b.stairs(x, y, z, "deepslate_tile_stairs", facing)
        for i in range(-ring + 1, ring):              # closed from below
            for k in range(-ring + 1, ring):
                if ring < 4 and max(abs(i), abs(k)) == ring - 1:
                    b.put(c + i, y, c + k, "spruce_planks")
    b.put(c, 9, c, "deepslate_tiles")
    b.put(c, 8, c, "spruce_planks")
    for y in (7, 6):
        b.put(c, y, c, "chain", axis="y", waterlogged="false")
    b.lantern(c, 5, c, True)
    return b


def lamp(two):
    """A post 5 high with one lantern over the road, or two."""
    b = Build()
    b.put(0, 0, 0, "stone_bricks")
    for y in (1, 2, 3, 4):
        b.log(0, y, 0)
    for side, z in (("south", 1), ("north", -1)):
        if side == "south" or two:
            b.log(0, 4, z, "z")
            b.button(0, 4, 2 * z, side)
            b.lantern(0, 3, z, True)
    return b


def bridge():
    """7 wide and 23 long, one arch; the road is 5 wide. Ends at the height of the banks."""
    b = Build()
    n, half = 23, 11
    height = [0 if d >= 10 else 1 if d >= 8 else 2 if d >= 5 else 3 for d in (abs(z - half) for z in range(n))]
    for z in range(n):
        h, d = height[z], abs(z - half)
        rise = {-1: "south", 1: "north"}
        for x in range(7):
            side = x in (0, 6)
            up = d and height[z + (1 if z < half else -1)] > h
            low = -4 if d >= 9 else h - 1 if d <= 4 else h - 2 if d <= 6 else -1 - (d - 7)
            for y in range(low, h + 1):
                b.put(x, y, z, base_block(x, y * 3 + z))
            if side:
                b.put(x, h + 1, z, "stone_bricks")
                if up:
                    b.put(x, h + 2, z, "stone_brick_slab", type="bottom", waterlogged="false")
            elif up:
                b.stairs(x, h + 1, z, "stone_brick_stairs", rise[-1 if z < half else 1])
            elif x in (1, 5) or (x * 3 + z * 5) % 7 == 0:
                b.put(x, h, z, "andesite")
    for z in (1, half, n - 2):
        for x in (0, 6):
            top = height[z] + 2
            b.put(x, top, z, "stone_brick_wall", up="true", north="none", south="none", east="none", west="none", waterlogged="false")
            b.lantern(x, top + 1, z, False)
    return b


def dock():
    """21 wide: a quay on land and two piers of spruce reaching 12 out over the water, all railed.
    The way in is the 3 wide gap in the middle of the back."""
    b = Build()
    for x in range(21):
        for z in range(5):
            for y in range(-2, 0):
                if z == 4 or x in (0, 20):
                    b.put(x, y, z, base_block(x, y + z))
            b.put(x, 0, z, base_block(x, z) if z == 4 or z == 0 else "spruce_planks")
    rails = {(x, 0) for x in range(21) if abs(x - 10) > 1} | {(x, z) for x in (0, 20) for z in range(5)} | {(x, 4) for x in range(8, 13)}
    rails |= {(0, 4), (1, 4), (19, 4), (20, 4)}
    posts = set()
    for left in (2, 13):
        for x in range(left, left + 6):
            for z in range(5, 17):
                b.log(x, 0, z, "x") if (z - 5) % 4 == 3 else b.put(x, 0, z, "spruce_planks")
        for z in range(5, 17):
            for x in (left, left + 5):
                rails.add((x, z))
                b.log(x, -1, z, "z")                  # beams under the edges
        for z in (4, 8, 12, 16):
            for x in (left, left + 5):
                posts.add((x, z))
                b.put(x, -5, z, "stone_bricks")
                for y in range(-4, 2):
                    b.log(x, y, z)
                b.slab(x, 2, z, "spruce_slab")
    for x, z in sorted(rails - posts):
        near = {"west": (x - 1, z), "east": (x + 1, z), "north": (x, z - 1), "south": (x, z + 1)}
        b.connected(x, 1, z, "spruce_fence", *[s for s, p in near.items() if p in rails or p in posts])

    def light(x, z, side):                            # a post with an arm over the walk
        for y in (1, 2, 3, 4):
            b.log(x, y, z)
        b.log(x + side, 4, z, "x")
        b.lantern(x + side, 3, z, True)

    for x, z, side in ((2, 12, 1), (18, 12, -1), (6, 0, 1), (14, 0, -1)):
        light(x, z, side)
    b.put(0, 1, 0, "stone_bricks")                    # flagpole
    for y in range(2, 8):
        b.log(0, y, 0)
    for x in (1, 2, 3):
        b.log(x, 7, 0, "x")
    for h, row in enumerate(("...", ".*.", "***", ".*.")):
        for i, cell in enumerate(row):
            b.put(1 + i, 3 + h, 0, "yellow_wool" if cell == "*" else "blue_wool")
    for x, y, z, up in ((3, 1, 1, True), (4, 1, 1, True), (3, 2, 1, False), (17, 1, 1, True), (18, 1, 1, True), (17, 2, 1, True), (18, 1, 2, False)):
        b.put(x, y, z, "barrel", facing="up" if up else "south", open="false")
    return b


PARTS = {"well": well, "lamp_single": lambda: lamp(False), "lamp_double": lambda: lamp(True), "bridge": bridge, "dock": dock}

if __name__ == "__main__":
    for name, make in PARTS.items():
        b = make()
        b.join()
        b.save(os.path.normpath(os.path.join(HERE, "..", "schematics", f"eg_{name}.nbt")))
