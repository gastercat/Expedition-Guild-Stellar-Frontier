#!/usr/bin/env python3
"""Generate the Expedition Guild headquarters (white fairy-tale castle) as a Create schematic.

Output: schematics/eg_guild_hq.nbt, a gzipped vanilla structure NBT, which is
what Create's Schematic Table and Schematicannon read. The design follows
docs/design/BUILD_STYLE.md (sections 10-12; section 12 is the taste target).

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
#
# White fairy-tale guild castle (BUILD_STYLE.md section 12):
# tall and slender, spires everywhere, one dominant central spire, layered
# near-white stone with grey trim, carved wall surfaces, birch wood.

S = 41              # curtain wall square: x, z in 0..40
T = 3               # wall thickness
WALK = 9            # wall top block; players walk at y = 10
GATE_X = S // 2     # 20
KEEP = (12, 13, 28, 23)          # keep x0, z0, x1, z1 (17 x 11), centred on GATE_X
KEEP_FLOORS = (0, 5, 10)         # floor block layers
KEEP_TOP = 15                    # keep wall top; the roof starts above
MAIN = (GATE_X, 9)               # main spire tower centre, behind the keep
NEXUS = (GATE_X, 0, 31)


def tone(x, y, z):
    """Layered near-white wall: mostly quartz bricks, some smooth quartz and calcite."""
    r = rng.random()
    put(x, y, z, "quartz_bricks" if r < 0.45 else "smooth_quartz" if r < 0.75 else "calcite")


def base(x, y, z):
    put(x, y, z, "polished_diorite" if rng.random() < 0.7 else "diorite")


def wall_block(x, y, z):
    """Grey plinth for the bottom two courses, white above."""
    (base if y <= 1 else tone)(x, y, z)


def band(x, y, z):
    put(x, y, z, "polished_diorite")


def outward(x, z, x0, z0, x1, z1):
    """Facing that points away from a rectangle's centre for an edge cell."""
    if z == z0:
        return "north", 0, -1
    if z == z1:
        return "south", 0, 1
    if x == x0:
        return "west", -1, 0
    return "east", 1, 0


def window(x, y_lo, z, facing, ox, oz, tall=2, shutters=False):
    """White glass in the wall plane with a stair hood, a slab sill and shutters."""
    for y in range(y_lo, y_lo + tall):
        put(x, y, z, "white_stained_glass")
    stairs(x + ox, y_lo + tall, z + oz, "diorite_stairs", OPP[facing], "top")
    slab(x + ox, y_lo - 1, z + oz, "smooth_quartz_slab", "top")
    # slim colonnettes either side of the window (or birch shutters if asked for)
    side = (1, 0) if oz else (0, 1)
    for sgn in (-1, 1):
        sx, sz = x + ox + sgn * side[0], z + oz + sgn * side[1]
        for y in range(y_lo, y_lo + tall):
            if (sx, y, sz) in W:
                continue
            if shutters:
                put(sx, y, sz, "birch_trapdoor", facing=facing, half="bottom", open="true",
                    powered="false", waterlogged="false")
            else:
                put(sx, y, sz, "diorite_wall")


def pyramid_spire(cx, cz, half, y0, needle=3, rise=3):
    """Tall square spire: each ring is `rise` layers of stairs (ribbed), hollow inside."""
    y = y0
    for h in range(half, 0, -1):
        for layer in range(rise):
            for x, z in ring(cx - h, cz - h, cx + h, cz + h):
                if x in (cx - h, cx + h) and z in (cz - h, cz + h):
                    if layer < rise - 1:
                        put(x, y, z, "polished_diorite")
                    else:
                        slab(x, y, z, "diorite_slab")
                    continue
                f, _, _ = outward(x, z, cx - h, cz - h, cx + h, cz + h)
                stairs(x, y, z, "smooth_quartz_stairs", OPP[f])
            if h == 1:
                put(cx, y, cz, "smooth_quartz")
            y += 1
    for i in range(needle):
        put(cx, y + i, cz, "quartz_pillar", axis="y")
    put(cx, y + needle, cz, "end_rod", facing="up")
    return y + needle


def pinnacle(x, y, z, h=2):
    for i in range(h):
        put(x, y + i, z, "diorite_wall")
    put(x, y + h, z, "end_rod", facing="up")


def ring(x0, z0, x1, z1):
    """Perimeter cells of a rectangle, in order."""
    cells = [(x, z0) for x in range(x0, x1 + 1)]
    cells += [(x1, z) for z in range(z0 + 1, z1 + 1)]
    cells += [(x, z1) for x in range(x1 - 1, x0 - 1, -1)]
    cells += [(x0, z) for z in range(z1 - 1, z0, -1)]
    return cells


def tower(cx, cz, half, top, spire_half, floors, windows_at, faces=("s", "w", "e")):
    """Square hollow tower with banded walls, carved windows, a corbelled parapet and a spire."""
    x0, z0, x1, z1 = cx - half, cz - half, cx + half, cz + half
    clear(x0, 1, z0, x1, top + 2, z1)
    for x, z in ring(x0, z0, x1, z1):
        for y in range(0, top + 1):
            wall_block(x, y, z)
        for y in range(5, top - 2, 5):
            band(x, y, z)
            if x in (x0, x1) and z in (z0, z1):
                continue
            f, ox, oz = outward(x, z, x0, z0, x1, z1)
            if (x + ox, y, z + oz) not in W:
                stairs(x + ox, y, z + oz, "diorite_stairs", OPP[f])
    for f in floors:
        fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, "birch_planks")
    # ladder on the inside of the north face, through every floor
    for y in range(1, top + 1):
        put(cx, y, z0 + 1, "ladder", facing="south", waterlogged="false")
    # carved windows on the faces that are not the ladder face
    face_cells = {"s": (cx, z1), "w": (x0, cz), "e": (x1, cz)}
    for y_lo in windows_at:
        for key in faces:
            x, z = face_cells[key]
            f, ox, oz = outward(x, z, x0, z0, x1, z1)
            window(x, y_lo, z, f, ox, oz)
    # a door onto the wall walk on every face that has a walk outside it
    for x, z in ((cx, z0), (cx, z1), (x0, cz), (x1, cz)):
        _, ox, oz = outward(x, z, x0, z0, x1, z1)
        nx, nz = x + ox, z + oz
        on_curtain = nx < T or nz < T or nx >= S - T or nz >= S - T
        if on_curtain and 0 <= nx < S and 0 <= nz < S and (nx, WALK, nz) in W:
            air(x, WALK + 1, z)
            air(x, WALK + 2, z)
            if W.get((nx, WALK + 1, nz), ("",))[0].endswith("diorite_wall"):
                air(nx, WALK + 1, nz)
    # corbels, an overhanging white parapet ring and a diorite wall railing
    for x, z in ring(x0, z0, x1, z1):
        if x in (x0, x1) and z in (z0, z1):
            continue
        f, ox, oz = outward(x, z, x0, z0, x1, z1)
        stairs(x + ox, top - 1, z + oz, "diorite_stairs", OPP[f], "top")
    for x, z in ring(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
        band(x, top, z)
    fill(x0, top, z0, x1, top, z1, "smooth_quartz")
    for i, (x, z) in enumerate(ring(x0 - 1, z0 - 1, x1 + 1, z1 + 1)):
        put(x, top + 1, z, "diorite_wall")
    for x in (x0 - 1, x1 + 1):
        for z in (z0 - 1, z1 + 1):
            pinnacle(x, top + 1, z, 2)
    return pyramid_spire(cx, cz, spire_half, top + 1)


def curtain_walls():
    for x, z in ring(-1, -1, S, S):
        base(x, 0, z)
    # hollow walls: outer face, inner face, floor and walkway, with a gallery inside
    for x in range(S):
        for z in range(S):
            d = min(x, z, S - 1 - x, S - 1 - z)   # distance from the outer face
            if d >= T:
                continue
            for y in range(0, WALK + 1):
                if d in (0, T - 1) or y in (0, WALK):
                    wall_block(x, y, z)
    for x, z in ring(0, 0, S - 1, S - 1):
        band(x, 5, z)
        if x in (0, S - 1) and z in (0, S - 1):
            continue
        f, ox, oz = outward(x, z, 0, 0, S - 1, S - 1)
        stairs(x + ox, 5, z + oz, "diorite_stairs", OPP[f])
    # buttresses every 6 blocks on the outer face, stepping back near the top
    for x, z in ring(0, 0, S - 1, S - 1):
        if (x + z) % 6 != 3 or (x in (0, S - 1) and z in (0, S - 1)):
            continue
        f, ox, oz = outward(x, z, 0, 0, S - 1, S - 1)
        for y in range(0, WALK - 2):
            wall_block(x + ox, y, z + oz)
        stairs(x + ox, WALK - 2, z + oz, "diorite_stairs", OPP[f])
    # machicolations: a continuous row of corbels under an overhanging parapet
    for x, z in ring(0, 0, S - 1, S - 1):
        if x in (0, S - 1) and z in (0, S - 1):
            continue
        f, ox, oz = outward(x, z, 0, 0, S - 1, S - 1)
        stairs(x + ox, WALK - 1, z + oz, "diorite_stairs", OPP[f], "top")
        band(x + ox, WALK, z + oz)
    for x, z in ring(-1, -1, S, S):  # fill the parapet base at the four corners
        if (x, WALK, z) not in W:
            band(x, WALK, z)
    for i, (x, z) in enumerate(ring(-1, -1, S, S)):
        tone(x, WALK + 1, z)
        if i % 2 == 0:
            put(x, WALK + 2, z, "diorite_wall")
    for x, z in ring(T - 1, T - 1, S - T, S - T):
        put(x, WALK + 1, z, "diorite_wall")


def gatehouse():
    gx = GATE_X
    tips = []
    for tx in (gx - 4, gx + 4):
        tips.append(tower(tx, S - 1, 2, 22, 2, floors=(WALK,), windows_at=(13, 18)))
    for x in range(gx - 1, gx + 2):
        for z in range(S - 3, S + 1):
            for y in range(0, WALK + 1):
                wall_block(x, y, z)
        tone(x, WALK + 1, S)
        put(x, WALK + 2, S, "diorite_wall")
    # pointed arch passage 3 wide, 6 tall
    clear(gx - 1, 1, S - 3, gx + 1, 5, S)
    for x in range(gx - 1, gx + 2):
        for z in range(S - 3, S + 1):
            band(x, 0, z)
    for z in (S - 3, S):
        stairs(gx - 1, 5, z, "diorite_stairs", "east", "top")
        stairs(gx + 1, 5, z, "diorite_stairs", "west", "top")
        air(gx, 5, z)
    for x in range(gx - 1, gx + 2):
        put(x, 4, S - 1, "iron_bars")
    for x in (gx - 2, gx + 2):
        put(x, 7, S + 2, "white_wall_banner", facing="south")
    return tips


def keep():
    x0, z0, x1, z1 = KEEP
    door_x = (x0 + x1) // 2
    for x, z in ring(x0, z0, x1, z1):
        for y in range(0, KEEP_TOP + 1):
            wall_block(x, y, z)
        for f in KEEP_FLOORS[1:]:
            band(x, f, z)
    # quartz pilasters at the corners and between window bays, capped with stairs
    for x, z in ring(x0, z0, x1, z1):
        corner = x in (x0, x1) and z in (z0, z1)
        bay = (z in (z0, z1) and (x - x0) % 4 == 0) or (x in (x0, x1) and (z - z0) % 5 == 0)
        if not (corner or bay) or (z == z1 and abs(x - door_x) <= 3) or (z == z0 and abs(x - MAIN[0]) <= 4):
            continue
        f, ox, oz = outward(x, z, x0, z0, x1, z1)
        if corner:
            for y in range(2, KEEP_TOP + 1):
                put(x, y, z, "quartz_pillar", axis="y")
            continue
        for y in range(2, KEEP_TOP):
            put(x + ox, y, z + oz, "quartz_pillar", axis="y")
        stairs(x + ox, KEEP_TOP, z + oz, "diorite_stairs", OPP[f])
    for f in KEEP_FLOORS[1:]:
        for x, z in ring(x0, z0, x1, z1):
            if x in (x0, x1) and z in (z0, z1):
                continue
            fc, ox, oz = outward(x, z, x0, z0, x1, z1)
            if (x + ox, f, z + oz) not in W:
                stairs(x + ox, f, z + oz, "diorite_stairs", OPP[fc])
    for f in KEEP_FLOORS:
        fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, "birch_planks")
    # carved windows between the pilasters on every floor
    for f in KEEP_FLOORS:
        for x in range(x0 + 2, x1 - 1, 4):
            for z in (z0, z1):
                if z == z1 and f == 0 and abs(x - door_x) <= 2:
                    continue
                if z == z0 and abs(x - MAIN[0]) <= 3:
                    continue
                fc, ox, oz = outward(x, z, x0, z0, x1, z1)
                window(x, f + 2, z, fc, ox, oz)
        for z in range(z0 + 2, z1 - 1, 5):
            for x in (x0, x1):
                fc, ox, oz = outward(x, z, x0, z0, x1, z1)
                window(x, f + 2, z, fc, ox, oz)
    # grand door: centred birch door with glass side lights under a pointed arch, banners either side
    for y in (1, 2):
        air(door_x, y, z1)
    put(door_x, 1, z1, "birch_door", facing="north", half="lower", hinge="left", open="false", powered="false")
    put(door_x, 2, z1, "birch_door", facing="north", half="upper", hinge="left", open="false", powered="false")
    put(door_x, 3, z1, "white_stained_glass")
    for x in (door_x - 1, door_x + 1):
        for y in (1, 2, 3):
            put(x, y, z1, "white_stained_glass")
    stairs(door_x - 1, 4, z1 + 1, "diorite_stairs", "east", "top")
    stairs(door_x + 1, 4, z1 + 1, "diorite_stairs", "west", "top")
    band(door_x, 4, z1 + 1)
    pinnacle(door_x, 5, z1 + 1, 1)
    for x in (door_x - 3, door_x + 3):
        put(x, 4, z1 + 1, "white_wall_banner", facing="south")
    for x in range(door_x - 1, door_x + 2):
        stairs(x, 0, z1 + 1, "diorite_stairs", "north")
    # steep 2:1 roof along x, white with a grey ridge
    zf, zb = z1 + 1, z0 - 1
    ridge_z = (z0 + z1) // 2
    half = zf - ridge_z
    y = KEEP_TOP
    for k in range(half):
        for x in range(x0 - 1, x1 + 2):
            for dy in (1, 2):
                stairs(x, y + 2 * k + dy, zf - k, "smooth_quartz_stairs", "north")
                stairs(x, y + 2 * k + dy, zb + k, "smooth_quartz_stairs", "south")
    ridge_y = y + 2 * half + 1
    for x in range(x0 - 1, x1 + 2):
        put(x, ridge_y - 1, ridge_z, "smooth_quartz")
        put(x, ridge_y, ridge_z, "polished_diorite")
        slab(x, ridge_y + 1, ridge_z, "diorite_slab")
        stairs(x, y, zf, "diorite_stairs", "south", "top")
        stairs(x, y, zb, "diorite_stairs", "north", "top")
    # gable ends: white infill under the roof, a rose window, a pinnacle on the apex
    for gx in (x0, x1):
        for k in range(half):
            for yy in (y + 2 * k + 1, y + 2 * k + 2):
                for z in range(zb + k + 1, zf - k):
                    tone(gx, yy, z)
        for yy in (y + 4, y + 5):
            put(gx, yy, ridge_z, "white_stained_glass")
        pinnacle(gx, ridge_y + 1, ridge_z, 2)
    # corner turrets: 3x3 pinnacle towers with small spires, rising above the eaves
    for cx in (x0, x1):
        for cz in (z0, z1):
            for xx in range(cx - 1, cx + 2):
                for zz in range(cz - 1, cz + 2):
                    for yy in range(KEEP_TOP - 4, KEEP_TOP + 6):
                        tone(xx, yy, zz)
            for xx, zz in ring(cx - 1, cz - 1, cx + 1, cz + 1):
                band(xx, KEEP_TOP + 5, zz)
            pyramid_spire(cx, cz, 1, KEEP_TOP + 6, needle=2)
    # interior: staircases along the west wall between every pair of floors
    sx = x0 + 1
    for lo, hi in zip(KEEP_FLOORS, KEEP_FLOORS[1:]):
        steps = hi - lo
        for i in range(steps):
            yy = lo + 1 + i
            zz = z1 - 2 - i
            stairs(sx, yy, zz, "birch_stairs", "north")
            stairs(sx + 1, yy, zz, "birch_stairs", "north")
            # headroom: clear the upper floor above the steps where a player's head would hit it
            for h in (yy + 1, yy + 2):
                if h == hi:
                    air(sx, h, zz)
                    air(sx + 1, h, zz)
    # guild hall furniture and lighting
    for x in range(door_x - 3, door_x + 5):
        put(x, 1, z0 + 3, "birch_planks")
        slab(x, 2, z0 + 3, "smooth_quartz_slab")
    put(door_x, 1, z0 + 5, "lectern", facing="south", has_book="false", powered="false")
    for z in range(z0 + 1, z1 - 1, 2):
        put(x1 - 1, 1, z, "barrel", facing="west", open="false")
        put(x1 - 1, 1, z + 1, "chest", facing="west", type="single", waterlogged="false")
    for f, ceil in zip(KEEP_FLOORS, KEEP_FLOORS[1:] + (KEEP_TOP,)):
        for x in range(x0 + 4, x1 - 2, 4):
            put(x, ceil - 1, ridge_z, "chain", axis="y", waterlogged="false")
            put(x, ceil - 2, ridge_z, "lantern", hanging="true", waterlogged="false")


def main_spire():
    """The tallest tower: 7x7 to 30, a 5x5 belfry to 36, then the spire."""
    cx, cz = MAIN
    tower(cx, cz, 3, 33, 3, floors=(WALK, 21), windows_at=(4, 13, 24), faces=("w", "e"))
    # belfry tier on top of the platform, set in by one
    x0, z0, x1, z1 = cx - 2, cz - 2, cx + 2, cz + 2
    clear(x0, 34, z0, x1, 44, z1)
    for x, z in ring(x0, z0, x1, z1):
        for y in range(34, 41):
            tone(x, y, z)
    for y in (35, 36, 37, 38):
        for x, z in ((cx, z0), (cx, z1), (x0, cz), (x1, cz)):
            put(x, y, z, "white_stained_glass")
    for x, z in ring(x0, z0, x1, z1):
        band(x, 40, z)
    for x in (x0, x1):
        for z in (z0, z1):
            pinnacle(x, 41, z, 3)
    tip = pyramid_spire(cx, cz, 2, 41, needle=5)
    # doorway from the keep's back wall into the tower
    kx0, kz0, kx1, kz1 = KEEP
    for y in (1, 2):
        air(cx, y, cz + 3)
        air(cx, y, kz0)
    return tip


def courtyard():
    for x in range(T, S - T):
        for z in range(T, S - T):
            if (x, 0, z) not in W:
                r = rng.random()
                put(x, 0, z, "smooth_stone" if r < 0.5 else "polished_andesite" if r < 0.8 else "andesite")
    for z in range(KEEP[3] + 1, S - T):
        for x in range(GATE_X - 1, GATE_X + 3):
            put(x, 0, z, "polished_diorite")
    nx, _, nz = NEXUS
    for x in range(nx - 2, nx + 3):
        for z in range(nz - 2, nz + 3):
            edge = abs(x - nx) == 2 or abs(z - nz) == 2
            put(x, 0, z, "chiseled_quartz_block" if edge else "smooth_quartz")
    for z in (KEEP[3] + 3, nz + 4):
        for x in (GATE_X - 3, GATE_X + 4):
            put(x, 1, z, "birch_fence")
            put(x, 2, z, "lantern", hanging="false", waterlogged="false")
    # stairs up to the wall walk inside the front wall, both sides of the gate
    for xs, facing in ((range(GATE_X - 6, GATE_X - 6 - WALK, -1), "west"),
                       (range(GATE_X + 6, GATE_X + 6 + WALK), "east")):
        xs = list(xs)
        for i, x in enumerate(xs):
            stairs(x, 1 + i, S - T - 1, "smooth_quartz_stairs", facing)
            base(x, 0, S - T - 1)
            for yy in range(1, 1 + i):
                tone(x, yy, S - T - 1)
        air(xs[-1], WALK + 1, S - T)


def corner_towers():
    tips = []
    for cx in (2, S - 3):
        for cz in (2, S - 3):
            tips.append(tower(cx, cz, 3, 15, 2, floors=(WALK,), windows_at=(3, 12)))
    return tips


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

SHAPE = ("stairs", "slab", "_wall", "trapdoor", "button", "fence", "pane", "bars", "end_rod",
         "chain", "lantern", "torch", "banner", "ladder", "door")

TARGETS = {  # BUILD_STYLE.md section 12
    "height_over_width": (">=", 0.9),
    "skyline_sd": (">=", 8.0),
    "shape_block_ratio": (">=", 0.25),
    "top3_share": ("<=", 0.65),
}


def taste(blocks):
    """The four metrics measured on the Project Maintainer's White Castle."""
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
    return {
        "height_over_width": round(size[1] / max(size[0], size[2]), 2),
        "skyline_sd": round(statistics.pstdev(top.values()), 1),
        "shape_block_ratio": round(sum(1 for n in names if any(k in n for k in SHAPE)) / len(names), 2),
        "top3_share": round(sum(k for _, k in counts.most_common(3)) / len(names), 2),
    }


def check(blocks):
    """Functional checks (BUILD_STYLE section 11) plus the taste targets (section 12)."""
    problems = []
    x0, z0, x1, z1 = KEEP
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not any(W.get((x, y, z)) for y in range(KEEP_TOP, KEEP_TOP + 30)):
                problems.append(f"keep roof hole at x={x} z={z}")
    for lo, hi in zip(KEEP_FLOORS, KEEP_FLOORS[1:]):
        step = W.get((x0 + 1, hi, z1 - 2 - (hi - lo - 1)))
        if not step or "stairs" not in step[0]:
            problems.append(f"keep staircase from y={lo} does not reach the floor at y={hi}")
    for (x, y, z), (name, props) in W.items():
        if name.endswith(("glass_pane", "iron_bars")):
            if not ((props["north"] == props["south"] == "true") or (props["east"] == props["west"] == "true")):
                problems.append(f"floating pane at {x},{y},{z}")
    nx, _, nz = NEXUS
    if any(W.get((nx, y, nz)) for y in range(1, 60)):
        problems.append("Nexus spot is covered")
    metrics = taste(blocks)
    for k, (op, target) in TARGETS.items():
        ok = metrics[k] >= target if op == ">=" else metrics[k] <= target
        if not ok:
            problems.append(f"taste: {k} = {metrics[k]} (target {op} {target})")
    return problems, metrics


def build():
    W.clear()
    curtain_walls()
    corner_towers()
    gatehouse()
    keep()
    main_spire()
    courtyard()
    connect()
    mn = [min(p[i] for p in W) for i in range(3)]
    shifted = {(x - mn[0], y - mn[1], z - mn[2]): v for (x, y, z), v in W.items()}
    problems, metrics = check(shifted)
    return shifted, problems, mn, metrics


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
    "quartz_bricks": (234, 229, 221), "smooth_quartz": (236, 231, 223), "smooth_quartz_stairs": (236, 231, 223),
    "smooth_quartz_slab": (236, 231, 223), "calcite": (222, 223, 218), "polished_diorite": (196, 196, 198),
    "diorite": (188, 188, 190), "diorite_stairs": (188, 188, 190), "diorite_slab": (188, 188, 190),
    "diorite_wall": (182, 182, 184), "quartz_pillar": (236, 230, 222), "end_rod": (250, 250, 240),
    "white_stained_glass": (230, 236, 240), "birch_planks": (214, 200, 150), "birch_trapdoor": (210, 196, 146),
    "birch_door": (210, 196, 146), "birch_stairs": (214, 200, 150), "birch_fence": (214, 200, 150),
    "white_wall_banner": (245, 245, 245), "smooth_stone": (160, 160, 160), "chiseled_quartz_block": (232, 226, 218),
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
    blocks, problems, mn, metrics = build()
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "schematics", "eg_guild_hq.nbt")
    size, n, p = write_structure(out, blocks)
    print(f"wrote {os.path.normpath(out)}: size {size}, {n} blocks, {p} palette entries")
    print("taste:", ", ".join(f"{k}={v}" for k, v in metrics.items()))
    for line in problems:
        print("CHECK:", line)
    print("checks:", "OK" if not problems else f"{len(problems)} problem(s)")
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        os.makedirs(d, exist_ok=True)
        preview(blocks, os.path.join(d, "castle_front_left.png"), s=6)
        preview(blocks, os.path.join(d, "castle_front_right.png"), flip=True, s=6)
        keep_mid = (KEEP[1] + KEEP[3]) // 2 - mn[2]
        preview(blocks, os.path.join(d, "castle_cutaway.png"), cut=(2, keep_mid), s=7)
        print("previews in", d)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
