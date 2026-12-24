#!/usr/bin/env python3
"""Generate schematics/eg_guild_hall.nbt, the guild headquarters.

    python3 scripts/build_guild_hall.py [output.nbt]

Style: docs/design/BUILD_STYLE.md. A two-storey house with a wide front gable
over a full-height hall, a round watchtower on the west and a round bell
tower on the east.
The 5x5 stone square in the hall is empty for the player's waystone, and the
wings are empty for their own furniture. The blue roof is Macaw's Roofs cut
from blue concrete; its blocks have the same states as vanilla stairs. render_schematic needs
--jar mcwroofs=<mcw-roofs jar> to draw it.
"""
import argparse
import os

from schematic_lib import Build, base_block

HERE = os.path.dirname(os.path.abspath(__file__))

# y = 0 is the ground floor, players walk at y = 1; the plinth is y = -1 and 0
MID = 23                        # middle of the front gable; the house is mirrored around it
W, E = 8, 38                    # end walls of the house, shared with the towers
Z1, MZ = 18, 9                  # front wall of the wings, ridge of the main roof
HALL = 8                        # the hall's walls stand this far from MID
HW, HE = MID - HALL, MID + HALL
FRONT = 21                      # front wall of the gable
UP = 5                          # upper floor
PLATE = 10                      # top of the walls
RIDGE = PLATE + 1 + MZ          # main roof, running east to west
GABLE = PLATE + 1 + HALL        # ridge of the front gable, running north to south
T0 = 11                         # back of both towers, which are 9 across
DECK_W, DECK_E = 18, 16         # floor of the lookout and of the bell platform
CREAM, GOLD = "calcite", "bamboo"
BLUE, BLUE_ROOF = "blue_concrete", "mcwroofs:blue_concrete_roof"
PLANKS = "spruce_planks"
SIDES = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}


def stone(x, y, z):
    n = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % 11
    return "cobblestone" if n == 0 else "andesite" if n == 4 else "stone_bricks"


def main_height(x, z):
    return RIDGE - abs(z - MZ) if W - 1 <= x <= E + 1 and -1 <= z <= Z1 + 1 else -1


def gable_height(x, z):
    d = abs(x - MID)
    return GABLE - d if d <= HALL + 1 and MZ <= z <= FRONT + 1 else -1


def roof_height(x, z):
    return max(main_height(x, z), gable_height(x, z))


def roof_stairs(b, x, y, z, name, facing, half="bottom", shape="straight"):
    props = {} if name.startswith("mcwroofs:") else {"waterlogged": "false"}     # Macaw's roofs have none
    b.put(x, y, z, name, facing=facing, half=half, shape=shape, **props)


def roof(b):
    """Both roofs: blue over a spruce layer, with bamboo edges. The higher roof wins."""
    for z in range(-1, FRONT + 2):
        for x in range(W - 1, E + 2):
            main, gable = main_height(x, z), gable_height(x, z)
            if max(main, gable) < 0:
                continue
            if main == gable:
                b.put(x, main, z, BLUE)
                if abs(x - MID) < HALL:
                    b.put(x, main - 1, z, PLANKS)
            elif main > gable:
                edge = x in (W - 1, E + 1) or z in (-1, Z1 + 1)
                if z == MZ:
                    b.put(x, main, z, "bamboo_planks")
                    b.put(x, main - 1, z, PLANKS)
                    continue
                inward, outward = ("south", "north") if z < MZ else ("north", "south")
                roof_stairs(b, x, main, z, "bamboo_stairs" if edge else BLUE_ROOF, inward)
                if z not in (-1, 0, Z1, Z1 + 1) and x not in (W, HW, HE, E):
                    b.stairs(x, main - 1, z, "spruce_stairs", outward, "top")
                elif x in (W, HW, HE, E) and 0 < z < Z1:
                    b.put(x, main - 1, z, PLANKS)
                elif x in (W - 1, E + 1):
                    b.stairs(x, main - 1, z, "spruce_stairs", outward, "top")
            else:
                edge = z == FRONT + 1 or abs(x - MID) == HALL + 1
                if x == MID:
                    b.put(x, gable, z, "bamboo_planks" if edge else BLUE)
                    b.put(x, gable - 1, z, PLANKS)
                    continue
                inward, outward = ("east", "west") if x < MID else ("west", "east")
                roof_stairs(b, x, gable, z, "bamboo_stairs" if edge else BLUE_ROOF, inward)
                if abs(x - MID) < HALL:
                    b.stairs(x, gable - 1, z, "spruce_stairs", outward, "top")
    for x in (W - 1, E + 1):                          # finials on the ridge
        b.put(x, RIDGE + 1, MZ, "bamboo_planks")
        b.slab(x, RIDGE + 2, MZ, "bamboo_slab")
    b.slab(MID, GABLE + 1, FRONT + 1, "bamboo_slab")


def disc(r):
    """Cells of a filled circle, 2r+1 blocks across."""
    return {(x, z) for x in range(-r, r + 1) for z in range(-r, r + 1) if x * x + z * z <= (r + 0.5) ** 2}


def rim(r):
    cells = disc(r)
    return {(x, z) for x, z in cells if any((x + dx, z + dz) not in cells for dx, dz in SIDES.values())}


def paint(b, cells, cx, cz, y, name):
    for x, z in cells:
        b.put(cx + x, y, cz + z, name)


def cone_course(b, cx, cz, r, y, name, full):
    """One round course of roof stairs rising to the middle, reaching in to the next smaller one."""
    edge = rim(r)
    for x, z in disc(r) - disc(r - 1):
        if (x, z) not in edge:
            b.put(cx + x, y, cz + z, full)
        elif abs(x) > abs(z):
            roof_stairs(b, cx + x, y, cz + z, name, "east" if x < 0 else "west")
        else:
            facing = "south" if z < 0 else "north"
            left = (x < 0) == (z < 0)
            shape = "straight" if abs(x) < abs(z) or r in (3, 4) else "outer_left" if left else "outer_right"
            roof_stairs(b, cx + x, y, cz + z, name, facing, shape=shape)
            if abs(x) == abs(z):                      # a corner stair is open at the back
                sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
                paint(b, {(x - sx, z), (x, z - sz)} & disc(r - 1), cx, cz, y, full)


# The big flags, column by column away from the pole: sideways bend, then the rows that are cloth,
# counted down from the top of the flag. The ends split into two tails that drift apart.
FLAG = (
    (0, (1, 2, 3, 4, 5)), (1, (1, 2, 3, 4, 5)), (1, (0, 1, 2, 3, 4, 5)), (1, (0, 1, 2, 3, 4, 5)),
    (1, (0, 1, 2, 3, 4, 5)), (0, (0, 1, 2, 4, 5)), (0, (-1, 0, 1, 4, 5)), (-1, (-1, 0, 1, 5, 6)),
    (-1, (-1, 0, 5, 6)), (-1, (-1, 6)),
)


def flagpole(b, x, y, z, height):
    """A pole with a golden top and a waving swallow-tailed wool flag, blue with a yellow star."""
    for i in range(height):
        b.log(x, y + i, z)
    b.put(x, y + height, z, "bamboo_planks")
    top = y + height - 2
    for i, (bend, rows) in enumerate(FLAG, 1):
        for row in rows:
            star = abs(i - 3) + abs(row - 3) <= 2
            b.put(x + i, top - row, z + bend, "yellow_wool" if star else "blue_wool")


def gable_flag(b):
    """The wool flag over the entrance: 7 wide, two tails, with the guild's four-pointed star."""
    z = FRONT + 1
    for dx in range(-3, 4):
        b.log(MID + dx, 15, z, "x")
        for y in range({2: 7, 3: 6}.get(abs(dx), 8), 15):      # the tails hang beside the arch
            star = abs(dx) + abs(y - 11) <= 2 or (dx == 0 and abs(y - 11) == 3)
            b.put(MID + dx, y, z, "yellow_wool" if star else "blue_wool")


def pane(b, x, y, z, along):
    b.connected(x, y, z, "glass_pane", *(("west", "east") if along == "x" else ("north", "south")))


def tower(b, x0, deck):
    """A round tower, 9 across. The house's end wall runs through its inner side."""
    cx, cz, edge = x0 + 4, T0 + 4, rim(4)
    for x, z in disc(4):
        gx, gz = cx + x, cz + z
        if (x, z) not in edge:
            for y in range(1, deck):
                b.put(gx, y, gz, "air")
            b.put(gx, -1, gz, "stone_bricks")
            b.put(gx, 0, gz, stone(gx, 0, gz))
            b.put(gx, UP, gz, PLANKS)
            b.put(gx, deck, gz, PLANKS)
            continue
        for y in range(-1, deck + 1):
            if y <= 6 or y == deck:
                b.put(gx, y, gz, stone(gx, y, gz))
            elif y in (7, 11, deck - 1):
                b.log(gx, y, gz, "x" if abs(z) > abs(x) else "z" if abs(x) > abs(z) else "y")
            elif abs(x) == abs(z) or min(abs(x), abs(z)) == 1:
                b.log(gx, y, gz)                      # posts, and frames of the slit windows
            else:
                b.put(gx, y, gz, CREAM)
    west = x0 < MID
    for y in (2, 3, 8, 9, 10, 12, 13, 14):            # slit windows, front and outer side
        if y < deck - 1:
            pane(b, cx, y, cz + 4, "x")
            pane(b, cx - 4 if west else cx + 4, y, cz, "z")
    for y in range(1, deck + 1):                      # ladder on the back wall
        b.put(cx, y, cz - 3, "ladder", facing="south", waterlogged="false")
    for y in (1, 2, 3, UP + 1, UP + 2, UP + 3):       # one doorway to the wing on each floor
        b.put(cx + 4 if west else cx - 4, y, cz, "air")
    for x in (cx - 2, cx + 2):
        b.lantern(x, UP - 1, cz + 2, True)
        b.lantern(x, deck - 1, cz + 2, True)


def rail(b, cells, y, solid=()):
    """Fences on every cell, joined to each other and to the solid cells beside them."""
    cells = set(cells)
    for x, z in cells:
        joined = [s for s, (dx, dz) in SIDES.items() if (x + dx, z + dz) in cells | set(solid)]
        b.connected(x, y, z, "spruce_fence", *joined)


def lookout(b):
    cx, cz, y = 4, T0 + 4, DECK_W
    edge = rim(4)
    posts = {(x, z) for x, z in edge if abs(x) == abs(z)}
    rail(b, [(cx + x, cz + z) for x, z in edge - posts], y + 1)
    for x, z in posts:
        for i in (1, 2, 3):
            b.log(cx + x, y + i, cz + z)
    for x, z in edge:
        b.log(cx + x, y + 4, cz + z, "x" if abs(z) > abs(x) else "z" if abs(x) > abs(z) else "y")
    paint(b, disc(4), cx, cz, y + 5, PLANKS)
    cone_course(b, cx, cz, 5, y + 5, "bamboo_stairs", "bamboo_planks")
    level = y + 6
    cone_course(b, cx, cz, 4, level, BLUE_ROOF, BLUE)
    for r in (3, 2, 1):                               # two courses for each step: a steep spire
        paint(b, disc(r) - disc(r - 1), cx, cz, level + 1, BLUE)
        cone_course(b, cx, cz, r, level + 2, BLUE_ROOF, BLUE)
        level += 2
    b.put(cx, level + 1, cz, BLUE)
    b.put(cx, level, cz, BLUE)
    flagpole(b, cx, level + 2, cz, 9)
    for x in (cx - 2, cx + 2):
        for z in (cz - 2, cz + 2):
            b.lantern(x, y + 4, z, True)


def belfry(b):
    cx, cz, y = E + 4, T0 + 4, DECK_E
    copper = "waxed_cut_copper"
    for x, z in rim(4):
        b.put(cx + x, y + 1, cz + z, "stone_bricks")
        if (x + z) % 2 == 0:
            b.slab(cx + x, y + 2, cz + z, "stone_brick_slab")
    for x in (cx - 2, cx + 2):
        for z in (cz - 2, cz + 2):
            for i in (1, 2, 3, 4):
                b.log(x, y + i, z)
    paint(b, disc(2) | {(x, z) for x in (-2, 2) for z in (-2, 2)}, cx, cz, y + 5, PLANKS)
    for i, r in enumerate((3, 2, 1)):
        cone_course(b, cx, cz, r, y + 5 + i, copper + "_stairs", copper)
    b.put(cx, y + 7, cz, copper)
    b.put(cx, y + 8, cz, copper)
    flagpole(b, cx, y + 9, cz, 9)
    b.put(cx, y + 4, cz, "bell", attachment="ceiling", facing="south", powered="false")
    for x in (cx - 1, cx + 1):
        b.lantern(x, y + 4, cz - 1, True)


def dormer(b, cx):
    """A small gable on the front slope. It is decoration: the roof behind it stays closed."""
    z0, top = 16, 17
    for x in (cx - 1, cx, cx + 1):
        for y in range(14, 16):
            if x == cx:
                pane(b, x, y, z0, "x")
            else:
                b.log(x, y, z0)
                for z in range(MZ, z0):
                    if main_height(x, z) < y:
                        b.put(x, y, z, CREAM)
    for z in range(MZ, z0 + 2):
        for d, y in ((0, top), (1, top - 1), (2, top - 2)):
            for x in {cx - d, cx + d}:
                if main_height(x, z) >= y:
                    continue
                edge = z == z0 + 1
                if d:
                    roof_stairs(b, x, y, z, "bamboo_stairs" if edge else BLUE_ROOF, "east" if x < cx else "west")
                else:
                    b.put(x, y, z, "bamboo_planks" if edge else BLUE)
        if main_height(cx, z) < top - 1 and z <= z0:
            b.put(cx, top - 1, z, PLANKS)
    b.lantern(cx, 15, 15, True)


def build():
    b = Build()

    # ---- plinth and ground floor
    house = [(x, z) for x in range(W, E + 1) for z in range(Z1 + 1)]
    house += [(x, z) for x in range(HW, HE + 1) for z in range(Z1 + 1, FRONT + 1)]
    for x, z in house:
        b.put(x, -1, z, stone(x, -1, z))
        b.put(x, 0, z, base_block(x, z))
    for x in range(W + 1, E):
        for z in range(1, FRONT if HW < x < HE else Z1):
            path = abs(x - MID) <= 1 or (abs(x - MID) <= 2 and 8 <= z <= 12)
            b.put(x, 0, z, stone(x, 0, z) if path and x not in (HW, HE) else PLANKS)

    # ---- walls
    def wall(x, z, post, axis, top=PLATE):
        b.put(x, 1, z, "stone_bricks" if post else base_block(x, z))
        for y in range(2, top + 1):
            if y in (UP, PLATE):
                b.log(x, y, z, axis)
            elif post:
                b.log(x, y, z)
            else:
                b.put(x, y, z, CREAM)

    back_posts = (W, 12, HW, 19, 27, HE, 34, E)
    for x in range(W, E + 1):
        wall(x, 0, x in back_posts, "x")
        if not HW < x < HE:
            wall(x, Z1, x in (HW, HE), "x")
    for z in range(Z1 + 1):
        for x in (W, E):
            wall(x, z, z in (0, 5, 10, Z1), "z")
    for z in range(FRONT + 1):
        for x in (HW, HE):
            wall(x, z, z in (0, 4, 9, 14, Z1, FRONT), "z")
    for x in range(HW, HE + 1):
        wall(x, FRONT, x in (HW, 19, 27, HE), "x")
    for x in (W, HW, HE, E):                          # up to the roof above the cross walls
        for z in range(1, Z1):
            for y in range(PLATE + 1, main_height(x, z) - 1):
                if y == 14:
                    b.log(x, y, z, "z")
                elif z == MZ or (y < 14 and z in (5, 13)):
                    b.log(x, y, z)
                else:
                    b.put(x, y, z, CREAM)
    for x in range(HW + 1, HE):                       # the front gable
        for y in range(PLATE + 1, gable_height(x, FRONT)):
            if y == 14:
                b.log(x, y, FRONT, "x")
            elif abs(x - MID) == 4 and y < 14:
                b.log(x, y, FRONT)
            else:
                b.put(x, y, FRONT, CREAM)

    # ---- windows, two high
    for x in (11, 12, 2 * MID - 12, 2 * MID - 11):    # posts between the pairs of the wings
        for y in (2, 3, 4, 6, 7, 8, 9):
            b.log(x, y, Z1)
    for y0 in (2, UP + 2):
        for y in (y0, y0 + 1):
            for x in (9, 10, 13, 14):
                pane(b, x, y, Z1, "x")
                pane(b, 2 * MID - x, y, Z1, "x")
            for x in (10, 17, 29):
                pane(b, x, y, 0, "x")
            if y0 == 2:                               # the library shelves cover this one upstairs
                pane(b, 36, y, 0, "x")
            for z in (2, 3, 7, 8):
                pane(b, W, y, z, "z")
                pane(b, E, y, z, "z")
            for x in (17, 29):
                pane(b, x, y, FRONT, "x")
    pane(b, MID, 16, FRONT, "x")
    b.put(MID, 17, FRONT, PLANKS)

    # ---- upper floor: both wings, and a gallery around three sides of the hall
    for z in range(1, Z1):
        for x in range(W + 1, HW):
            b.put(x, UP, z, PLANKS)
            b.put(2 * MID - x, UP, z, PLANKS)
    for x in range(HW + 1, HE):
        for z in range(1, 11):
            if z <= 3 or abs(x - MID) >= 5:
                b.put(x, UP, z, PLANKS)
    inner = [(x, z) for x in (MID - 5, MID + 5) for z in range(3, 11)]
    inner += [(x, 3) for x in range(MID - 4, MID + 5)]
    rail(b, inner, UP + 1)
    for x in (MID - 5, MID + 5):
        for z in (3, 10):
            for y in range(1, UP):
                b.log(x, y, z)
            b.log(x, UP, z, "z")
    for x in (HW + 1, HW + 2, HE - 2, HE - 1):        # two flights against the side walls
        for i in range(5):
            b.stairs(x, 1 + i, 15 - i, "spruce_stairs", "north")
            if i:
                b.stairs(x, i, 15 - i, "spruce_stairs", "south", "top")
    for x in (HW, HE):                                # doorways to the wings, 2 wide and 3 high
        for y in (1, UP + 1):
            b.fill(x, y, 7, x, y + 2, 8, "air")
        for z in (7, 8):
            b.put(x, 0, z, PLANKS)
            b.log(x, 4, z, "z")
            b.log(x, UP + 4, z, "z")

    roof(b)
    for x in (11, 2 * MID - 11):
        dormer(b, x)
    tower(b, 0, DECK_W)
    tower(b, E, DECK_E)
    lookout(b)
    belfry(b)

    # ---- entrance: a stone arch, open, with steps
    for z in (FRONT, FRONT + 1):
        for x in range(MID - 3, MID + 4):
            d = abs(x - MID)
            for y in range(1, 9 - d if d else 8):
                b.put(x, y, z, stone(x, y, z))
        b.fill(MID - 2, 1, z, MID + 2, 4, z, "air")
        b.fill(MID - 1, 5, z, MID + 1, 5, z, "air")
        for x, facing in ((MID - 2, "west"), (MID + 2, "east")):
            b.stairs(x, 5, z, "stone_brick_stairs", facing, "top")
    for x in range(MID - 4, MID + 5):
        for z in (FRONT + 1, FRONT + 2):
            b.put(x, -1, z, stone(x, -1, z))
            b.put(x, 0, z, stone(x, 0, z))
        if abs(x - MID) < 4:
            b.stairs(x, 0, FRONT + 3, "stone_brick_stairs", "north")
            b.put(x, -1, FRONT + 3, "stone_bricks")
            b.stairs(x, -1, FRONT + 4, "stone_brick_stairs", "north")
        else:
            for y in (-1, 0):
                b.put(x, y, FRONT + 3, "stone_bricks")
            b.put(x, -1, FRONT + 4, "stone_bricks")
            b.put(x, 1, FRONT + 3, "stone_bricks")
            b.lantern(x, 2, FRONT + 3, False)
    gable_flag(b)

    # ---- balcony of the west wing, with a double door
    for x in range(W, HW):
        for z in (Z1 + 1, Z1 + 2):
            b.slab(x, UP, z, "spruce_slab", "top")
    rail(b, [(W, Z1 + 1)] + [(x, Z1 + 2) for x in range(W, HW)], UP + 1, [(HW, Z1 + 2), (W, Z1)])
    b.stairs(W + 1, UP - 1, Z1 + 1, "spruce_stairs", "north", "top")
    b.stairs(HW - 1, UP - 1, Z1 + 1, "spruce_stairs", "north", "top")
    for x, hinge in ((11, "right"), (12, "left")):
        for y, half in ((UP + 1, "lower"), (UP + 2, "upper")):
            b.put(x, y, Z1, "spruce_door", facing="south", half=half, hinge=hinge, open="false", powered="false")
        b.log(x, UP + 3, Z1, "x")
    for x in (10, 13):                                # door posts: panes would not join the door
        for y in (UP + 2, UP + 3):
            b.log(x, y, Z1)

    # ---- hall: counter, flag, trusses and light
    for x in range(MID - 3, MID + 4):
        b.put(x, 1, 5, PLANKS)
    for x in (MID - 3, MID + 3):
        b.log(x, 1, 5)
    for x in (MID - 2, MID, MID + 2):                 # gaps for the quartermaster, the reception and the guide
        b.counter_spot(x, 5)
    for dx in range(-3, 4):                           # set into the back wall: the gallery is narrow
        for dy in range(-2, 3):
            star = abs(dx) + abs(dy) <= 2
            b.put(MID + dx, UP + 3 + dy, 0, "yellow_wool" if star else "blue_wool")
    for z in (5, 14):
        for x in range(HW + 1, HE):
            b.log(x, PLATE, z, "x")
            if roof_height(x, z) - 2 >= 13 and abs(x - MID) <= 4:
                b.log(x, 13, z, "x")
        for y in range(PLATE + 1, roof_height(MID, z) - 1):
            b.log(MID, y, z)
        for x in (MID - 6, MID - 3, MID, MID + 3, MID + 6):
            b.lantern(x, PLATE - 1, z, True)
    for x in (MID - 3, MID + 3):                      # under the gallery
        b.lantern(x, UP - 1, 2, True)
    for x in (MID - 6, MID + 6):
        b.lantern(x, UP - 1, 6, True)
    b.lantern(MID, 5, FRONT, True)

    # ---- wings: light only, and shelves in the library upstairs on the east
    for x in (11, 2 * MID - 11):
        for z in (4, 13):
            b.lantern(x, UP - 1, z, True)
            for i in range(W + 1, HW):
                b.log(i if x < MID else 2 * MID - i, PLATE, z, "x")
            b.lantern(x, PLATE - 1, z, True)
    b.fill(HE + 1, UP + 1, 1, E - 1, UP + 3, 1, "bookshelf")

    # ---- beam ends, and lanterns along the front
    for x in back_posts:
        for y in (UP, PLATE - 1):
            b.beam_end(x, y, -1, "north")
    for z in (0, 5):
        for y in (UP, PLATE - 1):
            b.beam_end(W - 1, y, z, "west")
            b.beam_end(E + 1, y, z, "east")
    for x in (33, 36):
        b.beam_end(x, UP, Z1 + 1, "south")
        b.lantern(x, UP - 1, Z1 + 1, True)
    for x in (HW, 19, 27, HE):
        b.beam_end(x, PLATE - 1 if x in (HW, HE) else PLATE, FRONT + 1, "south")
        b.lantern(x, PLATE - (2 if x in (HW, HE) else 1), FRONT + 1, True)

    # ---- clear the inside, up to the underside of the roof
    for x in range(W + 1, E):
        for z in range(1, FRONT + 1):
            if z >= Z1 and not HW < x < HE:
                continue
            b.air_inside(x, 1, z, x, roof_height(x, z) - 1, z)
    return b


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("output", nargs="?", default=os.path.join(HERE, "..", "schematics", "eg_guild_hall.nbt"))
    build().save(os.path.normpath(ap.parse_args().output))
