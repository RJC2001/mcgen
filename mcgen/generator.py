"""From a few choices and a seed to a finished structure."""

from __future__ import annotations

import random
import struct
from collections import Counter
from dataclasses import dataclass, field, replace
from pathlib import Path

from . import blocks as B
from . import nbt, wear
from .blocks import AIR, State
from .build import LIMIT, Build
from .kinds import load
from .lairs import LAIRS
from .styles import STYLES, Style

KINDS = load()
SIZES = ("small", "medium", "large")
WEARS = ("new", "overgrown", "ruined")
RANDOM = "random"
DATA_VERSION = 4189                    # Minecraft 1.21.4; newer games bring it up to date by themselves


@dataclass(frozen=True)
class Config:
    """The choices; ``random`` leaves one to chance."""
    kind: str = RANDOM
    biome: str = RANDOM
    size: str = RANDOM
    wear: str = RANDOM
    loot: str = "yes"                  # things in chests: yes, no or random
    cellar: str = RANDOM
    mob: str = RANDOM

    def errors(self) -> list[str]:
        allowed = {"kind": KINDS, "biome": STYLES, "size": SIZES, "wear": WEARS, "loot": ("yes", "no"),
                   "cellar": ("yes", "no"), "mob": LAIRS}
        return [f"{key}: {getattr(self, key)}" for key, values in allowed.items()
                if getattr(self, key) != RANDOM and getattr(self, key) not in values]


@dataclass
class Structure:
    config: Config                     # with everything decided
    seed: int
    cells: dict[tuple, State]          # from (0, 0, 0) on
    data: dict[tuple, dict]
    size: tuple
    ground: int                        # the level that replaces the ground
    style: Style = field(repr=False, default=None)

    def materials(self) -> Counter:
        return Counter(s.name for s in self.cells.values() if s != AIR)

    def suggested_name(self) -> str:
        c = self.config
        what = c.mob + "_spawner" if c.kind == "spawner" else c.kind
        return f"{what}_{c.biome}_{self.seed & 0xFFFF:04x}"


def decide(config: Config, rng: random.Random) -> Config:
    """Replaces every ``random`` with a choice that suits the others."""
    c = config
    if c.kind == RANDOM:
        if c.mob != RANDOM:
            c = replace(c, kind="spawner")
        else:
            fitting = [k for k in KINDS.values() if c.biome == RANDOM or not k.biomes or c.biome in k.biomes]
            weights = [5 if k.key == "spawner" else 1 for k in fitting]
            c = replace(c, kind=rng.choices([k.key for k in fitting], weights)[0])
    if c.kind == "spawner":
        if c.mob == RANDOM:
            fitting = [m for m, lair in LAIRS.items() if c.biome in lair.biomes] or list(LAIRS)
            c = replace(c, mob=rng.choice(fitting))
        if c.biome == RANDOM:
            c = replace(c, biome=rng.choice(LAIRS[c.mob].biomes or list(STYLES)))
    else:
        c = replace(c, mob="")
    if c.biome == RANDOM:
        c = replace(c, biome=rng.choice(KINDS[c.kind].biomes or list(STYLES)))
    if c.size == RANDOM:
        c = replace(c, size=rng.choice(SIZES))
    if c.wear == RANDOM:
        c = replace(c, wear=rng.choices(WEARS, (6, 3, 2))[0])
    if c.loot == RANDOM:
        c = replace(c, loot=rng.choice(("yes", "no")))
    if c.cellar == RANDOM:
        c = replace(c, cellar="yes" if rng.random() < .3 else "no")
    return c


def generate(config: Config, seed: int | None = None) -> Structure:
    """The same choices and seed give the same structure."""
    if errors := config.errors():
        raise ValueError(", ".join(errors))
    if seed is None:
        seed = random.SystemRandom().randrange(2 ** 32)
    rng = random.Random(seed)
    c = decide(config, rng)
    b = Build(STYLES[c.biome], rng, c.size, c.loot == "yes", c.cellar == "yes", c.mob)
    KINDS[c.kind].make(b)
    B.join(b.cells)
    b.settle()
    if c.wear == "overgrown":
        wear.overgrow(b)
    elif c.wear == "ruined":
        wear.ruin(b)
    if b.style.cold:
        wear.snowfall(b)
    return _finish(b, c, seed)


def _put_out(b: Build) -> None:
    """A portal with a gap in its frame goes out."""
    lit = [p for p, s in b.cells.items() if s.name == "nether_portal"]
    if any(b.get(x + dx, y + dy, z).name not in ("nether_portal", "obsidian")
           for x, y, z in lit for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        for p in lit:
            b.set(*p, "air")


def _finish(b: Build, config: Config, seed: int) -> Structure:
    for p, s in list(b.cells.items()):
        if s.name.endswith("_leaves"):
            b.cells[p] = s.with_(persistent=True)
        elif s.name in ("grass_block", "dirt_path", "farmland") and B.is_full(b.get(p[0], p[1] + 1, p[2]).name):
            b.cells[p] = State("dirt")
        elif s.name == "barrel":           # the game puts it in last, so nothing can cling to it
            for dx, dy, dz in B.FACES.values():
                near = (p[0] + dx, p[1] + dy, p[2] + dz)
                if b.get(*near).name in ("vine", "snow", "moss_carpet", "pale_moss_carpet"):
                    b.set(*near, "air")
    _put_out(b)
    B.join(b.cells)
    while b.settle():
        B.join(b.cells)
    x0, y0, z0, x1, y1, z1 = b.bounds()
    size = (x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1)
    if max(size) > LIMIT:
        raise ValueError(f"{config.kind}: {size[0]}x{size[1]}x{size[2]} is over {LIMIT}")
    cells = {(x - x0, y - y0, z - z0): s for (x, y, z), s in sorted(b.cells.items())
             if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1}
    data = {(x - x0, y - y0, z - z0): d for (x, y, z), d in b.data.items()}
    return Structure(config, seed, cells, data, size, -y0, b.style)


# ---------------------------------------------------------------------------
# the file
# ---------------------------------------------------------------------------
def to_nbt(structure: Structure) -> bytes:
    """The structure as the game's structure block would save it."""
    palette, numbers, blocks = [], {}, []
    for pos, state in structure.cells.items():
        if state not in numbers:
            numbers[state] = len(palette)
            entry = {"Name": "minecraft:" + state.name}
            if state.props:
                entry["Properties"] = dict(state.props)
            palette.append(entry)
        block = {"pos": list(pos), "state": numbers[state]}
        if pos in structure.data:
            block["nbt"] = structure.data[pos]
        blocks.append(block)
    return nbt.dumps({"DataVersion": DATA_VERSION, "size": list(structure.size), "palette": palette,
                      "blocks": blocks, "entities": []})


def world_version(world: Path) -> int:
    """The data version of the game that last opened the world; 0 if it cannot be told."""
    try:
        return int(nbt.loads((Path(world) / "level.dat").read_bytes())["Data"]["DataVersion"])
    except (OSError, ValueError, KeyError, TypeError, struct.error, EOFError):
        return 0


def world_folders(world: Path) -> list[Path]:
    """Where the structure block of a world looks for files.

    Up to 1.21.11 the folder is ``structures``, in 26.3 it is ``structure``;
    in between or when in doubt the file goes to both.
    """
    version, home = world_version(world), Path(world) / "generated" / "minecraft"
    names = ("structures",) if 0 < version <= 4671 else ("structure",) if version >= 5023 else \
        ("structure", "structures")
    return [home / n for n in names]


def give_command(name: str, structure: Structure) -> str:
    """A command for a structure block that has everything filled in."""
    return (f'/give @s structure_block[block_entity_data={{id:"structure_block",mode:"LOAD",'
            f'name:"minecraft:{name}",posX:1,posY:{-1 - structure.ground},posZ:0}}]')
