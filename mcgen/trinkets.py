"""Ornaments of many worlds: squares and gardens, giant toys, old relics, dark corners and things of tomorrow."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .mould import Mould
from .parts import surroundings
from .places import CAVES, END, GREEN, LAND, NETHER
from .shapes import line, sign

ALL = (*LAND, *CAVES, *NETHER, *END)
DARK = (*LAND, "deep_dark", *NETHER)
DYES = ("red", "blue", "light_blue", "yellow", "lime", "orange", "green", "cyan", "purple", "pink", "magenta")


def done(b: Build, entry=None) -> None:
    b.entry = entry
    surroundings(b, 2)


def plinth(b: Build, r: int, stone: str, high: int = 1) -> int:
    """Steps under a monument; tells the level on which it stands."""
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, B.full(stone))
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            if r + 1 in (abs(x), abs(z)):
                b.set(x, 1, z, b.stair(stone, "south" if z == -r - 1 else "north" if z == r + 1 else "east" if x == -r - 1 else "west"))
    b.fill(-r, 1, -r, r, high, r, B.full(stone))
    return high + 1


def lay(b: Build, picture, x0: int, y0: int, z: int, colours: dict, thick: int = 1) -> None:
    """A picture drawn with letters, standing in the plane ``z``."""
    for j, row in enumerate(reversed(picture)):
        for i, c in enumerate(row):
            if c in colours:
                for k in range(thick):
                    b.set(x0 + i, y0 + j, z - k, colours[c])


# ---------------------------------------------------------------------------
# parks and squares
# ---------------------------------------------------------------------------
@kind("market_cross")
def market_cross(b: Build) -> None:
    """A roof on pillars in the middle of a market, with a clock or a cross above."""
    st = b.style
    r, h = b.pick(2, 3, 5), b.pick(4, 5, 7)
    stone = B.full(st.stone)
    b.disc(0, 0, r + 1.4, 0, 1, b.aged(st.stone)), b.disc(0, 0, r + 2.4, 0, 0, stone)
    many = b.pick(4, 6, 8)
    for i in range(many):
        a = (i + .5) * 6.283 / many
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 2, z, x, h, z, b.post())
    b.fill(0, 2, 0, 0, h, 0, stone)
    for way, (dx, _, dz) in B.SIDES.items():
        b.set(dx, 2, dz, b.stair(st.floor, B.OPPOSITE[way]))
    b.disc(0, 0, r + 1.2, h + 1, h + 1, B.full(st.floor))
    for i in range(r + 1):
        b.disc(0, 0, r + 1 - i, h + 2 + i, h + 2 + i, B.full(st.roof))
    y = h + r + 3
    b.fill(0, y, 0, 0, y + b.pick(1, 2, 4), 0, stone), b.lamp(0, y + b.pick(2, 3, 5), 0)
    for dx, _, dz in B.SIDES.values():
        b.lamp(dx * (r - 1), h, dz * (r - 1), hanging=True)
    for i in range(b.pick(1, 3, 5)):       # goods around
        a = i * 2.1 + 1
        x, z = round(math.cos(a) * (r + 3)), round(math.sin(a) * (r + 3))
        b.barrel(x, 1, z, "up", "village/village_plains_house") if i == 0 else b.set(x, 1, z, b.rng.choice(("hay_block[axis=y]", "pumpkin", "barrel[facing=up]", "composter[level=4]")))
    done(b, (0, r + 3))


@kind("flower_clock", ("plains", "forest", "birch_forest", "cherry", "taiga", "savanna", "jungle", "lush_caves"))
def flower_clock(b: Build) -> None:
    """A clock face planted with flowers, with hands of gold and a fence."""
    st = b.style
    r = b.pick(6, 9, 13)
    rows = b.rng.sample((("red_tulip", "poppy"), ("cornflower", "blue_orchid"), ("dandelion", "orange_tulip"), ("white_tulip", "oxeye_daisy"), ("allium", "pink_tulip")), 3)
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            d = math.hypot(x, z)
            if d > r + 1.3:
                continue
            if d > r + .3:
                b.set(x, 0, z, B.full(st.stone)), b.set(x, 1, z, b.slab(st.stone))
                continue
            i = min(2, int(d / (r + .3) * 3))
            b.set(x, 0, z, "grass_block"), b.set(x, 1, z, b.rng.choice(rows[i]) if b.chance(.8) else "short_grass")
    for i in range(12):
        a = i * 6.283 / 12
        x, z = round(math.sin(a) * (r - 1)), round(-math.cos(a) * (r - 1))
        b.set(x, 0, z, B.full(st.accent)), b.set(x, 1, z, B.full(st.accent) if i % 3 == 0 else b.slab(st.accent))
        b.lamp(x, 2, z) if i % 3 == 0 else None
    for turn, far in ((b.rng.randrange(12) * 6.283 / 12, r * .55), (b.rng.randrange(12) * 6.283 / 12, r * .82)):
        line(b, (0, 1, 0), (math.sin(turn) * far, 1, -math.cos(turn) * far), "gold_block")
    b.fill(0, 1, 0, 0, 2, 0, "gold_block")
    done(b)


# ---------------------------------------------------------------------------
# giant toys
# ---------------------------------------------------------------------------
@kind("teddy_bear")
def teddy_bear(b: Build) -> None:
    """A bear that sits and waits for somebody to play."""
    f = Mould(b, .72, 1.05, 1.6)
    a, c = b.rng.choice((("brown", "white"), ("white", "pink"), ("pink", "white"), ("light_gray", "white"), ("orange", "yellow")))
    fur, soft, dye = a + "_wool", c + "_wool", b.rng.choice(("red", "blue", "lime", "purple"))
    f.ball(0, 4, 0, 4, 4.2, 3.4, fur), f.ball(0, 3.8, 1.6, 2.6, 3, 2.4, soft)
    f.ball(0, 10, .4, 3.4, 3, 3, fur), f.ball(0, 9.2, 3, 1.6, 1.2, 1.2, soft), f.ball(3, 12.6, 0, 1.3, 1.3, .8, fur, twin=True), f.dot(3, 12.6, 1, soft, twin=True)
    f.bar(3, 1.4, 2, 4.4, 1.2, 6, fur, 1.5, twin=True), f.ball(4.4, 1.2, 7, 1, 1, .5, soft, twin=True), f.bar(3.6, 6, 1, 5.4, 3.6, 3.4, fur, 1.2, twin=True)
    f.eye(1.6, 10.6, 3), f.eye(0, 9.8, 5, "black_concrete", twin=False), f.eye(0, 8.6, 5, "red_concrete", twin=False)
    f.box(1, 7, 3, 2, 8, 4, dye + "_concrete", twin=True), f.box(0, 7, 3, 0, 8, 4, dye + "_terracotta")
    x, _, z = f.at(5, 0, 8)
    b.chest(-x - 1, 1, z, "south", "village/village_plains_house")
    done(b)


@kind("giant_crown", ALL)
def giant_crown(b: Build) -> None:
    """The crown of a king of giants, on a cushion."""
    r, h = b.pick(3, 5, 8), b.pick(4, 6, 9)
    dye = b.rng.choice(("red", "purple", "blue", "green"))
    w = r + 2
    for y, q in ((1, w - 1), (2, w), (3, w - 1)):
        for x in range(-q, q + 1):
            for z in range(-q, q + 1):
                if abs(x) + abs(z) < 2 * q:
                    b.set(x, y, z, dye + "_wool")
    for x in (-w, w):
        for z in (-w, w):
            b.set(x, 2, z, "gold_block"), b.set(x, 1, z, "yellow_wool")
    b.disc(0, 0, r, 4, 3 + h // 2, "gold_block", inner=r - .9), b.disc(0, 0, r - 1, 4, 4, dye + "_wool"), b.disc(0, 0, r, 4, 4, "white_wool", inner=r - .9)
    many = b.pick(4, 6, 8)
    gems = ("emerald_block", "redstone_block", "diamond_block", "lapis_block", "amethyst_block")
    for i in range(many):
        a = i * 6.283 / many
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 4, z, x, 3 + h, z, "gold_block"), b.set(x, 5, z, gems[i % 5])
        for s in (-1, 1):
            a2 = a + s * .9 / r
            b.fill(round(math.cos(a2) * r), 4, round(math.sin(a2) * r), round(math.cos(a2) * r), 3 + h - 2, round(math.sin(a2) * r), "gold_block")
        b.set(x, 4 + h, z, "pearlescent_froglight[axis=y]")
        if b.size != "small":
            line(b, (x, 3 + h, z), (0, 4 + h + r * .6, 0), "gold_block")
    if b.size != "small":
        b.fill(0, 4 + round(h + r * .6), 0, 0, 6 + round(h + r * .6), 0, "gold_block"), b.set(0, 7 + round(h + r * .6), 0, "diamond_block")
    b.chest(0, 5, 0, "south", "simple_dungeon")
    done(b)


@kind("ice_cream")
def ice_cream(b: Build) -> None:
    """A cone with scoops stuck in the ground, or a sundae in a glass."""
    k = b.pick(.7, 1, 1.45)
    tastes = b.rng.sample(("pink", "brown", "white", "lime", "light_blue", "yellow", "magenta", "orange"), 3)
    r = 3.4 * k
    h = round(8 * k)
    if b.chance(.6):
        for y in range(1, h + 1):
            q = max(.6, r * y / h)
            for x in range(-6, 7):
                for z in range(-6, 7):
                    if math.hypot(x, z) <= q + .3:
                        b.set(x, y, z, "orange_terracotta" if (x + z + y) % 3 and (x - z + y) % 3 else "brown_terracotta")
        b.disc(0, 0, r + .8, h + 1, h + 1, "orange_terracotta"), b.disc(0, 0, 2, 0, 0, "coarse_dirt" if b.style.key != "end" else "end_stone")
    else:
        b.disc(0, 0, r * .8, 1, 1, "glass"), b.disc(0, 0, .8 * k, 2, round(3 * k), "glass")
        for y in range(round(3 * k), h + 2):
            q = r * (.5 + .55 * (y - 3 * k) / (h - 3 * k + 1))
            b.disc(0, 0, q + .4, y, y, "white_stained_glass", inner=q - .6), b.disc(0, 0, q - .6, y, y, tastes[0] + "_concrete")
    y = h + 1
    for i, (x, z, up) in enumerate(((-1.6, .8, 1.6), (1.6, .8, 1.6), (0, -.6, 4.4))[:b.pick(2, 3, 3)]):
        q = 2.5 * k
        for dx in range(-5, 6):
            for dy in range(-5, 6):
                for dz in range(-5, 6):
                    if math.sqrt(dx * dx + dy * dy + dz * dz) <= q + .3 and y + round(up * k) + dy > h:
                        b.set(round(x * k) + dx, y + round(up * k) + dy, round(z * k) + dz, "sea_lantern" if b.chance(.02) else tastes[i] + ("_concrete" if b.chance(.9) else "_wool"))
    top = max(p[1] for p in b.cells)
    x, _, z = max(((p[0], p[1], p[2]) for p in b.cells if p[1] == top), key=lambda p: -abs(p[0]) - abs(p[2]))
    b.fill(x, top + 1, z, x + (k > 1), top + 1 + (k >= 1), z + (k > 1), "red_concrete"), b.set(x, top + 2 + (k >= 1), z, b.fence())
    line(b, (-1.6 * k, y + 3 * k, 0), (-3.6 * k, y + 8 * k, -1), "stripped_birch_log[axis=y]")
    done(b)


@kind("rubber_duck", tuple(k for k in LAND if k != "snowy") + ("lush_caves",))
def rubber_duck(b: Build) -> None:
    """A duck in its own bath."""
    f = Mould(b, .75, 1.1, 1.65)
    a = b.rng.choice(("yellow", "yellow", "yellow", "pink", "light_blue", "lime"))
    r = round(7 * f.k)
    b.disc(0, 0, r + 1, 0, 0, "smooth_quartz"), b.disc(0, 0, r, 1, 1, "water"), b.disc(0, 0, r + 1, 1, 2, "smooth_quartz", inner=r + .3)
    f.ball(0, 2, -.6, 3.6, 2.6, 4.6, a + "_concrete"), f.ball(0, 7, 2, 2.4, 2.4, 2.4, a + "_concrete"), f.ball(3.4, 3, -1, .8, 1.4, 2.4, a + "_concrete", twin=True), f.bar(0, 3.4, -5, 0, 5, -6, a + "_concrete", .7)
    f.ball(0, 6.4, 4.8, 1.4, .5, 1.2, "orange_concrete"), f.eye(1.2, 7.8, 4)
    for i in range(b.pick(5, 9, 16)):      # foam
        t = b.rng.uniform(0, 6.283)
        q = r - b.rng.uniform(0, 1.4)
        x, z = round(math.cos(t) * q), round(math.sin(t) * q)
        if b.get(x, 1, z).name == "water" and b.empty(x, 2, z):
            b.set(x, 1, z, "white_wool"), b.set(x, 2, z, "white_stained_glass") if b.chance(.4) else None
    if b.chance(.6):
        q = f.k
        top = max(p[1] for p in b.cells if p[0] == 0)
        hat = b.rng.choice(("red", "black", "blue"))
        b.disc(0, round(2 * q), 2 * q, top, top, hat + "_wool"), b.disc(0, round(2 * q), 1.2 * q, top + 1, top + 1 + round(q), hat + "_wool")
    done(b)


@kind("toy_soldier", LAND)
def toy_soldier(b: Build) -> None:
    """A nutcracker with a drum or a sword."""
    f = Mould(b, .7, 1, 1.28)
    coat, trousers = b.rng.choice((("red", "white"), ("blue", "white"), ("green", "red"), ("white", "blue")))
    f.box(-4, 0, -3, 4, 0, 3, "dark_oak_planks"), f.box(1, 1, -1, 2, 2, 1, "black_concrete", twin=True), f.box(1, 1, 2, 2, 1, 2, "black_concrete", twin=True), f.box(1, 3, -1, 2, 7, 1, trousers + "_concrete", twin=True)
    f.box(-2, 8, -1, 2, 13, 1, coat + "_concrete"), f.box(-2, 8, -1, 2, 8, 1, "black_concrete"), f.dot(0, 8, 1, "gold_block"), f.box(0, 9, 1, 0, 13, 1, "white_concrete")
    f.box(3, 8, 0, 3, 13, 0, coat + "_concrete", twin=True), f.box(3, 8, 0, 3, 8, 0, "white_wool", twin=True), f.box(3, 13, -1, 3, 13, 1, "gold_block", twin=True)
    f.box(-1, 14, -1, 1, 17, 1, "white_terracotta"), f.dot(1, 16, 1, "black_concrete", twin=True), f.box(-1, 14, 1, 1, 14, 1, "white_wool"), f.dot(0, 15, 2, "white_terracotta"), f.box(-1, 14, 2, 1, 14, 2, "white_wool") if f.k > 1 else None
    f.box(-2, 18, -2, 2, 18, 2, "gold_block"), f.box(-1, 19, -1, 1, 21, 1, "black_concrete"), f.dot(0, 20, 1, "gold_block"), f.dot(0, 22, 0, "red_wool")
    if b.chance(.5):                       # a drum
        f.box(-2, 6, 3, 2, 9, 5, "red_concrete"), f.box(-2, 9, 3, 2, 9, 5, "white_concrete"), f.box(-2, 6, 3, 2, 6, 5, "gold_block"), f.box(-1, 8, 2, 1, 8, 2, "white_wool"), f.bar(3, 8, 1, 1, 10, 3, "stripped_birch_log[axis=z]", twin=True)
    else:
        f.box(4, 7, 1, 4, 7, 1, "gold_block"), f.box(3, 8, 1, 4, 8, 1, "gold_block"), f.box(4, 9, 1, 4, 17, 1, "iron_block")
    done(b)


# ---------------------------------------------------------------------------
# relics
# ---------------------------------------------------------------------------
@kind("pillory", tuple(k for k in LAND if k != "mushroom"))
def pillory(b: Build) -> None:
    """The place of shame: a platform with stocks, a cage and rotten vegetables."""
    st = b.style
    w, d = b.pick(3, 4, 6), b.pick(2, 3, 4)
    wood = st.floor if st.floor in B.WOODS else "oak"
    b.fill(-w, 0, -d, w, 1, d, b.aged(st.stone)), b.fill(-w, 2, -d, w, 2, d, wood + "_planks")
    for i, x in enumerate(range(-w + 2, w - 1, 4) if w > 4 else (0,)):
        b.fill(x - 1, 3, 0, x - 1, 5, 0, B.log(wood) + "[axis=y]"), b.fill(x + 1, 3, 0, x + 1, 5, 0, B.log(wood) + "[axis=y]")
        b.set(x, 3, 0, wood + "_fence"), b.set(x, 4, 0, wood + "_trapdoor[facing=south,half=top,open=true]"), b.set(x, 5, 0, B.slab(wood)), b.entity(x, 3, -1, "villager", 0) if i == 0 else None
    for z in range(d + 1, d + 3):
        y = 2 - (z - d - 1)
        b.fill(-1, y, z, 1, y, z, b.stair(wood, "north")), b.fill(-1, 0, z, 1, y - 1, z, B.full(st.stone))
    h = b.pick(6, 8, 10)                   # a cage on an arm
    b.fill(w, 3, -d, w, h, -d, B.log(wood) + "[axis=y]"), b.fill(w - 3, h, -d, w, h, -d, B.log(wood) + "[axis=x]"), b.set(w - 1, h - 1, -d, wood + "_fence")
    x = w - 3
    b.set(x, h - 1, -d, "chain[axis=y]")
    for y in range(max(3, h - 4), h - 1):
        b.set(x, y, -d, "iron_bars") if y != h - 3 or h < 8 else b.set(x, y, -d, "skeleton_skull[rotation=0]")
    b.fill(x, h - 5, -d, x, h - 5, -d, "iron_bars") if h > 7 else None
    for _ in range(b.pick(3, 5, 9)):
        x, z = b.rng.randint(-w, w), d + 3 + b.rng.randint(0, 2)
        b.set(x, 1, z, b.rng.choice(("melon", "pumpkin", "composter[level=7]", "potted_dead_bush"))) if b.empty(x, 1, z) and abs(x) > 1 else None
    b.barrel(-w, 3, -d, "up", "village/village_butcher"), b.lamp(-w, 3, d)
    done(b, (0, d + 4))


@kind("knight_statue", ALL)
def knight_statue(b: Build) -> None:
    """A stone knight with a sword and a shield, or one on horseback."""
    st = b.style
    stone = b.rng.choice((st.stone, "stone_bricks", "polished_andesite", "polished_deepslate"))
    f = Mould(b, .7, 1, 1.4)
    skin = b.rng.choice(("smooth_stone", "polished_andesite", "stone")) if stone != "polished_andesite" else "smooth_stone"
    metal = b.rng.choice(("iron_block", "waxed_weathered_copper", "gold_block"))
    if b.chance(.5):
        f.base = plinth(b, round(4 * f.k), stone, b.pick(2, 3, 4))
        f.box(1, 0, -1, 2, 5, 1, skin, twin=True), f.dot(1, 0, 2, skin, twin=True), f.box(-2, 6, -1, 2, 11, 1, skin), f.box(-2, 6, -1, 2, 6, 1, metal)
        f.box(3, 7, 0, 3, 11, 0, skin, twin=True), f.box(3, 11, -1, 3, 11, 1, metal, twin=True), f.box(-1, 12, -1, 1, 14, 1, metal), f.box(-1, 13, 1, 1, 13, 1, "polished_blackstone"), f.box(0, 15, -1, 0, 15, 0, b.style.dye + "_wool")
        f.box(3, 8, 1, 3, 8, 3, skin), f.box(3, 0, 3, 3, 8, 3, metal), f.box(2, 7, 3, 4, 7, 3, "gold_block")
        f.box(-4, 6, 1, -2, 10, 1, b.style.dye + "_terracotta"), f.dot(-3, 5, 1, b.style.dye + "_terracotta"), f.dot(-3, 8, 1, "gold_block")
    else:
        f.base = plinth(b, round(5 * f.k), stone, b.pick(2, 3, 4))
        f.ball(0, 5, 0, 1.5, 1.7, 3.6, skin)
        f.box(1, 0, -3, 1, 4, -3, skin, twin=True), f.box(1, 0, 3, 1, 4, 3, skin), f.bar(-1, 4, 3, -1, 3.4, 5, skin), f.bar(-1, 3.4, 5, -1, 2, 5, skin)
        f.bar(0, 6, 3, 0, 9, 5, skin, .9), f.ball(0, 9.4, 6, .8, .9, 1.6, skin), f.bar(0, 5, -4, 0, 2, -5, skin)
        f.box(-1, 7, -1, 1, 11, 0, metal), f.box(2, 4, 0, 2, 7, 1, metal, twin=True), f.box(-1, 12, -1, 1, 13, 1, metal), f.dot(0, 13, 1, "polished_blackstone"), f.box(2, 9, 0, 2, 11, 0, metal, twin=True)
        f.bar(2, 9, 1, 2, 12, 9, "stripped_spruce_log[axis=z]"), f.box(-3, 8, 0, -2, 10, 1, b.style.dye + "_terracotta")
    done(b, None)


@kind("broken_columns", ("plains", "forest", "desert", "savanna", "beach", "jungle", "badlands", "swamp", "cherry", "lush_caves", "end", "mountains", "birch_forest"))
def broken_columns(b: Build) -> None:
    """What the ages have left of a temple."""
    st = b.style
    stone, shaft = b.rng.choice((("smooth_quartz", "quartz_pillar[axis=y]"), ("polished_diorite", "quartz_pillar[axis=y]"), ("polished_andesite", "polished_andesite"), ("calcite", "quartz_pillar[axis=y]")))
    nx, nz, gap = b.pick(2, 3, 4), b.pick(2, 3, 4), b.pick(4, 5, 6)
    h, w, d = b.pick(6, 8, 11), (nx - 1) * gap, (nz - 1) * gap
    for x in range(-1, w + 2):
        for z in range(-1, d + 2):
            b.set(x, 0, z, B.full(stone) if b.chance(.75) else st.ground if st.ground not in B.FALLING else "stone")
    whole = {(0, 0), (1, 0)}
    for i in range(nx):
        for j in range(nz):
            x, z = i * gap, j * gap
            if 0 < i < nx - 1 and 0 < j < nz - 1:
                continue
            top = h if (i, j) in whole else b.rng.randint(1, h - 1)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    b.set(x + dx, 1, z + dz, B.full(stone) if not (dx and dz) else b.slab("quartz_block"))
            b.fill(x, 2, z, x, max(2, top), z, shaft)
            if top == h:
                b.fill(x - 1, h + 1, z - 1, x + 1, h + 1, z + 1, B.full(stone))
            elif top < h - 2 and b.chance(.7):     # the rest lies beside
                n = min(h - top, 5)
                for t in range(n):
                    zz = z + 2 + t
                    if b.empty(x + 1, 1, zz) and zz <= d + 5:
                        b.set(x + 1, 1, zz, "quartz_pillar[axis=z]" if "quartz" in shaft else shaft)
    b.fill(-1, h + 2, -1, gap + 1, h + 2, 1, B.full(stone))
    for x in range(-1, gap + 2):
        b.set(x, h + 3, 0, B.full(stone)) if b.chance(.7) else None
    b.barrel(w // 2, 1, d // 2, "up", "simple_dungeon"), b.set(w // 2 + 1, 1, d // 2, "decorated_pot[facing=south]")
    done(b)


@kind("sword_in_stone", ALL)
def sword_in_stone(b: Build) -> None:
    """A blade that only the right one can pull out."""
    from .shapes import rock
    f, st = Mould(b, .7, 1, 1.5), b.style
    stone = [p for p in rock(b) if p[0] not in B.FALLING]
    f.ball(0, 0, 0, 5, 3.6, 4.2, stone), f.ball(-3, 0, 2, 3, 2.2, 2.6, stone), f.ball(3.4, 0, -2, 2.6, 2, 2.4, stone)
    gem, metal = b.rng.choice(("redstone_block", "emerald_block", "lapis_block", "diamond_block")), "iron_block"
    f.box(-1, 3, 0, 1, 11, 0, metal), f.box(0, 3, 0, 0, 11, 0, "smooth_quartz")
    f.box(-4, 12, 0, 4, 12, 0, "gold_block"), f.dot(0, 12, 0, gem), f.box(4, 11, 0, 4, 11, 0, "gold_block", twin=True)
    f.box(0, 13, 0, 0, 16, 0, "brown_wool"), f.box(0, 14, 0, 0, 14, 0, "gold_block"), f.box(0, 17, 0, 0, 17, 0, gem)
    n = b.pick(4, 6, 8)
    for i in range(n):                     # a ring of lights
        a = i * 6.283 / n
        x, z = round(math.cos(a) * 7.4 * f.k), round(math.sin(a) * 7.4 * f.k)
        b.set(x, 0, z, B.full(st.stone)), b.fill(x, 1, z, x, b.pick(1, 2, 3), z, "stone_brick_wall"), b.lamp(x, b.pick(2, 3, 4), z)
    done(b)


@kind("stone_head", tuple(k for k in LAND if k not in ("snowy",)) + (*CAVES, *END))
def stone_head(b: Build) -> None:
    """Long faces of stone that look out to the sea."""
    stone = b.rng.choice(((("tuff", 5), ("andesite", 1)), (("andesite", 4), ("stone", 2)), (("polished_tuff", 1), ("tuff", 3)), (("cobblestone", 1), ("mossy_cobblestone", 1), ("andesite", 3))))
    n = b.pick(1, 2, 3)
    for i in range(n):
        k = b.pick(.9, 1, 1.25) * (1 if i == 0 else b.rng.uniform(.6, .85))
        ox, oz = (0, 0) if i == 0 else (round((i * 2 - 3) * b.pick(6, 8, 9)), b.rng.randint(-2, 3))
        S = lambda v: round(v * k)  # noqa: E731
        for y in range(0, S(13) + 1):
            t = y / S(13)
            w, d = S(2.8 if t < .8 else 3), S(2.4)
            b.fill(ox - w, y, oz - d, ox + w, y, oz + d, stone)
            if .05 < t < .3:
                b.fill(ox - S(1.6), y, oz + d + 1, ox + S(1.6), y, oz + d + 1, stone)    # the chin
        y = S(9)
        for s in (-1, 1):
            b.fill(ox + s * S(1.6), y - S(1), oz + S(2.4), ox + s * S(2), y, oz + S(2.4), "air" if k > .7 else "polished_blackstone")
            b.fill(ox + s * (S(2.8) + 1), S(5), oz, ox + s * (S(2.8) + 1), S(9), oz, stone)                       # ears
        b.fill(ox, S(5), oz + S(2.4) + 1, ox, y, oz + S(2.4) + 1, stone), b.fill(ox - S(.8), S(5), oz + S(2.4) + 1, ox + S(.8), S(5), oz + S(2.4) + 1, stone), b.set(ox, S(5), oz + S(2.4) + 2, "tuff")
        b.fill(ox - S(2.8), y + 1, oz + S(2.4) + 1, ox + S(2.8), y + 1 + (k > 1), oz + S(2.4) + 1, stone), b.fill(ox - S(1.4), S(3), oz + S(2.4) + 1, ox + S(1.4), S(3), oz + S(2.4) + 1, "polished_tuff"), b.set(ox, S(3), oz + S(2.4) + 1, "polished_blackstone")
        if b.chance(.35):
            top = S(13)
            b.fill(ox - S(2.4), top + 1, oz - S(2), ox + S(2.4), top + S(2), oz + S(2), "red_terracotta")
    done(b)


@kind("clay_army", ("plains", "desert", "savanna", "badlands", "forest", "mountains", "bamboo_jungle", "cherry", "dripstone", "deep_dark"))
def clay_army(b: Build) -> None:
    """Rows of clay soldiers in trenches, found again after two thousand years."""
    st = b.style
    nx, nz = b.pick(3, 5, 8), b.pick(3, 4, 6)
    w, d = nx * 3, nz * 3
    b.fill(-1, 0, -1, w, 0, d, "coarse_dirt")
    for i in range(nx + 1):
        b.fill(i * 3 - 1, 1, -1, i * 3 - 1, 2, d - 1, (("packed_mud", 4), ("mud_bricks", 1)))
    b.fill(-1, 1, -1, w - 1, 4, -1, (("packed_mud", 3), ("mud_bricks", 2)))
    for i in range(nx):
        for j in range(nz):
            x, z = i * 3, j * 3 + 1
            if b.chance(.12):
                b.set(x, 1, z, "decorated_pot[facing=south]"), b.set(x + 1, 1, z, B.slab("mud_bricks"))
                continue
            c = b.rng.choice(("terracotta", "terracotta", "light_gray_terracotta", "brown_terracotta", "white_terracotta"))
            x += b.rng.randint(0, 1)
            b.fill(x, 1, z, x, 2, z, c), b.set(x, 3, z, "skeleton_skull[rotation=0]" if b.chance(.08) else c)
            b.set(x, 2, z, b.rng.choice(("gray_terracotta", "cyan_terracotta", "brown_terracotta", c)))
            if b.chance(.4):
                xx = x + 1 if x % 3 == 0 else x - 1
                b.fill(xx, 1, z, xx, 4, z, "spruce_fence")
    b.chest(0, 1, 0, "south", "desert_pyramid" if st.family == "desert" else "simple_dungeon")
    for x in (-1, w - 1):
        b.lamp(x, 3, d - 1)
    b.fill(-1, 0, d + 1, w, 0, d + 1, st.path if st.path not in B.FALLING else "coarse_dirt")
    done(b, (w // 2, d + 2))


@kind("war_trophy", (*DARK, "end"))
def war_trophy(b: Build) -> None:
    """Shields, spears and banners of the defeated around a pillar."""
    st = b.style
    r, h = b.pick(2, 3, 4), b.pick(7, 10, 15)
    y0 = plinth(b, r, st.stone, b.pick(1, 2, 3))
    b.fill(0, y0, 0, 0, y0 + h, 0, B.full(st.accent) if B.full(st.accent) not in B.FALLING else "stone_bricks")
    metals, dyes = ("iron_block", "gold_block", "waxed_copper_block"), b.rng.sample(DYES, 4)
    for lvl in range(b.pick(1, 2, 3)):     # shields all around, spears between
        y = y0 + 1 + lvl * 4
        for i, (way, (dx, _, dz)) in enumerate(B.SIDES.items()):
            c = dyes[(i + lvl) % 4]
            for s in (-1, 0, 1):
                for v in (0, 1, 2):
                    b.set(dx + s * dz, y + v, dz + s * dx, "gold_block" if s == 0 and v == 1 else c + "_terracotta")
            px, pz = dx + dz, dz + dx
            line(b, (px, y, pz) if px and pz else (dx, y, dz), (dx * (r + 1) + dz * 2, y + 4, dz * (r + 1) + dx * 2), "stripped_spruce_log[axis=y]")
    top = y0 + h
    b.fill(-1, top - 1, 0, 1, top - 1, 0, metals[0]), b.fill(-1, top + 1, -1, 1, top + 2, 1, b.rng.choice(metals)), b.set(0, top + 3, 0, "red_wool"), b.set(-1, top + 1, 1, "polished_blackstone"), b.set(1, top + 1, 1, "polished_blackstone")
    for x in (-r, r):
        for z in (-r, r):
            c = b.rng.choice(dyes)
            b.fill(x, y0, z, x, y0 + b.pick(3, 4, 6), z, "spruce_fence"), b.fill(x, y0 + b.pick(2, 3, 4), z + 1, x, y0 + b.pick(3, 4, 6), z + 1, c + "_wool")
    b.barrel(1, y0, r - 1 if r > 2 else 2, "up", "village/village_weaponsmith")
    done(b)


# ---------------------------------------------------------------------------
# dark corners
# ---------------------------------------------------------------------------
@kind("giant_pumpkin", (*GREEN, "snowy", "mountains", "mushroom", "badlands", "soul_valley", "crimson_forest"))
def giant_pumpkin(b: Build) -> None:
    """A carved pumpkin as large as a house, lit from inside; one can walk in through its mouth."""
    r = b.pick(4, 6.4, 9.4)
    h, n = r * .82, 10
    for x in range(-11, 12):
        for z in range(-11, 12):
            a = math.atan2(z, x)
            rib = 1 - .08 * abs(math.sin(a * n / 2)) ** .5 if r > 4 else 1
            for y in range(1, 22):
                d = math.sqrt((x / (r * rib)) ** 2 + (z / (r * rib)) ** 2 + ((y - 1 - h * .9) / h) ** 2)
                if d <= 1.04:
                    b.set(x, y, z, ("orange_terracotta" if abs(math.sin(a * n / 2)) < .3 else "orange_concrete") if d > 1 - 1.3 / r else "air")
    b.disc(0, 0, r * .75, 0, 0, "shroomlight"), b.disc(0, 0, r * .6, 1, 1, "air")
    top = round(1 + h * 1.9)
    line(b, (0, top - 1, 0), (1, top + r * .35, 1), "green_terracotta", max(.6, r * .1))
    faces = {"small": ["y.....y", "yy...yy", ".......", "y.y.y.y", ".yyyyy."],
             "medium": ["yy.....yy", "yyy...yyy", "....y....", ".........", "y..y.y..y", "yyyyyyyyy", ".yy.y.yy."],
             "large": ["..yy.....yy..", ".yyyy...yyyy.", ".yyy.....yyy.", "......y......", ".....yyy.....", ".............", "yy..yy.yy..yy", "yyyyyyyyyyyyy", ".yyyyyyyyyyy.", "...yy.yyy.y.."]}[b.size]
    y1 = b.pick(6, 10, 14)
    for j, row in enumerate(faces):
        for i, c in enumerate(row):
            x, y = i - len(row) // 2, y1 - j
            if c == "y" and y > 0:
                for z in range(round(r * .45), 12):
                    if b.get(x, y, z).name.startswith("orange"):
                        b.set(x, y, z, "air" if y < y1 - len(faces) // 2 else "yellow_stained_glass")
    q = round(r * .5)
    b.fill(0, 1, 1, 0, 2, 12, "air") if b.size != "small" else None
    b.set(0, 0, 0, "shroomlight"), b.chest(0, 1, -q, "south", "simple_dungeon"), b.set(-q + 1, 1, -q + 1, "jack_o_lantern[facing=south]"), b.set(q - 1, 1, -q + 1, "jack_o_lantern[facing=south]")
    done(b)


@kind("giant_skull", (*DARK, "dripstone", "end"))
def giant_skull(b: Build) -> None:
    """The skull of a giant half sunk in the ground."""
    f = Mould(b, .75, 1.1, 1.6)
    glow = b.rng.choice(("soul_fire", "red", "lime", "none"))
    f.ball(0, 7, -1, 5.4, 5, 5.8, "bone_block[axis=y]", hollow=1.6), f.box(-3, 1, 1, 3, 4, 4, "bone_block[axis=y]"), f.box(-2, 1, -1, 2, 5, 3, "air")
    f.box(4, 4, -1, 4, 5, 3, "smooth_quartz", twin=True)
    lamp = {"red": "redstone_block", "lime": "verdant_froglight[axis=z]", "soul_fire": "sea_lantern", "none": "polished_blackstone"}[glow]
    for s in (-1, 1):
        x, y, z = f.at(s * 2.4, 6.4, 0)
        q = b.pick(1, 1, 2)
        zf = max(p[2] for p, c in b.cells.items() if p[0] == x and p[1] == y and c != B.AIR)
        for dx in range(-q, q + 1):
            for dy in range(-q, q + 1):
                if abs(dx) + abs(dy) < 2 * q or q == 1:
                    b.fill(x + dx, y + dy, zf - 1, x + dx, y + dy, zf + 2, "air"), b.set(x + dx, y + dy, zf - 2, "polished_blackstone")
        b.set(x, y, zf - 2, lamp)
    x, y, z = f.at(0, 4.4, 4)
    b.fill(0, y, z - 1, 0, y + 1, z + 2, "air")
    f.box(-3, 2, 4, 3, 3, 4, "smooth_quartz")
    for x in range(-round(3 * f.k), round(3 * f.k) + 1):
        if x % 2:
            b.fill(x, f.at(0, 2, 0)[1], f.at(0, 0, 4)[2], x, f.at(0, 3, 0)[1], f.at(0, 0, 4)[2], "polished_blackstone")
    f.box(-3, 0, -2, 3, 0, 3, "bone_block[axis=x]"), b.fill(0, 1, 0, 0, 2, round(6 * f.k), "air")
    for s in (-1, 1):                      # cracks and moss
        f.dot(s * 3, 10, 2, "smooth_quartz")
    b.chest(0, f.at(0, 1, 0)[1], -round(1 * f.k), "south", "simple_dungeon"), b.set(0, f.at(0, 1, 0)[1] - 1, -round(1 * f.k), "bone_block[axis=y]")
    done(b)


@kind("great_coffin", (*DARK, "dripstone"))
def great_coffin(b: Build) -> None:
    """An open coffin of a giant vampire among candles."""
    n, w = b.pick(9, 14, 20), b.pick(2, 3, 5)
    wood, soft = b.rng.choice(("dark_oak_planks", "polished_blackstone_bricks", "crimson_planks")), b.rng.choice(("red", "purple", "white")) + "_wool"
    half = lambda z: round(w * (.62 + .38 * min(1, z / (n * .3)) if z < n * .3 else 1 - .45 * (z - n * .3) / (n * .7)))  # noqa: E731
    h = b.pick(2, 3, 4)
    for z in range(0, n + 1):
        q = half(z)
        for x in range(-q, q + 1):
            edge = abs(x) == q or z in (0, n)
            b.fill(x, 1, z, x, h, z, wood) if edge else (b.set(x, 1, z, soft), b.fill(x, 2, z, x, h, z, "air"))
            b.set(x, h + 1, z, "gold_block" if (abs(x) == q and z % 4 == 0) else b.slab("dark_oak" if "blackstone" not in wood else "polished_blackstone_bricks")) if edge else None
    for z in range(0, n + 1):              # the lid leans on the side
        q = half(z)
        x0 = w + 1
        for t in range(0, 2 * q + 1):
            y = 1 + w - q + t
            x = x0 + 1 + (w * 2 - y) // 4
            b.fill(x, y, z, x, y, z, "gold_block" if (t == q and n * .12 < z < n * .8) or (z == round(n * .3) and abs(t - q) < max(2, w - 1)) else wood)
            b.fill(x, 1, z, x, y - 1, z, wood, keep=True) if y > 1 and t == 0 else None
    b.fill(-1, 1, 1, 1, 2 if h > 2 else 1, 2, "white_wool")
    b.chest(0, 2, n // 2, "south", "simple_dungeon") if b.empty(0, 2, n // 2) else None
    for i in range(b.pick(4, 7, 12)):
        x, z = -w - 2 - b.rng.randint(0, 1), round(i * n / b.pick(4, 7, 12))
        b.set(x, 1, z, sign("red_candle" if b.chance(.5) else "black_candle", candles=b.rng.randint(1, 4), lit=True, waterlogged=False))
    b.fill(-w - 3, 0, -1, w + 3, 0, n + 1, (("polished_blackstone_bricks", 3), ("cracked_polished_blackstone_bricks", 1)))
    done(b)


@kind("spider_web", ("forest", "dark_forest", "pale_garden", "swamp", "taiga", "jungle", "mangrove", "deep_dark", "dripstone", "birch_forest", "crimson_forest", "soul_valley"))
def spider_web(b: Build) -> None:
    """A web between two dead trees, its huge spider and what it has caught."""
    r = b.pick(5, 7, 10)
    cy = r + 2
    for s in (-1, 1):                      # the trees
        x = s * (r + 1)
        line(b, (x, 0, 0), (x + s, cy, 0), "dark_oak_log[axis=y]", b.pick(0, .5, .9)), line(b, (x + s, cy, 0), (x - s, cy + r + 1, 0), "dark_oak_log[axis=y]", b.pick(0, 0, .5))
        line(b, (x + s, cy, 0), (x + 3 * s, cy + 4, 1), "dark_oak_log[axis=x]"), line(b, (x, 1, 0), (x + 2 * s, 0, 2), "dark_oak_log[axis=z]"), line(b, (x - s, cy + r + 1, 0), (0, cy + r + 1, 0), "dark_oak_log[axis=x]")
    for i in range(8):                     # threads
        a = i * 6.283 / 8
        line(b, (0, cy, 0), (math.cos(a) * (r + (i % 4 == 0)), cy + math.sin(a) * r, 0), "white_wool", keep=True)
    for q in range(2, r + 1, b.pick(2, 2, 2)):
        for i in range(8):
            a, c = i * 6.283 / 8, (i + 1) * 6.283 / 8
            line(b, (math.cos(a) * q, cy + math.sin(a) * q, 0), (math.cos(c) * q, cy + math.sin(c) * q, 0), "white_stained_glass" if q % 4 else "white_wool", keep=True)
    k = b.pick(.7, 1, 1.4)                 # the spider
    x, y = round(r * .3), cy + round(r * .25)
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            for dz in range(0, 5):
                if math.sqrt(dx * dx + (dy - 1.6 * k) ** 2 + (dz - 1.6) ** 2) <= 1.7 * k + .3 or math.sqrt(dx * dx + (dy + .9 * k) ** 2 + (dz - 1.4) ** 2) <= 1.1 * k + .3:
                    b.set(x + dx, y + dy, dz, "black_wool")
    b.set(x, y + round(1.6 * k), max(p[2] for p, c in b.cells.items() if p[0] == x and p[1] == y + round(1.6 * k)), "red_concrete")
    zf = max(p[2] for p in b.cells if p[0] == x and p[1] == y - round(1.2 * k))
    b.set(x, y - round(1.2 * k), zf, "redstone_block")
    for s in (-1, 1):
        for i in range(4):
            e = (x + s * (2 + 2.4 * k), y + (i - 1.5) * 2.2 * k + .4)
            line(b, (x + s, y + (i - 1.5) * .8, 1), (*e, 2), "black_concrete"), line(b, (*e, 2), (e[0] + s, e[1] - 1, 1), "black_concrete")
    x = -round(r * .45)                    # a cocoon
    b.fill(x, cy - round(r * .3) - b.pick(1, 2, 3), 1, x, cy - round(r * .3), 1, "white_wool"), b.set(x, cy - round(r * .3), 0, "white_wool")
    b.barrel(-r + 1, 1, 2, "up", "simple_dungeon")
    for _ in range(b.pick(3, 6, 10)):
        b.set(b.rng.randint(-r, r), 1, b.rng.randint(1, 3), "cobweb", keep=True)
    b.fill(-r, 0, 0, r, 0, 3, "coarse_dirt" if b.style.key != "deep_dark" else "deepslate")
    done(b)


@kind("bone_throne", (*DARK, "dripstone", "snowy", "end"))
def bone_throne(b: Build) -> None:
    """The seat of a king of the dead."""
    f = Mould(b, .75, 1.1, 1.6)
    stone, flame = b.rng.choice((("polished_blackstone_bricks", "soul_lantern[hanging=false]"), ("deepslate_bricks", "soul_lantern[hanging=false]"), ("nether_bricks", "lantern[hanging=false]")))
    f.box(-5, 0, -4, 5, 0, 5, stone), f.box(-4, 1, -4, 4, 1, 3, stone), f.box(-3, 2, -4, 3, 2, 1, stone)
    f.box(-2, 3, -3, 2, 4, 0, "bone_block[axis=z]"), f.box(-1, 5, -2, 1, 5, 0, "red_wool"), f.box(-2, 5, -4, 2, 12, -3, "bone_block[axis=y]"), f.box(-1, 6, -3, 1, 10, -3, "red_wool")
    f.box(2, 5, -2, 2, 6, 0, "bone_block[axis=z]", twin=True), f.dot(2, 7, 0, "skeleton_skull[rotation=0]", twin=True)
    for x, h in ((-2, 14), (-1, 13), (0, 16), (1, 13), (2, 14)):
        f.box(x, 12, -4, x, h, -4, "bone_block[axis=y]"), f.on_top(x, -4, "skeleton_skull[rotation=0]" if x % 2 == 0 else "bone_block[axis=y]")
    for s in (-1, 1):                      # ribs on both sides
        for i in range(3):
            f.bar(s * 2, 6 + i * 2, -4, s * (5 + i * .4), 8 + i * 2, -3, "bone_block[axis=x]"), f.bar(s * (5 + i * .4), 8 + i * 2, -3, s * 5, 9 + i * 2.4, -1, "bone_block[axis=y]")
        x, y, z = f.at(s * 4, 2, 2)
        b.fill(x, y, z, x, y + b.pick(0, 1, 2), z, "polished_blackstone_wall"), b.set(x, y + b.pick(1, 2, 3), z, flame)
    x, y, z = f.at(0, 1, 4)
    f.box(-1, 1, 4, 1, 1, 4, b.stair("polished_blackstone_bricks", "north")), f.chest(0, 3, 1, "south", "simple_dungeon")
    done(b)


@kind("raven", (*DARK, "end"))
def raven(b: Build) -> None:
    """A black bird the size of a barn on a stump or a tombstone."""
    f = Mould(b, .72, 1, 1.45)
    wood = b.chance(.5)
    eye = b.rng.choice(("redstone_block", "ochre_froglight[axis=z]", "pearlescent_froglight[axis=z]"))
    if wood:
        f.drum(0, 0, 3, 0, 4, "dark_oak_log[axis=y]"), f.drum(0, 0, 2.2, 4, 4, "stripped_dark_oak_log[axis=y]")
        for t in (0, 1.4, 2.7, 4.2, 5.4):
            f.bar(math.cos(t) * 2.4, 1, math.sin(t) * 2.4, math.cos(t) * 5, 0, math.sin(t) * 5, "dark_oak_log[axis=x]")
    else:
        f.box(-3, 0, -1, 3, 4, 1, (("stone_bricks", 3), ("cracked_stone_bricks", 1), ("mossy_stone_bricks", 1))), f.box(-4, 0, -2, 4, 0, 2, "polished_andesite"), f.box(-1, 2, 1, 1, 2, 1, "polished_blackstone")
    skin = (("black_concrete", 5), ("black_wool", 2), ("polished_blackstone", 1))
    f.box(1, 5, 0, 1, 6, 0, "gray_concrete", twin=True), f.box(1, 5, 1, 1, 5, 2, "gray_concrete", twin=True) if wood else None
    f.ball(0, 9, 0, 2.6, 3, 3.6, skin), f.ball(0, 13, 2, 2, 2, 2, skin), f.bar(0, 13, 4, 0, 12.4, 6.6, "gray_concrete", .6), f.dot(0, 12, 7, "gray_concrete")
    f.eye(1, 13.8, 4, eye), f.ball(2.6, 9, -1, .7, 2.4, 3.6, "black_wool", twin=True), f.sheet([(-1.6, 7.6, -3), (1.6, 7.6, -3), (2, 5, -8), (-2, 5, -8)], "black_concrete")
    x = round(5 * f.k)
    b.set(x, 1, 3, "skeleton_skull[rotation=3]"), b.set(-x, 1, 2, "soul_lantern[hanging=false]"), b.barrel(x, 1, -2, "up", "simple_dungeon")
    done(b)


@kind("cursed_mirror", (*DARK, "end"))
def cursed_mirror(b: Build) -> None:
    """A mirror in a silver frame; the room behind the glass is not quite the same."""
    r, h = b.pick(2, 3, 5), b.pick(7, 10, 15)
    frame = b.rng.choice(("iron_block", "gold_block", "polished_blackstone", "waxed_oxidized_copper"))
    glass = b.rng.choice(("purple", "cyan", "gray", "red"))
    b.fill(-r - 2, 0, -r - 3, r + 2, 0, r + 3, (("polished_blackstone_bricks", 4), ("cracked_polished_blackstone_bricks", 1)))
    b.fill(-r - 1, 1, 0, r + 1, 1, 0, frame)
    for y in range(2, h + 1):
        q = r if y < h - r else round(math.sqrt(max(0, r * r - (y - h + r) ** 2)))
        b.fill(-q, y, 0, q, y, 0, glass + "_stained_glass"), b.set(-q - 1, y, 0, frame), b.set(q + 1, y, 0, frame)
        b.fill(-q - 1, y, 0, -q - 1, y, 0, frame)
    for x in range(-r - 1, r + 2):
        tops = [y for y in range(2, h + 2) if not b.empty(x, y, 0)]
        b.fill(x, max(tops) + 1, 0, x, max(tops) + 1, 0, frame)
    b.set(0, h + 3, 0, "wither_skeleton_skull[rotation=0]") if not b.empty(0, h + 2, 0) else b.set(0, h + 2, 0, frame)
    for side, dye, light, flower in ((1, "red", "candle", "potted_red_tulip"), (-1, "black", "soul", "potted_wither_rose")):
        z = side * (r + 1)                 # the same furniture on both sides, whole and dead
        b.set(-r, 1, z, flower), b.set(r, 1, z, "white_candle[candles=3,lit=true]" if light == "candle" else "soul_lantern[hanging=false]")
        b.set(0, 1, z, b.stair("crimson" if side > 0 else "polished_blackstone", "south" if side > 0 else "north"))
        for x in range(-1, 2):
            b.set(x, 0, side * r, dye + "_wool"), b.set(x, 0, side, dye + "_wool")
    b.set(-1, 1, -r - 2, "skeleton_skull[rotation=8]"), b.chest(1, 1, -r - 2, "south", "simple_dungeon"), b.set(-r - 2, 1, -r, "cobweb")
    done(b)


# ---------------------------------------------------------------------------
# things of tomorrow
# ---------------------------------------------------------------------------
@kind("robot_statue", ALL)
def robot_statue(b: Build) -> None:
    """A friendly robot that waves."""
    f = Mould(b, .7, 1, 1.45)
    a = b.rng.choice(("white", "light_blue", "orange", "yellow", "lime", "red"))
    body, joint = a + "_concrete", "gray_concrete"
    glow = b.rng.choice(("sea_lantern", "pearlescent_froglight[axis=z]", "verdant_froglight[axis=z]"))
    f.box(1, 0, -1, 3, 1, 2, joint, twin=True), f.box(2, 2, 0, 2, 4, 0, "iron_block", twin=True)
    f.box(-3, 5, -2, 3, 11, 2, body), f.box(-2, 7, 2, 2, 10, 2, "polished_blackstone"), f.box(-1, 8, 2, 1, 8, 2, glow), f.dot(-1, 9, 2, "redstone_block"), f.dot(1, 9, 2, "lime_concrete")
    f.box(-1, 12, 0, 1, 12, 0, "iron_block"), f.box(-3, 13, -2, 3, 17, 2, body), f.box(-2, 14, 2, 2, 16, 2, "polished_blackstone"), f.dot(1, 15, 2, glow, twin=True), f.box(0, 18, 0, 0, 19, 0, "iron_block"), f.box(0, 20, 0, 0, 20, 0, glow), f.box(4, 14, -1, 4, 15, 1, joint, twin=True)
    f.box(4, 9, 0, 4, 10, 0, joint, twin=True), f.box(5, 5, -1, 5, 10, 1, body), f.box(5, 4, 0, 5, 4, 0, "iron_block")
    f.box(-5, 9, -1, -5, 11, 1, body), f.bar(-5, 11, 0, -7, 16, 0, body, .8), f.box(-8, 17, 0, -7, 18, 0, "iron_block")
    f.box(-1, 5, -3, 1, 10, -3, joint)
    done(b)


@kind("satellite_dish", (*LAND, *END))
def satellite_dish(b: Build) -> None:
    """A dish that listens to the stars."""
    r, h = b.pick(5, 7, 10), b.pick(4, 6, 8)
    a = b.rng.choice(("red", "orange", "blue"))
    b.disc(0, 0, r * .55, 0, 1, "smooth_stone"), b.disc(0, 0, r * .35, 2, h, "white_concrete"), b.disc(0, 0, r * .35, h // 2 + 1, h // 2 + 1, a + "_concrete")
    lean = b.rng.uniform(.5, .9)
    ax = (0, math.cos(lean), math.sin(lean))                     # where it looks
    c = (0, h + 1 + r * .15, 0)
    n = r + 3
    for x in range(-n, n + 1):
        for y in range(-n, n + 1):
            for z in range(-n, n + 1):
                along = y * ax[1] + z * ax[2]
                far = math.sqrt(max(0, x * x + y * y + z * z - along * along))
                bowl = far * far / (r * 2.1)
                if far <= r + .3 and bowl - .1 <= along < bowl + 1.05:
                    b.set(x, round(c[1]) + y + 1, z, a + "_concrete" if far > r - .8 else "white_concrete")
    y0 = round(c[1]) + 1
    b.fill(-1, h, -1, 1, y0, 1, "gray_concrete", keep=True)
    f = r * .62
    tip = (0, y0 + ax[1] * f, ax[2] * f)
    for t in (0, 2.09, 4.19):              # what holds the receiver
        u = (math.cos(t), -math.sin(t) * ax[2], math.sin(t) * ax[1])
        q = r * .8
        base = tuple((0, y0, 0)[i] + u[i] * q + ax[i] * q * q / (r * 2.1) for i in range(3))
        line(b, base, tip, "iron_block", keep=True)
    b.set(*(round(v) for v in tip), "redstone_block"), line(b, (0, y0, 0), tip, "iron_block", keep=True)
    x = round(r * .55) + 2                 # a cabinet with a lever
    b.fill(x, 1, 2, x + 1, 2, 2, "light_gray_concrete"), b.set(x, 2, 3, "lever[face=wall,facing=south,powered=false]"), b.barrel(x + 1, 1, 3, "up", "village/village_cartographer"), b.set(x + 1, 3, 2, "lightning_rod[facing=up]")
    done(b)


@kind("planet_model", ALL)
def planet_model(b: Build) -> None:
    """The sun and its planets on arms, as in an observatory."""
    r, h = b.pick(7, 10, 14), b.pick(5, 7, 9)
    metal = b.rng.choice(("gold_block", "waxed_copper_block", "iron_block"))
    b.disc(0, 0, r * .4, 0, 1, "polished_deepslate"), b.disc(0, 0, r * .25, 2, 2, metal), b.fill(0, 3, 0, 0, h, 0, metal)
    q = b.pick(1.6, 2.4, 3.4)
    cy = h + round(q)
    for x in range(-5, 6):
        for y in range(-5, 6):
            for z in range(-5, 6):
                if math.sqrt(x * x + y * y + z * z) <= q + .2:
                    b.set(x, cy + y, z, "ochre_froglight[axis=y]" if b.chance(.7) else "shroomlight")
    skins = [("light_gray_terracotta", "brown_terracotta"), ("orange_terracotta", "yellow_terracotta"), ("blue_concrete", "green_concrete"), ("red_terracotta", "orange_terracotta"), ("light_blue_concrete", "white_concrete"), ("purple_concrete", "magenta_concrete")]
    many = b.pick(3, 4, 6)
    for i, skin in enumerate(b.rng.sample(skins, many)):
        far = q + 2 + (r - q - 2.4) * (i + 1) / many
        a = i * 2.4 + b.rng.uniform(-.3, .3)
        p = b.rng.choice((.6, 1, 1.4)) * b.pick(.8, 1, 1.35)
        x, z, y = round(math.cos(a) * far), round(math.sin(a) * far), 3 + (i * 2) % max(2, h - 2)
        line(b, (0, y, 0), (x, y, z), metal), b.fill(x, y, z, x, y + 1, z, metal)
        top = y + 1 + round(p)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                for dz in range(-3, 4):
                    if math.sqrt(dx * dx + dy * dy + dz * dz) <= p + .3:
                        b.set(x + dx, top + dy, z + dz, skin[b.chance(.35)])
        if i == many - 1:                  # rings
            b.disc(x, z, p + 1.4, top, top, "smooth_quartz", inner=p + .4)
    b.barrel(round(r * .4) + 1, 1, 0, "up", "village/village_cartographer")
    done(b)


@kind("neon_sign", (*LAND, *END))
def neon_sign(b: Build) -> None:
    """A sign of light on two posts: an arrow, a heart, a burger, a cat."""
    pics = {"arrow": ["....oo...", "....ooo..", "oooooooo.", "ooooooooo", "oooooooo.", "....ooo..", "....oo..."],
            "heart": [".oo...oo.", "oooo.oooo", "ooooooooo", "ooowwwooo", ".ooooooo.", "..ooooo..", "...ooo...", "....o...."],
            "burger": ["..yyyyy..", ".yywywyy.", "yyyyyyyyy", "ggggggggg", "bbbbbbbbb", ".rrrrrrr.", "yyyyyyyyy", ".yyyyyyy."],
            "cat": ["m.......m", "mm.....mm", "mmmmmmmmm", "mlmmmmmlm", "mmmmwmmmm", "mwmwwwmwm", ".mmmmmmm.", "..mmmmm.."],
            "cup": [".w..w..w.", "..w..w...", ".........", "bbbbbbb..", "bbbbbbbbb", "bbbbbbb.b", "bbbbbbbbb", ".bbbbb...", "lllllllll"],
            "star": ["....y....", "....y....", "...yyy...", "yyyyyyyyy", ".yyyyyyy.", "..yyyyy..", ".yyy.yyy.", ".yy...yy."]}
    k = b.pick(1, 1, 2)
    colour = {"o": b.rng.choice(("magenta", "orange", "red", "lime")), "y": "yellow", "g": "lime", "b": "brown", "r": "red", "m": "purple", "l": "light_blue", "w": "white"}
    pic = pics[b.rng.choice(list(pics))]
    w, h, y0 = len(pic[0]) * k, len(pic) * k, b.pick(3, 6, 7)
    b.fill(-1, y0 - 1, -1, w, y0 + h, -1, "black_concrete")
    for j, row in enumerate(reversed(pic)):
        for i, c in enumerate(row):
            if c in colour:
                b.fill(i * k, y0 + j * k, -1, i * k + k - 1, y0 + j * k + k - 1, -1, "sea_lantern"), b.fill(i * k, y0 + j * k, 0, i * k + k - 1, y0 + j * k + k - 1, 0, colour[c] + "_stained_glass")
    glow = b.rng.choice(("pearlescent", "verdant", "ochre")) + "_froglight[axis=x]"
    b.fill(-1, y0 + h, 0, w, y0 + h, 0, glow), b.fill(-1, y0 - 1, 0, w, y0 - 1, 0, glow), b.fill(-1, y0 - 1, 0, -1, y0 + h, 0, glow), b.fill(w, y0 - 1, 0, w, y0 + h, 0, glow)
    for x in (1, w - 2):
        b.fill(x, 1, -1, x, y0 - 2, -1, "iron_block"), b.fill(x - 1, 0, -2, x + 1, 1, 0, "smooth_stone")
    b.set(w // 2, 1, 1, "barrel[facing=up]"), b.fill(w // 2 - 2, 1, 1, w // 2 - 1, 1, 1, b.slab("smooth_stone"))
    done(b)


@kind("charging_station", (*LAND, *END))
def charging_station(b: Build) -> None:
    """Columns that feed cars with sunlight, under a roof of cells."""
    n = b.pick(1, 2, 4)
    a = b.rng.choice(("lime", "light_blue", "orange", "white"))
    w = n * 5
    b.fill(0, 0, 0, w, 0, 9, "gray_concrete")
    for i in range(n + 1):
        b.fill(i * 5, 0, 2, i * 5, 0, 9, "white_concrete")
    b.fill(0, 0, 0, w, 0, 1, "smooth_stone")
    for i in range(n):
        x = i * 5 + 2
        b.fill(x, 1, 1, x + 1, 3, 1, "white_concrete"), b.fill(x, 4, 1, x + 1, 4, 1, a + "_concrete"), b.set(x, 3, 1, "sea_lantern"), b.set(x + 1, 2, 2, "lever[face=wall,facing=south,powered=false]"), b.set(x, 2, 2, "tripwire_hook[facing=south]")
        if i % 3 != 1:                     # a car that charges
            c = b.rng.choice(DYES) + "_concrete"
            b.fill(x - 1 + 0, 1, 4, x + 1, 1, 8, "black_concrete"), b.fill(x - 1, 1, 5, x + 1, 1, 7, "gray_concrete"), b.fill(x - 1, 2, 4, x + 1, 2, 8, c), b.fill(x - 1, 3, 5, x + 1, 3, 7, "light_blue_stained_glass"), b.fill(x, 3, 5, x, 3, 7, c), b.set(x - 1, 2, 4, "pearlescent_froglight[axis=z]"), b.set(x + 1, 2, 4, "pearlescent_froglight[axis=z]")
    for x in range(0, w + 1, 5):
        b.fill(x, 1, 0, x, 6, 0, "iron_block"), line(b, (x, 6, 0), (x, 7, 5), "iron_block")
    for z in range(-1, 7):
        y = 6 + (z + 2) // 4 + 1
        b.fill(-1, y, z, w + 1, y, z, "white_concrete")
        for x in range(0, w + 1):
            b.set(x, y + 1, z, "daylight_detector[inverted=false,power=0]") if x % 5 and z % 4 != 3 else None
    b.barrel(0, 1, 1, "up", "village/village_toolsmith"), b.set(w, 1, 1, "potted_bamboo")
    done(b)


@kind("laser_fountain", (*LAND, "lush_caves", *END))
def laser_fountain(b: Build) -> None:
    """Beams of coloured light above still water."""
    r, h = b.pick(5, 7, 11), b.pick(7, 11, 18)
    dyes = b.rng.sample(("magenta", "light_blue", "lime", "orange", "purple", "yellow", "red"), 3)
    b.disc(0, 0, r, 0, 0, "polished_blackstone"), b.disc(0, 0, r, 1, 1, "smooth_quartz", inner=r - .9), b.disc(0, 0, r - 1, 1, 1, "water"), b.disc(0, 0, 1, 1, 2, "smooth_quartz"), b.set(0, 3, 0, "sea_lantern")
    many = b.pick(4, 6, 8)
    for i in range(many):
        a = i * 6.283 / many
        x, z = round(math.cos(a) * (r - 2)), round(math.sin(a) * (r - 2))
        b.set(x, 1, z, "sea_lantern")
        for t in range(1, h):              # arcs that meet in the middle
            u = t / h
            q = (r - 2) * (1 - u ** 1.6)
            line(b, (math.cos(a) * (r - 2) * (1 - ((t - 1) / h) ** 1.6), 1 + (t - 1) * .8, math.sin(a) * (r - 2) * (1 - ((t - 1) / h) ** 1.6)), (math.cos(a) * q, 1 + t * .8, math.sin(a) * q), dyes[i % 2] + "_stained_glass", keep=True)
    b.fill(0, 4, 0, 0, round(h * .8) + 3, 0, dyes[2] + "_stained_glass", keep=True), b.set(0, round(h * .8) + 4, 0, "end_rod[facing=up]")
    for i in range(4):
        a = i * 1.571 + .785
        x, z = round(math.cos(a) * (r + 2)), round(math.sin(a) * (r + 2))
        b.set(x, 1, z, b.stair("smooth_quartz", "north" if z < 0 else "south"))
    done(b)


@kind("dna_helix", ALL)
def dna_helix(b: Build) -> None:
    """The ladder of life, twisted, with a coloured pair on every rung."""
    r, h = b.pick(2, 3, 5), b.pick(12, 18, 27)
    a, c = b.rng.choice((("white_concrete", "light_blue_concrete"), ("smooth_quartz", "purple_concrete"), ("white_concrete", "lime_concrete"), ("orange_concrete", "white_concrete")))
    b.disc(0, 0, r + 2, 0, 0, "polished_deepslate"), b.disc(0, 0, r + 1, 1, 1, "smooth_stone"), b.disc(0, 0, r - .6, 1, 1, "sea_lantern")
    pairs = (("red_concrete", "yellow_concrete"), ("green_concrete", "blue_concrete"))
    old = None
    for i in range((h - 1) * 3 + 1):
        y = 2 + i / 3
        t = y * 6.283 / b.pick(12, 14, 18)
        p = (math.cos(t) * r, y, math.sin(t) * r)
        if old:
            line(b, old, p, a), line(b, (-old[0], old[1], -old[2]), (-p[0], y, -p[2]), c)
        if i % 9 == 4:
            one, two = b.rng.sample(b.rng.choice(pairs), 2)
            line(b, (0, y, 0), (p[0] * .8, y, p[2] * .8), one, keep=True), line(b, (0, y, 0), (-p[0] * .8, y, -p[2] * .8), two, keep=True)
        old = p
    b.barrel(r + 1, 2, 0, "up", "village/village_temple") if b.empty(r + 1, 2, 0) else None
    done(b)


@kind("arcade_machine", (*LAND, *END))
def arcade_machine(b: Build) -> None:
    """A game machine as tall as a house; its joystick is a lever and its buttons can be pressed."""
    k = b.pick(1, 2, 3)
    a = b.rng.choice(("purple", "blue", "red", "black", "orange"))
    body, trim = a + "_concrete", b.rng.choice(("yellow", "lime", "light_blue", "magenta")) + "_concrete"
    games = [["..g.g..", ".ggggg.", "gg.g.gg", "ggggggg", "g.ggg.g", ".......", "...w..."], ["rr.....", "rr..b..", ".....b.", "yy..bb.", "yy.gg..", "ryygg.p", "rrbbppp"],
             [".yyy...", "yyyy.w.", "yyy.w.w", "yyyy...", ".yyy..r", "......r", "bbbbbbb"]]
    pic = b.rng.choice(games)
    w = 7 * k if k < 3 else 14
    s = w // 7
    d, y1 = b.pick(4, 6, 8), b.pick(4, 6, 9)
    b.fill(-1, 1, 0, w, y1, d, body), b.fill(-1, 1, 0, w, y1 + 7 * s + b.pick(3, 4, 5), d // 2, body)
    top = y1 + 7 * s + b.pick(3, 4, 5)
    b.fill(0, y1 + 1, d // 2, w - 1, y1 + 7 * s, d // 2, "black_concrete")
    lay_ = {"g": "lime", "r": "red", "b": "blue", "y": "yellow", "p": "purple", "w": "white"}
    for j, row in enumerate(reversed(pic)):
        for i, c in enumerate(row):
            if c in lay_:
                b.fill(i * s, y1 + 1 + j * s, d // 2, i * s + s - 1, y1 + s + j * s, d // 2, lay_[c] + "_concrete")
    for x in (-1, w):
        for z in range(d // 2, d + 1):
            b.fill(x, 1, z, x, y1 + max(1, (d - z) * 2), z, trim)
        b.fill(x, y1, d // 2, x, top, d // 2 + 1, trim)
    b.fill(-1, top - b.pick(1, 2, 3), d // 2 + 1, w, top, d // 2 + 1, "ochre_froglight[axis=x]" if a != "orange" else "pearlescent_froglight[axis=x]"), b.fill(-1, top, d // 2 + 1, w, top, d // 2 + 1, trim)
    b.fill(0, y1, d // 2 + 1, w - 1, y1, d, "polished_blackstone")
    b.set(w // 4, y1 + 1, d - 1, "lever[face=floor,facing=north,powered=false]")
    for i, c in enumerate(("red", "yellow", "lime", "blue")[:b.pick(2, 3, 4)]):
        x = w - 2 - i * (1 if k == 1 else 2)
        b.set(x, y1, d - 1, c + "_concrete"), b.set(x, y1 + 1, d - 1, "stone_button[face=floor,facing=north,powered=false]")
    m = w // 2                             # the slot for coins; a gift behind
    b.fill(m - 1, 1, d, m + 1, 2 + (k > 1), d, "iron_block"), b.barrel(m, 1, d, "south", "village/village_weaponsmith"), b.set(m, 2, d, "redstone_block")
    b.fill(0, 0, -1, w - 1, 0, d + 1, "polished_deepslate")
    if y1 > 3:                             # a stair up to the buttons
        for i in range(y1 - 2):
            z = d + 1 + (y1 - 3 - i)
            for x in range(w - 2 if w > 7 else w - 2, w):
                b.set(x, 1 + i, z, b.stair("smooth_quartz", "north")), b.fill(x, 0, z, x, i, z, "smooth_quartz") if i else None
    done(b)
