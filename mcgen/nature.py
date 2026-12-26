"""Pieces of land: hills, rocks, water, fire and old trees."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import ground, plant, surroundings, tree
from .shapes import blob, dress, land, line, liquid, pool, rock, round_cells, sign, waves

_GREEN = ("plains", "forest", "birch_forest", "dark_forest", "cherry", "taiga", "savanna", "jungle", "swamp", "pale_garden")
_FIRE = ("nether_wastes", "basalt", "crimson_forest", "soul_valley")
_STONY = ("mountains", "badlands", "desert", "savanna", "snowy", "taiga", "dripstone", "end", "nether_wastes")


def boulder(b: Build, x, y, z, r: float, stuff=None) -> None:
    stuff = stuff or rock(b)
    blob(b, x, y, z, r, r * b.rng.uniform(.7, 1), r * b.rng.uniform(.8, 1.1), stuff, keep=True)
    a = b.rng.uniform(0, 6.3)
    blob(b, x + math.cos(a) * r * .8, y - r * .3, z + math.sin(a) * r * .8, r * .6, r * .5, r * .6, stuff, keep=True)


def level(b: Build, x, z) -> int:
    """The highest block at a place."""
    return max((y for y in range(-6, 32) if not b.empty(x, y, z) and B.is_full(b.get(x, y, z).name)), default=0)


@kind("grove")
def grove(b: Build) -> None:
    r = b.pick(6, 9, 13)
    f = waves(b, 8)
    tall = land(b, r, lambda x, z, far: 1.8 * f(x, z) * (1 - far))
    spots = [p for p in tall if math.hypot(*p) < r - 2.5]
    b.rng.shuffle(spots)
    stand: list = []
    for x, z in spots:
        if len(stand) < b.pick(4, 9, 18) and all(math.hypot(x - a, z - c) > 3.2 for a, c in stand):
            stand.append((x, z))
            y = tall[x, z]
            b.set(x, y + 1, z, "air")
            tree(b, x, z, y + 1, b.rng.randint(4, 7))
    for x, z in spots[:b.pick(1, 2, 4)]:
        if all(math.hypot(x - a, z - c) > 1.8 for a, c in stand):
            boulder(b, x, tall[x, z], z, 1.1)


@kind("fallen_tree", _GREEN + ("mangrove", "mushroom", "lush_caves"))
def fallen_tree(b: Build) -> None:
    """A hollow trunk that one can walk through."""
    st = b.style
    half, r = b.pick(6, 9, 13), b.pick(1.5, 2.2, 3)
    ground(b, -half - 2, -b.pick(4, 6, 8), half + 2, b.pick(4, 6, 8))
    wood = st.tree[0] if st.tree[0] in B.WOODS else st.post
    cy = r + .5
    for x in range(-half, half + 1):
        q = r * (1.08 - .18 * (x + half) / (2 * half))
        for y in range(0, 9):
            for z in range(-5, 6):
                d = math.hypot(y - cy, z)
                if d <= q + .35:
                    whole = d > q - .8 and not (abs(x - 2) < 2 and y > cy + q * .5)
                    if whole and not (abs(x) == half and b.chance(.35)):
                        b.set(x, y, z, b.post("x", wood))
                    elif y > 0:
                        b.set(x, y, z, "air")
        if b.chance(.6):                   # moss and mushrooms on top
            top = level(b, x, 0)
            if top > 1:
                b.set(x, top + 1, 0, "moss_carpet")
                if b.chance(.35) and b.get(x, top + 1, 0).name == "moss_carpet":
                    b.set(x, top, 0, "moss_block"), b.set(x, top + 1, 0, b.rng.choice(("fern", "short_grass", "azalea")))
    for i in range(9):                     # the roots it was torn out with
        a = i * 2 * math.pi / 9
        line(b, (-half, cy, 0), (-half - b.rng.randint(1, 2), max(0, cy + math.sin(a) * (r + 2)), math.cos(a) * (r + 2)), b.post("x", wood))
    b.disc(-half - 1, 0, 1.4, 0, 0, st.under)
    for s in (-1, 1):                      # and broken branches
        line(b, (half - 3, cy, s * r), (half - 1, cy + 2, s * (r + 2)), b.post("z", wood))
        leaf = B.leaves(st.tree[1]) if st.tree[1] in B.WOODS else "azalea_leaves"
        blob(b, half - 1, cy + 2, s * (r + 2), 1.4, 1, 1.4, leaf, keep=True)
    for _ in range(b.pick(4, 7, 12)):
        x, z = b.rng.randint(-half, half), b.rng.choice((-1, 1)) * (round(r) + 1)
        if b.empty(x, 1, z) and (x, 0, z) in b.cells:
            b.set(x, 0, z, "podzol"), b.set(x, 1, z, b.rng.choice(("red_mushroom", "brown_mushroom")))


@kind("big_mushrooms", ("mushroom", "dark_forest", "swamp", "lush_caves", "crimson_forest", "warped_forest"))
def big_mushrooms(b: Build) -> None:
    st = b.style
    r = b.pick(6, 9, 13)
    f = waves(b, 7)
    tall = land(b, r, lambda x, z, far: 2 * f(x, z) * (1 - far))
    nether = st.family in ("crimson_forest", "warped_forest")
    spots = [(0, 0, b.pick(8, 13, 19), b.pick(3, 5, 7))]
    for i in range(b.pick(2, 4, 6)):
        a = i * 2 * math.pi / b.pick(2, 4, 6) + b.rng.uniform(-.3, .3)
        spots.append((round(math.cos(a) * (r - 3)), round(math.sin(a) * (r - 3)), b.rng.randint(3, b.pick(5, 7, 10)), b.rng.randint(1, 2) + (b.size == "large")))
    for i, (x, z, high, q) in enumerate(spots):
        y0 = tall.get((x, z), 0)
        red = b.chance(.6) if i else True
        cap = ("nether_wart_block" if red else "warped_wart_block") if nether else ("red" if red else "brown") + "_mushroom_block"
        stem = ("crimson" if red else "warped") + "_stem[axis=y]" if nether else "mushroom_stem"
        b.disc(x, z, .4 if q < 3 else 1 if q < 6 else 1.6, y0, y0 + high, stem)
        top = y0 + high
        for dx in range(-q - 1, q + 2):
            for dz in range(-q - 1, q + 2):
                d = math.hypot(dx, dz)
                if d <= q + .3:
                    drop = round((d / q) ** 2.2 * q * (.8 if red else .25))
                    b.set(x + dx, top - drop + 1, z + dz, cap)
                    if d > q - 1.3 and red:
                        b.set(x + dx, top - drop, z + dz, cap)
                    if not nether and red and (dx * 3 + dz * 5) % 11 == 0 and q > 1:
                        b.set(x + dx, top - drop + 1, z + dz, "white_wool")
                    elif nether and b.chance(.08):
                        b.set(x + dx, top - drop + 1, z + dz, "shroomlight")
        if q >= 5:                         # a light under the hat
            b.set(x + 2, top - 1, z, "shroomlight"), b.set(x - 2, top - 1, z, "shroomlight")


@kind("flower_hill", ("plains", "cherry", "birch_forest", "forest", "lush_caves", "mountains"))
def flower_hill(b: Build) -> None:
    if b.style.ground not in B.SOIL:
        dress(b, ground="grass_block", under="dirt")
    r, h = b.pick(6, 10, 14), b.pick(3, 5, 8)
    rows = b.rng.sample(["poppy", "dandelion", "cornflower", "allium", "azure_bluet", "oxeye_daisy", "orange_tulip", "pink_tulip", "red_tulip",
                         "white_tulip", "lily_of_the_valley", "blue_orchid"], 5)
    f = waves(b, 9)
    tall = land(b, r, lambda x, z, far: h * (math.cos(min(1, far) * math.pi) + 1) / 2 * (.7 + .5 * f(x, z)), plants=0)
    for (x, z), y in tall.items():
        if b.get(x, y, z).name in B.SOIL and b.chance(.62):
            a = math.atan2(z, x) + math.hypot(x, z) * .22                   # a whirl of colours
            b.set(x, y + 1, z, rows[int((a / (2 * math.pi) * 5) % 5)])
    y = tall[0, 0]
    b.set(0, y + 1, 0, "air")
    if b.size != "small":
        tree(b, 0, 0, y + 1, 5)


@kind("hill")
def hill(b: Build) -> None:
    r, h = b.pick(7, 10, 15), b.pick(4, 7, 10)
    f, g = waves(b, 7), waves(b, 4)
    tall = land(b, r, lambda x, z, far: h * (1 - far ** 1.8) * (.45 + .8 * f(x, z)) + g(x, z) * (1 - far))
    spots = [p for p in tall if math.hypot(*p) < r - 2]
    b.rng.shuffle(spots)
    for x, z in spots[:b.pick(1, 2, 4)]:
        boulder(b, x, tall[x, z], z, b.rng.uniform(1, b.pick(1.3, 1.8, 2.4)))
    for x, z in spots[-b.pick(1, 3, 5):]:
        if b.empty(x, tall[x, z] + 1, z) or b.get(x, tall[x, z] + 1, z).name in B.PLANTS:
            b.set(x, tall[x, z] + 1, z, "air")
            tree(b, x, z, tall[x, z] + 1, b.rng.randint(4, 5))


@kind("rocks")
def rocks(b: Build) -> None:
    r = b.pick(5, 8, 12)
    ground(b, -r, -r, r, r)
    boulder(b, 0, b.pick(1, 2, 3), 0, b.pick(2, 3.2, 4.8))
    for _ in range(b.pick(3, 6, 10)):
        a, far = b.rng.uniform(0, 6.3), b.rng.uniform(.4, .75) * r
        boulder(b, round(math.cos(a) * far), 0, round(math.sin(a) * far), b.rng.uniform(.8, b.pick(1.4, 2.1, 3)))
    moss = "moss_carpet" if b.style.old[1] == "mossy" else "snow[layers=1]" if b.style.cold else None
    for (x, y, z), s in list(b.cells.items()):
        if moss and y > 0 and B.is_full(s.name) and b.empty(x, y + 1, z) and b.chance(.2):
            b.set(x, y + 1, z, moss)


@kind("mountain", _STONY + ("forest", "plains"))
def mountain(b: Build) -> None:
    r, h = b.pick(9, 13, 15), b.pick(13, 20, 27)
    f, g = waves(b, 5), waves(b, 3)
    ridge = b.rng.uniform(0, 3.1)
    snow = h * .68 if not b.style.hot and b.style.family not in ("desert", "badlands", "end", "savanna") else 99

    def shape(x, z, far):
        a = math.atan2(z, x)
        steep = (1 - max(.12, far)) ** 1.12 * (1 + .22 * math.cos(3 * a + ridge * 2)) * (1.05 + .1 * math.cos(2 * (a - ridge)))
        return min(29, h * steep * (.68 + .64 * f(x, z)) + 2.2 * g(x, z) * (1 - far))
    tall = land(b, r, shape, rocky=b.pick(2, 3, 5))
    for (x, z), y in tall.items():
        if y > snow * (.9 + .2 * f(z, x)):
            b.set(x, y, z, "snow_block"), b.set(x, y - 1, z, "snow_block")
            if b.chance(.5):
                b.set(x, y + 1, z, sign("snow", layers=b.rng.randint(1, 5)))
    for x, z in b.rng.sample(sorted(tall), 60):
        if tall[x, z] <= 3 and 3 < math.hypot(x, z) < r - 2 and b.rng.random() < .1 * b.pick(1, 1.5, 2):
            b.set(x, tall[x, z] + 1, z, "air")
            tree(b, x, z, tall[x, z] + 1, 4)


@kind("cliff", _GREEN + ("mountains", "lush_caves"))
def cliff(b: Build) -> None:
    """A rock face with a waterfall into a pool."""
    r, h = b.pick(7, 10, 14), b.pick(7, 11, 16)
    f = waves(b, 5)
    edge = lambda x: -1 + 2.2 * math.sin(x * .5) * (abs(x) > 2)  # noqa: E731
    tall = land(b, r, lambda x, z, far: h * (.85 + .25 * f(x, z)) * (1 - far ** 6) if z < edge(x) else 1.2 * f(x, z) * (1 - far), rocky=99)
    for (x, z), y in tall.items():         # bare rock in the face
        for yy in range(1, y - 1):
            if any(tall.get((x + dx, z + dz), 0) < yy for dx, _, dz in B.SIDES.values()):
                b.set(x, yy, z, b.mix(rock(b)))
    wet = liquid(b)
    lip = min(tall[x, z] for x in (-1, 0, 1) for z in (-4, -3))
    z0 = max(z for z in range(-6, 4) if tall.get((0, z), 0) > 3)
    for z in range(-r + 3, z0 + 1):        # the stream above
        for x in range(-1, 2):
            b.fill(x, lip, z, x, h + 6, z, "air")
            b.set(x, lip - 1, z, "stone"), b.set(x, lip, z, wet if x == 0 else "mossy_cobblestone" if b.chance(.4) else "stone")
    b.set(0, lip, -r + 2, "stone")
    pool(b, round_cells(b.pick(2, 3, 4), .6, b, 0, z0 + b.pick(3, 4, 5)) + [(0, z0 + 1), (0, z0 + 2)], 0, wet, (("gravel", 2), ("sand", 1), ("clay", 1)))
    for y in range(0, lip + 1):
        b.set(0, y, z0 + 1, sign(wet, level=8) if y else wet)
    for x in (-1, 1):                      # rocks keep the fall together
        for y in range(1, lip + 1):
            b.set(x, y, z0 + 1, b.mix(rock(b)))
    for x, z in ((-3, z0 + 3), (4, z0 + 4)):
        boulder(b, x, 0, z, 1.2)
    for x, z in b.rng.sample(sorted(tall), 30):
        if z < z0 - 2 and abs(x) > 3 and math.hypot(x, z) < r - 2 and b.chance(.2):
            b.set(x, tall[x, z] + 1, z, "air"), tree(b, x, z, tall[x, z] + 1, 4)


@kind("rock_arch", _STONY + ("beach", "ocean", "jungle"))
def rock_arch(b: Build) -> None:
    r, h = b.pick(6, 9, 11), b.pick(7, 11, 16)
    ground(b, -r - 3, -b.pick(4, 5, 7), r + 3, b.pick(4, 5, 7))
    stuff, thick = rock(b), b.pick(1.2, 1.9, 2.8)
    for i in range(41):
        a = math.pi * i / 40
        x, y = math.cos(a) * r, math.sin(a) * h
        q = thick * (1.25 - .45 * math.sin(a)) + b.rng.uniform(-.15, .25)
        blob(b, x, y, math.sin(a * 2) * 1.4, q, q, q * 1.1, stuff)
    for x, y, z in [p for p in b.cells if p[1] < -1]:
        b.drop(x, y, z)
    grass = b.style.ground if B.is_full(b.style.ground) and b.style.ground not in B.FALLING else None
    for (x, y, z), s in list(b.cells.items()):
        if y > h * .6 and b.empty(x, y + 1, z) and B.is_full(s.name) and grass and b.chance(.75):
            b.set(x, y, z, grass)
            if b.style.plants and b.chance(.3):
                plant(b, x, y + 1, z, b.rng.choice(b.style.plants))


@kind("spires", ("badlands", "desert", "savanna", "dripstone", "end", "basalt", "nether_wastes", "snowy"))
def spires(b: Build) -> None:
    """Tall needles of rock in layers."""
    st = b.style
    r = b.pick(6, 10, 14)
    ground(b, -r, -r, r, r)
    bands = {"badlands": ("red_sandstone", "orange_terracotta", "terracotta", "yellow_terracotta", "white_terracotta", "brown_terracotta"),
             "desert": ("sandstone", "smooth_sandstone", "cut_sandstone"), "snowy": ("packed_ice", "blue_ice", "packed_ice", "snow_block"),
             "end": ("end_stone", "end_stone_bricks", "end_stone"), "basalt": ("smooth_basalt", "blackstone", "smooth_basalt"),
             "nether_wastes": ("netherrack", "nether_bricks", "netherrack", "red_nether_bricks"),
             "dripstone": ("dripstone_block", "dripstone_block", "granite")}.get(
        st.family if st.key != "sulfur_caves" else "", ("sulfur", "cinnabar", "sulfur") if st.key == "sulfur_caves" else ("terracotta", "granite", "stone", "brown_terracotta"))
    done: list = []
    for i in range(200):
        far = r * .8 * math.sqrt(b.rng.random()) if done else 0
        a = b.rng.uniform(0, 6.3)
        x, z = round(math.cos(a) * far), round(math.sin(a) * far)
        q = b.rng.uniform(1.2, b.pick(1.7, 2.2, 2.8))
        if len(done) >= b.pick(4, 7, 11) or any(math.hypot(x - p, z - o) < q + w + 1.4 for p, o, w in done):
            continue
        done.append((x, z, q))
        tall = round((1 - .5 * far / r) * b.pick(10, 16, 24) * b.rng.uniform(.75, 1.05))
        for y in range(0, tall + 1):
            t = y / tall
            w = q * (1.25 - .75 * t) if t < .8 else q * .85
            b.disc(x, z, max(.4, w + .3 * math.sin(y * 1.3 + i)), y, y, bands[(y // 2) % len(bands)])
        b.disc(x, z, q * .8, tall + 1, tall + 1, bands[0])


@kind("cave", ("mountains", "dripstone", "lush_caves", "deep_dark", "taiga", "badlands", "plains", "forest", "basalt"))
def cave(b: Build) -> None:
    """A hill with a grotto that goes deep into it."""
    st = b.style
    r, h = b.pick(9, 12, 15), b.pick(8, 11, 15)
    f = waves(b, 6)
    land(b, r, lambda x, z, far: h * (1 - far ** 2.6) * (.75 + .4 * f(x, z)), rocky=99 if st.plants else 0)
    q = b.pick(4, 6, 8)
    hh = b.pick(3, 4, 6)
    inside = set()
    for i in range(r * 3):                 # the way in, and the hall
        z = r - i / 2
        if z < 0:
            break
        w = 1.4 + .5 * math.sin(i * .6)
        for x in range(-3, 4):
            for y in range(1, 5):
                if math.hypot(x - math.sin(i * .25), (y - 1.6)) <= w + .5:
                    inside.add((x, y, round(z)))
    for x in range(-q, q + 1):
        for z in range(-q - 2, q):
            for y in range(1, hh + 2):
                if (x / (q + .3)) ** 2 + ((z + 1) / (q + .3)) ** 2 + ((y - 1) / (hh + .5)) ** 2 <= 1:
                    inside.add((x, y, z))
    for x, y, z in inside:
        if (x, y, z) in b.cells and math.hypot(x, z) < r + 1:
            b.set(x, y, z, "air")
    stone = rock(b)
    ores = [("coal_ore", 3), ("iron_ore", 2), ("copper_ore", 2), ("gold_ore", 1), ("emerald_ore", .5), ("diamond_ore", .4)]
    glow = {"lush_caves": "shroomlight", "deep_dark": "sculk_catalyst", "basalt": "magma_block"}.get(st.family, "glowstone")
    for x, y, z in sorted(inside):
        for way, (dx, dy, dz) in B.FACES.items():
            p = (x + dx, y + dy, z + dz)
            if p in inside or b.empty(*p):
                continue
            b.set(*p, b.mix(ores) if b.chance(.06) and not st.hot else glow if b.chance(.02) else b.mix(stone))
            if way == "up" and b.chance(.2) and y > 2:
                drop = b.rng.randint(1, 2)
                for k in range(drop):
                    if (x, y - k, z) in inside and y - k > 1:
                        b.set(x, y - k, z, sign("pointed_dripstone" if b.style.key != "sulfur_caves" else "sulfur_spike", vertical_direction="down", thickness="tip" if k == drop - 1 else "frustum"))
                if (x, y - 1, z) not in inside or y - 1 <= 1:
                    b.set(x, y, z, sign("pointed_dripstone" if b.style.key != "sulfur_caves" else "sulfur_spike", vertical_direction="down", thickness="tip"))
            elif way == "down" and b.chance(.08) and z < q - 2:
                b.set(x, y, z, sign("pointed_dripstone" if b.style.key != "sulfur_caves" else "sulfur_spike", vertical_direction="up", thickness="tip"))
    pool(b, [(x, z) for x, z in round_cells(b.pick(1, 1.6, 2.4), .3, b, -1, -2) if (x, 1, z) in inside], 0, liquid(b), stone)
    b.set(2, 0, -q + 1, b.mix(stone)), b.chest(2, 1, -q + 1, "south", "abandoned_mineshaft")
    for x, z in ((-3, r - 2), (3, r - 1)):
        if (x, 0, z) in b.cells and b.empty(x, 1, z):
            b.set(x, 1, z, "torch")


@kind("ore_outcrop", ("mountains", "badlands", "dripstone", "deep_dark", "taiga", "savanna", "snowy", "nether_wastes"))
def ore_outcrop(b: Build) -> None:
    r = b.pick(6, 8, 11)
    deep, nether = b.style.family == "deep_dark", b.style.hot
    ore = b.rng.choice(("nether_gold_ore", "nether_quartz_ore")) if nether else \
        ("deepslate_" if deep else "") + b.rng.choice(("iron", "gold", "copper", "coal", "emerald", "diamond", "lapis", "redstone")) + "_ore"
    raw = {"iron": "raw_iron_block", "gold": "raw_gold_block", "copper": "raw_copper_block", "coal": "coal_block"}
    rich = next((v for k, v in raw.items() if k in ore), ore)
    ground(b, -r, -r, r, r)
    stuff = rock(b)
    for i in range(b.pick(4, 6, 9)):       # slabs that lean one way
        a = i * 2.4
        far = r * .5 * math.sqrt(i / 9)
        x, z = math.cos(a) * far, math.sin(a) * far
        high = b.pick(5, 8, 12) * b.rng.uniform(.6, 1) * (1 - .4 * far / r)
        line(b, (x, 0, z), (x + high * .35, high, z - high * .15), stuff, r=b.pick(1, 1.5, 2))
    veins = waves(b, 2.2)
    for (x, y, z), s in list(b.cells.items()):
        if y < -1:
            b.drop(x, y, z)
        elif y > 0 and B.is_full(s.name):
            v = veins(x + y * .7, z - y * .5)
            if v > .7:
                b.set(x, y, z, rich if v > .82 else ore)
    x = r - 2                              # somebody has been digging
    b.set(-x, 1, r - 3, "barrel[facing=up]") if (-x, 0, r - 3) in b.cells else None
    if (0, 0, r - 2) in b.cells and b.empty(0, 1, r - 2):
        b.chest(0, 1, r - 2, "south", "village/village_mason")


@kind("geode")
def geode(b: Build) -> None:
    """A ball of amethyst, broken open."""
    r = b.pick(4, 6, 9)
    cy = round(r * .55)
    ground(b, -r - 3, -r - 3, r + 3, r + 3)
    cut = lambda x, y, z: z * .8 + y * .55 + .8 * math.sin(x * 1.3) > r * .62 + cy * .5  # noqa: E731
    for x in range(-r - 1, r + 2):
        for y in range(-2, cy + r + 2):
            for z in range(-r - 1, r + 2):
                d = math.sqrt(x * x + (y - cy) ** 2 + z * z)
                if d > r + .4:
                    continue
                if cut(x, y, z):
                    if y > 0:
                        b.set(x, y, z, "air")
                    continue
                deep = r + .4 - d
                what = "smooth_basalt" if deep < 1.1 else "calcite" if deep < 2 else \
                    ("budding_amethyst" if b.chance(.12) else "amethyst_block") if deep < 3 else "air"
                b.set(x, y, z, what)
    for (x, y, z), s in list(b.cells.items()):
        if s.name in ("amethyst_block", "budding_amethyst"):
            for way, (dx, dy, dz) in B.FACES.items():
                p = (x + dx, y + dy, z + dz)
                if p in b.cells and b.empty(*p) and b.chance(.3) and math.sqrt(p[0] ** 2 + (p[1] - cy) ** 2 + p[2] ** 2) < r:
                    b.set(*p, sign(b.rng.choice(("amethyst_cluster", "large_amethyst_bud")), facing=way, waterlogged=False))
    for _ in range(b.pick(2, 4, 7)):       # splinters
        x, z = b.rng.randint(-r, r), b.rng.randint(r - 1, r + 2)
        if (x, 0, z) in b.cells and b.empty(x, 1, z):
            b.set(x, 1, z, b.rng.choice(("amethyst_block", "calcite", "smooth_basalt")))


@kind("fossil", ("desert", "badlands", "savanna", "swamp", "soul_valley", "snowy", "dripstone"))
def fossil(b: Build) -> None:
    """The bones of a dragon that lie half in the ground."""
    half, r = b.pick(7, 11, 15), b.pick(3, 4, 6)
    bone = lambda axis: f"bone_block[axis={axis}]"  # noqa: E731
    ground(b, -half, -r - 2, half, r + 2, plants=.08)
    spine = b.pick(4, 6, 8)
    ys = lambda x: max(0, round(spine * (1 - ((x + half * .1) / (half * .95)) ** 2)))  # noqa: E731
    neck = half - b.pick(4, 5, 7)
    for x in range(-half + 1, neck + 1):
        b.set(x, ys(x), 0, bone("x"))
        if x % 2 == 0 and ys(x) > 2:
            b.set(x, ys(x) + 1, 0, bone("y"))
    for x in range(-half // 2, neck - 1, 2):                               # ribs
        y = ys(x)
        w = r * math.sqrt(max(.2, 1 - (x / half) ** 2))
        for s in (-1, 1):
            broken = b.chance(.2)
            for i in range(14):
                a = i / 13 * math.pi * .62
                z, yy = s * math.sin(a) * w, y - (1 - math.cos(a)) * y * .75
                if not (broken and i > 6) and yy >= 0:
                    b.set(x, round(yy), round(z), bone("y" if .5 < a else "z"))
    q = b.pick(1, 1, 2)                    # the skull
    y0 = 1
    for x in range(neck + 1, half + 1):
        t = (x - neck) / (half - neck)
        w = q + (1 if t < .5 else 0)
        for z in range(-w, w + 1):
            b.set(x, y0, z, bone("x"))
            b.set(x, y0 + 2 + (t < .5), z, bone("x")) if t < .85 else None
            if abs(z) == w and t < .5:
                b.set(x, y0 + 1, z, bone("y")), b.set(x, y0 + 2, z, "black_concrete" if x == neck + 2 else bone("y"))
    line(b, (neck, ys(neck), 0), (neck + 1, y0 + 2, 0), bone("x"))
    for x in range(neck + 2, half + 1, 2):                                  # teeth
        for z in (-q, q):
            b.set(x, y0 + 1, z, "quartz_pillar[axis=y]", keep=True)
    for s in (-1, 1):                      # horns
        line(b, (neck + 1, y0 + 3, s * (q + 1)), (neck - 1, y0 + 5, s * (q + 2)), bone("y"))
    x, z = -2, 1
    b.set(x, 0, z, b.style.ground), b.chest(x, 1, z, "south", "desert_pyramid")


@kind("pond", _GREEN + ("lush_caves", "snowy", "mushroom"))
def pond(b: Build) -> None:
    st = b.style
    r = b.pick(6, 9, 13)
    ground(b, -r, -r, r, r, plants=.25)
    cells = round_cells(r * .58, r * .11, b)
    wet = liquid(b)
    inner = {c for c in cells if math.hypot(*c) < r * .35}
    b.disc(0, 0, r * .8, -3, -1, st.under)
    pool(b, cells, 0, wet, (("clay", 2), ("gravel", 1), ("sand", 2), ("mud", 1)))
    for x, z in inner:
        b.set(x, -1, z, wet), b.set(x, -2, z, b.mix((("clay", 1), ("gravel", 1))))
    for x, z in cells:
        if wet == "water" and b.chance(.14):
            b.set(x, 1, z, "lily_pad")
        elif wet == "water" and b.chance(.15) and (x, z) not in inner:
            b.set(x, 0, z, "seagrass")
    for x, z in round_cells(r * .8, r * .1, b):
        near = any((x + dx, z + dz) in cells for dx, _, dz in B.SIDES.values())
        if (x, z) not in cells and near and b.chance(.35) and wet == "water":
            for y in range(1, b.rng.randint(2, 4)):
                b.set(x, y, z, "sugar_cane")
            b.set(x, 0, z, "grass_block" if st.ground not in B.SAND else st.ground)
    a = b.rng.uniform(0, 6.3)
    boulder(b, round(math.cos(a) * r * .72), 0, round(math.sin(a) * r * .72), b.pick(1, 1.4, 2))
    x, z = round(-math.cos(a) * r * .78), round(-math.sin(a) * r * .78)
    if (x, 0, z) in b.cells:
        b.set(x, 1, z, "air"), tree(b, x, z, 1, 5)


@kind("oasis", ("desert", "badlands"))
def oasis(b: Build) -> None:
    r = b.pick(6, 9, 13)
    ground(b, -r, -r, r, r, plants=.05)
    cells = round_cells(r * .42, r * .1, b)
    b.disc(0, 0, r * .62, 0, 0, "grass_block"), b.disc(0, 0, r * .66, -2, -1, "dirt")
    pool(b, cells, 0, "water", (("sand", 2), ("clay", 1)))
    for x, z in round_cells(r * .62):
        if (x, z) in cells:
            continue
        near = any((x + dx, z + dz) in cells for dx, _, dz in B.SIDES.values())
        if near and b.chance(.35):
            b.fill(x, 1, z, x, b.rng.randint(1, 3), z, "sugar_cane")
        elif b.chance(.35):
            b.set(x, 1, z, b.rng.choice(("short_grass", "fern", "dandelion", "blue_orchid", "short_grass")))
    n = b.pick(2, 4, 7)
    for i in range(n):                     # palms lean over the water
        a = i * 2 * math.pi / n + b.rng.uniform(-.3, .3)
        x, z = math.cos(a) * r * .56, math.sin(a) * r * .56
        tall, lean = b.rng.randint(5, b.pick(6, 8, 10)), b.rng.uniform(-1.5, 1)
        px, pz = round(x), round(z)
        b.set(px, 0, pz, "grass_block")
        for y in range(1, tall + 1):
            t = (y / tall) ** 2 * lean
            px, pz = round(x + math.cos(a) * t), round(z + math.sin(a) * t)
            b.set(px, y, pz, "jungle_log[axis=y]")
        b.set(px, tall + 1, pz, "jungle_leaves")
        for k in range(8):
            c = k * math.pi / 4
            for t in (1, 2, 3):
                if t < 3 or k % 2 == 0:
                    b.set(px + round(math.cos(c) * t), tall + 1 - (t == 3) - (t == 2 and k % 2), pz + round(math.sin(c) * t), "jungle_leaves", keep=True)
        b.set(px, tall, pz + 1, "cocoa[age=2,facing=north]")
    x, z = 0, round(r * .8)
    if (x, 0, z) in b.cells and b.empty(x, 1, z):
        b.chest(x, 1, z, "south", "village/village_desert_house"), b.set(x + 1, 1, z, "decorated_pot[facing=south]")


@kind("geyser", ("mountains", "snowy", "taiga", "badlands", "savanna", "plains"))
def geyser(b: Build) -> None:
    """Terraces of lime with warm pools, and steam from the middle."""
    r = b.pick(6, 9, 13)
    ground(b, -r - 1, -r - 1, r + 1, r + 1)
    steps, w = b.pick(3, 4, 5), waves(b, 4)
    level_ = {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .16 * (w(x, z) - .5)
            if far < .95:
                level_[x, z] = h = max(0, steps - int(far * (steps + 1)))
                tone = ("orange_terracotta", "yellow_terracotta", "white_terracotta", "calcite", "calcite", "diorite")[min(5, h)]
                for y in range(0, h + 1):
                    b.set(x, y, z, "calcite" if y < h else tone)
                b.set(x, h + 1, z, "air")
    for (x, z), h in level_.items():       # pools behind the rims
        if h and math.hypot(x, z) > 1.8 and all(level_.get((x + dx, z + dz), -1) >= h for dx in (-1, 0, 1) for dz in (-1, 0, 1)) and w(z + 9, x) > .42:
            b.set(x, h, z, "water"), b.set(x, h - 1, z, "prismarine" if h > 1 else "calcite")
    top = level_[0, 0]
    b.disc(0, 0, 1.3, top, top + 1, "calcite"), b.disc(0, 0, 1.3, top + 2, top + 2, b.slab("diorite"))
    b.set(0, top, 0, "hay_block"), b.set(0, top + 1, 0, "campfire[lit=true,signal_fire=true]"), b.set(0, top + 2, 0, "air")


@kind("lava_pool", _FIRE + ("badlands", "mountains", "desert"))
def lava_pool(b: Build) -> None:
    r = b.pick(6, 8, 12)
    ground(b, -r, -r, r, r, plants=.03)
    cells = round_cells(r * .5, r * .12, b)
    stuff = (("basalt", 2), ("blackstone", 3), ("magma_block", 1), ("obsidian", .4))
    b.disc(0, 0, r * .75, -2, -1, "blackstone")
    for x, z in round_cells(r * .72, r * .12, b):
        if (x, z) not in cells and (x, 0, z) in b.cells:
            b.set(x, 0, z, b.mix(stuff)), b.set(x, 1, z, "air")
    pool(b, cells, 0, "lava", (("magma_block", 1), ("obsidian", 1)))
    for _ in range(b.pick(4, 8, 14)):      # columns of basalt at the shore
        a = b.rng.uniform(0, 6.3)
        x, z = round(math.cos(a) * r * .7), round(math.sin(a) * r * .7)
        if (x, 0, z) in b.cells and (x, z) not in cells:
            b.fill(x, 0, z, x, b.rng.randint(1, b.pick(3, 4, 6)), z, "polished_basalt[axis=y]")
    if b.size != "small":
        b.disc(0, 0, 1, 0, 0, "blackstone"), b.fill(0, 1, 0, 0, 1, 0, "crying_obsidian")


@kind("volcano", _FIRE + ("mountains", "beach", "ocean", "badlands"))
def volcano(b: Build) -> None:
    r, h = b.pick(9, 12, 15), b.pick(9, 14, 20)
    f = waves(b, 4)
    mouth = b.pick(2, 2.6, 3.4)
    b_stuff = (("basalt", 3), ("blackstone", 3), ("tuff", 2), ("cobbled_deepslate", 1), ("magma_block", .15))
    runs = [b.rng.uniform(0, 6.3) for _ in range(b.pick(2, 3, 5))]
    tall = {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z)
            t = far / (r + .3)
            if t > .92 + .12 * f(x * 2, z * 2):
                continue
            y = round(h * max(0, 1 - max(0, t - .1) / .9) ** 1.5 * (.93 + .14 * f(x, z)))
            tall[x, z] = y
            a = math.atan2(z, x)
            near = min(abs((a + .5 * math.sin(far * .5) - q + math.pi) % (2 * math.pi) - math.pi) for q in runs) * far
            for yy in range(0, y + 1):
                b.set(x, yy, z, b.mix(b_stuff))
            if near < .8 and far > mouth and t < .85:                       # veins that still glow
                b.set(x, y, z, "magma_block" if b.chance(.7) else "shroomlight")
    rim_ = min(y for (x, z), y in tall.items() if math.hypot(x, z) <= mouth + 1.6)
    for (x, z), y in tall.items():
        if math.hypot(x, z) <= mouth + .2:
            b.fill(x, rim_, z, x, h + 3, z, "air")
            b.set(x, rim_ - 1, z, "lava"), b.set(x, rim_ - 2, z, "lava"), b.set(x, rim_ - 3, z, "magma_block")
    surroundings(b, 1)


@kind("crater")
def crater(b: Build) -> None:
    """Where a star fell."""
    st = b.style
    r = b.pick(6, 9, 14)
    deep = b.pick(3, 4, 6)
    ground(b, -r - 1, -r - 1, r + 1, r + 1, plants=.05)
    burnt = (("coarse_dirt", 2), ("tuff", 2), ("blackstone", 1), ("magma_block", .25)) if not st.hot else (("blackstone", 2), ("magma_block", .5), ("basalt", 2))
    f = waves(b, 4)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .1 * (f(x, z) - .5)
            if far < .72:
                y = -round(deep * (1 - (far / .72) ** 2))
                b.fill(x, y, z, x, 3, z, "air")
                b.set(x, y, z, b.mix(burnt)), b.set(x, y - 1, z, b.mix(burnt))
                if y == 0:
                    b.set(x, 1, z, "air")
            elif far < .9:                 # the rim thrown up
                y = round(1.6 * math.sin((far - .72) / .18 * math.pi))
                b.fill(x, 0, z, x, y, z, b.mix(burnt)), b.set(x, y + 1, z, "air")
    q = b.pick(1.3, 2, 3)
    blob(b, 0, -deep + q * .6, 0, q, q, q, (("obsidian", 3), ("crying_obsidian", 2), ("magma_block", 1), ("amethyst_block", .6), ("raw_iron_block", .8)))
    for i in range(3):
        a = i * 2.1 + .4
        x, z = round(math.cos(a) * (q + 1.6)), round(math.sin(a) * (q + 1.6))
        y = level(b, x, z)
        b.set(x, y, z, "netherrack"), b.set(x, y + 1, z, "fire")


@kind("iceberg", ("snowy", "ocean"), "surface")
def iceberg(b: Build) -> None:
    r, h = b.pick(6, 9, 13), b.pick(7, 11, 17)
    f = waves(b, 4)
    lean = b.rng.uniform(-2, 2)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r
            peak = math.hypot(x - lean, z + lean) / r
            if far > .97 + .1 * (f(z, x) - .5):
                continue
            up = min(20, round(h * max(0, 1 - peak) ** 1.1 * (.55 + .9 * f(x, z))))
            down = round((h * .4 + 2) * (1 - far ** 2) * (.7 + .5 * f(z, x)))
            for y in range(-down, up + 1):
                b.set(x, y, z, "snow_block" if y == up and y > 0 else "blue_ice" if f(x + y, z - y) > .68 else "packed_ice")
            if b.chance(.5) and up > 0:
                b.set(x, up + 1, z, sign("snow", layers=b.rng.randint(1, 4)))
    if b.size != "small":                  # a hole through it
        for t in range(-r, r + 1):
            for x in range(-3, 4):
                for y in range(1, 5):
                    if math.hypot(x, y - 1) <= b.pick(1, 2.2, 3.2) and (x + 2, y, t) in b.cells:
                        b.set(x + 2, y, t, "air")


@kind("floating_island")
def floating_island(b: Build) -> None:
    st = b.style
    r, deep, y0 = b.pick(6, 9, 13), b.pick(6, 9, 13), b.pick(9, 13, 17)
    f, g = waves(b, 6), waves(b, 3)
    stone, tall = rock(b), {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .18 * (f(z, x) - .5)
            if far > .95:
                continue
            up = round(2.4 * f(x, z) * (1 - far))
            down = round(deep * (1 - far) ** .9 * (.55 + .75 * g(x, z)))
            tall[x, z] = y0 + up
            for y in range(y0 - down, y0 + up + 1):
                left = y0 + up - y
                falls = st.ground in B.FALLING
                b.set(x, y, z, st.ground if left == 0 and not (falls and down < 1) else st.under if left < 3 and st.under not in B.FALLING else b.mix(stone))
            if st.plants and b.chance(.25):
                plant(b, x, y0 + up + 1, z, b.rng.choice(st.plants))
    wet = liquid(b)
    spots = sorted(p for p in tall if math.hypot(*p) < r * .7)
    for i in range(b.pick(1, 3, 5)):
        x, z = b.rng.choice(spots)
        if math.hypot(x - 1, z - 1) > 3.5:
            b.set(x, tall[x, z] + 1, z, "air"), tree(b, x, z, tall[x, z] + 1, b.rng.randint(4, 6))
    low = min(tall.get((x, z), y0) for x, z in round_cells(b.pick(1.2, 1.7, 2.4), 0, None, 1, 1))
    for x, z in round_cells(b.pick(1.2, 1.7, 2.4) + 1, 0, None, 1, 1):
        if (x, z) in tall:
            b.fill(x, low + 1, z, x, low + 4, z, "air"), b.set(x, low, z, st.ground if st.ground not in B.FALLING else "sandstone")
    pool(b, round_cells(b.pick(1.2, 1.7, 2.4), 0, None, 1, 1), low, wet, (("clay", 1), ("dirt", 1)))
    for (x, z) in tall:                    # roots below
        ys = [y for y in range(0, y0) if (x, y, z) in b.cells]
        if ys and b.chance(.12) and B.is_full(b.get(x, min(ys), z).name) and min(ys) > 1:
            b.set(x, min(ys) - 1, z, "hanging_roots" if not st.hot else "weeping_vines")
