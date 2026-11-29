#!/usr/bin/env python3
"""Generate the Expedition Guild headquarters as a Create schematic.

Output: schematics/eg_guild_hq.nbt, a gzipped vanilla structure NBT, which is
what Create's Schematic Table and Schematicannon read. The design follows
docs/design/BUILD_STYLE.md.

Usage (from the repo root):
    python3 scripts/build_hq.py              # write the schematic
    python3 scripts/build_hq.py --preview out_dir   # also write isometric PNGs

Coordinates: x = width (west to east), y = up, z = depth. The front faces
south (+z). Origin y = 0 is the plinth that sits on the ground.
"""
import gzip
import os
import random
import struct
import sys

DATA_VERSION = 3465  # Minecraft 1.20.1

# ---------------------------------------------------------------- NBT writer

TAG_END, TAG_BYTE, TAG_INT, TAG_STRING, TAG_LIST, TAG_COMPOUND = 0, 1, 3, 8, 9, 10


class Int(int):
    pass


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
    """blocks: dict {(x, y, z): (name, props_dict)} with min corner at >= 0."""
    xs, ys, zs = zip(*blocks)
    mn = (min(xs), min(ys), min(zs))
    size = [max(xs) - mn[0] + 1, max(ys) - mn[1] + 1, max(zs) - mn[2] + 1]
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
        entries.append({"pos": [pos[0] - mn[0], pos[1] - mn[1], pos[2] - mn[2]],
                        "state": index[key]})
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

W = {}  # world: {(x, y, z): (name, props)}


def put(x, y, z, name, **props):
    W[(x, y, z)] = ("minecraft:" + name if ":" not in name else name, props)


def fill(x0, y0, z0, x1, y1, z1, name, **props):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                put(x, y, z, name, **props)


def clear(x0, y0, z0, x1, y1, z1):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                W.pop((x, y, z), None)


def stairs(x, y, z, name, facing, half="bottom"):
    put(x, y, z, name, facing=facing, half=half, shape="straight", waterlogged="false")


def log(x, y, z, name, axis="y"):
    put(x, y, z, name, axis=axis)


# ------------------------------------------------------------------ design

WIDTH = 21            # x 0..20, odd so the door sits in the middle
DEPTH = 13            # z 0..12 for the ground floor
G_TOP = 5             # ground floor walls y 1..5
F2 = 6                # second floor beam / floor level
U_TOP = 10            # upper walls y 7..10
PLATE = 11            # top plate
PILLARS_X = [0, 4, 8, 12, 16, 20]   # 5 bays of 3; the middle bay (9..11) is the entrance
DOOR_X = 10
FRONT, BACK = DEPTH - 1, 0          # ground floor wall lines
UF, UB = FRONT + 1, BACK - 1        # upper floor walls jetty out by 1

rng = random.Random(20261129)


def plinth():
    for x in range(-1, WIDTH + 1):
        for z in range(-1, DEPTH + 1):
            r = rng.random()
            name = "mossy_cobblestone" if r < 0.18 else "andesite" if r < 0.35 else "cobblestone"
            put(x, 0, z, name)
    # entrance steps
    for x in range(DOOR_X - 1, DOOR_X + 2):
        stairs(x, 0, DEPTH + 1, "stone_brick_stairs", "north")
    # interior floor
    fill(1, 0, 1, WIDTH - 2, 0, DEPTH - 2, "spruce_planks")


def ground_floor():
    # stone walls
    for y in range(1, G_TOP + 1):
        for x in range(WIDTH):
            for z in (BACK, FRONT):
                put(x, y, z, "stone_bricks")
        for z in range(DEPTH):
            for x in (0, WIDTH - 1):
                put(x, y, z, "stone_bricks")
    # timber only at the corners and around the entrance; the ground floor reads as stone
    for x in (0, WIDTH - 1):
        for z in (BACK, FRONT):
            for y in range(1, G_TOP + 1):
                log(x, y, z, "spruce_log")
    for x in (DOOR_X - 2, DOOR_X + 2):
        for y in range(1, G_TOP + 1):
            log(x, y, FRONT, "spruce_log")
    # windows: one per bay, recessed one block (glass on the inner face)
    for i in range(len(PILLARS_X) - 1):
        mid = PILLARS_X[i] + 2
        for z, inner in ((FRONT, FRONT - 1), (BACK, BACK + 1)):
            if z == FRONT and mid == DOOR_X:
                continue
            for y in (2, 3, 4):
                W.pop((mid, y, z), None)
                put(mid, y, inner, "glass_pane")
            put(mid, 1, z + (1 if z == FRONT else -1), "stone_brick_slab", type="bottom")
    for z in (3, 9):  # side windows
        for x, inner in ((0, 1), (WIDTH - 1, WIDTH - 2)):
            for y in (2, 3, 4):
                W.pop((x, y, z), None)
                put(inner, y, z, "glass_pane")
    # entrance: door, transom window, arch
    W.pop((DOOR_X, 1, FRONT), None)
    W.pop((DOOR_X, 2, FRONT), None)
    put(DOOR_X, 1, FRONT, "spruce_door", facing="north", half="lower", hinge="left", open="false", powered="false")
    put(DOOR_X, 2, FRONT, "spruce_door", facing="north", half="upper", hinge="left", open="false", powered="false")
    put(DOOR_X, 3, FRONT, "glass_pane")
    stairs(DOOR_X - 1, 4, FRONT, "spruce_stairs", "east", "top")
    stairs(DOOR_X + 1, 4, FRONT, "spruce_stairs", "west", "top")
    for x in (DOOR_X - 1, DOOR_X + 1):
        for y in (1, 2, 3):
            put(x, y, FRONT, "stone_bricks")


def second_floor():
    # floor beam ring and floor, jettied out front and back
    fill(0, F2, UB, WIDTH - 1, F2, UF, "spruce_planks")
    for x in range(WIDTH):
        log(x, F2, UB, "stripped_spruce_log", "x")
        log(x, F2, UF, "stripped_spruce_log", "x")
    for z in range(UB, UF + 1):
        log(0, F2, z, "stripped_spruce_log", "z")
        log(WIDTH - 1, F2, z, "stripped_spruce_log", "z")
    # jetty brackets under each front/back pillar
    for x in PILLARS_X:
        stairs(x, G_TOP, UF, "spruce_stairs", "north", "top")
        stairs(x, G_TOP, UB, "spruce_stairs", "south", "top")
    # white walls with timber frame
    for y in range(F2 + 1, U_TOP + 1):
        for x in range(WIDTH):
            put(x, y, UB, "calcite")
            put(x, y, UF, "calcite")
        for z in range(UB, UF + 1):
            put(0, y, z, "calcite")
            put(WIDTH - 1, y, z, "calcite")
        for x in PILLARS_X:
            log(x, y, UB, "spruce_log")
            log(x, y, UF, "spruce_log")
        for z in (UB, 6, UF):
            log(0, y, z, "spruce_log")
            log(WIDTH - 1, y, z, "spruce_log")
    # windows: two-tall, one per bay, recessed
    for i in range(len(PILLARS_X) - 1):
        mid = PILLARS_X[i] + 2
        for z, inner in ((UF, UF - 1), (UB, UB + 1)):
            for y in (8, 9):
                W.pop((mid, y, z), None)
                put(mid, y, inner, "glass_pane")
            # flower box under the window
            put(mid, 7, z + (1 if z == UF else -1), "spruce_trapdoor", facing="north" if z == UF else "south",
                half="top", open="false", powered="false", waterlogged="false")
    # top plate
    for x in range(WIDTH):
        log(x, PLATE, UB, "stripped_spruce_log", "x")
        log(x, PLATE, UF, "stripped_spruce_log", "x")
    for z in range(UB, UF + 1):
        log(0, PLATE, z, "stripped_spruce_log", "z")
        log(WIDTH - 1, PLATE, z, "stripped_spruce_log", "z")


RIDGE_Z = (UB + UF) // 2   # 6


def roof():
    z_front, z_back = UF + 1, UB - 1        # 1-block eave overhang
    half_span = z_front - RIDGE_Z            # 8
    for k in range(half_span):
        y = PLATE + k
        for x in range(-1, WIDTH + 1):
            stairs(x, y, z_front - k, "deepslate_tile_stairs", "north")
            stairs(x, y, z_back + k, "deepslate_tile_stairs", "south")
        # eave lip under the first course
        if k == 0:
            for x in range(-1, WIDTH + 1):
                stairs(x, y - 1, z_front, "deepslate_tile_stairs", "south", "top")
                stairs(x, y - 1, z_back, "deepslate_tile_stairs", "north", "top")
    ridge_y = PLATE + half_span
    for x in range(-1, WIDTH + 1):
        put(x, ridge_y - 1, RIDGE_Z, "deepslate_tiles")
        put(x, ridge_y, RIDGE_Z, "deepslate_tile_slab", type="bottom", waterlogged="false")
    # gable ends: white infill with a timber frame and a round window
    for gx in (0, WIDTH - 1):
        for k in range(1, half_span):
            y = PLATE + k
            for z in range(z_back + k + 1, z_front - k):
                put(gx, y, z, "calcite")
        for y in range(PLATE + 1, ridge_y - 1):
            log(gx, y, RIDGE_Z, "spruce_log")
        for y in (PLATE + 3, PLATE + 4):
            for z in (RIDGE_Z - 2, RIDGE_Z + 2):
                put(gx, y, z, "glass_pane")
    dormer()
    # chimney on the back slope, starting at a hearth inside
    cx, cz = 16, 1
    for y in range(1, ridge_y + 2):
        put(cx, y, cz, "cobblestone" if y > PLATE else "stone_bricks")
    put(cx, ridge_y + 2, cz, "campfire", facing="south", lit="true", signal_fire="false", waterlogged="false")
    put(cx, 1, cz + 1, "campfire", facing="south", lit="false", signal_fire="false", waterlogged="false")


def dormer():
    """Cross gable over the entrance bay: breaks the long roof and marks the door."""
    x0, x1 = DOOR_X - 2, DOOR_X + 2        # dormer walls
    z_front = UF + 1                        # same eave line as the main roof
    top = PLATE + 3                         # dormer ridge height
    z_back = z_front - (top - PLATE)        # where the main roof reaches the ridge height
    # dormer roof surface height per column: 1:1 slope up to the ridge at DOOR_X
    def surface(x):
        return PLATE + min(x - (x0 - 1), (x1 + 1) - x)

    # clear only the main roof blocks the dormer roof replaces (at or below its surface)
    for x in range(x0 - 1, x1 + 2):
        for z in range(z_back, z_front + 1):
            for y in range(PLATE - 1, surface(x) + 1):
                b = W.get((x, y, z))
                if b and "deepslate" in b[0]:
                    W.pop((x, y, z))
    # gable wall at the jetty line, with a window
    for k in range(1, 3):
        for x in range(x0 + k, x1 - k + 1):
            put(x, PLATE + k, UF, "calcite")
    for x in (x0, x1):
        for z in range(z_back, UF + 1):
            put(x, PLATE, z, "stripped_spruce_log", axis="z")
    put(DOOR_X, PLATE + 1, UF, "glass_pane")
    log(DOOR_X, PLATE + 2, UF, "spruce_log")
    # dormer roof slopes east and west, ridge along z
    for k in range(3):
        y = PLATE + k
        for z in range(z_back, z_front + 1):
            stairs(x0 - 1 + k, y, z, "deepslate_tile_stairs", "east")
            stairs(x1 + 1 - k, y, z, "deepslate_tile_stairs", "west")
    for z in range(z_back, z_front + 1):
        put(DOOR_X, top, z, "deepslate_tile_slab", type="bottom", waterlogged="false")
        put(DOOR_X, top - 1, z, "deepslate_tiles")
    # fill under the dormer roof so it is not hollow from below
    for z in range(z_back, UF):
        for x in range(x0 + 1, x1):
            for y in range(PLATE, top - 1):
                if (x, y, z) not in W:
                    put(x, y, z, "spruce_planks")


def interior():
    # staircase along the east wall, rising north
    for i in range(5):
        stairs(WIDTH - 3, 1 + i, FRONT - 2 - i, "spruce_stairs", "north")
        stairs(WIDTH - 2, 1 + i, FRONT - 2 - i, "spruce_stairs", "north")
    clear(WIDTH - 3, F2, FRONT - 6, WIDTH - 2, F2, FRONT - 2)
    # hall lighting: chains and lanterns hanging from the floor beams
    for x in (4, 10, 16):
        for z in (4, 8):
            put(x, G_TOP, z, "chain", axis="y", waterlogged="false")
            put(x, G_TOP - 1, z, "lantern", hanging="true", waterlogged="false")
    # upstairs lighting
    for x in (4, 10, 16):
        put(x, U_TOP, RIDGE_Z, "lantern", hanging="true", waterlogged="false")
    # guild counter and notice lectern
    for x in range(7, 14):
        put(x, 1, 3, "spruce_planks")
        put(x, 2, 3, "spruce_slab", type="bottom", waterlogged="false")
    put(10, 1, 5, "lectern", facing="south", has_book="false", powered="false")
    # storage along the west wall
    for z in range(2, 11, 2):
        put(1, 1, z, "barrel", facing="east", open="false")
        put(1, 1, z + 1, "chest", facing="east", type="single", waterlogged="false")
    put(2, 1, 2, "crafting_table")


def exterior_details():
    # lanterns under the jetty beside the door, banners on the door pillars
    for x in (DOOR_X - 1, DOOR_X + 1):
        put(x, G_TOP, UF, "lantern", hanging="true", waterlogged="false")
    for x in (DOOR_X - 2, DOOR_X + 2):
        put(x, 4, FRONT + 1, "blue_wall_banner", facing="south")


# ------------------------------------------------- connection post-processing

PARTIAL = ("stairs", "slab", "pane", "fence", "door", "trapdoor", "lantern", "chain", "banner",
           "campfire", "lectern", "chest", "barrel")


def is_full(pos):
    b = W.get(pos)
    return b is not None and not any(p in b[0] for p in PARTIAL)


def connect_panes():
    dirs = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0)}
    for pos, (name, props) in list(W.items()):
        if not name.endswith("glass_pane"):
            continue
        new = {"waterlogged": "false"}
        for d, (dx, dy, dz) in dirs.items():
            n = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
            nb = W.get(n)
            new[d] = "true" if (nb and nb[0].endswith("glass_pane")) or is_full(n) else "false"
        W[pos] = (name, new)


def build():
    W.clear()
    plinth()
    ground_floor()
    second_floor()
    roof()
    interior()
    exterior_details()
    connect_panes()
    # shift so the minimum corner is (0, 0, 0)
    mn = [min(p[i] for p in W) for i in range(3)]
    return {(x - mn[0], y - mn[1], z - mn[2]): v for (x, y, z), v in W.items()}


# --------------------------------------------------------------- preview

COLORS = {
    "cobblestone": (122, 122, 122), "mossy_cobblestone": (104, 122, 92), "andesite": (136, 136, 134),
    "stone_bricks": (124, 121, 118), "stone_brick_stairs": (118, 115, 112), "stone_brick_slab": (124, 121, 118),
    "spruce_log": (74, 54, 34), "stripped_spruce_log": (116, 88, 52), "spruce_planks": (114, 84, 48),
    "spruce_stairs": (104, 76, 44), "spruce_slab": (114, 84, 48), "spruce_trapdoor": (96, 70, 40),
    "spruce_door": (100, 74, 44), "calcite": (222, 223, 218), "glass_pane": (170, 210, 230),
    "deepslate_tile_stairs": (54, 54, 58), "deepslate_tiles": (58, 58, 62), "deepslate_tile_slab": (60, 60, 64),
    "lantern": (230, 180, 80), "chain": (60, 64, 72), "campfire": (200, 110, 40), "barrel": (120, 86, 50),
    "chest": (150, 108, 50), "crafting_table": (130, 96, 60), "lectern": (150, 116, 70),
    "blue_wall_banner": (50, 80, 170),
}


def preview(blocks, path, flip=False, s=12):
    from PIL import Image, ImageDraw
    pts = {}
    for (x, y, z), v in blocks.items():
        xx = -x if flip else x
        pts[(xx, y, z)] = v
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
    blocks = build()
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "schematics", "eg_guild_hq.nbt")
    size, n, p = write_structure(out, blocks)
    print(f"wrote {os.path.normpath(out)}: size {size}, {n} blocks, {p} palette entries")
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        os.makedirs(d, exist_ok=True)
        preview(blocks, os.path.join(d, "hq_front_left.png"))
        preview(blocks, os.path.join(d, "hq_front_right.png"), flip=True)
        print("previews in", d)


if __name__ == "__main__":
    main()
