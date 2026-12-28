#!/usr/bin/env python3
"""Generate schematics/eg_arena.nbt, the sealed arena where the hunt warrants are opened.

    python3 scripts/build_arena.py [output.nbt]

Style: docs/design/BUILD_STYLE.md; picture by rena, B, chosen by the Project
Maintainer on 2026-12-28 (.claude/art-briefs/arena). An octagon round (0, 0),
measured in rings: ring(x, z) is how many steps a block is from the middle.

    0-20   the floor, 41 across, level and empty: a gate (Gateways to Eternity)
           stands in the middle, spawns within 8 and pulls back beyond 24
    21     the inner wall
    22-23  a corridor all round, with the walk for spectators on top
    24     the outer wall
    25     pillars and flags

The walls are hollow because the schematicannon takes five boxes of material at
most, about 8600 blocks (scripts/build_exchange.py). The gate is Macaw's iron
portcullis. The golden blocks of the picture are copper here: gold in the boxes
would be money.
"""
import argparse
import os

from schematic_lib import Build

HERE = os.path.dirname(os.path.abspath(__file__))
FLOOR, INNER, OUTER, PILLAR = 20, 21, 24, 25
WALK = 7                             # the top of the walls, and the floor of the walk
TOWER, HALF, TOP = 19, 3, 14         # middle of a tower, half its width, top of its walls
GATE = 1                             # half the width of the way in
SPAWN = 8                            # a gate's spawn_range (kubejs/data/egsf/gateways)
WALLS = "deepslate_bricks"


def ring(x, z):
    return round(max(abs(x), abs(z), (abs(x) + abs(z)) * .70711))


def cells(size):
    return [(x, z) for x in range(-size, size + 1) for z in range(-size, size + 1)]


def wall_block(x, y, z):
    n = (x * 7 + y * 5 + z * 13 + x * z) % 19
    if y <= 2:
        return "polished_deepslate"
    return "deepslate_tiles" if n in (0, 5, 11) else WALLS


def on_side(x, z):
    """Which of the eight sides, and how far along it from its middle."""
    if abs(z) >= abs(x) * 2.4142:
        return ("south" if z > 0 else "north"), x
    if abs(x) >= abs(z) * 2.4142:
        return ("east" if x > 0 else "west"), z
    return "corner", (abs(x) - abs(z)) // 2


# ---- the floor
def floor(b):
    for x, z in cells(OUTER):
        r = ring(x, z)
        if r > OUTER:
            continue
        name = "stone_bricks"
        if r in (SPAWN, SPAWN + 1, FLOOR):                       # out to here things come out of the gate
            name = "deepslate_tiles"
        elif r == 15:
            name = "polished_deepslate"
        elif x == 0 or z == 0 or abs(x) == abs(z):
            name = "polished_andesite"
        b.put(x, 0, z, name)
        if r <= FLOOR and light(x, z, r):
            b.put(x, 0, z, "glowstone")
    for x, z in cells(2):                                          # where the gate stands
        b.put(x, 0, z, "waxed_cut_copper" if ring(x, z) == 2 else "polished_deepslate")


def light(x, z, r):
    """Lamps let into the floor on the eight lines and between them."""
    straight = x == 0 or z == 0
    return (straight and max(abs(x), abs(z)) in (5, 12, 18)) or (abs(x) == abs(z) and abs(x) in (4, 9, 13)) or (sorted((abs(x), abs(z))) in ([6, 14], [7, 18]))


# ---- the two walls, the corridor and the walk
def walls(b):
    for x, z in cells(OUTER):
        r = ring(x, z)
        if r in (INNER, OUTER):
            for y in range(1, WALK + 1):
                b.put(x, y, z, "waxed_cut_copper" if y == WALK - 1 else wall_block(x, y, z))
        elif INNER < r < OUTER:
            b.put(x, WALK, z, "deepslate_tiles" if (x + z) % 5 else "polished_deepslate")
    for x, z in cells(OUTER):
        r = ring(x, z)
        side, along = on_side(x, z)
        if r == INNER:
            b.put(x, WALK + 1, z, "deepslate_tile_wall", waterlogged="false", up="true")
            if side != "corner" and abs(along) in (3, 4) or side == "corner" and abs(along) in (2, 3):
                b.put(x, 4, z, "glowstone")                        # lights the floor and the corridor behind
        elif r == OUTER:
            b.put(x, WALK + 1, z, WALLS)
            if (x - z if side == "corner" else along) % 4 < 2:
                b.slab(x, WALK + 2, z, "deepslate_tile_slab")
        elif r == FLOOR and any(ring(x + dx, z + dz) == INNER for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            b.slab(x, WALK, z, "deepslate_tile_slab", "top")       # a lip: nothing climbs out over it


def pillars(b):
    """Dark oak on the outside, at both ends of every straight side and twice between, with flags."""
    for facing, (dx, dz) in (("north", (0, -1)), ("west", (-1, 0)), ("east", (1, 0)), ("south", (0, 1))):
        for along in (-10, -4, 4, 10):
            if facing == "south" and abs(along) < 10:
                continue
            x, z = (along, dz * PILLAR) if dz else (dx * PILLAR, along)
            for y in range(0, WALK + 2):
                b.log(x, y, z, name="dark_oak_log")
            b.put(x, WALK + 2, z, "waxed_cut_copper")
            b.lantern(x, WALK + 3, z, False)
        if facing != "south":
            for along in (-7, 0, 7):
                x, z = (along, dz * PILLAR) if dz else (dx * PILLAR, along)
                b.guild_flag(x, 6, z, facing)


# ---- the towers
def tower(b, sx, sz):
    cx, cz = sx * TOWER, sz * TOWER
    for x in range(cx - HALF, cx + HALF + 1):
        for z in range(cz - HALF, cz + HALF + 1):
            ex, ez = abs(x - cx), abs(z - cz)
            edge, corner, r = max(ex, ez) == HALF, ex == ez == HALF, ring(x, z)
            if r > OUTER or r < INNER:
                b.put(x, 0, z, "stone_bricks")
            if not edge:
                b.put(x, WALK, z, "deepslate_tiles")
                b.put(x, TOP, z, "dark_oak_planks")
                continue
            for y in range(1, TOP + 1):
                if INNER < r < OUTER and (1 <= y <= 3 or WALK < y <= WALK + 3):
                    b.blocks.pop((x, y, z), None)                  # the corridor and the walk go through
                elif corner:
                    b.log(x, y, z, name="dark_oak_log")
                elif y in (WALK - 1, TOP):
                    b.put(x, y, z, "waxed_cut_copper")
                elif min(ex, ez) == 0 and y in (11, 12):
                    b.put(x, y, z, "iron_bars", waterlogged="false", **bars(ex == HALF))
                else:
                    b.put(x, y, z, wall_block(x, y, z))
    roof(b, cx, cz, HALF + 1, TOP + 1)
    b.lantern(cx, TOP - 1, cz, True)
    for facing, dx, dz in (("west" if sx < 0 else "east", sx, 0), ("north" if sz < 0 else "south", 0, sz)):
        b.guild_flag(cx + dx * (HALF + 1), 10, cz + dz * (HALF + 1), facing)


def bars(along_z):
    on, off = ("north", "south"), ("east", "west")
    if not along_z:
        on, off = off, on
    return {**{s: "true" for s in on}, **{s: "false" for s in off}}


def roof(b, cx, cz, half, y):
    """A steep dark oak roof on four sides, with a copper tip."""
    for step in range(half + 1):
        k = half - step
        for x in range(cx - k, cx + k + 1):
            for z in range(cz - k, cz + k + 1):
                ex, ez = abs(x - cx), abs(z - cz)
                if max(ex, ez) != k:
                    continue
                if k == 0:
                    b.put(x, y + step, z, "waxed_cut_copper")
                    b.put(x, y + step + 1, z, "lightning_rod", facing="up", powered="false", waterlogged="false")
                elif ex == ez:                                     # a corner of the roof: two slopes meet
                    east, south = x > cx, z > cz
                    b.put(x, y + step, z, "dark_oak_stairs", facing="north" if south else "south", half="bottom",
                          shape="outer_left" if east == south else "outer_right", waterlogged="false")
                else:
                    b.stairs(x, y + step, z, "dark_oak_stairs", ("west" if x > cx else "east") if ex == k else ("north" if z > cz else "south"))


# ---- the chains from tower to tower, over the walk and not over the floor
def chains(b):
    """Heavy ones, of wall blocks: chains of the size of the game's cannot be seen from the ground."""
    n = TOWER - HALF - 1                                           # the last block before a tower
    heights = {t: 13 - round(2 * (1 - (t / n) ** 2)) for t in range(-n, n + 1)}
    for side in (-1, 1):
        for axis in ("x", "z"):
            if axis == "x" and side == 1:
                continue                                           # the gatehouse is there
            for t in range(-n, n + 1):
                y, before = heights[t], heights.get(t - 1, heights[t])
                for h in range(min(y, before), max(y, before) + 1):
                    x, z = (t, side * 22) if axis == "x" else (side * 22, t)
                    b.put(x, h, z, "polished_deepslate_wall", waterlogged="false", up="true")
                if t % 6 == 0:
                    x, z = (t, side * 22) if axis == "x" else (side * 22, t)
                    b.lantern(x, y - 1, z, True)


# ---- the way in
def gatehouse(b):
    w, back, front, high = 6, INNER, PILLAR, 9
    for x in range(-w, w + 1):
        for z in range(back, front + 1):
            b.put(x, 0, z, "stone_bricks")
            face, side = z in (back, front), abs(x) == w
            if abs(x) <= GATE:
                for y in range(1, 5):
                    b.put(x, y, z, "air")
                b.put(x, 0, z, "polished_deepslate")
            elif abs(x) == GATE + 1 and z not in (back + 1, back + 2):         # two openings into the corridor
                for y in range(1, 6):
                    b.put(x, y, z, wall_block(x, y, z))
            if face or side and z > OUTER:
                for y in range(1, high + 1):
                    if abs(x) <= GATE and y <= 4:
                        continue
                    if z == back and y > WALK + 1 and not side:
                        continue
                    b.put(x, y, z, "waxed_cut_copper" if y == WALK - 1 else wall_block(x, y, z))
    for x in range(-GATE, GATE + 1):
        for z in range(back + 1, front):
            b.put(x, 5, z, "deepslate_tiles")
            for y in range(6, WALK):
                b.blocks.pop((x, y, z), None)
        # The portcullis, open: only its top row are blocks. It grows down by itself when
        # it is shut and goes when it is opened (GarageDoor#toggleDoor, mcw-doors 1.1.5, javap).
        b.put(x, 4, OUTER, "mcwdoors:iron_portcullis", facing="south", open="true", part="top", powered="false")
    b.lantern(0, 4, back + 1, True)
    # ---- the front: oak posts, copper, flags
    for x in (-w, -3, 3, w):
        for y in range(0, high + 1):
            b.log(x, y, front + 1, name="dark_oak_log")
    for x in range(-w - 1, w + 2):
        b.log(x, high + 1, front + 1, "x", "dark_oak_log")
    for x in range(-2, 3):
        b.log(x, 6, front + 1, "x", "dark_oak_log")
    for x in (-5, -4, 4, 5):
        if abs(x) == 5:
            b.guild_flag(x, 6, front + 1, "south")
        else:
            b.lantern(x, high, front + 1, True)
    b.guild_flag(0, 8, front + 1, "south")
    # ---- the gable over it, open to the walk behind
    for step in range(5):
        for z in range(back + 1, front + 3):
            for s in (-1, 1):
                b.stairs(s * (w + 1 - step), high + 1 + step, z, "dark_oak_stairs", "west" if s > 0 else "east")
        for x in range(-w + step, w - step + 1):
            for z in (back + 1, front):
                if abs(x) % 3:
                    b.put(x, high + 1 + step, z, "dark_oak_planks")
                else:
                    b.log(x, high + 1 + step, z, name="stripped_dark_oak_log")
    for x in (-w, w):                                              # it stands on the walk with two posts
        for y in range(WALK + 1, high + 1):
            b.log(x, y, back + 1, name="dark_oak_log")
    for z in range(back + 1, front + 3):
        for x in (-2, -1, 0, 1, 2):
            b.put(x, high + 6, z, "waxed_cut_copper" if x == 0 else "dark_oak_planks") if abs(x) < 2 else b.stairs(x, high + 6, z, "dark_oak_stairs", "west" if x > 0 else "east")
        b.slab(0, high + 7, z, "waxed_cut_copper_slab")


def forecourt(b):
    """Four deep, for a chest, a repair bench and the team."""
    for x in range(-9, 10):
        for z in range(PILLAR + 1, PILLAR + 5):
            b.put(x, 0, z, "stone_bricks")
            if abs(x) <= GATE:
                b.put(x, 0, z, "polished_deepslate")
    for x in (-9, 9):
        for y in (1, 2):
            b.put(x, y, PILLAR + 4, "deepslate_tile_wall", waterlogged="false", up="true")
        b.put(x, 3, PILLAR + 4, WALLS)
        b.lantern(x, 4, PILLAR + 4, False)
        for z in range(PILLAR + 1, PILLAR + 4):
            b.put(x, 1, z, "deepslate_tile_wall", waterlogged="false", up="false")


# ---- up to the walk, inside the corridor on both sides
def stairways(b):
    """Seven steps north along the inner wall; the outer half of the corridor stays free."""
    for s in (-1, 1):
        x = s * 22
        for step in range(WALK):
            z = 3 - step
            b.stairs(x, step + 1, z, "stone_brick_stairs", "north")
            if step:
                b.stairs(x, step, z, "stone_brick_stairs", "south", "top")
            if step < WALK - 1:                                    # headroom; the last step is level with the walk
                b.put(x, WALK, z, "air")
        for z in range(-2, 4):                                     # a rail round the opening
            b.put(s * 23, WALK + 1, z, "dark_oak_fence", waterlogged="false")
        b.put(x, WALK + 1, 4, "dark_oak_fence", waterlogged="false")
        b.put(s * 23, WALK + 1, 4, "dark_oak_fence", waterlogged="false")


def lamps(b):
    """In the corridor and on the walk, so nothing spawns there."""
    for x, z in cells(OUTER):
        side, along = on_side(x, z)
        if ring(x, z) == 23 and (side != "corner" and abs(along) == 7 or side == "corner" and along == 0 and abs(abs(x) - abs(z)) <= 1):
            if b.name_at(x, WALK, z) not in (None, "minecraft:air") and b.name_at(x, WALK - 1, z) is None:
                b.lantern(x, WALK - 1, z, True)
        if ring(x, z) == OUTER and side != "corner" and abs(along) in (0, 8) and b.name_at(x, WALK + 1, z) == "minecraft:" + WALLS:
            b.put(x, WALK + 2, z, WALLS)
            b.lantern(x, WALK + 3, z, False)


def clear(b):
    """Air above the floor, in the corridor and over the walk, so no hill stays inside."""
    for x, z in cells(OUTER):
        r = ring(x, z)
        if r <= FLOOR:
            b.air_inside(x, 1, z, x, 12, z)
        elif r <= OUTER:
            b.air_inside(x, 1, z, x, WALK + 4, z)
    b.air_inside(-9, 1, PILLAR + 1, 9, 6, PILLAR + 4)


def build():
    b = Build()
    floor(b)
    walls(b)
    pillars(b)
    chains(b)
    for sx in (-1, 1):
        for sz in (-1, 1):
            tower(b, sx, sz)
    stairways(b)
    gatehouse(b)
    forecourt(b)
    lamps(b)
    b.join()
    clear(b)
    check(b)
    return b


def check(b):
    """What the game asks for: the floor level and empty, twelve blocks of nothing above it."""
    for x, z in cells(FLOOR):
        if ring(x, z) <= FLOOR:
            assert b.name_at(x, 0, z), (x, z)
            for y in range(1, 13):
                name = b.name_at(x, y, z)
                assert name == "minecraft:air" or (y == WALK and name.endswith("_slab")), (x, y, z, name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_arena.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
