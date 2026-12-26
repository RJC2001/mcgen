"""The Wild West: a street of false fronts, a mine, wagons and tipis."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import Room, furnish, house, surroundings
from .shapes import dress, land, rock, sign

WILD = ("badlands", "desert", "savanna", "plains")
HOME = "village/village_plains_house"


def front(b: Build, w: int, d: int, floors: int, wall: str = "", emblem: str = "") -> list[Room]:
    """A wooden house with a high square front and a covered walk before it."""
    st = b.style
    wood = wall or B.full(st.floor)
    rooms = house(b, 0, 0, w, d, floors, 4, "front", wall=wood, posts=True, over=0)
    top, m = b.top + 1, w // 2
    eaves = b.eaves
    b.fill(0, eaves, d, w, top, d, wood)
    b.fill(0, top + 1, d, w, top + 1, d, b.slab(st.trim)), b.fill(m - 2, top + 1, d, m + 2, top + 1, d, B.full(st.trim)), b.fill(m - 1, top + 2, d, m + 1, top + 2, d, b.slab(st.trim))
    b.fill(m - 3, eaves + 1, d + 1, m + 3, eaves + 1, d + 1, b.stair(st.trim, "south", "top"))
    if emblem:                             # a big sign over the door
        b.fill(m - 1, eaves + 2, d + 1, m + 1, min(top, eaves + 4), d + 1, B.full(st.trim)), b.set(m, eaves + 3, d + 1, emblem)
    b.fill(0, 0, d + 1, w, 0, d + 3, b.aged(st.base)), b.fill(0, 1, d + 1, w, 1, d + 3, B.full(st.floor))
    for x in sorted({0, m - 2, m + 2, w}):
        b.fill(x, 2, d + 3, x, 4, d + 3, b.fence())
    b.fill(0, 5, d + 1, w, 5, d + 3, b.slab(st.trim, "top"))
    for x in range(0, w + 1):
        if abs(x - m) > 2:
            b.set(x, 2, d + 3, b.fence())
    if floors > 1:                         # a balcony over the walk
        b.fill(0, 7, d + 3, w, 7, d + 3, b.fence()), b.fill(0, 6, d + 1, w, 6, d + 3, B.full(st.floor))
        for x in (0, w):
            b.fill(x, 7, d + 1, x, 7, d + 3, b.fence())
        b.set(m, 6, d, wood), b.set(m, 9, d, wood), b.door(m, 7, d), rooms[1].keep(m, d - 1)
    b.set(m, 1, d + 4, b.stair(st.floor, "north")), b.set(m, 0, d + 4, B.full(st.base))
    b.lamp(m - 1, 4, d + 2, hanging=True), b.lamp(m + 1, 4, d + 2, hanging=True)
    for x in (m - 1, m + 1):
        b.set(x, 5, d + 2, B.full(st.floor))
    b.entry = (m, d + 5)
    return rooms


def rack(b: Build, x, z) -> None:
    """A rail to tie horses to, with a trough."""
    for i in range(3):
        b.set(x + i, 0, z, b.style.path if B.is_full(b.style.path) else "coarse_dirt"), b.set(x + i, 1, z, b.fence())
    b.set(x + 3, 0, z, B.full(b.style.floor)), b.set(x + 3, 1, z, "water_cauldron[level=3]"), b.set(x + 4, 0, z, "coarse_dirt"), b.set(x + 4, 1, z, "hay_block[axis=x]")


@kind("saloon", WILD)
def saloon(b: Build) -> None:
    st = b.style
    w, d, floors = b.pick((10, 8, 1), (12, 10, 2), (16, 12, 2))
    rooms = front(b, w, d, floors, emblem="jukebox")
    m = w // 2
    for y in (2, 3):                       # doors that swing
        b.set(m, y, d, "air")
    b.set(m, 2, d, st.floor + "_fence_gate[facing=south]"), b.set(m, 3, d, "air")
    room = rooms[0]
    for x in range(3, w - 2):
        b.set(x, 2, 3, b.stair(st.floor, "south", "top"))
        for z in (1, 2, 3, 4):
            room.keep(x, z)
        b.set(x, 2, 1, "barrel[facing=south]" if x % 2 else "bookshelf"), b.set(x, 3, 1, "decorated_pot[facing=south]" if x % 3 == 0 else "air")
        if x % 2:
            b.set(x, 2, 5, b.fence()), b.set(x, 3, 5, "brown_carpet")
    b.set(4, 3, 3, "candle[candles=2,lit=true]"), b.chest(3, 2, 1, "south", "village/village_butcher")
    b.set(1, 2, d - 1, "note_block"), b.set(1, 3, d - 1, "potted_dead_bush"), room.keep(1, d - 1, 1)
    furnish(room, ["lamp", "table:green_carpet", "table:green_carpet", "banner", "seat", "seat", "barrel:" + HOME])
    for up in rooms[1:]:
        furnish(up, ["lamp", "bed", "bed", "chest:" + HOME, "chest:abandoned_mineshaft", "bed", "plant:dead_bush", "rug"])
    rack(b, w + 2, d + 2)
    surroundings(b, 2, trees=1)


@kind("sheriff", WILD)
def sheriff(b: Build) -> None:
    w, d, n = b.pick((8, 8, 1), (10, 10, 2), (14, 12, 3))
    rooms = front(b, w, d, 1, emblem="gold_block")
    room = rooms[0]
    for i in range(n):                     # cells behind bars
        x0 = 1 + i * 4
        x1 = min(x0 + 2, w - 1)
        b.fill(x0, 2, 4, x1, 5, 4, "iron_bars")
        if x1 + 1 < w:
            b.fill(x1 + 1, 2, 1, x1 + 1, 5, 4, "iron_bars")
        b.set(x0 + 1, 1, 4, B.full(b.style.floor)), b.door(x0 + 1, 2, 4, wood="iron"), b.set(x0 + 1, 4, 4, "iron_bars")
        b.set(x0, 3, 4, "iron_block"), b.set(x0, 3, 5, "stone_button[face=wall,facing=south]"), b.set(x0, 2, 4, "iron_block")
        b.bed(x0, 2, 2, "north", "brown"), b.set(x1, 2, 1, "cauldron")
        for x in range(x0, x1 + 2):
            for z in range(1, 6):
                room.keep(x, z)
    furnish(room, ["lamp", "lectern", "chest:village/village_weaponsmith", "banner:yellow", "table", "barrel:" + HOME, "counter"])
    rack(b, w + 2, d + 2)
    surroundings(b, 2, trees=1)


@kind("bank", WILD)
def bank(b: Build) -> None:
    """Counters in front, a vault behind an iron door."""
    w, d = b.pick((8, 9), (12, 11), (16, 13))
    dress(b, wall="bricks")
    rooms = front(b, w, d, 1, "bricks", "emerald_block")
    room, m = rooms[0], w // 2
    b.fill(1, 1, 1, w - 1, 6, 4, "iron_block"), b.fill(2, 2, 1, w - 2, 4, 3, "air")
    b.set(m, 1, 4, "iron_block"), b.door(m, 2, 4, wood="iron")
    b.set(m + 1, 3, 5, "stone_button[face=wall,facing=south]"), b.set(m + 1, 3, 3, "stone_button[face=wall,facing=north]")
    for x in range(2, w - 1):
        if x != m:
            if x % 3 == 0:
                b.chest(x, 2, 1, "south", "buried_treasure" if x == 3 else "abandoned_mineshaft")
            else:
                b.fill(x, 2, 1, x, b.rng.randint(2, 3), 1, "gold_block" if b.chance(.4) else "raw_gold_block")
    b.set(m, 4, 2, "lantern[hanging=true]"), b.set(m, 5, 2, "iron_block")
    for x in range(1, w):                  # the counter with bars
        for z in (5, 6, 7, 8):
            room.keep(x, z)
        if x != w - 1:
            b.set(x, 2, 7, "polished_andesite"), b.set(x, 3, 7, "iron_bars" if x % 3 else "air")
    for x in range(1, w):
        for z in range(1, 5):
            room.keep(x, z)
    furnish(room, ["plant:dead_bush", "seat", "banner:green"]), b.set(m, 5, d - 2, "lantern[hanging=true]")
    rack(b, w + 2, d + 2)
    surroundings(b, 2)


@kind("gold_mine", (*WILD, "mountains", "taiga", "dripstone"))
def gold_mine(b: Build) -> None:
    st = b.style
    r = b.pick(7, 10, 13)
    high = b.pick(8, 11, 14)
    land(b, r, lambda x, z, far: high * max(0, 1 - far ** 1.8) * (1 if z < r * .45 else max(0, 1 - (z - r * .45) / 2.5)), rocky=2)
    stone = rock(b)
    end = -r + 4
    way = [(0, z) for z in range(end, r + 2)]
    if b.size != "small":
        way += [(x, end + 3) for x in range(-r + 4, r - 3)]
    for x, z in way:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (x + dx, 1, z + dz) in b.cells or z + dz > r - 3:
                    b.fill(x + dx, 1, z + dz, x + dx, 3, z + dz, "air")
                b.set(x + dx, 0, z + dz, b.mix([("gravel", 1), ("coarse_dirt", 2)])) if (x + dx, 0, z + dz) in b.cells or abs(x + dx) < 2 else None
    for x, z in way:                       # a roof and walls of rock with gold in them
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                p = (x + dx, z + dz)
                for y in (1, 2, 3, 4):
                    if b.get(p[0], y, p[1]) != B.AIR and b.chance(.07):
                        b.set(p[0], y, p[1], b.rng.choice(("gold_ore", "raw_gold_block", "coal_ore", "gold_ore")))
    for z in range(end + 1, r + 2, 3):     # timber
        for x in (-1, 1):
            b.set(x, 0, z, B.full(st.floor)), b.fill(x, 1, z, x, 2, z, b.post())
        b.fill(-1, 3, z, 1, 3, z, b.post("x"))
        if B.is_full(b.get(0, 4, z + 1).name) and z < r - 3:
            b.set(0, 3, z + 1, "lantern[hanging=true]")
    for z in range(end + 1, r + 2):
        b.set(0, 1, z, "rail[shape=north_south]"), b.set(0, 0, z, "gravel" if z % 2 else B.full(st.floor))
        b.set(0, 0, z, B.full(st.floor)) if b.get(0, 0, z).name == "gravel" else None
        b.set(0, 2, z, "air") if b.get(0, 2, z).name.endswith("_ore") else None
    b.entity(0, 1, r, "chest_minecart", **({"LootTable": "minecraft:chests/abandoned_mineshaft"} if b.loot else {}))
    b.chest(1, 1, end, "south", "abandoned_mineshaft"), b.set(1, 0, end, "stone"), b.set(-1, 0, end, "stone"), b.set(-1, 1, end, "raw_gold_block")
    x = b.pick(4, 5, 6)                    # tools and a tub by the way in
    b.set(x, 0, r, "stone"), b.set(x, 1, r, "barrel[facing=up]"), b.set(x - 1, 0, r, "stone"), b.set(x - 1, 1, r, "crafting_table")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("water_tank", WILD)
def water_tank(b: Build) -> None:
    """A tub on legs for thirsty engines."""
    st = b.style
    r, y, h = b.pick(2, 3, 4), b.pick(6, 8, 11), b.pick(4, 5, 7)
    legs = [(x, z) for x in (-r, r) for z in (-r, r)]
    for x, z in legs:
        b.set(x, 0, z, B.full(st.base)), b.fill(x, 1, z, x, y, z, b.post())
    for yy in range(3, y, 4):              # braces
        for s in (-r, r):
            b.fill(-r + 1, yy, s, r - 1, yy, s, b.fence()), b.fill(s, yy, -r + 1, s, yy, r - 1, b.fence())
    b.fill(-r - 1, y, -r - 1, r + 1, y, r + 1, B.full(st.floor))
    q = r + .4
    b.disc(0, 0, q, y + 1, y + h, B.full(st.floor))
    if r > 2:
        b.disc(0, 0, q - 1.2, y + 2, y + h - 1, "water")
    for yy in (y + 1, y + h):
        b.disc(0, 0, q, yy, yy, B.full(st.trim) if st.trim in B.WOODS else "dark_oak_planks", inner=q - .95)
    for i in range(r + 2):                 # a pointed lid
        b.disc(0, 0, r + 1 - i, y + h + 1 + i, y + h + 1 + i, b.slab(st.trim) if i == r + 1 else B.full(st.trim))
    b.fill(0, y + 1, r + 1, 0, y + 1, r + 2, "waxed_copper_block"), b.set(0, y, r + 2, "chain[axis=y]"), b.set(0, y - 1, r + 2, "chain[axis=y]")
    for yy in range(1, y + 1):
        b.set(r + 1, yy, r, "ladder[facing=east]")
    b.set(r + 1, y, r, "ladder[facing=east]")
    b.fill(-1, 0, r + 3, 2, 0, r + 3, "gravel")
    for x in range(-r - 3, r + 4):         # the track
        for z in range(r + 3, r + 6):
            b.set(x, 0, z, "gravel" if x % 2 else "spruce_planks")
        b.set(x, 0, r + 4, "spruce_planks"), b.set(x, 1, r + 4, sign("rail", shape="east_west"))
    b.chest(0, 1, 0, "south", HOME), b.set(0, 0, 0, B.full(st.base))
    b.entry = None
    surroundings(b, 2, trees=1)


@kind("covered_wagon", WILD)
def covered_wagon(b: Build) -> None:
    st = b.style
    n = b.pick(1, 2, 3)
    dark = st.trim if st.trim in B.WOODS else "dark_oak"
    for i in range(n):                     # they stand around the fire
        turn = i % 2 == 1
        ox, oz = ((0, 0), (9, 2), (-9, 2))[i]
        def put(u, y, v, what, turn=turn, ox=ox, oz=oz):
            b.set(ox + (v if turn else u), y, oz + (u if turn else v), what)
        ax = "x" if turn else "z"
        for v in range(-3, 4):
            for u in (-1, 0, 1):
                put(u, 2, v, B.full(st.floor)), put(u, 0, v, st.ground)
            for u in (-2, 2):
                put(u, 2, v, B.full(dark))
                for y in (3, 4):
                    put(u, y, v, "white_wool")
            put(-1, 5, v, "white_wool"), put(1, 5, v, "white_wool"), put(0, 6, v, "white_wool")
            for u in (-1, 0, 1):
                put(u, 3, v, "air"), put(u, 4, v, "air")
            put(0, 5, v, "air")
        for u in (-2, 2):                  # wheels
            for v in (-2, 2):
                put(u, 1, v, b.post("z" if turn else "x")), put(u, 0, v, B.full(st.base))
        put(-1, 1, 2, b.post("z" if turn else "x")), put(1, 1, 2, b.post("z" if turn else "x"))
        for v in (4, 5):
            put(0, 2, v, b.post(ax)) if v == 4 else put(0, 1, v, b.fence())
        put(0, 0, 5, st.ground)
        way = {False: "south", True: "east"}[turn]
        px, pz = (ox - 3 + 1, oz) if turn else (ox, oz - 2)
        b.chest(px, 3, pz, way, ("abandoned_mineshaft", HOME, "village/village_butcher")[i])
        put(1, 3, 0, "hay_block[axis=y]"), put(-1, 3, 1, "barrel[facing=up]")
    b.disc(0, 9, 1.4, 0, 0, "gravel"), b.set(0, 1, 9, "campfire[lit=true]")
    for x in (-3, 3):
        b.set(x, 0, 9, st.ground), b.set(x, 1, 9, b.post("z"))
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)


@kind("tipi_camp", (*WILD, "taiga", "snowy", "mountains"))
def tipi_camp(b: Build) -> None:
    st = b.style
    spots = [(0, -6), (-9, 1), (9, 1), (-7, 10), (7, 10)][:b.pick(1, 3, 5)]
    dyes = b.rng.sample(["orange", "red", "yellow", "brown", "cyan", "white"], 3)
    for i, (cx, cz) in enumerate(spots):
        r, high = (3, 7) if b.size != "large" or i else (4, 9)
        b.disc(cx, cz, r, 0, 0, "coarse_dirt")
        for y in range(1, high):
            q = r * (1 - y / (high + .5)) + .3
            b.disc(cx, cz, q, y, y, "air")
            cloth = dyes[i % 3] if y in (2, high - 3) else dyes[(i + 1) % 3] if y == 3 else "white"
            b.disc(cx, cz, q, y, y, (cloth if cloth != "white" or not st.cold else "light_gray") + "_wool", inner=q - 1.15 if q > 1.2 else -1)
        b.set(cx, high, cz, b.fence()), b.set(cx - 1, high, cz, b.fence(), keep=True), b.set(cx + 1, high, cz, b.fence()), b.set(cx, high + 1, cz, b.fence())
        for z in range(cz + 1, cz + r + 1):    # the way in
            b.fill(cx, 1, z, cx, 2, z, "air")
        b.bed(cx - 1, 1, cz, "north", dyes[i % 3]), b.chest(cx + 1, 1, cz, "west", "village/village_savanna_house")
    z = 2
    b.disc(0, z, 1.4, 0, 0, "gravel"), b.set(0, 1, z, "campfire[lit=true]")
    for x in (-2, 2):
        b.set(x, 0, z + 1, "coarse_dirt"), b.set(x, 1, z + 1, b.post("z"))
    if b.size != "small":                  # a totem
        tz, faces = z + 5, b.rng.sample(["carved_pumpkin[facing=south]", "chiseled_red_sandstone" if st.flat else "chiseled_stone_bricks", "observer[facing=south]",
                                         "loom[facing=south]", "bee_nest[facing=south]"], 3)
        b.set(0, 0, tz, B.full(st.base))
        for i, face in enumerate(faces):
            b.set(0, 1 + 2 * i, tz, dyes[i] + "_terracotta"), b.set(0, 2 + 2 * i, tz, face)
        for s in (-1, 1):
            b.set(s, 6, tz, dyes[0] + "_terracotta"), b.set(2 * s, 6, tz, b.slab(st.floor, "top")), b.set(2 * s, 7, tz, b.slab(st.floor))
        b.set(0, 7, tz, dyes[1] + "_terracotta")
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)
