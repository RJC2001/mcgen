"""The North of the Vikings: longhouses, runes and dragon ships."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import Room, furnish, hip, house, surroundings
from .shapes import dress, land

NORTH = ("taiga", "snowy", "mountains", "plains", "forest", "birch_forest", "dark_forest")
STORE = "village/village_taiga_house"


def dragon(b: Build, x, y, z, way: int, along: str = "z") -> None:
    """A carved head at the end of a beam, looking ``way`` (-1 or 1)."""
    wood = b.style.trim if b.style.trim in B.WOODS else "dark_oak"
    face = {("z", 1): "south", ("z", -1): "north", ("x", 1): "east", ("x", -1): "west"}[along, way]
    put = lambda t, h, what: b.set(*((x, y + h, z + t * way) if along == "z" else (x + t * way, y + h, z)), what)  # noqa: E731
    put(0, 0, B.full(wood)), put(1, 1, B.full(wood)), put(0, 1, B.full(wood)), put(1, 2, B.full(wood)), put(2, 2, b.stair(wood, B.OPPOSITE[face], "top"))
    put(1, 3, b.stair(wood, face))


@kind("longhouse", NORTH)
def longhouse(b: Build) -> None:
    """A hall with a roof down to the ground and a fire in the middle."""
    st = b.style
    r, long = b.pick(4, 5, 6), b.pick(13, 19, 25)
    dark = st.trim if st.trim in B.WOODS else "dark_oak"
    m = long / 2
    for z in range(0, long + 1):
        q = r - round(1.2 * abs((z - m) / m) ** 2.2)            # the sides are bowed like a ship
        end = z in (0, long)
        for x in range(-q, q + 1):
            b.set(x, 0, z, b.mix(b.aged(st.base)) if abs(x) == q else B.full(st.floor) if abs(x) > 1 else "coarse_dirt" if not st.hot else st.ground)
            peak = q - abs(x) + 3
            for y in range(1, peak):
                b.set(x, y, z, b.mix(b.aged(st.base)) if abs(x) == q and y == 1 else (b.post() if x % 2 else B.full(st.floor)) if abs(x) == q or end else "air")
        for i in range(q + 2):             # the roof
            y = 2 + i
            stuff = dark if end or i == 0 else st.roof if st.roof in B.WITH_STAIRS else dark
            for s, way in ((-1, "east"), (1, "west")):
                x = s * (q + 1 - i)
                if x:
                    b.set(x, y, z, b.stair(stuff, way)), b.set(x, y - 1, z, b.stair(stuff, B.OPPOSITE[way], "top"), keep=True) if 0 < i else None
                else:
                    b.set(0, y, z, b.post("z", dark)), b.set(0, y - 1, z, B.full(dark))
    top = r + 3
    for z in range(4, long - 3, 5):        # posts and the smoke hole
        q = r - 2
        for x in (-q, q):
            y = 1
            while b.empty(x, y, z):
                b.set(x, y, z, b.post())
                y += 1
    for z in range(5, long - 4, 4):
        b.set(0, 0, z, "cobblestone" if not st.hot else "blackstone"), b.set(0, 1, z, "campfire[lit=true]")
    b.fill(0, 1, long, 0, 2, long, "air"), b.set(0, 0, long, B.full(st.floor)), b.door(0, 1, long)
    q = r - 1
    for z, way in ((long, 1), (0, -1)):
        dragon(b, 0, q + 3, z + way, way)
        for s in (-1, 1):
            b.set(s * 2, 2, z + way, st.dye + "_wall_banner[facing=%s]" % ("south" if way > 0 else "north"))
    room = Room(b, -r + 2, 2, r - 2, long - 2, 1, 2)
    for z in range(0, long):
        room.keep(0, z)
    furnish(room, ["bed", "bed", "chest:" + STORE, "barrel:" + STORE, "crafting_table", "smoker", "seat", "seat", "seat", "barrel:" + STORE, "loom",
                   "chest:village/village_weaponsmith", "bed", "seat"][:b.pick(7, 10, 14)])
    b.entry = (0, long + 1)
    surroundings(b, 3, trees=1)


@kind("stave_church", NORTH)
def stave_church(b: Build) -> None:
    dress(b, wall="dark_oak_planks", roof="dark_oak" if b.style.key != "dark_forest" else "spruce", trim="spruce", floor="spruce")
    st = b.style
    k, tiers = b.pick((5, 2), (7, 3), (8, 3))
    b.fill(-k - 1, 0, -k - 1, k + 1, 0, k + 1, b.aged("cobblestone"))
    y = 0
    for i in range(tiers):
        q = k - i * 2 - (i > 0)
        high = 4 if i == 0 else 3
        b.fill(-q, y + 1, -q, q, y + high, q, "air"), b.ring(-q, -q, q, q, y + 1, y + high, st.wall)
        for s in range(-q, q + 1, 2):
            for x, z in ((s, -q), (s, q), (-q, s), (q, s)):
                b.fill(x, y + 1, z, x, y + high, z, "spruce_log[axis=y]")
        for x, z in ((0, -q), (-q, 1 - q % 2), (q, 1 - q % 2)):
            b.set(x, y + high - 1, z, st.glass)
        last = i == tiers - 1
        nxt = k - (i + 1) * 2 - 1
        top = hip(b, -q, -q, q, q, y + high + 1, st.roof, st.trim, stop=0 if last else 2 * nxt)
        for s in (-1, 1):                  # gables with dragons over the middle of every side
            if i < 2 and b.size != "small":
                dragon(b, 0, top if last else y + high + 1, s * (q + 1), s) if s > 0 or i else None
        y = y + high + (q - nxt)
    spike = min(5, 30 - top)
    b.fill(0, top, 0, 0, top + spike, 0, "dark_oak_fence"), b.fill(0, top, 0, 0, top + 1, 0, "dark_oak_planks")
    b.set(0, top + spike, 0, "lightning_rod[facing=up]")
    b.fill(-1, 1, k, 1, 3, k, "spruce_planks"), b.door(0, 1, k)
    b.fill(-k + 1, 0, -k + 1, k - 1, 0, k - 1, "spruce_planks")
    room = Room(b, -k + 1, -k + 1, k - 1, k - 1, 1, 4)
    for z in range(-k + 3, k):
        room.keep(0, z)
        if z % 2 and z < k - 2:
            for x in range(2, k - 1):
                for s in (-1, 1):
                    b.set(s * x, 1, z, "spruce_stairs[facing=south]"), room.keep(s * x, z)
    b.set(0, 1, -k + 1, "gold_block"), b.set(0, 2, -k + 1, "candle[candles=4,lit=true]"), room.keep(0, -k + 1)
    furnish(room, ["chest:village/village_temple", "lectern", "shelf", "banner"])
    b.entry = (0, k + 1)
    surroundings(b, 3, trees=2)


@kind("turf_house", NORTH)
def turf_house(b: Build) -> None:
    """A home under a roof that grows."""
    st = b.style
    w, d, n = b.pick((8, 6, 1), (8, 8, 2), (8, 10, 3))
    green = st.ground if st.ground not in ("stone",) else "moss_block"
    for i in range(n):                     # gables side by side
        x0 = i * (w + 1)
        m = w // 2
        b.fill(x0, 0, 0, x0 + w, 0, d, b.aged("cobblestone"))
        for x in range(0, w + 1):
            peak = 3 + min(x, w - x)
            for z in range(0, d + 1):
                wall, end = x in (0, w), z in (0, d)
                for y in range(1, peak + 1):
                    b.set(x0 + x, y, z, st.under if wall and z not in (0, d) and st.under in B.SOIL else "mossy_cobblestone" if wall or z == 0 and y < 3 else
                          B.full(st.floor) if end else "air")
                b.set(x0 + x, peak + 1, z, green if 0 < z < d or wall else b.post("x")), b.set(x0 + x, peak, z, B.full(st.floor), keep=True)
                if not end and b.chance(.2) and green in B.SOIL and st.plants and x not in (0, w):
                    b.set(x0 + x, peak + 2, z, b.rng.choice(("short_grass", "fern", "dandelion")) if green in ("grass_block", "podzol", "moss_block") else "air")
        b.fill(x0 + 1, 0, 1, x0 + w - 1, 0, d - 1, B.full(st.floor))
        b.door(x0 + m, 1, d)
        for x in (m - 2, m + 2):
            b.set(x0 + x, 2, d, st.glass)
        b.set(x0 + m, 4, d, st.glass), b.set(x0 + m, 3, 0, st.glass)
        room = Room(b, x0 + 1, 1, x0 + w - 1, d - 1, 1, 3)
        room.keep(x0 + m, d - 1, 1)
        if i:                              # a way through from the house next to it
            b.fill(x0 - 1, 1, d // 2, x0, 2, d // 2, "air"), room.keep(x0 + 1, d // 2)
            b.set(x0 - 1, 0, d // 2, "cobblestone")
        if i < n - 1:
            room.keep(x0 + w - 1, d // 2)
        furnish(room, [["bed", "chest:" + STORE, "smoker", "crafting_table", "barrel:" + STORE, "plant:fern"], ["loom", "chest:" + STORE, "table", "seat", "tank"],
                       ["barrel:" + STORE, "logs", "stack:" + STORE, "composter[level=3]", "hay_block"]][i])
    b.entry = (w // 2, d + 1)
    surroundings(b, 3, trees=1)


@kind("palisade_fort", NORTH)
def palisade_fort(b: Build) -> None:
    st = b.style
    r = b.pick(7, 10, 13)
    for i in range(720):                   # sharpened logs
        a = i * math.pi / 360
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        if (x, 1, z) in b.cells:
            continue
        tall = 4 + (x + z) % 2
        b.fill(x, 0, z, x, tall, z, b.post()), b.set(x, tall + 1, z, b.fence())
    b.disc(0, 0, r - 1, 0, 0, [(st.path if B.is_full(st.path) else "coarse_dirt", 3), (st.ground, 2)], keep=True)
    b.fill(-1, 1, r, 1, 4, r, "air"), b.fill(-1, 0, r, 1, 0, r, "coarse_dirt")
    for s in (-1, 1):                      # the gate between two towers
        x = s * 3
        b.fill(x - 1, 0, r - 2, x + 1, 0, r, B.full(st.base))
        for px in (x - 1, x + 1):
            for z in (r - 2, r):
                b.fill(px, 1, z, px, 9, z, b.post())
        b.fill(x - 1, 6, r - 2, x + 1, 6, r, B.full(st.floor)), b.ring(x - 1, r - 2, x + 1, r, 7, 7, b.fence(), keep=True)
        hip(b, x - 1, r - 2, x + 1, r, 10, st.roof, st.trim, over=0 if r > 12 else 1)
        for y in range(1, 7):
            b.set(x, y, r - 2, "ladder[facing=north]"), b.set(x, y, r - 1, b.post())
        b.set(x, 7, r - 2, "air")
        b.set(x, 5, r, b.post()), b.set(x, 5, r + 1, st.dye + "_wall_banner[facing=south]") if r < 13 else None
    b.fill(-1, 5, r, 1, 5, r, b.post("x"))
    k = b.pick(2, 3, 4)                    # the hall of the chief inside
    rooms = house(b, -k, -r + 3, k, -r + 3 + b.pick(4, 6, 7), roof="side", lift=0, over=0)
    furnish(rooms[0], ["lamp", "bed", "chest:village/village_weaponsmith", "barrel:" + STORE, "smithing_table"])
    z = 0 if b.size == "small" else 2
    if b.size != "small":
        b.set(0, 0, z + 1, "cobblestone"), b.set(0, 1, z + 1, "campfire[lit=true]")
    for s in (-1, 1):
        for i in range(-1, 2):
            b.set(s * 3, 1, z + 1 + i, b.post("z"), keep=True)
    if b.size != "small":
        for s in (-1, 1):
            b.set(s * (r - 3), 1, 0, "hay_block[axis=y]"), b.set(s * (r - 3), 2, 0, "target"), b.set(s * (r - 3), 1, 3, "barrel[facing=up]")
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=1)


@kind("burial_mound", NORTH)
def burial_mound(b: Build) -> None:
    """A king lies in his ship under the hill."""
    st = b.style
    r = b.pick(7, 10, 13)
    high = b.pick(6, 8, 9)
    land(b, r, lambda x, z, far: high * (1 - far ** 2.4))
    q, long = b.pick(1, 2, 3), b.pick(3, 5, 7)
    b.fill(-q - 1, 0, -long, q + 1, 5, long, b.aged("cobblestone")), b.fill(-q, 1, -long + 1, q, 4, long - 1, "air")
    b.fill(-1, 1, long, 1, 4, r + 1, b.aged("mossy_cobblestone")), b.fill(0, 1, long, 0, 2, r + 1, "air"), b.fill(-1, 0, long, 1, 0, r + 1, "cobblestone")
    b.fill(-1, 3, r + 1, 1, 3, r + 1, "stone"), b.fill(-2, 1, r + 1, -2, 2, r + 1, "stone"), b.fill(2, 1, r + 1, 2, 2, r + 1, "stone")
    for z in range(-long + 1, long - 1):   # the ship
        w = q - 1 if abs(z) > long - 3 else q
        for x in (-w, w):
            b.set(x, 1, z, b.stair(st.trim if st.trim in B.WOODS else "dark_oak", "east" if x < 0 else "west", "top")) if w else b.set(0, 1, z, B.full(st.floor))
    if q:
        b.fill(0, 1, -1, 0, 1, 1, "smooth_stone"), b.set(0, 2, -1, "skeleton_skull[rotation=0]"), b.set(0, 2, 0, "gold_block")
    b.chest(0, 1, -long + 1, "south", "simple_dungeon")
    if q > 1:
        b.chest(1, 1, -long + 1, "south", "village/village_weaponsmith"), b.set(-1, 1, -long + 1, "gold_block")
    b.set(0, 4, 0, "soul_lantern[hanging=true]")
    for a in range(0, 360, b.pick(60, 45, 36)):    # stones around the hill
        x, z = round(math.cos(math.radians(a)) * (r + 1)), round(math.sin(math.radians(a)) * (r + 1))
        if abs(x) > 2 or z < 0:
            b.set(x, 0, z, "stone"), b.fill(x, 1, z, x, b.rng.randint(1, 3), z, b.rng.choice(("stone", "andesite", "mossy_cobblestone")))
    b.entry = (0, r + 2)
    surroundings(b, 1, lamps=0)


@kind("rune_stones", NORTH)
def rune_stones(b: Build) -> None:
    st = b.style
    n, r = b.pick(3, 6, 8), b.pick(4, 7, 10)
    glow = b.rng.choice(("sea_lantern", "verdant_froglight[axis=y]", "pearlescent_froglight[axis=y]"))
    b.disc(0, 0, r + 1, 0, 0, [(st.ground, 4), ("mossy_cobblestone", 1), ("cobblestone", 1)])
    for i in range(n):
        a = i * 2 * math.pi / n - math.pi / 2
        x, z, tall = round(math.cos(a) * r), round(math.sin(a) * r), b.rng.randint(4, 6) + (i == 0) * 2
        across = abs(math.sin(a)) > .7
        for s in (-1, 0, 1):
            px, pz = (x + s, z) if across else (x, z + s)
            b.set(px, 0, pz, "stone")
            b.fill(px, 1, pz, px, tall - abs(s) - b.rng.randint(0, 1) * abs(s), pz, [("stone", 4), ("andesite", 2), ("mossy_cobblestone", 1)])
        for y in range(2, tall):           # the runes
            if b.chance(.75):
                b.set(x, y, z, b.rng.choice((glow, "chiseled_stone_bricks", glow)))
    b.disc(0, 0, 1.4, 0, 0, "polished_deepslate"), b.set(0, 1, 0, "chiseled_deepslate"), b.set(0, 2, 0, "soul_campfire[lit=true]")
    b.chest(2, 1, 0, "east", "simple_dungeon"), b.set(-2, 1, 0, "skeleton_skull[rotation=4]")
    b.set(2, 0, 0, "polished_deepslate"), b.set(-2, 0, 0, "polished_deepslate")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=2, lamps=0)


@kind("drakkar", ("ocean", "beach", "taiga", "snowy"), "surface")
def drakkar(b: Build) -> None:
    """A dragon ship under a striped sail."""
    st = b.style
    long, beam = b.pick(14, 20, 26), b.pick(2, 3, 3)
    dark = st.trim if st.trim in B.WOODS else "dark_oak"
    m = long / 2
    for z in range(0, long + 1):
        t = abs(z - m) / m
        w, lift = round(beam * (1 - t ** 3)), round(3 * t ** 5)
        b.fill(-max(0, w - 1), -1, z, max(0, w - 1), -1, z, B.full(dark)) if t < .9 else None
        b.fill(-w, 0, z, w, 0, z, B.full(st.floor))
        for y in range(0, 2 + lift):
            for x in {-w, w}:
                b.set(x, y, z, B.full(dark) if y % 2 else B.full(st.floor))
        if w > 1 and z % 2 == 0 and t < .75:                      # shields and oars
            for s in (-1, 1):
                b.set(s * (w + 1), 1, z, (st.dye if z % 4 else "yellow") + "_wall_banner[facing=%s]" % ("east" if s > 0 else "west")) if z % 4 else \
                    b.set(s * (w + 1), 1, z, b.slab(st.floor, "top"))
            if z % 4 == 2:
                for x in range(-w + 1, w):
                    b.set(x, 1, z, b.slab(st.floor))
    for z, way in ((long, 1), (0, -1)):
        b.fill(0, 1, z, 0, 5, z, B.full(dark)), dragon(b, 0, 5, z, way) if way > 0 or b.size != "small" else None
    c, top = round(m), b.pick(10, 13, 16)
    b.fill(0, 1, c, 0, top, c, b.post())
    w = beam + 2
    for x in range(-w, w + 1):
        b.set(x, top - 1, c, b.post("x")) if x else None
        for y in range(4, top - 1):
            b.set(x, y, c + (2 if 4 < y < top - 3 and abs(x) < w else 1), (st.dye if x % 2 else "white") + "_wool")
        b.set(x, top - 1, c + 1, (st.dye if x % 2 else "white") + "_wool")
    b.set(0, top + 1, c, st.dye + "_banner[rotation=0]")
    b.chest(0, 1, 2, "south", "shipwreck_treasure"), b.barrel(0, 1, c - 2, "up", "shipwreck_supply")
    b.entry = None
