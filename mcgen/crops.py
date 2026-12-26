"""Fields, orchards and other places where things grow."""

from __future__ import annotations

import math

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .modern import entrance
from .parts import Room, furnish, surroundings
from .shapes import blob, sign

HOME = "village/village_plains_house"
_WARM = ("jungle", "swamp", "mangrove", "beach", "savanna", "lush_caves")


def plot(b: Build, w, d) -> None:
    """A frame of beams with lamps in the corners."""
    b.ring(0, 0, w, d, 0, 0, b.post("x"))
    b.fill(0, 0, 1, 0, 0, d - 1, b.post("z")), b.fill(w, 0, 1, w, 0, d - 1, b.post("z"))
    for x in (0, w):
        for z in (0, d):
            b.set(x, 0, z, b.post()), b.set(x, 1, z, b.fence()), b.lamp(x, 2, z)


def fenced(b: Build, x0, z0, x1, z1, what: str = "") -> None:
    """A fence around, with a gate in the south."""
    b.ring(x0, z0, x1, z1, 1, 1, what or b.fence())
    m = (x0 + x1) // 2
    b.set(m, 1, z1, State(b.style.floor + "_fence_gate", (("facing", "south"),)))
    b.entry = (m, z1 + 1)


def store(b: Build, x, y, z, way: str = "south") -> None:
    """What stands at the edge of every field."""
    b.chest(x, y, z, way, HOME)
    dx, _, dz = B.SIDES[B.CLOCKWISE[way]]
    b.set(x + dx, y, z + dz, "composter[level=6]")


@kind("pumpkin_patch", ("plains", "forest", "taiga", "dark_forest", "birch_forest", "savanna", "jungle"))
def pumpkin_patch(b: Build) -> None:
    st = b.style
    w, d = b.pick((10, 8), (14, 11), (20, 15))
    melons = b.style.family in ("jungle", "savanna") or b.chance(.35)
    plot(b, w, d)
    for x in range(1, w):
        for z in range(1, d):
            if x % 4 == 2:
                b.set(x, 0, z, "farmland[moisture=7]"), b.set(x, 1, z, "melon_stem[age=7]" if melons and z > d // 2 else "pumpkin_stem[age=7]")
            elif x % 4 == 0:
                b.set(x, 0, z, "water")
            else:
                b.set(x, 0, z, st.ground)
                if b.chance(.33):
                    b.set(x, 1, z, "melon" if melons and z > d // 2 else b.rng.choice(("pumpkin", "pumpkin", "carved_pumpkin[facing=south]")))
    for x in range(4, w, 4):
        b.set(x, 1, d // 2, b.slab(st.floor))
    x, z = w // 2 + (1 if (w // 2) % 4 == 0 else 0), d // 2                   # a giant one in the middle
    if b.size != "small":
        q = b.pick(1, 1.7, 2.4)
        b.fill(x - 2, 0, z - 2, x + 2, 0, z + 2, st.ground)
        for xx in range(x - 3, x + 4):
            for zz in range(z - 3, z + 4):
                for y in range(1, 9):
                    if math.hypot(xx - x, zz - z, (y - 1 - q) * 1.1) <= q + .4:
                        b.set(xx, y, zz, "orange_terracotta" if (xx + zz) % 2 else "orange_concrete")
        top = int(1 + q + (q + .4) / 1.1)
        b.set(x, top + 1, z, b.post()), b.set(x + 1, top + 1, z, B.leaves(st.post))
        front = z + round(q)
        for dx in (-1, 1):
            b.set(x + dx, 1 + round(q) + 1, front, "ochre_froglight[axis=y]")
        b.set(x, 1 + round(q) - 0, front, "ochre_froglight[axis=y]") if q > 2 else None
    store(b, 1, 1, d + 1)
    b.set(1, 0, d + 1, st.ground)
    b.entry = None
    surroundings(b, 2)


@kind("berry_field", ("taiga", "snowy", "forest", "dark_forest", "mountains", "pale_garden"))
def berry_field(b: Build) -> None:
    st = b.style
    w, d = b.pick((10, 9), (14, 12), (20, 16))
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            path_ = z % 3 == 0 or x in (0, w)
            b.set(x, 0, z, "coarse_dirt" if path_ else "podzol")
            if not path_:
                b.set(x, 1, z, sign("sweet_berry_bush", age=b.rng.randint(1, 3)))
    fenced(b, -1, -1, w + 1, d + 1)
    for x in range(-1, w + 2):
        for z in (-1, d + 1):
            b.set(x, 0, z, st.ground)
    for z in range(-1, d + 2):
        for x in (-1, w + 1):
            b.set(x, 0, z, st.ground)
    for z in range(3, d, 6):
        b.set(w // 2, 1, z, b.fence()), b.lamp(w // 2, 2, z)
    b.set(0, 1, 0, "barrel[facing=up]"), b.chest(1, 1, 0, "south", HOME), b.set(2, 1, 0, "composter[level=4]")
    surroundings(b, 2)


@kind("sugar_cane", _WARM + ("plains", "desert"))
def sugar_cane(b: Build) -> None:
    st = b.style
    w, d = b.pick((9, 9), (13, 13), (21, 17))
    soil = "sand" if st.ground in B.SAND else "dirt"
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            edge = x in (0, w) or z in (0, d)
            wet = not edge and x % 4 == 2
            b.set(x, 0, z, B.full(st.base) if edge else "water" if wet else soil)
            b.set(x, -1, z, B.full(st.base))
            if not edge and not wet and x % 4 in (1, 3):
                for y in range(1, 1 + b.rng.randint(2, 3)):
                    b.set(x, y, z, "sugar_cane")
    for x in range(1, w):                  # a footbridge across
        b.set(x, 1, d // 2, b.slab(st.floor)), b.fill(x, 2, d // 2, x, 3, d // 2, "air")
    for x in (0, w):
        for z in (0, d // 2, d):
            b.set(x, 1, z, b.fence(st.base)), b.lamp(x, 2, z)
    store(b, 2, 1, d + 1)
    b.set(2, 0, d + 1, st.ground), b.set(1, 0, d + 1, st.ground)
    b.entry = None
    surroundings(b, 2)


@kind("bamboo_farm", ("jungle", "lush_caves", "cherry", "swamp"))
def bamboo_farm(b: Build) -> None:
    w, d = b.pick((9, 9), (13, 13), (19, 17))
    b.fill(0, 0, 0, w, 0, d, "podzol")
    top = b.pick(6, 8, 11)
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            path_ = abs(x - w // 2) < 1 or abs(z - d // 2) < 1
            if path_:
                b.set(x, 0, z, "gravel")
            elif x in (0, w) or z in (0, d):
                continue
            elif b.chance(.45):
                tall = b.rng.randint(top // 2, top)
                for y in range(1, tall + 1):
                    leaf = "large" if y >= tall - 1 else "small" if y == tall - 2 else "none"
                    b.set(x, y, z, sign("bamboo", age=1, leaves=leaf, stage=0))
    fenced(b, 0, 0, w, d, "bamboo_fence")
    b.set(w // 2, 1, d, "bamboo_fence_gate[facing=south]")
    m, c = w // 2, d // 2                  # a tea table in the middle
    b.fill(m - 1, 1, c - 1, m + 1, top, c + 1, "air"), b.fill(m - 1, 0, c - 1, m + 1, 0, c + 1, "bamboo_mosaic")
    b.set(m, 1, c, "bamboo_mosaic_slab[type=top]")
    b.set(m, 2, c, "potted_bamboo")
    for s, way in ((-1, "west"), (1, "east")):
        b.set(m + s, 1, c, f"bamboo_stairs[facing={way}]")
    for x in (m - 2, m + 2):
        for z in (c - 2, c + 2):
            b.fill(x, 1, z, x, 4, z, "bamboo_block[axis=y]")
    for i in range(3):
        b.ring(m - 3 + i, c - 3 + i, m + 3 - i, c + 3 - i, 5 + i // 2, 5 + i // 2, sign("bamboo_slab", type="top" if i % 2 else "bottom"))
    b.fill(m - 1, 6, c - 1, m + 1, 6, c + 1, "bamboo_mosaic_slab[type=bottom]"), b.set(m, 4, c, "air"), b.lamp(m, 5, c, hanging=True)
    b.set(m, 6, c, "bamboo_planks")
    store(b, w + 2, 1, 1)
    b.fill(w + 1, 0, 0, w + 2, 0, 2, b.style.ground)
    surroundings(b, 2)


@kind("cactus_farm", ("desert", "badlands"))
def cactus_farm(b: Build) -> None:
    w, d = b.pick((10, 10), (14, 14), (20, 18))
    s = b.style.base
    b.fill(0, 0, 0, w, 0, d, "sand" if b.style.family != "badlands" else "red_sand")
    b.ring(0, 0, w, d, 0, 0, B.full(s)), b.ring(0, 0, w, d, 1, 1, b.slab(s))
    for x in range(2, w - 1, 2):
        for z in range(2, d - 1, 2):
            if (x + z) % 4 == 0 and z != d // 2:
                for y in range(1, 1 + b.rng.randint(1, 4)):
                    b.set(x, y, z, "cactus[age=0]")
            elif z != d // 2 and b.chance(.35):
                b.set(x, 1, z, "dead_bush")
    b.set(w // 2, 1, d, "air"), b.fill(w // 2 - 1, 1, d, w // 2 + 1, 1, d, "air")
    for x in (0, w):
        for z in (0, d):
            b.fill(x, 1, z, x, 2, z, B.full(s)), b.lamp(x, 3, z)
    for x in (w // 2 - 2, w // 2 + 2):
        b.fill(x, 1, d, x, 3, d, B.full(s))
    b.fill(w // 2 - 2, 4, d, w // 2 + 2, 4, d, b.slab(s))
    store(b, 2, 1, d + 1)
    b.fill(1, 0, d + 1, 2, 0, d + 1, b.style.ground)
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("nether_garden", ("nether_wastes", "crimson_forest", "warped_forest", "soul_valley", "basalt"))
def nether_garden(b: Build) -> None:
    w, d = b.pick((9, 9), (13, 13), (19, 17))
    s = "nether_bricks"
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            edge = x in (0, w) or z in (0, d)
            way = x == w // 2 or z == d // 2
            b.set(x, 0, z, B.full(s) if edge or way else "soul_sand")
            if not edge and not way:
                b.set(x, 1, z, sign("nether_wart", age=b.rng.randint(1, 3)))
    b.ring(0, 0, w, d, 1, 1, "nether_brick_fence")
    m, c = w // 2, d // 2
    for x, z in ((m, d), (m, 0)):
        b.set(x, 1, z, "air")
        for dx in (-1, 1):
            b.fill(x + dx, 1, z, x + dx, 3, z, B.full(s))
        b.fill(x - 1, 4, z, x + 1, 4, z, b.slab(s)), b.set(x, 4, z, B.full(s)), b.lamp(x, 3, z, hanging=True)
    b.fill(m - 1, 1, c - 1, m + 1, 1, c + 1, B.full(s)), b.set(m, 1, c, "lava")
    b.set(m, 0, c, B.full(s))
    for x in (0, w):
        for z in (0, d):
            b.fill(x, 1, z, x, 3, z, B.full(s)), b.set(x, 4, z, "shroomlight")
    for x, z, wood in ((m - 3, c - 3, "crimson"), (m + 3, c + 3, "warped")):
        if b.size != "small":              # a tall fungus of both kinds
            b.set(x, 0, z, wood + "_nylium")
            for y in range(1, 6):
                b.set(x, y, z, wood + "_stem[axis=y]")
            for y, q in ((5, 2), (6, 2), (7, 1)):
                b.disc(x, z, q, y, y, B.leaves(wood), keep=True)
            b.set(x + 1, 5, z + 1, "shroomlight")
    b.chest(m + 2, 1, d + 1, "south", "nether_bridge"), b.set(m + 2, 0, d + 1, b.style.ground)
    b.entry = (m, d + 1)
    surroundings(b, 2)


@kind("orchard", ("plains", "forest", "birch_forest", "cherry", "savanna", "jungle", "mangrove"))
def orchard(b: Build) -> None:
    st = b.style
    n, k = b.pick((2, 2), (3, 2), (4, 3))
    w, d = n * 6 - 1, k * 6 - 1
    b.fill(0, 0, 0, w, 0, d, st.ground)
    trunk, crown = st.tree if st.tree[0] in B.WOODS else ("oak", "oak")
    fruit = b.rng.choice(("red_wool", "orange_wool", "yellow_wool", "lime_wool"))
    for i in range(n):
        for j in range(k):
            x, z = 2 + i * 6, 2 + j * 6
            tall = b.rng.randint(3, 4)
            b.fill(x, 1, z, x, tall + 1, z, b.post("y", trunk))
            blob(b, x, tall + 2, z, 2, 1.6, 2, B.leaves(crown) if crown in B.WOODS else "flowering_azalea_leaves", keep=True)
            for _ in range(5):             # fruit among the leaves
                spot = (x + b.rng.randint(-2, 2), tall + 1 + b.rng.randint(0, 1), z + b.rng.randint(-2, 2))
                if b.get(*spot).name.endswith("leaves"):
                    b.set(*spot, fruit)
    fenced(b, -1, -1, w + 1, d + 1)
    for x in range(-1, w + 2):
        for z in range(-1, d + 2):
            b.set(x, 0, z, st.ground, keep=True)
            if b.empty(x, 1, z) and b.chance(.12):
                b.set(x, 1, z, "short_grass" if st.ground == "grass_block" else "air")
    for x, z in ((5, 2), (5, 3)):
        b.set(x, 1, z, "barrel[facing=up]")
    b.barrel(5, 1, 4, "up", HOME)
    surroundings(b, 1)


@kind("vineyard", ("savanna", "plains", "birch_forest", "badlands", "lush_caves", "desert"))
def vineyard(b: Build) -> None:
    st = b.style
    w, d = b.pick((11, 9), (16, 13), (22, 17))
    grape = b.rng.choice(("purple_wool", "red_wool", "lime_wool"))
    b.fill(0, 0, 0, w, 0, d, [("coarse_dirt", 2), ("rooted_dirt", 1), (st.ground, 1)] if B.is_full(st.ground) else "coarse_dirt")
    for z in range(1, d - 1, 3):           # rows of vines on wires
        for x in range(0, w + 1):
            if x % 4 == 0:
                b.fill(x, 1, z, x, 3, z, b.fence())
            else:
                b.set(x, 1, z, b.fence()) if x % 4 == 2 else b.set(x, 1, z, "air")
                b.set(x, 2, z, "azalea_leaves" if b.chance(.7) else grape)
                b.set(x, 3, z, "azalea_leaves" if b.chance(.8) else "flowering_azalea_leaves")
    x0 = w // 2 - 2                        # vats and a press under a roof
    z0 = d + 1
    b.fill(x0, 0, z0, x0 + 5, 0, z0 + 3, B.full(st.floor))
    for x in (x0, x0 + 5):
        for z in (z0, z0 + 3):
            b.fill(x, 1, z, x, 3, z, b.post())
    b.fill(x0 - 1, 4, z0 - 1, x0 + 6, 4, z0 + 4, b.slab(st.roof))
    b.set(x0 + 1, 1, z0, "barrel[facing=south]"), b.set(x0 + 2, 1, z0, "barrel[facing=south]"), b.set(x0 + 1, 2, z0, "barrel[facing=south]")
    b.barrel(x0 + 2, 2, z0, "south", HOME)
    b.set(x0 + 4, 1, z0, "cauldron"), b.set(x0 + 3, 1, z0, "composter[level=3]"), b.lamp(x0 + 3, 3, z0 + 1, hanging=True) if B.is_full(st.roof) else None
    b.entry = (x0 + 2, z0 + 4)
    surroundings(b, 2)


@kind("cocoa_farm", ("jungle", "lush_caves", "mangrove"))
def cocoa_farm(b: Build) -> None:
    w, d, tall = b.pick((9, 6, 5), (13, 10, 6), (19, 14, 8))
    st = b.style
    b.fill(0, 0, 0, w, 0, d, st.ground)
    for x in range(1, w, 4):
        for z in range(1, d, 4):
            b.fill(x, 1, z, x, tall, z, "jungle_log[axis=y]")
            for y in range(1, tall):
                for way, (dx, _, dz) in B.SIDES.items():
                    if b.chance(.6):
                        b.set(x + dx, y, z + dz, sign("cocoa", age=b.rng.randint(0, 2), facing=B.OPPOSITE[way]))
            blob(b, x, tall + 1, z, 1.6, 1, 1.6, "jungle_leaves", keep=True)
    for x in range(1, w - 3, 4):           # planks to walk on, higher up
        if tall > 5:
            b.fill(x + 1, tall, 1, x + 3, tall, 1, "jungle_slab[type=top]", keep=True)
    fenced(b, -1, -1, w, d)
    store(b, 3, 1, d - 1, "north")
    surroundings(b, 2)


@kind("apiary", ("plains", "forest", "birch_forest", "cherry", "lush_caves", "savanna"))
def apiary(b: Build) -> None:
    st = b.style
    w, d = b.pick((10, 9), (14, 12), (19, 15))
    b.fill(0, 0, 0, w, 0, d, "grass_block" if not st.hot else st.ground)
    flowers = b.rng.sample(["poppy", "dandelion", "cornflower", "allium", "azure_bluet", "oxeye_daisy", "orange_tulip", "lily_of_the_valley"], 4)
    for x in range(1, w):
        for z in range(1, d):
            if b.chance(.6) and z % 5 and x != w // 2:
                b.set(x, 1, z, flowers[(x // 3 + z // 3) % 4])
    for x in range(2, w - 1, 3):           # hives on stands, smoke below keeps the bees calm
        if abs(x - w // 2) < 2:
            continue
        for z in range(3, d - 1, 5):
            b.set(x, 1, z, "campfire[lit=true,signal_fire=false]"), b.set(x, 0, z, B.full(st.base))
            for dx in (-1, 1):
                b.fill(x + dx, 1, z, x + dx, 2, z, b.fence())
            b.set(x, 3, z, "beehive[facing=south,honey_level=5]"), b.fill(x - 1, 4, z, x + 1, 4, z, b.slab(st.roof))
            for dx in (-1, 1):
                b.set(x + dx, 3, z, b.fence())
    m = w // 2                             # an arbour with honey
    b.fill(m, 0, 0, m, 0, d, st.path if B.is_full(st.path) else "gravel")
    for z in range(0, d + 1):
        b.set(m, 1, z, "air")
    b.set(m, 1, 0, "honeycomb_block"), b.set(m, 2, 0, "honey_block"), b.set(m - 1, 1, 0, "barrel[facing=up]"), b.chest(m + 1, 1, 0, "south", HOME)
    fenced(b, -1, -1, w + 1, d + 1)
    surroundings(b, 2, trees=1)


@kind("mushroom_farm", ("mushroom", "dark_forest", "swamp", "taiga", "pale_garden"))
def mushroom_farm(b: Build) -> None:
    """A low, dark house with beds of mushrooms."""
    st = b.style
    w, d = b.pick((9, 9), (12, 13), (16, 18))
    s = B.full(st.base)
    b.fill(0, 0, 0, w, 0, d, "mycelium"), b.fill(0, 1, 0, w, 5, d, "air")
    b.ring(0, 0, w, d, 0, 3, b.aged(st.base))
    m = w // 2
    b.fill(m, 0, 1, m, 0, d - 1, s)
    for x in range(1, w):
        for z in range(1, d):
            if x == m:
                continue
            if z % 4 == 0:
                b.set(x, 0, z, s)
            elif b.chance(.65):
                b.set(x, 1, z, "red_mushroom" if (z // 4) % 2 else "brown_mushroom")
    top = 0
    for x in range(-1, w + 2):             # a roof overgrown like a hill
        rise = min(x + 1, w + 1 - x)
        y = 4 + min(rise // 2, 3)
        top = max(top, y)
        for z in range(-1, d + 2):
            if z in (0, d) and 0 <= x <= w:
                b.fill(x, 4, z, x, y, z, s)
            b.set(x, y, z, "mycelium" if st.family == "mushroom" else st.ground)
            if rise // 2 != (rise + 1) // 2 and rise // 2 < 3:
                b.set(x, y - 1, z, st.under, keep=True) if x in (0, w) else None
            if b.chance(.12):
                b.set(x, y + 1, z, "red_mushroom" if st.family == "mushroom" or st.ground == "podzol" else "air")
    for z in range(3, d - 1, 5):
        b.set(1, 3, z, "redstone_wall_torch[facing=east,lit=true]"), b.set(w - 1, 3, z, "redstone_wall_torch[facing=west,lit=true]")
    b.door(m, 1, d)
    b.fill(1, 0, 1, m - 1, 0, 1, s)
    b.set(1, 1, 1, "composter[level=7]"), b.chest(2, 1, 1, "south", HOME)
    for x, z, cap in ((-2, d - 1, "red"), (w + 2, 2, "brown")):
        if b.size != "small":
            b.fill(x, 1, z, x, 5, z, "mushroom_stem")
            b.disc(x, z, 2, 6, 6, cap + "_mushroom_block"), b.set(x, 0, z, "mycelium")
    b.entry = (m, d + 1)
    surroundings(b, 2)


@kind("terraces", ("mountains", "jungle", "cherry", "savanna", "desert", "forest", "plains"))
def terraces(b: Build) -> None:
    """Hanging gardens: steps cut in a slope with water running along them."""
    st = b.style
    w, n, deep, h = b.pick((10, 3, 4, 2), (15, 4, 4, 2), (22, 5, 5, 3))
    crops = ["wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]", "wheat[age=5]"]
    for i in range(n):
        z1 = -i * deep
        top = i * h
        b.fill(0, 0, z1 - deep + 1, w, top, z1, b.aged(st.base))
        for x in range(1, w):
            for z in range(z1 - deep + 2, z1):
                wet = z == z1 - deep + 2
                b.set(x, top, z, "water" if wet else "farmland[moisture=7]"), b.set(x, max(0, top - 1), z, st.under) if top else None
                if not wet:
                    b.set(x, top + 1, z, crops[(i + x // 5) % 5])
            if b.chance(.5) and i:         # plants hang over the wall
                for y in range(1, h + 1):
                    if b.chance(.7) and y < h + 1:
                        b.set(x, top - y + 0, z1 + 1, "vine[north=true]", keep=True) if b.get(x, top - y, z1 + 1).name == "air" and top - y > (i - 1) * h + 1 else None
        for x in (0, w):
            b.set(x, top + 1, z1, b.fence(st.base)), b.lamp(x, top + 2, z1)
    m = w // 2
    for i in range(1, n):                  # stairs in the middle
        for k in range(h):
            z, y = -(i - 1) * deep - deep + h - k, (i - 1) * h + 1 + k
            for x in (m, m + 1):
                b.set(x, y, z, b.stair(st.base, "north"))
                b.fill(x, (i - 1) * h, z, x, y - 1, z, B.full(st.base))
                b.fill(x, y + 1, z, x, y + 3, z, "air")
    for i in range(n):
        for z in range(-i * deep - deep + 2, -i * deep + 1):
            for x in (m, m + 1):
                if b.get(x, i * h, z).name in ("farmland", "water"):
                    b.set(x, i * h, z, B.full(st.base)), b.set(x, i * h + 1, z, "air") if not b.get(x, i * h + 1, z).name.endswith("_stairs") else None
    b.chest(1, (n - 1) * h + 1, -n * deep + 1, "south", HOME)
    b.entry = (m, 1)
    surroundings(b, 2)


@kind("vertical_farm")
def vertical_farm(b: Build) -> None:
    """A glass tower with a field on every floor."""
    from .future import tomorrow
    glow, glass = tomorrow(b)
    r, floors, h = b.pick((4, 3, 4), (6, 4, 5), (7, 5, 5))
    crops = b.rng.sample(["wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]", "sweet_berry_bush[age=3]", "short_grass"], floors)
    if "short_grass" in crops:
        crops[crops.index("short_grass")] = "torchflower"
    for i in range(floors):
        y = i * h
        b.fill(-r, y, -r, r, y + h, r, "air")
        b.ring(-r, -r, r, r, y, y + h, glass)
        b.fill(-r, y, -r, r, y, r, "smooth_quartz")
        for x in (-r, r):
            for z in (-r, r):
                b.fill(x, y, z, x, y + h, z, "white_concrete")
        for x in range(-r + 1, r):
            for z in range(-r + 1, r):
                if abs(x) <= 1 and z >= -1:
                    continue
                b.set(x, y + 1, z, "smooth_quartz")
                wet = abs(x) == r // 2 + 1 and z % 3 == 0
                b.set(x, y + 1, z, "water" if wet else "farmland[moisture=7]" if crops[i] not in ("sweet_berry_bush[age=3]", "torchflower") else "grass_block")
                if not wet:
                    b.set(x, y + 2, z, crops[i])
        for z in range(-1, r):
            for x in (-2, 2):
                b.set(x, y + 1, z, "smooth_quartz"), b.set(x, y + 2, z, "air")
        for x in range(-1, 2):
            b.set(x, y + 1, -2, "smooth_quartz"), b.set(x, y + 2, -2, "air")
        for x in range(-r + 2, r - 1, 3):
            for z in range(-r + 2, r - 1, 3):
                b.set(x, y + h, z, glow)
    top = floors * h
    b.fill(-r, top, -r, r, top, r, "smooth_quartz"), b.ring(-r, -r, r, r, top, top, "white_concrete")
    for x in range(-r + 2, r - 1, 3):
        for z in range(-r + 2, r - 1, 3):
            b.set(x, top, z, glow)
    b.fill(0, 1, 0, 0, top, 0, "white_concrete")
    for y in range(1, top + 1):
        b.set(0, y, 1, "ladder[facing=south]")
    b.fill(-r + 1, top + 1, -r + 1, r - 1, top + 1, r - 1, "daylight_detector"), b.fill(-1, top + 1, 0, 1, top + 1, r - 1, "air")
    b.fill(-1, 1, r, 1, 3, r, "white_concrete")
    entrance(b, 0, 1, r)
    room = Room(b, -1, 0, 1, r - 1, 1, 3)
    for z in range(0, r):
        room.keep(0, z)
    furnish(room, ["chest:" + HOME, "composter", "barrel:" + HOME])
    b.entry = (0, r + 1)
    surroundings(b, 2)
