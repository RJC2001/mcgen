"""Buildings of a village: homes, workshops, farms and the like."""

from __future__ import annotations

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .parts import (Room, battlement, chimney, cone, furnish, gable, hip, house, plant, steps, surroundings)

HOME = "village/village_plains_house"


def _size(b: Build, small=(7, 7), medium=(9, 9), large=(13, 11)) -> tuple:
    w, d = b.pick(small, medium, large)
    if b.size != "small" and b.chance(.4):
        w += 2
    return w - 1, d - 1


def _smoke(b: Build, x1: int, z0: int, z1: int) -> None:
    """A chimney on the east wall, up to above the roof."""
    z = z0 + (z1 - z0) // 3
    top = b.eaves + 2
    while not all(b.empty(x1 + dx, y, z) for dx in (0, 1) for y in range(top, top + 2)):
        top += 1
    chimney(b, x1 + 1, z, 0, top + 1)
    if b.get(x1, 2, z).name == b.style.glass:
        b.set(x1, 2, z, B.full(b.style.base))


def lean_to(b: Build, x0, z0, x1, z1, high: int = 3, floor=None) -> None:
    """An open shed on posts beside a house: a floor, posts and a roof of slabs."""
    st = b.style
    b.fill(x0, 0, z0, x1, 0, z1, floor or b.aged(st.base))
    b.fill(x0, 1, z0, x1, high, z1, "air", keep=True)
    for x in (x0, x1):
        for z in (z0, z1):
            b.fill(x, 1, z, x, high, z, b.post())
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            edge = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
            b.set(x, high + 1, z, b.slab(st.trim if edge else st.roof), keep=True)


@kind("cottage")
def cottage(b: Build) -> None:
    w, d = _size(b)
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 1, 2))
    furnish(rooms[0], ["lamp", "oven", "chest:" + HOME, "crafting_table", "table", "counter", "plant",
                       *(["bed"] if len(rooms) == 1 else ["shelf"]), "barrel:" + HOME])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "bed", "chest:" + HOME, "shelf", "plant", "rug"])
    _smoke(b, w, 0, d)
    surroundings(b, 3, trees=b.pick(0, 1, 1))


@kind("town_hall")
def town_hall(b: Build) -> None:
    """A big house with a clock tower over the door."""
    st = b.style
    w, d, floors = b.pick((10, 8, 1), (14, 9, 2), (20, 11, 2))
    rooms = house(b, 0, 0, w, d, floors, 4, "side" if not st.flat else "flat", stone_first=True)
    furnish(rooms[0], ["lamp", "lectern", "shelf", "cartography_table", "chest:village/village_cartographer", "table", "banner", "plant", "bell", "shelf"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "shelves", "table", "chest:village/village_temple", "lectern", "shelf", "banner", "plant", "chest:" + HOME])
    m, z0, z1 = w // 2, d - 1, d + 3
    tall = min(23, b.top + b.pick(2, 3, 3))
    b.fill(m - 2, 0, z0, m + 2, 1, z1, b.aged(st.base))
    b.fill(m - 2, 2, z0 + 1, m + 2, tall, z1, "air"), b.ring(m - 2, z0, m + 2, z1, 2, tall, b.aged(st.stone))
    b.fill(m - 1, 2, z0, m + 1, tall, z1 - 1, "air")
    b.fill(m, 2, z0, m, 4, z0, "air")
    b.fill(m - 1, 6, z0 + 1, m + 1, 6, z1 - 1, B.full(st.floor))
    b.ring(m - 2, z0, m + 2, z1, 6, 6, B.full(st.accent))
    for y in range(6, tall):               # the wall of the house stays behind the tower
        b.fill(m - 1, y, z0, m + 1, y, z0, b.aged(st.stone))
    c = tall - 2                           # the clock
    b.fill(m - 1, c - 1, z1, m + 1, c + 1, z1, "smooth_quartz")
    b.set(m, c, z1, "black_concrete"), b.set(m, c + 1, z1, "black_concrete"), b.set(m + 1, c, z1, "black_concrete")
    for z in range(z0 + 1, z1):
        b.set(m - 2, c, z, st.glass) if z == d + 1 else None
        b.set(m + 2, c, z, st.glass) if z == d + 1 else None
    b.ring(m - 2, z0, m + 2, z1, tall, tall, B.full(st.accent))
    top = hip(b, m - 2, z0, m + 2, z1, tall + 1, st.roof if not st.flat else st.trim, st.trim, steep=True)
    b.set(m, top + 1, d + 1, "lightning_rod[facing=up]")
    b.door(m, 2, z1)
    b.set(m, 4, z1, b.mix(b.aged(st.stone)))
    for x in (m - 1, m + 1):
        b.set(x, 4, z1 + 1, State(st.dye + "_wall_banner", (("facing", "south"),)))
    steps(b, m, 1, z1 + 1, wide=1)
    b.lamp(m, 5, d + 1, hanging=True)
    b.entry = (m, z1 + 2)
    surroundings(b, 3, trees=b.pick(0, 1, 1))


@kind("blacksmith")
def blacksmith(b: Build) -> None:
    st = b.style
    w, d = b.pick((6, 6), (8, 8), (10, 10))
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 1, 2), roof="flat" if st.flat else "side", stone_first=True)
    furnish(rooms[0], ["lamp", "chest:village/village_weaponsmith", "smithing_table", "table", "crafting_table",
                       "barrel:village/village_toolsmith", "banner", *(["bed"] if len(rooms) == 1 else ["shelf"])])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "bed", "chest:village/village_armorer", "shelf", "rug"])
    # the forge: a hearth of lava, furnaces and an anvil under an open roof
    x0, x1, z1 = w + 1, w + b.pick(5, 6, 8), d
    z0 = b.pick(0, 1, 2)
    lean_to(b, x0, z0, x1, z1, 3)
    b.fill(x0, 1, z0, x1, 3, z0, b.aged(st.stone))
    mid = (x0 + x1) // 2
    b.fill(mid - 1, 1, z0 - 1, mid + 1, 3, z0 - 1, b.aged(st.stone))
    b.set(mid, 1, z0, "lava")
    b.set(mid, 2, z0, "air")
    b.set(mid, 1, z0 + 1, "iron_bars" if b.chance(.4) else b.slab(st.stone, "top"))
    b.set(mid - 1, 1, z0 + 1, "blast_furnace[facing=south,lit=true]")
    b.set(mid + 1, 1, z0 + 1, "furnace[facing=south,lit=true]")
    b.set(mid - 1, 2, z0 + 1, b.slab(st.stone))
    b.set(mid + 1, 2, z0 + 1, b.slab(st.stone))
    for y in range(3, b.top + 2):
        b.set(mid, y, z0 - 1, b.mix(b.aged(st.stone)))
    b.set(mid, b.top + 2, z0 - 1, "campfire[lit=true]")
    b.set(mid, 1, z0 + 3, "anvil[facing=west]")
    b.set(x1 - 1, 1, z1 - 1, "grindstone[face=floor,facing=south]")
    b.set(x0 + 1, 1, z1, "water_cauldron[level=3]")
    b.chest(x1 - 1, 1, z0 + 1, "south", "village/village_weaponsmith")
    b.set(x0, 1, z0 + 2, "smithing_table")
    b.lamp(mid, 3, z1 - 1, hanging=True)
    b.set(mid, 4, z1 - 1, B.full(st.floor))
    if b.size != "small":
        b.set(x1, 1, z0 + 2, "iron_block" if b.chance(.3) else "coal_block")
        b.set(x1, 1, z0 + 3, "stonecutter[facing=west]")
        b.set(x0 + 1, 1, z0 + 1, b.post("x"))
    surroundings(b, 3)


@kind("alchemist")
def alchemist(b: Build) -> None:
    st = b.style
    w, d = b.pick((6, 6), (8, 8), (10, 10))
    b.cellar = b.cellar or b.size == "large"
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 2, 2), roof="hip", high=3)
    furnish(rooms[0], ["lamp", "brewing_stand", "tank", "counter:brewing_stand", "shelf",
                       "chest:village/village_temple", "plant:warped_fungus", "pots", "brewing_stand"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed:purple", "shelves", "lectern", "chest:igloo_chest", "plant:crimson_fungus",
                       "amethyst_block", "rug"])
    # what is on the counter stands on top of it, glass of many colours in the windows
    for pos, state in list(b.cells.items()):
        if state.name == st.glass:
            b.cells[pos] = State(b.rng.choice(("purple", "magenta", "lime", st.dye)) + "_stained_glass_pane")
    _smoke(b, w, 0, d)
    # a bed of nether wart and a kettle over a fire
    gx0, gx1 = -4, -2
    for x in range(gx0 - 1, gx1 + 1):
        for z in range(1, d):
            edge = x in (gx0 - 1, gx1) or z in (1, d - 1)
            b.set(x, 0, z, B.full(st.base) if edge else "soul_sand")
            if edge:
                b.set(x, 1, z, b.slab(st.base))
            else:
                b.set(x, 1, z, f"nether_wart[age={b.rng.randint(0, 3)}]")
    x = w + 3
    b.set(x, 0, d, B.full(st.base))
    b.set(x, 1, d, "soul_campfire[lit=true]")
    b.set(x, 2, d, "water_cauldron[level=3]")
    surroundings(b, 3)


@kind("library")
def library(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 8), (10, 10), (14, 12))
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 2, 2), high=4, roof="flat" if st.flat else "side")
    for i, room in enumerate(rooms):
        if i == len(rooms) - 1:            # the table for spells in a ring of books
            cx, cz = w // 2, max(4, d // 2 - 1)
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if max(abs(dx), abs(dz)) == 2 and dz < 2 and (cx + dx, cz + dz) not in room.taken and \
                            b.empty(cx + dx, room.y, cz + dz) and room.z0 <= cz + dz:
                        b.set(cx + dx, room.y, cz + dz, "bookshelf")
                        if b.chance(.5):
                            b.set(cx + dx, room.y + 1, cz + dz, "bookshelf")
            b.set(cx, room.y, cz, "enchanting_table")
            for dx in range(-3, 4):
                for dz in range(-2, 4):
                    room.keep(cx + dx, cz + dz)
        furnish(room, ["lamp", "shelves", "shelves", "lectern", "chest:village/village_cartographer", "shelves",
                       "chiseled_bookshelf", "shelves", "shelf", "table", "shelves", "seat", "shelf"])
    surroundings(b, 3, trees=1)


@kind("tavern")
def tavern(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 8), (12, 10), (16, 12))
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 2, 2), high=b.pick(3, 3, 4), roof="flat" if st.flat else "side")
    room, y = rooms[0], rooms[0].y
    # the bar along the back
    for x in range(2, w - 1):
        if (x, 1) not in room.taken:
            b.set(x, y, 1, State("barrel", (("facing", "south"),)))
            if b.chance(.6):
                b.set(x, y + 1, 1, State("barrel", (("facing", "south"),)) if b.chance(.5) else "bookshelf")
            room.keep(x, 1)
        room.keep(x, 2)
    for x in range(3, w - 1):
        b.set(x, y, 3, b.stair(st.floor, "north", "top"))
        room.keep(x, 3)
    b.set(4, y + 1, 3, "brewing_stand")
    b.set(w - 3, y + 1, 3, "cake")
    for x in range(2, w - 1, 4):           # tables with benches
        for z in range(5, d - 1, 3):
            if (x, z) in room.taken or (x + 1, z) in room.taken:
                continue
            b.set(x, y, z, b.fence())
            b.set(x, y + 1, z, State(st.floor + "_pressure_plate"))
            for s in (-1, 1):
                if (x + s, z) not in room.taken and b.empty(x + s, y, z) and 0 < x + s < w:
                    b.set(x + s, y, z, b.stair(st.floor, "west" if s < 0 else "east"))
                    room.keep(x + s, z)
            room.keep(x, z)
    furnish(room, ["lamp", "oven", "chest:" + HOME, "banner", "note_block", "plant"])
    for up in rooms[1:]:
        furnish(up, ["lamp", "bed", "bed", "bed", "chest:" + HOME, "bed", "shelf", "bed", "plant", "barrel:" + HOME])
    _smoke(b, w, 0, d)
    mid = w // 2                           # the sign of the house
    b.set(mid + 3, 4, d + 1, b.fence())
    b.set(mid + 3, 3, d + 1, "lantern[hanging=true]")
    for x in range(0, 3):
        b.set(x, 1, d + 2, State("barrel", (("facing", "up"),)) if x != 1 else "hay_block")
        b.set(x, 0, d + 2, st.path)
    surroundings(b, 2)


@kind("bakery")
def bakery(b: Build) -> None:
    w, d = _size(b)
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 1, 2), roof="flat" if b.style.flat else "")
    furnish(rooms[0], ["lamp", "oven", "oven", "counter:cake", "hay_block", "plant:composter", "barrel:" + HOME,
                       "crafting_table", "hay_block", "oven"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "chest:" + HOME, "shelf", "table", "rug"])
    _smoke(b, w, 0, d)
    for i, z in enumerate(range(1, d, 2)):
        b.set(-1, 1, z, "hay_block[axis=" + ("x" if i % 2 else "y") + "]")
        b.set(-1, 0, z, b.style.path)
        if i % 2 == 0:
            b.set(-1, 1, z + 1, State("barrel", (("facing", "up"),)))
            b.set(-1, 0, z + 1, b.style.path)
    surroundings(b, 3, trees=1)


@kind("cartographer")
def cartographer(b: Build) -> None:
    w, d = _size(b)
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 2, 2), roof="flat" if b.style.flat else "front")
    furnish(rooms[0], ["lamp", "cartography_table", "chest:village/village_cartographer", "table", "lectern",
                       "shelves", "banner", "ender_chest", "counter"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed:light_blue", "chest:village/village_cartographer", "shelf", "lodestone", "rug"])
    surroundings(b, 3, trees=1)


@kind("mason")
def mason(b: Build) -> None:
    st = b.style
    w, d = _size(b)
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 1, 2), stone_first=True, roof="flat" if st.flat else "")
    furnish(rooms[0], ["lamp", "stonecutter", "chest:village/village_mason", "stonecutter", "table",
                       *(["bed"] if len(rooms) == 1 else []), "pots", "crafting_table", "furnace"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "chest:village/village_mason", "shelf", "pots", "rug"])
    # the yard with cut stone
    kinds = ["polished_andesite", "polished_granite", "polished_diorite", "chiseled_stone_bricks", "bricks",
             B.full(st.stone), "cut_copper", "quartz_pillar[axis=y]", "white_glazed_terracotta"]
    x0 = w + 2
    for x in range(x0, x0 + b.pick(3, 4, 5)):
        for z in range(1, d + 1):
            b.set(x, 0, z, "gravel" if b.chance(.6) else st.path)
            if (x - x0) % 2 == 0 and z % 3 != 0:
                pile = b.rng.choice(kinds)
                for y in range(1, 1 + b.rng.randint(1, 2)):
                    b.set(x, y, z, pile)
    surroundings(b, 2)


@kind("tailor")
def tailor(b: Build) -> None:
    st = b.style
    w, d = _size(b)
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 1, 2))
    wool = lambda: b.rng.choice(list(("white", "red", "blue", "yellow", "lime", "purple", st.dye, st.dye2)))  # noqa: E731
    furnish(rooms[0], ["lamp", "loom", "loom", "chest:village/village_shepherd", "shelf:" + wool() + "_wool",
                       "shelf:" + wool() + "_wool", "table", "banner:" + wool(), "shelf:" + wool() + "_wool"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed:" + wool(), "bed:" + wool(), "chest:village/village_shepherd", "loom", "rug"])
    # lines with cloth hung to dry
    x0 = w + 2
    long = b.pick(3, 5, 6)
    for z in (1, min(d, 5)):
        for x in range(x0, x0 + long):
            b.set(x, 3, z, b.fence())
            if x in (x0, x0 + long - 1):
                b.fill(x, 1, z, x, 2, z, b.fence())
            else:
                b.set(x, 2, z + 1, "air")
                b.set(x, 3, z + 1, State(wool() + "_wall_banner", (("facing", "south"),)))
    surroundings(b, 3)


@kind("butcher")
def butcher(b: Build) -> None:
    w, d = b.pick((6, 6), (8, 8), (10, 10))
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 1, 2), stone_first=True)
    furnish(rooms[0], ["lamp", "oven:smoker", "smoker", "chest:village/village_butcher", "counter", "table",
                       "barrel:village/village_butcher", "tank", *(["bed"] if len(rooms) == 1 else [])])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "bed", "chest:village/village_butcher", "shelf", "rug"])
    _smoke(b, w, 0, d)
    pen(b, w + 3, 0, w + b.pick(8, 10, 12), d)
    surroundings(b, 2)


def pen(b: Build, x0, z0, x1, z1) -> None:
    """A fenced yard with a gate, a trough and hay."""
    st = b.style
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, 0, z, b.rng.choice((st.ground, st.ground, "coarse_dirt")) if not st.hot else st.ground)
    b.ring(x0, z0, x1, z1, 1, 1, b.fence())
    mid = (x0 + x1) // 2
    b.set(mid, 1, z1, State(st.floor + "_fence_gate", (("facing", "south"),)))
    for x in range(x0 + 1, min(x0 + 3, x1)):
        b.set(x, 1, z0 + 1, "cauldron" if st.hot else "water_cauldron[level=3]")
    b.set(x1 - 1, 1, z0 + 1, "hay_block")
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        b.set(x, 1, z, b.post())
        b.lamp(x, 2, z)


@kind("farm")
def farm(b: Build) -> None:
    st = b.style
    w, d = b.pick((10, 8), (14, 11), (19, 16))
    crops = b.rng.sample(["wheat", "carrots", "potatoes", "beetroots"], 3)
    if st.hot:
        crops = ["nether_wart"] * 3
    for x in range(w + 1):
        for z in range(d + 1):
            if x in (0, w) or z in (0, d):
                b.set(x, 0, z, b.post("x" if z in (0, d) else "z") if not (x in (0, w) and z in (0, d)) else b.post())
                continue
            if x % 5 == 0:
                b.set(x, 0, z, "soul_sand" if st.hot else "water")
                if z == d // 2 and not st.hot:
                    b.set(x, 1, z, b.slab(st.floor))
                continue
            name = crops[(x // 5) % 3]
            age = b.rng.randint(1, 3) if name in ("nether_wart", "beetroots") else b.rng.randint(3, 7)
            b.set(x, 0, z, "soul_sand" if st.hot else "farmland[moisture=7]")
            b.set(x, 1, z, State(name, (("age", str(age)),)))
    if not st.hot:                         # a scarecrow in the middle
        x, z = w // 2 + (1 if (w // 2) % 5 == 0 else 0), d // 2
        b.set(x, 0, z, st.path if B.is_full(st.path) else "coarse_dirt")
        b.set(x, 1, z, b.fence())
        b.set(x, 2, z, "hay_block")
        for s in (-1, 1):
            b.set(x + s, 2, z, b.fence())
        b.set(x, 3, z, "carved_pumpkin[facing=south]")
    # a shed for the tools
    if b.size != "small":
        x0 = w + 2
        lean_to(b, x0, 1, x0 + 4, 6)
        b.fill(x0 + 1, 1, 1, x0 + 3, 3, 1, B.full(st.floor))
        b.set(x0 + 1, 1, 2, "composter[level=5]")
        b.chest(x0 + 2, 1, 2, "south", HOME)
        b.set(x0 + 3, 1, 2, "hay_block")
        b.set(x0 + 3, 2, 2, "hay_block")
        b.set(x0 + 3, 1, 3, "hay_block[axis=z]")
        b.set(x0 + 4, 1, 2, State("barrel", (("facing", "up"),)))
    for x, z in ((0, 0), (w, 0), (0, d), (w, d)):
        b.set(x, 1, z, b.fence())
        b.lamp(x, 2, z)
    b.entry = None
    surroundings(b, 2)


@kind("stable")
def stable(b: Build) -> None:
    st = b.style
    n = b.pick(2, 3, 5)
    w, d = n * 4, b.pick(6, 7, 8)
    b.fill(0, 0, 0, w, 0, d, [(st.path if B.is_full(st.path) else "coarse_dirt", 3), ("coarse_dirt", 1)])
    b.fill(0, 1, 0, w, 4, d, "air")
    b.fill(0, 1, 0, w, 4, 0, st.wall)
    for x in range(0, w + 1, 4):
        b.fill(x, 1, 0, x, 4, 0, b.post())
        b.fill(x, 1, d, x, 4, d, b.post())
        b.fill(x, 1, 1, x, 1, d - 1, b.fence())
        b.set(x, 1, 4, b.post())
        b.fill(x, 2, 4, x, 4, 4, b.fence())
    for x in (0, w):
        b.fill(x, 1, 1, x, 4, 4, st.wall)
        b.fill(x, 4, 1, x, 4, d - 1, b.beam("z"))
    b.fill(1, 4, d, w - 1, 4, d, b.beam("x"))
    b.fill(1, 4, 2, w - 1, 4, 2, b.beam("x"))
    for x in range(0, w, 4):
        b.set(x + 1, 1, 4, b.fence())
        b.set(x + 2, 1, 4, State(st.floor + "_fence_gate", (("facing", "south"),)))
        b.set(x + 3, 1, 4, b.fence())
        b.set(x + 1, 1, 1, "hay_block")
        b.set(x + 3, 1, 1, "cauldron" if st.hot else "water_cauldron[level=3]")
        b.set(x + 2, 2, 0, st.glass)
        if b.chance(.5):
            b.set(x + 1, 2, 1, "hay_block[axis=x]")
        b.lamp(x + 2, 3, 2, hanging=True)
    b.fill(1, 1, 5, w - 1, 1, d - 1, "air")
    for z in range(5, d):
        b.set(0, 1, z, b.fence())
        b.set(w, 1, z, b.fence())
    b.chest(1, 1, d - 1, "east", "village/village_tannery")
    b.set(w - 1, 1, d - 1, "hay_block")
    if st.flat:
        b.fill(0, 5, 0, w, 5, d, B.full(st.base))
        battlement(b, 0, 0, w, d, 6, st.trim)
    else:
        gable(b, 0, 0, w, d, 5, st.roof, st.trim, st.wall)
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("greenhouse")
def greenhouse(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 6), (12, 8), (16, 10))
    glass = "glass" if b.chance(.6) else st.dye2 + "_stained_glass"
    b.fill(0, 0, 0, w, 0, d, b.aged(st.base))
    b.fill(0, 1, 0, w, 4, d, "air")
    b.ring(0, 0, w, d, 1, 1, b.aged(st.base))
    b.ring(0, 0, w, d, 2, 4, glass)
    for x in range(0, w + 1, 4):
        for z in (0, d):
            b.fill(x, 1, z, x, 4, z, b.post())
    for x in (0, w):
        b.fill(x, 1, d // 2, x, 4, d // 2, b.post())
    b.ring(0, 0, w, d, 4, 4, b.beam("x"))
    b.fill(0, 4, 1, 0, 4, d - 1, b.beam("z"))
    b.fill(w, 4, 1, w, 4, d - 1, b.beam("z"))
    a, c, y = 0, d, 5
    while a <= c:                          # a glass roof with ribs
        for x in range(w + 1):
            for z in {a, c}:
                b.set(x, y, z, b.beam("x") if a == c else B.full(st.floor) if x % 4 == 0 else glass)
            for z in range(a + 1, c):
                b.set(x, y, z, glass if x in (0, w) else "air")
        a, c, y = a + 1, c - 1, y + 1
    mid = w // 2
    b.set(mid, 1, d, "air")
    b.door(mid, 1, d)
    b.set(mid, 3, d, b.beam("x"))
    soil = "podzol" if not st.hot else st.ground
    pots = ["fern", "poppy", "blue_orchid", "allium", "red_tulip", "oxeye_daisy", "cornflower", "azalea",
            "flowering_azalea", "sweet_berry_bush", "torchflower", "pink_petals", "short_grass"]
    if st.hot:
        pots = ["crimson_roots", "warped_roots", "crimson_fungus", "warped_fungus"]
        soil = "crimson_nylium"
    for z in (*range(1, d, 3), *range(2, d, 3)):
        for x in range(1, w):
            if z >= d - 1 or abs(x - mid) < 1:
                continue
            b.set(x, 0, z, soil)
            if b.chance(.85):
                plant(b, x, 1, z, b.rng.choice(pots))
    b.set(1, 1, d - 1, "composter[level=6]")
    b.chest(w - 1, 1, d - 1, "west", HOME)
    b.lamp(mid, y - 2, d // 2, hanging=True)
    b.entry = (mid, d + 1)
    surroundings(b, 3)


@kind("market")
def market(b: Build) -> None:
    st = b.style
    side = b.pick(12, 17, 23)
    b.fill(0, 0, 0, side, 0, side, [(st.path if B.is_full(st.path) else "gravel", 5), (B.full(st.base), 3),
                                   ("gravel", 1)])
    goods = [["pumpkin", "melon", "hay_block"], ["barrel[facing=up]", "barrel[facing=up]", "beehive"],
             ["decorated_pot", "potted_poppy", "potted_blue_orchid"], ["bookshelf", "cartography_table", "lectern"],
             ["white_wool", "red_wool", "lime_wool"], ["cake", "smoker", "barrel[facing=up]"],
             ["amethyst_block", "raw_gold_block", "lapis_block"]]
    dyes = ["red", "blue", "yellow", "lime", "orange", "purple", "cyan", st.dye]
    b.rng.shuffle(goods)
    b.rng.shuffle(dyes)
    spots = [(x, z) for x in range(1, side - 3, 6) for z in range(1, side - 3, 6)]
    centre = side // 2
    spots = [s for s in spots if b.size == "small" or abs(s[0] + 2 - centre) > 3 or abs(s[1] + 1 - centre) > 3]
    for i, (x0, z0) in enumerate(spots):
        dye = dyes[i % len(dyes)]
        for x in (x0, x0 + 4):
            for z in (z0, z0 + 3):
                b.fill(x, 1, z, x, 3, z, b.fence())
        for x in range(x0, x0 + 5):
            for z in range(z0 - 1, z0 + 5):
                cloth = (dye if (x - x0) % 2 == 0 else "white") + "_wool"
                if z in (z0 - 1, z0 + 4):
                    b.set(x, 3, z, cloth if b.empty(x, 3, z) else b.get(x, 3, z))
                else:
                    b.set(x, 4, z, cloth)
        things = goods[i % len(goods)]
        for x in range(x0 + 1, x0 + 4):
            b.set(x, 1, z0 + 3, b.stair(st.floor, "north", "top"))
            b.set(x, 1, z0, b.rng.choice(things))
            if b.chance(.6) and "lectern" not in things:
                small = [t for t in things if t.startswith(("potted", "cake", "decorated"))]
                b.set(x, 2, z0 + 3, b.rng.choice(small or things))
        b.barrel(x0 + 1, 1, z0 + 1, "up", HOME)
        b.set(x0 + 2, 3, z0 + 1, "lantern[hanging=true]")
    if b.size != "small":
        _well(b, centre, centre)
    b.entry = None
    surroundings(b, 1)


def _well(b: Build, x, z) -> None:
    st = b.style
    b.fill(x - 1, 0, z - 1, x + 1, 1, z + 1, b.aged(st.stone))
    b.set(x, 0, z, "lava" if st.hot else "water")
    b.set(x, 1, z, "air")
    for dx in (-1, 1):
        for dz in (-1, 1):
            b.fill(x + dx, 2, z + dz, x + dx, 3, z + dz, b.fence())
    hip(b, x - 1, z - 1, x + 1, z + 1, 5, st.roof, st.trim, over=1)
    b.set(x, 3, z, "chain[axis=y]")
    b.set(x, 4, z, B.full(st.roof))


@kind("warehouse")
def warehouse(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 8), (12, 10), (16, 14))
    rooms = house(b, 0, 0, w, d, floors=1, high=b.pick(4, 5, 6), roof="flat" if st.flat else "front", lift=1,
                  stone_first=False, gap=4)
    room, y, mid = rooms[0], rooms[0].y, w // 2
    b.fill(mid - 1, y, d, mid + 1, y + 2, d, "air")          # a wide gate
    for s in (-1, 1):
        b.door(mid + s if s < 0 else mid, y, d, hinge="left" if s < 0 else "right")
    b.fill(mid + 1, y, d, mid + 1, y + 2, d, b.post())
    b.fill(mid - 2, y, d, mid - 2, y + 2, d, b.post())
    b.fill(mid - 1, y + 2, d, mid, y + 2, d, b.beam("x"))
    b.set(mid - 1, 1, d + 1, b.stair(st.base, "north"))
    for x in range(mid - 1, mid + 2):
        for z in range(1, d):
            room.keep(x, z)
    for x in (*range(2, mid - 1, 3), *range(mid + 3, w - 1, 3)):     # rows of goods
        for z in range(1, d - 1):
            if z % 4 == 3:
                continue
            for dy in range(b.rng.randint(1, min(3, room.h - 1))):
                pick = b.rng.random()
                if pick < .12:
                    b.chest(x, y + dy, z, "east" if x < mid else "west", HOME)
                    break
                b.set(x, y + dy, z, b.rng.choice(("barrel[facing=up]", "barrel[facing=south]", "hay_block",
                                                 B.full(st.floor), "barrel[facing=up]")))
            room.keep(x, z)
    furnish(room, ["lamp"])
    # a hoist over the gate
    b.fill(mid, room.y + room.h + 1, d + 1, mid, room.y + room.h + 1, d + 2, b.beam("z"))
    for dy in range(2):
        b.set(mid, room.y + room.h - dy, d + 2, "chain[axis=y]")
    b.set(mid, room.y + room.h - 2, d + 2, "barrel[facing=up]")
    surroundings(b, 2)


@kind("fisher", ("beach", "swamp", "mangrove", "taiga", "jungle", "plains", "snowy", "lush_caves"))
def fisher(b: Build) -> None:
    st = b.style
    w, d = b.pick((6, 6), (8, 7), (10, 8))
    far = b.pick(6, 8, 11)                 # a pond in front, crossed by a pier
    liquid = "lava" if st.hot else "water"
    x0, x1 = -3, w + 3
    for x in range(x0, x1 + 1):
        for z in range(d + 1, d + far + 1):
            round_ = ((x - w / 2) / (w / 2 + 3.6)) ** 4 + ((z - d - 1) / (far - .2)) ** 4
            if round_ <= 1:
                edge = round_ > .72
                b.set(x, -2, z, st.under)
                b.set(x, -1, z, st.under if edge else liquid)
                b.set(x, 0, z, liquid)
                b.set(x, 1, z, "air")
                if not st.hot and not edge and b.chance(.1):
                    b.set(x, 1, z, "lily_pad")
    rooms = house(b, 0, 0, w, d, floors=1, lift=2, roof="flat" if st.flat else "side")
    furnish(rooms[0], ["lamp", "barrel:village/village_fisher", "bed:blue", "chest:village/village_fisher", "oven",
                       "table", "barrel:village/village_fisher", "crafting_table", "tank"])
    mid = w // 2
    for z in range(d + 1, d + far):        # the pier
        for x in range(mid - 1, mid + 2):
            b.set(x, 1, z, b.slab(st.floor, "top"))
            b.set(x, 2, z, "air")
            if x != mid and (z - d) % 3 == 1:
                b.fill(x, -1, z, x, 1, z, b.post())
                b.set(x, 2, z, b.fence())
    b.lamp(mid - 1, 3, d + 1 + 3 * ((far - 2) // 3))
    b.set(mid, 2, d + 1, b.stair(st.floor, "north"))
    b.set(mid + 1, 2, d + 2, "barrel[facing=up]")
    b.entry = None
    b.set(-2, 1, 2, b.fence())             # a rack with nets
    b.set(-2, 1, 5, b.fence())
    b.set(-2, 2, 2, b.fence())
    b.set(-2, 2, 5, b.fence())
    for z in range(2, 6):
        b.set(-2, 3, z, b.fence())
    for z in (3, 4):
        b.set(-2, 2, z, "cobweb")
        b.set(-2, 0, z, st.ground)
    surroundings(b, 2, trees=0)


@kind("mill")
def mill(b: Build) -> None:
    st = b.style
    r = b.pick(3, 4, 5)
    high = b.pick(9, 12, 16)
    cx = cz = 0
    # a tower that grows narrower
    for y in range(0, high + 1):
        rr = r + .4 - 1.3 * y / high
        body = b.aged(st.base) if y < high * .35 else st.wall
        b.disc(cx, cz, rr, y, y, body, inner=rr - 1)
        b.disc(cx, cz, rr - 1, y, y, "air" if y else B.full(st.floor), keep=True)
    for level in range(5, high - 1, 5):    # floors
        rr = r + .4 - 1.3 * level / high - 1
        b.disc(cx, cz, rr, level, level, B.full(st.floor))
    for y in range(1, 5 * ((high - 2) // 5) + 1):
        b.set(1 - r + 1, y, 0, "ladder[facing=east]")
        b.set(1 - r, y, 0, B.full(st.floor))
        b.set(2 - r, y + 1, 0, "air")
    b.disc(cx, cz, r + .2, high + 1, high + 1, b.beam("x"))
    top = cone(b, cx, cz, r - .7, high + 2, st.roof, st.trim, rise=1.0)
    front = r
    b.set(0, 1, front, "air")
    b.set(0, 0, front, B.full(st.base))
    for y in (1, 2, 3):
        for x in (-1, 0, 1):
            b.set(x, y, front, b.post() if x else "air")
    b.set(0, 3, front, b.beam("x"))
    b.door(0, 1, front)
    room = Room(b, 1 - r + 1, 1 - r + 1, r - 2, r - 2, 1, 4)
    room.keep(2 - r, 0)
    room.keep(3 - r, 0)
    room.keep(0, r - 2)
    room.keep(0, r - 3)
    furnish(room, ["grindstone", "hay_block", "chest:" + HOME, "hay_block", "barrel:" + HOME])
    b.lamp(1, 4, 0, hanging=True)
    # the sails
    hub = high - 2
    long = b.pick(5, 7, 9)
    fz = front + 1
    b.fill(0, hub, front - 2, 0, hub, fz, b.post("z"))
    slant = b.chance(.5)
    for i in range(1, long + 1):
        for k, (dx, dy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)) if slant else
                                     ((1, 0), (0, 1), (-1, 0), (0, -1))):
            step = i * .75 if slant else i
            x, y = round(dx * step), hub + round(dy * step)
            if y < 1:
                continue
            b.set(x, y, fz, b.fence())
            if i > 1:
                ax, ay = ((dx, 0) if k % 2 == 0 else (0, dy)) if slant else (dy, -dx)
                for m in (1, 2) if not slant else (1,):
                    if y + ay * m > 0 and b.empty(x + ax * m, y + ay * m, fz):
                        b.set(x + ax * m, y + ay * m, fz, "white_wool" if (i + m) % 4 else st.dye + "_wool")
    b.set(0, hub, fz, b.beam("z"))
    b.entry = (0, front + 1)
    b.mill_top = top
    surroundings(b, 2)


@kind("church")
def church(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 11), (10, 15), (12, 20))
    high = b.pick(5, 6, 7)
    stone = b.aged(st.stone)
    b.fill(0, 0, 0, w, 1, d, b.aged(st.base))
    b.fill(1, 1, 1, w - 1, 1, d - 1, B.full(st.accent))
    b.fill(1, 2, 1, w - 1, 1 + high, d - 1, "air")
    b.ring(0, 0, w, d, 2, 1 + high, stone)
    mid = w // 2
    panes = [c + "_stained_glass_pane" for c in (st.dye, st.dye2, "yellow", "light_blue")]
    for z in range(3, d - 1, 4):
        for x, out in ((0, -1), (w, 1)):
            for y in range(3, high + 1):
                b.set(x, y, z, b.rng.choice(panes))
            b.fill(x + out, 0, z + 2, x + out, high - 1, z + 2, stone)     # buttresses
            b.set(x + out, high, z + 2, b.stair(st.stone, "east" if out < 0 else "west"))
    for dx, top in ((-1, high), (0, high + 1), (1, high)):
        for y in range(4, top + 1):
            b.set(mid + dx, y, 0, b.rng.choice(panes))
    if st.flat:
        b.fill(0, high + 2, 0, w, high + 2, d, B.full(st.base))
        battlement(b, 0, 0, w, d, high + 3, st.trim)
    else:
        b.fill(1, high + 2, 1, w - 1, high + 2, d - 1, "air")
        gable(b, 0, 0, w, d, high + 2, st.roof, st.trim, stone, along="z")
    # pews, a carpet and the altar
    for z in range(1, d):
        b.set(mid, 2, z, st.dye + "_carpet")
        if 5 <= z <= d - 5 and z % 2:
            for x in (*range(2, mid - 1), *range(mid + 2, w - 1)):
                b.set(x, 2, z, b.stair(st.floor, "south"))
    b.fill(mid - 2, 2, 1, mid + 2, 2, 2, b.slab(st.stone))
    b.set(mid, 2, 1, "gold_block" if b.chance(.3) else "chiseled_stone_bricks")
    b.set(mid, 3, 1, "brewing_stand")
    for s in (-2, 2):
        b.set(mid + s, 2, 1, B.full(st.stone))
        b.set(mid + s, 3, 1, "candle[candles=3,lit=true]")
    b.set(mid + 1, 2, 3, "lectern[facing=south]")
    b.chest(1, 2, 1, "south", "village/village_temple")
    for z in range(4, d - 3, 5):
        for x in (1, w - 1):
            b.torch(x, 5, z + 1, "east" if x == 1 else "west")
    # the tower over the door
    r, tall = b.pick(2, 2, 3), high + b.pick(6, 8, 9)
    z0, z1 = d - r, d + r
    b.fill(mid - r, 0, z0, mid + r, 1, z1, b.aged(st.base))
    b.ring(mid - r, z0, mid + r, z1, 2, tall, stone)
    b.fill(mid - r + 1, 2, z0 + 1, mid + r - 1, tall, z1 - 1, "air")
    b.fill(mid - 1 if r > 2 else mid, 2, z0, mid + 1 if r > 2 else mid, 4, z0, "air")
    b.set(mid, 2, z0, st.dye + "_carpet")
    b.fill(mid - r + 1, high + 2, z0 + 1, mid + r - 1, high + 2, z1 - 1, B.full(st.floor))
    for dx, dz in ((-r, 0), (r, 0), (0, r), (0, -r)):
        b.fill(mid + dx, tall - 2, d + dz, mid + dx, tall - 1, d + dz, "air")
    b.fill(mid - r + 1, tall, d, mid + r - 1, tall, d, b.beam("x"))
    b.set(mid, tall - 1, d, "bell[attachment=ceiling,facing=south]")
    top = hip(b, mid - r, z0, mid + r, z1, tall + 1, st.roof if not st.flat else st.trim, st.trim, steep=True)
    b.set(mid, top + 1, d, "lightning_rod[facing=up]")
    b.door(mid, 2, z1)
    b.set(mid, high, z1, panes[0])
    steps(b, mid, 1, z1 + 1, wide=1)
    b.entry = (mid, z1 + 2)
    surroundings(b, 2, lamps=2)
