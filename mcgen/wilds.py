"""More pieces of land: running water, ravines, dunes, ice, odd rocks and trees."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .nature import _GREEN, boulder, level
from .parts import ground, plant, tree
from .shapes import blob, land, line, liquid, pool, rock, round_cells, sign, waves

_ROCKY = ("mountains", "savanna", "badlands", "taiga", "jungle", "forest", "plains", "snowy", "cherry", "lush_caves")
_WET = (("clay", 2), ("gravel", 2), ("sand", 1))


def crust(b: Build, x: int, y: int, z: int) -> None:
    """The top of the ground with soil below it."""
    b.set(x, y, z, b.style.ground)
    if y > 0:
        b.set(x, y - 1, z, b.style.under)


def grow(b: Build, tall: dict, share: float = .2) -> None:
    for (x, z), y in tall.items():
        if b.style.plants and b.chance(share) and b.get(x, y, z).name == b.style.ground and b.empty(x, y + 1, z):
            plant(b, x, y + 1, z, b.rng.choice(b.style.plants))


@kind("waterfall", _ROCKY + ("nether_wastes", "crimson_forest", "basalt"))
def waterfall(b: Build) -> None:
    """Water that comes down a rock in one, two or three steps."""
    st, wet, stone = b.style, liquid(b), rock(b)
    r, h, falls = b.pick(7, 10, 14), b.pick(6, 11, 17), b.pick(1, 2, 3)
    f = waves(b, 5)
    shelf = [round(h * (falls - i) / falls) for i in range(falls)] + [0]
    edge = [-r // 3 + round(i * r * .4) for i in range(falls)]                  # where each step ends in the south
    tall = {}

    def high(x, z):
        i = sum(z > e + round(1.6 * (f(x * 2, 9) - .5)) for e in edge)
        return shelf[i]
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .12 * (f(z, x) - .5)
            if far > .97:
                continue
            y = round(high(x, z) * min(1, (1 - far) * 2.6 + .25) + (1.7 * f(x, z) if high(x, z) and abs(x) > 2 else 0))
            tall[x, z] = y
            for i in range(0, y + 1):
                b.set(x, i, z, b.mix(stone))
            if y in (0, 1) or f(x + 7, z) > .45:
                crust(b, x, y, z)
    w = b.pick(1, 1, 2)
    top = shelf[0]
    for i, e in enumerate(edge):
        y, low = shelf[i], shelf[i + 1]
        for x in range(-w - 1, w + 2):     # the bed of the stream, walls beside it
            for z in range(e - b.pick(2, 3, 4) if i == 0 else edge[i - 1] + 1, e + 2):
                b.fill(x, 0, z, x, y - 1, z, b.mix(stone)), b.fill(x, y + 1, z, x, y + 5, z, "air")
                b.set(x, y, z, b.mix(stone) if abs(x) == w + 1 or z == (e - b.pick(2, 3, 4) if i == 0 else -99) else wet)
        for x in range(-w - 1, w + 2):     # and the fall itself
            b.fill(x, low + 1, e + 2, x, top + 2, e + 3, "air")
            if abs(x) <= w:
                for yy in range(low + 1, y + 1):
                    b.set(x, yy, e + 2, sign(wet, level=8) if yy < y else sign(wet, level=2 if wet == "lava" else 1))
            else:
                b.fill(x, 0, e + 2, x, low + 1, e + 2, b.mix(stone))
    cells = [(x, z) for x, z in round_cells(b.pick(2, 3, 4.4), .5, b, 0, edge[-1] + b.pick(4, 5, 7)) if z > edge[-1] + 1 and (x, z) in tall]
    for x, z in cells:
        b.fill(x, 1, z, x, h, z, "air")
    pool(b, cells + [(x, edge[-1] + 2) for x in range(-w, w + 1)], 0, wet, _WET if wet == "water" else rock(b))
    for x in range(-w, w + 1):
        for yy in range(1, shelf[-2] + 1):
            b.set(x, yy, edge[-1] + 2, sign(wet, level=8) if yy < shelf[-2] else sign(wet, level=1 if wet == "water" else 2))
    for (x, z), y in tall.items():
        tall[x, z] = level(b, x, z)
    grow(b, tall)
    spots = [p for p, y in tall.items() if abs(p[0]) > w + 2 and math.hypot(*p) < r - 2 and b.get(p[0], y, p[1]).name == st.ground]
    b.rng.shuffle(spots)
    for x, z in spots[:b.pick(1, 2, 4)]:
        if tall[x, z] < 22:
            b.set(x, tall[x, z] + 1, z, "air"), tree(b, x, z, tall[x, z] + 1, 5)
    for x, z in cells:
        if wet == "water" and b.chance(.1):
            b.set(x, 1, z, "lily_pad")


@kind("canyon", ("badlands", "desert", "savanna", "mountains", "plains", "forest", "jungle", "nether_wastes", "end"))
def canyon(b: Build) -> None:
    """A cleft with a stream at the bottom, and a rope bridge over it."""
    st, wet, stone = b.style, "air" if b.style.family == "end" else liquid(b), rock(b)
    n, r, h = b.pick(7, 11, 14), b.pick(6, 9, 13), b.pick(6, 9, 13)
    f, g, p = waves(b, 6), waves(b, 4), b.rng.uniform(0, 6.3)
    tall = {}
    for z in range(-n, n + 1):
        mid = round(math.sin(z / 5 + p) * b.pick(1, 1.8, 2.6))
        for x in range(-r, r + 1):
            if (abs(x) / r) ** 4 + (abs(z) / n) ** 4 > 1.02:
                continue
            off = abs(x - mid)
            gap = 1 + b.pick(.6, 1, 1.6) * g(x, z)
            y = 0 if off <= gap else min(h, round((off - gap) * 3.2 + 1.2 * f(x, z)))
            y = round(y * (1 - max(0, (abs(x) - r * .6) / r)))
            for i in range(-1, y + 1):
                b.set(x, i, z, stone[i // 2 % len(stone)][0] if len(stone) > 2 else b.mix(stone))
            tall[x, z] = y
            if off <= gap - .3 and wet != "air":
                b.set(x, 0, z, wet)
            elif y >= h - 2 or y == 0:
                b.set(x, y, z, st.ground)
    for (x, z), y in list(tall.items()):   # banks hold the stream
        if b.get(x, 0, z).name == wet:
            for dx, _, dz in B.SIDES.values():
                if (x + dx, z + dz) not in tall or b.empty(x + dx, 0, z + dz):
                    b.set(x + dx, 0, z + dz, b.mix(stone))
    grow(b, tall)
    ends = []
    for s in (-1, 1):
        x = 0
        while (x, 0) in tall and tall[x, 0] < h * .6 and abs(x) < r:
            x += s
        ends.append(x)
    y = min(tall.get((ends[0], 0), 0), tall.get((ends[1], 0), 0))
    if y > 2:
        for x in range(ends[0], ends[1] + 1):
            sag = 1 if ends[0] + 1 < x < ends[1] - 1 and ends[1] - ends[0] > 5 else 0
            for z in (-1, 0, 1):
                b.fill(x, y + 1, z, x, y + 3, z, "air")
                b.set(x, y - sag, z, b.slab(st.floor, "top")) if x not in ends else b.set(x, y, z, B.full(st.floor))
            for z in (-1, 1):
                b.set(x, y + 1 - sag, z, b.fence()) if x % 2 or x in ends else b.set(x, y + 1 - sag, z, b.fence())
                if sag and (x in (ends[0] + 2, ends[1] - 2)):
                    b.set(x, y + 1, z, b.fence())
        for x in ends:
            b.lamp(x, y + 2, -1)
    spots = [q for q, y in tall.items() if y >= h - 2 and abs(q[1]) > 3 and math.hypot(*q) < r]
    b.rng.shuffle(spots)
    for x, z in spots[:b.pick(1, 2, 3)]:
        b.set(x, tall[x, z] + 1, z, "air"), tree(b, x, z, tall[x, z] + 1, 5)


@kind("stream", _GREEN + ("snowy", "mushroom", "lush_caves", "nether_wastes", "crimson_forest", "warped_forest"))
def stream(b: Build) -> None:
    """A brook that winds among stones, with a plank or stepping stones across."""
    st, wet = b.style, liquid(b)
    n, r = b.pick(8, 11, 15), b.pick(5, 7, 10)
    ground(b, -r, -n, r, n, plants=.25)
    p, wide = b.rng.uniform(0, 6.3), b.pick(1.2, 1.7, 2.5)
    mid = lambda z: math.sin(z / b.pick(3.2, 4, 5) + p) * r * .42  # noqa: E731
    cells = [(x, z) for z in range(-n + 1, n) for x in range(-r + 1, r) if abs(x - mid(z)) <= wide and (x, 0, z) in b.cells]
    for x, z in cells:
        b.set(x, -2, z, st.under)
    pool(b, cells, 0, wet, _WET if wet == "water" else rock(b))
    if wide > 2:
        for x, z in cells:
            if abs(x - mid(z)) < 1:
                b.set(x, -1, z, wet), b.set(x, -2, z, b.mix(_WET) if wet == "water" else B.full(st.base))
    way = b.rng.choice(("plank", "stones", "arch"))
    z = b.rng.randint(-2, 2)
    m = round(mid(z))
    k = math.ceil(wide) + 2
    if way == "arch":
        for x in range(m - k, m + k + 1):
            y = 1 if abs(x - m) >= k - 1 else 2
            for zz in (z, z + 1):
                b.set(x, y, zz, b.stair(st.base, "east" if x < m else "west") if abs(x - m) in (k, k - 2) and y == (1 if abs(x - m) == k else 2) and abs(x - m) != k - 1
                      else B.full(st.base) if y == 1 else b.slab(st.base) if y == 2 and abs(x - m) < k - 2 else B.full(st.base))
            b.set(x, 1, z, B.full(st.base)) if abs(x - m) == k - 2 else None
            b.set(x, 1, z + 1, B.full(st.base)) if abs(x - m) == k - 2 else None
    elif way == "plank":
        for x in range(m - k, m + k + 1):
            b.set(x, 1, z, b.slab(st.floor)), b.set(x, 1, z + 1, b.slab(st.floor))
    else:
        for x in range(m - k, m + k + 1, 2):
            b.set(x, 0, z, B.full(st.base)), b.set(x, 1, z, b.slab(st.base))
    for x, zz in cells:
        if wet == "water" and abs(zz - z) > 2:
            if b.chance(.08):
                b.set(x, 1, zz, "lily_pad")
            elif b.chance(.06):
                b.set(x, 0, zz, b.mix(rock(b))), b.set(x, 1, zz, "moss_carpet") if not st.cold else None
    banks = [(x, zz) for x in range(-r + 2, r - 1) for zz in range(-n + 2, n - 1) if abs(abs(x - mid(zz)) - wide - 3) < 1 and abs(zz - z) > 3 and (x, 0, zz) in b.cells]
    b.rng.shuffle(banks)
    for i, (x, zz) in enumerate(banks[:b.pick(3, 5, 9)]):
        if i % 2:
            boulder(b, x, 0, zz, b.rng.uniform(.8, 1.4))
        elif b.empty(x, 1, zz) or b.get(x, 1, zz).name in B.PLANTS:
            b.set(x, 1, zz, "air"), tree(b, x, zz, 1, b.rng.randint(4, 6))


@kind("island", ("ocean", "beach"), "surface")
def island(b: Build) -> None:
    """A small island: with palms, rocky with a ruin, or one shaped like a ring."""
    r, what = b.pick(7, 10, 14), b.rng.choice(("palms", "rocky", "atoll", "castaway"))
    f = waves(b, 6)
    cold = b.style.key == "frozen_ocean"
    sand, tall = "gravel" if cold else "sand", {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .22 * (f(x, z) - .5)
            if far > 1:
                continue
            up = b.pick(2, 3, 4) * max(0, 1 - far) * 1.5 * (.6 + .8 * f(z, x))
            if what == "atoll":
                up = 2.2 * (1 - abs(far - .68) / .26) if abs(far - .68) < .26 and not (z > 0 and abs(x) < 2) else -2
            y = round(up)
            depth = round(3 + b.pick(1, 3, 4) * (1 - far) ** .5) if what != "atoll" else 4
            for i in range(-depth, y + 1):
                green = i == y and y > 1 and not cold and far < .62
                b.set(x, i, z, "grass_block" if green else b.mix(rock(b)) if i < y - 2 or what == "rocky" and f(x * 2, z * 2) > .6 else sand if i > -depth else "stone")
            if y >= 0:
                tall[x, z] = y
    if what == "atoll":                    # what is under water is left to the sea
        for p in [p for p, s in b.cells.items() if p[1] <= 0 and (p[0], p[2]) not in tall]:
            if p[1] > -2:
                b.drop(*p)
    dry = [p for p, y in tall.items() if y >= 1 and math.hypot(*p) < r * .8]
    b.rng.shuffle(dry)
    taken: list = []
    for x, z in dry:
        if len(taken) < {"rocky": 1, "castaway": 2}.get(what, b.pick(2, 4, 7)) and all(math.hypot(x - a, z - c) > 4 for a, c in taken) and not cold:
            taken.append((x, z)), tree(b, x, z, tall[x, z] + 1, b.rng.randint(5, 8))
    if what == "rocky":
        for x, z in dry[:b.pick(2, 4, 7)]:
            boulder(b, x, tall[x, z], z, b.rng.uniform(1.2, b.pick(1.8, 2.6, 3.4)))
        x, z = dry[-1]
        y = level(b, x, z)
        b.fill(x - 1, y + 1, z - 1, x + 1, y + 1, z + 1, "air"), b.set(x, y + 1, z, "campfire[lit=true]" if not cold else "lantern")
    elif what == "castaway" and dry:       # somebody lived here
        x, z = max(dry, key=lambda p: tall[p])
        y = tall[x, z]
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                b.fill(x + dx, y + 1, z + dz, x + dx, y + 5, z + dz, "air"), b.set(x + dx, y, z + dz, sand if not cold else "stone"), b.fill(x + dx, -1, z + dz, x + dx, y - 1, z + dz, "sandstone")
        for dx in (-2, 2):
            b.fill(x + dx, y + 1, z - 1, x + dx, y + 2, z - 1, "oak_fence")
            b.fill(x + dx, y + 1, z + 1, x + dx, y + 1, z + 1, "oak_fence")
        for dx in range(-2, 3):
            b.set(x + dx, y + 3, z - 1, "bamboo_slab"), b.set(x + dx, y + 2, z, "bamboo_slab[type=top]"), b.set(x + dx, y + 2, z + 1, "bamboo_slab")
        b.bed(x - 1, y + 1, z, "north", "white"), b.chest(x + 1, y + 1, z - 1, "south", "buried_treasure")
        b.set(x, y + 1, z + 2, "campfire[lit=true]")
    else:
        for x, z in dry[:4]:
            if b.empty(x, tall[x, z] + 1, z) and not cold:
                b.set(x, tall[x, z] + 1, z, "short_grass") if b.get(x, tall[x, z], z).name == "grass_block" else None
    for (x, y, z), s in list(b.cells.items()):             # no sand hangs over the water
        if s.name in B.FALLING and b.get(x, y - 1, z).name in ("air", "water"):
            b.set(x, y, z, "stone")


@kind("hot_springs", ("mountains", "snowy", "taiga", "badlands", "savanna", "cherry", "plains", "dripstone"))
def hot_springs(b: Build) -> None:
    """Terraces of warm water that run over into one another."""
    r, steps = b.pick(7, 10, 14), b.pick(2, 3, 5)
    stuff = b.rng.choice(([("calcite", 3), ("white_terracotta", 1)], [("smooth_quartz", 2), ("calcite", 2)], [("yellow_terracotta", 1), ("orange_terracotta", 2), ("calcite", 3)]))
    f = waves(b, 5)
    tall = land(b, r, lambda x, z, far: min(steps, (steps + 1) * max(0, 1 - far * 1.12) * (.75 + .5 * f(x, z))) if z < r else 0, plants=.05)
    for (x, z), y in tall.items():
        if y > 0:
            for i in range(0, y + 1):
                b.set(x, i, z, b.mix(stuff))
            b.set(x, y + 1, z, "air")
    for (x, z), y in list(tall.items()):   # inside every terrace is water, its edge stays
        around = [tall.get((x + dx, z + dz), -1) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        if y > 0 and min(around) >= y:
            b.set(x, y, z, "water"), b.set(x, y - 1, z, "magma_block" if b.chance(.1) else b.mix(stuff))
    for (x, z), y in tall.items():
        if y > 0 and b.get(x, y, z).name != "water" and b.empty(x, y + 1, z):
            if b.chance(.06):
                b.set(x, y + 1, z, "quartz_slab[type=bottom]")
    x, z = 0, 0
    y = tall[0, 0]
    b.set(0, y, 0, "campfire[lit=true,signal_fire=true]"), b.set(0, y - 1, 0, "hay_block[axis=y]")          # steam rises
    for dx, _, dz in B.SIDES.values():
        b.set(dx, y, dz, b.mix(stuff))
    spots = [p for p, y in tall.items() if y == 0 and math.hypot(*p) < r - 1]
    b.rng.shuffle(spots)
    for x, z in spots[:b.pick(2, 3, 5)]:
        boulder(b, x, 0, z, b.rng.uniform(.8, 1.5))


@kind("sinkhole", ("jungle", "savanna", "plains", "forest", "desert", "badlands", "mangrove", "swamp", "end"))
def sinkhole(b: Build) -> None:
    """A round shaft in the ground with water far below, vines and a way down."""
    st, stone = b.style, rock(b)
    r, deep = b.pick(5, 8, 11), b.pick(6, 10, 15)
    ground(b, -r - 3, -r - 3, r + 3, r + 3)
    f = waves(b, 4)
    for x in range(-r - 2, r + 3):
        for z in range(-r - 2, r + 3):
            far = math.hypot(x, z)
            for y in range(-deep - 1, 1):
                q = r - 1.6 + 1.3 * f(x + y * 2, z - y) + (.8 if y < -deep * .5 else 0)
                if far <= q and y > -deep:
                    b.set(x, y, z, "air" if y > -deep + 2 or st.family == "end" else "water")
                    b.set(x, 1, z, "air") if y == 0 else None
                elif far <= q + 2.2 and (y < 0 or far <= q + 1):
                    b.set(x, y, z, b.mix(stone) if y < -1 or st.ground in B.FALLING else st.under if y == -1 else st.ground)
    turn = b.rng.uniform(0, 6.3)           # a path along the wall
    for i in range(deep * 4):
        a, y = turn + i * .16, -i // 4
        if y <= -deep + 2:
            break
        for q in (r - 1.4, r - 2.3):
            x, z = round(math.cos(a) * q), round(math.sin(a) * q)
            if b.empty(x, y, z):
                b.set(x, y, z, b.slab(st.base, "bottom" if i % 4 > 1 else "top"))
            for k in (1, 2):
                if (x, y + k, z) in b.cells and y + k <= 0:
                    b.set(x, y + k, z, "air")
    for (x, y, z), s in list(b.cells.items()):
        if s.name == "air" and -deep + 3 < y < 0 and b.chance(.12) and st.family not in ("desert", "badlands", "end"):
            for way, (dx, _, dz) in B.SIDES.items():
                if B.is_full(b.get(x + dx, y, z + dz).name):
                    b.set(x, y, z, sign("vine", **{way: True}))
                    break
        elif s.name == "water" and b.empty(x, y + 1, z) and b.chance(.12):
            b.set(x, y + 1, z, "lily_pad")
    b.fill(-1, -deep, -1, 1, -deep, 1, b.mix(stone))
    b.chest(0, -deep + 1 if st.family == "end" else -deep, 0, "south", "simple_dungeon") if st.family == "end" else None


@kind("balanced_rock", ("badlands", "desert", "savanna", "mountains", "plains", "snowy", "end", "basalt", "nether_wastes", "beach"))
def balanced_rock(b: Build) -> None:
    """Boulders that stand on one another and somehow do not fall."""
    r, n = b.pick(5, 7, 10), b.rng.randint(2, 4)
    ground(b, -r, -r, r, r)
    stuff, y = rock(b), 0
    q = b.pick(1.6, 2.4, 3.3)
    for i in range(n):
        size = q * (b.rng.uniform(.75, 1.25) + (.5 if i == n - 1 else 0))
        flat = b.rng.uniform(.55, .85)
        x, z = (b.rng.uniform(-1, 1) * q * .3 for _ in range(2))
        blob(b, x, y + size * flat - .4, z, size, size * flat, size * b.rng.uniform(.85, 1.15), stuff, keep=True)
        y += size * flat * 2 - 1.1
        if y > 22:
            break
    for _ in range(b.pick(3, 5, 8)):
        a, far = b.rng.uniform(0, 6.3), b.rng.uniform(.55, .8) * r
        boulder(b, round(math.cos(a) * far), 0, round(math.sin(a) * far), b.rng.uniform(.7, b.pick(1, 1.4, 2)))


@kind("mesa", ("badlands", "desert", "savanna", "end", "basalt", "mountains"))
def mesa(b: Build) -> None:
    """A mountain with a flat top and coloured layers."""
    st = b.style
    r, h = b.pick(7, 10, 15), b.pick(7, 12, 18)
    bands = {"badlands": ["terracotta", "orange_terracotta", "terracotta", "yellow_terracotta", "brown_terracotta", "terracotta", "red_terracotta", "white_terracotta", "light_gray_terracotta"],
             "desert": ["sandstone", "smooth_sandstone", "sandstone", "cut_sandstone", "sandstone"], "savanna": ["granite", "terracotta", "granite", "orange_terracotta", "stone"],
             "end": ["end_stone", "end_stone", "end_stone_bricks"], "basalt": ["blackstone", "smooth_basalt", "blackstone", "tuff"]}.get(st.family, ["stone", "andesite", "stone", "tuff", "granite"])
    turn = b.rng.randrange(len(bands))
    f = waves(b, 5)
    steps = [(.62, h), (.76, round(h * .55)), (.88, round(h * .2))]
    tall = {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .24 * (f(x, z) - .5)
            if far > 1.02:
                continue
            y = next((top for edge, top in steps if far <= edge), 0)
            tall[x, z] = y
            for i in range(0, y + 1):
                b.set(x, i, z, bands[(i + turn) % len(bands)])
            if y == 0 or y == h and b.chance(.7):
                b.set(x, y, z, st.ground if st.ground not in B.FALLING or y == 0 else bands[0])
    if b.size != "small":                  # an arch through it
        w = b.pick(1, 1, 2)
        for z in range(-r, r + 1):
            for x in range(-w - 1, w + 2):
                for y in range(1, 4 + w):
                    if (x, 0, z) in b.cells and math.hypot(x, max(0, y - 2)) <= w + 1.2:
                        b.set(x, y, z, "air")
    for (x, z), y in tall.items():
        if y in (0, h) and st.plants and b.chance(.1) and b.get(x, y, z).name in {st.ground, *B.SOIL, *B.SAND}:
            plant(b, x, y + 1, z, b.rng.choice(st.plants))


@kind("dunes", ("desert", "beach", "badlands", "soul_valley"))
def dunes(b: Build) -> None:
    """Waves of sand; now and then something sticks out of them."""
    st = b.style
    r, h = b.pick(8, 11, 15), b.pick(3, 5, 8)
    a, f = b.rng.uniform(-.5, .5), waves(b, 7)
    tall = {}
    solid = {"sand": "sandstone", "red_sand": "red_sandstone"}.get(st.ground, st.ground)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r
            if far > 1.02:
                continue
            t = ((x * math.cos(a) + z * math.sin(a)) / b.pick(6, 8, 10) + .8 * f(x, z)) % 1
            y = round(h * (t / .72 if t < .72 else (1 - t) / .28) * (1 - far ** 2.5) * (.5 + .7 * f(z, x)))
            tall[x, z] = y
            b.fill(x, 0, z, x, y, z, solid), b.set(x, y, z, st.ground)
    what = b.rng.choice(("bones", "ruin", "cactus", "bones", "pot"))
    x, z = max(tall, key=lambda p: tall[p] - math.hypot(*p) * .1)
    y = tall[x, z]
    if what == "bones":
        for i in range(-2, 3):
            line(b, (x + i * 2, y - 1, z - 2), (x + i * 2, y + 3 - abs(i), z - 2 - (abs(i) < 2)), "bone_block[axis=y]"), line(b, (x + i * 2, y - 1, z + 2), (x + i * 2, y + 3 - abs(i), z + 2 + (abs(i) < 2)), "bone_block[axis=y]")
        line(b, (x - 5, y, z), (x + 5, y, z), "bone_block[axis=x]")
    elif what == "ruin":
        for dx, dz in ((-3, -2), (3, -2), (-3, 2), (3, 2), (0, -2)):
            b.fill(x + dx, 0, z + dz, x + dx, y + b.rng.randint(1, 5), z + dz, b.aged(st.stone))
        b.chest(x, y + 1, z, "south", "desert_pyramid")
    elif what == "pot":
        b.set(x, y + 1, z, "decorated_pot"), b.set(x + 1, y, z, solid)
    for (x, z), y in tall.items():
        if st.plants and b.chance(.05) and b.get(x, y, z).name == st.ground and b.empty(x, y + 1, z):
            plant(b, x, y + 1, z, b.rng.choice(st.plants))


@kind("baobab", ("savanna", "badlands", "desert", "plains", "jungle"))
def baobab(b: Build) -> None:
    """A trunk as thick as a house with a small crown; the biggest is hollow."""
    st = b.style
    r, h = b.pick(1.8, 2.8, 4), b.pick(8, 13, 19)
    wood = st.tree[0] if st.tree[0] in B.WOODS else "acacia"
    leaf = B.leaves("acacia" if wood == "oak" else wood)
    ground(b, -b.pick(6, 8, 11), -b.pick(6, 8, 11), b.pick(6, 8, 11), b.pick(6, 8, 11))
    for y in range(0, h + 1):
        q = r * (1.12 - .1 * math.sin(y / h * math.pi) - .35 * (y / h) ** 3) + (.7 if y == 0 else 0)
        b.disc(0, 0, q, y, y, b.post(wood=wood) if y else st.under)
    for i in range(7):                     # roots
        a = i * 6.283 / 7 + b.rng.uniform(-.2, .2)
        line(b, (math.cos(a) * r, 1, math.sin(a) * r), (math.cos(a) * (r + b.pick(1, 2, 3)), 0, math.sin(a) * (r + b.pick(1, 2, 3))), b.post(wood=wood))
    many = b.pick(5, 7, 10)
    for i in range(many):
        a, far = i * 6.283 / many + b.rng.uniform(-.25, .25), b.pick(3, 5, 8) * b.rng.uniform(.7, 1.1)
        end = (math.cos(a) * far, h + b.rng.randint(1, b.pick(2, 3, 5)), math.sin(a) * far)
        line(b, (0, h - 1, 0), end, b.post(wood=wood))
        blob(b, *end, b.pick(1.6, 2, 2.6), 1.1, b.pick(1.6, 2, 2.6), leaf, keep=True)
    blob(b, 0, h + 1.5, 0, r + .6, 1.4, r + .6, leaf, keep=True)
    if b.size != "small":
        q = r - 1.3
        b.disc(0, 0, q, 1, b.pick(3, 4, 6), "air"), b.fill(0, 1, 0, 0, 2, math.ceil(r) + 1, "air")
        b.set(0, b.pick(3, 4, 6), 0, "lantern[hanging=true]"), b.barrel(round(-q), 1, 0, "up", "village/village_savanna_house")
        if b.size == "large":
            b.set(1, 1, -2, "crafting_table"), b.bed(-1, 1, -1, "north", st.dye)


@kind("dead_grove", ("dark_forest", "pale_garden", "swamp", "badlands", "soul_valley", "snowy", "savanna", "plains", "deep_dark"))
def dead_grove(b: Build) -> None:
    """Bare trees, stumps and ravens' perches."""
    st = b.style
    r = b.pick(6, 9, 13)
    f = waves(b, 7)
    tall = land(b, r, lambda x, z, far: 1.6 * f(x, z) * (1 - far), plants=.05)
    wood = {"pale_garden": "pale_oak", "soul_valley": "warped", "badlands": "dark_oak", "savanna": "acacia"}.get(st.family, b.rng.choice(("dark_oak", "spruce")))
    trunk = b.rng.choice((B.stripped, B.log))(wood)
    spots = [p for p in tall if math.hypot(*p) < r - 2]
    b.rng.shuffle(spots)
    stand: list = []
    for x, z in spots:
        if len(stand) >= b.pick(4, 7, 13) or any(math.hypot(x - a, z - c) < 4 for a, c in stand):
            continue
        stand.append((x, z))
        y, high = tall[x, z] + 1, b.rng.randint(4, b.pick(6, 9, 12))
        lean = (b.rng.uniform(-1.5, 1.5), b.rng.uniform(-1.5, 1.5))
        if b.chance(.2):
            b.fill(x, y, z, x, y + 1, z, f"{trunk}[axis=y]")
            continue
        top = (x + lean[0], y + high, z + lean[1])
        line(b, (x, y - 1, z), top, f"{trunk}[axis=y]")
        for _ in range(b.rng.randint(2, 4)):
            t, a = b.rng.uniform(.5, .95), b.rng.uniform(0, 6.3)
            s = (x + lean[0] * t, y + high * t, z + lean[1] * t)
            line(b, s, (s[0] + math.cos(a) * 2.4, s[1] + b.rng.randint(1, 2), s[2] + math.sin(a) * 2.4), f"{trunk}[axis={'x' if abs(math.cos(a)) > .7 else 'z'}]")
    for (x, z), y in tall.items():
        if b.empty(x, y + 1, z) and b.chance(.07) and b.get(x, y, z).name in B.SOIL:
            b.set(x, y, z, "coarse_dirt"), b.set(x, y + 1, z, b.rng.choice(("dead_bush", "brown_mushroom", "dead_bush")))


@kind("bog", ("swamp", "mangrove", "taiga", "dark_forest", "pale_garden", "jungle"))
def bog(b: Build) -> None:
    """Pools among mud and moss, and planks to cross them."""
    st = b.style
    r = b.pick(7, 10, 14)
    ground(b, -r, -r, r, r, plants=.3)
    f = waves(b, 4)
    inside = {(x, z) for x in range(-r + 2, r - 1) for z in range(-r + 2, r - 1) if math.hypot(x, z) < r - 2 and (x, 0, z) in b.cells}
    wet = {p for p in inside if f(*p) > .52}
    for x, z in inside:
        if (x, z) not in wet and b.chance(.5):
            b.set(x, 0, z, b.rng.choice(("mud", "moss_block", "mud", "podzol")))
    pool(b, wet, 0, "water", (("mud", 3), ("clay", 1)))
    for x, z in wet:
        if b.chance(.18):
            b.set(x, 1, z, "lily_pad")
        elif b.chance(.1):
            b.set(x, 0, z, "seagrass")
    p, along = b.rng.uniform(0, 6.3), b.chance(.5)
    for t in range(-r + 1, r):             # the way of planks
        s = round(math.sin(t / 4 + p) * r * .3)
        for k in (0, 1):
            x, z = (t, s + k) if along else (s + k, t)
            if (x, 0, z) in b.cells:
                b.set(x, 1, z, b.slab(st.floor)), b.fill(x, 2, z, x, 3, z, "air")
        if t % 6 == 0:
            x, z = (t, s + 2) if along else (s + 2, t)
            if (x, 0, z) in b.cells and b.get(x, 0, z).name != "water":
                b.set(x, 1, z, b.fence()), b.lamp(x, 2, z)
    dry = [q for q in inside - wet if b.empty(q[0], 1, q[1]) or b.get(q[0], 1, q[1]).name in B.PLANTS]
    b.rng.shuffle(dry)
    done: list = []
    for x, z in dry:
        if len(done) < b.pick(2, 4, 7) and all(math.hypot(x - a, z - c) > 5 for a, c in done) and all(b.get(x + dx, 1, z + dz).name == "air" or b.get(x + dx, 1, z + dz).name in B.PLANTS for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
            done.append((x, z)), b.set(x, 1, z, "air"), tree(b, x, z, 1, b.rng.randint(4, 6))


@kind("glacier", ("snowy", "mountains", "ocean"))
def glacier(b: Build) -> None:
    """A tongue of ice with blue clefts, and a cave under it."""
    st = b.style
    r, n, h = b.pick(6, 8, 11), b.pick(8, 12, 15), b.pick(6, 10, 15)
    f, g = waves(b, 5), waves(b, 3)
    for x in range(-r, r + 1):
        for z in range(-n, n + 1):
            far = math.hypot(x / r, z / n)
            if far > 1.03:
                continue
            y = round(h * (.95 - .55 * (z + n) / (2 * n)) * max(0, 1 - (abs(x) / r) ** 3) * (.75 + .4 * f(x, z)) * min(1, (1.05 - far) * 4))
            cleft = y > 2 and abs((z + 1.6 * math.sin(x / 2.5)) % 6 - 3) < .55 and b.size != "small"
            for i in range(0, y + 1):
                b.set(x, i, z, st.ground if i == 0 and y < 1 else "blue_ice" if g(x + i, z - i) > .62 or cleft and i > y - 4 else "packed_ice" if i < y else "snow_block")
            if cleft:
                b.fill(x, max(1, y - 2), z, x, y, z, "air")
            elif y > 0 and b.chance(.4):
                b.set(x, y + 1, z, sign("snow", layers=b.rng.randint(1, 3)))
            if y < 1:
                b.set(x, 0, z, st.ground)
    if b.size != "small":
        w = b.pick(1, 2, 2.8)
        for t in range(-n // 2, n + 1):    # the cave its water comes from
            for x in range(-5, 6):
                for y in range(1, 6):
                    if math.hypot(x - 1.2 * math.sin(t / 3), y - 1) <= w and (x, 0, t) in b.cells:
                        b.set(x, y, t, "air")
            x = round(1.2 * math.sin(t / 3))
            if (x, 0, t) in b.cells and (x, 0, t + 1) in b.cells and (x + 1, 0, t) in b.cells and (x - 1, 0, t) in b.cells and abs(x) < r - 1:
                b.set(x, 0, t, "ice")
    b.settle()


@kind("crystal_field", ("mountains", "snowy", "dripstone", "lush_caves", "deep_dark", "end", "cherry", "mushroom", "badlands"))
def crystal_field(b: Build) -> None:
    """Great crystals that lean out of the ground."""
    r = b.pick(6, 9, 13)
    ground(b, -r, -r, r, r, plants=.08)
    kinds = [("amethyst_block", "purple_stained_glass", "amethyst_cluster"), ("light_blue_stained_glass", "diamond_block", ""), ("lime_stained_glass", "emerald_block", ""),
             ("packed_ice", "blue_ice", ""), ("quartz_block", "white_stained_glass", ""), ("magenta_stained_glass", "amethyst_block", "amethyst_cluster")]
    mine = b.rng.sample(kinds, 1 if b.chance(.6) else 2)
    spots = [(0, 0, b.pick(6, 11, 17), b.pick(1, 1.6, 2.3))]
    for i in range(b.pick(4, 7, 11)):
        a, far = i * 2.4, b.rng.uniform(.35, .75) * r
        spots.append((math.cos(a) * far, math.sin(a) * far, b.rng.uniform(.25, .6) * spots[0][2], b.pick(.5, .8, 1.2)))
    for i, (x, z, high, q) in enumerate(spots):
        skin, core, bud = mine[i % len(mine)]
        lean = (x * .45 + b.rng.uniform(-1, 1), z * .45 + b.rng.uniform(-1, 1))
        for y in range(0, round(high) + 1):
            t = y / high
            w = q * (1.15 - t if t > .7 else 1) * (1 if t < .7 else (1 - t) / .3 + .15)
            cx, cz = x + lean[0] * t, z + lean[1] * t
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    d = abs(dx + round(cx) - cx) + abs(dz + round(cz) - cz)
                    if d <= w + .3:
                        b.set(round(cx) + dx, y, round(cz) + dz, core if d < w * .4 and y < high * .6 or b.chance(.08) else skin)
        if bud:
            for way, (dx, _, dz) in B.SIDES.items():
                p = (round(x) + dx * (round(q) + 1), 1, round(z) + dz * (round(q) + 1))
                if b.empty(*p) and B.is_full(b.get(p[0], 0, p[2]).name):
                    b.set(*p, bud + "[facing=up]")


@kind("basalt_columns", ("basalt", "beach", "mountains", "soul_valley", "nether_wastes", "ocean", "badlands"))
def basalt_columns(b: Build) -> None:
    """Six-sided pillars side by side, like the pipes of an organ."""
    st = b.style
    r, h = b.pick(6, 9, 13), b.pick(6, 11, 17)
    ground(b, -r, -r, r, r, plants=.05)
    f, tall = waves(b, 6), {}
    way = b.rng.choice(("wall", "stairs", "ring"))
    for x in range(-r + 1, r):
        for z in range(-r + 1, r):
            row = z // 2
            cx = (x + (row % 2)) // 2 * 2
            far = math.hypot(cx, row * 2) / r
            if far > .85:
                continue
            up = {"wall": max(0, 1 - ((row * 2 + r * .3) / (r * .9)) ** 2) if row * 2 < r * .5 else 0, "stairs": max(0, .9 - (row * 2 + r) / (1.7 * r)),
                  "ring": max(0, 1 - abs(far - .6) / .28) * (0 if z > 0 and abs(x) < 3 else 1)}[way]
            key = (cx, row)
            if key not in tall:
                tall[key] = round(h * up * (.7 + .5 * f(cx * 2, row * 3))) + (b.rng.randint(0, 2) if up else 0)
            for y in range(0, tall[key] + 1):
                b.set(x, y, z, "polished_basalt[axis=y]" if (cx // 2 + row) % 3 == 0 else "basalt[axis=y]") if tall[key] else None
            if tall[key]:
                b.set(x, tall[key], z, "smooth_basalt" if (cx // 2 + row) % 2 else "polished_basalt[axis=y]")
    if way == "ring":
        pool(b, round_cells(r * .25), 0, liquid(b), (("magma_block", 1), ("smooth_basalt", 3)))
    if not st.hot:
        for (x, y, z), s in list(b.cells.items()):
            if "basalt" in s.name and y > 0 and b.empty(x, y + 1, z) and b.chance(.1):
                b.set(x, y + 1, z, "moss_carpet")


@kind("termite_mounds", ("savanna", "badlands", "desert", "jungle", "plains"))
def termite_mounds(b: Build) -> None:
    """Tall nests of clay with holes, and tunnels under the greatest."""
    r = b.pick(6, 9, 13)
    ground(b, -r, -r, r, r, plants=.25)
    clay = b.rng.choice(([("packed_mud", 3), ("terracotta", 1)], [("mud_bricks", 1), ("packed_mud", 2), ("brown_terracotta", 1)], [("orange_terracotta", 2), ("terracotta", 2)]))
    spots = [(0, 0, b.pick(7, 12, 18), b.pick(2, 3, 4))]
    for i in range(b.pick(3, 5, 9)):
        a = i * 2.4 + b.rng.uniform(-.3, .3)
        far = r * b.rng.uniform(.55, .8)
        spots.append((round(math.cos(a) * far), round(math.sin(a) * far), b.rng.randint(2, b.pick(4, 6, 8)), b.rng.uniform(.8, 1.6)))
    for x, z, high, q in spots:
        for k in range(1 if q < 2 else 4):
            dx, dz = (0, 0) if k == 0 else (round(math.cos(k * 2.1) * q * .7), round(math.sin(k * 2.1) * q * .7))
            top = high if k == 0 else round(high * b.rng.uniform(.45, .8))
            for y in range(0, top + 1):
                b.disc(x + dx, z + dz, max(.2, q * (1 - y / (top + 1)) ** .7 * (1 if k == 0 else .6)), y, y, clay)
    q = spots[0][3]
    for y in (1, 2):                       # a way in for the curious
        b.fill(0, y, 0, 0, y, math.ceil(q) + 1, "air")
    if b.size != "small":
        b.disc(0, 0, q - 1.6, 1, 3, "air"), b.chest(0, 1, -1, "south", "village/village_savanna_house"), b.set(0, 1, 0, "air")
    for (x, y, z), s in list(b.cells.items()):
        if y > 1 and s.name != "air" and b.chance(.05) and s.name in ("packed_mud", "terracotta", "mud_bricks", "orange_terracotta"):
            b.set(x, y, z, "brown_terracotta")
