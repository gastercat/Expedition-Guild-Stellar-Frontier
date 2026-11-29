#!/usr/bin/env python3
"""Generate the Expedition Guild headquarters castle as a Create schematic.

Output: schematics/eg_guild_hq.nbt, a gzipped vanilla structure NBT, which is
what Create's Schematic Table and Schematicannon read. The design follows
docs/design/BUILD_STYLE.md (sections 10 and 11 are the castle rules).

Usage (from the repo root):
    python3 scripts/build_hq.py                     # write the schematic and run checks
    python3 scripts/build_hq.py --preview out_dir   # also write preview PNGs

Coordinates: x = west to east, y = up, z = north to south. The gate faces
south (+z). y = 0 is the ground course; the courtyard surface is y = 0.
"""
import gzip
import os
import random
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

# ------------------------------------------------------------ block helpers

W = {}  # {(x, y, z): (name, props)}
rng = random.Random(20261129)


def put(x, y, z, name, **props):
    W[(x, y, z)] = (name if ":" in name else "minecraft:" + name, props)


def air(x, y, z):
    W.pop((x, y, z), None)


def box(x0, y0, z0, x1, y1, z1, fn):
    """Call fn(x, y, z) for every position in the inclusive box."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                fn(x, y, z)


def fill(x0, y0, z0, x1, y1, z1, name, **props):
    box(x0, y0, z0, x1, y1, z1, lambda x, y, z: put(x, y, z, name, **props))


def clear(x0, y0, z0, x1, y1, z1):
    box(x0, y0, z0, x1, y1, z1, air)


def stairs(x, y, z, name, facing, half="bottom"):
    put(x, y, z, name, facing=facing, half=half, shape="straight", waterlogged="false")


def slab(x, y, z, name, kind="bottom"):
    put(x, y, z, name, type=kind, waterlogged="false")


def masonry(x, y, z):
    """Stone texture: rough base, then stone bricks with about 10% cracked and mossy."""
    r = rng.random()
    if y <= 2:
        put(x, y, z, "mossy_cobblestone" if r < 0.3 else "cobblestone")
    elif r < 0.06:
        put(x, y, z, "cracked_stone_bricks")
    elif r < 0.12 if y < 6 else r < 0.08:
        put(x, y, z, "mossy_stone_bricks")
    else:
        put(x, y, z, "stone_bricks")


OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}

# ------------------------------------------------------------------ design

S = 33              # curtain wall square: x, z in 0..32
T = 3               # wall thickness
WALK = 7            # wall top block; players walk at y = 8
TOWER = 7           # corner tower footprint
TOWER_TOP = 12      # tower platform block
GATE_X = S // 2     # 16, gate centre
KEEP = (9, 6, 23, 16)   # keep x0, z0, x1, z1 (15 x 11)
KEEP_F2 = 6         # keep second floor block
KEEP_TOP = 11       # keep wall top / roof start
NEXUS = (GATE_X, 0, 24)


def crenellate(cells, y, outward):
    """Parapet ring at y and merlons at y + 1 on every other cell.

    cells: list of (x, z) along the outer edge, in walking order.
    """
    for i, (x, z) in enumerate(cells):
        masonry(x, y, z)
        if i % 2 == 0:
            masonry(x, y + 1, z)


def ring(x0, z0, x1, z1):
    """Perimeter cells of a rectangle, in order."""
    cells = [(x, z0) for x in range(x0, x1 + 1)]
    cells += [(x1, z) for z in range(z0 + 1, z1 + 1)]
    cells += [(x, z1) for x in range(x1 - 1, x0 - 1, -1)]
    cells += [(x0, z) for z in range(z1 - 1, z0, -1)]
    return cells


def curtain_walls():
    # foundation course one block wider than the walls
    for x, z in ring(-1, -1, S, S):
        put(x, 0, z, "mossy_cobblestone" if rng.random() < 0.3 else "cobblestone")
    for x in range(S):
        for z in range(S):
            if x < T or z < T or x >= S - T or z >= S - T:
                for y in range(0, WALK + 1):
                    masonry(x, y, z)
    # walkway surface and the parapet on the outer edge
    crenellate(ring(0, 0, S - 1, S - 1), WALK + 1, True)
    # inner edge: a low rail of stone brick walls keeps people off the courtyard drop
    for x, z in ring(T - 1, T - 1, S - T, S - T):
        put(x, WALK + 1, z, "stone_brick_wall")


def tower(cx, cz):
    """Square corner tower centred on (cx, cz), hollow, with an overhanging top."""
    h = TOWER // 2
    x0, z0, x1, z1 = cx - h, cz - h, cx + h, cz + h
    clear(x0, 1, z0, x1, TOWER_TOP + 3, z1)
    for x, z in ring(x0, z0, x1, z1):
        for y in range(0, TOWER_TOP + 1):
            masonry(x, y, z)
    fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "cobblestone")
    # floors: one level with the wall walk, one at the top platform
    fill(x0 + 1, WALK, z0 + 1, x1 - 1, WALK, z1 - 1, "spruce_planks")
    fill(x0 + 1, TOWER_TOP, z0 + 1, x1 - 1, TOWER_TOP, z1 - 1, "stone_bricks")
    # ladder up the inside of the north wall to the top platform
    for y in range(WALK + 1, TOWER_TOP + 1):
        put(cx, y, z0 + 1, "ladder", facing="south", waterlogged="false")
    air(cx, WALK, z0 + 1)
    for y in range(1, WALK + 1):
        put(cx, y, z0 + 1, "ladder", facing="south", waterlogged="false")
    air(cx, TOWER_TOP, z0 + 1)
    put(cx, TOWER_TOP, z0 + 1, "ladder", facing="south", waterlogged="false")
    # corbels and an overhanging crenellated top
    for x, z in ring(x0, z0, x1, z1):
        if x in (x0, x1) and z in (z0, z1):
            continue
        facing = "south" if z == z0 else "north" if z == z1 else "east" if x == x0 else "west"
        ox = -1 if x == x0 else 1 if x == x1 else 0
        oz = -1 if z == z0 else 1 if z == z1 else 0
        stairs(x + ox, TOWER_TOP - 1, z + oz, "stone_brick_stairs", facing, "top")
    for x, z in ring(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
        masonry(x, TOWER_TOP, z)
    crenellate(ring(x0 - 1, z0 - 1, x1 + 1, z1 + 1), TOWER_TOP + 1, True)
    # arrow slits in the middle of each face, low and high
    for y in (3, 4, 9, 10):
        for x, z in ((cx, z0), (cx, z1), (x0, cz), (x1, cz)):
            if (x, z) == (cx, z0) and y >= WALK:
                continue  # ladder wall
            air(x, y, z)
    # doors from the wall walk into the tower
    for x, z in ((cx, z1), (x1, cz), (cx, z0), (x0, cz)):
        if 0 < x < S - 1 and 0 < z < S - 1:
            air(x, WALK + 1, z)
            air(x, WALK + 2, z)


def gatehouse():
    gx = GATE_X
    top = TOWER_TOP + 2   # taller than the corner towers so the gate is the focal point
    # two flanking towers, 5 wide, standing 2 blocks proud of the wall
    for tx in (gx - 4, gx + 4):
        x0, x1, z0, z1 = tx - 2, tx + 2, S - 3, S + 1
        clear(x0, 1, z0, x1, top + 3, z1)
        for x, z in ring(x0, z0, x1, z1):
            for y in range(0, top + 1):
                masonry(x, y, z)
        fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "cobblestone")
        fill(x0 + 1, WALK, z0 + 1, x1 - 1, WALK, z1 - 1, "spruce_planks")
        fill(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1, "stone_bricks")
        # corbelled, overhanging crenellated top like the corner towers
        for x, z in ring(x0, z0, x1, z1):
            if x in (x0, x1) and z in (z0, z1):
                continue
            facing = "south" if z == z0 else "north" if z == z1 else "east" if x == x0 else "west"
            ox = -1 if x == x0 else 1 if x == x1 else 0
            oz = -1 if z == z0 else 1 if z == z1 else 0
            stairs(x + ox, top - 1, z + oz, "stone_brick_stairs", facing, "top")
        for x, z in ring(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
            masonry(x, top, z)
        crenellate(ring(x0 - 1, z0 - 1, x1 + 1, z1 + 1), top + 1, True)
        for y in (3, 4, 10, 11):
            air(tx, y, z1)
        air(tx, WALK + 1, z0)
        air(tx, WALK + 2, z0)
        for y in range(WALK + 1, top + 1):
            put(tx, y, z0 + 1, "ladder", facing="south", waterlogged="false")
        air(tx, top, z0 + 1)
        put(tx, top, z0 + 1, "ladder", facing="south", waterlogged="false")
    # wall section above the gate between the towers
    for x in range(gx - 1, gx + 2):
        for z in range(S - 3, S + 2):
            for y in range(0, WALK + 1):
                masonry(x, y, z)
        crenellate([(x, S + 1)], WALK + 1, True)
    crenellate([(gx - 1, S + 1), (gx, S + 1), (gx + 1, S + 1)], WALK + 1, True)
    # gate passage 3 wide, 5 tall, all the way through
    clear(gx - 1, 1, S - 3, gx + 1, 5, S + 1)
    fill(gx - 1, 0, S - 3, gx + 1, 0, S + 1, "stone_bricks")
    # raised portcullis at the top of the passage and an arch lintel
    for x in range(gx - 1, gx + 2):
        put(x, 5, S, "iron_bars")
    stairs(gx - 1, 5, S + 1, "stone_brick_stairs", "east", "top")
    stairs(gx + 1, 5, S + 1, "stone_brick_stairs", "west", "top")
    # banners flanking the gate
    for x in (gx - 2, gx + 2):
        put(x, 6, S + 2, "blue_wall_banner", facing="south")


def keep():
    x0, z0, x1, z1 = KEEP
    door_x = (x0 + x1) // 2
    # walls
    for x, z in ring(x0, z0, x1, z1):
        for y in range(0, KEEP_TOP + 1):
            masonry(x, y, z)
    # corner quoins in polished andesite give the keep a crisp outline
    for x in (x0, x1):
        for z in (z0, z1):
            for y in range(3, KEEP_TOP + 1):
                put(x, y, z, "polished_andesite")
    # floors
    fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "spruce_planks")
    fill(x0 + 1, KEEP_F2, z0 + 1, x1 - 1, KEEP_F2, z1 - 1, "spruce_planks")
    # windows in the wall plane, two tall, one every 3 blocks, with stone sills outside
    for y_lo in (2, KEEP_F2 + 2):
        for x in range(x0 + 2, x1 - 1, 3):
            for z, out in ((z0, -1), (z1, 1)):
                if z == z1 and abs(x - door_x) <= 1 and y_lo == 2:
                    continue
                for y in (y_lo, y_lo + 1):
                    put(x, y, z, "glass_pane")
                slab(x, y_lo - 1, z + out, "stone_brick_slab", "top")
        for z in range(z0 + 3, z1 - 1, 4):
            for x, out in ((x0, -1), (x1, 1)):
                for y in (y_lo, y_lo + 1):
                    put(x, y, z, "glass_pane")
    # front door with steps and an arch
    for y in (1, 2):
        air(door_x, y, z1)
    put(door_x, 1, z1, "spruce_door", facing="north", half="lower", hinge="left", open="false", powered="false")
    put(door_x, 2, z1, "spruce_door", facing="north", half="upper", hinge="left", open="false", powered="false")
    stairs(door_x - 1, 3, z1 + 1, "stone_brick_stairs", "east", "top")
    stairs(door_x + 1, 3, z1 + 1, "stone_brick_stairs", "west", "top")
    put(door_x, 3, z1 + 1, "stone_bricks")
    for x in (door_x - 2, door_x + 2):
        put(x, 4, z1 + 1, "blue_wall_banner", facing="south")
    # gabled roof along x, with a 1-block overhang all round
    zf, zb = z1 + 1, z0 - 1
    ridge_z = (z0 + z1) // 2
    half = zf - ridge_z
    for k in range(half):
        y = KEEP_TOP + 1 + k
        for x in range(x0 - 1, x1 + 2):
            stairs(x, y, zf - k, "deepslate_tile_stairs", "north")
            stairs(x, y, zb + k, "deepslate_tile_stairs", "south")
    for x in range(x0 - 1, x1 + 2):
        stairs(x, KEEP_TOP, zf, "deepslate_tile_stairs", "south", "top")
        stairs(x, KEEP_TOP, zb, "deepslate_tile_stairs", "north", "top")
        put(x, KEEP_TOP + half, ridge_z, "deepslate_tiles")
        slab(x, KEEP_TOP + half + 1, ridge_z, "deepslate_tile_slab")
    # gable ends in stone, filling every cell under the roof
    for gx in (x0, x1):
        for k in range(half):
            y = KEEP_TOP + 1 + k
            for z in range(zb + k + 1, zf - k):
                masonry(gx, y, z)
        put(gx, KEEP_TOP + 3, ridge_z, "glass_pane")
        put(gx, KEEP_TOP + 4, ridge_z, "glass_pane")
    # staircase to the second floor along the west wall, rising north;
    # it must reach the floor block layer (see BUILD_STYLE 11)
    sx = x0 + 1
    for i in range(KEEP_F2):
        y = 1 + i
        z = z1 - 2 - i
        stairs(sx, y, z, "spruce_stairs", "north")
        stairs(sx + 1, y, z, "spruce_stairs", "north")
        for yy in range(y + 1, y + 4):
            if yy >= KEEP_F2:
                air(sx, yy, z)
                air(sx + 1, yy, z)
    # interior: guild counter, notice lectern, storage, lighting
    for x in range(door_x - 3, door_x + 4):
        put(x, 1, z0 + 3, "spruce_planks")
        slab(x, 2, z0 + 3, "spruce_slab")
    put(door_x, 1, z0 + 5, "lectern", facing="south", has_book="false", powered="false")
    for z in range(z0 + 1, z1 - 1, 2):
        put(x1 - 1, 1, z, "barrel", facing="west", open="false")
        put(x1 - 1, 1, z + 1, "chest", facing="west", type="single", waterlogged="false")
    for x in range(x0 + 4, x1 - 2, 4):
        put(x, KEEP_F2 - 1, ridge_z, "chain", axis="y", waterlogged="false")
        put(x, KEEP_F2 - 2, ridge_z, "lantern", hanging="true", waterlogged="false")
    # upstairs: hanging lanterns from the roof underside need a block above, so use floor lanterns on posts
    for x in range(x0 + 4, x1 - 2, 4):
        put(x, KEEP_F2 + 1, ridge_z, "spruce_fence")
        put(x, KEEP_F2 + 2, ridge_z, "lantern", hanging="false", waterlogged="false")


def stair_to_walk(xs, z, facing):
    """Courtyard stair against the inner face of a wall up to the wall walk."""
    for i, x in enumerate(xs):
        y = 1 + i
        stairs(x, y, z, "stone_brick_stairs", facing)
        for yy in range(0, y):
            masonry(x, yy, z)
    # opening in the inner rail where the stair arrives
    air(xs[-1], WALK + 1, z - 1 if z < S // 2 else z + 1)


def courtyard():
    # ground: packed gravel with a stone brick road from gate to keep
    for x in range(T, S - T):
        for z in range(T, S - T):
            if (x, 0, z) not in W:
                put(x, 0, z, "gravel" if rng.random() < 0.5 else "coarse_dirt")
    for z in range(KEEP[3] + 1, S - T):
        for x in range(GATE_X - 1, GATE_X + 2):
            put(x, 0, z, "stone_bricks" if rng.random() > 0.15 else "cracked_stone_bricks")
    # Nexus plaza: chiseled ring around the spot where the guild places the Nexus
    nx, _, nz = NEXUS
    for x in range(nx - 2, nx + 3):
        for z in range(nz - 2, nz + 3):
            edge = abs(x - nx) == 2 or abs(z - nz) == 2
            put(x, 0, z, "chiseled_stone_bricks" if edge else "polished_andesite")
    # lantern posts along the road
    for z in (KEEP[3] + 3, nz + 4):
        for x in (GATE_X - 3, GATE_X + 3):
            put(x, 1, z, "spruce_fence")
            put(x, 2, z, "lantern", hanging="false", waterlogged="false")
    # stairs up to the wall walk inside the front wall, both sides of the gate
    stair_to_walk(list(range(GATE_X - 6, GATE_X - 6 - WALK, -1)), S - T - 1, "west")
    stair_to_walk(list(range(GATE_X + 6, GATE_X + 6 + WALK)), S - T - 1, "east")


# ------------------------------------------------- connection post-processing

PARTIAL = ("stairs", "slab", "pane", "bars", "fence", "door", "trapdoor", "lantern", "chain",
           "banner", "lectern", "chest", "barrel", "ladder", "_wall")


def is_full(pos):
    b = W.get(pos)
    return b is not None and not any(p in b[0] for p in PARTIAL)


DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}


def connect():
    """Glass panes, iron bars, fences and walls take their shape from neighbours."""
    for (x, y, z), (name, _) in list(W.items()):
        kind = ("pane" if name.endswith(("glass_pane", "iron_bars")) else
                "fence" if name.endswith("_fence") else
                "wall" if name.endswith("_wall") else None)
        if not kind:
            continue
        props = {"waterlogged": "false"}
        for d, (dx, dz) in DIRS.items():
            n = W.get((x + dx, y, z + dz))
            same = n is not None and (
                (kind == "pane" and n[0].endswith(("glass_pane", "iron_bars"))) or
                (kind == "fence" and n[0].endswith("_fence")) or
                (kind == "wall" and n[0].endswith("_wall")))
            linked = same or is_full((x + dx, y, z + dz))
            if kind == "wall":
                props[d] = "low" if linked else "none"
            else:
                props[d] = "true" if linked else "false"
        if kind == "wall":
            props["up"] = "true"
        W[(x, y, z)] = (name, props)


# --------------------------------------------------------------- checks

def check():
    """Catch the first version's mistakes automatically (BUILD_STYLE section 11)."""
    problems = []
    x0, z0, x1, z1 = KEEP
    # 1. every column inside the keep has a roof above the top floor
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not any(W.get((x, y, z)) for y in range(KEEP_TOP, KEEP_TOP + 12)):
                problems.append(f"keep roof hole at x={x} z={z}")
    # 2. the keep staircase reaches the second floor block layer
    top_step = W.get((x0 + 1, KEEP_F2, z1 - 2 - (KEEP_F2 - 1)))
    if not top_step or "stairs" not in top_step[0]:
        problems.append("keep staircase does not reach the second floor")
    # 3. glass panes and bars sit in a wall plane: at least two opposite sides connect
    for (x, y, z), (name, props) in W.items():
        if name.endswith(("glass_pane", "iron_bars")):
            ns = props["north"] == "true" and props["south"] == "true"
            ew = props["east"] == "true" and props["west"] == "true"
            if not (ns or ew):
                problems.append(f"floating pane at {x},{y},{z}")
    # 4. the Nexus plaza is open to the sky
    nx, _, nz = NEXUS
    if any(W.get((nx, y, nz)) for y in range(1, 30)):
        problems.append("Nexus spot is covered")
    return problems


def build():
    W.clear()
    curtain_walls()
    h = TOWER // 2
    for cx in (h - 1, S - h):
        for cz in (h - 1, S - h):
            tower(cx, cz)
    gatehouse()
    keep()
    courtyard()
    connect()
    problems = check()
    mn = [min(p[i] for p in W) for i in range(3)]
    shifted = {(x - mn[0], y - mn[1], z - mn[2]): v for (x, y, z), v in W.items()}
    return shifted, problems, mn


# --------------------------------------------------------------- preview

COLORS = {
    "cobblestone": (122, 122, 122), "mossy_cobblestone": (104, 122, 92), "andesite": (136, 136, 134),
    "stone_bricks": (124, 121, 118), "cracked_stone_bricks": (112, 109, 106), "mossy_stone_bricks": (106, 118, 96),
    "stone_brick_stairs": (118, 115, 112), "stone_brick_slab": (124, 121, 118), "stone_brick_wall": (120, 117, 114),
    "chiseled_stone_bricks": (130, 127, 124), "polished_andesite": (146, 148, 146),
    "spruce_log": (74, 54, 34), "spruce_planks": (114, 84, 48), "spruce_stairs": (104, 76, 44),
    "spruce_slab": (114, 84, 48), "spruce_door": (100, 74, 44), "spruce_fence": (104, 76, 44),
    "glass_pane": (170, 210, 230), "iron_bars": (90, 92, 96), "ladder": (150, 112, 64),
    "deepslate_tile_stairs": (54, 54, 58), "deepslate_tiles": (58, 58, 62), "deepslate_tile_slab": (60, 60, 64),
    "lantern": (230, 180, 80), "chain": (60, 64, 72), "barrel": (120, 86, 50), "chest": (150, 108, 50),
    "lectern": (150, 116, 70), "blue_wall_banner": (50, 80, 170), "gravel": (128, 122, 118),
    "coarse_dirt": (112, 84, 60),
}


def preview(blocks, path, flip=False, cut=None, s=8):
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
    blocks, problems, mn = build()
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "schematics", "eg_guild_hq.nbt")
    size, n, p = write_structure(out, blocks)
    print(f"wrote {os.path.normpath(out)}: size {size}, {n} blocks, {p} palette entries")
    for line in problems:
        print("CHECK:", line)
    print("checks:", "OK" if not problems else f"{len(problems)} problem(s)")
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        os.makedirs(d, exist_ok=True)
        preview(blocks, os.path.join(d, "castle_front_left.png"))
        preview(blocks, os.path.join(d, "castle_front_right.png"), flip=True)
        keep_mid = (KEEP[1] + KEEP[3]) // 2 - mn[2]
        preview(blocks, os.path.join(d, "castle_cutaway.png"), cut=(2, keep_mid), s=10)
        print("previews in", d)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
