"""The empires of the East: shrines, tea and castles with curled roofs."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import Room, furnish, hip, surroundings
from .shapes import dress, liquid, pool, round_cells

EAST = ("cherry", "jungle", "mountains", "swamp", "birch_forest", "plains", "forest", "taiga", "snowy", "warped_forest")
TEMPLE = "village/village_temple"
RED = "stripped_mangrove_log"


def curled(b: Build, x0, z0, x1, z1, y, stop: int = 0) -> int:
    """A broad roof whose corners turn up."""
    st = b.style
    top = hip(b, x0, z0, x1, z1, y, st.roof, st.trim, over=2, stop=stop)
    for x, dx in ((x0 - 2, -1), (x1 + 2, 1)):
        for z in (z0 - 2, z1 + 2):
            b.set(x, y - 1, z, B.full(st.trim)), b.set(x, y, z, b.slab(st.trim))
            b.set(x - dx, y - 1, z, B.full(st.trim)), b.set(x, y - 1, z + (1 if z < z0 else -1), B.full(st.trim))
    return top


def paper_walls(b: Build, x0, z0, x1, z1, y0, y1, wall: str = "", every: int = 3) -> None:
    """Posts with paper screens between them."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                n = x - x0 if z in (z0, z1) else z - z0
                for y in range(y0, y1 + 1):
                    b.set(x, y, z, b.post() if n % every == 0 or (x in (x0, x1) and z in (z0, z1)) else
                          wall if wall and y in (y0, y1) else b.beam("x" if z in (z0, z1) else "z") if y == y1 else "white_stained_glass_pane")


def torii(b: Build, x, z, wide: int, high: int) -> None:
    """A red gate across the way."""
    for s in (-wide, wide):
        b.set(x + s, 0, z, "polished_andesite"), b.set(x + s, 1, z, "polished_blackstone")
        b.fill(x + s, 2, z, x + s, high, z, RED + "[axis=y]")
    b.fill(x - wide - 1, high - 1, z, x + wide + 1, high - 1, z, RED + "[axis=x]")
    b.fill(x - wide - 1, high + 1, z, x + wide + 1, high + 1, z, RED + "[axis=x]")
    b.fill(x, high, z, x, high, z, "gold_block")
    for s in (-1, 1):
        b.set(x + s * (wide + 2), high + 1, z, b.slab("polished_blackstone", "top"))
        b.set(x + s * (wide + 2), high + 2, z, b.slab("polished_blackstone"))
    b.fill(x - wide - 1, high + 2, z, x + wide + 1, high + 2, z, b.slab("polished_blackstone"))


def stone_lamp(b: Build, x, z) -> None:
    b.set(x, 1, z, "stone_brick_wall"), b.set(x, 2, z, "chiseled_stone_bricks")
    b.lamp(x, 3, z)


@kind("shrine", EAST)
def shrine(b: Build) -> None:
    st = b.style
    n, k = b.pick(1, 3, 4), b.pick(3, 3, 4)
    b.fill(-k - 1, 0, -k - 1, k + 1, 0, k + 1, b.aged("stone_bricks")), b.fill(-k, 1, -k, k, 1, k, B.full(st.floor))
    b.fill(-k, 2, -k, k, 5, k, "air")
    paper_walls(b, -k + 1, -k + 1, k - 1, k - 1, 2, 5, B.full(st.floor), 2)
    b.fill(0, 2, k - 1, 0, 4, k - 1, "air")
    top = curled(b, -k + 1, -k + 1, k - 1, k - 1, 6)
    b.set(0, top + 1, 0, "gold_block")
    b.set(0, 2, -k + 2, "gold_block"), b.set(0, 3, -k + 2, "chiseled_quartz_block" if b.chance(.5) else "bell[attachment=floor,facing=south]")
    for s in (-1, 1):
        b.chest(s, 2, -k + 2, "south", TEMPLE) if s > 0 else b.set(s, 2, -k + 2, "decorated_pot[facing=south]")
    b.fill(-k + 1, 5, 0, k - 1, 5, 0, b.beam("x")), b.lamp(0, 4, 0, hanging=True)
    b.set(0, 1, k + 1, b.stair("stone_bricks", "north"))
    end = k + 3 + n * 4
    b.fill(-1, 0, k + 2, 1, 0, end, [("stone_bricks", 3), ("polished_andesite", 2)])
    for i in range(n):
        torii(b, 0, k + 4 + i * 4, 2, 5)
    for z in range(k + 2, end + 1, 4):
        for x in (-3, 3):
            if b.size != "small" or z == k + 2:
                stone_lamp(b, x, z)
    b.entry = (0, end + 1)
    surroundings(b, 3, trees=b.pick(1, 2, 3), lamps=0)


@kind("tea_house", EAST)
def tea_house(b: Build) -> None:
    """A quiet room by a pond."""
    st = b.style
    w, d = b.pick((6, 6), (9, 6), (12, 9))
    b.fill(-1, 0, -1, w + 1, 0, d + 2, b.aged("cobblestone"))
    b.fill(-1, 1, -1, w + 1, 1, d + 2, B.full(st.floor)), b.fill(0, 2, 0, w, 5, d, "air")
    paper_walls(b, 0, 0, w, d, 2, 5)
    m = w // 2
    for x in (m, m + 1):
        b.set(x, 2, d, "air"), b.set(x, 3, d, "air"), b.set(x, 4, d, b.beam("x"))
    b.fill(1, 1, 1, w - 1, 1, d - 1, "bamboo_mosaic")
    top = curled(b, 0, 0, w, d, 6)
    room = Room(b, 1, 1, w - 1, d - 1, 2, 4)
    room.keep(m, d - 1, 1), room.keep(m + 1, d - 1)
    b.set(m, 2, d // 2, b.slab(st.floor, "top")), b.set(m, 3, d // 2, "flower_pot" if b.chance(.4) else "potted_" + b.rng.choice(("bamboo", "azalea_bush", "cherry_sapling")))
    for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        b.set(m + dx, 2, d // 2 + dz, st.dye + "_carpet"), room.keep(m + dx, d // 2 + dz)
    furnish(room, ["chest:" + TEMPLE, "tank", "plant:bamboo", "pots", "smoker", "plant:cherry_sapling", "barrel:" + TEMPLE])
    b.set(m, 1, d + 3, b.stair("cobblestone", "north")), b.set(m, 0, d + 3, "cobblestone")
    r = b.pick(2, 3, 4)                    # the pond
    cx, cz = w + r + 4, d // 2
    cells = round_cells(r, .5, b, cx, cz)
    pool(b, cells, 0, liquid(b), "stone" if not st.hot else "blackstone")
    for x, z in cells:
        if not st.hot and b.chance(.2):
            b.set(x, 1, z, "lily_pad")
    stone_lamp(b, cx, cz - r - 2)
    b.entry = (m, d + 4)
    surroundings(b, 2, trees=2, lamps=1)


@kind("dojo", EAST)
def dojo(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 8), (12, 10), (18, 13))
    b.fill(-1, 0, -1, w + 1, 0, d + 1, b.aged("stone_bricks")), b.fill(0, 1, 0, w, 1, d, B.full(st.floor))
    b.fill(0, 2, 0, w, 6, d, "air")
    paper_walls(b, 0, 0, w, d, 2, 6, B.full(st.floor))
    m = w // 2
    b.fill(m - 1, 2, d, m + 1, 5, d, B.full(st.floor))
    b.door(m, 2, d), b.set(m - 1, 4, d + 1, st.dye + "_wall_banner[facing=south]"), b.set(m + 1, 4, d + 1, st.dye + "_wall_banner[facing=south]")
    y = 7
    if b.size == "large":                  # a second roof on a low upper storey
        curled(b, 0, 0, w, d, y, stop=8)
        y = 10
        b.ring(3, 3, w - 3, d - 3, 8, y, b.post())
        b.top = curled(b, 3, 3, w - 3, d - 3, y + 1)
    else:
        b.top = curled(b, 0, 0, w, d, y)
    b.fill(3, 1, 3, w - 3, 1, d - 3, st.dye + "_wool"), b.fill(4, 1, 4, w - 4, 1, d - 4, st.dye2 + "_wool")
    room = Room(b, 1, 1, w - 1, d - 1, 2, 5)
    room.keep(m, d - 1, 1)
    for s in (2, w - 2):                   # dummies to fight with
        b.set(s, 2, d // 2, "hay_block[axis=y]"), b.set(s, 3, d // 2, "carved_pumpkin[facing=%s]" % ("east" if s == 2 else "west"))
        room.keep(s, d // 2, 1)
    b.set(m, 2, 1, "gold_block"), b.set(m, 3, 1, "dragon_head[rotation=8]" if b.chance(.4) else "bell[attachment=floor,facing=south]")
    room.keep(m, 1)
    furnish(room, ["chest:village/village_weaponsmith", "grindstone", "pots", "plant:bamboo", "smithing_table", "chest:" + TEMPLE, "banner", "banner"])
    b.set(m, 1, d + 1, b.stair("stone_bricks", "north"))
    for s in (-3, 3):
        stone_lamp(b, m + s, d + 3)
    b.entry = (m, d + 2)
    surroundings(b, 3, trees=2, lamps=0)


@kind("shogun_castle", EAST)
def shogun_castle(b: Build) -> None:
    """White storeys with grey roofs on a sloping stone foot."""
    dress(b, roof="deepslate_tiles" if not b.style.hot else "polished_blackstone_bricks", trim="polished_blackstone_bricks")
    st = b.style
    k, foot, tiers = b.pick((5, 3, 2), (7, 4, 3), (9, 5, 3))
    for y in range(0, foot + 1):
        q = k + 3 - round(3 * (y / foot) ** .6)
        b.fill(-q, y, -q, q, y, q, b.aged("stone_bricks"))
    y, rooms = foot, []
    for i in range(tiers):
        q = k - 2 * i
        b.fill(-q, y, -q, q, y, q, B.full(st.floor)), b.fill(-q, y + 1, -q, q, y + 4, q, "air")
        b.ring(-q, -q, q, q, y + 1, y + 4, "white_concrete"), b.ring(-q, -q, q, q, y + 1, y + 1, B.full(st.floor))
        for s in range(-q + 2, q - 1, 3):
            for x, z in ((s, -q), (s, q), (-q, s), (q, s)):
                b.set(x, y + 3, z, "iron_bars"), b.set(x, y + 2, z, "iron_bars")
        for x in (-q, q):
            for z in (-q, q):
                b.fill(x, y + 1, z, x, y + 4, z, b.post())
        rooms.append(Room(b, -q + 1, -q + 1, q - 1, q - 1, y + 1, 4))
        last = i == tiers - 1
        top = curled(b, -q, -q, q, q, y + 5, stop=0 if last else 2 * (q - 2))
        b.fill(-q + 1, y + 5, -q + 1, q - 1, y + 5, q - 1, B.full(st.floor), keep=True)
        y += 5
    for s in (-1, 1):                      # golden fish on the ridge
        b.set(s, top, 0, B.full(st.roof)), b.set(s, top + 1, 0, "gold_block")
    b.set(0, top + 1, 0, b.slab(st.roof))
    b.fill(-1, 1, k, 1, foot, k + 3, "air")
    for i in range(foot + 4):              # stairs up through the foot
        yy, z = foot - i, k + 1 + i
        if yy < 1:
            break
        for x in (-1, 0, 1):
            b.set(x, yy, z, b.stair("stone_bricks", "north")), b.fill(x, 0, z, x, yy - 1, z, "stone_bricks")
            b.fill(x, yy + 1, z, x, yy + 3, z, "air")
    b.fill(-1, foot, k, 1, foot, k, B.full(st.floor)), b.fill(-1, foot + 1, k, 1, foot + 3, k, B.full(st.floor)), b.door(0, foot + 1, k)
    for low, up in zip(rooms, rooms[1:]):  # a ladder on a pole
        for yy in range(low.y, up.y):
            b.set(up.x0 + 1, yy, up.z0, b.post()), b.set(up.x0 + 1, yy, up.z0 + 1, "ladder[facing=south]")
        for room in (low, up):
            room.keep(up.x0 + 1, up.z0 + 1, 1)
    rooms[0].keep(0, k - 1, 1)
    furnish(rooms[0], ["lamp", "chest:village/village_weaponsmith", "banner", "table", "chest:village/village_armorer", "banner", "smithing_table", "pots", "barrel:" + TEMPLE])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "chest:" + TEMPLE, "banner", "plant:bamboo", "shelf"])
    b.entry = (0, k + foot + 1)
    surroundings(b, 2, trees=1)


@kind("zen_garden", EAST)
def zen_garden(b: Build) -> None:
    """Raked gravel with rocks, behind a low wall."""
    st = b.style
    w, d = b.pick((6, 5), (9, 7), (13, 10))
    b.fill(-w, -1, -d, w, -1, d, "stone")
    stones = []
    for _ in range(b.pick(2, 4, 6)):
        for _ in range(30):
            x, z = b.rng.randint(-w + 3, w - 3), b.rng.randint(-d + 3, d - 4)
            if all(math.hypot(x - p, z - q) > 5 for p, q in stones):
                stones.append((x, z))
                break
    for x in range(-w, w + 1):             # the rake goes around every rock
        for z in range(-d, d + 1):
            far = min(math.hypot(x - p, z - q) for p, q in stones)
            b.set(x, 0, z, "diorite" if (round(far) if far < 4 else x) % 2 else "calcite")
    for x, z in stones:
        for dx, dz, h in ((0, 0, b.rng.randint(1, 3)), (1, 0, 1), (0, 1, b.rng.randint(0, 1))):
            b.set(x + dx, 0, z + dz, "moss_block" if not st.hot else "blackstone")
            b.fill(x + dx, 1, z + dz, x + dx, h, z + dz, [("stone", 2), ("mossy_cobblestone", 2), ("andesite", 1)]) if h else None
    b.ring(-w - 1, -d - 1, w + 1, d + 1, 0, 0, "stone_bricks"), b.ring(-w - 1, -d - 1, w + 1, d + 1, 1, 2, "white_terracotta")
    b.ring(-w - 1, -d - 1, w + 1, d + 1, 3, 3, b.slab(st.roof))
    for x in (-w - 1, w + 1):
        for z in (-d - 1, d + 1):
            b.fill(x, 1, z, x, 3, z, b.post()), b.lamp(x, 4, z)
    b.fill(-1, 0, d - 1, 1, 0, d + 1, B.full(st.floor)), b.fill(-1, 1, d + 1, 1, 3, d + 1, "air")
    for s in (-2, 2):
        b.fill(s, 1, d + 1, s, 4, d + 1, b.post())
    b.fill(-3, 5, d + 1, 3, 5, d + 1, b.slab(st.roof)), b.fill(-2, 4, d + 1, 2, 4, d + 1, b.beam("x"))
    b.fill(-2, 0, -d, 2, 0, -d + 1, B.full(st.floor))        # a seat to look from
    for x in (-1, 0, 1):
        b.set(x, 1, -d, b.stair(st.floor, "north"))
    b.set(2, 1, -d, "potted_bamboo"), b.chest(-2, 1, -d, "south", TEMPLE)
    b.entry = (0, d + 2)
    surroundings(b, 3, trees=1, lamps=0)


@kind("dragon_gate", EAST)
def dragon_gate(b: Build) -> None:
    """A gate of honour with three roofs and stone lions."""
    dress(b, roof="dark_prismarine" if b.chance(.6) else "deepslate_tiles", trim="polished_blackstone_bricks")
    st = b.style
    a, c, high = b.pick((2, 5, 6), (3, 8, 8), (4, 11, 10))
    b.fill(-c - 1, 0, -2, c + 1, 0, 2, b.aged("stone_bricks"))
    for x in (-c, -a, a, c):
        tall = high if abs(x) == a else high - 2
        b.fill(x - 0, 1, -1, x, 1, 1, "chiseled_stone_bricks"), b.fill(x, 2, 0, x, tall, 0, RED + "[axis=y]")
    for x0, x1, y in ((-c, -a, high - 2), (a, c, high - 2), (-a, a, high)):
        b.fill(x0, y - 1, 0, x1, y - 1, 0, RED + "[axis=x]"), b.fill(x0, y, 0, x1, y, 0, RED + "[axis=x]")
        for x in range(x0 + 1, x1):
            b.set(x, y - 1, 0, "gold_block" if (x - x0) % 2 else "lapis_block")
        b.fill(x0, y + 1, 0, x1, y + 1, 0, RED + "[axis=x]")
        top = hip(b, x0, 0, x1, 0, y + 2, st.roof, st.trim, over=2)
        for x in (x0 - 2, x1 + 2):         # ends turned up
            for z in (-2, 2):
                if b.get(x, y + 1, z).name.endswith("_stairs"):
                    b.set(x, y + 2, z, b.slab(st.trim))
        b.lamp((x0 + x1) // 2, y - 2, 0, hanging=True)
        if x0 == -a:
            b.set(0, top + 1, 0, "gold_block"), b.set(-1, top + 1, 0, "dragon_head[rotation=12]") if b.empty(-1, top + 1, 0) and B.is_full(b.get(-1, top, 0).name) else None
    for s in (-1, 1):                      # lions
        x, z = s * (a + 1), 3
        b.set(x, 0, z, "stone_bricks"), b.set(x, 1, z, "polished_andesite"), b.set(x, 2, z, "chiseled_stone_bricks")
        b.set(x, 1, z - 1, "polished_andesite_stairs[facing=south]"), b.set(x, 0, z - 1, "stone_bricks")
        b.set(x, 3, z, b.slab("polished_andesite"))
    b.fill(-a + 1, 0, -4, a - 1, 0, 5, [("stone_bricks", 3), ("polished_andesite", 2)])
    b.chest(c - 1, 1, -1, "south", TEMPLE)
    b.entry = (0, 6)
    surroundings(b, 3, trees=1)
