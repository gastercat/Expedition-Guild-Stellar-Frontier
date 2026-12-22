#!/usr/bin/env python3
"""Generate the Chapter 4 defence post as a Create schematic.

Archived 2026-12-22 together with build_hq.py. Chapter 4 still hands out this
schematic.

Output: schematics/eg_defense_post.nbt. Blocks, palette and file format come
from build_hq.py, so it looks like a piece of the headquarters (BUILD_STYLE_castle
sections 13 and 14: upright stairs only, flat tops with merlons, symmetric).

A wall with one gap to hold, a walk on top for the Gunner and the Arcanist,
two towers, and a stand for the guild's banner behind the gap. It stands on the
ground: y = 0 is the first course above it. The front faces south (+z). Mobs of
the Chapter 4 gateway appear up to 8 blocks from the gate, so the gate belongs
about 12 blocks in front of the wall.

Usage (from the repo root):
    python3 scripts/legacy/build_defense_post.py [--preview out_dir]
"""
import os
import sys
from collections import Counter

import build_hq as hq
from build_hq import GATE_X, W, band, fill, merlons, put, ring, stairs, wall_block

WALK = 4            # top course of the wall; people walk at y = 5
HALF = 10           # the wall reaches this far to each side of the gap's middle
FRONT, BACK = 10, 8                 # z of the wall's faces
TOWER, TOP = 12, 8                  # middle of a tower, from the gap; its top course


def lantern(x, y, z):
    put(x, y, z, "lantern", hanging="false", waterlogged="false")


def wall():
    for x in range(GATE_X - HALF, GATE_X + HALF + 1):
        for z in range(BACK, FRONT + 1):
            for y in range(WALK + 1):
                wall_block(x, y, z)
    hq.clear(GATE_X - 1, 0, BACK, GATE_X + 1, WALK, FRONT)
    fill(GATE_X - 1, WALK, BACK, GATE_X + 1, WALK, FRONT, "spruce_planks")       # a bridge over the gap
    merlons([(x, FRONT) for x in range(GATE_X - HALF, GATE_X + HALF + 1)], WALK + 1)
    for side in (-1, 1):                # piers, so the front is not flat
        for away in (2, 6):
            for y in range(WALK + 1):
                wall_block(GATE_X + side * away, y, FRONT + 1)
            hq.slab(GATE_X + side * away, WALK + 1, FRONT + 1, "stone_brick_slab")
        lantern(GATE_X + side * 2, WALK + 2, FRONT)


def steps():
    """Up to the walk from behind, one flight on each side of the gap."""
    for side, up in ((-1, "west"), (1, "east")):
        for i in range(WALK + 1):
            x = GATE_X + side * (3 + i)
            for z in (BACK - 2, BACK - 1):
                for y in range(i):
                    wall_block(x, y, z)
                stairs(x, i, z, "stone_brick_stairs", up)


def tower(side):
    cx, cz = GATE_X + side * TOWER, (BACK + FRONT) // 2
    x0, z0, x1, z1 = cx - 2, cz - 2, cx + 2, cz + 2
    hq.clear(x0, 0, z0, x1, TOP + 2, z1)
    for x, z in ring(x0, z0, x1, z1):
        for y in range(TOP + 1):
            wall_block(x, y, z)
        band(x, WALK, z)
    fill(x0 + 1, WALK, z0 + 1, x1 - 1, WALK, z1 - 1, "spruce_planks")
    fill(x0 + 1, TOP, z0 + 1, x1 - 1, TOP, z1 - 1, "stone_bricks")
    for y in range(TOP + 1):            # the ladder is on the outer side
        put(cx + side, y, cz, "ladder", facing="west" if side > 0 else "east", waterlogged="false")
    hq.opening(cx, z0, 0, 2)                                  # from behind, on the ground
    hq.opening(cx - side * 2, cz, WALK + 1, 2)                # onto the walk
    hq.opening(cx, z1, 1, 2)                                  # loopholes
    hq.opening(cx, z1, WALK + 1, 2)
    merlons(ring(x0, z0, x1, z1), TOP + 1)


def banner_stand():
    fill(GATE_X - 1, 0, 1, GATE_X + 1, 0, 3, "stone_bricks")
    band(GATE_X, 0, 2)
    put(GATE_X, 1, 2, "polished_andesite")
    for side in (-1, 1):
        for z in (1, 3):
            put(GATE_X + side, 1, z, "stone_brick_wall", east="none", north="none", south="none", west="none", up="true", waterlogged="false")
            lantern(GATE_X + side, 2, z)


def check(blocks):
    """The ways through the post are open, and each side mirrors the other."""
    solid = {p for p, (n, _) in blocks.items() if n not in ("minecraft:ladder",)}
    bad = []
    def free(what, cells):
        bad.extend(f"{what} is blocked at {c}" for c in cells if c in solid)
    free("the gap", [(x, y, z) for x in (GATE_X - 1, GATE_X, GATE_X + 1) for y in range(3) for z in range(BACK, FRONT + 2)])
    free("the walk", [(x, y, z) for x in range(GATE_X - TOWER, GATE_X + TOWER + 1) for y in (WALK + 1, WALK + 2) for z in (BACK + 1,)])
    for side in (-1, 1):
        free("the steps", [(GATE_X + side * (3 + i), i + up, BACK - 1) for i in range(WALK + 1) for up in (1, 2)])
        free("the ladder", [(GATE_X + side * (TOWER + 1), y, (BACK + FRONT) // 2) for y in range(TOP + 3)])
        free("the tower door", [(GATE_X + side * TOWER, y, z) for y in (0, 1) for z in (BACK - 1, BACK)])
    free("the banner's place", [(GATE_X, y, 2) for y in (2, 3)])
    for (x, y, z), (name, _) in blocks.items():
        if blocks.get((2 * GATE_X - x, y, z), ("",))[0] != name:
            bad.append(f"not symmetric at {(x, y, z)}")
    bad.extend(f"upside-down stairs at {p}" for p, (_, props) in blocks.items() if props.get("half") == "top")
    return bad


def main():
    W.clear()
    wall()
    steps()
    for side in (-1, 1):
        tower(side)
    banner_stand()
    problems = check(W)
    low = [min(p[i] for p in W) for i in range(3)]
    blocks = {(x - low[0], y - low[1], z - low[2]): v for (x, y, z), v in W.items()}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "schematics", "eg_defense_post.nbt")
    size, n, kinds = hq.write_structure(out, blocks)
    print(f"size {size}, {n} blocks, {kinds} palette entries, {os.path.getsize(out)} bytes")
    print(Counter(name.split(":")[1] for name, _ in blocks.values()).most_common())
    for p in problems[:20]:
        print("CHECK:", p)
    if "--preview" in sys.argv:
        folder = sys.argv[sys.argv.index("--preview") + 1]
        hq.preview(blocks, os.path.join(folder, "post_front.png"), s=12)
        back = {(-x, y, -z): v for (x, y, z), v in blocks.items()}
        hq.preview(back, os.path.join(folder, "post_back.png"), s=12)
    print("checks:", "OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
