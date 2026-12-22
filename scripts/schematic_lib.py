"""Shared helpers for the scripts that generate the pack's Create schematics.

Coordinates: x runs west to east, z north to south, and the front of every
building faces south (+z). Positions may be negative; save() moves the
smallest corner to (0, 0, 0).
"""
import collections
import gzip
import os
import struct

MAX_FILE_BYTES = 256 * 1024  # Create's default schematic upload limit (server config)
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


def write_structure(path, blocks, block_nbt=None):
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
        entry = {"pos": list(pos), "state": index[key]}
        if block_nbt and pos in block_nbt:
            entry["nbt"] = block_nbt[pos]
        entries.append(entry)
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


def _full(name):
    return name if ":" in name else "minecraft:" + name


def base_block(x, z):
    """Mostly stone bricks, with a few worn ones so the plinth is not flat."""
    n = (x * 7 + z * 13 + x * z) % 17
    return "cracked_stone_bricks" if n == 0 else "andesite" if n == 5 else "stone_bricks"


class Build:
    def __init__(self):
        self.blocks = {}  # {(x, y, z): (name, props)}
        self.nbt = {}     # {(x, y, z): block entity data}

    def put(self, x, y, z, name, **props):
        self.blocks[(x, y, z)] = (_full(name), props)

    def fill(self, x0, y0, z0, x1, y1, z1, name, **props):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.put(x, y, z, name, **props)

    def air_inside(self, x0, y0, z0, x1, y1, z1):
        """Write air where nothing is built yet, so terrain and water do not stay inside."""
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if (x, y, z) not in self.blocks:
                        self.put(x, y, z, "air")

    def log(self, x, y, z, axis="y", name="stripped_spruce_log"):
        self.put(x, y, z, name, axis=axis)

    def button(self, x, y, z, facing, name="oak_button"):
        """A button on the side of the block behind it; facing points away from that block."""
        self.put(x, y, z, name, face="wall", facing=facing, powered="false")

    def beam_end(self, x, y, z, facing):
        """The end of a beam sticking one block out of a wall, capped with a button."""
        dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
        self.log(x, y, z, "x" if dx else "z")
        self.button(x + dx, y, z + dz, facing)

    def stairs(self, x, y, z, name, facing, half="bottom"):
        self.put(x, y, z, name, facing=facing, half=half, shape="straight", waterlogged="false")

    def slab(self, x, y, z, name, kind="bottom"):
        self.put(x, y, z, name, type=kind, waterlogged="false")

    def lantern(self, x, y, z, hanging):
        self.put(x, y, z, "lantern", hanging=str(hanging).lower(), waterlogged="false")

    def guild_flag(self, x, y, z, facing):
        """A wall banner: dark blue with a yellow border and rhombus. Vanilla has no four-pointed star.

        The schematicannon asks for a plain blue banner as the material, not a patterned one.
        """
        self.put(x, y, z, "blue_wall_banner", facing=facing)
        self.nbt[(x, y, z)] = {"id": "minecraft:banner", "Patterns": [
            {"Pattern": "mr", "Color": 4}, {"Pattern": "bo", "Color": 4}]}

    def corner_stairs(self, x1, roof):
        """L-shaped stairs, 2 wide, in the back right corner of a flat-roofed building.

        x1 is the outer east wall, z = 0 the back wall, y = 0 the floor. Four steps go east
        along the back wall to a landing, four more go south to the roof floor at y = roof (8).
        """
        assert roof == 8

        def step(x, y, z, up, down):
            self.stairs(x, y, z, "spruce_stairs", up)
            if y > 1:
                self.stairs(x, y - 1, z, "spruce_stairs", down, "top")

        inner, outer = x1 - 2, x1 - 1
        for y in range(1, 5):
            for z in (1, 2):
                step(x1 - 7 + y, y, z, "east", "west")
        self.fill(inner, 4, 1, outer, 4, 2, "spruce_planks")
        for y in range(5, 9):
            for x in (inner, outer):
                step(x, y, y - 2, "south", "north")
        for x in (inner, outer):                      # headroom over the upper flight
            for z in (3, 4, 5):
                self.put(x, roof, z, "air")
        for y in (1, 2, 3):                           # post under the open corner of the landing
            self.log(inner, y, 2)
        for z in range(2, 7):                         # rail around the opening, open to the south
            sides = [s for s, ok in (("north", z > 2), ("south", z < 6), ("east", z == 2)) if ok]
            self.connected(inner - 1, roof + 1, z, "spruce_fence", *sides)
        self.connected(inner, roof + 1, 2, "spruce_fence", "west", "east")
        self.connected(outer, roof + 1, 2, "spruce_fence", "west")
        self.air_inside(inner, roof + 1, 3, outer, roof + 2, 6)

    def connected(self, x, y, z, name, *sides):
        """Fences and panes store their connections, so they have to be given."""
        self.put(x, y, z, name, waterlogged="false",
                 **{s: str(s in sides).lower() for s in ("north", "east", "south", "west")})

    def save(self, path):
        low = [min(p[i] for p in self.blocks) for i in range(3)]
        moved = {tuple(p[i] - low[i] for i in range(3)): v for p, v in self.blocks.items()}
        moved_nbt = {tuple(p[i] - low[i] for i in range(3)): v for p, v in self.nbt.items()}
        size, _, _ = write_structure(path, moved, moved_nbt)
        bytes_ = os.path.getsize(path)
        assert bytes_ <= MAX_FILE_BYTES, f"{path}: {bytes_} bytes is over Create's upload limit"
        count = collections.Counter(n for n, _ in self.blocks.values() if n != "minecraft:air")
        print(f"{path}: {size[0]}x{size[1]}x{size[2]}, {sum(count.values())} blocks, {bytes_} bytes")
        for name, n in count.most_common():
            print(f"  {n:5d} {name}")
