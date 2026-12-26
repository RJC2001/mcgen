"""Castles of the knights, and all that a hero needs before setting out."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .kit import arch, flag, hall, keep_, slits, tower
from .parts import Room, battlement, cone, furnish, gable, surroundings
from .shapes import column, dress, line, pool

ARMS, STORE, BOOKS = "village/village_weaponsmith", "stronghold_corridor", "stronghold_library"


def dummy(b: Build, x, z) -> None:
    """A man of straw to practise on."""
    b.set(x, 0, z, "coarse_dirt"), b.set(x, 1, z, b.fence()), b.set(x, 2, z, "hay_block[axis=y]"), b.set(x, 3, z, "carved_pumpkin[facing=south]")


def butt(b: Build, x, z) -> None:
    b.set(x, 0, z, "coarse_dirt"), b.set(x, 1, z, "hay_block[axis=x]"), b.set(x, 2, z, "target"), b.set(x, 3, z, "hay_block[axis=x]")


@kind("barracks")
def barracks(b: Build) -> None:
    st = b.style
    wall = b.aged(st.stone)
    w, d, floors = b.pick((12, 7, 1), (16, 8, 2), (22, 9, 2))
    low = None
    for f in range(floors):
        y = f * 5
        room = keep_(b, 0, 0, w, d, y, y + 5, wall, B.full(st.floor), f == floors - 1)
        slits(b, 0, 0, w, d, y + 2)
        if low:
            for yy in range(1, y + 1):
                b.set(1, yy, 1, "ladder[facing=south]")
            low.keep(1, 1), low.keep(1, 2), room.keep(1, 1), room.keep(1, 2)
        if f == 0:
            b.fill(w // 2 - 1, 1, d, w // 2 + 1, 4, d, wall), b.door(w // 2, 1, d), hall(b, room, w // 2, d - 1)
        low = room
        furnish(room, ["lamp", *["bed:" + st.dye] * b.pick(3, 5, 7), "chest:" + ARMS, "table", "barrel:" + STORE, "banner", "banner", "smithing_table", "crafting_table"])
    for x in (w // 2 - 3, w // 2 + 3):
        b.set(x, 3, d + 1, st.dye + "_wall_banner[facing=south]") if B.is_full(b.get(x, 3, d).name) else None
    for i in range(b.pick(2, 3, 5)):
        dummy(b, 2 + i * 4, d + 5)
    flag(b, w - 1, floors * 5 + 1, 1, 6)
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("archery_range")
def archery_range(b: Build) -> None:
    st = b.style
    w, long = b.pick((8, 14), (12, 19), (16, 25))
    b.fill(0, 0, 0, w, 0, long, [(st.ground, 4), ("coarse_dirt", 1)] if not st.hot else st.ground)
    b.ring(0, 0, w, long, 1, 1, b.fence())
    b.fill(0, 1, 0, w, 4, 0, B.full(st.floor))
    for x in range(1, w, 3):
        butt(b, x + 1, 2) if x + 1 < w else None
    z = long - 5                           # the stand for the archers
    b.fill(1, 0, z, w - 1, 0, long - 1, B.full(st.floor))
    for x in range(1, w, 3):
        b.fill(x, 1, z, x, 3, z, b.fence()), b.fill(x, 1, long - 1, x, 3, long - 1, b.fence())
        b.set(x + 1, 1, z, b.slab(st.floor, "top")) if x + 1 < w else None
    for x in range(0, w + 1):
        for i, zz in enumerate(range(z - 1, long + 1)):
            b.set(x, 4, zz, B.full(st.roof if i % 2 else st.trim))
    b.fill(w // 2, 1, long, w // 2, 3, long, "air")
    b.set(1, 1, long - 2, "fletching_table"), b.chest(2, 1, long - 2, "south", "village/village_fletcher"), b.barrel(w - 1, 1, long - 2, "up", ARMS), b.lamp(w // 2, 3, long - 3, hanging=True)
    flag(b, w, 2, long, 5)
    b.entry = (w // 2, long + 1)
    surroundings(b, 2, trees=1)


@kind("armoury")
def armoury(b: Build) -> None:
    """A vaulted store with stands, racks and a forge at the back."""
    st = b.style
    wall = b.aged(st.stone)
    w, d = b.pick((10, 9), (14, 11), (18, 14))
    room = keep_(b, 0, 0, w, d, 0, 6, wall, "polished_andesite")
    slits(b, 0, 0, w, d, 3)
    m = w // 2
    b.fill(m - 2, 1, 1, m + 2, 5, 1, wall), b.fill(m - 1, 1, 1, m + 1, 2, 1, "air"), b.set(m, 1, 1, "lava"), b.set(m, 0, 1, "stone_bricks")
    for x in (m - 1, m + 1):
        b.set(x, 1, 1, "blast_furnace[facing=south,lit=true]"), b.set(x, 2, 1, b.mix(wall))
    b.set(m, 1, 2, "iron_bars"), b.set(m, 2, 1, "air"), b.set(m, 1, 4, "anvil[facing=west]"), room.keep(m, 2, 1), room.keep(m, 4, 1)
    b.fill(m, 7, 1, m, 9, 1, b.mix(wall)), b.set(m, 10, 1, "campfire[lit=true]")
    b.fill(m - 1, 1, d, m + 1, 4, d, wall), b.door(m, 1, d), hall(b, room, m, d - 1)
    for x in range(2, w - 1, 3):           # columns
        if abs(x - m) > 2:
            b.fill(x, 1, d // 2 + 1, x, 5, d // 2 + 1, "polished_andesite"), room.keep(x, d // 2 + 1)
            b.set(x, 1, d // 2 + 2, "iron_block" if b.chance(.4) else "grindstone[face=floor,facing=south]"), room.keep(x, d // 2 + 2)
    furnish(room, ["chest:" + ARMS, "smithing_table", "chest:village/village_armorer", "barrel:" + ARMS, "banner", "banner", "stack:" + ARMS, "chest:" + ARMS, "crafting_table", "banner", "fletching_table"])
    for x in (2, w - 2):
        b.lamp(x, 5, d - 2, hanging=True)
    for x in (m - 2, m + 2):
        b.set(x, 4, d + 1, st.dye + "_wall_banner[facing=south]") if B.is_full(b.get(x, 4, d).name) else None
    b.entry = (m, d + 1)
    surroundings(b, 3)


@kind("treasury")
def treasury(b: Build) -> None:
    """Thick walls, bars and gold behind them."""
    st = b.style
    r, h = b.pick((5, 7), (6, 9), (8, 11))
    wall = b.aged(st.stone)
    b.disc(0, 0, r, 0, 0, "polished_deepslate"), b.disc(0, 0, r, 1, h, "air"), b.disc(0, 0, r, 1, h, wall, inner=r - 1.9), b.disc(0, 0, r, h, h, wall)
    b.disc(0, 0, r + .4, h, h, "polished_andesite", inner=r - .6)
    for i in range(r + 1):                 # a low roof of copper with a gold ball
        b.disc(0, 0, r - i, h + 1 + i // 2, h + 1 + i // 2, "waxed_weathered_cut_copper")
    top = h + 1 + r // 2
    b.set(0, top + 1, 0, "gold_block")
    b.fill(-1, 1, r - 2, 1, 3, r + 1, wall), b.fill(0, 1, r - 2, 0, 2, r + 1, "air"), b.door(0, 1, r + 1, wood="iron"), b.fill(-1, 0, r + 1, 1, 0, r + 1, "polished_deepslate")
    b.set(1, 2, r + 2, "stone_button[face=wall,facing=south]")
    b.set(-1, 0, r + 2, "stone_bricks"), b.set(0, 0, r + 2, "stone_bricks"), b.set(1, 0, r + 2, "stone_bricks"), b.set(0, 1, r, "stone_pressure_plate")
    q = r - 3
    for x in range(-q, q + 1):             # the hoard behind bars
        for z in range(-q, 1):
            if math.hypot(x, z) <= q + .3:
                high = b.rng.choice((0, 1, 1, 2)) if z < 0 else 0
                b.fill(x, 1, z, x, high, z, [("gold_block", 5), ("raw_gold_block", 2), ("emerald_block", .3), ("lapis_block", .3)]) if high else None
        b.fill(x, 1, 0, x, 3, 0, "iron_bars") if math.hypot(x, 0) <= r - 2 + .3 else None
    for x in (-(r - 2), r - 2):
        b.fill(x, 1, 0, x, 3, 0, "iron_bars", keep=True)
    b.fill(0, 1, 0, 0, 2, 0, "air"), b.fill(0, 1, -1, 0, 2, -1, "air")
    b.chest(0, 1, -q if q > 1 else -1, "south", "stronghold_corridor"), b.chest(-1, 1, 1, "south", "simple_dungeon"), b.chest(1, 1, 1, "south", "simple_dungeon")
    b.set(0, h - 1, 0, "lantern[hanging=true]")
    b.entry = (0, r + 2)
    surroundings(b, 3)


@kind("royal_palace")
def royal_palace(b: Build) -> None:
    """The seat of the king: a throne under a high roof between white towers."""
    st = b.style
    dress(b, dye="blue", dye2="yellow")
    w, d, h = b.pick((6, 12, 8), (7, 16, 10), (9, 20, 12))
    wall, roof = "smooth_quartz", "dark_prismarine" if not st.hot else "nether_bricks"
    b.fill(-w, 0, 0, w, 0, d, "polished_diorite"), b.fill(-w, 1, 0, w, h, d, "air"), b.ring(-w, 0, w, d, 1, h, wall)
    for z in range(3, d - 1, 4):
        for x in (-w, w):
            b.fill(x, 3, z, x, h - 2, z, "light_blue_stained_glass_pane"), b.fill(x, 1, z + 2, x, h, z + 2, "quartz_pillar[axis=y]") if z + 2 < d else None
    gable(b, -w, 0, w, d, h + 1, roof, "quartz_block", wall, along="z", over=0)
    b.fill(-w + 1, h + 1, 1, w - 1, h + 1, d - 1, "smooth_quartz")
    b.fill(0, 1, 5, 0, 1, d - 1, "blue_carpet"), b.fill(-1, 1, 1, 1, 1, 4, "polished_diorite"), b.set(0, 2, 2, "gold_block"), b.set(0, 2, 3, "smooth_quartz_stairs[facing=north]"), b.fill(0, 3, 2, 0, 4, 2, "gold_block")
    b.set(0, 1, 5, "smooth_quartz_stairs[facing=north]"), b.set(-1, 1, 5, "smooth_quartz_stairs[facing=north]"), b.set(1, 1, 5, "smooth_quartz_stairs[facing=north]")
    for x in (-3, 3):
        for z in range(4, d - 1, 4):
            b.fill(x, 1, z, x, h, z, "quartz_pillar[axis=y]"), b.set(x, 5, z + 1, "blue_wall_banner[facing=south]")
    room = Room(b, -w + 1, 1, w - 1, d - 1, 1, 4)
    for x in range(-3, 4):
        for z in range(1, d):
            room.keep(x, z)
    furnish(room, ["chest:" + STORE, "shelf", "banner:yellow", "chest:" + BOOKS, "plant", "lectern", "banner:blue", "shelf", "chest:" + ARMS, "plant"])
    for z in range(6, d, 5):
        b.lamp(0, h, z, hanging=True)
    r = b.pick(2, 3, 3)
    for x, z, more in ((-w - 1, d, 5), (w + 1, d, 5), *(((-w - 1, 0, 8), (w + 1, 0, 8)) if b.size != "small" else ())):
        tall = min(h + more, 32 - 2 * r - 6)
        b.disc(x, z, r, 0, tall, wall), b.disc(x, z, r + .8, tall, tall, "quartz_block")
        for y in range(4, tall - 1, 4):
            b.set(x, y, z + r, "light_blue_stained_glass")
        cone(b, x, z, r, tall + 1, roof, "quartz_block", 1.8)
    b.fill(-1, 1, d, 1, 4, d, wall), b.fill(-1, 1, d, 0, 2, d, "air"), b.door(0, 1, d)
    b.set(-1, 1, d, wall), b.set(-1, 2, d, wall)
    b.fill(-1, h - 1, d, 1, h + 1, d, "blue_stained_glass"), b.set(0, h, d, "yellow_stained_glass")
    b.fill(-1, 0, d + 1, 1, 0, d + 2, "polished_diorite")
    b.entry = (0, d + 1)
    surroundings(b, 1, trees=1)


@kind("keep")
def keep(b: Build) -> None:
    """A square tower of the old sort, with a stair up to its door."""
    st = b.style
    wall = b.aged(st.stone)
    r, floors = b.pick((4, 2), (5, 3), (7, 4))
    rooms = []
    for f in range(floors):
        y = f * 5
        rooms.append(keep_(b, -r, -r, r, r, y, y + 5, wall, B.full(st.floor), f == floors - 1))
        slits(b, -r, -r, r, r, y + 2)
    top = floors * 5
    for x in (-r, r):                      # turrets at the corners
        for z in (-r, r):
            b.fill(x - 1, 0, z - 1, x + 1, top + 3, z + 1, wall, keep=False), battlement(b, x - 1, z - 1, x + 1, z + 1, top + 4, wall)
    for y in range(1, top + 1):
        b.set(0, y, -r + 1, "ladder[facing=south]"), b.set(0, y, -r, b.mix(wall))
    for f, room in enumerate(rooms):
        room.keep(0, -r + 1), room.keep(0, -r + 2)
        hall(b, room, 0, r - 1) if f == 0 else None
        for x in (-r + 1, r - 1):
            for z in (-r + 1, r - 1):
                room.keep(x, z)
        furnish(room, (["lamp", "stack:" + STORE, "stack", "crafting_table", "smoker", "chest:" + STORE], ["lamp", "table", "banner", "banner", "chest:" + ARMS, "shelf", "counter"],
                       ["lamp", "bed", "bed", "chest:" + ARMS, "banner", "shelf"], ["lamp", "shelf", "shelf", "lectern", "chest:" + BOOKS, "enchanting_table", "bed"])[f])
    b.fill(-1, 1, r, 1, 4, r, wall), b.door(0, 1, r)
    flag(b, 0, top + 1, 0, 5)
    b.entry = (0, r + 2)
    surroundings(b, 2, trees=1)


@kind("mage_guild")
def mage_guild(b: Build) -> None:
    """Each floor is smaller and holds stronger spells."""
    st = b.style
    n = b.pick(3, 4, 5)
    roof = "purpur_block"
    wall = "smooth_quartz" if not st.hot else "polished_blackstone_bricks"
    r0 = n + 1
    low = None
    for f in range(n):
        r, y = r0 - f if f < n - 1 else max(2, r0 - f), f * 5
        room = keep_(b, -r, -r, r, r, y, y + 5, wall, "purpur_block" if f % 2 else "polished_diorite", False)
        b.ring(-r, -r, r, r, y + 5, y + 5, roof)
        for x in (-r, r):
            for z in (-r, r):
                b.fill(x, y + 1, z, x, y + 4, z, "purpur_pillar[axis=y]"), b.set(x, y + 6, z, "amethyst_block"), b.set(x, y + 7, z, "end_rod[facing=up]")
        slits(b, -r, -r, r, r, y + 2, ("magenta", "purple", "light_blue", "blue", "pink")[f] + "_stained_glass", 2)
        room.keep(0, 0), room.keep(0, 1)
        b.fill(0, y + 1, -1, 0, y + 5, -1, "bookshelf"), room.keep(0, -1)
        if low:
            for yy in range(y - 4, y + 1):
                b.set(0, yy, 0, "ladder[facing=south]")
        if f == 0:
            b.fill(-1, 1, r, 1, 4, r, wall), b.door(0, 1, r), hall(b, room, 0, r - 1)
        furnish(room, [("shelf", "lectern", "chest:" + BOOKS, "shelf", "shelf", "brewing_stand"), ("enchanting_table", "shelf", "chest:" + BOOKS, "shelf"), ("brewing_stand", "shelf", "chest:" + STORE, "shelf"),
                       ("shelf", "chest:ancient_city", "enchanting_table"), ("shelf", "chest:ancient_city")][f])
        low = room
    top = n * 5
    b.fill(-1, top + 1, -1, 1, top + 1, 1, "purpur_block"), b.set(0, top + 2, 0, "amethyst_block"), b.set(0, top + 3, 0, "sea_lantern"), b.set(0, top + 4, 0, "amethyst_cluster[facing=up]")
    b.entry = (0, r0 + 1)
    surroundings(b, 3, trees=1)


@kind("griffin_tower")
def griffin_tower(b: Build) -> None:
    """An open nest on a high tower, a dwelling for griffins."""
    st = b.style
    wall = b.aged(st.stone)
    r, h = b.pick((3, 11), (4, 15), (4, 20))
    tower(b, 0, 0, r, h, wall, B.full(st.floor), things=["barrel:" + STORE, "logs", "bed", "chest:" + ARMS, "shelf", "banner", "crafting_table", "chest:" + STORE])
    b.disc(0, 0, r + 2, h, h, wall, inner=r + .2), b.disc(0, 0, r + 2, h + 1, h + 1, [("hay_block[axis=y]", 3), (b.post("x"), 1)], inner=r + .9)
    b.disc(0, 0, r + 1, h - 1, h - 1, wall, inner=r + .2)
    for s in (-1, 1):                      # stone griffins on brackets
        x = s * (r + 2)
        b.set(x, h + 2, 0, "smooth_quartz"), b.set(x, h + 3, 0, "gold_block"), b.set(x, h + 2, 1, "smooth_quartz_stairs[facing=south]"), b.set(x, h + 2, -1, "smooth_quartz")
        b.set(x, h + 3, -1, "smooth_quartz_stairs[facing=north]")
    b.set(1, h + 1, 1, "smooth_quartz"), b.set(-1, h + 1, 1, "hay_block[axis=y]"), b.chest(1, h + 1, -1, "west", STORE)
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=2)


@kind("tournament")
def tournament(b: Build) -> None:
    """Lists for jousting, tents of the knights and stands for the crowd."""
    st = b.style
    half, d = b.pick((8, 5), (11, 6), (14, 6))
    b.fill(-half, 0, -d, half, 0, d, [("coarse_dirt", 3), ("packed_mud", 1)])
    for x in range(-half + 2, half - 1):   # the rail between the riders
        b.set(x, 1, 0, b.fence()), b.set(x, 2, 0, ("red" if x // 2 % 2 else "white") + "_carpet")
    for i in range(3):                     # stands
        b.fill(-half + 2, 0, -d - 1 - i, half - 2, i + 1, -d - 1 - i, B.full(st.floor))
        for x in range(-half + 2, half - 1):
            b.set(x, i + 2, -d - 1 - i, b.stair(st.floor, "north"))
    y = 4
    for x in range(-half + 2, half - 1, 4):
        b.fill(x, y, -d - 4, x, y + 3, -d - 4, b.fence()), b.fill(x, 0, -d - 4, x, y - 1, -d - 4, B.full(st.floor))
    b.fill(-half + 2, 0, -d - 4, half - 2, 3, -d - 4, B.full(st.floor))
    for x in range(-half + 1, half):
        for z in range(-d - 5, -d - 1):
            b.set(x, y + 4, z, (st.dye if x // 2 % 2 else "white") + "_wool")
    for s, dye in ((-1, "blue"), (1, "red")):                  # a tent at either end
        cx = s * (half - 2)
        cz = d + 3
        for y in range(1, 6):
            b.disc(cx, cz, 2.3 if y < 3 else 2.3 - (y - 2) * .75, y, y, (dye if y % 2 else "white") + "_wool"), b.disc(cx, cz, 1.4 if y < 3 else .4, y, y, "air") if y < 4 else None
        b.disc(cx, cz, 2.3, 0, 0, st.path if B.is_full(st.path) else st.ground), b.fill(cx, 1, cz - 2, cx, 2, cz - 2, "air"), b.set(cx, 6, cz, b.fence()), b.set(cx, 7, cz, dye + "_wool")
        b.chest(cx, 1, cz + 1, "north", ARMS), b.set(cx + 1, 1, cz, "anvil[facing=north]" if s < 0 else "smithing_table")
        flag(b, s * half, 1, -d + 1, 5, dye, 2)
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("drawbridge", ("plains", "forest", "birch_forest", "dark_forest", "taiga", "mountains", "snowy", "swamp", "savanna", "badlands", "cherry", "pale_garden"))
def drawbridge(b: Build) -> None:
    """A gatehouse behind a moat, its bridge on chains."""
    st = b.style
    wall = b.aged(st.stone)
    half, h = b.pick((7, 9), (10, 11), (13, 13))
    b.fill(-half, 0, -7, half, 0, 11, st.ground), b.fill(-half, -1, -7, half, -1, 11, st.under)
    pool(b, [(x, z) for x in range(-half + 1, half) for z in range(3, 8)], 0, "water", B.full(st.base))
    b.fill(-half, 1, -1, half, h - 3, 1, wall), battlement(b, -half, -1, half, 1, h - 2, wall)
    b.fill(-3, 1, -5, 3, h, 1, wall), b.fill(-2, h - 4, -4, 2, h - 1, 0, "air"), b.fill(-1, 1, -5, 1, 4, 1, "air"), arch(b, -1, 1, 4, -5, 1)
    battlement(b, -3, -5, 3, 1, h + 1, wall)
    for s in (-1, 1):
        b.disc(s * 5, 0, 2.3, 0, h + 1, wall), cone(b, s * 5, 0, 2, h + 2, st.roof if not st.flat else st.trim, st.trim, 1.6)
        b.set(s * 5, 5, 2, "iron_bars"), b.set(s * 2, 3, 2, st.dye + "_wall_banner[facing=south]")
    room = Room(b, -2, -4, 2, 0, h - 4, 3)
    b.fill(0, h - 3, 1, 0, h - 3, 1, "iron_bars")
    for y in range(1, h - 4):
        b.set(2, y, -6, "ladder[facing=north]")
    b.fill(2, h - 4, -5, 2, h - 3, -5, "air"), b.set(2, h - 5, -6, "ladder[facing=north]"), room.keep(2, -4), room.keep(1, -4)
    furnish(room, ["lamp", "chest:" + ARMS, "barrel", "bed", "smithing_table"])
    b.fill(-1, 0, 2, 1, 0, 9, B.full(st.floor))                # the bridge
    b.fill(-1, 1, 2, -1, 1, 8, "air"), b.fill(-1, 0, 8, 1, 0, 11, st.path)
    for s in (-1, 1):
        for i in range(5):
            b.set(s * 2, 6 - i, 2 + i, "chain[axis=z]") if i else b.set(s * 2, 6, 2, "chain[axis=z]")
        b.fill(s * 2, 0, 6, s * 2, 2, 6, B.full(st.floor)), b.set(s * 2, 0, 6, B.full(st.floor))
    for x in range(-1, 2):
        b.set(x, 4, -2, "iron_bars")
    b.entry = (0, 9)
    surroundings(b, 0, lamps=0)


@kind("signal_tower")
def signal_tower(b: Build) -> None:
    """A great fire that tells the next hill that the enemy is coming."""
    st = b.style
    wall = b.aged(st.stone)
    r, h = b.pick((3, 9), (3, 13), (4, 18))
    for y in range(0, h):
        b.disc(0, 0, r + (1.6 if y < 2 else .8 if y < 4 else 0), y, y, wall)
    for y in range(6, h - 1, 4):
        b.disc(0, 0, r + .6, y, y, B.full(st.accent), inner=r - .9)
    b.disc(0, 0, r + 2, h, h, wall), b.disc(0, 0, r + 2, h + 1, h + 1, b.fence(), inner=r + 1.2), b.disc(0, 0, r + .9, h - 1, h - 1, wall, inner=r + .1)
    b.fill(0, 1, 3, 0, 2, r + 2, "air"), b.door(0, 1, r + 1), b.fill(0, 1, 2, 0, h, 2, "ladder[facing=south]")           # a ladder inside
    b.disc(0, 0, 1.4, h + 1, h + 1, "polished_blackstone"), b.disc(0, 0, 1.4, h + 2, h + 2, b.post("y")), b.disc(0, 0, 1, h + 3, h + 3, "netherrack"), b.disc(0, 0, 1, h + 4, h + 4, "fire")
    for a in range(4):
        x, z = ((r + 2, 0), (-r - 2, 0), (0, r + 2), (0, -r - 2))[a]
        b.set(x, h + 1, z, B.full(st.floor)), b.set(x, h + 2, z, "lantern")
    b.chest(r, h + 1, 1, "west", STORE), b.set(-r, h + 1, 0, "bell[attachment=floor,facing=south]")
    b.entry = (0, r + 3)
    surroundings(b, 2, trees=2)


@kind("war_camp")
def war_camp(b: Build) -> None:
    """The tents of an army in a ring around the fire."""
    st = b.style
    n, R = b.pick((3, 6), (5, 9), (6, 11))
    dye = b.rng.choice(("red", "blue", "green", "purple"))
    b.disc(0, 0, R - 2, 0, 0, [(st.ground, 3), ("coarse_dirt", 2)] if not st.hot else st.ground)
    b.disc(0, 0, 1.4, 0, 0, "cobblestone"), b.set(0, 1, 0, "campfire[lit=true]")
    for i in range(n):
        a = -math.pi / 2 + i * 2 * math.pi / n
        cx, cz = round(math.cos(a) * R), round(math.sin(a) * R)
        big = i == 0
        b.fill(cx - 2, 0, cz - 2, cx + 2, 0, cz + 2, st.ground)
        for y in range(1, 5 if big else 4):          # a ridge tent
            q = (4 if big else 3) - y
            for z in range(cz - 2, cz + 3):
                for x in (cx - q, cx + q):
                    b.set(x, y, z, (dye if (z - cz) % 2 else "white") + "_wool")
                b.fill(cx - q + 1, y, z, cx + q - 1, y, z, "air", keep=True) if q else None
        b.bed(cx - 1, 1, cz - 1, "north", dye), b.chest(cx + 1, 1, cz - 1, "south", ARMS if big else STORE)
    for i in range(b.pick(2, 4, 6)):
        a = i * 2 * math.pi / b.pick(2, 4, 6) + .9
        x, z = round(math.cos(a) * (R - 4)), round(math.sin(a) * (R - 4))
        if b.empty(x, 1, z):
            b.set(x, 1, z, b.rng.choice(("barrel[facing=up]", "hay_block[axis=y]", "smithing_table", "grindstone[face=floor,facing=south]", "target")))
    flag(b, 2, 1, -R + 4, 6, dye)
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)


@kind("trebuchet")
def trebuchet(b: Build) -> None:
    st = b.style
    k, h = b.pick((3, 7), (4, 9), (5, 12))
    log = st.post if st.post in B.WOODS else "oak"
    b.disc(0, 0, k + 3, 0, 0, [(st.ground, 2), ("coarse_dirt", 2)] if not st.hot else st.ground)
    for s in (-1, 1):
        b.fill(s * 2, 1, -k - 1, s * 2, 1, k + 1, b.post("z", log))
        for t in (-1, 1):
            line(b, (s * 2, 1, t * k), (s * 2, h, 0), b.post("y", log))
        b.fill(s * 2, 1, 0, s * 2, h, 0, b.post("y", log))
        for t in (-k, k):
            b.set(s * 3, 1, t, b.post("x", log))
    b.fill(-2, h, 0, 2, h, 0, b.post("x", log)), b.fill(-1, 1, -k - 1, 1, 1, -k - 1, b.post("x", log)), b.fill(-1, 1, k + 1, 1, 1, k + 1, b.post("x", log))
    reach = round(h * 1.15)                # the arm: the sling up, the weight down
    line(b, (0, h - 2, 3), (0, min(28, h + reach), -round(reach * .9)), "stripped_%s_log[axis=y]" % log if log not in ("crimson", "warped", "bamboo") else b.post("y", log))
    b.set(0, h, 0, b.post("x", log)), b.set(0, h - 1, 0, b.post("x", log))
    b.fill(-1, h - 5, 2, 1, h - 3, 4, "cobblestone"), b.fill(-1, h - 3, 2, 1, h - 3, 4, "iron_block")
    ty, tz = min(28, h + reach), -round(reach * .9)
    b.fill(0, ty - 2, tz, 0, ty - 1, tz, "chain[axis=y]"), b.set(0, ty - 3, tz, "cobblestone")
    for i in range(4):                     # stones to throw
        b.set(k + 1, 1, i - 2, "cobblestone"), b.set(k + 2, 1, i - 2, "cobblestone") if i < 3 else None
        b.set(k + 1, 2, i - 2, "cobblestone") if i in (1, 2) else None
    b.fill(k + 1, 0, -2, k + 2, 0, 1, st.ground)
    b.set(-k - 1, 0, 1, st.ground), b.barrel(-k - 1, 1, 1, "up", ARMS), b.set(-k - 1, 0, 0, st.ground), b.set(-k - 1, 1, 0, "crafting_table")
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("siege_tower")
def siege_tower(b: Build) -> None:
    """A tower on wheels with a bridge to let down on the wall."""
    st = b.style
    r, floors = b.pick((2, 2), (3, 3), (3, 4))
    log = st.post if st.post in B.WOODS else "oak"
    planks = B.full(st.floor)
    for x in (-r - 1, r + 1):              # wheels
        for z in (-r + 1, r - 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    b.set(x, 2 + dy, z + dz, planks if dy or dz else "iron_block")
    b.disc(0, 0, r + 3, 0, 0, st.ground)
    for f in range(floors):
        y = 2 + f * 5
        room = keep_(b, -r, -r, r, r, y, y + 5, planks, planks, f == floors - 1)
        b.ring(-r, -r, r, r, y + 3, y + 3, b.post("x", log))
        for x in (-r, r):
            for z in (-r, r):
                b.fill(x, y, z, x, y + 5, z, b.post("y", log))
        if f == 0:
            b.fill(0, y + 1, r, 0, y + 2, r, "air")
        else:
            b.set(0, y + 2, r, "air"), b.set(-r, y + 2, 0, "air"), b.set(r, y + 2, 0, "air")
        for yy in range(y + 1, y + 6):
            b.set(0, yy, -r + 1, "ladder[facing=south]"), b.set(0, yy, -r, planks)
        room.keep(0, -r + 1), room.keep(0, -r + 2), room.keep(0, r - 1)
        furnish(room, ["lamp", "barrel:" + ARMS, "chest:" + ARMS, "crafting_table"])
    for y in range(3, 2 + floors * 5):     # one ladder through all floors
        b.set(0, y, -r + 1, "ladder[facing=south]")
    b.set(0, 2 + floors * 5, -r + 1, "ladder[facing=south]")
    for i in range(3):                     # steps up behind
        b.set(0, 2 - i, r + 1 + i, b.stair(st.floor, "north"))
        b.fill(0, 0, r + 1 + i, 0, 1 - i, r + 1 + i, planks) if i < 2 else None
    top = 2 + floors * 5
    line(b, (-1, top, -r - 1), (-1, top + 4, -r - 5), planks), line(b, (0, top, -r - 1), (0, top + 4, -r - 5), planks), line(b, (1, top, -r - 1), (1, top + 4, -r - 5), planks)
    for x in range(-1, 2):
        b.set(x, top + 1, -r, "air"), b.set(x, top + 2, -r, "air")
    b.fill(-r - 0, 3, -r - 1, r, 1 + floors * 5 - 1, -r - 1, [("brown_wool", 3), ("gray_wool", 1)])                    # hides against fire
    flag(b, r - 1, top + 1, r - 1, 4)
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("dungeon_entrance")
def dungeon_entrance(b: Build) -> None:
    """A broken arch and stairs down to where the prisoners and the rats are."""
    st = b.style
    r, w, deep = b.pick((6, 5, 6), (8, 7, 7), (11, 10, 8))
    wall = b.aged("deepslate_bricks" if not st.hot else "polished_blackstone_bricks")
    b.fill(-w, -deep, -w, w, -1, w, wall), b.fill(-w + 1, -deep + 1, -w + 1, w - 1, -2, w - 1, "air")
    b.disc(0, 0, r + 2, 0, 0, st.ground), b.fill(-w, 0, -w, w, 0, w, st.ground)
    n = deep - 1                           # a stair down from the north
    for i in range(n):
        z = w - 1 - i
        b.fill(-1, -i, z, 1, 0, z, "air"), b.fill(-1, -i, z, 1, -i, z, b.stair("deepslate_bricks" if not st.hot else "polished_blackstone_bricks", "south"))
        b.fill(-1, -deep + 1, z, 1, -i - 1, z, wall) if -deep + 1 <= -i - 1 else None
        b.fill(-1, 1, z, 1, 3, z, "air")
        for x in (-2, 2):
            b.set(x, 0, z, b.mix(wall)), b.set(x, 1, z, b.mix(wall)) if b.chance(.8) else None
    zz = w - n - 1
    b.fill(-2, 1, zz, 2, 1, zz, wall)
    for x in (-3, 3):                      # the arch
        b.fill(x, 0, w, x, 5, w, wall)
    b.fill(-3, 6, w, 1, 6, w, wall), b.set(-1, 5, w, "chain[axis=y]"), b.set(-1, 4, w, "soul_lantern[hanging=true]")
    for s in (-1, 1):                      # cells
        for i in range(b.pick(1, 2, 3)):
            z = -w + 2 + i * 3
            x0 = s * (w - 1)
            for x in range(w - 3, w):
                b.fill(s * x, -deep + 1, z + 1, s * x, -deep + 4, z + 1, wall)
            for zz in (z - 1, z):
                b.fill(s * (w - 3), -deep + 1, zz, s * (w - 3), -deep + 3, zz, "iron_bars")
            b.fill(s * (w - 3), -deep + 1, z, s * (w - 3), -deep + 2, z, "air")
            b.set(x0, -deep + 1, z - 1, "cobweb" if b.chance(.5) else "skeleton_skull[rotation=4]"), b.set(x0, -deep + 1, z, "hay_block[axis=y]")
    b.chest(0, -deep + 1, -w + 1, "south", "simple_dungeon"), b.set(0, -2, -w + 3, "soul_lantern[hanging=true]"), b.barrel(1, -deep + 1, -w + 1, "up", STORE)
    for i in range(b.pick(3, 6, 9)):       # what is left of the tower above
        x, z = b.rng.choice((-1, 1)) * b.rng.randint(4, w), b.rng.randint(-w, w - 1)
        b.fill(x, 1, z, x, b.rng.randint(1, 4), z, wall)
        b.fill(x, 1, z, x + 1, 1, z, wall)
    b.entry = (0, w + 1)
    surroundings(b, 1, trees=1, lamps=0)


@kind("hall_of_heroes")
def hall_of_heroes(b: Build) -> None:
    """Statues of the brave in a row on both sides, and a flame that never dies."""
    st = b.style
    w, d, h = b.pick((6, 11, 7), (7, 16, 8), (9, 22, 10))
    pale = "smooth_quartz" if not st.hot else "polished_blackstone"
    b.fill(-w - 1, 0, -1, w + 1, 0, d + 1, "polished_andesite" if not st.hot else "polished_blackstone_bricks")
    b.fill(-w, 1, 0, w, h, 0, pale)
    for z in range(0, d + 1, 4):           # open colonnade
        for x in (-w, w):
            column(b, x, z, 1, h, "smooth_quartz" if not st.hot else "polished_blackstone", "quartz_pillar[axis=y]" if not st.hot else "polished_basalt[axis=y]")
    last = d // 4 * 4
    b.fill(-w, h + 1, 0, w, h + 1, last, pale), gable(b, -w, 0, w, last, h + 2, st.roof if st.roof in B.WITH_STAIRS else "stone_bricks", "quartz_block" if not st.hot else "polished_blackstone", pale, along="z", over=0)
    metal = ("iron_block", "gold_block", "waxed_copper_block", "waxed_oxidized_copper", "iron_block", "gold_block", "waxed_copper_block", "waxed_oxidized_copper", "iron_block", "gold_block")
    for i, z in enumerate(range(2, last, 4)):
        for s in (-1, 1):
            x, m = s * (w - 1), metal[(2 * i + (s > 0)) % 10]
            b.fill(x, 1, z, x, 1, z, pale), b.fill(x, 2, z, x, 3, z, m), b.set(x, 4, z, m), b.set(x - s, 3, z, "lightning_rod[facing=up]")
            b.set(x - s, 2, z, "lightning_rod[facing=up]"), b.set(x - s, 1, z, pale)
    b.fill(0, 1, 2, 0, 1, d - 1, st.dye + "_carpet"), b.set(0, 1, 2, pale), b.set(0, 2, 2, "campfire[lit=true]")
    b.chest(-2, 1, 1, "south", STORE), b.chest(2, 1, 1, "south", ARMS)
    for x in (-3, 3):
        b.set(x, 5, 1, st.dye + "_wall_banner[facing=south]")
    for z in range(4, last, 6):
        b.lamp(0, h, z, hanging=True)
    b.entry = (0, d + 2)
    surroundings(b, 2, trees=1)
