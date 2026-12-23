#!/usr/bin/env python3
"""Generate schematics/eg_windmill.nbt, a round stone windmill with a gallery.

    python3 scripts/build_windmill.py [output.nbt]

Style: docs/design/BUILD_STYLE.md, but after the picture the Project Maintainer
chose on 2026-12-23: a weathered round tower, big canvas sails set as an X, a
wooden gallery and a striped awning. The sails are plain blocks and stand
still. Whoever wants them to turn takes them down and puts a windmill bearing
from Create on the axle.
"""
import argparse
import math
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))
C = 0                                # the tower stands around x = z = 0, its door looks south
STAGES = ((1, 5, 6.3), (6, 11, 5.6), (12, 16, 5.0), (17, 21, 4.4))      # first and last course, radius
GALLERY = 6                          # its floor
FLOORS = (6, 12, 17)
TOP = 22                             # first course of the cap
HUB = 23
PLANE = 7                            # z of the sails, one block clear of the cap
REACH, BROAD = 16.5, 5.2             # of a sail: from the hub, across
LADDER = (0, -2)


def radius(y):
    return next((r for low, high, r in STAGES if low <= y <= high), STAGES[0][2] if y < 1 else 0)


def disc(r):
    n = math.ceil(r)
    return {(x, z) for x in range(-n, n + 1) for z in range(-n, n + 1) if x * x + z * z <= r * r + .3}


def stone(x, y, z):
    """Weathered: more moss and cobble towards the ground."""
    n = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % 20
    if n < 5 - y // 5:
        return "mossy_cobblestone" if n % 2 else "mossy_stone_bricks"
    return {7: "cobblestone", 8: "cobblestone", 9: "andesite", 10: "andesite", 11: "cracked_stone_bricks"}.get(n, "stone_bricks")


def sails(b):
    """Four sails turned by 45 degrees, all leaning the same way round, wool in a wooden frame."""
    cells = {}
    for x in range(-18, 19):
        for y in range(-18, 19):
            for quarter in range(4):
                a = math.radians(45 + 90 * quarter)
                along, across = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a) + 1.2
                if not (2.6 <= along <= REACH and -.1 <= across <= BROAD):
                    continue
                frame = along < 3.6 or along > REACH - 1 or across < .85 or across > BROAD - 1
                if cells.get((x, y)) != "spruce_planks":
                    cells[(x, y)] = "spruce_planks" if frame else "white_wool"
    for quarter in range(4):                          # the arms that carry them
        dx, dy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[quarter]
        for n in (1, 2):
            cells[(dx * n, dy * n)] = "spruce_planks"
            cells[(dx * n, dy * (n - 1))] = "spruce_planks"
    for (x, y), name in cells.items():
        b.put(x, HUB + y, PLANE, name)
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.put(x, HUB + y, PLANE + 1, "white_concrete")
    b.put(0, HUB, PLANE + 1, "yellow_concrete")
    for z in range(1, PLANE + 1):
        b.log(0, HUB, z, "z")


def build():
    b = Build()
    foot = disc(7.2)
    for x, z in foot:
        b.put(x, 0, z, base_block(x, z))
    for x, z in disc(STAGES[0][2] - 1):
        b.put(x, 0, z, "spruce_planks")

    # ---- tower: a shell, closed on top wherever the next course is narrower
    for y in range(1, TOP):
        here, above = disc(radius(y)), disc(radius(y + 1)) if y + 1 < TOP else disc(radius(y))
        for x, z in here:
            edge = any((x + i, z + k) not in here for i in (-1, 0, 1) for k in (-1, 0, 1))
            if edge or (x, z) not in above:
                b.put(x, y, z, stone(x, y, z))
            elif y in FLOORS:
                b.put(x, y, z, "spruce_planks")
            else:
                b.put(x, y, z, "air")

    # ---- cap: a cone of bricks with a wooden eave
    for n, r in enumerate((5.4, 4.6, 3.7, 2.8, 1.9, 1.0)):
        ring, inside = disc(r), disc(r - 1.5) if r > 1.6 else set()
        for x, z in ring:
            y = TOP + n
            if (x, z) in inside:
                b.put(x, y, z, "air")
                continue
            outer = any((x + i, z + k) not in ring for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if outer and abs(x) != abs(z):
                facing = ("west" if x > 0 else "east") if abs(x) > abs(z) else ("north" if z > 0 else "south")
                b.stairs(x, y, z, "spruce_stairs" if n == 0 else "brick_stairs", facing)
            else:
                b.put(x, y, z, "spruce_planks" if n == 0 else "bricks")
    b.put(0, TOP + 6, 0, "bricks")

    # ---- ladder on a post, from the ground to the top floor
    lx, lz = LADDER
    for y in range(1, FLOORS[-1] + 1):
        b.log(lx, y, lz - 1)
        b.put(lx, y, lz, "ladder", facing="south", waterlogged="false")
    for y in (5, 11, 16):
        b.lantern(2, y, 0, True)
    b.put(0, TOP, 0, "spruce_planks")
    b.lantern(0, TOP - 1, 0, True)

    # ---- doors: on the ground, and out to the gallery
    def doorway(y, z):
        for half, h in (("lower", y), ("upper", y + 1)):
            b.put(0, h, z, "spruce_door", facing="north", half=half, hinge="left", open="false", powered="false")
        for h in (y, y + 1, y + 2):
            for x in (-1, 1):
                b.log(x, h, z)
        b.log(0, y + 2, z, "x")
        for k in range(z - 2, z):
            for x in (-1, 0, 1):
                for h in (y, y + 1):
                    if b.name_at(x, h, k) not in (None, "minecraft:spruce_door"):
                        b.put(x, h, k, "air")

    doorway(1, 6)
    doorway(GALLERY + 1, 5)
    for x in (-1, 0, 1):
        b.stairs(x, 0, 8, "stone_brick_stairs", "north")
        b.put(x, 0, 7, "stone_bricks")

    # ---- striped awning over the door, on two brackets
    for x in range(-3, 4):
        b.put(x, 4, 7, "mcwroofs:orange_striped_awning", facing="north", shape="straight")

    # ---- gallery: two blocks wide, brackets below, a rail around it
    wall, floor = disc(radius(GALLERY)), disc(8.2)
    for x, z in floor - wall:
        b.slab(x, GALLERY, z, "spruce_slab", "top")
        if any((x + i, z + k) not in floor for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            b.put(x, GALLERY, z, "spruce_planks")
            b.connected(x, GALLERY + 1, z, "spruce_fence")
    for x, z in ((7, 0), (-7, 0), (0, -7), (5, 5), (-5, 5), (5, -5), (-5, -5)):
        b.put(x, GALLERY, z, "spruce_planks")
        b.log(x, GALLERY - 1, z)
        b.lantern(x, GALLERY - 2, z, True)
    # a small gable over the gallery door
    for x, y in ((-2, 9), (-1, 10), (1, 10), (2, 9)):
        b.stairs(x, y, 6, "brick_stairs", "east" if x < 0 else "west")
    b.put(0, 10, 6, "spruce_planks")
    b.slab(0, 11, 6, "brick_slab")

    # ---- windows, each in a wooden frame
    for y in (3, 9, 14, 19):
        r = max(x for x, z in disc(radius(y)) if z == 0)
        for x, z, side in ((r, 0, "east"), (-r, 0, "west"), (0, -r, "north"), (0, r, "south")):
            if side == "south" and y < 12:            # the doors are there
                continue
            for h in (y, y + 1):
                b.connected(x, h, z, "glass_pane")
                inner = (x - (x > 0) + (x < 0), z - (z > 0) + (z < 0))
                if b.name_at(inner[0], h, inner[1]) != "minecraft:stripped_spruce_log":
                    b.put(inner[0], h, inner[1], "air")
            dx, dz = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[side]
            back = {"east": "west", "west": "east", "south": "north", "north": "south"}[side]
            b.stairs(x + dx, y - 1, z + dz, "spruce_stairs", back, "top")
            b.stairs(x + dx, y + 2, z + dz, "spruce_stairs", back)

    # ---- leaves climbing the wall
    for x, z, low, high in ((-3, 6, 1, 3), (-4, 5, 7, 12), (-3, 5, 9, 15), (4, 5, 7, 9), (5, -3, 7, 13), (-6, -2, 7, 11), (3, -5, 8, 14),
                            (-2, 6, 12, 14), (-4, 4, 12, 17), (-3, 5, 1, 2), (4, 4, 12, 15), (2, 5, 13, 16), (5, 2, 14, 18), (-5, 2, 13, 19)):
        for y in range(low, high + 1):
            if (x, y, z) not in b.blocks and any((x + i, y, z + k) in b.blocks for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                b.put(x, y, z, "oak_leaves", distance="7", persistent="true", waterlogged="false")

    # ---- yard: stock by the door
    for x, y, z, name in ((4, 1, 7, "barrel"), (5, 1, 6, "barrel"), (-4, 1, 6, "hay_block"), (-5, 1, 5, "hay_block"), (-5, 2, 5, "hay_block")):
        if (x, 0, z) not in b.blocks:
            b.put(x, 0, z, "cobblestone")
        b.put(x, y, z, name, **({"facing": "up", "open": "false"} if name == "barrel" else {"axis": "x"}))

    sails(b)
    b.join()
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_windmill.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
