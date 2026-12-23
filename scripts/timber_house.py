"""The timber-framed house the guild's buildings share: plinth, framed walls and
gabled roofs. Split off from build_forge.py for the buildings after it; the
coordinates are those of schematic_lib.py.

A house stands on 0..x1 and 0..z1, both odd in size, and its main ridge runs east
to west. Its walls go up to `plate`; the roof starts one block outside of them.
"""
from schematic_lib import Build, base_block

CREAM = "calcite"
ROOFS = {                         # full block, stairs
    "grey": ("deepslate_tiles", "deepslate_tile_stairs"),
    "red": ("bricks", "brick_stairs"),
    "purple": ("purple_concrete", "mcwroofs:purple_concrete_roof"),
}
SIDES = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
ACROSS = {"north": ("west", "east"), "south": ("west", "east"), "west": ("north", "south"), "east": ("north", "south")}


class House(Build):
    def __init__(self, x1, z1, plate, roof, gables=()):
        """gables: (middle, reach, front) of each roof running north to south over the front.
        Its walls stand `reach` from the middle; front is the z of its face."""
        super().__init__()
        assert x1 % 2 == 0 and z1 % 2 == 0, "an odd width has a middle"
        self.x1, self.z1, self.plate, self.gables = x1, z1, plate, gables
        self.mz = z1 // 2
        self.ridge = plate + self.mz + 1
        self.full, self.steps = ROOFS[roof]

    # ---- heights of the roof surface
    def main_height(self, z):
        return self.ridge - abs(z - self.mz) if -1 <= z <= self.z1 + 1 else -1

    def gable_height(self, x, z, gable):
        middle, reach, front = gable
        d = abs(x - middle)
        return self.plate + reach + 1 - d if d <= reach + 1 and self.mz <= z <= front + 1 else -1

    def height(self, x, z):
        return max([self.main_height(z) if -1 <= x <= self.x1 + 1 else -1] + [self.gable_height(x, z, g) for g in self.gables])

    # ---- ground
    def plinth(self, floor="spruce_planks"):
        for x in range(self.x1 + 1):
            for z in range(self.z1 + 1):
                self.put(x, 0, z, base_block(x, z))
        self.fill(1, 0, 1, self.x1 - 1, 0, self.z1 - 1, floor)

    # ---- walls
    def post_or_wall(self, x, z, post, axis, low=1, top=None):
        top = self.plate if top is None else top
        self.put(x, low, z, "cobblestone" if post else base_block(x, z))
        for y in range(low + 1, top):
            if post:
                self.log(x, y, z)
            else:
                self.put(x, y, z, CREAM)
        self.log(x, top, z, axis)

    def walls(self, front, back, sides):
        """The four walls, with posts at these x (front, back) and z (sides)."""
        for x in range(self.x1 + 1):
            self.post_or_wall(x, 0, x in back or x in (0, self.x1), "x")
            self.post_or_wall(x, self.z1, x in front or x in (0, self.x1), "x")
        for z in range(1, self.z1):
            for x in (0, self.x1):
                self.post_or_wall(x, z, z in sides, "z")
        for x in (0, self.x1):                        # the triangles under the main roof
            for z in range(self.z1 + 1):
                self.gable_wall(x, z, abs(z - self.mz), self.main_height(z), "z")

    def gable_wall(self, x, z, d, height, axis):
        """One column of the wall under a roof's end: a king post, two struts and a collar beam."""
        beam = self.plate + 3
        for y in range(self.plate + 1, height - 1):
            if y == beam:
                self.log(x, y, z, axis)
            elif d == 0 or (d == 3 and y < beam):
                self.log(x, y, z)
            else:
                self.put(x, y, z, CREAM)

    def gable_front(self, gable):
        """The filled face of a front gable, above the plate."""
        middle, reach, front = gable
        for x in range(middle - reach, middle + reach + 1):
            self.log(x, self.plate, front, "x")
            self.gable_wall(x, front, abs(x - middle), self.gable_height(x, front, gable), "x")

    # ---- roof: tiles over spruce; where two roofs meet, the higher one wins
    def roof(self):
        for gable in ((None,) + tuple(self.gables)):
            for x in range(-1, self.x1 + 2):
                for z in range(-1, max([self.z1] + [g[2] for g in self.gables]) + 2):
                    self._roof_block(x, z, gable)

    def _roof_block(self, x, z, gable):
        main = self.main_height(z)
        mine = main if gable is None else self.gable_height(x, z, gable)
        top = self.height(x, z)
        if mine < 0 or mine != top or (gable is not None and main == mine and x != gable[0]):
            if not (gable is not None and mine == top and mine >= 0):
                return
        if gable is not None and main == mine:        # the valley: full blocks, or there are holes
            self.put(x, mine, z, self.full)
            if abs(x - gable[0]) < gable[1]:
                self.put(x, mine - 1, z, "spruce_planks")
            return
        if gable is None:
            along, d, reach = z - self.mz, abs(z - self.mz), self.mz
            inward, outward = ("south", "north") if along < 0 else ("north", "south")
            edge, wall = x in (-1, self.x1 + 1), x in (0, self.x1)
        else:
            along, d, reach = x - gable[0], abs(x - gable[0]), gable[1]
            inward, outward = ("east", "west") if along < 0 else ("west", "east")
            edge, wall = z == gable[2] + 1, z == gable[2]
        full, steps = ("spruce_planks", "spruce_stairs") if edge else (self.full, self.steps)
        if d == 0:
            self.put(x, mine, z, full)
            self.put(x, mine - 1, z, "spruce_planks")
            return
        if steps.startswith("mcwroofs:"):             # shaped like stairs, but never waterlogged
            self.put(x, mine, z, steps, facing=inward, half="bottom", shape="straight")
        else:
            self.stairs(x, mine, z, steps, inward)
        if d < reach:
            if wall:                                  # a stair here would leave a hole in the wall
                self.put(x, mine - 1, z, "spruce_planks")
            else:
                self.stairs(x, mine - 1, z, "spruce_stairs", outward, "top")
        elif edge:
            self.stairs(x, mine - 1, z, "spruce_stairs", outward, "top")

    # ---- parts of a wall; side is where it faces
    def window(self, cells, side, glass="glass_pane", sill=True):
        """cells: (x, y, z) of the panes."""
        dx, dz = SIDES[side]
        for x, y, z in cells:
            if glass.endswith("pane"):
                self.connected(x, y, z, glass, *ACROSS[side])
            else:
                self.put(x, y, z, glass)
            if sill and (x, y - 1, z) not in cells:
                self.stairs(x + dx, y - 1, z + dz, "spruce_stairs", {"north": "south", "south": "north", "west": "east", "east": "west"}[side], "top")

    def door(self, x, y, z, side, hinge="left", wood="spruce"):
        facing = {"north": "south", "south": "north", "west": "east", "east": "west"}[side]
        for half, h in (("lower", y), ("upper", y + 1)):
            self.put(x, h, z, wood + "_door", facing=facing, half=half, hinge=hinge, open="false", powered="false")

    def ends(self, xs_front=(), xs_back=(), zs=(), lanterns=()):
        """Beam ends sticking out below the plate, some with a lantern under them."""
        y = self.plate - 1
        for x in xs_front:
            self.beam_end(x, y, self.z1 + 1, "south")
            if x in lanterns:
                self.lantern(x, y - 1, self.z1 + 1, True)
        for x in xs_back:
            self.beam_end(x, y, -1, "north")
        for z in zs:
            self.beam_end(-1, y, z, "west")
            self.beam_end(self.x1 + 1, y, z, "east")

    def wool_flag(self, x, y, z):
        """The guild's star on blue wool, 3 wide and 4 high, hanging flat in front of a wall."""
        for h, row in enumerate(("...", ".*.", "***", ".*.")):
            for i, c in enumerate(row):
                self.put(x - 1 + i, y + h, z, "yellow_wool" if c == "*" else "blue_wool")

    def ties(self, xs, lantern_z=()):
        """Beams across the room at the plate, with lanterns hanging from them."""
        for x in xs:
            for z in range(1, self.z1):
                if (x, self.plate, z) not in self.blocks:
                    self.log(x, self.plate, z, "z")
            for z in lantern_z:
                self.lantern(x, self.plate - 1, z, True)

    def chimney(self, x, z, top, bottom=0, half=1, fire=True):
        """A stone stack with a brick rim; a lit campfire inside makes the smoke."""
        for i in range(x - half, x + half + 1):
            for k in range(z - half, z + half + 1):
                for y in range(bottom, top + 1):
                    stone = "cobblestone" if (i * 5 + y * 3 + k * 7 + i * y) % 6 == 0 else "stone_bricks"
                    self.put(i, y, k, "bricks" if y >= top - 1 else stone)
        if fire:
            self.put(x, top - 1, z, "campfire", facing="north", lit="true", signal_fire="false", waterlogged="false")
            self.put(x, top, z, "air")

    def clear(self, front=None):
        """Air inside, up to the underside of the roof."""
        for x in range(1, self.x1):
            for z in range(1, self.z1):
                self.air_inside(x, 1, z, x, self.height(x, z) - 2, z)
        for middle, reach, face in self.gables:
            for x in range(middle - reach + 1, middle + reach):
                for z in range(self.z1, face):
                    self.air_inside(x, 1, z, x, self.height(x, z) - 2, z)

    def save(self, path):
        self.join()
        super().save(path)
