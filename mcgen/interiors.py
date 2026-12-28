"""Fills rooms that are finished but bare, and the yards around them, with what belongs to the style."""

from __future__ import annotations

from . import blocks as B
from .blocks import CLOCKWISE, OPPOSITE, SIDES
from .build import Build
from .parts import Room, furnish
from .shapes import sign
from .works import FOOD, button, dispenser

_HOME = ("bed", "shelf", "counter", "stack", "tank", "shelf:{wood}", "seat", "plant", "crafting_table", "oven", "loom", "pots", "candles", "shelves", "seat", "banner")
_FORGE = ("anvil", "blast_furnace", "grindstone", "smithing_table", "stack", "tank", "logs", "stonecutter", "armour:iron", "stack", "crafting_table", "lava_cauldron")
_MAGIC = ("shelves", "enchanting_table", "brewing_stand", "shelf", "lectern", "candles", "tank", "amethyst_block", "shelf:chiseled_bookshelf[facing={way}]", "ender_chest", "pots", "plant:crimson_fungus")
_WAR = ("armour:iron", "stack", "banner", "grindstone", "target", "bed", "armour:chainmail", "logs", "anvil", "seat", "fletching_table", "banner")
_DEAD = ("skull", "candles", "pots", "cobweb", "soul_lamp", "shelf:bone_block", "skull", "lectern", "cobweb", "cauldron", "chiseled_polished_blackstone", "candles")
_WILD = ("logs", "hay", "campfire_", "skull", "pots", "stack", "hay", "bed", "tank", "shelf:bone_block", "armour:leather", "banner")
_RICH = ("banner", "counter", "pots", "gold_", "shelves", "seat", "plant", "candles", "armour:golden", "bed", "shelf", "counter")
_SHIP = ("stack", "stack", "hay", "bed", "cartography_table", "bell_", "barrel_", "tank", "candles", "armour:leather", "logs", "crafting_table")
_LAB = ("chiseled_copper", "shelf:iron_block", "tank", "lamp_", "iron_block", "brewing_stand", "lectern", "observer[facing=south,powered=false]", "lamp_", "cauldron", "smoker", "bed", "crafting_table")
_CITY = ("shelf:{wood}", "counter", "oven", "bed", "lamp_", "plant", "tank", "shelves", "seat", "cake_", "jukebox[has_record=false]", "loom", "lamp_", "plant")

# What stands in the rooms and yards of a style.
THEMES = {
    "medieval": (_HOME, ("hay", "stack", "logs", "bench", "flowers", "cart", "scarecrow")),
    "sword": (_WAR, ("stack", "target_", "logs", "hay", "weapons", "banner_")),
    "elves": (_HOME[:6] + _MAGIC[:4] + _HOME[6:10], ("flowers", "bench", "flowers", "crystal", "pots_")),
    "dwarves": (_FORGE, ("ore", "stack", "ore", "cart", "logs")),
    "clouds": (_RICH, ("crystal", "flowers", "pots_", "gold")),
    "necropolis": (_DEAD, ("grave", "bones", "grave", "skulls")),
    "inferno": (_DEAD[:4] + _FORGE[:4] + _DEAD[5:9], ("bones", "fire", "skulls")),
    "orcs": (_WILD, ("bones", "fire", "hay", "logs", "weapons")),
    "marsh": (_WILD[:4] + _MAGIC[1:4] + _WILD[4:9], ("logs", "pots_", "bones", "stack")),
    "arabia": (_RICH, ("pots_", "stack", "bench", "carpets")),
    "ancient": (("pots", "candles", "shelf:chiseled_stone_bricks", "pots", "seat", "banner", "cauldron", "gold_"), ("pots_", "bench", "stack")),
    "orient": (("candles", "pots", "plant:bamboo", "seat", "bed", "shelf:{wood}", "counter", "loom", "banner", "plant"), ("pots_", "flowers", "bench", "stack")),
    "viking": (_WAR[:4] + _HOME[:8], ("logs", "stack", "weapons", "bones", "hay")),
    "pirate": (_SHIP, ("stack", "stack", "cannon", "bones", "logs")),
    "west": (_HOME + ("barrel_", "hay"), ("hay", "stack", "cart", "bones", "bench")),
    "fairy": (_HOME[:8] + ("cake_", "candles", "plant", "jukebox[has_record=false]"), ("flowers", "pots_", "bench", "flowers", "crystal")),
    "gothic": (_DEAD + ("shelves", "jukebox[has_record=false]"), ("grave", "skulls", "logs", "grave")),
    "steam": (_FORGE[:6] + _LAB[:6], ("stack", "pipes", "bench", "cart")),
    "diesel": (_FORGE + _LAB[3:6], ("stack", "pipes", "stack", "cart")),
    "modern": (_CITY, ("bench", "flowers", "bin", "bench")),
    "cyber": (_LAB + _CITY[:5], ("bin", "pipes", "bench", "stack")),
    "solar": (_CITY + ("composter[level=5]", "plant"), ("flowers", "bench", "flowers", "bin")),
    "wasteland": (_WILD[:3] + _LAB[2:5] + _HOME[:5], ("bin", "stack", "fire", "bones", "pipes")),
    "future": (_LAB, ("pipes", "crystal", "bin")),
    "alien": (("shelf:iron_block", "tank", "lamp_", "sniffer_egg[hatch=0]", "brewing_stand", "observer[facing=south,powered=false]", "shelf:amethyst_block", "chiseled_copper", "slime_block", "cauldron", "sponge", "lamp_"), ("crystal", "pipes")),
    "swarm": (("shelf:honeycomb_block", "sniffer_egg[hatch=1]", "hay", "pots", "shelf:honeycomb_block", "turtle_egg[eggs=4,hatch=0]", "cobweb", "sniffer_egg[hatch=0]", "composter[level=5]", "shelf:hay_block[axis=y]", "candles"), ("hay", "bones")),
    "living": (("bone_block[axis=y]", "shelf:nether_wart_block", "skull", "cauldron", "shelf:bone_block", "candles", "cobweb", "shelf:pink_wool", "pots", "sniffer_egg[hatch=2]"), ("bones", "skulls")),
    "whispers": (("candles", "lectern", "skull", "shelf:sculk", "soul_lamp", "shelves", "crying_obsidian", "cobweb", "chiseled_polished_blackstone", "brewing_stand", "shelf", "bed"), ("skulls", "bones", "crystal")),
    "spores": (("shelf:red_mushroom_block", "bed", "plant:red_mushroom", "stack", "brewing_stand", "shelf:brown_mushroom_block", "plant:brown_mushroom", "pots", "candles", "composter[level=5]", "seat", "counter", "plant:warped_fungus"), ("pots_", "logs")),
    "arcane": (_MAGIC + ("bed", "candles", "jukebox[has_record=false]"), ("crystal", "pots_")),
    "dreams": (("bed", "shelf:pink_wool", "jukebox[has_record=false]", "candles", "shelves", "cake_", "plant:pink_tulip", "seat", "pots", "bed:pink", "shelf:light_blue_wool", "lectern", "loom"), ("flowers", "pots_", "carpets")),
    "elements": (("brewing_stand", "shelf:raw_copper_block", "cauldron", "candles", "shelf:amethyst_block", "blast_furnace", "pots", "lectern", "bed", "raw_iron_block", "enchanting_table", "stack"), ("crystal", "ore")),
    "water": (_SHIP, ("stack", "logs", "pots_")),
    "crops": (_HOME, ("hay", "stack", "cart", "scarecrow")),
    "machines": (_HOME[:5] + _LAB[:4], ("stack", "bench")),
    "decor": (_HOME, ("bench", "flowers", "pots_")),
}
FULL = {"medieval": .62, "modern": .6, "necropolis": .5}
_OPEN = ("_door", "_trapdoor", "_fence_gate")


class Nook(Room):
    """A room of any shape: ``cells`` are the free places of its floor."""

    def __init__(self, b: Build, cells: set, y: int, h: int):
        xs, zs = [c[0] for c in cells], [c[1] for c in cells]
        super().__init__(b, min(xs), min(zs), max(xs), max(zs), y, h)
        self.cells = cells
        self.taken = {(x, z) for x in range(self.x0, self.x1 + 1) for z in range(self.z0, self.z1 + 1) if (x, z) not in cells}

    def slots(self, tall: bool = False, wide: int = 1, corner: bool = False) -> list[tuple]:
        b, found = self.b, []
        for x, z in sorted(self.cells - self.taken):
            if not b.empty(x, self.y, z):
                continue
            backs = [w for w, (dx, _, dz) in SIDES.items() if B.is_full(b.get(x + dx, self.y, z + dz).name)]
            if not backs or corner and len(backs) < 2:
                continue
            for back in backs:
                way, (bx, _, bz) = OPPOSITE[back], SIDES[back]
                side = SIDES[CLOCKWISE[way]]
                run = [(x + side[0] * i, z + side[2] * i) for i in range(wide)]
                if all(c in self.cells and c not in self.taken and b.empty(c[0], self.y, c[1]) and
                       (not tall or b.empty(c[0], self.y + 1, c[1]) and B.is_full(b.get(c[0] + bx, self.y + 1, c[1] + bz).name) and
                        "glass" not in b.get(c[0] + bx, self.y + 1, c[1] + bz).name) for c in run):
                    found.append((x, z, way))
                    break
        return found


def _rooms(b: Build) -> list[tuple]:
    """Floors below a roof with walls around: ``(cells, y, height)``."""
    roof: dict[tuple, int] = {}
    solid = {p for p, s in b.cells.items() if s != B.AIR and s.name not in B.PLANTS}
    for x, y, z in solid:
        roof[x, z] = max(y, roof.get((x, z), -99))
    level: dict[int, set] = {}
    for (x, y, z), s in b.cells.items():
        if s == B.AIR and b.empty(x, y + 1, z) and B.is_full(b.get(x, y - 1, z).name) and roof.get((x, z), -99) > y + 1 and \
                b.get(x, y - 1, z).name not in ("water", "lava", "magma_block", "farmland"):
            level.setdefault(y, set()).add((x, z))
    found = []
    for y, cells in sorted(level.items()):
        left = set(cells)
        while left:
            part, queue = set(), [left.pop()]
            while queue:
                x, z = queue.pop()
                part.add((x, z))
                for dx, _, dz in SIDES.values():
                    if (x + dx, z + dz) in left:
                        left.discard((x + dx, z + dz)), queue.append((x + dx, z + dz))
            if len(part) < 8:
                continue
            walled = 0                     # how much of its edge is wall
            edge = [(x + dx, z + dz) for x, z in part for dx, _, dz in SIDES.values() if (x + dx, z + dz) not in part]
            walled = sum((x, y, z) in solid or (x, y + 1, z) in solid for x, z in edge)
            if walled < .72 * len(edge):
                continue
            heights = []
            for x, z in part:
                h = 1
                while h < 14 and (x, y + h, z) not in solid:
                    h += 1
                heights.append(h)
            found.append((part, y, sorted(heights)[len(heights) // 2]))
    return found


def _kept(b: Build, cells: set, y: int) -> set:
    """Places that have to stay free: before doors, ladders, chests and all that is used."""
    keep = set()
    for x, z in cells:
        for way, (dx, _, dz) in SIDES.items():
            near, up = b.get(x + dx, y, z + dz), b.get(x + dx, y + 1, z + dz)
            if near.name.endswith(_OPEN) or near.name in ("ladder", "scaffolding", "vine") or up.name in ("ladder", "lever") or up.name.endswith("_button"):
                keep.add((x, z))
                keep.add((x - dx, z - dz))
            elif near.name in ("chest", "barrel", "trapped_chest", "lectern", "command_block", "piston", "sticky_piston", "piston_head", "spawner") or \
                    near.name.endswith(("_stairs", "_bed")) and near.get("half", "bottom") == "bottom":
                keep.add((x, z))
            elif (x + dx, z + dz) not in cells and near.name == "air" and up.name == "air":            # a way out
                keep.add((x, z))
        if b.get(x, y - 1, z).name in ("piston", "sticky_piston", "dispenser", "command_block", "redstone_wire") or \
                any(b.get(x, y + i, z).name in ("ladder", "chain") for i in (1, 2)):
            keep.add((x, z))
    return keep & cells


def _open_to(b: Build, cells: set, y: int) -> bool:
    """Whether there is a way in: a door, a ladder, an arch or steps."""
    for x, z in cells:
        if any(b.get(x, y + i, z).name in ("ladder", "scaffolding", "bubble_column") for i in (-1, 1, 2)) or b.get(x, y - 1, z).name.endswith("_trapdoor"):
            return True
        for dx, _, dz in SIDES.values():
            if (x + dx, z + dz) in cells:
                continue
            near, up, top = (b.get(x + dx, y + i, z + dz).name for i in range(3))
            if near.endswith(_OPEN) and near != "iron_trapdoor" or near in ("ladder", "scaffolding", "vine", "bubble_column") or \
                    up == "air" and (near == "air" and any(not b.empty(x + dx, y - i, z + dz) for i in (1, 2, 3)) or near.endswith(("_stairs", "_carpet", "_pressure_plate", "_slab")) and top == "air"):
                return True
    return False


_SOFT = B.PLANTS | {"air", "ladder", "torch", "wall_torch", "soul_wall_torch", "rail", "powered_rail", "snow", "vine", "cobweb", "water", "chain", "lever", "moss_carpet",
                    "bubble_column", "scaffolding", "redstone_wire"}
_SOFT_ENDS = ("_door", "_carpet", "_button", "_banner", "_sign", "_fence_gate", "_torch", "_trapdoor", "_pressure_plate")


def _walked(b: Build) -> set:
    """All places one can walk or climb to from outside."""
    cells, hard, low, climb = b.cells, set(), set(), set()
    for p, s in cells.items():
        name = s.name
        if name in _SOFT:
            if name in ("ladder", "scaffolding", "water"):
                climb.add(p)
        elif not name.endswith(_SOFT_ENDS):
            hard.add(p)
            if name.endswith("_slab") and s.get("type", "bottom") == "bottom" or name.endswith("_stairs") and s.get("half", "bottom") == "bottom":
                low.add(p)

    def stands(x, y, z) -> bool:
        p, under = (x, y, z), (x, y - 1, z)
        if p in hard and p not in low or (x, y + 1, z) in hard:
            return False
        return under in hard or p in low or y <= 1 and under not in cells or p in climb or under in climb

    x0, y0, z0, x1, y1, z1 = b.bounds()
    x0, z0, x1, z1, y1 = x0 - 1, z0 - 1, x1 + 1, z1 + 1, y1 + 1
    queue = [(x, 1, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if x in (x0, x1) or z in (z0, z1)]
    seen = set(queue)
    ways = [(dx, dz) for dx, _, dz in SIDES.values()]
    while queue:
        x, y, z = queue.pop()
        near = []
        for dx, dz in ways:
            xx, zz = x + dx, z + dz
            if not (x0 <= xx <= x1 and z0 <= zz <= z1) or (xx, y + 1, zz) in hard:
                continue
            if (x, y + 2, z) not in hard:
                near.append((xx, y + 1, zz))
            for yy in (y, y - 1, y - 2, y - 3):
                near.append((xx, yy, zz))
                if (xx, yy, zz) in hard:
                    break
        for dy in (1, -1):
            if (x, y, z) in climb or (x, y + dy, z) in climb:
                near.append((x, y + dy, z))
        for p in near:
            if p not in seen and y0 <= p[1] <= y1 and stands(*p):
                seen.add(p)
                queue.append(p)
    return seen


def _used(b: Build) -> list[tuple]:
    """The rooms that somebody can get into."""
    rooms = _rooms(b)
    seen = _walked(b)
    found = [r for r in rooms if any((x, r[1], z) in seen for x, z in r[0])]
    return found or [r for r in rooms if _open_to(b, r[0], r[1])]          # a ship at sea, or one that flies


def _whole(cells: set, taken: set) -> bool:
    """Whether one can still walk everywhere."""
    left = cells - taken
    if not left:
        return False
    queue = [next(iter(left))]
    left.discard(queue[0])
    while queue:
        x, z = queue.pop()
        for dx, _, dz in SIDES.values():
            if (x + dx, z + dz) in left:
                left.discard((x + dx, z + dz)), queue.append((x + dx, z + dz))
    return not left


def _special(room: Nook, name: str, detail: str) -> bool:
    """Things that ``furnish`` does not know; tells whether it was one."""
    b, y = room.b, room.y
    if name not in ("armour", "candles", "skull", "soul_lamp", "hay", "campfire_", "gold_", "bell_", "barrel_", "lamp_", "cake_", "bar", "cauldron", "target", "crafting_table"):
        return False
    spot = room.place(tall=name in ("lamp_", "bell_", "bar"))
    if spot is None:
        return True
    x, z, way = spot
    if name == "armour":
        held = {"iron": "iron_sword", "golden": "golden_sword", "chainmail": "stone_axe", "leather": "bow"}[detail]
        full = lambda part: {"id": f"minecraft:{detail}_{part}", "count": 1}  # noqa: E731
        b.entity(x, y, z, "armor_stand", {"south": 0, "west": 90, "north": 180, "east": 270}[way], ShowArms=True,
                 ArmorItems=[full("boots"), full("leggings"), full("chestplate"), full("helmet")], HandItems=[{"id": "minecraft:" + held, "count": 1}, {}])
    elif name == "candles":
        b.set(x, y, z, B.full(b.style.trim))
        b.set(x, y + 1, z, sign("candle", candles=b.rng.randint(1, 4), lit=True, waterlogged=False))
    elif name == "skull":
        b.set(x, y, z, "bone_block" if b.chance(.5) else B.full(b.style.stone))
        b.set(x, y + 1, z, sign(b.rng.choice(("skeleton_skull", "skeleton_skull", "wither_skeleton_skull", "zombie_head")), rotation={"south": 8, "west": 12, "north": 0, "east": 4}[way]))
    elif name == "soul_lamp":
        b.set(x, y, z, "polished_blackstone"), b.set(x, y + 1, z, "soul_lantern[hanging=false]")
    elif name == "hay":
        b.set(x, y, z, "hay_block[axis=y]")
        if b.chance(.5):
            b.set(x, y + 1, z, "hay_block[axis=x]")
    elif name == "campfire_":
        b.set(x, y, z, "campfire[lit=false,signal_fire=false]")
    elif name == "gold_":
        b.set(x, y, z, b.rng.choice(("gold_block", "raw_gold_block", "emerald_block")))
        b.set(x, y + 1, z, sign("decorated_pot", facing=way))
    elif name == "bell_":
        b.set(x, y, z, "bell[attachment=floor,facing=south,powered=false]")
    elif name == "barrel_":
        b.barrel(x, y, z, "up", "village/village_plains_house")
        b.set(x, y + 1, z, b.rng.choice(("cake[bites=0]", "potted_fern", "candle[candles=3,lit=true,waterlogged=false]")))
    elif name == "lamp_":                  # a lamp with its own switch
        b.set(x, y, z, B.full(b.style.floor)), b.set(x, y + 1, z, "redstone_lamp[lit=false]")
        b.set(x, y + 2, z, "lever[face=floor,facing=south,powered=false]")
    elif name == "cake_":
        b.set(x, y, z, b.stair(b.style.floor, way, "top")), b.set(x, y + 1, z, "cake[bites=0]")
    elif name == "bar":                    # press the button and something to eat drops out
        dispenser(b, x, y + 1, z, way, [(f, 4) for f in b.rng.sample(FOOD, 3)], "dropper" if b.chance(.5) else "dispenser")
        b.set(x, y, z, "barrel[facing=up,open=false]"), button(b, x, y + 2, z)
    else:
        b.set(x, y, z, {"cauldron": "water_cauldron[level=3]" if not b.style.hot else "lava_cauldron", "target": "target[power=0]"}.get(name, name))
    return True


def _place(room: Nook, thing: str) -> None:
    b = room.b
    name, _, detail = thing.partition(":")
    if "{way}" in detail:
        detail = detail.replace("{way}", b.rng.choice(tuple(SIDES)))
    detail = detail.replace("{wood}", B.full(b.style.floor))
    if not _special(room, name, detail):
        furnish(room, [name + (":" + detail if detail else "")])


def _try(room: Nook, thing: str, kept: set) -> bool:
    """Puts a thing in the room unless it would shut something off."""
    b, y = room.b, room.y
    before = {(x, h, z): (b.cells.get((x, h, z)), b.data.get((x, h, z))) for x, z in room.cells for h in range(y, y + room.h + 1)}
    taken, living, things = set(room.taken), len(b.entities), {c for c in room.cells if not b.empty(c[0], y, c[1])}
    _place(room, thing)
    full = {c for c in room.cells if not b.empty(c[0], y, c[1]) and not b.get(c[0], y, c[1]).name.endswith("_carpet")} | \
        {(p[0], p[2]) for p, _, _ in b.entities[living:]}
    if full - things and not full & kept and _whole(room.cells, full):
        room.taken |= full
        return True
    for p, (state, data) in before.items():
        if state is None:
            b.drop(*p)
        elif b.cells.get(p) != state:
            b.cells[p] = state
            b.data.pop(p, None)
            if data:
                b.data[p] = data
    room.taken = taken
    del b.entities[living:]
    return False


def enrich(b: Build, group: str, redstone: bool) -> None:
    """Furnishes bare rooms up to a share of their walls."""
    if group not in THEMES:
        return
    things = THEMES[group][0]
    b.rooms = _used(b)
    for cells, y, h in b.rooms:
        room = Nook(b, set(cells), y, min(h, 6))
        kept = _kept(b, cells, y)
        room.taken |= kept
        walls = [c for c in cells if any(B.is_full(b.get(c[0] + dx, y, c[1] + dz).name) for dx, _, dz in SIDES.values())]
        want = min(24, round(len(walls) * FULL.get(group, .55)))
        pool = [t for t in things]
        b.rng.shuffle(pool)
        if redstone and group not in ("necropolis", "gothic", "inferno", "dwarves", "orcs", "marsh", "clouds"):
            pool.insert(1, "bar")
        if redstone:
            pool.insert(2, "lamp_")
        done, tries = 0, 0
        while done < want and tries < want * 2 + 6:
            done += _try(room, pool[tries % len(pool)], kept)
            tries += 1
        middle = len(cells) - len(walls)
        for _ in range(min(6, middle // 14)):              # tables where there is room for them
            _try(room, "table", kept)
        if h >= 3:                         # light for the far corners
            lamps = [(p[0], p[2]) for p, s in b.cells.items() if y <= p[1] <= y + h and any(w in s.name for w in ("lantern", "torch", "froglight", "glowstone", "end_rod", "shroomlight"))]
            for x, z in sorted(cells):
                if all(abs(x - u) + abs(z - v) > 6 for u, v in lamps) and B.is_full(b.get(x, y + h, z).name) and b.empty(x, y + h - 1, z):
                    if h > 4 and b.style.light != "end_rod":
                        for i in range(1, h - 3):
                            b.set(x, y + h - i, z, "chain[axis=y]")
                        b.lamp(x, y + 3, z, hanging=True)
                    else:
                        b.lamp(x, y + h - 1, z, hanging=True)
                    lamps.append((x, z))
        if middle >= 6 and b.chance(.75):  # a rug over what is left in the middle
            free = {c for c in cells if c not in kept and b.empty(c[0], y, c[1])}
            core = {c for c in free if all((c[0] + dx, c[1] + dz) in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1))}
            for x, z in core:
                rim = any((x + dx, z + dz) not in core for dx, _, dz in SIDES.values())
                b.set(x, y, z, (b.style.dye if rim else b.style.dye2) + "_carpet")


# ---------------------------------------------------------------------------
# the yard
# ---------------------------------------------------------------------------
def _prop(b: Build, x: int, z: int, what: str) -> None:
    rng, st, put = b.rng, b.style, lambda dx, y, dz, block: b.set(x + dx, y, z + dz, block)
    if what == "hay":
        put(0, 1, 0, "hay_block[axis=x]"), put(1, 1, 0, "hay_block[axis=z]"), put(0, 2, 0, "hay_block[axis=y]")
    elif what == "stack":
        put(0, 1, 0, "barrel[facing=up,open=false]"), put(1, 1, 0, "barrel[facing=south,open=false]")
        put(0, 2, 0, B.slab(st.floor)), put(0, 1, 1, "barrel[facing=east,open=false]") if b.chance(.5) else None
    elif what == "logs":
        for dx, y in ((0, 1), (1, 1), (0, 2)):
            put(dx, y, 0, b.post("z")), put(dx, y, 1, b.post("z"))
    elif what == "bench":
        for dx in (0, 1):
            put(dx, 1, 0, b.stair(st.floor, "north"))
    elif what == "flowers":
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if st.plants and b.chance(.8) and not st.hot:
                put(dx, 0, dz, "grass_block" if st.ground not in ("moss_block", "pale_moss_block", "mud", "mycelium", "podzol") else st.ground)
                put(dx, 1, dz, rng.choice(("poppy", "cornflower", "allium", "oxeye_daisy", "azure_bluet")))
            else:
                put(dx, 1, dz, "potted_" + rng.choice(("fern", "cactus", "dead_bush")))
    elif what == "cart":
        for dz in (0, 1):
            put(0, 1, dz, "composter[level=0]" if dz else b.slab(st.floor, "top"))
        put(-1, 1, 0, sign(st.floor + "_trapdoor", facing="west", half="bottom", open=True)), put(1, 1, 0, sign(st.floor + "_trapdoor", facing="east", half="bottom", open=True))
        put(0, 2, 0, "hay_block[axis=y]")
    elif what == "scarecrow":
        put(0, 1, 0, b.fence()), put(0, 2, 0, "hay_block[axis=y]"), put(0, 3, 0, "carved_pumpkin[facing=south]")
        put(-1, 2, 0, b.fence()), put(1, 2, 0, b.fence())
    elif what == "target_":
        put(0, 1, 0, "hay_block[axis=y]"), put(0, 2, 0, "target[power=0]")
    elif what == "weapons":
        b.entity(x, 1, z, "armor_stand", rng.choice((0, 90, 180, 270)), ShowArms=True, HandItems=[{"id": "minecraft:iron_axe", "count": 1}, {}],
                 ArmorItems=[{}, {}, {"id": "minecraft:chainmail_chestplate", "count": 1}, {"id": "minecraft:iron_helmet", "count": 1}])
    elif what == "banner_":
        put(0, 1, 0, sign(st.dye + "_banner", rotation=0))
    elif what == "crystal":
        put(0, 1, 0, "amethyst_block"), put(0, 2, 0, "amethyst_cluster[facing=up]"), put(1, 1, 0, "amethyst_cluster[facing=up]")
    elif what == "pots_":
        put(0, 1, 0, "decorated_pot[facing=south]"), put(1, 1, 0, "decorated_pot[facing=west]") if b.chance(.6) else None
    elif what == "ore":
        put(0, 1, 0, rng.choice(("raw_iron_block", "raw_copper_block", "raw_gold_block"))), put(1, 1, 0, "coal_block")
        put(0, 1, 1, rng.choice(("deepslate_iron_ore", "deepslate_gold_ore", "deepslate_redstone_ore")))
    elif what == "gold":
        put(0, 1, 0, "gold_block"), put(0, 2, 0, "candle[candles=3,lit=true,waterlogged=false]")
    elif what == "grave":
        put(0, 1, 0, rng.choice(("mossy_cobblestone_wall", "stone_brick_wall", "chiseled_stone_bricks"))), put(0, 0, 1, "coarse_dirt")
    elif what == "bones":
        put(0, 1, 0, "bone_block[axis=x]"), put(1, 1, 0, "bone_block[axis=x]") if b.chance(.5) else None
    elif what == "skulls":
        put(0, 1, 0, b.fence()), put(0, 2, 0, sign("skeleton_skull", rotation=rng.randrange(16)))
    elif what == "fire":
        put(0, 1, 0, "campfire[lit=true,signal_fire=false]")
        put(-1, 1, 0, b.post("z")), put(1, 1, 0, b.post("z"))
    elif what == "cannon":
        put(0, 1, 0, "black_concrete"), put(0, 1, 1, "polished_blackstone_wall"), put(1, 1, 0, "coal_block")
    elif what == "carpets":
        for dx in (0, 1):
            for dz in (0, 1):
                put(dx, 1, dz, (st.dye if dx == dz else st.dye2) + "_carpet")
    elif what == "pipes":
        put(0, 1, 0, "waxed_cut_copper"), put(0, 2, 0, "lightning_rod[facing=up]"), put(1, 1, 0, "waxed_oxidized_cut_copper")
    elif what == "bin":
        put(0, 1, 0, "cauldron"), put(1, 1, 0, "barrel[facing=up,open=false]")


def yard(b: Build, group: str) -> None:
    """Something here and there on the bare ground outside."""
    if group not in THEMES or not THEMES[group][1]:
        return
    st, things = b.style, THEMES[group][1]
    tall: dict[tuple, int] = {}
    for x, y, z in (p for p, s in b.cells.items() if s != B.AIR and s.name not in B.PLANTS):
        tall[x, z] = max(y, tall.get((x, z), y))
    spots = [c for c, y in tall.items() if y == 0 and b.get(c[0], 0, c[1]).name == st.ground]
    x0, _, z0, x1, _, z1 = b.bounds()
    entry, b_left = getattr(b, "entry", None), max(1, len(spots) // 42)
    b.rng.shuffle(spots)
    inside = {p for p, _, _ in b.entities}
    for x, z in spots:
        if not b_left:
            break
        near = [(x + dx, z + dz) for dx in range(-2, 3) for dz in range(-2, 3)]
        if entry and abs(x - entry[0]) < 4 and z >= entry[1] - 2:
            continue
        if x - x0 < 2 or x1 - x < 3 or z - z0 < 2 or z1 - z < 3 or any(tall.get(c) != 0 for c in near) or any((c[0], 1, c[1]) in inside for c in near):
            continue
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                for y in (1, 2, 3):
                    if b.get(x + dx, y, z + dz).name in B.PLANTS:
                        b.set(x + dx, y, z + dz, "air")
        _prop(b, x, z, b.rng.choice(things))
        for c in near:
            tall[c] = 9
        b_left -= 1


PEOPLE = {"medieval": "villager", "arabia": "villager", "orient": "villager", "west": "villager", "crops": "villager", "modern": "villager", "solar": "villager",
          "steam": "villager", "fairy": "cat", "gothic": "bat", "pirate": "parrot", "viking": "villager", "sword": "villager", "diesel": "villager"}


def people(b: Build, group: str) -> None:
    """Somebody lives there."""
    if group not in PEOPLE or b.entities and any(t["id"] != "minecraft:armor_stand" for _, _, t in b.entities):
        return
    rooms = [(cells, y) for cells, y, _ in getattr(b, "rooms", None) or _used(b) if y > 0]
    b.rng.shuffle(rooms)
    for cells, y in rooms[:b.pick(1, 2, 3)]:
        free = [c for c in sorted(cells) if b.empty(c[0], y, c[1])]
        if free and (group not in ("gothic", "pirate") or b.chance(.6)):
            x, z = b.rng.choice(free)
            name = PEOPLE[group]
            job = {"VillagerData": {"type": "minecraft:plains", "profession": "minecraft:" + b.rng.choice(("none", "farmer", "librarian", "cleric", "toolsmith", "fisherman")), "level": 1}}
            b.entity(x, y, z, name, b.rng.choice((0, 90, 180, 270)), **(job if name == "villager" else {}))
