"""From a few choices and a seed to a finished structure."""

from __future__ import annotations

import random
import struct
from collections import Counter
from dataclasses import dataclass, field, replace
from pathlib import Path

from . import blocks as B
from . import interiors, nbt, wear, works
from .aloft import HOVER, NATIVE, SOARING, STANDS
from .aloft import stand as _stand
from .blocks import AIR, State
from .build import LIMIT, Build
from .animals import ANIMALS
from .events import EVENTS, FITS
from .gadgets import GADGETS, post
from .kinds import AGEING, CELLARS, GROUPS, SHOWN, TABS, load
from .lairs import LAIRS
from .places import with_kin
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
    group: str = RANDOM                # where a random kind comes from: a tab of the window or an era
    biome: str = RANDOM
    size: str = RANDOM
    wear: str = RANDOM
    loot: str = "yes"                  # things in chests: yes, no or random
    cellar: str = RANDOM
    mob: str = RANDOM
    redstone: str = "yes"             # doors, lamps and gates that work: yes, no or random
    stand: str = RANDOM               # on the ground, on an island in the sky or in the air without any land
    gadget: str = RANDOM              # what a post with a button does: a key of GADGETS or no

    def errors(self) -> list[str]:
        allowed = {"kind": KINDS, "group": (*GROUPS, *TABS, *SHOWN), "biome": STYLES, "size": SIZES, "wear": WEARS, "loot": ("yes", "no"),
                   "cellar": ("yes", "no"), "redstone": ("yes", "no"), "stand": STANDS, "mob": {**LAIRS, **ANIMALS}, "gadget": ("no", *GADGETS, *EVENTS)}
        return [f"{key}: {getattr(self, key)}" for key, values in allowed.items()
                if getattr(self, key) != RANDOM and getattr(self, key) not in values] or (
                    [f"{self.biome}: not for {self.mob if self.mob != RANDOM else self.kind if self.kind != RANDOM else self.group}"]
                    if self.biome not in (RANDOM, *suited(self)) else []) or (
                        [] if gadgets_fit(self) or self.gadget not in EVENTS else [f"{self.gadget}: not for {self.kind if self.kind != RANDOM else self.group}"])


def _homes(config: Config) -> dict[tuple, tuple]:
    """What the choices leave open, as (kind, mob), each with the biomes that suit it."""
    c = config
    groups = tuple(g for g in GROUPS if g != "cities") if c.group == RANDOM and c.kind == RANDOM else GROUPS if c.group == RANDOM else TABS.get(c.group, (c.group,))
    found = {}
    for key, kind in KINDS.items():
        table = {"spawner": LAIRS, "habitat": ANIMALS}.get(key)
        if c.kind not in (RANDOM, key) or c.kind == RANDOM and (c.mob == RANDOM and (key not in SHOWN[c.group] if c.group in SHOWN else kind.group not in groups) or c.mob != RANDOM and not table):
            continue
        if table is None:
            found[key, ""] = kind.biomes
        else:
            found |= {(key, m): with_kin(m, home.biomes) for m, home in table.items() if c.mob in (RANDOM, m) or c.kind != RANDOM and c.mob not in table}
    return found


def suited(config: Config) -> set[str]:
    """The biomes in which the choices make sense."""
    return {b for biomes in _homes(config).values() for b in biomes}


@dataclass
class Structure:
    config: Config                     # with everything decided
    seed: int
    cells: dict[tuple, State]          # from (0, 0, 0) on
    data: dict[tuple, dict]
    size: tuple
    ground: int                        # the level that replaces the ground
    entities: list = field(default_factory=list)
    style: Style = field(repr=False, default=None)
    entry: tuple = ()                  # where one walks in, on the ground
    parts: dict = field(default_factory=dict, repr=False)      # of a city: name: (place, Structure)
    start: tuple = ()                  # where the command blocks of a city stand
    sweep: bool = False                # whether they have to take themselves away

    def materials(self) -> Counter:
        return Counter(s.name for s in self.cells.values() if s != AIR and s.name != "light")

    def scene(self) -> dict[tuple, State]:
        """The blocks and, for the preview, whoever lives there."""
        cells = dict(self.cells)
        for (x, y, z), turn, tags in self.entities:
            while cells.get((x, y, z), AIR).name not in ("air", "water", "lava") and y < self.size[1]:
                y += 1
            cells[x, y, z] = State("mcgen_figure", (("name", tags["id"][10:]), ("turn", str(turn)), ("young", str("Age" in tags).lower())))
        return cells

    def suggested_name(self) -> str:
        c = self.config
        what = c.mob + "_spawner" if c.kind == "spawner" else c.mob + "_home" if c.kind == "habitat" else c.kind
        return f"{what}_{c.biome}_{self.seed & 0xFFFF:04x}"


# Creatures younger than the version the files are written for.
_SINCE = {"happy_ghast": "1.21.6", "copper_golem": "1.21.9", "nautilus": "1.21.11", "zombie_nautilus": "1.21.11", "parched": "1.21.11",
          "camel_husk": "1.21.11", "sulfur_cube": "26.3", "frostbite": "26.4"}


def needs(config: Config) -> str:
    """The oldest version of the game that has everything in the structure, if it is not an old one."""
    return STYLES[config.biome].since or _SINCE.get(config.mob, "")


def gadgets_fit(config: Config) -> bool:
    """Whether a post with a button can stand there: water would wash it away."""
    if config.gadget in EVENTS:            # these happen only to some
        return any(kind in FITS[config.gadget] for kind, _ in _homes(config))
    return config.group != "cities" and (config.kind not in KINDS or KINDS[config.kind].place != "seabed" and KINDS[config.kind].group != "cities")


def decide(config: Config, rng: random.Random) -> Config:
    """Replaces every ``random`` with a choice that suits the others."""
    c = config
    homes = {who: biomes for who, biomes in _homes(c).items() if c.biome in (RANDOM, *biomes)}
    if c.gadget in EVENTS:
        homes = {who: biomes for who, biomes in homes.items() if who[0] in FITS[c.gadget]} or homes
    several = {k for k, _ in homes}
    kind = rng.choices(sorted(several), [12 if k in ("spawner", "habitat") else 1 for k in sorted(several)])[0]
    kind, mob = rng.choice([who for who in homes if who[0] == kind])
    c = replace(c, kind=kind, mob=mob, group=KINDS[kind].group)
    if c.biome == RANDOM:
        c = replace(c, biome=rng.choice(homes[kind, mob]))
    if c.size == RANDOM:
        c = replace(c, size=rng.choice(SIZES))
    if c.wear == RANDOM:
        c = replace(c, wear=rng.choices(WEARS, (6, 3, 2))[0])
    if c.loot == RANDOM:
        c = replace(c, loot=rng.choice(("yes", "no")))
    if c.redstone == RANDOM:
        c = replace(c, redstone=rng.choice(("yes", "no")))
    if c.cellar == RANDOM:
        c = replace(c, cellar="yes" if rng.random() < .3 else "no")
    if c.group not in AGEING or KINDS[c.kind].place == "seabed":
        c = replace(c, wear="new")
    if c.group not in CELLARS:
        c = replace(c, cellar="no")
    if c.gadget == RANDOM:
        c = replace(c, gadget=rng.choice([*GADGETS, *(e for e in EVENTS if c.kind in FITS[e])]) if rng.random() < .35 else "no")
    if not gadgets_fit(c):
        c = replace(c, gadget="no")
    if KINDS[c.kind].place != "ground" or c.group == "cities" or c.kind in NATIVE:
        c = replace(c, stand="air" if c.kind in NATIVE else "ground")
    elif c.stand == RANDOM and c.group == "animals":       # they would walk over the edge
        c = replace(c, stand="ground")
    elif c.stand == RANDOM:
        c = replace(c, stand=rng.choices(STANDS, (4, 0, 6) if c.kind in HOVER else (15, 4, 1))[0])
    if c.stand == "air":
        c = replace(c, cellar="no", stand="island" if c.gadget != "no" else "air")
    return c


class TooBig(ValueError):
    pass


def generate(config: Config, seed: int | None = None, fit: tuple = ()) -> Structure:
    """The same choices and seed give the same structure; ``TooBig`` if it does not ``fit`` into so many blocks."""
    if errors := config.errors():
        raise ValueError(", ".join(errors))
    if seed is None:
        seed = random.SystemRandom().randrange(2 ** 32)
    rng = random.Random(seed)
    if KINDS[(c := decide(config, rng)).kind].group == "cities":
        from .cities import raise_city
        return raise_city(c, seed)
    rng = random.Random(seed)
    for _ in range(6 if config.gadget in EVENTS else 1):       # not every biome has the trees or lamps an event needs
        c = decide(config, rng)
        b = Build(STYLES[c.biome], rng, c.size, c.loot == "yes", c.cellar == "yes", c.mob)
        b.kind = c.kind
        KINDS[c.kind].make(b)
        B.join(b.cells)
        b.settle()
        if fit:
            x0, y0, z0, x1, y1, z1 = b.bounds()
            if x1 - x0 >= fit[0] or y1 - y0 >= fit[1] or z1 - z0 >= fit[2]:
                raise TooBig(c.kind)
        if c.group in ("nature", "water"):
            wear.crumbs(b)
        _finish_rooms(b, c)
        b.let_go()
        if c.gadget == "no" or post(b, {**GADGETS, **EVENTS}[c.gadget], KINDS[c.kind].place == "ground"):
            break
        c = replace(c, gadget="no")
    if c.wear == "overgrown":
        wear.overgrow(b)
    elif c.wear == "ruined":
        wear.ruin(b)
    if b.style.cold:
        wear.snowfall(b)
    if c.stand != "ground" or c.kind in (*HOVER, *SOARING) and not fit:
        B.join(b.cells)
        b.settle()
        how = _stand(b, "ground" if c.kind in NATIVE else c.stand, c.kind)
        c = c if c.kind in NATIVE else replace(c, stand=how)
    return _finish(b, c, seed)


def _finish_rooms(b: Build, c: Config) -> None:
    """Furniture, things in the yard, somebody who lives there and the redstone."""
    kind = KINDS[c.kind]
    if kind.group in ("machines", "vehicles", "animals", "monsters", "nature"):
        return
    b.redstone = c.redstone == "yes"
    rng, b.rng = b.rng, random.Random(b.rng.randrange(2 ** 32))
    if kind.group != "decor":
        interiors.enrich(b, kind.group, b.redstone)
    if kind.place == "ground":
        interiors.yard(b, kind.group)
        interiors.people(b, kind.group)
    if b.redstone and kind.place != "seabed":
        works.equip(b, kind.group)
    B.join(b.cells)
    b.settle()
    b.rng = rng


def _put_out(b: Build) -> None:
    """A portal with a gap in its frame goes out."""
    lit = [p for p, s in b.cells.items() if s.name == "nether_portal"]
    if any(b.get(x + dx, y + dy, z).name not in ("nether_portal", "obsidian")
           for x, y, z in lit for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        for p in lit:
            b.set(*p, "air")


DRY = ("sea_dome", "sea_base", "sea_tunnel", "bathysphere", "sea_crawler", "kelp_lab")      # full of air on the seabed
SEA_LIFE = ("water", "seagrass", "tall_seagrass", "kelp", "kelp_plant")


def _keep_dry(b: Build, kind) -> None:
    """Rooms below the water: the game soaks some blocks on loading, and they would flood the room."""
    if kind.place == "ground":
        return
    if kind.key in DRY:
        for (x, y, z), s in list(b.cells.items()):
            if s == B.AIR:                 # a gap in the shell
                for dx, dy, dz in B.FACES.values():
                    if (x + dx, y + dy, z + dz) not in b.cells:
                        b.set(x + dx, y + dy, z + dz, "sea_lantern")
    for p, s in list(b.cells.items()):
        if (kind.place == "seabed" or p[1] <= 0) and any(
                near == B.AIR or kind.key in DRY and near and not B.is_full(near.name) and near.get("waterlogged") != "true" and near.name not in SEA_LIFE
                for near in (b.cells.get((p[0] + dx, p[1] + dy, p[2] + dz)) for way, (dx, dy, dz) in B.FACES.items() if way != "up")):
            tight = B.dry(s)
            if s.name == "lantern" and b.get(p[0], p[1] + 1, p[2]).name == "chain":
                tight = B.AIR              # its chain goes, and it would hang on nothing
            if tight is not None:
                b.cells[p] = tight
                if tight.name != "barrel":
                    b.data.pop(p, None)
                elif p in b.data:
                    b.data[p] = {**b.data[p], "id": "minecraft:barrel"}


def _finish(b: Build, config: Config, seed: int) -> Structure:
    for p, s in list(b.cells.items()):
        if s.name.endswith("_leaves"):
            b.cells[p] = s.with_(persistent=True)
        elif s.name in ("grass_block", "dirt_path", "farmland") and B.is_full(b.get(p[0], p[1] + 1, p[2]).name):
            b.cells[p] = State("dirt")
        elif s.name in ("barrel", "dispenser", "dropper"):     # the game puts them in last, so nothing can cling to them
            for dx, dy, dz in B.FACES.values():
                near = (p[0] + dx, p[1] + dy, p[2] + dz)
                if b.get(*near).name in ("vine", "snow", "moss_carpet", "pale_moss_carpet"):
                    b.set(*near, "air")
    for (x, y, z), s in list(b.cells.items()):                # a chest does not open under a block, a barrel does
        above = b.get(x, y + 1, z).name
        if s.name == "chest" and B.is_full(above) and "glass" not in above and not above.endswith("_leaves"):
            b.cells[x, y, z] = State("barrel", (("facing", s.get("facing", "up")), ("open", "false")))
            if (x, y, z) in b.data:
                b.data[x, y, z] = {**b.data[x, y, z], "id": "minecraft:barrel"}
    _put_out(b)
    _keep_dry(b, KINDS[config.kind])
    B.join(b.cells)
    while b.settle():
        B.join(b.cells)
    if KINDS[config.kind].place == "seabed" and config.kind not in DRY:
        for p in [p for p, s in b.cells.items() if s == B.AIR]:
            b.drop(*p)                     # the sea fills these
    x0, y0, z0, x1, y1, z1 = b.bounds()
    y1 = max([y1, *(p[1] for p, _, _ in b.entities)])
    size = (x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1)
    if max(size) > LIMIT:
        raise ValueError(f"{config.kind}: {size[0]}x{size[1]}x{size[2]} is over {LIMIT}")
    cells = {(x - x0, y - y0, z - z0): s for (x, y, z), s in sorted(b.cells.items())
             if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1}
    data = {(x - x0, y - y0, z - z0): d for (x, y, z), d in b.data.items()}
    entities = [((x - x0, y - y0, z - z0), turn, tags) for (x, y, z), turn, tags in b.entities]
    entry = getattr(b, "entry", None)
    return Structure(config, seed, cells, data, size, -y0, entities, b.style, (entry[0] - x0, entry[1] - z0) if entry else ())


# ---------------------------------------------------------------------------
# the file
# ---------------------------------------------------------------------------
def to_nbt(structure: Structure) -> bytes:
    """The structure as the game's structure block would save it."""
    kind = KINDS[structure.config.kind]
    if kind.group != "cities" and kind.place != "surface" and structure.ground >= 0 and (spot := _spot(structure)) not in structure.cells:
        structure.size = (structure.size[0], max(structure.size[1], spot[1] + 1), structure.size[2])
        structure.cells[spot] = AIR if kind.place == "ground" else State("water")              # it takes away the structure block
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
    entities = []
    for (x, y, z), turn, tags in structure.entities:
        pos = [x + .5, float(y), z + .5]
        entities.append({"pos": pos, "blockPos": [x, y, z], "nbt": {
            "Pos": pos, "Rotation": [nbt.Float(turn), nbt.Float(0)], "PersistenceRequired": True, **tags}})
    return nbt.dumps({"DataVersion": DATA_VERSION, "size": list(structure.size), "palette": palette,
                      "blocks": blocks, "entities": entities})


def files(structure: Structure, name: str) -> dict[str, bytes]:
    """The files of a structure by their names without an ending; those of a city lie in a folder."""
    if not structure.parts:
        return {name: to_nbt(structure)}
    from .cities import start_file
    return {f"{name}/start": to_nbt(start_file(structure, name)), **{f"{name}/{key}": to_nbt(part) for key, (_, part) in structure.parts.items()}}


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


def _spot(structure: Structure) -> tuple[int, int, int]:
    """The cell where the structure block stands: inside, so that the structure takes its place."""
    if structure.parts:
        return 0, 0, 6
    w, _, d = structure.size
    y = structure.ground + 1
    free = (AIR, State("water")) if KINDS[structure.config.kind].place == "seabed" else (AIR,)
    row = sorted(range(w), key=lambda x: abs(x - (structure.entry[0] if structure.entry else w // 2)))
    for z in range(d - 1, -1, -1):         # nearest to the front, where nothing stands
        for x in row:
            if structure.cells.get((x, y, z), AIR) in free:
                return x, y, z
    return w // 2, y, d - 1


def give_command(name: str, structure: Structure) -> str:
    """A command for a structure block that has everything filled in."""
    x, y, z = place(structure)
    full = f"{name}/start" if structure.parts else name
    return (f'/give @s structure_block[block_entity_data={{id:"structure_block",mode:"LOAD",'
            f'name:"minecraft:{full}",{"ignoreEntities:0b," if structure.entities and not structure.parts else ""}posX:{x},posY:{y},posZ:{z}}}]')


def place(structure: Structure) -> tuple[int, int, int]:
    """Where the structure begins, seen from the structure block."""
    if KINDS[structure.config.kind].place == "surface" and not structure.parts:            # this one stands on the shore
        return 1, -1 - structure.ground, 0
    if structure.ground < 0 and not structure.parts:       # it hangs over the structure block, which stays below
        return -(structure.size[0] // 2), -1 - structure.ground, -(structure.size[2] // 2)
    return tuple(-n for n in _spot(structure))


def place_command(name: str, structure: Structure) -> str:
    """A command that puts everything there at once, one step away from the player."""
    if structure.parts:
        return f"/place template minecraft:{name}/start"
    return f"/place template minecraft:{name} ~1 ~{-1 - structure.ground} ~"
