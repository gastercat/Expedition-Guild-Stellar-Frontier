#!/usr/bin/env python3
"""Generate the Expedition Guild headquarters castle as a Create schematic.

Archived 2026-12-22: new buildings follow docs/design/BUILD_STYLE.md. Nothing
hands out this castle since 2026-12-23 (build_guild_hall.py replaced it) and its
schematic is gone; the script stays because build_defense_post.py uses its tools.

Output: schematics/eg_guild_hq.nbt, a gzipped vanilla structure NBT, which is
what Create's Schematic Table and Schematicannon read. The design follows
docs/design/archive/BUILD_STYLE_castle.md; section 13 (the Project Maintainer's directives)
takes priority and is enforced by check().

Usage (from the repo root):
    python3 scripts/legacy/build_hq.py                     # write the schematic and run checks
    python3 scripts/legacy/build_hq.py --preview out_dir   # also write preview PNGs

Coordinates: x = west to east, y = up, z = north to south. The gate faces
south (+z). y = 0 is the ground course. The castle is mirror-symmetric about
x = GATE_X.
"""
import gzip
import hashlib
import os
import struct
import sys

DATA_VERSION = 3465  # Minecraft 1.20.1

# ---------------------------------------------------------------- NBT writer

TAG_END, TAG_BYTE, TAG_INT, TAG_STRING, TAG_LIST, TAG_COMPOUND = 0, 1, 3, 8, 9, 10


def _tag_type(v):
    if isinstance(v, bool):
        return TAG_BYTE
    if isinstance(v, int):
        return TAG_INT
    if isinstance(v, str):
        return TAG_STRING
    if isinstance(v, list):
        return TAG_LIST
    if isinstance(v, dict):
        return TAG_COMPOUND
    raise TypeError(type(v))


def _write_string(out, s):
    b = s.encode("utf-8")
    out += struct.pack(">H", len(b)) + b


def _write_payload(out, v):
    t = _tag_type(v)
    if t == TAG_BYTE:
        out += struct.pack(">b", 1 if v else 0)
    elif t == TAG_INT:
        out += struct.pack(">i", v)
    elif t == TAG_STRING:
        _write_string(out, v)
    elif t == TAG_LIST:
        et = _tag_type(v[0]) if v else TAG_END
        out += struct.pack(">bi", et, len(v))
        for item in v:
            _write_payload(out, item)
    elif t == TAG_COMPOUND:
        for k, item in v.items():
            out += struct.pack(">b", _tag_type(item))
            _write_string(out, k)
            _write_payload(out, item)
        out += struct.pack(">b", TAG_END)


def write_structure(path, blocks):
    """blocks: dict {(x, y, z): (name, props)} with the minimum corner at (0, 0, 0)."""
    size = [max(p[i] for p in blocks) + 1 for i in range(3)]
    palette, index, entries = [], {}, []
    for pos in sorted(blocks, key=lambda p: (p[1], p[2], p[0])):
        name, props = blocks[pos]
        key = (name, tuple(sorted(props.items())))
        if key not in index:
            index[key] = len(palette)
            state = {"Name": name}
            if props:
                state["Properties"] = {k: str(v) for k, v in sorted(props.items())}
            palette.append(state)
        entries.append({"pos": list(pos), "state": index[key]})
    root = {"DataVersion": DATA_VERSION, "size": size, "palette": palette,
            "blocks": entries, "entities": []}
    out = bytearray()
    out += struct.pack(">b", TAG_COMPOUND)
    _write_string(out, "")
    _write_payload(out, root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # mtime=0 keeps the output byte-identical between runs, so git only sees real changes
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as f:
        f.write(bytes(out))
    return size, len(entries), len(palette)

# ------------------------------------------------------------------ layout

S = 61              # curtain wall square: x, z in 0..60 (BUILD_STYLE 13.4: 10 wider per side)
T = 3               # wall thickness
WALK = 9            # wall top block; players walk at y = 10
GATE_X = S // 2     # 30, the mirror axis
CENTRE = S // 2
KEEP = (22, 23, 38, 33)          # keep x0, z0, x1, z1 (17 x 11)
KEEP_FLOORS = (0, 5, 10)         # floor block layers
KEEP_TOP = 15                    # keep wall top and attic floor; the roof starts above
MAIN = (GATE_X, 19)              # main tower centre, directly behind the keep
NEXUS = (GATE_X, 0, 46)

# ------------------------------------------------------------ block helpers

W = {}  # {(x, y, z): (name, props)}
INTERIORS = []  # boxes inside buildings; empty cells there are written as air
MAX_FILE_BYTES = 256 * 1024  # Create's default schematic upload limit (server config)


def put(x, y, z, name, **props):
    W[(x, y, z)] = (name if ":" in name else "minecraft:" + name, props)


def air(x, y, z):
    W.pop((x, y, z), None)


def fill(x0, y0, z0, x1, y1, z1, name, **props):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                put(x, y, z, name, **props)


def clear(x0, y0, z0, x1, y1, z1):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                air(x, y, z)


def stairs(x, y, z, name, facing):
    """Stairs are always upright (BUILD_STYLE 13.1)."""
    put(x, y, z, name, facing=facing, half="bottom", shape="straight", waterlogged="false")


def slab(x, y, z, name):
    put(x, y, z, name, type="bottom", waterlogged="false")


def noise(x, y, z, salt=0):
    """Deterministic 0..1 value that is mirrored about GATE_X (BUILD_STYLE 13.8)."""
    h = hashlib.md5(f"{abs(x - GATE_X)},{y},{z},{salt}".encode()).digest()
    return h[0] / 255


OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}

# ---------------------------------------------------------------- palette
# BUILD_STYLE 13.3: stone bricks, andesite, cobblestone, deepslate, spruce, lanterns.


def wall_block(x, y, z):
    """Rough cobblestone base for two courses, stone bricks above with a few cracked ones."""
    r = noise(x, y, z)
    if y <= 1:
        put(x, y, z, "andesite" if r < 0.3 else "cobblestone")
    else:
        put(x, y, z, "cracked_stone_bricks" if r < 0.07 else "stone_bricks")


def band(x, y, z):
    put(x, y, z, "polished_andesite")


def ring(x0, z0, x1, z1):
    """Perimeter cells of a rectangle, in order."""
    cells = [(x, z0) for x in range(x0, x1 + 1)]
    cells += [(x1, z) for z in range(z0 + 1, z1 + 1)]
    cells += [(x, z1) for x in range(x1 - 1, x0 - 1, -1)]
    cells += [(x0, z) for z in range(z1 - 1, z0, -1)]
    return cells


def outward(x, z, x0, z0, x1, z1):
    """Facing that points away from a rectangle for an edge cell, and the step to the outside."""
    if z == z0:
        return "north", 0, -1
    if z == z1:
        return "south", 0, 1
    if x == x0:
        return "west", -1, 0
    return "east", 1, 0


def opening(x, z, y_lo, tall):
    for y in range(y_lo, y_lo + tall):
        air(x, y, z)


def merlons(cells, y):
    """Parapet at y and a merlon at y + 1 on every other cell, with mirror-safe parity."""
    for x, z in cells:
        wall_block(x, y, z)
        if (x + z) % 2 == 0:
            wall_block(x, y + 1, z)


def finial(x, y, z, h):
    for i in range(h):
        put(x, y + i, z, "deepslate_tile_wall")
    put(x, y + h, z, "lantern", hanging="false", waterlogged="false")


def spire(cx, cz, half, y0):
    """Deepslate spire at a 2:1 pitch: a full ring, then a ring of upright stairs (13.1)."""
    y = y0
    for h in range(half, 0, -1):
        fill(cx - h, y, cz - h, cx + h, y, cz + h, "deepslate_tiles")
        fill(cx - h + 1, y + 1, cz - h + 1, cx + h - 1, y + 1, cz + h - 1, "deepslate_tiles")
        for x, z in ring(cx - h, cz - h, cx + h, cz + h):
            if x in (cx - h, cx + h) and z in (cz - h, cz + h):
                slab(x, y + 1, z, "deepslate_tile_slab")
                continue
            f, _, _ = outward(x, z, cx - h, cz - h, cx + h, cz + h)
            stairs(x, y + 1, z, "deepslate_tile_stairs", OPP[f])
        y += 2
    finial(cx, y, cz, 2)
    return y + 3

# ------------------------------------------------------------------ towers


def tower_body(cx, cz, half, top, floors, ladder, windows):
    """Hollow square tower: walls, floors, a ladder and window openings.

    ladder: (x, z, facing) of the ladder column inside.
    windows: list of (x, z, y_lo) openings, 1 wide and 2 tall, on wall cells.
    """
    x0, z0, x1, z1 = cx - half, cz - half, cx + half, cz + half
    clear(x0, 1, z0, x1, top + 12, z1)
    for x, z in ring(x0, z0, x1, z1):
        for y in range(0, top + 1):
            wall_block(x, y, z)
        for f in floors:
            band(x, f, z)
    fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "stone_bricks")
    for f in floors:
        fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, "spruce_planks")
    fill(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1, "stone_bricks")
    INTERIORS.append((x0 + 1, 1, z0 + 1, x1 - 1, top - 1, z1 - 1))
    lx, lz, lf = ladder
    for y in range(1, top + 1):
        put(lx, y, lz, "ladder", facing=lf, waterlogged="false")
    for x, z, y_lo in windows:
        opening(x, z, y_lo, 2)
    return x0, z0, x1, z1


def door(x, z, y_lo, tall=2):
    opening(x, z, y_lo, tall)


def corner_tower(cx, cz):
    """Flat-topped corner tower (13.2), with ground doors from the courtyard (13.7) and
    clear doors onto both wall walks (13.6)."""
    half = 3
    sx = 1 if cx < CENTRE else -1        # direction towards the courtyard
    sz = 1 if cz < CENTRE else -1
    xm = 1 if cx < CENTRE else S - 2     # middle line of the wall running along z
    zm = 1 if cz < CENTRE else S - 2     # middle line of the wall running along x
    xin, zin = cx + half * sx, cz + half * sz      # faces towards the courtyard
    xout, zout = cx - half * sx, cz - half * sz    # faces towards the outside
    top = 15
    tower_body(cx, cz, half, top, floors=(WALK,),
               ladder=(cx, zout + sz, "south" if sz > 0 else "north"),
               windows=[(xout, cz, 3), (xout, cz, 11)])
    door(xin, cz + 2 * sz, 1)            # courtyard doors at ground level
    door(cx + 2 * sx, zin, 1)
    door(xin, zm, WALK + 1)              # wall-walk doors on the middle line of each wall
    door(xm, zin, WALK + 1)
    merlons(ring(cx - half, cz - half, cx + half, cz + half), top + 1)


def gate_tower(tx):
    half, cz, top = 2, S - 1, 22
    side = -1 if tx < GATE_X else 1      # away from the gate
    x0, z0, x1, z1 = tower_body(tx, cz, half, top, floors=(WALK,),
                                ladder=(tx + side * (half - 1), cz, "east" if side < 0 else "west"),
                                windows=[(tx, cz + half, 13), (tx, cz + half, 18)])
    door(tx, z0, 1)                                  # from the courtyard
    door(tx + side * half, S - 2, WALK + 1)          # onto the front wall walk
    for x, z in ring(x0, z0, x1, z1):
        band(x, top, z)
    spire(tx, cz, half, top + 1)         # full-width spire so the gate is the focal point


def main_tower():
    """Tallest tower: plain walls with flush bands only (13.6), a belfry and a spire."""
    cx, cz = MAIN
    half, top = 3, 33
    x0, z0, x1, z1 = tower_body(
        cx, cz, half, top, floors=(WALK, 21),
        ladder=(cx - half + 1, cz + 1, "east"),
        windows=[(x, z, y) for y in (4, 13, 25) for x, z in ((cx, cz - half), (cx - half, cz), (cx + half, cz))])
    door(cx, z0, 1)                      # from the courtyard behind
    door(cx, z1, 1)                      # into the keep
    air(cx, 1, KEEP[1])
    air(cx, 2, KEEP[1])
    merlons(ring(x0, z0, x1, z1), top + 1)
    for x in (x0, x1):
        for z in (z0, z1):
            finial(x, top + 2, z, 2)
    # belfry: 5x5 inside the parapet, open arches, flush band, 5x5 spire
    bx0, bz0, bx1, bz1 = cx - 2, cz - 2, cx + 2, cz + 2
    INTERIORS.append((bx0 + 1, top + 1, bz0 + 1, bx1 - 1, top + 6, bz1 - 1))
    for x, z in ring(bx0, bz0, bx1, bz1):
        for y in range(top + 1, top + 8):
            wall_block(x, y, z)
    for x, z in ((cx, bz0), (cx, bz1), (bx0, cz), (bx1, cz)):
        opening(x, z, top + 2, 4)
    fill(bx0 + 1, top + 7, bz0 + 1, bx1 - 1, top + 7, bz1 - 1, "stone_bricks")
    put(cx, top + 6, cz, "lantern", hanging="true", waterlogged="false")
    for x, z in ring(bx0, bz0, bx1, bz1):
        band(x, top + 7, z)
    spire(cx, cz, 2, top + 8)

# ------------------------------------------------------------------ walls


def curtain_walls():
    for x, z in ring(-1, -1, S, S):
        wall_block(x, 0, z)
    for x in range(S):
        for z in range(S):
            if min(x, z, S - 1 - x, S - 1 - z) < T:
                for y in range(0, WALK + 1):
                    wall_block(x, y, z)
    # buttresses every 6 blocks, counted from the centre so both halves match
    buttress = set()
    for x, z in ring(0, 0, S - 1, S - 1):
        along = x if z in (0, S - 1) else z
        if (along - CENTRE) % 6 or abs(along - CENTRE) > CENTRE - 6:
            continue
        if z == S - 1 and abs(x - GATE_X) <= 8:
            continue  # leave the gatehouse clear
        f, ox, oz = outward(x, z, 0, 0, S - 1, S - 1)
        for y in range(0, WALK - 2):
            wall_block(x + ox, y, z + oz)
        stairs(x + ox, WALK - 2, z + oz, "stone_brick_stairs", OPP[f])
        buttress.add((x + ox, z + oz))
    # a single upright stair moulding at mid height, skipping buttresses and the gate
    for x, z in ring(0, 0, S - 1, S - 1):
        if x in (0, S - 1) and z in (0, S - 1):
            continue
        if z == S - 1 and abs(x - GATE_X) <= 6:
            continue
        f, ox, oz = outward(x, z, 0, 0, S - 1, S - 1)
        if (x + ox, z + oz) not in buttress:
            stairs(x + ox, 5, z + oz, "stone_brick_stairs", OPP[f])
    merlons(ring(0, 0, S - 1, S - 1), WALK + 1)
    for x, z in ring(T - 1, T - 1, S - T, S - T):
        put(x, WALK + 1, z, "stone_brick_wall")


def gatehouse():
    for tx in (GATE_X - 4, GATE_X + 4):
        gate_tower(tx)
    # the wall between the towers, then a 3x3 opening with no door or portcullis (13.5)
    for x in range(GATE_X - 1, GATE_X + 2):
        for z in range(S - T, S):
            for y in range(0, WALK + 1):
                wall_block(x, y, z)
    clear(GATE_X - 1, 1, S - T, GATE_X + 1, 3, S - 1)
    INTERIORS.append((GATE_X - 1, 1, S - T, GATE_X + 1, 3, S - 1))
    for x in range(GATE_X - 1, GATE_X + 2):
        for z in range(S - T, S):
            put(x, 0, z, "stone_bricks")

# ------------------------------------------------------------------ keep


def keep():
    x0, z0, x1, z1 = KEEP
    for x, z in ring(x0, z0, x1, z1):
        for y in range(0, KEEP_TOP + 1):
            wall_block(x, y, z)
        for f in KEEP_FLOORS[1:]:
            band(x, f, z)
    for x in (x0, x1):
        for z in (z0, z1):
            for y in range(2, KEEP_TOP + 1):
                band(x, y, z)
    for f in KEEP_FLOORS:
        fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, "spruce_planks")
    fill(x0 + 1, KEEP_TOP, z0 + 1, x1 - 1, KEEP_TOP, z1 - 1, "spruce_planks")
    INTERIORS.append((x0 + 1, 1, z0 + 1, x1 - 1, KEEP_TOP - 1, z1 - 1))
    # upright stair string course at the upper floor lines
    for f in KEEP_FLOORS[1:]:
        for x, z in ring(x0, z0, x1, z1):
            if x in (x0, x1) and z in (z0, z1):
                continue
            fc, ox, oz = outward(x, z, x0, z0, x1, z1)
            stairs(x + ox, f, z + oz, "stone_brick_stairs", OPP[fc])
    # windows: plain openings with a slab sill, symmetric about GATE_X
    for f in KEEP_FLOORS:
        for x in range(x0 + 2, x1 - 1, 4):
            for z in (z0, z1):
                if abs(x - GATE_X) <= 2 and (z == z1 and f == 0 or z == z0):
                    continue
                opening(x, z, f + 2, 2)
                slab(x, f + 1, z + (1 if z == z1 else -1), "stone_brick_slab")
        mid = (z0 + z1) // 2
        for z in (mid - 3, mid + 3):
            for x in (x0, x1):
                opening(x, z, f + 2, 2)
                slab(x + (1 if x == x1 else -1), f + 1, z, "stone_brick_slab")
    # the great door: a plain 3x3 opening (13.5)
    clear(GATE_X - 1, 1, z1, GATE_X + 1, 3, z1)
    # roof: deepslate, 2:1, full block then upright stair, overhanging by one
    zf, zb = z1 + 1, z0 - 1
    ridge_z = (z0 + z1) // 2
    halfspan = zf - ridge_z
    y = KEEP_TOP
    for k in range(halfspan):
        for x in range(x0 - 1, x1 + 2):
            put(x, y + 2 * k + 1, zf - k, "deepslate_tiles")
            put(x, y + 2 * k + 1, zb + k, "deepslate_tiles")
            stairs(x, y + 2 * k + 2, zf - k, "deepslate_tile_stairs", "north")
            stairs(x, y + 2 * k + 2, zb + k, "deepslate_tile_stairs", "south")
    ridge_y = y + 2 * halfspan + 1
    for x in range(x0 - 1, x1 + 2):
        put(x, ridge_y, ridge_z, "deepslate_tiles")
        slab(x, ridge_y + 1, ridge_z, "deepslate_tile_slab")
    for gx in (x0, x1):
        for k in range(halfspan):
            for yy in (y + 2 * k + 1, y + 2 * k + 2):
                for z in range(zb + k + 1, zf - k):
                    wall_block(gx, yy, z)
        opening(gx, ridge_z, y + 4, 2)
    # four turrets at the keep corners with small spires
    for cx in (x0, x1):
        for cz in (z0, z1):
            for xx in range(cx - 1, cx + 2):
                for zz in range(cz - 1, cz + 2):
                    for yy in range(KEEP_TOP - 4, KEEP_TOP + 5):
                        wall_block(xx, yy, zz)
            for xx, zz in ring(cx - 1, cz - 1, cx + 1, cz + 1):
                band(xx, KEEP_TOP + 4, zz)
            spire(cx, cz, 1, KEEP_TOP + 5)
    # two mirrored staircases between every pair of floors
    for sx, step in ((x0 + 1, 1), (x1 - 1, -1)):
        for lo, hi in zip(KEEP_FLOORS, KEEP_FLOORS[1:]):
            for i in range(hi - lo):
                yy, zz = lo + 1 + i, z1 - 2 - i
                for xx in (sx, sx + step):
                    stairs(xx, yy, zz, "spruce_stairs", "north")
                    for h in (yy + 1, yy + 2):
                        if h == hi:
                            air(xx, h, zz)
    # guild counter and lanterns hanging from each ceiling
    for x in range(GATE_X - 3, GATE_X + 4):
        put(x, 1, z0 + 3, "spruce_planks")
        slab(x, 2, z0 + 3, "spruce_slab")
    for ceil in KEEP_FLOORS[1:] + (KEEP_TOP,):
        for x in (GATE_X - 4, GATE_X, GATE_X + 4):
            put(x, ceil - 1, ridge_z, "lantern", hanging="true", waterlogged="false")

# ------------------------------------------------------------------ courtyard


def courtyard():
    # floor: about 90% stone bricks and 10% andesite (13.4)
    for x in range(T, S - T):
        for z in range(T, S - T):
            if (x, 0, z) not in W:
                put(x, 0, z, "andesite" if noise(x, 0, z, 7) < 0.1 else "stone_bricks")
    nx, _, nz = NEXUS
    for x, z in ring(nx - 2, nz - 2, nx + 2, nz + 2):
        band(x, 0, z)
    for z in (KEEP[3] + 4, nz + 5):
        for x in (GATE_X - 3, GATE_X + 3):
            put(x, 1, z, "spruce_fence")
            put(x, 2, z, "lantern", hanging="false", waterlogged="false")
    # mirrored stairs up to the front wall walk
    for xs, facing in ((range(GATE_X - 6, GATE_X - 6 - WALK, -1), "west"),
                       (range(GATE_X + 6, GATE_X + 6 + WALK), "east")):
        xs = list(xs)
        for i, x in enumerate(xs):
            for yy in range(0, 1 + i):
                wall_block(x, yy, S - T - 1)
            stairs(x, 1 + i, S - T - 1, "stone_brick_stairs", facing)
        air(xs[-1], WALK + 1, S - T)

# ------------------------------------------------- connection post-processing

PARTIAL = ("stairs", "slab", "fence", "lantern", "ladder", "_wall")
DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}


def is_full(pos):
    b = W.get(pos)
    return b is not None and not any(p in b[0] for p in PARTIAL)


def connect():
    """Fences and walls take their shape from their neighbours."""
    for (x, y, z), (name, _) in list(W.items()):
        kind = "fence" if name.endswith("_fence") else "wall" if name.endswith("_wall") else None
        if not kind:
            continue
        props = {"waterlogged": "false"}
        for d, (dx, dz) in DIRS.items():
            n = W.get((x + dx, y, z + dz))
            linked = (n is not None and n[0].endswith("_" + kind)) or is_full((x + dx, y, z + dz))
            props[d] = ("low" if linked else "none") if kind == "wall" else ("true" if linked else "false")
        if kind == "wall":
            props["up"] = "true"
        W[(x, y, z)] = (name, props)

# --------------------------------------------------------------- checks

ALLOWED = ("stone_brick", "andesite", "cobblestone", "deepslate", "spruce", "lantern", "ladder")


def taste(blocks):
    """The metrics measured on the Project Maintainer's White Castle (BUILD_STYLE 12)."""
    import collections
    import statistics
    size = [max(p[i] for p in blocks) + 1 for i in range(3)]
    top = collections.defaultdict(int)
    names = []
    for (x, y, z), (n, _) in blocks.items():
        if y > 0:
            top[(x, z)] = max(top[(x, z)], y)
            names.append(n.split(":")[1])
    counts = collections.Counter(names)
    shape = ("stairs", "slab", "_wall", "fence", "lantern", "ladder")
    return {
        "height_over_width": round(size[1] / max(size[0], size[2]), 2),
        "skyline_sd": round(statistics.pstdev(top.values()), 1),
        "shape_block_ratio": round(sum(1 for n in names if any(k in n for k in shape)) / len(names), 2),
        "top3_share": round(sum(k for _, k in counts.most_common(3)) / len(names), 2),
    }


def check():
    """Enforce BUILD_STYLE sections 11 and 13 on the world before shifting."""
    problems = []
    x0, z0, x1, z1 = KEEP
    # 11: roof covers the keep, staircases reach every floor, the Nexus spot is open
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not any(W.get((x, y, z)) for y in range(KEEP_TOP + 1, KEEP_TOP + 30)):
                problems.append(f"keep roof hole at x={x} z={z}")
    for sx in (x0 + 1, x1 - 1):
        for lo, hi in zip(KEEP_FLOORS, KEEP_FLOORS[1:]):
            st = W.get((sx, hi, z1 - 2 - (hi - lo - 1)))
            if not st or "stairs" not in st[0]:
                problems.append(f"keep staircase at x={sx} does not reach y={hi}")
    nx, _, nz = NEXUS
    if any(W.get((nx, y, nz)) for y in range(1, 80)):
        problems.append("Nexus spot is covered")
    for (x, y, z), (name, props) in W.items():
        short = name.split(":")[1]
        # 13.1: upright stairs only, and never a stair directly on a stair
        if "stairs" in short:
            if props.get("half") == "top":
                problems.append(f"upside-down stair at {x},{y},{z}")
            above = W.get((x, y + 1, z))
            if above and "stairs" in above[0]:
                problems.append(f"stair on stair at {x},{y},{z}")
        # 13.3: palette
        if not any(a in short for a in ALLOWED):
            problems.append(f"block outside the palette: {short} at {x},{y},{z}")
    # 13.4: courtyard floor about 90% stone bricks
    floor = [W[(x, 0, z)][0] for x in range(T, S - T) for z in range(T, S - T)
             if W.get((x, 0, z)) and W[(x, 0, z)][0].endswith(("stone_bricks", ":andesite"))]
    share = sum(1 for n in floor if n.endswith("stone_bricks")) / len(floor)
    if not 0.85 <= share <= 0.95:
        problems.append(f"courtyard floor stone brick share {share:.2f} (target about 0.90)")
    # 13.7: every corner tower has open ground doors with open courtyard in front
    for cx in (2, S - 3):
        for cz in (2, S - 3):
            sx = 1 if cx < CENTRE else -1
            sz = 1 if cz < CENTRE else -1
            for cell, front in (((cx + 3 * sx, 1, cz + 2 * sz), (cx + 4 * sx, 1, cz + 2 * sz)),
                                ((cx + 2 * sx, 1, cz + 3 * sz), (cx + 2 * sx, 1, cz + 4 * sz))):
                if cell in W or front in W:
                    problems.append(f"corner tower {cx},{cz} ground door blocked at {cell}")
    # 13.8: mirror symmetry about GATE_X (block names, ignoring facing)
    same = total = 0
    for (x, y, z), (name, _) in W.items():
        m = W.get((2 * GATE_X - x, y, z))
        total += 1
        same += bool(m) and m[0] == name
    sym = same / total
    if sym < 0.97:
        problems.append(f"mirror symmetry {sym:.3f} (target >= 0.97)")
    return problems, round(sym, 3), round(share, 2)


def build():
    W.clear()
    INTERIORS.clear()
    curtain_walls()
    for cx in (2, S - 3):
        for cz in (2, S - 3):
            corner_tower(cx, cz)
    gatehouse()
    keep()
    main_tower()
    courtyard()
    connect()
    problems, sym, floor_share = check()
    mn = [min(p[i] for p in W) for i in range(3)]
    shifted = {(x - mn[0], y - mn[1], z - mn[2]): v for (x, y, z), v in W.items()}
    interior_air = set()
    for bx0, by0, bz0, bx1, by1, bz1 in INTERIORS:
        for x in range(bx0, bx1 + 1):
            for y in range(by0, by1 + 1):
                for z in range(bz0, bz1 + 1):
                    if (x, y, z) not in W:
                        interior_air.add((x - mn[0], y - mn[1], z - mn[2]))
    metrics = taste(shifted)
    metrics["interior_air_cells"] = len(interior_air)
    metrics["mirror_symmetry"] = sym
    metrics["courtyard_stone_brick_share"] = floor_share
    if metrics["skyline_sd"] < 8:
        problems.append(f"taste: skyline_sd {metrics['skyline_sd']} (target >= 8)")
    return shifted, problems, mn, metrics, interior_air


def with_air(blocks, cells):
    """Write air only inside the buildings, so placing the schematic clears water and
    terrain there. Writing air for the whole bounding box made the file 529 KB, over
    Create's 256 KB schematic limit."""
    out = dict(blocks)
    for pos in cells:
        out[pos] = ("minecraft:air", {})
    return out

# --------------------------------------------------------------- preview

COLORS = {
    "cobblestone": (122, 122, 122), "andesite": (136, 136, 134), "polished_andesite": (146, 148, 146),
    "stone_bricks": (124, 121, 118), "cracked_stone_bricks": (112, 109, 106),
    "stone_brick_stairs": (118, 115, 112), "stone_brick_slab": (124, 121, 118), "stone_brick_wall": (120, 117, 114),
    "spruce_planks": (114, 84, 48), "spruce_stairs": (104, 76, 44), "spruce_slab": (114, 84, 48),
    "spruce_fence": (104, 76, 44), "ladder": (150, 112, 64), "lantern": (230, 180, 80),
    "deepslate_tiles": (58, 58, 62), "deepslate_tile_stairs": (54, 54, 58), "deepslate_tile_slab": (60, 60, 64),
    "deepslate_tile_wall": (56, 56, 60),
}


def preview(blocks, path, flip=False, cut=None, s=6):
    """Isometric render. flip mirrors x; cut=(axis, value) hides blocks beyond a plane."""
    from PIL import Image, ImageDraw
    pts = {}
    for (x, y, z), v in blocks.items():
        if cut and (x, y, z)[cut[0]] > cut[1]:
            continue
        pts[(-x if flip else x, y, z)] = v
    c, h = 0.866 * s, 0.5 * s

    def proj(x, y, z):
        return (x - z) * c, (x + z) * h - y * s

    xs = [proj(*p)[0] for p in pts]
    ys = [proj(*p)[1] for p in pts]
    ox, oy = -min(xs) + 2 * s, -min(ys) + 3 * s
    img = Image.new("RGB", (int(max(xs) - min(xs) + 4 * s), int(max(ys) - min(ys) + 6 * s)), (200, 216, 232))
    d = ImageDraw.Draw(img)
    for (x, y, z), (name, _) in sorted(pts.items(), key=lambda kv: (kv[0][0] + kv[0][2], kv[0][1])):
        base = COLORS.get(name.split(":")[1], (255, 0, 255))
        px, py = proj(x, y, z)
        px, py = px + ox, py + oy
        top = [(px, py - s), (px + c, py - s + h), (px, py - s + 2 * h), (px - c, py - s + h)]
        left = [(px - c, py - s + h), (px, py - s + 2 * h), (px, py + 2 * h), (px - c, py + h)]
        right = [(px, py - s + 2 * h), (px + c, py - s + h), (px + c, py + h), (px, py + 2 * h)]
        shade = lambda f: tuple(min(255, int(ch * f)) for ch in base)
        d.polygon(left, fill=shade(0.78), outline=shade(0.6))
        d.polygon(right, fill=shade(0.62), outline=shade(0.5))
        d.polygon(top, fill=shade(1.0), outline=shade(0.8))
    img.save(path)


def main():
    blocks, problems, mn, metrics, interior_air = build()
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "..", "schematics", "eg_guild_hq.nbt")
    size, n, p = write_structure(out, with_air(blocks, interior_air))
    nbytes = os.path.getsize(out)
    print(f"wrote {os.path.normpath(out)}: size {size}, {len(blocks)} blocks + {len(interior_air)} interior air, "
          f"{p} palette entries, {nbytes / 1024:.0f} KB")
    if nbytes > MAX_FILE_BYTES:
        problems.append(f"file is {nbytes / 1024:.0f} KB, over Create's {MAX_FILE_BYTES // 1024} KB schematic limit")
    print("metrics:", ", ".join(f"{k}={v}" for k, v in metrics.items()))
    for line in problems[:40]:
        print("CHECK:", line)
    print("checks:", "OK" if not problems else f"{len(problems)} problem(s)")
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        os.makedirs(d, exist_ok=True)
        preview(blocks, os.path.join(d, "castle_front_left.png"))
        preview(blocks, os.path.join(d, "castle_front_right.png"), flip=True)
        preview(blocks, os.path.join(d, "castle_cutaway.png"), cut=(2, (KEEP[1] + KEEP[3]) // 2 - mn[2]))
        print("previews in", d)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
