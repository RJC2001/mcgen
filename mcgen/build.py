"""The place where a structure is put together, block by block.

``x`` runs east, ``y`` up and ``z`` south; a building faces south.  Level 0 is
the ground the structure stands on, cellars go below it.  Cells that were never
set stay out of the file, so the game leaves what stands there alone; ``air``
clears it.
"""

from __future__ import annotations

import math
import random

from . import blocks as B
from .blocks import AIR, SIDES, State, parse
from .styles import Style

LIMIT = 32


class Build:
    def __init__(self, style: Style, rng: random.Random, size: str = "medium", loot: bool = True,
                 cellar: bool = False, mob: str = ""):
        self.style, self.rng, self.size = style, rng, size
        self.loot, self.cellar, self.mob = loot, cellar, mob
        self.cells: dict[tuple, State] = {}
        self.data: dict[tuple, dict] = {}
        self.entities: list[tuple] = []            # (cell, turn, tags)
        self.ropes: set[tuple] = set()             # a way up for those who furnish the rooms; it goes away again
        self.fixed: set[tuple] = set()             # never worn away

    # -- numbers -----------------------------------------------------------
    def pick(self, small, medium, large):
        return {"small": small, "medium": medium, "large": large}[self.size]

    def chance(self, share: float) -> bool:
        return self.rng.random() < share

    # -- blocks ------------------------------------------------------------
    @staticmethod
    def state(block) -> State:
        return parse(block) if isinstance(block, str) else block

    def set(self, x: int, y: int, z: int, block, keep: bool = False) -> None:
        """``keep`` leaves a block that is already there."""
        pos = (x, y, z)
        if keep and self.cells.get(pos, AIR) != AIR:
            return
        self.cells[pos] = self.state(block)
        self.data.pop(pos, None)

    def get(self, x: int, y: int, z: int) -> State:
        return self.cells.get((x, y, z), AIR)

    def empty(self, x: int, y: int, z: int) -> bool:
        return self.get(x, y, z).name == "air"

    def drop(self, x: int, y: int, z: int) -> None:
        self.cells.pop((x, y, z), None)
        self.data.pop((x, y, z), None)

    def mix(self, pattern):
        """One block of a pattern: a name, or a list of names and weights."""
        if isinstance(pattern, (str, State)):
            return pattern
        return self.rng.choices([p[0] for p in pattern], [p[1] for p in pattern])[0]

    def fill(self, x0, y0, z0, x1, y1, z1, block, keep: bool = False) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, self.mix(block), keep)

    def ring(self, x0, z0, x1, z1, y0, y1, block, keep: bool = False) -> None:
        """Four walls."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if x in (x0, x1) or z in (z0, z1):
                        self.set(x, y, z, self.mix(block), keep)

    def disc(self, cx, cz, r, y0, y1, block, inner: float = -1, keep: bool = False) -> None:
        """A round slab or, with ``inner``, a round wall."""
        for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
            for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
                far = math.hypot(x - cx, z - cz)
                if inner < far <= r + 0.3:
                    for y in range(y0, y1 + 1):
                        self.set(x, y, z, self.mix(block), keep)

    # -- materials ---------------------------------------------------------
    def stair(self, material: str, facing: str, half: str = "bottom") -> State:
        if material not in B.WITH_STAIRS:
            return State(B.full(material))
        return State(B.stairs(material), (("facing", facing), ("half", half)))

    def slab(self, material: str, kind: str = "bottom") -> State:
        if material not in B.WITH_STAIRS:
            return State(B.full(material))
        return State(B.slab(material), (("type", kind),))

    def aged(self, material: str) -> list:
        """The block with a few of its worn kind, so a wall is not all alike."""
        block = B.full(material)
        kin = {"stone_bricks": [("cracked_stone_bricks", 1), ("mossy_stone_bricks", 1), ("andesite", .6)],
               "cobblestone": [("mossy_cobblestone", 1), ("andesite", 1), ("stone", .6)],
               "mossy_cobblestone": [("cobblestone", 4)],
               "mossy_stone_bricks": [("stone_bricks", 5), ("cracked_stone_bricks", 1), ("mossy_cobblestone", 1)],
               "deepslate_bricks": [("cracked_deepslate_bricks", 1.4), ("cobbled_deepslate", .7)],
               "deepslate_tiles": [("cracked_deepslate_tiles", 1.4), ("deepslate_bricks", 1)],
               "cobbled_deepslate": [("deepslate_bricks", 1.5)],
               "polished_blackstone_bricks": [("cracked_polished_blackstone_bricks", 1.5), ("blackstone", 1)],
               "blackstone": [("polished_blackstone_bricks", 1), ("gilded_blackstone", .2)],
               "nether_bricks": [("cracked_nether_bricks", 1.4)],
               "mud_bricks": [("packed_mud", 2)],
               "sandstone": [("cut_sandstone", 1.5), ("smooth_sandstone", 1.5)],
               "red_sandstone": [("cut_red_sandstone", 1.5), ("smooth_red_sandstone", 1.5)],
               "prismarine_bricks": [("prismarine", 2)],
               "end_stone_bricks": [("end_stone", 1.5)],
               "tuff_bricks": [("polished_tuff", 1), ("tuff", 1)],
               "bricks": [("granite", .6)],
               "andesite": [("stone", 2), ("polished_andesite", 1)],
               "granite": [("polished_granite", 2)],
               "polished_diorite": [("diorite", 1), ("calcite", 1)]}.get(block, [])
        return [(block, 8), *kin]

    def post(self, axis: str = "y", wood: str = "") -> State:
        return State(B.log(wood or self.style.post), (("axis", axis),))

    def beam(self, axis: str = "y", wood: str = "") -> State:
        return State(B.stripped(wood or self.style.post), (("axis", axis),))

    def fence(self, material: str = "") -> str:
        return B.fence_of(material or self.style.floor)

    def lamp(self, x: int, y: int, z: int, hanging: bool = False) -> None:
        """A light standing on what is below or hanging from what is above."""
        light = self.style.light
        if light == "end_rod":
            self.set(x, y, z, State("end_rod", (("facing", "down" if hanging else "up"),)))
        else:
            self.set(x, y, z, State(light, (("hanging", str(hanging).lower()),)))

    def torch(self, x: int, y: int, z: int, facing: str) -> None:
        """A torch on a wall, shining towards ``facing``."""
        name = "soul_wall_torch" if self.style.light == "soul_lantern" else "wall_torch"
        self.set(x, y, z, State(name, (("facing", facing),)))

    def door(self, x: int, y: int, z: int, facing: str = "north", hinge: str = "left", wood: str = "") -> None:
        """``facing`` is the way one looks when walking in."""
        name = (wood or self.style.floor) + "_door"
        for half, dy in (("lower", 0), ("upper", 1)):
            self.set(x, y + dy, z, State(name, (("facing", facing), ("half", half), ("hinge", hinge),
                                                ("open", "false"))))

    def bed(self, x: int, y: int, z: int, facing: str, dye: str = "") -> None:
        """The foot is here and the head one block towards ``facing``."""
        name = (dye or self.style.dye) + "_bed"
        dx, _, dz = SIDES[facing]
        self.set(x, y, z, State(name, (("facing", facing), ("part", "foot"))))
        self.set(x + dx, y, z + dz, State(name, (("facing", facing), ("part", "head"))))

    def chest(self, x: int, y: int, z: int, facing: str, table: str, block: str = "chest") -> None:
        """A chest; the game fills it from the loot table when it is first opened."""
        self.set(x, y, z, State(block, (("facing", facing),)))
        if self.loot:
            self.data[x, y, z] = {"id": "minecraft:" + ("chest" if block == "chest" else block),
                                  "LootTable": "minecraft:chests/" + table}

    def barrel(self, x: int, y: int, z: int, facing: str, table: str) -> None:
        self.chest(x, y, z, facing, table, "barrel")

    def spawner(self, x: int, y: int, z: int, mob: str, **more) -> None:
        self.set(x, y, z, "spawner")
        entity = {"id": "minecraft:" + mob, **more}
        self.data[x, y, z] = {"id": "minecraft:mob_spawner", "SpawnData": {"entity": entity, "custom_spawn_rules": {
            # lamps nearby do not stop it, only light right by it does
            "block_light_limit": {"min_inclusive": 0, "max_inclusive": 11}, "sky_light_limit": {"min_inclusive": 0, "max_inclusive": 15}}}}
        self.fixed.add((x, y, z))

    def entity(self, x: int, y: int, z: int, name: str, turn: int = 0, **tags) -> None:
        """Something alive (or on wheels) in the middle of a cell."""
        if (x, y, z) not in self.cells:
            self.set(x, y, z, "air")
        self.entities.append(((x, y, z), turn, {"id": "minecraft:" + name, **tags}))

    # -- the end -----------------------------------------------------------
    def bounds(self) -> tuple:
        xs, ys, zs = zip(*(p for p, s in self.cells.items() if s != AIR))
        return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)

    def rope(self, x: int, y0: int, y1: int, z: int, back: str = "glass") -> None:
        """Joins a room in the air with the ground while it is being furnished."""
        for y in range(y0, y1 + 1):
            if self.empty(x, y, z):
                self.set(x, y, z, "ladder[facing=south]"), self.ropes.add((x, y, z))
                if self.empty(x, y, z - 1):
                    self.set(x, y, z - 1, back), self.ropes.add((x, y, z - 1))

    def let_go(self) -> None:
        for p in self.ropes:
            self.drop(*p)
        self.ropes = set()

    def settle(self) -> int:
        """Takes away whatever would fall off in the game; tells how much it was."""
        low, gone = self.bounds()[1], 0
        while True:
            # The world lies below the lowest level and holds what stands there.
            loose = [p for p in self.cells if p[1] > low and not B.held(self.cells, p)]
            if not loose:
                return gone
            gone += len(loose)
            for p in loose:
                self.cells[p] = AIR
                self.data.pop(p, None)
