"""Vehicles of other times and worlds: coaches, sails, magic beasts, steam and stars."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .mould import Mould
from .parts import surroundings
from .places import END, GREEN, LAND, NETHER
from .shapes import line, sign
from .vehicles import DYES, ROADS, SEA, car, flags, hull, paint, seat

OPEN = tuple(k for k in LAND if k not in ("mangrove", "swamp"))
MAGIC = (*GREEN, "snowy", "mountains", "mushroom", "lush_caves")
STARS = (*ROADS, "snowy", *END)
TILES = ("smooth_stone", "gray_concrete", "polished_andesite")


def done(b: Build) -> None:
    b.entry = None
    surroundings(b, 2)


def pad(b: Build, margin: int = 1, edge: str = "yellow_concrete", floor: str = "gray_concrete") -> None:
    """A landing place below what stands here."""
    x0, _, z0, x1, _, z1 = b.bounds()
    mx, mz = (max(0, min(margin, (31 - (hi - lo)) // 2)) for lo, hi in ((x0, x1), (z0, z1)))
    for x in range(x0 - mx, x1 + mx + 1):
        for z in range(z0 - mz, z1 + mz + 1):
            side = x in (x0 - mx, x1 + mx) or z in (z0 - mz, z1 + mz)
            b.set(x, 0, z, edge if side and (x + z) % 4 < 2 else floor)


# ---------------------------------------------------------------------------
# roads
# ---------------------------------------------------------------------------
@kind("tram", ROADS)
def tram(b: Build) -> None:
    """An old or a new tram on its track, below the wire."""
    a, stripe = b.rng.choice((("red", "white"), ("yellow", "blue"), ("green", "white"), ("blue", "white"), ("orange", "gray")))
    n, w, h = b.pick(11, 17, 26), b.pick(2, 2, 3), b.pick(4, 4, 5)
    for x in range(-w - 2, w + 3):
        for z in range(-2, n + 3):
            b.set(x, 0, z, "polished_deepslate" if abs(x) == w - 1 else b.mix((("cobblestone", 3), ("andesite", 1))) if abs(x) < w + 1 else "smooth_stone")
    b.fill(-w, 2, 0, w, 2, n, "gray_concrete"), b.fill(-w + 1, 1, 0, w - 1, 1, n, "air")
    for z in (2, 3, n - 3, n - 2):
        for x in (-w + 1, w - 1):
            b.set(x, 1, z, "polished_deepslate")
    b.fill(-w, 3, 0, w, 2 + h, n, a + "_concrete"), b.fill(-w + 1, 3, 1, w - 1, 1 + h, n - 1, "air"), b.fill(-w, 3 + h, 1, w, 3 + h, n - 1, stripe + "_concrete")
    for z in range(1, n):
        for x in (-w, w):
            b.set(x, 3, z, stripe + "_concrete") if z % 4 else None
            if z % 4:
                b.fill(x, 4, z, x, 1 + h, z, "light_blue_stained_glass")
    for z in (0, n):
        b.fill(-w + 1, 4, z, w - 1, 1 + h, z, "light_blue_stained_glass"), b.set(0, 3, z, "pearlescent_froglight[axis=z]")
    for z in (3, n - 5) if n > 12 else (5,):
        for x in (-w, w):
            b.fill(x, 3, z, x, 4, z, "air"), b.set(x + (1 if x > 0 else -1), 1, z, b.slab("stone_bricks", "top"))
            for half, dy in (("lower", 0), ("upper", 1)):
                b.set(x, 3 + dy, z, sign("iron_door", facing="east" if x < 0 else "west", half=half, hinge="left", open=True))
    for z in range(2, n - 1, 2):
        for x in (-w + 1, w - 1):
            b.set(x, 3, z, b.stair("birch", "north")) if b.empty(x, 3, z) and z not in (3, n - 5) else None
    b.set(0, 3, n - 1, "lever[face=wall,facing=north,powered=false]"), b.set(0, 1 + h, n // 2, "lantern[hanging=true]")
    y = 7 + h                              # the wire
    for z in (-1, n + 1):
        b.fill(-w - 2, 1, z, -w - 2, y, z, "iron_block"), b.fill(-w - 1, y, z, 0, y, z, "iron_bars")
    b.fill(0, y - 1, -1, 0, y - 1, n + 1, "chain[axis=z]"), b.fill(0, 4 + h, n // 2, 0, y - 2, n // 2, "iron_bars")
    flags(b, n)


@kind("limousine", ROADS)
def limousine(b: Build) -> None:
    """A very long car with a bar inside."""
    a = b.rng.choice(("black", "white", "gray", "pink", "purple"))
    m = car(b, a + "_concrete", "yellow_concrete" if a != "white" else "light_gray_concrete", n=b.pick(15, 20, 27), high=b.pick(2, 3, 3), w=b.pick(2, 2, 3), cabin=(.14, .8), rows=1, glass="gray_stained_glass")
    y, w = m["y0"] + 1, m["w"] - 1
    for z in range(m["c0"] + 1, m["c1"] - 5):
        b.set(-w, y, z, b.stair("dark_oak", "west"))
        if z % 3 == 0:
            b.set(w, y, z, "barrel[facing=up]"), b.set(w, y + 1, z, b.rng.choice(("cake[bites=0]", "potted_red_tulip", "candle[candles=3,lit=true]")))
    b.chest(0, y, m["c0"] + 1, "south", "village/village_cartographer")
    for s in (-1, 1):
        b.set(s * m["w"], m["deck"], m["n"] - 1, "red_wool")
    flags(b, m["n"])


@kind("snowplough", (*ROADS, "snowy"))
def snowplough(b: Build) -> None:
    """A lorry with a blade in front and a hopper of grit."""
    a = b.rng.choice(("orange", "yellow", "red"))
    m = car(b, a + "_concrete", "black_concrete", n=b.pick(9, 13, 18), cabin=(.58, .95), high=b.pick(3, 3, 4), w=b.pick(2, 2, 3), hood=2, r=b.pick(1, 1, 2))
    w, n, y = m["w"], m["n"], m["deck"]
    b.fill(-w, y, 1, w, y + 2, m["c0"] - 1, a + "_concrete"), b.fill(-w + 1, y, 2, w - 1, y + 2, m["c0"] - 2, "gravel"), b.fill(-w + 1, y, 2, w - 1, y, m["c0"] - 2, "stone")
    b.set(-w, m["top"] + 1, m["c1"] - 1, "ochre_froglight[axis=y]"), b.set(w, m["top"] + 1, m["c1"] - 1, "ochre_froglight[axis=y]")
    b.fill(-1, 2, n + 1, 1, 2, n + 1, "iron_block")
    for x in range(-w - 2, w + 3):         # the blade stands askew
        z = n + 2 + (x + w + 2) // 3
        for q in range(1, b.pick(4, 4, 5)):
            b.set(x, q, z + (q in (1, b.pick(3, 3, 4))), a + "_concrete" if q > 1 else "iron_block")
        b.fill(x, 0, z + 1, x, 0, z + 2, "snow_block"), b.set(x, 1, z + 2, "snow_block"), b.set(x, 2, z + 2, "snow[layers=%d]" % b.rng.randint(1, 6)) if b.chance(.6) else None
    flags(b, n)


@kind("concrete_mixer", ROADS)
def concrete_mixer(b: Build) -> None:
    """A lorry with a drum that mixes concrete."""
    a, stripe = paint(b)
    m = car(b, a + "_concrete", n=b.pick(11, 16, 22), cabin=(.7, .96), high=b.pick(3, 3, 4), w=b.pick(2, 2, 3), hood=1, r=b.pick(1, 1, 2))
    n, w, y = m["n"], m["w"], m["deck"]
    c = m["c0"] - 1
    b.fill(-w, y, 0, w, y + 1, 0, "gray_concrete"), b.fill(0, y, 0, 0, y + 3, c - 1, "gray_concrete")
    q = w + .4
    for z in range(0, c):                  # a pear that leans back
        t = z / max(1, c - 1)
        r = q * (.45 + 1.1 * t if t < .5 else 1 if t < .8 else 1 - (t - .8) * 2)
        cy = y + q + (1 - t) * 2.2
        for x in range(-5, 6):
            for yy in range(y, y + 12):
                if math.hypot(x, yy - cy) <= r + .2:
                    b.set(x, yy, z, (stripe if (round(math.atan2(yy - cy, x) * 2) + z) % 5 == 0 else "light_gray") + "_concrete")
    top = max(p[1] for p in b.cells if p[2] == 0 and p[0] == 0)
    b.fill(-1, top + 1, -1, 1, top + 1, 0, "hopper[facing=down,enabled=true]")
    line(b, (0, y + 2, -1), (0, 2, -3), "iron_block")
    flags(b, n)


@kind("jet_fighter", (*ROADS, "snowy"))
def jet_fighter(b: Build) -> None:
    """A fast aeroplane with swept wings and two fins."""
    f = Mould(b, .7, 1, 1.25)
    a = b.rng.choice(("gray", "light_gray", "cyan", "blue", "green"))
    body, mark = a + "_concrete", b.rng.choice(("red", "yellow", "white", "orange")) + "_concrete"
    f.tube(0, 3, -9, 4, 1.7, body, flat=.8), f.tube(0, 3, 4, 11, 1.7, body, .3, flat=.8), f.dot(0, 3, 12, "lightning_rod[facing=south]")
    f.ball(0, 4.3, 4, 1, 1.1, 2.6, "light_blue_stained_glass", hollow=.8), f.dot(0, 4, 4, b.stair("dark_oak", "north"))
    f.wings([(1, 3, 3), (10, 3, -5), (10, 3, -7), (1, 3, -6)], body), f.wings([(1, 3, -7), (5, 3, -10), (5, 3, -11), (1, 3, -10)], body)
    f.bar(10, 3, -8, 10, 3, -3, mark, twin=True)
    f.wings([(1.4, 4, -5), (2.6, 8, -9), (2.6, 8, -10), (1.4, 4, -9)], mark)
    f.tube(1.2, 3, -11, -9, .9, "polished_deepslate", twin=True), f.dot(1.2, 3, -11, "magma_block", twin=True)
    f.box(1.6, 2, -2, 1.6, 2.4, 3, "gray_concrete", twin=True)
    f.bar(5, 2, -4, 5, 2, 0, "white_concrete", twin=True), f.dot(5, 2, 1, mark, twin=True)
    for x, z in ((3, -4), (-3, -4), (0, 6)):
        f.box(x, 1, z, x, 2, z, "iron_block"), f.dot(x, 0, z, "black_concrete")
    f.box(0, .5, 5, 0, 1, 5, "iron_bars", keep=True)
    pad(b, 1, "white_concrete"), done(b)


# ---------------------------------------------------------------------------
# the knights' road
# ---------------------------------------------------------------------------
def team(b: Build, f: Mould, z, who=("horse",), rows: int = 1) -> None:
    """Shafts and two beasts beside them; ``z`` is where the vehicle ends."""
    x, y, z0 = f.at(0, 0, z)
    n = 4 * rows
    b.fill(0, 2, z0, 0, 2, z0 + n, b.fence())
    b.fill(0, 1, z0 + n, 0, 1, z0 + n, b.fence())
    for i in range(rows):
        for s in (-2, 2):
            b.fill(s, 1, z0 + 2 + 4 * i, s, 2, z0 + 3 + 4 * i, "air")
            b.entity(s, 1, z0 + 2 + 4 * i, b.rng.choice(who), 0)
        b.set(-1, 2, z0 + 3 + 4 * i, b.fence()), b.set(1, 2, z0 + 3 + 4 * i, b.fence())


@kind("royal_coach", OPEN)
def royal_coach(b: Build) -> None:
    """A gilded coach on springs, with velvet inside and a pair of horses."""
    f = Mould(b, .75, 1, 1.3)
    a = b.rng.choice(("red", "blue", "purple", "white", "green", "black"))
    body, gold = a + "_concrete", "gold_block"
    f.box(-2, 2, -4, 2, 2, 5, "dark_oak_planks")
    f.box(-2, 3, -2, 2, 7, 2, body), f.box(-1, 3, -1, 1, 6, 1, "air"), f.box(-2, 5, -1, -2, 6, 1, "glass", twin=True), f.box(-1, 5, 2, 1, 6, 2, "glass"), f.box(-1, 5, -2, 1, 6, -2, "glass")
    for x in (-2, 2):
        for z in (-2, 2):
            f.box(x, 3, z, x, 8, z, gold)
    f.box(-2, 8, -2, 2, 8, 2, body), f.box(-1, 9, -1, 1, 9, 1, gold), f.on_top(0, 0, "lightning_rod[facing=up]")
    x, y, z = f.at(2, 3, 0)
    for s in (-1, 1):
        b.fill(s * x, y, z, s * x, y + 1, z, "air")
        for half, dy in (("lower", 0), ("upper", 1)):
            b.set(s * x, y + dy, z, sign("dark_oak_door", facing="east" if s < 0 else "west", half=half, hinge="left", open=False))
        b.set(s * (x + 1), y - 1, z, b.slab("dark_oak", "bottom"))
    f.seat(0, 3, -1, "crimson", "north"), f.box(-1, 3, 4, 1, 4, 4, "dark_oak_planks"), f.dot(0, 4, 4, b.stair("dark_oak", "north")), f.box(-1, 3, 5, 1, 3, 5, body)
    f.chest(0, 3, -4, "north", "village/village_temple"), f.wheel(3, 2.4, -3, 2.4, "dark_oak_log[axis=x]", gold, gold, twin=True), f.wheel(3, 1.7, 4, 1.7, "dark_oak_log[axis=x]", gold, gold, twin=True)
    f.bar(-3, 2, 4, 3, 2, 4, "dark_oak_log[axis=x]"), f.bar(-3, 2, -3, 3, 2, -3, "dark_oak_log[axis=x]")
    x, y, z = f.at(2, 5, 3)
    for s in (-1, 1):
        b.lamp(s * x, y, z) if not b.empty(s * x, y - 1, z) else None
    team(b, f, 6), done(b)


@kind("ox_wagon", OPEN)
def ox_wagon(b: Build) -> None:
    """A heavy wagon with a load of logs, stone or wine drawn by oxen."""
    f, st = Mould(b, .8, 1, 1.35), b.style
    wood = st.floor if st.floor in B.WOODS else "spruce"
    f.box(-2, 2, -6, 2, 2, 5, wood + "_planks"), f.box(2, 3, -6, 2, 3, 5, B.stripped(wood) + "[axis=z]", twin=True), f.box(-2, 3, -6, 2, 3, -6, B.stripped(wood) + "[axis=x]")
    for z in range(-6, 6, 3):
        f.box(2, 3, z, 2, 5, z, wood + "_fence", twin=True)
    what = b.rng.choice(("logs", "stone", "wine", "ore"))
    if what == "logs":
        for x, y in ((-1, 3), (0, 3), (1, 3), (0, 4), (-1, 4), (0, 5)):
            f.box(x, y, -5, x, y, 6, B.log(b.rng.choice(("oak", "birch", "spruce", "dark_oak"))) + "[axis=z]")
    else:
        for x in (-1, 0, 1):
            for z in range(-5, 5):
                for y in range(3, b.rng.choice((4, 5, 5, 6))):
                    f.box(x, y, z, x, y, z, {"stone": (("stone_bricks", 2), ("cobblestone", 1), ("polished_andesite", 1)), "wine": "barrel[facing=south]", "ore": (("raw_iron_block", 2), ("coal_block", 2), ("raw_gold_block", 1), ("stone", 2))}[what])
    f.barrel(0, 3, -5, "village/village_mason"), f.box(-2, 3, 5, 2, 3, 5, wood + "_planks"), f.dot(0, 4, 5, b.stair(wood, "north"))
    f.wheel(3, 2, -4, 2, "dark_oak_log[axis=x]", wood + "_planks", "iron_block", twin=True), f.wheel(3, 2, 3, 2, "dark_oak_log[axis=x]", wood + "_planks", "iron_block", twin=True)
    f.bar(-3, 2, -4, 3, 2, -4, "dark_oak_log[axis=x]"), f.bar(-3, 2, 3, 3, 2, 3, "dark_oak_log[axis=x]")
    team(b, f, 6, ("cow",), b.pick(1, 1, 2)), done(b)


@kind("war_chariot", (*OPEN, "nether_wastes"))
def war_chariot(b: Build) -> None:
    """A light chariot with blades on its wheels, spears and a banner."""
    f = Mould(b, .8, 1.1, 1.6)
    a, metal = b.style.dye if b.style.dye in DYES else "red", b.rng.choice(("gold_block", "waxed_copper_block", "iron_block"))
    f.box(-2, 2, -3, 2, 2, 2, "spruce_planks")
    for i in range(-2, 3):                 # the high front is bent
        f.box(i, 3, 2 + (abs(i) < 2), i, 5 + (abs(i) < 2), 2 + (abs(i) < 2), a + "_terracotta"), f.dot(i, 6 + (abs(i) < 2), 2 + (abs(i) < 2), metal)
    f.box(2, 3, -2, 2, 4, 1, a + "_terracotta", twin=True), f.box(2, 5, -2, 2, 5, 1, metal, twin=True)
    f.dot(0, 5, 3, metal), f.wheel(3, 3, -1, 3, "dark_oak_log[axis=x]", metal, metal, twin=True), f.bar(-3, 3, -1, 3, 3, -1, "dark_oak_log[axis=x]")
    x, y, z = f.at(4, 3, -1)
    cy = 1 + round(max(1, 3 * f.k))
    for s in (-1, 1):
        b.set(s * x, cy, z, "end_rod[facing=%s]" % ("east" if s > 0 else "west"))
    f.box(-2, 3, -3, -2, 9, -3, "spruce_fence"), f.box(-1, 7, -3, 1, 9, -3, a + "_wool"), f.box(2, 3, -3, 2, 7, -3, "spruce_fence"), f.on_top(2, -3, "lightning_rod[facing=up]")
    f.barrel(1, 3, -2, "village/village_weaponsmith"), f.box(0, 2, 3, 0, 2, 4, "spruce_planks")
    team(b, f, 5, rows=1), done(b)


@kind("battering_ram", OPEN)
def battering_ram(b: Build) -> None:
    """A roof on wheels with a ram's head swinging below it."""
    f, st = Mould(b, .75, 1, 1.35), b.style
    wood = st.floor if st.floor in B.WOODS else "oak"
    hide = b.rng.choice(("brown_wool", "mud_bricks", "dark_oak_planks", "gray_wool"))
    for z in (-7, 0, 7):
        f.box(4, 0, z, 4, 6, z, B.log(wood) + "[axis=y]", twin=True), f.bar(-4, 6, z, 4, 6, z, B.log(wood) + "[axis=x]"), f.box(0, 6, z, 0, 9, z, B.log(wood) + "[axis=y]")
    f.box(4, 1, -7, 4, 1, 7, wood + "_planks", twin=True)
    for x in range(-5, 6):
        f.box(x, 11 - abs(x) * .9, -8, x, 11 - abs(x) * .9 + (abs(x) < 5), 8, hide)
    f.box(0, 11, -8, 0, 12, 8, B.log(wood) + "[axis=z]")
    f.tube(0, 3, -7, 8, 1, B.stripped(wood) + "[axis=z]"), f.ball(0, 3, 9, 1.5, 1.5, 1.4, "iron_block")
    for s in (-1, 1):                      # horns
        f.bar(s * 1.5, 4, 9, s * 3, 4, 8, "bone_block[axis=x]"), f.bar(s * 3, 4, 8, s * 3, 3, 10, "bone_block[axis=z]")
    f.eye(1, 3.4, 10, "redstone_block")
    for z in (-5, 5):
        x, y0, zz = f.at(0, 4, z)
        top = f.at(0, 11, z)[1]
        for y in range(y0, top + 1):
            if b.empty(x, y, zz):
                b.set(x, y, zz, "chain[axis=y]")
    f.wheel(5, 1.6, -5, 1.6, "dark_oak_log[axis=x]", wood + "_planks", "iron_block", twin=True), f.wheel(5, 1.6, 5, 1.6, "dark_oak_log[axis=x]", wood + "_planks", "iron_block", twin=True)
    b.barrel(f.at(3, 0, 0)[0], 1, f.at(0, 0, -6)[2], "up", "village/village_weaponsmith")
    done(b)


@kind("ballista_cart", OPEN)
def ballista_cart(b: Build) -> None:
    """A great crossbow on wheels, ready to shoot."""
    f, st = Mould(b, .75, 1, 1.4), b.style
    wood = st.floor if st.floor in B.WOODS else "oak"
    f.box(-2, 2, -5, 2, 2, 4, wood + "_planks"), f.box(-1, 3, -1, 1, 4, 1, B.log("dark_oak") + "[axis=y]")
    f.box(-1, 5, -7, 1, 5, 6, B.stripped("dark_oak") + "[axis=z]"), f.box(0, 6, -6, 0, 6, 7, "air")
    f.bar(0, 6, -5, 0, 6, 8, B.stripped("birch") + "[axis=z]"), f.box(0, 6, 9, 0, 6, 9, "iron_block"), f.dot(0, 6, 10, "lightning_rod[facing=south]"), f.box(-1, 6, -6, 1, 6, -6, "white_wool")
    for s in (-1, 1):
        f.bar(s, 6, 6, s * 5, 6, 5, B.log("spruce") + "[axis=x]", .5), f.bar(s * 5, 6, 5, s * 8, 6, 2, B.log("spruce") + "[axis=x]"), f.bar(s * 8, 6, 2, s, 6, -4, "white_wool")
    f.box(1, 5, 5, 1, 7, 6, "iron_block", twin=True), f.wheel(2, 6, -6, 1, "dark_oak_log[axis=x]", "", "iron_block", twin=True)
    f.wheel(3, 2, -3, 2, "dark_oak_log[axis=x]", wood + "_planks", "iron_block", twin=True), f.wheel(3, 2, 3, 2, "dark_oak_log[axis=x]", wood + "_planks", "iron_block", twin=True)
    f.bar(-3, 2, -3, 3, 2, -3, "dark_oak_log[axis=x]"), f.bar(-3, 2, 3, 3, 2, 3, "dark_oak_log[axis=x]")
    x, _, z = f.at(5, 0, -6)
    for i in range(3):                     # bolts lie beside
        b.fill(x, 1 + i // 2, z + i % 2, x, 1 + i // 2, z + i % 2, B.log("birch") + "[axis=z]")
    b.barrel(x, 1, z + 3, "up", "village/village_fletcher")
    done(b)


@kind("cage_wagon", OPEN)
def cage_wagon(b: Build) -> None:
    """A cage on wheels: with a beast of a circus or with a lost traveller."""
    f = Mould(b, .8, 1, 1.35)
    show = b.chance(.5)
    a = b.rng.choice(("red", "blue", "yellow")) if show else "gray"
    frame = a + "_concrete" if show else "spruce_planks"
    f.box(-3, 2, -5, 3, 2, 5, "dark_oak_planks"), f.box(-3, 3, -5, 3, 7, 5, "iron_bars"), f.box(-2, 3, -4, 2, 7, 4, "air")
    for x in (-3, 3):
        for z in (-5, 5):
            f.box(x, 2, z, x, 7, z, frame)
    f.box(-3, 8, -5, 3, 8, 5, frame), f.box(-3, 2, -5, -3, 2, 5, frame), f.box(3, 2, -5, 3, 2, 5, frame)
    if show:
        for z in range(-5, 6, 2):
            f.box(-3, 8, z, 3, 8, z, "white_concrete")
        f.box(-1, 9, 0, 1, 10, 0, "gold_block"), f.on_top(0, 0, a + "_wool")
    x, y, z = f.at(0, 3, -5)
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(x, y + dy, z, sign("iron_door", facing="south", half=half, hinge="left", open=False))
    y = f.at(0, 3, 0)[1]
    b.entity(0, y, 0, b.rng.choice(("polar_bear", "wolf", "goat", "llama")) if show else "villager", 0)
    f.dot(2, 3, 4, "hay_block[axis=y]"), f.dot(-2, 3, 4, "water_cauldron[level=3]"), f.lamp(0, 7, 3, hanging=True)
    f.box(-1, 3, 6, 1, 3, 6, "dark_oak_planks"), f.box(-1, 2, 6, 1, 2, 6, "dark_oak_planks"), f.dot(0, 4, 6, b.stair("dark_oak", "north")), f.barrel(1, 4, 6)
    f.wheel(4, 2, -4, 2, "dark_oak_log[axis=x]", frame, "iron_block", twin=True), f.wheel(4, 2, 4, 2, "dark_oak_log[axis=x]", frame, "iron_block", twin=True)
    team(b, f, 7, ("horse", "mule")), done(b)


# ---------------------------------------------------------------------------
# sails and waves
# ---------------------------------------------------------------------------
def mast(b: Build, z: int, y0: int, h: int, wood: str, sails: list, dye: str, w: int, torn: float = 0, mark: str = "") -> None:
    """A mast with square sails; each is ``(low, high)``."""
    b.fill(0, y0, z, 0, h, z, B.log(wood) + "[axis=y]")
    for low, high in sails:
        b.fill(-w - 1, high + 1, z, w + 1, high + 1, z, B.stripped(wood) + "[axis=x]")
        for y in range(low, high + 1):
            out = 1 + (low < y < high)
            for x in range(-w, w + 1):
                if b.rng.random() >= torn:
                    b.set(x, y, z + out, (mark if mark and (abs(x) == abs(y - (low + high) // 2) or x == 0) else dye) + "_wool")
        b.fill(-w, high + 1, z + 1, w, high + 1, z + 1, dye + "_wool")
    b.fill(0, h + 1, z, 0, h + 1, z, B.fence_of(wood)), b.fill(0, h + 1, z - 2, 0, h + 1, z - 1, dye + "_wool")


@kind("galley", SEA, "surface")
def galley(b: Build) -> None:
    """A ship of old with many oars, a ram and a striped sail."""
    n, w = b.pick(15, 21, 26), b.pick(2, 3, 4)
    a = b.rng.choice(("red", "blue", "purple", "yellow", "green"))
    hull(b, n, w, 2, "spruce_planks", a + "_concrete", "oak_planks", -1, .4)
    line(b, (0, 0, n), (0, 0, n + 2), "waxed_copper_block")
    for s in (-1, 1):
        for z in range(3, n - 5, 2):       # oars
            line(b, (s * w, 2, z), (s * (w + b.pick(3, 4, 6)), -1, z), B.fence_of("spruce")), b.set(s * (w + b.pick(3, 4, 6)), 0, z, B.fence_of("spruce"))
            b.set(s * (w - 1), 2, z, b.stair("oak", "north")) if w > 2 else None
        b.set(s, 2, n - 1, a + "_concrete")
        for z in range(4, n - 5, 4):
            b.set(s * w, 3, z, b.rng.choice(("red", "yellow", "white", "blue")) + "_terracotta")
    for i in range(b.pick(4, 5, 7)):       # the curled stern and bow
        b.set(0, 2 + i, -1 - (i > 1) + (i > 4), "spruce_planks"), b.set(0, 2 + i, n + (i > 2) - (i > 4), "spruce_planks") if i < b.pick(3, 4, 6) else None
    b.fill(-1, 2, 0, 1, 2, 1, a + "_wool"), b.chest(0, 3, 1, "south", "shipwreck_treasure"), b.lamp(0, 3, 0)
    m, h = n // 2, b.pick(10, 13, 18)
    mast(b, m, 2, h, "spruce", [(5, h - 2)], "white", b.pick(3, 5, 7))
    for x in range(-b.pick(3, 5, 7), b.pick(3, 5, 7) + 1, 2):
        for y in range(5, h - 1):
            b.set(x, y, m + 1 + (5 < y < h - 2), a + "_wool")
    b.entry = None


@kind("paddle_steamer", (*SEA, "swamp", "mangrove", "jungle"), "surface")
def paddle_steamer(b: Build) -> None:
    """A river boat of three white decks with great red wheels."""
    n, w = b.pick(15, 22, 30), b.pick(3, 4, 5)
    trim = b.rng.choice(("red", "blue", "green", "black"))
    hull(b, n, w, 1, "white_concrete", trim + "_concrete", "spruce_planks", -1, .22)
    z1 = n - b.pick(4, 5, 7)
    floors = b.pick(1, 2, 2)
    y = 1
    for k in range(floors):
        x, z0, z2 = w - 1 - k, 2 + k * 2, z1 - k * 2
        b.fill(-x, y, z0, x, y + 2, z2, "white_concrete"), b.fill(-x + 1, y, z0 + 1, x - 1, y + 2, z2 - 1, "air")
        for z in range(z0 + 1, z2):
            if z % 3:
                b.set(-x, y + 1, z, "glass"), b.set(x, y + 1, z, "glass")
        b.fill(0, y, z2, 0, y + 1, z2, "air"), b.door(0, y, z2, wood="birch"), b.fill(0, y, z0, 0, y + 1, z0, "air")
        b.fill(-w + k, y + 3, z0 - 1, w - k, y + 3, z2 + 1, "spruce_planks"), b.ring(-w + k, z0 - 1, w - k, z2 + 1, y + 4, y + 4, "birch_fence")
        for z in range(z0 + 2, z2 - 1, 3):
            b.set(-x + 1, y, z, b.stair("birch", "west")), b.set(x - 1, y, z, b.rng.choice(("barrel[facing=up]", "bookshelf", "crafting_table")))
        b.lamp(0, y + 2, (z0 + z2) // 2, hanging=True), b.bed(-x + 1, y, z0 + 1, "south") if b.empty(-x + 1, y, z0 + 2) else None
        for i in range(4):                 # a ladder to the next deck
            b.set(x - 1, y + i, z2 - 1, "ladder[facing=north]")
        b.chest(x - 1, y, z0 + 1, "west", "shipwreck_supply")
        y += 4
    x = w - 1 - floors                     # the bridge and two funnels
    b.fill(-1, y, z1 - 6, 1, y + 2, z1 - 4, "white_concrete"), b.fill(0, y, z1 - 5, 0, y + 1, z1 - 5, "air"), b.fill(-1, y + 1, z1 - 4, 1, y + 1, z1 - 4, "glass"), b.fill(0, y, z1 - 6, 0, y + 1, z1 - 6, "air"), b.set(0, y + 3, z1 - 5, "gold_block")
    for s in (-1, 1):
        fx = s * max(1, x)
        b.fill(fx, y, 6, fx, y + b.pick(3, 4, 6), 6, "black_concrete"), b.set(fx, y + b.pick(4, 5, 7), 6, trim + "_concrete"), b.set(fx, y + b.pick(5, 6, 8), 6, "campfire[lit=true]")
    r, cz = b.pick(2.2, 3.2, 4.2), n // 2 - 1      # wheels on both sides
    for s in (-1, 1):
        for x in (w + 1, w + 2):
            for dy in range(-5, 6):
                for dz in range(-5, 6):
                    d = math.hypot(dy, dz)
                    if d <= r + .3 and (d > r - .8 or dy == 0 or dz == 0 or abs(dy) == abs(dz)):
                        b.set(s * x, 1 + dy, cz + dz, "red_concrete" if d > r - .8 or x == w + 2 else "spruce_planks")
        b.set(s * w, 1, cz, "iron_block")
    b.entry = None


@kind("ghost_ship", SEA, "surface")
def ghost_ship(b: Build) -> None:
    """A black ship with torn sails and pale lights, whose crew are bones."""
    n, w = b.pick(14, 20, 27), b.pick(2, 3, 4)
    glow = b.rng.choice(("verdant", "pearlescent")) + "_froglight[axis=y]"
    hull(b, n, w, 3, "dark_oak_planks", "polished_blackstone", "dark_oak_planks", -2, .4)
    for p, s in list(b.cells.items()):     # holes and weeds
        if s.name in ("dark_oak_planks", "polished_blackstone") and b.chance(.09):
            b.set(*p, glow if b.chance(.2) else "warped_planks")
    b.fill(-w, 4, 0, w, 6, b.pick(3, 4, 6), "dark_oak_planks"), b.fill(-w + 1, 3, 1, w - 1, 5, b.pick(3, 4, 6) - 1, "air")
    z = b.pick(3, 4, 6)
    b.fill(0, 3, z, 0, 4, z, "air"), b.set(-1, 5, 0, "cyan_stained_glass"), b.set(1, 5, 0, "cyan_stained_glass"), b.ring(-w, 0, w, z, 7, 7, "dark_oak_fence"), b.fill(-w + 1, 7, 1, w - 1, 7, z - 1, "air")
    b.chest(0, 3, 1, "south", "shipwreck_treasure"), b.set(1, 3, 1, "skeleton_skull[rotation=2]"), b.set(-1, 3, 1, "soul_lantern[hanging=false]")
    b.set(0, 7, z - 1, "dark_oak_fence"), b.set(0, 8, z - 1, "skeleton_skull[rotation=0]")
    for m, h in ((round(n * .42), b.pick(11, 15, 21)), (round(n * .72), b.pick(9, 12, 17))):
        q = b.pick(3, 4, 6)
        mast(b, m, 3, h, "dark_oak", [(6, h - 2)] if b.size == "small" else [(6, (h + 6) // 2 - 1), ((h + 6) // 2 + 2, h - 2)], b.rng.choice(("light_gray", "gray", "cyan")), q, .3)
    line(b, (0, 4, n), (0, 7, n + 3), "dark_oak_log[axis=z]"), b.set(0, 6, n + 4, "soul_lantern[hanging=false]") if not b.empty(0, 5, n + 4) else None
    for _ in range(b.pick(3, 5, 8)):
        x, z = b.rng.randint(-w + 1, w - 1), b.rng.randint(6, n - 5)
        if b.empty(x, 3, z) and not b.empty(x, 2, z):
            b.set(x, 3, z, b.rng.choice(("cobweb", "skeleton_skull[rotation=6]", "bone_block[axis=x]", "soul_lantern[hanging=false]")))
    b.entry = None


@kind("swan_boat", ("ocean", "beach", "swamp", "mangrove", "lush_caves", "cherry"), "surface")
def swan_boat(b: Build) -> None:
    """A boat for two in the shape of a swan."""
    f = Mould(b, .75, 1.1, 1.7, base=0)
    a, gold = b.rng.choice((("white", "gold_block"), ("pink", "gold_block"), ("black", "red_concrete"))), None
    body, gold = a[0] + "_concrete", a[1]
    f.ball(0, 1, 0, 3.4, 2.2, 5.6, body), f.box(-1.6, 1, -2.6, 1.6, 4, 2.6, "air"), f.box(-1.6, 0, -2.6, 1.6, 0, 2.6, "birch_planks")
    f.ball(3.2, 2.4, -1, .7, 1.8, 4, body if a[0] != "white" else "smooth_quartz", twin=True)
    pts = [(2, 5), (4.5, 6), (7, 5.6), (9, 5.4), (10, 6.4)]
    for (y, z), (y1, z1) in zip(pts, pts[1:]):
        f.bar(0, y, z, 0, y1, z1, body, .75)
    f.ball(0, 10, 7, 1, 1, 1.5, body), f.bar(0, 9.8, 8.6, 0, 9.4, 10, "orange_concrete"), f.eye(1, 10.4, 8.4)
    f.dot(0, 11.4, 6.6, gold), f.bar(0, 2, -5, 0, 4, -7, body, .5)
    f.seat(.7, 1, -1.4, "cherry", twin=True), f.barrel(0, 1, 2.4, "village/village_fisher")
    if b.size == "large":
        for x in (-3, 3):
            for z in (-4, 3):
                b.fill(x, 2, z, x, 8, z, "birch_fence")
        b.fill(-3, 9, -4, 3, 9, 3, b.style.dye + "_wool"), b.fill(-2, 10, -3, 2, 10, 2, "white_wool"), b.lamp(0, 8, 0, hanging=True)
    b.entry = None


# ---------------------------------------------------------------------------
# enchanted
# ---------------------------------------------------------------------------
@kind("snail_house", MAGIC)
def snail_house(b: Build) -> None:
    """A giant snail with a little home in its shell."""
    f = Mould(b, .72, 1, 1.4)
    a, c = b.rng.choice((("orange", "brown"), ("pink", "purple"), ("lime", "green"), ("light_blue", "blue"), ("yellow", "red")))
    skin = b.rng.choice(("smooth_quartz", "yellow_terracotta", "white_terracotta", "pink_terracotta"))
    f.tube(0, .7, -10, 6, 1, skin, 2.4, flat=.7), f.ball(0, 1, 6, 2.6, 1.8, 2.6, skin)
    f.bar(0, 2, 7, 0, 6, 9, skin, 1.4), f.ball(0, 6.6, 9.4, 1.8, 1.6, 1.8, skin)
    f.bar(1, 7.6, 9.6, 2, 11, 10.4, skin, twin=True), f.dot(2, 11, 10.4, "black_concrete", twin=True)
    cy, cz, r, k = 7, -2, 6.2, f.k
    for x in range(-9, 10):                # the shell is a snail line in the plane of its way
        for y in range(1, 21):
            for z in range(-14, 12):
                dy, dz = y - 1 - cy * k, z - cz * k
                far = math.hypot(dy, dz)
                if math.hypot(far / r, x / 3.9) <= k * 1.02:
                    turn = (far / k * .8 + math.atan2(dy, dz) / 6.283 * 2.4) % 2.4
                    b.set(x, y, z, (c if turn < .7 else a) + "_terracotta")
    q = b.pick(1, 2, 3)                    # the room inside
    y0 = f.at(0, 4, 0)[1]
    z0 = round(cz * k)
    b.fill(-q, y0, z0 - q, q, y0 + q + 1, z0 + q, "air"), b.fill(-q, y0 - 1, z0 - q, q, y0 - 1, z0 + q, "spruce_planks")
    for x in range(q + 1, 9):
        b.fill(x, y0, z0, x, y0 + 1, z0, "air") if not b.empty(x, y0, z0) else None
    far = max((p[0] for p, s in b.cells.items() if p[1] == y0 - 1 and p[2] == z0 and s != B.AIR), default=q)
    b.door(q + 1, y0, z0, "west", wood="spruce"), b.fill(far, y0 - 1, z0 - 1, far + 1, y0 - 1, z0 + 1, "spruce_planks")
    for y in range(1, y0):
        b.set(far + 1, y, z0, "spruce_planks") if y == y0 - 1 else None
        b.fill(far + 1, 1, z0 - 1, far + 1, y0 - 1, z0 - 1, "stripped_spruce_log[axis=y]"), b.set(far + 1, y, z0, "ladder[facing=south]")
    b.bed(-q, y0, z0 + q - 1, "south"), b.chest(-q, y0, z0 - q, "south", "village/village_plains_house"), b.lamp(0, y0 + q + 1, z0, hanging=True)
    done(b)


@kind("walking_hut", ("forest", "dark_forest", "taiga", "swamp", "pale_garden", "birch_forest", "snowy", "mushroom", "mangrove"))
def walking_hut(b: Build) -> None:
    """The hut of an old witch, on two hen's legs."""
    h, w, d = b.pick(4, 6, 9), b.pick(2, 3, 4), b.pick(3, 3, 5)
    wood, skin = b.rng.choice(("spruce", "dark_oak", "oak")), "yellow_terracotta"
    for s in (-1, 1):                      # legs, knees and claws
        x = s * (w - 1)
        b.fill(x, 1, 0, x, h, 0, skin), b.fill(x, h // 2, -1, x, h // 2 + 1, -1, skin)
        for dx, dz in ((0, 1), (0, 2), (0, 3), (-1, 1), (-1, 2), (1, 1), (1, 2), (0, -1), (0, -2)):
            b.set(x + dx, 1, dz, skin)
        for y in range(2, h + 1):
            b.set(x, y, 1, "ladder[facing=south]") if s > 0 else None
    y = h + 1
    b.fill(-w - 1, y, -d - 1, w + 1, y, d + 1, wood + "_planks")
    b.fill(-w, y + 1, -d, w, y + 3, d, B.log(wood) + "[axis=x]"), b.fill(-w + 1, y + 1, -d + 1, w - 1, y + 3, d - 1, "air")
    for i in range(w + 2):                 # a steep roof
        for z in range(-d - 1, d + 2):
            for s in (-1, 1):
                for up in (0, 1):
                    b.set(s * (w + 1 - i), y + 3 + 2 * i // 1 - (i > 0) * i // 2 + up, z, b.mix((("mossy_cobblestone", 1), (wood + "_planks", 4), ("moss_block", 1))))
        if i:
            for z in (-d, d):
                b.fill(-(w - i + 0), y + 3 + i, z, w - i, y + 3 + 2 * i - i // 2, z, wood + "_planks", keep=True)
    b.set(w - 1, y, 1, "ladder[facing=south]"), b.set(w - 1, y, 0, wood + "_planks")
    b.fill(0, y + 1, d, 0, y + 2, d, "air"), b.door(0, y + 1, d, wood=wood)
    for x in (-w, w):
        b.set(x, y + 2, 0, "orange_stained_glass_pane")
    b.set(w - 1, y, d - 1, wood + "_planks")
    hole = (w - 1, 1)
    b.set(hole[0], y + 1, hole[1], "air")
    b.set(-w + 1, y + 1, -d + 1, "water_cauldron[level=3]"), b.chest(0, y + 1, -d + 1, "south", "village/village_temple"), b.set(1, y + 1, -d + 1, "brewing_stand"), b.set(-w + 1, y + 1, 0, "crafting_table")
    top = max(p[1] for p in b.cells if p[0] == 0)
    b.fill(-1, top - 1, -d + 1, -1, top + 2, -d + 1, "cobblestone"), b.set(-1, top + 3, -d + 1, "campfire[lit=true]")
    b.set(1, y - 1, d + 1, "lantern[hanging=true]")
    b.entity(-w + 1, y + 1, d - 1, "cat", 90) if w > 2 else None
    done(b)


@kind("dragon_rider", (*LAND, *NETHER, *END))
def dragon_rider(b: Build) -> None:
    """A tame dragon with a saddle, its wings spread."""
    f = Mould(b, .7, 1, 1.3)
    a, c = b.rng.choice((("red", "orange"), ("green", "lime"), ("blue", "light_blue"), ("black", "purple"), ("white", "light_gray"), ("cyan", "yellow")))
    skin, belly, web = (("%s_terracotta" % a, 3), ("%s_concrete" % a, 2)), c + "_terracotta", c + "_wool"
    f.ball(0, 5, 0, 2.6, 2.4, 4.6, skin), f.ball(0, 4, .6, 2, 1.8, 3.6, belly)
    for z, x in ((-2.4, 2.2), (2.6, 2)):
        f.bar(x, 4, z, x + .8, 2, z + 1, skin, .9, twin=True), f.bar(x + .8, 2, z + 1, x + .8, 0, z, skin, .6, twin=True), f.box(x + .8, 0, z, x + .8, 0, z + 2, skin, twin=True), f.dot(x + .8, 0, z + 3, "bone_block[axis=z]", twin=True)
    f.bar(0, 6, 3.6, 0, 10, 6.4, skin, 1.3), f.ball(0, 11, 7.6, 1.5, 1.4, 1.9, skin), f.ball(0, 10.4, 9.6, 1, .8, 1.6, skin), f.eye(1, 11.4, 9)
    f.bar(1, 12, 7, 1.8, 14, 5, "bone_block[axis=y]", twin=True), f.dot(.6, 9.6, 11, "bone_block[axis=y]", twin=True)
    pts = [(5, -4), (4, -7), (2.4, -9.6), (2, -12)]
    for i, ((y, z), (y1, z1)) in enumerate(zip(pts, pts[1:])):
        f.bar(0, y, z, 0, y1, z1, skin, 1.4 - i * .5)
    for z in range(-10, 4, 2):
        f.on_top(0, z, a + "_concrete") if abs(z) > 2 else None
    tip = 10.4
    f.wings([(2, 7, 2), (6, 12, 1), (tip, 11, -2), (tip - 1, 9, -5), (5, 8, -4.5), (2, 6.6, -3)], web)
    f.bar(2, 7, 2, 6, 12, 1, skin, .5, twin=True), f.bar(6, 12, 1, tip, 11, -2, skin, twin=True), f.bar(6, 12, 1, tip - 1, 9, -5, skin, twin=True), f.bar(6, 12, 1, 5, 8, -4.5, skin, twin=True)
    f.box(-1.4, 8, -1, 1.4, 8, 1, "brown_wool"), f.dot(0, 9, -1, b.stair("dark_oak", "north"), keep=False), f.dot(1.4, 9, 1, "gold_block", twin=True), f.barrel(0, 9, 1, "simple_dungeon")
    done(b)


@kind("witch_broom", (*MAGIC, "crimson_forest", "warped_forest"))
def witch_broom(b: Build) -> None:
    """A broom for a giantess, with a kettle, a lantern and a cat."""
    f = Mould(b, .7, 1, 1.25)
    a = b.rng.choice(("purple", "green", "orange", "black"))
    f.bar(0, 4, -4, 0, 12, 12, "stripped_spruce_log[axis=z]", .7)
    for i in range(14):                    # twigs down to the ground
        t = i * 2.4
        f.bar(0, 4, -4, math.cos(t) * 2.6, 1.6 + math.sin(t) * 1.6, -10 + math.sin(t * 3), (("hay_block[axis=z]", 4), ("brown_wool", 1)), .5)
    f.ball(0, 1.4, -7, 2.4, 1.6, 2.4, (("hay_block[axis=z]", 4), ("brown_wool", 1)))
    f.ball(0, 4.4, -4, 1.3, 1.3, 1.1, a + "_wool"), f.ball(0, 6.6, 2, 1.8, .7, 2, a + "_wool"), f.dot(0, 7.8, 1, b.stair("dark_oak", "north"))
    x, y, z = f.at(0, 12, 12)
    b.set(x, y - 2, z, "chain[axis=y]"), b.set(x, y - 3, z, b.rng.choice(("lantern[hanging=true]", "soul_lantern[hanging=true]")))
    x, y, z = f.at(0, 8, 6)
    b.fill(x + 1, y, z, x + 2, y, z, "spruce_fence"), b.set(x + 2, y - 1, z, "chain[axis=y]"), b.set(x + 2, y - 2, z, "barrel[facing=up]"), b.barrel(x + 2, y - 2, z, "up", "village/village_temple")
    x, _, z = f.at(5, 0, -3)               # a pointed hat lies beside
    q = b.pick(2, 2, 3)
    b.disc(x, z, q, 1, 1, "black_wool")
    for i in range(b.pick(3, 5, 7)):
        b.disc(x, z - (i > 3), max(0, q - 1 - i * .5), 2 + i, 2 + i, a + "_wool" if i == 0 else "black_wool")
    b.entity(-round(4 * f.k), 1, 0, "cat", 30)
    done(b)


@kind("cloud_chariot", (*LAND, *END))
def cloud_chariot(b: Build) -> None:
    """The golden chariot of the sun on a cloud, drawn by two winged horses."""
    f = Mould(b, .72, 1, 1.35)
    white, pale = "white_wool", "white_stained_glass"
    for x, z, r in ((0, -4, 4), (-4, 0, 3.4), (4, -1, 3.4), (0, 4, 3.6), (-3, 6, 2.6), (3, 7, 2.8), (0, 9, 3)):
        f.ball(x, 1, z, r, 1.5, r, ((white, 6), (pale, 1), ("snow_block" if b.style.cold else "white_concrete", 2)))
    y = 3
    f.box(-2, y, -5, 2, y, 0, "gold_block"), f.box(2, y + 1, -5, 2, y + 2, 0, "smooth_quartz", twin=True), f.box(-2, y + 1, 0, 2, y + 3, 0, "smooth_quartz"), f.box(-2, y + 4, 0, 2, y + 4, 0, "gold_block"), f.box(2, y + 3, -5, 2, y + 3, -1, "gold_block", twin=True)
    f.wheel(3, y + 1, -3, 2.4, "gold_block", "smooth_quartz", "ochre_froglight[axis=x]", twin=True)
    f.seat(0, y + 1, -3, "crimson"), f.chest(1, y + 1, -4, "south", "simple_dungeon")
    for i in range(12):                    # the sun behind
        a = i * 6.283 / 12
        f.bar(0, y + 7, -5, math.cos(a) * (5.4 if i % 2 else 4), y + 7 + math.sin(a) * (5.4 if i % 2 else 4), -5, "gold_block" if i % 2 else "ochre_froglight[axis=z]")
    f.ball(0, y + 7, -5, 2.6, 2.6, .4, "ochre_froglight[axis=z]"), f.box(0, y + 1, -5, 0, y + 4, -5, "gold_block")
    for s in (-1, 1):                      # the horses
        x = s * 2.4
        f.ball(x, y + 3.4, 6, 1, 1.2, 2.2, "smooth_quartz")
        for dz in (-1.6, 1.6):
            f.box(x, y - 1, 6 + dz, x, y + 3, 6 + dz, "smooth_quartz")
        f.bar(x, y + 4, 7.6, x, y + 7, 9, "smooth_quartz", .6), f.ball(x, y + 7, 9.6, .6, .7, 1.2, "smooth_quartz"), f.bar(x, y + 4.4, 7, x, y + 8, 8, "gold_block")
        f.bar(x, y + 4, 4, x, y + 1, 3, "gold_block")
        f.sheet([(x + s, y + 4, 7), (x + s * 5, y + 8, 5), (x + s * 5, y + 6, 3), (x + s, y + 4, 5)], "white_wool")
    f.bar(0, y + 2, 0, 0, y + 2, 6, "gold_block"), f.bar(-2.4, y + 3, 6, 2.4, y + 3, 6, "gold_block")
    done(b)


@kind("giant_bee", ("plains", "forest", "birch_forest", "cherry", "jungle", "savanna", "lush_caves", "mangrove", "swamp", "mushroom"))
def giant_bee(b: Build) -> None:
    """A bee as large as a cart, with a saddle and full panniers."""
    f = Mould(b, .75, 1.05, 1.5)
    k = f.k
    f.ball(0, 5, 0, 3.2, 3, 5.4, "yellow_concrete")
    for p, s in list(b.cells.items()):
        if s.name == "yellow_concrete" and (p[2] / k + 6) % 3.4 < 1.5 and p[2] < 3 * k:
            b.set(*p, "black_concrete")
    f.ball(0, 5.4, 5.6, 2.5, 2.4, 1.8, "yellow_concrete"), f.ball(1.6, 6, 6.8, .8, 1.1, .7, "black_concrete", twin=True), f.dot(1.6, 6.6, 7.6, "white_concrete", twin=True)
    f.bar(.8, 8, 6, 1.6, 10, 8, "black_concrete", twin=True), f.bar(0, 5, -5.6, 0, 4.4, -7.4, "black_concrete"), f.dot(0, 4.4, -8, "lightning_rod[facing=north]")
    for z in (-2, 1, 4):
        f.bar(2, 3, z, 3.6, 2, z, "black_concrete", twin=True), f.bar(3.6, 2, z, 3.6, 0, z, "black_concrete", twin=True)
    f.wings([(1, 8, 1), (5, 11, 3), (8, 11.6, 0), (6, 10.4, -4), (1, 8, -2)], "white_stained_glass"), f.wings([(1, 8, -2), (4, 9.6, -5), (4.4, 9.4, -7), (1.6, 8, -4)], "light_blue_stained_glass")
    f.box(-1, 8, -1, 1, 8, 1, "brown_wool"), f.dot(0, 9, 0, b.stair("oak", "north"))
    f.box(3.6, 3.4, -1, 3.6, 5, 1, "honeycomb_block", twin=True), f.barrel(3.6, 5.8, 0), f.dot(-3.6, 5.8, 0, "bee_nest[facing=south,honey_level=5]")
    done(b)


@kind("caterpillar_train", MAGIC)
def caterpillar_train(b: Build) -> None:
    """A caterpillar that takes children for a ride on its back."""
    n, r = b.pick(4, 5, 6), b.pick(1.6, 2, 2.4)
    dyes = b.rng.sample(("lime", "green", "yellow", "orange", "pink", "light_blue", "purple"), 2)
    step, z, wag = b.pick(4, 5, 5), 0, b.rng.choice((-1, 1))
    for i in range(n):
        x = wag * round(math.sin(i * 1.5) * b.pick(1, 2, 3))
        head = i == n - 1
        q = r + .7 * head
        cy = 1 + r + (i % 2) * .8 + .6 * head
        for dx in range(-5, 6):
            for y in range(1, 10):
                for dz in range(-5, 6):
                    if math.sqrt(dx * dx + (y - cy) ** 2 + dz * dz) <= q + .3:
                        b.set(x + dx, y, z + dz, dyes[i % 2] + "_concrete")
        for s in (-1, 1):
            b.set(x + s * round(q), 1, z, "orange_concrete"), b.set(x + s * round(q), 1, z + 1, "orange_concrete")
        top = max(p[1] for p in b.cells if p[0] == x and p[2] == z)
        if head:
            zf = max(p[2] for p in b.cells if p[1] == round(cy) and p[0] == x)
            for s in (-1, 1):
                b.set(x + s, round(cy) + 1, zf, "white_concrete"), b.set(x + s, round(cy), zf, "black_concrete"), b.fill(x + s, top, z, x + s, top + 1, z, dyes[(i + 1) % 2] + "_concrete"), b.set(x + s, top + 2, z, "pearlescent_froglight[axis=y]")
            b.fill(x - 1, round(cy) - 1, zf, x + 1, round(cy) - 1, zf, "red_concrete")
        else:
            b.fill(x - 1, top, z - 1, x + 1, top, z + 1, "white_wool"), b.fill(x - 1, top + 1, z - 1, x + 1, top + 1, z - 1, b.stair("cherry", "north"))
            b.set(x - 1, top + 1, z + 1, "cherry_fence"), b.set(x + 1, top + 1, z + 1, "cherry_fence")
            if i == 0:
                b.barrel(x, top + 1, z, "up", "village/village_plains_house")
        z += step
    done(b)


# ---------------------------------------------------------------------------
# the age of steam
# ---------------------------------------------------------------------------
def brass(b: Build) -> tuple:
    return b.rng.choice(("waxed_copper_block", "waxed_cut_copper", "waxed_exposed_copper")), "gold_block"


@kind("steam_car", ROADS)
def steam_car(b: Build) -> None:
    """A carriage without horses: a boiler, a chimney and tall wheels."""
    f = Mould(b, .8, 1.1, 1.6)
    metal, gold = brass(b)
    a = b.rng.choice(("red", "green", "blue", "black", "brown"))
    f.box(-2, 2, -5, 2, 2, 6, "dark_oak_planks"), f.box(2, 3, -4, 2, 3, 1, a + "_concrete", twin=True), f.box(-2, 3, -5, 2, 5, -5, a + "_concrete")
    f.tube(0, 4, 2, 6, 1.7, metal), f.tube(0, 4, 4, 4, 1.8, gold), f.dot(0, 4, 7, "ochre_froglight[axis=z]")
    f.box(0, 6, 5, 0, 9, 5, "polished_deepslate"), f.box(-1, 9, 4, 1, 9, 6, "polished_deepslate"), f.on_top(0, 5, "campfire[lit=true]")
    f.seat(1, 3, -4, "crimson", twin=True), f.seat(0, 3, -4, "crimson"), f.seat(1, 3, -1, "crimson", twin=True), f.box(0, 3, 1, 0, 4, 1, "iron_bars"), f.dot(0, 5, 1, gold)
    for x in (-2, 2):
        f.box(x, 3, -5, x, 8, -5, "dark_oak_fence"), f.box(x, 3, 1, x, 8, 1, "dark_oak_fence")
    f.box(-2, 9, -5, 2, 9, 1, a + "_wool"), f.box(-1, 10, -4, 1, 10, 0, a + "_wool")
    f.barrel(0, 3, -2, "village/village_toolsmith")
    f.wheel(3, 2.6, -4, 2.6, "dark_oak_log[axis=x]", gold, gold, twin=True), f.wheel(3, 1.8, 5, 1.8, "dark_oak_log[axis=x]", gold, gold, twin=True)
    f.bar(-3, 2, -4, 3, 2, -4, "iron_block"), f.bar(-3, 2, 5, 3, 2, 5, "iron_block")
    done(b)


@kind("penny_farthing", ROADS)
def penny_farthing(b: Build) -> None:
    """A bicycle with one huge wheel and one tiny."""
    r = b.pick(4, 6, 9)
    metal, gold = brass(b)
    q = b.pick(1, 2, 3)
    cy = r + 1

    def ring(z, y, q, spokes):
        for i in range(120):
            a = i * 6.283 / 120
            b.set(0, y + round(math.sin(a) * q), z + round(math.cos(a) * q), "polished_blackstone")
        for i in range(spokes):
            a = i * 6.283 / spokes
            line(b, (0, y, z), (0, y + math.sin(a) * (q - 1), z + math.cos(a) * (q - 1)), "iron_bars")
        b.set(0, y, z, gold)
    ring(0, cy, r, 8 if r > 4 else 4)
    z2 = -r - q - 1
    ring(z2, q + 1, q, 4)
    for s in (-1, 1):                      # the fork, handles and pedals
        line(b, (s, cy, 0), (s, cy + r + 1, 0), metal), b.set(s * 2, cy + r + 1, 0, "dark_oak_planks"), b.set(s * 2, cy, 0, gold), b.set(s * 2, cy + s, 0, "iron_block")
    b.fill(-1, cy + r + 1, 0, 1, cy + r + 1, 0, metal), b.set(0, cy + r + 1, 1, "ochre_froglight[axis=z]")
    line(b, (0, cy + r + 1, -1), (0, cy + r - 1, -r // 2 - 1), metal), line(b, (0, cy + r - 1, -r // 2 - 1), (0, q + 2, z2), metal, .5 if r > 4 else 0)
    for s in (-1, 1):
        line(b, (s, q + 1, z2), (s, q + 2 + (q > 1), z2), metal)
    b.fill(0, cy + r + 1, -2, 0, cy + r + 1, -2, "brown_wool"), b.set(0, cy + r + 2, -2, b.stair("dark_oak", "north")), b.fill(0, cy + r, -2, 0, cy + r, -2, metal)
    for s in (-1, 1):                      # props, so that it stands
        line(b, (s, cy - 1, 0), (s * 3, 1, 0), "iron_bars")
        b.fill(s * 3, 1, 0, s * 3, 2, 0, "iron_block")
    b.barrel(2, 1, z2, "up", "village/village_toolsmith")
    done(b)


@kind("drill_machine", (*ROADS, "dripstone", "deep_dark"))
def drill_machine(b: Build) -> None:
    """A machine that bores its way to the middle of the earth."""
    f = Mould(b, .75, 1, 1.4)
    metal, gold = brass(b)
    k = f.k
    f.tube(0, 4, -8, 3, 3, metal, inside="air")
    for z in (-8, -4, 0, 3):
        f.tube(0, 4, z, z, 3.2, "polished_deepslate")
    f.tube(0, 4, -7, 2, 2.1, "air"), f.box(-1.8, 2, -7, 1.8, 2, 2, "dark_oak_planks")
    z0, z1 = round(4 * k), round(12 * k)   # the drill
    for z in range(z0, z1 + 1):
        r = 3.4 * k * (1 - (z - z0) / (z1 - z0 + .5))
        for x in range(-6, 7):
            for y in range(1, 13):
                dy = y - 1 - 4 * k
                if math.hypot(x, dy) <= r + .3:
                    twist = (math.atan2(dy, x) / 6.283 * 4 + z / k * .8) % 2
                    b.set(x, y, z, "iron_block" if twist < .8 else "polished_deepslate")
    for s in (-1, 1):                      # tracks
        x = round(3 * k) * s
        for w in (0, s):
            b.fill(x + w, 1, round(-8 * k), x + w, max(2, round(2.6 * k)), round(3 * k), "polished_blackstone"), b.fill(x + w, 2, round(-7 * k), x + w, max(2, round(1.8 * k)), round(2 * k), "gray_concrete")
        for z in range(round(-7 * k), round(2 * k) + 1, 3):
            b.set(x + s, 2, z, gold)
    f.box(-1, 7, -2, 1, 8.6, 1, metal), f.box(-1, 8, 1, 1, 8, 1, "orange_stained_glass"), f.dot(0, 7, 2, "ochre_froglight[axis=z]")
    f.box(-1, 7, -6, -1, 10, -6, "polished_deepslate", twin=True), f.on_top(1, -6, "campfire[lit=true]"), f.on_top(-1, -6, "campfire[lit=true]")
    x, y, z = f.at(0, 3, -8)
    b.fill(x, y, z, x, y + 1, z, "air")
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(x, y + dy, z, sign("iron_door", facing="south", half=half, hinge="left", open=True))
    for i in range(1, y):
        b.set(x, i, z - 1, b.stair("stone_bricks", "south") if i == y - 1 else "stone_bricks")
    f.seat(0, 3, 1, "crimson"), f.chest(1, 3, -5, "west", "abandoned_mineshaft"), f.dot(-1, 3, -5, "furnace[facing=east,lit=true]"), f.dot(-1, 3, -2, "raw_iron_block"), f.lamp(0, 6, -3, hanging=True)
    done(b)


@kind("gyrocopter", (*ROADS, "snowy"))
def gyrocopter(b: Build) -> None:
    """One seat, one engine and a rotor above."""
    f = Mould(b, .75, 1.05, 1.5)
    metal, gold = brass(b)
    a = b.rng.choice(("red", "white", "yellow", "green"))
    f.ball(0, 3, 2, 1.8, 1.6, 3.6, a + "_concrete"), f.box(-1, 3.6, 0, 1, 6, 3, "air"), f.seat(0, 3.4, 0, "dark_oak"), f.box(-1, 4.6, 4, 1, 5.4, 4, "glass")
    f.tube(0, 4, -5, -2, 1.3, metal), f.dot(1, 5.4, -3, "polished_deepslate", twin=True), f.dot(0, 5.4, -4, "polished_deepslate")
    f.box(0, 5, -2, 0, 10, -2, "iron_block"), f.dot(0, 11, -2, gold)
    t = b.rng.uniform(.3, 1.2)
    for a_ in (t, t + 3.1416):
        f.bar(0, 11, -2, math.cos(a_) * 8.4, 11, -2 + math.sin(a_) * 8.4, "spruce_planks", .5 if b.size == "large" else 0)
    f.dot(0, 4, -6, gold), f.box(0, 1, -7, 0, 7, -7, "stripped_oak_log[axis=y]"), f.dot(0, 4, -7, gold)
    f.bar(1.6, 2, -2, 1.6, 2, -9, "iron_bars", twin=True), f.box(-1.6, 2, -9, 1.6, 2, -9, "iron_block"), f.box(1.6, 2, -10, 1.6, 6, -9, a + "_concrete", twin=True), f.box(-1.6, 5, -10, 1.6, 5, -9, a + "_concrete")
    f.bar(0, 1.6, -1, 3, .8, -2, "iron_block", twin=True), f.bar(1.6, 2, -2, 1, 2.6, -1, "iron_block", twin=True), f.wheel(3, 1, -2, 1, "black_concrete", "", gold, twin=True), f.bar(0, 2, 4, 0, .6, 4, "iron_bars"), f.dot(0, 0, 4, "black_concrete")
    f.barrel(0, 3.4, 3, "village/village_toolsmith") if b.size == "large" else None
    b.chest(round(3 * f.k) + 2, 1, 1, "south", "village/village_toolsmith")
    done(b)


@kind("steam_walker", ROADS)
def steam_walker(b: Build) -> None:
    """An iron boiler on long jointed legs, with a cabin and a gun."""
    f = Mould(b, .7, 1, 1.35)
    metal, gold = brass(b)
    h = 9
    for s in (-1, 1):
        lead = 2 if s > 0 else -2
        f.bar(s * 3, h, 0, s * 4, h / 2, lead * 1.4, "iron_block", .8), f.ball(s * 4, h / 2, lead * 1.4, 1.2, 1.2, 1.2, gold), f.bar(s * 4, h / 2, lead * 1.4, s * 4, .5, lead * .6, "polished_deepslate", .7)
        f.box(s * 3, 0, lead * .6 - 2, s * 5, .6, lead * .6 + 2.6, "iron_block")
    f.tube(0, h + 2.4, -4, 3, 3.4, metal, inside="air"), f.tube(0, h + 2.4, -4, -4, 3.5, "polished_deepslate"), f.tube(0, h + 2.4, 3, 3, 3.5, "polished_deepslate")
    f.box(-2, h, -3, 2, h, 2, "dark_oak_planks"), f.box(1.2, h + 2.4, 4, 1.8, h + 3.4, 4, "orange_stained_glass", twin=True), f.box(1.2, h + 2.4, 3, 1.8, h + 3.4, 3, "orange_stained_glass", twin=True)
    f.box(0, h + 1.4, 3, 0, h + 1.4, 6, "polished_deepslate")
    f.box(1.6, h + 5, -2, 1.6, h + 8, -2, "polished_deepslate", twin=True), f.on_top(1.6, -2, "campfire[lit=true]"), f.on_top(-1.6, -2, "campfire[lit=true]")
    f.tube(4.4, h + 2.4, -2, 3, .9, "iron_block", twin=True), f.dot(4.4, h + 2.4, 4, gold, twin=True), f.bar(3, h + 2.4, 0, 4, h + 2.4, 0, gold, twin=True)
    x, y, z = f.at(0, h + 1, -4)
    b.fill(x, y, z, x, y + 1, z, "air")
    b.fill(x, 1, z - 1, x, y - 1, z - 1, "iron_block")
    for i in range(1, y):
        b.set(x, i, z - 2, "ladder[facing=north]")
    f.seat(0, h + 1, 1, "crimson"), f.chest(1, h + 1, -2, "west", "village/village_weaponsmith"), f.dot(-1, h + 1, -2, "furnace[facing=east,lit=true]")
    done(b)


# ---------------------------------------------------------------------------
# among the stars
# ---------------------------------------------------------------------------
def light_of(b: Build) -> tuple:
    """The colour of a ship and that of its engines."""
    return b.rng.choice(("red", "blue", "orange", "purple", "lime", "yellow")), b.rng.choice((("light_blue", "sea_lantern"), ("orange", "shroomlight"), ("magenta", "pearlescent_froglight[axis=y]"), ("lime", "verdant_froglight[axis=y]")))


@kind("star_fighter", STARS)
def star_fighter(b: Build) -> None:
    """A small fast ship with crossed or folded wings."""
    f = Mould(b, .72, 1, 1.22)
    a, (hue, glow) = light_of(b)
    mark, hull_ = a + "_concrete", b.rng.choice(("white_concrete", "light_gray_concrete", "gray_concrete"))
    y = 5
    f.tube(0, y, -8, 3, 1.8, hull_), f.tube(0, y, 3, 12, 1.7, hull_, .5, flat=.8), f.dot(0, y, 13, mark), f.ball(0, y + 1.6, 1, 1.2, 1.2, 2.8, hue + "_stained_glass", hollow=.8), f.dot(0, y + 1, 1, b.stair("polished_blackstone", "north"))
    what = b.rng.choice(("cross", "swept", "ring"))
    if what == "cross":
        for up in (3.6, -3.6):
            f.wings([(1.4, y + up * .2, 0), (9, y + up, -3), (9, y + up, -7), (1.4, y + up * .2, -7)], hull_)
            f.bar(9, y + up, -7, 9, y + up, 4, mark, twin=True), f.dot(9, y + up, 5, "end_rod[facing=south]", twin=True)
            f.tube(3, y + up * .4, -8, -3, 1, "polished_deepslate", twin=True), f.dot(3, y + up * .4, -9, glow, twin=True)
    elif what == "swept":
        f.wings([(1.4, y, 3), (10, y - 2, 6), (10, y - 2, 1), (6, y - 1, -5), (1.4, y, -7)], hull_), f.bar(10, y - 2, 1, 10, y - 2, 8, mark, twin=True)
        f.tube(3.4, y, -8, -2, 1.3, mark, twin=True), f.dot(3.4, y, -9, glow, twin=True), f.wings([(1, y + 1, -4), (3, y + 5, -8), (3, y + 5, -9), (1, y + 1, -8)], mark)
    else:
        for i in range(60):
            t = i * 6.283 / 60
            f.dot(math.cos(t) * 6.6, y + 1.6 + math.sin(t) * 6.6, -4, hull_ if i % 10 else mark), f.dot(math.cos(t) * 6.6, y + 1.6 + math.sin(t) * 6.6, -5, hull_)
        f.bar(1, y, -4, 6.4, y + 1, -4, mark, twin=True), f.bar(0, y, -4, 0, y + 8, -4, mark)
    f.tube(0, y, -9, -8, 1.2, "polished_deepslate"), f.dot(0, y, -10, glow)
    for x, z in ((2, -6), (-2, -6), (0, 6)):
        f.box(x, 0, z, x, y - .6, z, "iron_block", keep=True), f.box(x - .8, 0, z, x + .8, 0, z, "polished_deepslate")
    pad(b), b.chest(b.bounds()[3] - 1, 1, b.bounds()[2] + 1, "south", "village/village_weaponsmith") if b.empty(b.bounds()[3] - 1, 1, b.bounds()[2] + 1) else None
    done(b)


@kind("star_cruiser", STARS)
def star_cruiser(b: Build) -> None:
    """A long ship like a blade, with a bridge on its back and a hall inside."""
    f = Mould(b, .72, 1, 1.35)
    a, (hue, glow) = light_of(b)
    k = f.k
    n, y0 = 10, 4
    grey = (("light_gray_concrete", 7), ("white_concrete", 3), ("smooth_stone", 1))
    for z in range(round(-n * k), round((n + 1) * k) + 1):         # a wedge
        t = (z / k + n) / (2 * n + 1)
        w, h = (1 - t) * 8 * k + .6, (1 - t) * 3.4 * k + .5
        for x in range(-math.ceil(w), math.ceil(w) + 1):
            if abs(x) > w + .3:
                continue
            e = h * (1 - abs(x) / (w + .5))
            up, down = round(e), round(e * .6)
            y = 1 + round(y0 * k)
            for yy in range(y - down, y + up + 1):
                b.set(x, yy, z, a + "_concrete" if yy == y and abs(x) > w - 1 else b.mix(grey))
                if yy == y and abs(x) > w - .8 and z % 3 == 0:
                    b.set(x, yy, z, "sea_lantern")
    y = f.at(0, y0 + 3, 0)[1]
    f.box(-2, y0 + 3, -8, 2, y0 + 5, -4, "light_gray_concrete"), f.box(-1, y0 + 5, -8, 1, y0 + 7, -6, "white_concrete"), f.box(-4, y0 + 7, -8, 4, y0 + 9, -5, "light_gray_concrete"), f.box(-3, y0 + 8, -5, 3, y0 + 8, -5, hue + "_stained_glass"), f.box(-3, y0 + 8, -7, 3, y0 + 8, -6, "air"), f.on_top(0, -7, "lightning_rod[facing=up]"), f.dot(3, y0 + 10, -7, a + "_concrete", twin=True)
    for x in (0, 3.6, -3.6):
        f.tube(x, y0 + .6, -12, -n, 1.3, "polished_deepslate"), f.dot(x, y0 + .6, -12, glow), f.dot(x, y0 + 1.4, -12, glow)
    q, z0, z1 = round(3 * k), round(-8 * k), round(0 * k)          # the hall
    fl = f.at(0, y0 - 1, 0)[1]
    b.fill(-q, fl + 1, z0 + 1, q, fl + 2 + (k > 1), z1, "air"), b.fill(-q, fl, z0 + 1, q, fl, z1, "gray_concrete", keep=True)
    b.fill(0, 1, z1 - 1, 0, fl - 1, z1 - 1, "iron_block")           # a way in from below
    for y in range(1, fl + 1):
        b.set(0, y, z1, "ladder[facing=south]")
    b.set(-q, fl + 1, z0 + 1, "chest[facing=south]"), b.chest(-q, fl + 1, z0 + 1, "south", "end_city_treasure"), b.bed(q, fl + 1, z0 + 1, "south"), b.set(q, fl + 1, z1, "crafting_table"), b.set(-q, fl + 1, z1, "lectern[facing=east]")
    for x, z in ((3, -7), (-3, -7), (0, 6)):
        f.box(x, 0, z, x, y0, z, "iron_block", keep=True), f.box(x - 1, 0, z - 1, x + 1, 0, z + 1, "polished_deepslate")
    pad(b), done(b)


@kind("space_freighter", STARS)
def space_freighter(b: Build) -> None:
    """A cargo ship with containers on its back and a cabin in front."""
    w, n = b.pick(2, 3, 4), b.pick(14, 20, 28)
    a, (hue, glow) = light_of(b)
    y, box = b.pick(3, 4, 5), b.pick(3, 5, 7)
    b.fill(-w, y, 0, w, y, n - 5, "gray_concrete"), b.fill(-1, y + 1, 0, 1, y + 1, n - 5, "iron_block")
    z = 2
    dyes = b.rng.sample(DYES, 8)
    i = 0
    while z + box <= n - 5:
        for s in (-1, 1):
            c = dyes[i % 8] + ("_concrete" if i % 2 else "_terracotta")
            i += 1
            x0, x1 = sorted((s, s * (w + 1)))
            b.fill(x0, y + 1, z, x1, y + 3 + (w > 2), z + box - 2, c)
            if w > 2:
                b.fill(x0 + 1, y + 2, z + 1, x1 - 1, y + 2 + (w > 2), z + box - 3, "air"), b.fill(s * 2, y + 2, z + box - 2, s * 2, y + 3, z + box - 2, "air")
                b.chest(s * 2, y + 2, z + 1, "south", "village/village_mason") if b.chance(.5) else b.set(s * 2, y + 2, z + 1, b.rng.choice(("raw_iron_block", "hay_block[axis=y]", "barrel[facing=up]")))
        b.fill(0, y + 2, z, 0, y + 3 + (w > 2), z, "iron_block"), b.set(0, y + 4 + (w > 2), z, "red_stained_glass")
        z += box
    c0 = n - 5                             # the cabin
    b.fill(-w, y, c0, w, y + 4, n - 1, a + "_concrete"), b.fill(-w + 1, y, n, w - 1, y + 2, n, a + "_concrete"), b.fill(-w + 1, y + 1, c0 + 1, w - 1, y + 3, n - 1, "air"), b.fill(-w + 1, y + 2, n, w - 1, y + 3, n, hue + "_stained_glass"), b.set(-w, y + 3, n - 1, hue + "_stained_glass"), b.set(w, y + 3, n - 1, hue + "_stained_glass")
    b.fill(-w, y + 4, n, w, y + 4, n, "white_concrete"), seat(b, -1, y + 1, n - 2, "polished_blackstone"), seat(b, 1, y + 1, n - 2, "polished_blackstone"), b.chest(0, y + 1, c0 + 1, "south", "village/village_cartographer")
    zz = n - 3
    b.fill(w, y + 1, zz, w, y + 2, zz, "air")
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(w, y + 1 + dy, zz, sign("iron_door", facing="west", half=half, hinge="left", open=True))
    for yy in range(1, y + 1):
        b.set(w + 1, yy, zz - 1, "iron_block"), b.set(w + 1, yy, zz, "ladder[facing=south]")
    r = b.pick(1, 1.4, 2)                  # engines
    for s in (-1, 1):
        x = s * (w + 1 + round(r))
        for z in range(-1, b.pick(4, 6, 9)):
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    if math.hypot(dx, dy) <= r + .3:
                        b.set(x + dx, y + 1 + dy, z, (glow if math.hypot(dx, dy) < r else "polished_deepslate") if z == -1 else "white_concrete" if z % 4 else a + "_concrete")
        b.fill(s * w, y, 1, x, y, 3, "gray_concrete")
        for z in (1, n - 7):
            b.fill(s * w, 1, z, s * w, y - 1, z, "iron_block"), b.fill(s * w - 1, 1, z - 1, s * w + 1, 1, z + 1, "polished_deepslate")
    b.fill(0, 1, n - 1, 0, y - 1, n - 1, "iron_block")
    pad(b), done(b)


@kind("hover_bike", STARS)
def hover_bike(b: Build) -> None:
    """A motorcycle without wheels that hangs over its charging plate."""
    f = Mould(b, .75, 1.1, 1.45)
    a, (hue, glow) = light_of(b)
    body = a + "_concrete"
    y = 3
    f.tube(0, y, -7, -2, 1.4, "gray_concrete"), f.tube(0, y, -8, -8, 1, glow), f.ball(0, y + .6, 1, 1.4, 1.5, 4, body), f.tube(0, y, 4, 9, 1.3, body, .4)
    f.box(0, y + 2, -4, 0, y + 2, -1, "black_wool"), f.dot(0, y + 3, -4, "black_wool"), f.bar(0, y + 2, 2, 0, y + 4, 1, "iron_block"), f.box(-2, y + 4, 1, 2, y + 4, 1, "polished_deepslate"), f.box(-1, y + 1, 3, 1, y + 4, 3, hue + "_stained_glass")
    f.wings([(1, y, 5), (4, y - 1, 7), (4, y - 1, 5), (1, y, 3)], body), f.wings([(1, y, -3), (4, y - 1, -5), (4, y - 1, -8), (1, y, -6)], body)
    f.bar(4, y - 1, 5, 4, y - 1, 7, glow, twin=True), f.bar(4, y - 1, -8, 4, y - 1, -5, glow, twin=True), f.bar(0, y, 8, 0, y, 10, glow)
    for z in (-5, 1, 6):
        x, y1, z1 = f.at(0, y - 1, z)
        for yy in range(1, y1 + 9):
            if b.empty(x, yy, z1):
                b.set(x, yy, z1, hue + "_stained_glass")
            else:
                break
    pad(b, 1, glow), done(b)


@kind("star_walker", (*STARS, *NETHER))
def star_walker(b: Build) -> None:
    """A walking fortress on six legs, with a dome and lamps."""
    f = Mould(b, .72, 1, 1.35)
    a, (hue, glow) = light_of(b)
    h = 7
    for z in (-6, 0, 6):                   # legs like a spider's
        out = 8 if z == 0 else 7
        f.bar(3, h, z * .7, out - 1, h + 3, z * 1.1, "light_gray_concrete", .7, twin=True), f.ball(out - 1, h + 3, z * 1.1, 1.1, 1.1, 1.1, a + "_concrete", twin=True), f.bar(out - 1, h + 3, z * 1.1, out + 1, 0, z * 1.4, "gray_concrete", .5, twin=True)
        f.box(out, 0, z * 1.4 - .6, out + 1.6, 0, z * 1.4 + .6, "polished_deepslate", twin=True)
    f.ball(0, h + .6, 0, 4.4, 2.2, 6.4, "white_concrete"), f.box(-2, h, -4, 2, h + 3, 3, "air"), f.box(-2, h, -4, 2, h, 3, "gray_concrete")
    f.ball(0, h + 2.6, 1, 2.8, 2.8, 3.4, hue + "_stained_glass", hollow=.9, keep=True)
    f.box(3.4, h + 1, -3, 4.2, h + 1, 3, a + "_concrete", twin=True), f.dot(2, h + .6, 6, glow, twin=True), f.dot(0, h + .6, 7, "sea_lantern")
    x, y, z = f.at(0, h, -3)
    b.fill(x, 1, z - 1, x, y - 1, z - 1, "iron_block")
    for i in range(1, y + 1):
        b.set(x, i, z, "ladder[facing=south]")
    f.seat(0, h + 1, 2, "polished_blackstone"), f.chest(2, h + 1, -2, "west", "village/village_weaponsmith"), f.dot(-2, h + 1, -2, "crafting_table")
    done(b)


@kind("moon_lander", STARS)
def moon_lander(b: Build) -> None:
    """The lander of the first flights, wrapped in gold, with a flag."""
    f = Mould(b, .75, 1.05, 1.55)
    foil = (("gold_block", 5), ("raw_gold_block", 1), ("yellow_terracotta", 1))
    f.drum(0, 0, 4, 3, 5, foil), f.drum(0, 0, 1.4, 1, 2, "polished_deepslate"), f.drum(0, 0, 1, 1, 1, "gray_concrete")
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f.bar(x * 3.6, 5, z * 3.6, x * 7, .5, z * 7, "iron_block"), f.bar(x * 3.6, 3, z * 3.6, x * 6, 1.6, z * 6, "iron_bars"), f.drum(x * 7, z * 7, 1, 0, 0, "gold_block")
    f.drum(0, 0, 3.4, 6, 10, "light_gray_concrete"), f.drum(0, 0, 2.2, 6, 9, "air"), f.ball(0, 8, 2.6, 1.8, 1.8, 1.4, "white_concrete"), f.box(-1, 7, 1, 1, 9, 2, "air")
    f.dot(1, 9, 4, "black_stained_glass", twin=True), f.eye(1, 8.6, 4, "black_stained_glass"), f.box(3, 7, -1, 3.6, 8, 1, "gold_block", twin=True), f.box(-1, 11, -1, 1, 11, 1, "white_concrete")
    x, y, z = f.at(0, 6, 3)
    zf = max(p[2] for p in b.cells if p[0] == 0 and p[1] == y)
    b.fill(0, y, 1, 0, y + 1, zf, "air"), b.fill(-1, y - 1, 0, 1, y - 1, zf + 1, "gold_block")
    for i in range(1, y):
        b.set(0, i, zf + 1, "iron_block" if i < y - 1 else "gold_block"), b.set(0, i, zf + 2, "ladder[facing=south]")
    f.ball(0, 13, -2, 1.6, .6, 1.6, "white_concrete"), f.box(0, 12, -1, 0, 12, -1, "iron_block"), f.on_top(1, 1, "lightning_rod[facing=up]")
    b.set(-round(1.4 * f.k), y, 0, "lever[face=floor,facing=north,powered=false]"), b.chest(0, y, -round(1.6 * f.k), "south", "village/village_cartographer")
    x, z = round(6 * f.k), round(5 * f.k)  # the flag
    dye = b.rng.choice(("red", "blue", "white", "light_blue"))
    b.fill(x, 1, z, x, b.pick(5, 6, 8), z, "iron_bars"), b.fill(x + 1, b.pick(4, 5, 6), z, x + b.pick(2, 3, 4), b.pick(5, 6, 8), z, dye + "_wool")
    done(b)


@kind("escape_pod", (*STARS, "swamp"))
def escape_pod(b: Build) -> None:
    """A capsule that came down on its parachute and tore up the ground."""
    f, st = Mould(b, .75, 1.05, 1.5), b.style
    a, (hue, glow) = light_of(b)
    k = f.k
    f.drum(0, 0, 6.6, 0, 0, (("coarse_dirt", 2), (st.under if st.under not in B.FALLING else "stone", 2), ("blackstone", 1)) if st.key != "end" else "end_stone")
    for i in range(26):                    # a wall of earth around
        t = i * 6.283 / 26
        x, z = round(math.cos(t) * 6.4 * k), round(math.sin(t) * 6.4 * k)
        b.fill(x, 1, z, x, b.rng.randint(1, b.pick(1, 2, 3)), z, "end_stone" if st.key == "end" else "coarse_dirt") if not (z > 0 and abs(x) < 3) else None
    f.drum(0, 0, 4, 0, 1, "polished_deepslate"), f.drum(0, 0, 3.8, 2, 3, "white_concrete"), f.drum(0, 0, 3.2, 4, 5, "white_concrete"), f.drum(0, 0, 2.4, 6, 7, a + "_concrete"), f.drum(0, 0, 1.4, 8, 8, "gray_concrete")
    f.drum(0, 0, 2.6, 2, 3, "air"), f.drum(0, 0, 2, 4, 5, "air"), f.drum(0, 0, 3.8, 3, 3, a + "_concrete", inner=3)
    y = f.at(0, 2, 0)[1]
    b.fill(0, y, 1, 0, y + 1, round(4 * k), "air"), b.fill(0, 1, round(4 * k), 0, y - 1, round(4 * k), "polished_deepslate"), b.set(0, y - 1, round(4 * k) + 1, b.stair("polished_deepslate", "north") if y > 2 else b.stair("polished_deepslate", "north"))
    for i in range(1, y - 1):
        b.set(0, i, round(4 * k) + 1, "polished_deepslate")
    for s in (-1, 1):
        far = max((p[0] for p, c in b.cells.items() if p[1] == y + 1 and p[2] == 0 and c != B.AIR), default=3)
        b.set(s * far, y + 1, 0, hue + "_stained_glass")
    b.chest(-1, y, -1, "south", "end_city_treasure"), b.set(1, y, -1, b.stair("polished_blackstone", "north")), b.set(0, y, -round(2 * k), "sea_lantern")
    top = max(p[1] for p in b.cells)       # the parachute hangs behind
    b.fill(0, top + 1, 0, 0, top + round(2 * k), 0, "chain[axis=y]")
    cy = top + round(2 * k) + 1
    for i in range(6):
        t = i * 6.283 / 6
        line(b, (0, cy, 0), (math.cos(t) * 5 * k, cy + 4 * k, math.sin(t) * 5 * k), "white_wool" if i % 2 else "light_gray_wool")
    for x in range(-10, 11):
        for z in range(-10, 11):
            d = math.hypot(x, z)
            if d <= 6 * k:
                b.set(x, round(cy + 4 * k + 2.6 * k * math.sqrt(max(0, 1 - (d / (6.2 * k)) ** 2))), z, (a if int((math.atan2(z, x) + 3.1416) / 1.0472) % 2 else "white") + "_wool")
    b.fill(0, cy, 0, 0, round(cy + 6 * k), 0, "white_wool", keep=True)
    done(b)
