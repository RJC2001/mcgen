"""Pirates: their ship, their tavern, their gold and what pulls them under."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import Room, furnish, surroundings
from .shapes import blob, dress, land, line, rock

ISLES = ("beach", "jungle", "mangrove", "swamp", "savanna", "plains")
SEA = ("ocean", "beach")
GOLD = "buried_treasure"


def cannon(b: Build, x, y, z, way: str) -> None:
    """A gun on a carriage; ``way`` is where it points."""
    dx, _, dz = B.SIDES[way]
    b.set(x, y, z, b.stair(b.style.floor, way)), b.set(x + dx, y, z + dz, "polished_blackstone")
    b.set(x + 2 * dx, y, z + 2 * dz, muzzle(way))
    b.set(x - dx, y, z - dz, "polished_blackstone_button[face=floor,facing=north]") if B.is_full(b.get(x - dx, y - 1, z - dz).name) and b.empty(x - dx, y, z - dz) else None


def muzzle(way: str) -> str:
    """The barrel of a gun: a log of dark stone lying along."""
    return "polished_basalt[axis=%s]" % ("x" if way in ("west", "east") else "z")


def jolly_roger(b: Build, x, y, z) -> None:
    """A black flag with a skull, on a pole at ``x``."""
    for i, row in enumerate(("#######", "##WWW##", "#W.W.W#", "##WWW##", "##W.W##", "#######")):
        for j, c in enumerate(row):
            b.set(x + 1 + j, y - i, z, "white_wool" if c == "W" else "black_wool")


@kind("pirate_ship", SEA, "surface")
def pirate_ship(b: Build) -> None:
    from .sites import ship
    dress(b, dye="black", dye2="black" if b.chance(.5) else "red", floor="spruce" if b.style.floor == "birch" else b.style.floor, trim="dark_oak")
    ship(b)
    deck, beam, long = b.pick(1, 2, 3), b.pick(2, 3, 4), b.pick(15, 22, 28)
    for (x, y, z), cloth in list(b.cells.items()):            # black sails with a white stripe
        if cloth.name.endswith("_wool"):
            b.set(x, y, z, "white_wool" if x == 0 else "black_wool")
    for z in range(6, long - 6, 4):
        for s in (-1, 1):
            for x in range(beam + 1, 0, -1):
                if not b.empty(s * x, deck + 1, z):
                    b.set(s * x, deck + 1, z, "polished_blackstone"), b.set(s * (x + 1), deck + 1, z, "polished_basalt[axis=x]")
                    break
    z = max(z for x, y, z in b.cells if x == 0 and y == deck + 1 and not b.empty(x, y, z))
    if b.empty(0, deck + 2, z) and B.is_full(b.get(0, deck + 1, z).name):
        b.set(0, deck + 2, z, "skeleton_skull[rotation=0]")


@kind("hull_tavern", ISLES)
def hull_tavern(b: Build) -> None:
    """A tavern under a ship turned upside down."""
    st = b.style
    r, long = b.pick(4, 5, 6), b.pick(12, 17, 23)
    dark = st.trim if st.trim in B.WOODS else "dark_oak"
    m = long / 2
    for z in range(0, long + 1):
        t = (z - m) / m
        w = r * (1 - max(0, t) ** 3 * .5 - max(0, -t) ** 4 * .7)
        high = round(r * 1.15)
        for x in range(-r, r + 1):
            if abs(x) > w + .3:
                continue
            q = abs(x) >= w - .7
            b.set(x, 0, z, b.mix(b.aged(st.base)) if q else B.full(st.floor))
            end = z in (0, long)
            for y in range(1, high + 5):
                far = math.hypot(x / (w + .3), max(0, y - 3) / (high + .5))
                if far > 1:
                    break
                skin = far > 1 - 1.15 / w or q
                b.set(x, y, z, (b.post() if y < 4 and z % 4 == 0 else B.full(dark if y % 2 else st.floor)) if skin or end else "air")
        for y in range(1, high + 6):
            if b.empty(0, y, z) and (0, y, z) not in b.cells:
                b.set(0, y, z, b.post("z", dark))                 # the keel
                break
    for z in range(2, long - 1, 4):
        for s in (-1, 1):
            x = next((x for x in range(r, 0, -1) if (s * x, 2, z) in b.cells), 0)
            b.set(s * x, 2, z, st.glass)
    b.fill(-1, 1, long, 1, 3, long, B.full(dark)), b.door(0, 1, long)
    room = Room(b, -r + 2, 2, r - 2, long - 2, 1, 4)
    for z in range(4, long):
        room.keep(0, z)
    for x in range(-r + 2, r - 1):         # the bar
        if x != r - 2:
            b.set(x, 1, 4, b.stair(st.floor, "north", "top")), room.keep(x, 4), room.keep(x, 3), room.keep(x, 5)
    b.set(-1, 2, 4, "candle[candles=3,lit=true]"), b.set(1, 2, 4, "cake")
    b.barrel(-1, 1, 2, "up", "shipwreck_supply"), b.barrel(0, 1, 2, "south", "shipwreck_supply"), b.chest(1, 1, 2, "south", "shipwreck_treasure")
    for z in range(7, long - 2, 4):
        for s in (-1, 1):
            x = s * (r - 2)
            b.set(x, 1, z, b.fence()), b.set(x, 2, z, st.dye + "_carpet"), b.set(x, 1, z + 1, b.stair(st.floor, "south")), b.set(x, 1, z - 1, b.stair(st.floor, "north"))
    y = next(y for y in range(4, 20) if not b.empty(0, y, round(m)))
    b.lamp(0, y - 1, round(m), hanging=True)
    pole = next(y for y in range(4, 20) if (0, y + 1, long - 2) not in b.cells)
    tall = pole + b.pick(7, 8, 9)
    b.fill(0, pole + 1, long - 2, 0, tall, long - 2, b.fence()), jolly_roger(b, 0, tall, long - 2)
    b.entry = (0, long + 1)
    surroundings(b, 3, trees=1)


@kind("skull_rock", (*ISLES, "mountains", "badlands", "soul_valley", "basalt"))
def skull_rock(b: Build) -> None:
    """A cave of treasure behind stone teeth."""
    r = b.pick(6, 8, 11)
    stuff = rock(b)
    cy = round(r * 1.05)
    blob(b, 0, cy, -1, r, r * .95, r, stuff, hollow=2, inside="air")
    blob(b, 0, round(r * .35), 1, r * .72, r * .5, r * .85, stuff, keep=True, hollow=1.6)
    for (x, y, z) in [p for p in b.cells if p[1] < 0]:
        b.drop(x, y, z)
    b.disc(0, 0, round(r * .75), 0, 0, stuff), b.disc(0, 0, r * .5, 1, 4, "air")
    e = max(1.6, r * .27)
    for s in (-1, 1):                      # the eyes glow
        blob(b, s * r * .42, cy + r * .1, r * .85, e, e, r * .5, "air")
        x, y, z = s * round(r * .42), round(cy + r * .1 - e), round(r * .5)
        b.set(x, y, z, "netherrack"), b.set(x, y + 1, z, "shroomlight")
    for y in range(3):                     # the nose
        for x in range(-(2 - y) // 2 - (y < 2), (2 - y) // 2 + (y < 2) + 1):
            for z in range(round(r * .5), r + 3):
                if abs(x) <= 1 - y // 2:
                    b.set(x, cy - round(r * .42) + y, z, "air", keep=False)
    w = b.pick(2, 3, 4)
    front = max(z for (x, y, z), s in b.cells.items() if x == 0 and y == 2 and s != B.AIR)
    for x in range(-w, w + 1):             # a mouth with teeth
        for z in range(1, front + 2):
            for y in range(1, 4):
                b.set(x, y, z, "air")
        if x % 2 == w % 2:
            b.set(x, 3, front, "bone_block[axis=y]"), b.set(x, 4, front, b.mix(stuff), keep=True), b.set(x, 1, front, "bone_block[axis=y]") if abs(x) > 1 else None
    b.fill(-w, 0, 1, w, 0, front + 1, "gravel")
    k = max(2, int(r * .45))
    for _ in range(b.pick(4, 9, 16)):      # gold in heaps
        x, z = b.rng.randint(-k, k), b.rng.randint(-k, 1)
        if b.empty(x, 1, z) and (x or z < 0) and B.is_full(b.get(x, 0, z).name):
            b.set(x, 1, z, b.rng.choice(("gold_block", "raw_gold_block", "light_weighted_pressure_plate", "decorated_pot[facing=south]")))
    b.chest(0, 1, -k, "south", GOLD), b.chest(-k + 1, 1, 0, "east", "shipwreck_treasure"), b.set(0, 1, 0, "campfire[lit=true]")
    for x, z in ((0, -k), (-k + 1, 0), (0, 0)):
        b.set(x, 0, z, b.mix(stuff))
    b.entry = (0, front + 2)
    surroundings(b, 2, trees=2, lamps=0)


@kind("cannon_fort", ISLES)
def cannon_fort(b: Build) -> None:
    """A round battery that watches over the bay."""
    st = b.style
    r, h = b.pick(6, 8, 11), b.pick(4, 5, 6)
    stone = b.aged(st.stone if st.flat else "stone_bricks")
    b.disc(0, 0, r, 0, h, stone), b.disc(0, 0, r - 3, 1, h - 1, "air"), b.disc(0, 0, r - 3, 0, 0, B.full(st.floor))
    b.disc(0, 0, r, h + 1, h + 1, stone, inner=r - .9)
    n = b.pick(5, 8, 12)
    for i in range(n):
        a = i * 2 * math.pi / n + math.pi / 2
        x, z = math.cos(a), math.sin(a)
        way = max(B.SIDES, key=lambda s: B.SIDES[s][0] * x + B.SIDES[s][2] * z)
        px, pz = round(x * (r - 1.4)), round(z * (r - 1.4))
        dx, _, dz = B.SIDES[way]
        b.fill(px + dx, h + 1, pz + dz, px + 3 * dx, h + 1, pz + 3 * dz, "air") if i else None
        if i:
            cannon(b, px, h + 1, pz, way)
    for x in range(-r, r + 1):             # merlons
        for z in range(-r, r + 1):
            if b.get(x, h + 1, z) != B.AIR and math.hypot(x, z) > r - .9 and (x + z) % 2 == 0 and "polished" not in b.get(x, h + 1, z).name and B.is_full(b.get(x, h + 1, z).name):
                b.set(x, h + 2, z, b.mix(stone))
    b.fill(-1, 1, r - 3, 1, 3, r, "air"), b.fill(0, 1, r - 3, 0, 2, r, "air")
    for y in range(1, h + 1):
        b.set(0, y, -r + 4, "ladder[facing=south]"), b.set(0, y, -r + 3, b.mix(stone))
    b.fill(0, h + 1, 0, 0, h + b.pick(9, 11, 13), 0, b.fence()), jolly_roger(b, 0, h + b.pick(9, 11, 13), 0)
    b.set(0, h, 0, b.mix(stone))
    k = int((r - 3) * .7)
    room = Room(b, -k, -k, k, k, 1, h - 1)
    for z in range(-r + 3, r):
        room.keep(0, z)
    furnish(room, ["chest:shipwreck_supply", "barrel:shipwreck_supply", "bed:black", "tnt", "tnt", "chest:shipwreck_treasure", "coal_block", "cartography_table", "bed:red"])
    for s in (-1, 1):
        b.set(s, 3, 0, "lantern[hanging=true]") if h == 4 else b.set(s, h - 1, 0, "lantern[hanging=true]")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1)


@kind("crows_nest", ISLES)
def crows_nest(b: Build) -> None:
    """A mast set up on land to look for sails."""
    st = b.style
    tall = b.pick(14, 20, 24)
    r = b.pick(3, 4, 5)
    b.disc(0, 0, r, 0, 0, b.aged(st.base)), b.disc(0, 0, r - 1, 1, 1, B.full(st.floor))
    b.fill(0, 1, 0, 0, tall + 4, 0, b.post())
    for y in range(2, tall + 2):
        b.set(0, y, 1, "ladder[facing=south]")
    for y, q in ((tall // 2, 2), (tall, b.pick(2, 3, 3))):       # baskets
        b.disc(0, 0, q, y, y, B.full(st.floor)), b.disc(0, 0, q, y + 1, y + 1, b.fence(), inner=q - .9)
        b.set(0, y, 1, "ladder[facing=south]"), b.set(0, y + 1, 1, "ladder[facing=south]") if y < tall else None
        b.lamp(q - 1, y + 1, 0)
    b.barrel(-1, tall + 1, 0, "up", "shipwreck_map"), b.set(-1, tall // 2 + 1, 0, "barrel[facing=up]")
    for i in range(4):                     # ropes down to pegs
        dx, dz = ((1, 1), (-1, 1), (1, -1), (-1, -1))[i]
        reach = b.pick(5, 7, 9)
        line(b, (dx, tall // 2 - 1, dz), (dx * reach, 1, dz * reach), b.fence(), keep=True)
        b.set(dx * reach, 0, dz * reach, B.full(st.base))
        b.set(dx * reach, 1, dz * reach, b.post())
    jolly_roger(b, 0, tall + 4, 0) if tall + 4 - 6 > tall - 4 else None
    b.chest(1, 2, -1, "south", "shipwreck_supply"), b.set(-1, 2, -1, "barrel[facing=up]")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1)


@kind("treasure_dig", ISLES)
def treasure_dig(b: Build) -> None:
    """X marked the spot."""
    st = b.style
    r = b.pick(6, 8, 11)
    land(b, r, lambda x, z, far: b.pick(2, 3, 4) * (1 - far) * (math.sin(x * .7) * .5 + .8) if math.hypot(x, z) > r * .45 else 0)
    q, deep = b.pick(2, 3, 3), b.pick(3, 4, 6)
    soil = st.under if st.under not in ("sandstone",) else "sandstone"
    b.fill(-q - 1, -deep - 1, -q - 1, q + 1, -1, q + 1, [(soil, 4), ("stone", 1)]), b.fill(-q, -deep, -q, q, 3, q, "air")
    for x in (-q, q):
        for z in (-q, q):
            b.fill(x, -deep, z, x, 1, z, b.post())
    b.ring(-q, -q, q, q, 0, 0, b.beam("x"))
    for y in range(-deep, 1):
        b.set(-q + 1, y, -q, "ladder[facing=south]"), b.set(-q + 1, y, -q - 1, B.full(st.floor))
    b.chest(0, -deep, 0, "south", GOLD), b.set(1, -deep, 0, "gold_block"), b.set(-1, -deep, 0, "skeleton_skull[rotation=2]"), b.set(0, -deep, -1, "gold_block")
    b.set(1, -deep, 1, "light_weighted_pressure_plate")
    b.fill(q + 1, 1, 0, q + 1, 4, 0, b.post()), b.fill(0, 5, 0, q + 1, 5, 0, b.post("x")), b.set(q + 1, 0, 0, B.full(st.floor))        # a hoist
    for y in range(-deep + 3, 5):
        b.set(0, y, 0, "chain[axis=y]")
    b.set(0, -deep + 2, 0, "iron_block") if deep > 3 else None
    for i in range(-2, 3):                 # the mark, and the map that led here
        for s in (-1, 1):
            x, z = i, s * i + q + 4
            if abs(i) <= 2 and z < r + 1:
                b.set(x, 0, z, "red_terracotta"), b.fill(x, 1, z, x, 3, z, "air")
    b.set(-q - 2, 0, 1, B.full(st.floor)), b.fill(-q - 2, 1, 1, -q - 2, 4, 1, "air"), b.set(-q - 2, 1, 1, "cartography_table")
    b.barrel(-q - 2, 1, -1, "up", "shipwreck_supply"), b.set(-q - 2, 0, -1, B.full(st.floor))
    b.entry = None
    surroundings(b, 2, trees=2, lamps=0)


@kind("kraken", SEA, "surface")
def kraken(b: Build) -> None:
    """Arms out of the deep around a small ship."""
    skin, pale = b.rng.choice((("purple_terracotta", "pink_terracotta"), ("red_terracotta", "pink_terracotta"), ("dark_prismarine", "prismarine"), ("magenta_terracotta", "white_terracotta")))
    r, high = b.pick(7, 9, 12), b.pick(9, 13, 17)
    hr = b.pick(2.6, 3.4, 4.4)
    blob(b, 0, 1, -r + hr - 1, hr, hr * 1.25, hr, skin)          # the head
    for s in (-1, 1):
        x, z = s * round(hr * .55), round(-r + hr * 2 - 1.4)
        for q in (z + 1, z, z - 1):
            if not b.empty(x, 2, q):
                b.set(x, 2, q, "ochre_froglight[axis=y]"), b.set(x, 3, q, "black_concrete") if b.size != "small" else None
                break
    n = b.pick(4, 6, 7)
    for i in range(n):                     # arms that rise and curl inwards
        a = math.pi * (-.2 + 1.4 * i / (n - 1))
        tall, bend = high * b.rng.uniform(.65, 1), b.rng.uniform(-.5, .5)
        for t in range(0, 121):
            t /= 120
            far = r * (1 - .75 * max(0, t - .45) ** 1.3 * 1.6)
            y = -3 + (tall + 3) * math.sin(min(1, t * 1.35) * math.pi / 2) - max(0, t - .74) * tall * 1.1
            c = a + bend * t
            q = 1.5 * (1 - t) + .15
            blob(b, math.cos(c) * far, y, math.sin(c) * far, q, q, q, skin if q < .8 or round(t * 30) % 3 else pale)
    k = b.pick(4, 5, 7)                    # the ship breaks in two
    for z in range(-k, k + 1):
        w = round(b.pick(1, 2, 2) * (1 - (abs(z) / k) ** 3) + .2)
        y = round(abs(z) * -.35 + 1.5)
        b.fill(-w, y, z, w, y, z, "spruce_planks", keep=True)
        for x in (-w, w):
            b.set(x, y + 1, z, "dark_oak_planks", keep=True), b.set(x, y + 2, z, "spruce_fence", keep=True) if b.chance(.7) else None
        for x in range(-w, w + 1):
            b.set(x, y - 1, z, "dark_oak_planks", keep=True)
    b.fill(0, 2, 0, 0, b.pick(6, 8, 10), 0, "spruce_log[axis=y]", keep=True)
    b.fill(-2, b.pick(4, 5, 7), 1, 2, b.pick(5, 7, 9), 1, "white_wool", keep=True)
    b.fill(0, -4, 0, 0, 0, 0, "dark_oak_planks", keep=True)
    b.chest(0, 2, 2, "south", "shipwreck_treasure") if B.is_full(b.get(0, 1, 2).name) else None
    b.entry = None
