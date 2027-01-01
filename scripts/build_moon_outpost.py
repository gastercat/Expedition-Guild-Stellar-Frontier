#!/usr/bin/env python3
"""Generate the guild's outpost on the moon, as the first expedition left it.

    python3 scripts/build_moon_outpost.py [folder]

Writes kubejs/data/egsf/structures/moon_outpost_ruin.nbt, which
kubejs/server_scripts/eg_moon_outpost.js puts on the moon, and
kubejs/data/egsf/outpost/grade_e.json, from which the same script repairs it: every
block of the ruin and of grade E, and the cells that have air to breathe, and grade_p.json
with what changes when the power comes back, grade_c.json with the sphere and the crane whole,
grade_l.json with the sphere lit. With a folder
it also writes moon_outpost_whole.nbt and moon_outpost_e.nbt there, to look at.

Design: docs/design/12_EGSF_Chapter_Content.md §3 "前哨站", pictures
.claude/art-briefs/moon_outpost_*.png (not in the repo); armillary sphere and
rooms after rena's in .claude/art-briefs/moon_outpost_interior.

The outpost is built whole first (whole()) and then broken (ruin()), so what a
later repair has to put back is the difference between the two. Round (0, 0), the
middle of the hall; y 0 is the first layer of air inside, -1 the floor. The front
is south. It fills six by six chunks from (-48, -48), because the guild claims it
by the chunk. In the outer wall of the west, north and east room is a sealed port(), as
wide as a corridor: a later room joins there and starts at the next chunk.

No lit lantern, torch, plant or water in the ruin: without oxygen Ad Astra breaks
them (tag destroyed_in_space, 1.15.20).
"""
import argparse
import json
import os

from math import cos, pi, sin

from schematic_lib import Build

HERE = os.path.dirname(os.path.abspath(__file__))
WALL = 13                   # the hall is an octagon of rings round (0, 0); this one is its wall
HALL_TOP, DOME = 11, 13     # height of its walls, radius of the dome on them
NEAR, FAR, HALF = 21, 39, 9     # a room reaches from NEAR to FAR, HALF to each side
ROOM_TOP = 7                # height of a room's walls, the roof above
SOUTH = 11                  # HALF of the south room, which is the lock
MID = (NEAR + FAR) // 2
SIDES = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}
TURN = {"south": "north", "north": "south", "west": "east", "east": "west"}
STEEL, FRAME = "ad_astra:iron_plateblock", "polished_andesite"
DARK = "ad_astra:steel_plateblock"


def ring(x, z):
    return round(max(abs(x), abs(z), (abs(x) + abs(z)) * .70711))


def chance(x, y, z, salt=0):
    """0 to 99, always the same for the same place."""
    n = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (salt * 2654435)
    n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
    return (n ^ (n >> 16)) % 100


def white(x, y, z):
    n = chance(x, y, z)
    return "calcite" if n < 22 else "quartz_bricks" if n < 40 else "smooth_quartz"


def stone(x, y, z):
    n = chance(x, y, z, 1)
    return "andesite" if n < 18 else "ad_astra:moon_stone_bricks" if n < 34 else FRAME


def paving(x, z):
    n = chance(x, 0, z, 2)
    return "andesite" if n < 14 else "ad_astra:moon_stone_bricks" if n < 30 else FRAME


def spot(side, along, out):
    """A place seen from the hall: out steps towards a side, along to its left and right."""
    dx, dz = SIDES[side]
    return (along if dz else dx * out), (dz * out if dz else along)


# ---- the parts
def hall(b):
    cells = [(x, z) for x in range(-WALL - 1, WALL + 2) for z in range(-WALL - 1, WALL + 2)]
    for x, z in cells:
        r = ring(x, z)
        if r <= WALL + 1:
            b.put(x, -1, z, "smooth_quartz" if r in (5, 10) else paving(x, z))
        if r == WALL + 1:
            b.put(x, 0, z, stone(x, 0, z))
        if r == WALL:
            pillar = sorted((abs(x), abs(z))) in ([6, 13], [7, 12])
            for y in range(0, HALL_TOP + 1):
                b.put(x, y, z, stone(x, y, z) if y in (0, 6, HALL_TOP) else STEEL if pillar else white(x, y, z))
        elif r < WALL:
            for y in range(0, HALL_TOP + 1):
                b.put(x, y, z, "air")
    # windows high in the slanting sides, where the wall is two blocks thick
    for x, z in cells:
        if ring(x, z) == WALL and abs(abs(x) - abs(z)) <= 2:
            for y in (7, 8, 9):
                b.put(x, y, z, "light_blue_stained_glass")
    # the ledge the dome stands on, and the dome: ribs of steel, glass between them
    for x, z in cells:
        if ring(x, z) in (WALL, WALL + 1):
            b.put(x, HALL_TOP + 1, z, STEEL if ring(x, z) == WALL else FRAME)
    for x in range(-DOME, DOME + 1):
        for z in range(-DOME, DOME + 1):
            for y in range(0, DOME + 1):
                d = (x * x + z * z + (y * 1.18) ** 2) ** .5
                # flattened, so it takes more than one block of thickness to be closed on top
                if DOME - 1.3 < d <= DOME - .05:
                    rib = x == 0 or z == 0 or abs(x) == abs(z) or y in (0, 5)
                    b.put(x, HALL_TOP + 2 + y, z, STEEL if rib else "light_blue_stained_glass")
                elif d <= DOME - 1.3:
                    b.put(x, HALL_TOP + 2 + y, z, "air")
            if ring(x, z) < WALL and (x, HALL_TOP + 1, z) not in b.blocks:
                corner = (x * x + z * z) ** .5 > DOME - .05                      # the hall has corners, the dome has none
                b.put(x, HALL_TOP + 1, z, STEEL if corner else "air")


def corridor(b, side):
    for out in range(WALL, NEAR + 1):
        for a in range(-4, 5):
            x, z = spot(side, a, out)
            b.put(x, -1, z, "smooth_quartz" if a == 0 else paving(x, z))
            end, edge = out in (WALL, NEAR), abs(a) == 4
            for y in range(0, 6):
                if end and (edge or y == 5 or abs(a) == 3 and y == 4):
                    b.put(x, y, z, STEEL)
                elif edge:
                    b.put(x, y, z, "light_blue_stained_glass" if y in (1, 2, 3) and out in (16, 17, 18) else stone(x, y, z) if y in (0, 5) else white(x, y, z))
                else:
                    b.put(x, y, z, "air")
            if WALL < out < NEAR:
                b.put(x, 6, z, FRAME if edge else "smooth_quartz")


def room(b, side, half=HALF):
    for out in range(NEAR, FAR + 1):
        for a in range(-half, half + 1):
            x, z = spot(side, a, out)
            b.put(x, -1, z, paving(x, z))
            wall = out in (NEAR, FAR) or abs(a) == half
            door = out == NEAR and abs(a) <= 4
            corner = out in (NEAR, NEAR + 1, FAR - 1, FAR) and abs(a) in (half - 1, half)
            for y in range(0, ROOM_TOP + 1):
                if door and y <= 5:
                    continue                                                     # the corridor's end is already there
                if wall:
                    b.put(x, y, z, stone(x, y, z) if y in (0, ROOM_TOP) else STEEL if corner else white(x, y, z))
                else:
                    b.put(x, y, z, "air")
            b.put(x, ROOM_TOP + 1, z, STEEL if wall else FRAME)                  # the roof
            if wall:                                                             # battlements
                b.put(x, ROOM_TOP + 2, z, white(x, 9, z))
                if (a if out in (NEAR, FAR) else out) % 3 != 1 or corner:
                    b.put(x, ROOM_TOP + 3, z, white(x, 10, z))
    for out in (MID - 5, MID + 5):                                               # pillars that carry the roof
        for a in (-half + 4, half - 4):
            x, z = spot(side, a, out)
            for y in range(0, ROOM_TOP + 1):
                b.put(x, y, z, STEEL if y in (0, ROOM_TOP) else FRAME)
    for y in (2, 3, 4):                                                          # windows
        for a in (-6, -5, 5, 6):
            if side != "south":
                x, z = spot(side, a, FAR)
                b.put(x, y, z, "light_blue_stained_glass")
        for s in (-1, 1):
            for a in (-5, -4, 4, 5):
                x, z = spot(side, s * half, MID + a)
                b.put(x, y, z, "light_blue_stained_glass")
    for out in range(NEAR + 2, FAR - 1):                                         # a band of copper over them
        for s in (-1, 1):
            x, z = spot(side, s * half, out)
            b.put(x, 6, z, "waxed_cut_copper")


def in_port(x, y, z):
    """Whether this belongs to one of the sealed ports."""
    return y <= 6 and (abs(x) >= FAR and abs(z) <= 4 or z <= -FAR and abs(x) <= 4)


def port(b, side):
    """Where a later room joins: a collar as wide as a corridor, shut with steel."""
    for a in range(-4, 5):
        for out in (FAR, FAR + 1, FAR + 2):
            x, z = spot(side, a, out)
            b.put(x, -1, z, DARK if abs(a) == 4 else paving(x, z))
            for y in range(0, 6):
                if abs(a) == 4 or y == 5:
                    b.put(x, y, z, STEEL if out != FAR + 1 else DARK)
                elif out == FAR:
                    stripe = "yellow_concrete" if (a + y) % 2 else "black_concrete"
                    b.put(x, y, z, stripe if y in (0, 4) else "waxed_cut_copper" if a == 0 else DARK)
                else:
                    b.put(x, y, z, "air")
            if out > FAR:
                b.put(x, 6, z, "polished_andesite_slab", type="bottom")


def gatehouse(b):
    """The tower over the way in, with the alarm on top."""
    back, front, top = FAR - 5, FAR + 2, 14
    for x in range(-5, 6):
        for z in range(back, front + 1):
            edge = abs(x) == 5 or z in (back, front)
            corner = abs(x) == 5 and z in (back, front)
            b.put(x, -1, z, paving(x, z))
            for y in range(0, top):
                if y < ROOM_TOP + 1 and z == back:
                    continue                                                     # open to the room behind
                if edge and not (abs(x) <= 2 and y <= 3):
                    b.put(x, y, z, STEEL if corner or abs(x) in (3, 4) and y <= 5 and z == front else stone(x, y, z) if y in (0, 6, top - 1) else white(x, y, z))
                else:
                    b.put(x, y, z, "air")
            b.put(x, top, z, STEEL if edge else FRAME)
            if not edge:
                b.put(x, ROOM_TOP + 1, z, FRAME)
            elif (x + z) % 2 or corner:
                b.put(x, top + 1, z, white(x, top + 1, z))
    for x in range(-2, 3):                                                       # the gate's stripes
        b.put(x, 4, front, "black_concrete" if x % 2 else "yellow_concrete")
    for x in (-6, 6):                                                            # buttresses
        for z in (FAR, FAR + 1):
            for y in range(0, 6 - (z - FAR)):
                b.put(x, y, z, stone(x, y, z))
    # the alarm: a red lamp in a frame
    for x, z in ((-1, FAR - 2), (1, FAR - 2), (-1, FAR), (1, FAR)):
        b.put(x, top + 1, z, "waxed_copper_block")
        b.put(x, top + 2, z, "iron_bars")
        b.put(x, top + 3, z, "waxed_cut_copper_slab", type="bottom")
    b.put(0, top + 1, FAR - 1, "waxed_copper_block")
    b.put(0, top + 2, FAR - 1, "red_stained_glass")
    b.put(0, top + 3, FAR - 1, "waxed_cut_copper")


def plaza(b):
    for x in range(-18, 19):
        for z in range(FAR + 1, 48):
            if (x, -1, z) not in b.blocks and chance(x, 0, z, 5) > abs(x) * 5 - 35:
                b.put(x, -1, z, paving(x, z))
    for s in (-1, 1):                                                            # two flags on plinths
        for x in range(11, 14):
            for z in range(44, 47):
                b.put(s * x, 0, z, stone(s * x, 0, z))
        b.put(s * 12, 1, 45, FRAME)
        for y in (2, 3, 4, 5):
            b.put(s * 12, y, 45, STEEL)
        b.put(s * 12, 6, 45, "waxed_cut_copper_slab", type="bottom")
        b.guild_flag(s * 12, 5, 46, "south")


def oxygen(b):
    """West: a greenhouse on the roof, two tanks outside."""
    y0 = ROOM_TOP + 2
    for x in range(-MID - 6, -MID + 7):
        for z in range(-6, 7):
            end = abs(x + MID) == 6
            b.put(x, y0 - 1, z, "farmland" if abs(z) in (1, 2, 4) and not end else "water" if abs(z) == 3 and not end else FRAME,
                  **({"moisture": "7"} if abs(z) in (1, 2, 4) and not end else {"level": "0"} if abs(z) == 3 and not end else {}))
            for y in range(0, 6):
                wide = 6 if y < 3 else 8 - y                                     # straight walls, then a roof that leans in
                if abs(z) > wide:
                    continue
                shell = end or abs(z) == wide or y == 5
                b.put(x, y0 + y, z, ("iron_block" if (x + MID) % 4 == 2 or y == 2 else "light_blue_stained_glass") if shell else "air")
    for x in range(-MID - 5, -MID + 6):
        for z in (-3, 3):
            b.put(x, y0 - 2, z, FRAME)                                           # a trough: the room is right under the beds
        for z, crop in ((-4, "wheat"), (-2, "carrots"), (-1, "carrots"), (1, "potatoes"), (2, "potatoes"), (4, "wheat")):
            b.put(x, y0, z, crop, age=str(chance(x, 0, z, 11) % 8))
    for z0 in (-7, 7):
        tank(b, -FAR - 3, z0)
        b.put(-FAR - 1, 6, z0, "waxed_copper_block")


def tank(b, x0, z0, lying=False):
    for i in range(0, 8):
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                name = STEEL if i in (0, 7) else "waxed_cut_copper" if i in (2, 5) else "smooth_quartz"
                if lying:
                    b.put(x0 + i - 3, 1 + u, z0 + v, name) if not (u and v) or i in (0, 7) else None
                elif not (u and v) or i in (0, 7):
                    b.put(x0 + u, i, z0 + v, name)


def power(b):
    """East: rows of solar panels that lean to the south on the roof."""
    top = ROOM_TOP + 2
    for x in range(MID - 6, MID + 7):
        post = x % 4 == MID % 4 - 2
        for z in (-7, -3, 1, 5):
            b.put(x, top, z, FRAME)
            b.put(x, top, z + 1, FRAME)
            b.put(x, top + 1, z, "waxed_cut_copper" if post else "air")
            for d, y in ((0, top + 2), (1, top + 1), (2, top)):
                b.put(x, y, z + d, "waxed_cut_copper" if post else "blue_stained_glass" if x % 2 else "blue_concrete")


def mine(b):
    """North: a crane on the roof, a shaft in the floor."""
    x0, z0, arm = -5, -MID - 2, ROOM_TOP + 13
    for y in range(ROOM_TOP + 2, arm):
        for x, z in ((x0, z0), (x0 + 1, z0), (x0, z0 + 1), (x0 + 1, z0 + 1)):
            b.put(x, y, z, "waxed_copper_block" if y < ROOM_TOP + 4 else "yellow_terracotta" if (x + y + z) % 3 else "waxed_cut_copper")
    for x in range(x0 - 4, x0 + 12):
        for z in (z0, z0 + 1):
            b.put(x, arm, z, "yellow_terracotta" if x % 3 else "waxed_cut_copper")
    for y in range(ROOM_TOP + 5, arm):
        b.put(x0 + 11, y, z0, "chain", axis="y")
    for x in range(x0 + 10, x0 + 13):
        for z in range(z0 - 1, z0 + 2):
            b.put(x, ROOM_TOP + 4, z, "raw_iron_block" if chance(x, 0, z) < 40 else "ad_astra:steel_block")
    for k in range(5):                                                           # the way down, in steps
        z = -MID - k
        for x in (-4, -3, -2):
            for y in range(-2 - k, 0):
                b.put(x, y, z, "air")
            b.put(x, -3 - k, z, "ad_astra:moon_cobblestone")
            b.put(x, -2 - k, z, "ad_astra:moon_cobblestone_stairs", facing="south", half="bottom", shape="straight")
        for x in (-5, -1):
            for y in range(-3 - k, -1):
                b.put(x, y, z, "ad_astra:moon_cobblestone")
    for x in (-4, -3, -2):
        b.put(x, -1, -MID - 5, DARK)
        for y in range(-7, -1):
            b.put(x, y, -MID - 5, "ad_astra:moon_cobblestone")


def hoop(radius, place, steps=160):
    """The blocks of a ring: place(across, along) gives each one's position."""
    seen = []
    for k in range(steps):
        t = 2 * pi * k / steps
        at = place(radius * cos(t), radius * sin(t))
        if at not in seen:
            seen.append(at)
    return seen


# After rena's armillary.png: three rings, each leaning by whole blocks, round a planet.
CORE = 9                    # height of the planet
OUTER = hoop(7, lambda a, u: (round(a), CORE + round(u), round(-u * .3)))
MIDDLE = hoop(5.4, lambda a, u: (round(u * .3), CORE + round(u), round(a)))
INNER = hoop(4, lambda a, u: (round(a), CORE + round(a * .35), round(u)))


def armillary(b, lit=True):
    for x in range(-4, 5):
        for z in range(-4, 5):
            r = ring(x, z)
            if r == 4:
                b.put(x, 0, z, "polished_andesite_slab", type="bottom")
            if r <= 3:
                b.put(x, 0, z, "deepslate_bricks")
            if r <= 2:
                b.put(x, 1, z, "deepslate_bricks" if abs(x) == 2 or z < 1 else "create:brass_casing")
            if r <= 1 and z < 1:
                b.put(x, 2, z, "create:brass_casing" if x else "deepslate_bricks")
    b.put(0, 2, 1, "waxed_cut_copper")
    b.put(0, 1, 2, "air")                                                        # the seat of the core, open to the south
    b.put(0, 1, 1, "light_blue_stained_glass" if lit else "red_stained_glass")
    b.put(0, 1, 0, "sea_lantern" if lit else "magma_block")                      # light of 3 only: it is nearly out
    for x in range(-2, 3):
        for y in range(CORE - 2, CORE + 3):
            for z in range(-2, 3):
                if x * x + (y - CORE) ** 2 + z * z <= 5:
                    b.put(x, y, z, ("sea_lantern" if (x + y + z) % 2 else "cyan_stained_glass") if lit else "deepslate_tiles" if (x + y + z) % 2 else "cyan_terracotta")
    for cells, name in ((INNER, "create:brass_block"), (MIDDLE, "waxed_cut_copper"), (OUTER, "create:brass_block")):
        for k, (x, y, z) in enumerate(cells):
            if y > 2:
                b.put(x, y, z, "create:brass_casing" if k % 7 == 0 else name)
    b.put(0, 3, 0, "deepslate_bricks")
    for y in (4, 5, 6):                                                          # what the planet turns on
        b.put(0, y, 0, "create:brass_casing" if y == 4 else "lightning_rod", **({} if y == 4 else {"facing": "up", "powered": "false", "waterlogged": "false"}))


def rooms(b):
    """What stands in the rooms, after rena's interior.png."""
    # the hall: six berths with a box between them, a table for six
    for k, z in enumerate((-8, -6, -4, 4, 6, 8)):
        colour = ("orange", "blue", "orange", "orange", "gray", "blue")[k]
        for x, name in ((-9, "white"), (-8, colour)):                            # no real beds: who sleeps here would come back to life without air
            b.put(x, 0, z, "quartz_slab", type="bottom")
            b.put(x, 1, z, name + "_carpet")
    for z in (-7, -5, 5, 7):
        b.put(-9, 0, z, "barrel", facing="up", open="false")
    for z in (-7, -6, -5):
        b.put(9, 0, z, "spruce_slab", type="top")
        for x, way in ((8, "west"), (10, "east")):
            b.put(x, 0, z, "spruce_stairs", facing=way, half="bottom", shape="straight")
    b.put(9, 1, -7, "flower_pot")
    b.put(9, 1, -5, "flower_pot")
    # south: the lock, benches, lockers, a flag on the floor
    for x in range(-2, 3):
        for z in (NEAR + 1, FAR - 1):
            b.put(x, -1, z, "black_concrete" if x % 2 else "yellow_concrete")
    for z in (26, 27, 28, 31, 32, 33):
        b.put(-10, 0, z, "quartz_stairs", facing="west", half="bottom", shape="straight")
    for z in range(26, 35):
        for y in (0, 1):
            b.put(10, y, z, DARK if z % 2 else "iron_block")
        b.put(10, 2, z, "polished_andesite_slab", type="bottom")
    for x in (5, 6, 7):
        for z in (28, 29, 30):
            b.put(x, 0, z, ("yellow" if (x, z) == (6, 29) else "blue") + "_carpet")
    # west: the machine that made the air, its pipes, two beds of soil
    for x in range(-MID - 4, -MID + 5):
        for y in range(0, 4):
            for z in (-8, -7):
                fire = x + MID in (-2, 2) and z == -7 and y == 1
                b.put(x, y, z, "blast_furnace" if fire else "waxed_cut_copper" if abs(x + MID) in (0, 4) else "iron_block" if y < 3 else DARK, **({"facing": "south", "lit": "false"} if fire else {}))
    for z0 in (-7, 7):
        for y in range(0, 6):
            b.put(-FAR + 1, y, z0, "lightning_rod", facing="up", powered="false", waterlogged="false")
    for z in range(-6, 7):
        b.put(-FAR + 1, 6, z, "lightning_rod", facing="south", powered="false", waterlogged="false")
    for x in range(-MID - 5, -MID + 6):
        b.put(x, 0, 8, "coarse_dirt")
        b.put(x, 0, 7, "waxed_cut_copper_slab", type="bottom")
    # east: the switchboard, and the store
    for x in range(MID - 4, MID + 5):
        for y in (0, 2, 3):
            b.put(x, y, -8, DARK if y != 2 or x % 2 else "waxed_cut_copper")
        b.put(x, 1, -8, "create:andesite_casing")
        b.put(x, 1, -7, "lever", face="wall", facing="south", powered="false")
    for x, y, z in ((24, 0, 7), (25, 0, 7), (24, 1, 7), (24, 0, 8), (25, 0, 8), (27, 0, 8), (28, 0, 8), (28, 1, 8), (34, 0, 8), (35, 0, 8), (35, 1, 8), (37, 0, 6), (37, 0, 7), (37, 1, 7), (30, 0, 2), (31, 0, 2)):
        b.put(x, y, z, "barrel", facing=("north", "up", "west")[(x + z) % 3], open="false")
    b.put(31, 0, 8, "egsf:return_fuel_crate", facing="north")                    # eg_moon_outpost.js
    # north: rails that end, a tub, heaps of what they dug
    for z in range(-FAR + 2, -NEAR):
        if z != -27:
            b.put(3, 0, z, "rail", shape="north_south", waterlogged="false")
    b.put(-7, 0, -25, "cauldron")
    for x, y, z in ((7, 0, -36), (7, 0, -37), (6, 0, -37), (7, 1, -37), (7, 0, -24), (6, 0, -24)):
        b.put(x, y, z, "raw_iron_block" if (x + z) % 3 == 0 else "ad_astra:moon_cobblestone")


def crates(b, x0, z0, salt):
    """A few barrels and boxes against a wall."""
    for k, (x, z, high) in enumerate(((0, 0, 2), (1, 0, 1), (0, 1, 1), (2, 0, 1))):
        if chance(x0 + x, salt, z0 + z) < 85:
            for y in range(high):
                b.put(x0 + x, y, z0 + z, "barrel", facing=("up", "north", "east")[(k + y) % 3], open="false")


def outside(b):
    """What gives the walls depth: a foot of steps, piers, flags, crates."""
    for side in SIDES:
        half = SOUTH if side == "south" else HALF
        for out in range(NEAR, FAR + 1):
            for s in (-1, 1):
                x, z = spot(side, s * (half + 1), out)
                if (out - NEAR) % 6 == 0:
                    for y in range(0, 5):
                        b.put(x, y, z, stone(x, y, z))
                    b.put(x, 5, z, "polished_andesite_slab", type="bottom")
                else:
                    b.put(x, 0, z, "andesite_slab", type="bottom")
        if side != "south":
            for a in [a for a in range(-half, half + 1) if abs(a) > 4]:
                x, z = spot(side, a, FAR + 1)
                b.put(x, 0, z, "andesite_slab", type="bottom") if abs(a) != half else [b.put(x, y, z, stone(x, y, z)) for y in range(0, 5)]
    for sx in (-1, 1):                                                           # flags: on the hall, the wings and the tower
        b.guild_flag(sx * 3, 10, WALL + 1, "south")
        b.guild_flag(sx * 8, 5, FAR + 1, "south")
        b.guild_flag(sx * MID, 5, HALF + 1, "south")
        b.guild_flag(sx * MID, 5, -HALF - 1, "north")
    b.guild_flag(0, 11, FAR + 3, "south")
    for x in (-2, 2):                                                            # an arch round the gate, two piers beside it
        b.put(x, 3, FAR + 2, "polished_andesite_stairs", facing="east" if x > 0 else "west", half="top", shape="straight")
    for s in (-1, 1):
        for y in range(0, 9):
            b.put(s * 5, y, FAR + 3, DARK if y % 4 else FRAME)
        b.put(s * 4, 0, FAR + 3, FRAME)
        b.put(s * 5, 9, FAR + 3, "polished_andesite_stairs", facing="north", half="bottom", shape="straight")
        for y in (8, 9, 10):
            b.put(s * 3, y, FAR + 2, "light_blue_stained_glass")
        crates(b, s * 14 - (s < 0) * 2, 35, 3 + s)
    crates(b, 41, 7, 6)
    crates(b, 25, 12, 7)
    crates(b, -27, 12, 8)
    crates(b, 12, -34, 9)


def climb(b):
    """The way up to the greenhouse: a ladder on the inner pillar, through the roof."""
    for y in range(0, ROOM_TOP + 2):
        b.put(-26, y, 5, "ladder", facing="west", waterlogged="false")


# Where eg_moon_outpost_terminal.js sets up the starlight panels: PADS there is the same.
PADS = [(-36, -12), (-33, -12), (-27, -12), (-24, -12)]


def terminal(b):
    """The terminal before the machine that made the air, its cable through the wall to four
    pads outside in the light, and the basket of the greenhouse."""
    def cable(x, y, z, *ways):
        b.put(x, y, z, "ad_astra:steel_cable", waterlogged="false", **{f"connected_{w}": "normal" if w in ways else "none" for w in ("north", "south", "east", "west", "up", "down")})
    b.put(-MID, 0, -6, "egsf:repair_terminal", facing="south")
    for z in range(-10, -6):
        cable(-MID, 0, z, "north", "south")
    for x in range(PADS[0][0], PADS[-1][0] + 1):
        ways = [w for w, on in (("west", x > PADS[0][0]), ("east", x < PADS[-1][0]), ("north", (x, -12) in PADS), ("south", x == -MID)) if on]
        cable(x, 0, -11, *ways)
    for x0, z0 in PADS:
        for x in range(x0 - 1, x0 + 2):
            for z in range(z0 - 1, z0 + 1):
                b.put(x, -1, z, DARK if (x, z) == (x0, z0) else FRAME)
    b.put(-MID + 5, ROOM_TOP + 2, 0, "egsf:harvest_basket", facing="west")


# In the empty corner of the hall, seen from the gate: where the mana comes back. MB_AT in eg_lost_power.js is the same.
BEACON = (8, 0, 8)


def beacon(b):
    x, y, z = BEACON
    assert all((b.name_at(x, y + i, z) or "minecraft:air") == "minecraft:air" for i in range(3)), "something stands where the beacon goes"
    b.put(x, y, z, "egsf:mana_beacon", lit="true")


def lights(b):
    """Lanterns, which only burn in air. Enough of them that no floor indoors is dark: a monster
    comes where the light of blocks is 0. dark() checks it."""
    def hang(side, a, out, y):
        x, z = spot(side, a, out)
        b.put(x, y, z, "lantern", hanging="true", waterlogged="false")
    for side in SIDES:
        wide = 8 if side == "south" else 6                                       # not over the troughs in the west, at 3
        hang(side, 0, 17, 5)
        for out in (MID - 4, MID + 4):
            hang(side, 0, out, ROOM_TOP)
        for out in (MID - 3, MID + 3):
            for a in (-wide, wide):
                hang(side, a, out, ROOM_TOP)
    hang("south", 0, FAR - 1, ROOM_TOP)
    for x in (-5, 5):
        for z in (-12, 12):
            b.put(x, 0, z, "lantern", hanging="false", waterlogged="false")
            b.put(z, 0, x, "lantern", hanging="false", waterlogged="false")
    top = max(y for x, y, z in b.blocks if x == z == 0)                          # one on a chain from the top of the dome
    inside = next(y for y in range(top, 0, -1) if b.name_at(0, y, 0) == "minecraft:air")
    for y in range(inside, 20, -1):
        b.put(0, y, 0, "chain", axis="y", waterlogged="false")
    b.put(0, 20, 0, "lantern", hanging="true", waterlogged="false")
    for sx in (-1, 1):                                                           # round the sphere, below and above
        for sz in (-1, 1):
            b.put(sx * 6, 0, sz * 5, "lantern", hanging="false", waterlogged="false")
            for x, z in ((5, 12), (12, 5)):
                b.put(sx * x, HALL_TOP, sz * z, "lantern", hanging="true", waterlogged="false")
    for x in (-MID - 5, -MID, -MID + 5):
        b.put(x, ROOM_TOP + 6, 0, "lantern", hanging="true", waterlogged="false")


def whole():
    b = Build()
    hall(b)
    for side in SIDES:
        corridor(b, side)
        room(b, side, SOUTH if side == "south" else HALF)
        if side != "south":
            port(b, side)
    gatehouse(b)
    plaza(b)
    oxygen(b)
    power(b)
    mine(b)
    outside(b)
    rooms(b)
    climb(b)
    terminal(b)
    beacon(b)
    lights(b)
    armillary(b)
    return b


# ---- seven years later
# Where something went through: x, y, z, how wide. None reaches the way from room to room.
HOLES = [(39, 8, 8, 4.6), (31, 9, -3, 3.8), (-34, 12, 3, 4.6), (-21, 7, -9, 3.4), (9, 10, 39, 4), (-11, 6, 30, 3.6), (9, 8, -29, 4.2), (-9, 4, -39, 3.2), (10, 17, 7, 6.2), (12, 8, 7, 3)]


def ruin(b):
    out = Build()
    out.nbt = dict(b.nbt)
    glass = ("stained_glass",)
    for (x, y, z), (name, props) in b.blocks.items():
        if ring(x, z) <= 7 and 0 <= y <= CORE + 7:
            continue                                                             # the sphere has a ruin of its own, below
        if name.endswith((":lantern", "wheat", "carrots", "potatoes", "harvest_basket", "mana_beacon")):          # nothing burns or grows without air
            continue
        if name.endswith(":chain") and ring(x, z) < WALL:
            continue
        if name.endswith(("farmland", ":water")):
            name, props = "minecraft:coarse_dirt" if name.endswith("farmland") else "minecraft:" + FRAME, {}
        n = chance(x, y, z, 7)
        hurt = 0
        if name.endswith(("_crate", "_terminal", "steel_cable", "_carpet")) or y == -1 and z < -10 and x < -NEAR or y == 0 and name.endswith("quartz_slab") and ring(x, z) < WALL or in_port(x, y, z):
            out.blocks[(x, y, z)] = (name, props)                                # what somebody has to find
            continue
        if name.endswith(glass):
            hurt = 82 if y > ROOM_TOP else 45
        elif ring(x, z) <= WALL and y > HALL_TOP + 2 and name != "minecraft:air":
            hurt = 22 + (y - HALL_TOP) + (25 if x > 2 and z > 0 else 0)      # the dome fell in at the south east
        elif y > ROOM_TOP + 1 and abs(x) < FAR and name != "minecraft:air":
            hurt = 20
        for hx, hy, hz, size in HOLES:
            far = ((x - hx) ** 2 + (y - hy) ** 2 + (z - hz) ** 2) ** .5
            if y >= 0 and far < size:
                hurt = max(hurt, 100 - 35 * (far > size - 1.3))
        if name != "minecraft:air" and n < hurt:
            name, props = "minecraft:air", {}
        elif name.endswith(("smooth_quartz", "calcite", "quartz_bricks")) and y >= 0:
            soot = abs(x) < 6 and WALL <= z <= WALL + 1 and 6 < y < 11
            if soot and n < 70:
                name = "minecraft:basalt" if n < 25 else "minecraft:tuff"
            elif n < 9:
                name = "minecraft:tuff"
            elif n < 13 and y < 5:
                name = "ad_astra:cracked_moon_stone_bricks"
        elif name == "minecraft:red_stained_glass":
            name = "minecraft:gray_stained_glass"
        out.blocks[(x, y, z)] = (name, props)
    # one tank has come down
    for (x, y, z) in [p for p in out.blocks if p[0] < -FAR - 1 and p[2] > 4 and p[1] >= 0]:
        del out.blocks[(x, y, z)]
    tank(out, -FAR + 1, 14, lying=True)
    # the crane's arm lies across the roof and over the wall
    for (x, y, z) in [p for p in out.blocks if p[1] > ROOM_TOP + 7 and p[2] < -NEAR]:
        out.put(x, y, z, "air")
    for i in range(20):
        y = ROOM_TOP + 8 - i // 2 if i < 11 else ROOM_TOP + 13 - i
        out.put(-1 + i, max(y, 0), -MID - i // 6, "yellow_terracotta" if i % 3 else "waxed_cut_copper")
    # the sphere: the planet is dark, a piece of the outer ring lies on the floor, the inner one hangs
    armillary(out, lit=False)
    keep = set(MIDDLE)
    for x, y, z in OUTER:
        if x > 3 and 4 < y < CORE + 6 and (x, y, z) not in keep:
            out.put(x, y, z, "air")
    for x, y, z in INNER:
        if x < 0 and (x, y, z) not in keep:
            out.put(x, y, z, "air")
            out.put(x, y - 1, z, "create:brass_block")
    for i in range(10):                                                          # a beam of the crane came through the roof
        out.put(2 - (i > 6), 0, -36 + i, "yellow_terracotta" if i % 3 else "waxed_cut_copper")
    for x, y, z in ((6, 0, 4), (7, 0, 4), (7, 0, 5), (8, 0, 5), (8, 0, 6)):
        out.put(x, y, z, "create:brass_block" if x != 7 else "waxed_cut_copper")
    for (x, y, z) in list(out.blocks):                                           # a flag does not hang on a hole
        name, props = out.blocks[(x, y, z)]
        if name.endswith("_wall_banner"):
            dz = 1 if props["facing"] == "south" else -1
            if out.name_at(x, y, z - dz) in (None, "minecraft:air"):
                out.put(x, y, z - dz, FRAME)
        elif name.endswith("lever") and out.name_at(x, y, z - 1) in (None, "minecraft:air"):
            out.put(x, y, z, "air")
        elif name.endswith((":rail", "_carpet", "flower_pot")) and out.name_at(x, y - 1, z) in (None, "minecraft:air"):
            out.put(x, y, z, "air")
    rubble(out)
    return out


def rubble(b):
    """Moon dust in the corners and against the walls, and what has fallen."""
    for x in range(-48, 48):
        for z in range(-48, 48):
            floor = b.name_at(x, -1, z)
            here = b.name_at(x, 0, z)
            if floor and here in (None, "minecraft:air"):
                beside = sum(b.name_at(x + a, 0, z + c) not in (None, "minecraft:air") for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                n = chance(x, 0, z, 9)
                if abs(x) <= 1 and abs(z) > 4 or abs(z) <= 1 and abs(x) > 4 or x in (30, 31, 32) and 0 < z < 8 or x in (-31, -30, -29) and -6 < z < 0 or z in (-13, -12) and x < -NEAR:
                    continue                                                     # the ways through stay open
                if n < 7 + 14 * beside:
                    b.put(x, 0, z, "ad_astra:moon_cobblestone_slab" if n % 3 else "andesite_slab", type="bottom")
                elif n > 97:
                    b.put(x, 0, z, "ad_astra:moon_cobblestone")


# ---- grade E
def waits(x, y, z):
    """What grade E leaves as it is: the sphere, the crane, the solar panels, and what
    lies in the north and east room."""
    if ring(x, z) <= 7 and 0 <= y <= CORE + 7:
        return True
    if y >= ROOM_TOP + 2 and (z < -NEAR and abs(x) < HALF or x > NEAR and abs(z) < HALF):
        return True
    return 0 <= y <= ROOM_TOP - 1 and (-FAR < z < -NEAR and abs(x) < HALF or NEAR < x < FAR and abs(z) < HALF)


def grade_e(b, r):
    out = Build()
    out.nbt = {**r.nbt, **b.nbt}
    for p in set(b.blocks) | set(r.blocks):
        block = r.blocks.get(p) if waits(*p) else b.blocks.get(p, ("minecraft:air", {}) if p[1] >= 0 else r.blocks.get(p))
        if block:
            out.blocks[p] = block if not block[0].endswith(":red_stained_glass") or waits(*p) else ("minecraft:gray_stained_glass", {})      # the alarm is grade D
    return out


# ---- the power, between grade D and C
LAMPS = [(x, 2, -8) for x in range(MID - 3, MID + 4, 2)]                         # in the switchboard: lit when the power is back


def grade_p(b, e):
    """Grade E with the east whole again: the panels on its roof, the store under them."""
    out = Build()
    out.nbt = e.nbt
    for p in set(b.blocks) | set(e.blocks):
        east = NEAR < p[0] and abs(p[2]) < HALF and p[1] >= 0
        block = b.blocks.get(p, ("minecraft:air", {})) if east and waits(*p) else e.blocks.get(p)
        if block:
            out.blocks[p] = block
    top = ROOM_TOP + 2                                                           # the roof: three wide panels that lean to the south
    for (x, y, z) in [p for p in out.blocks if NEAR < p[0] and abs(p[0] - MID) < 7 and abs(p[2]) < 8 and p[1] >= top]:
        out.blocks[(x, y, z)] = ("minecraft:air", {})
    for x0 in (MID - 6, MID - 1, MID + 4):
        for z in range(-5, 6):
            y = top + 1 + (5 - z) // 2
            for x in range(x0, x0 + 3):
                out.put(x, y, z, "waxed_cut_copper" if abs(z) == 5 else "blue_concrete" if z % 2 else "lapis_block")
                out.put(x, y - 1, z, FRAME)
            for low in range(top, y - 1):
                if z in (-5, 0):
                    out.put(x0 + 1, low, z, DARK)
    for p in LAMPS:
        out.blocks[p] = ("ad_astra:light_blue_industrial_lamp", {"face": "wall", "facing": "south"})
    return out


SEAT = (0, 1, 2)                                                                 # of the core, in the foot of the sphere


def grade_c(b, p):
    """Grade P with the sphere and the crane whole. The planet stays dark: the last core is put in by hand."""
    out = Build()
    out.nbt = p.nbt
    for at in set(b.blocks) | set(p.blocks):
        block = b.blocks.get(at, ("minecraft:air", {})) if waits(*at) and not (at[0] > NEAR and abs(at[2]) < HALF) else p.blocks.get(at)
        if block:
            out.blocks[at] = block
    armillary(out, lit=False)
    out.put(*SEAT, "egsf:orrery_seat", facing="south", lit="false")
    return out


def grade_l(c):
    """Grade C with its light on."""
    out = Build()
    out.nbt, out.blocks = c.nbt, dict(c.blocks)
    armillary(out)
    out.put(*SEAT, "egsf:orrery_seat", facing="south", lit="true")
    return out


def changes(old, new):
    nothing = ("minecraft:air", {})
    was, now = Build(), Build()
    was.nbt = now.nbt = old.nbt
    for at in set(new.blocks) | set(old.blocks):
        if new.blocks.get(at, nothing) != old.blocks.get(at, nothing):
            was.blocks[at], now.blocks[at] = old.blocks.get(at, nothing), new.blocks.get(at, nothing)
    return was, now


THIN = ("air", "_slab", "_stairs", "carpet", "ladder", "lantern", "rail", "lever", "banner", "_rod", "pot", "wheat", "carrots", "potatoes", "chain", "farmland", "cauldron", ":water")


def leaks(b):
    """Places from which water would run."""
    solid = lambda p: (b.name_at(*p) or "minecraft:air") not in ("minecraft:air",) and not (b.name_at(*p) or "").endswith(tuple(t for t in THIN if t not in ("farmland", ":water")))
    return [(x, y, z) for (x, y, z), (name, _) in b.blocks.items() if name == "minecraft:water"
            for p in ((x, y - 1, z), (x - 1, y, z), (x + 1, y, z), (x, y, z - 1), (x, y, z + 1)) if b.name_at(*p) != "minecraft:water" and not solid(p)]


def breathing(b):
    """Every cell that has air: what can be reached from the hall without going through a wall.
    The gate counts as shut, and nothing leaves the walls."""
    open_ = lambda p: (b.name_at(*p) or ("minecraft:air" if p[1] >= 0 else "")).endswith(THIN)      # nothing said is nothing there, as round the sphere; under the floor it is rock
    start = (0, 0, 10)
    seen, todo = {start}, [start]
    while todo:
        x, y, z = todo.pop()
        for a, c, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p = (x + a, y + c, z + d)
            if p not in seen and p[2] < FAR + 2 and open_(p):
                assert max(abs(p[0]), abs(p[2])) <= FAR + 2 and p[1] < 30, f"the air gets out at {p}"
                seen.add(p)
                todo.append(p)
    return seen


def dark(b, air):
    """Floors with air over them where no light of a block reaches (it loses one a step)."""
    level = {p: 15 for p in air if (b.name_at(*p) or "").endswith(":lantern")}
    todo = list(level)
    while todo:
        after = []
        for x, y, z in todo:
            for a, c, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                p = (x + a, y + c, z + d)
                if p in air and level.get(p, 0) < level[(x, y, z)] - 1:
                    level[p] = level[(x, y, z)] - 1
                    after.append(p)
        todo = after
    return [p for p in air if level.get(p, 0) < 1 and (b.name_at(*p) or "minecraft:air") == "minecraft:air" and (p[0], p[1] - 1, p[2]) not in air and p[1] >= 0
            and not (ring(p[0], p[2]) <= 7 and p[1] > 2)]                         # on the broken sphere; it lights itself at grade C


def runs(cells):
    """Numbers for every place of the 96 by 32 by 96, x first, then z, then y, as [number, how often, ...]."""
    out = []
    for y in range(-8, 24):
        for z in range(-48, 48):
            for x in range(-48, 48):
                n = cells.get((x, y, z), -1)
                if out and out[-2] == n:
                    out[-1] += 1
                else:
                    out += [n, 1]
    return out


def write_grade(path, r, e, air=None):
    states = {}

    def number(block):
        name, props = block
        text = name + ("[" + ",".join(f"{k}={v}" for k, v in sorted(props.items())) + "]" if props else "")
        return states.setdefault(text, len(states))
    high = max(y for _, y, _ in e.blocks)
    assert high < 24, high
    data = {"ruin": runs({p: number(v) for p, v in r.blocks.items()}), "e": runs({p: number(v) for p, v in e.blocks.items()}), "air": runs({p: 1 for p in (breathing(e) if air is None else air)})}
    flag = "{Patterns:[" + ",".join("{" + ",".join(f"{k}:{json.dumps(v)}" for k, v in p.items()) + "}" for p in next(iter(e.nbt.values()))["Patterns"]) + "]}"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump({"states": list(states), "flag": flag, **data}, f, separators=(",", ":"))
    return f"{len(states)} states, {os.path.getsize(path)} bytes, {sum(data['air'][i + 1] for i in range(0, len(data['air']), 2) if data['air'][i] == 1)} cells of air"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", nargs="?")
    folder = parser.parse_args().folder
    b = whole()
    if folder:
        print("whole", b.save(os.path.join(folder, "moon_outpost_whole.nbt")))
    r = ruin(b)
    for x, z in ((-48, -48), (47, 47)):                                          # the size is always six by six chunks
        r.blocks.setdefault((x, -8, z), ("ad_astra:moon_stone", {}))
    e = grade_e(b, r)
    assert not leaks(e), f"water runs from {leaks(e)[:4]}"
    assert not dark(e, breathing(e)), f"dark at {sorted(dark(e, breathing(e)))[:8]}, {len(dark(e, breathing(e)))} places"
    p = grade_p(b, e)
    assert not leaks(p), f"water runs from {leaks(p)[:4]}"
    more = breathing(p) - breathing(e)                                           # where rubble lay
    assert not dark(p, breathing(p)), f"dark at {sorted(dark(p, breathing(p)))[:8]}"
    was, now = changes(e, p)
    if folder:
        print("grade p", p.save(os.path.join(folder, "moon_outpost_p.nbt")))
    print("grade p", len(now.blocks), "places,", write_grade(os.path.join(HERE, "../kubejs/data/egsf/outpost/grade_p.json"), was, now, more))
    c = grade_c(b, p)
    lit = grade_l(c)
    assert not leaks(c), f"water runs from {leaks(c)[:4]}"
    assert not dark(c, breathing(c)), f"dark at {sorted(dark(c, breathing(c)))[:8]}"
    for name, old, new in (("c", p, c), ("l", c, lit)):
        was, now = changes(old, new)
        print("grade", name, len(now.blocks), "places,", write_grade(os.path.join(HERE, f"../kubejs/data/egsf/outpost/grade_{name}.json"), was, now, breathing(new) - breathing(old)))
        if folder:
            print("grade", name, new.save(os.path.join(folder, f"moon_outpost_{name}.nbt")))
    if folder:
        print("grade e", e.save(os.path.join(folder, "moon_outpost_e.nbt")))
    print("grade e", write_grade(os.path.join(HERE, "../kubejs/data/egsf/outpost/grade_e.json"), r, e))
    print("ruin", r.save(os.path.join(HERE, "../kubejs/data/egsf/structures/moon_outpost_ruin.nbt")))


if __name__ == "__main__":
    main()
