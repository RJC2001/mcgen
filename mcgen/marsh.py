"""Misty marshes: huts on stilts, beasts with many heads and idols in the mud."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .kit import climb
from .parts import Room, furnish, plant, surroundings
from .shapes import blob, line, pool, round_cells

WET = ("swamp", "mangrove", "jungle", "lush_caves", "dark_forest", "mushroom")
STORE, OLD = "jungle_temple", "simple_dungeon"
SCALE = [("green_terracotta", 3), ("lime_terracotta", 2), ("dark_prismarine", 1)]
BELLY = [("yellow_terracotta", 3), ("lime_terracotta", 1)]
NECK = [("lime_terracotta", 3), ("green_terracotta", 1)]
STONE = [("mossy_cobblestone", 3), ("mossy_stone_bricks", 3), ("cracked_stone_bricks", 1)]
MUD = [("packed_mud", 3), ("mud_bricks", 3), ("mossy_cobblestone", 1)]


def bog(b: Build, r: float, wet: float, cx: int = 0, cz: int = 0) -> None:
    """Muddy ground with a pool in it."""
    st = b.style
    b.disc(cx, cz, r, -1, -1, "mud"), b.disc(cx, cz, r, 0, 0, [(st.ground, 3), ("mud", 2), ("moss_block", 1)])
    pool(b, round_cells(wet, .8, b, cx, cz), 0, "water", [("mud", 3), ("clay", 1)])


def reeds(b: Build, r: int) -> None:
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if not b.empty(x, 1, z) or math.hypot(x, z) > r:
                continue
            if b.get(x, 0, z).name == "water" and b.chance(.1):
                b.set(x, 1, z, "lily_pad")
            elif b.get(x, 0, z).name in ("grass_block", "moss_block") and b.chance(.22):
                plant(b, x, 1, z, b.rng.choice(("fern", "blue_orchid", "tall_grass", "brown_mushroom")))


def snake(b: Build, points, r0: float, r1: float, stuff=None) -> None:
    """A body along the points, thinner towards its end."""
    n = len(points) - 1
    for i in range(n):
        line(b, points[i], points[i + 1], stuff or SCALE, r0 + (r1 - r0) * i / max(1, n - 1))


def maw(b: Build, x: int, y: int, z: int, k: int = 0) -> None:
    """A serpent's head that looks south."""
    w = 1 + k
    b.fill(x - w, y, z, x + w, y, z + 3 + k, SCALE), b.fill(x - w, y + 1, z, x + w, y + 1, z + 1 + k, "black_concrete" if k else SCALE), b.fill(x - w, y + 2, z - 1, x + w, y + 2 + k, z + 3 + k, SCALE), b.fill(x - w, y, z - 1, x + w, y + 2, z, SCALE)
    b.fill(x, y + 1, z + 1, x, y + 1, z + 4 + k, "red_concrete")
    for s in (-1, 1):
        b.set(x + s * w, y + 1, z + 3 + k, "bone_block[axis=y]"), b.set(x + s * w, y + 3 + k, z + 1, "shroomlight")


@kind("lizard_hut", WET)
def lizard_hut(b: Build) -> None:
    """A round hut of reeds on stilts above the water."""
    st = b.style
    r, y, h = b.pick((3, 3, 4), (4, 4, 4), (5, 4, 5))
    bog(b, r + 4, r + 1.5)
    wood = st.post if st.post in B.WOODS else "mangrove"
    for a in range(6):
        x, z = round(math.cos(a * math.pi / 3) * r), round(math.sin(a * math.pi / 3) * r)
        b.fill(x, -1, z, x, y, z, b.post("y", wood))
    b.disc(0, 0, r + 1.3, y, y, B.full(st.floor)), b.disc(0, 0, r, y + 1, y + h, "air")
    b.disc(0, 0, r, y + 1, y + h - 1, [("bamboo_mosaic", 3), ("moss_block", 1), (B.full(st.floor), 1)], inner=r - .9)
    for i in range(r + 3):                 # a roof of reeds
        b.disc(0, 0, r + 1.8 - i, y + h + i, y + h + i, [("hay_block[axis=y]", 4), ("moss_block", 1)])
    b.set(0, y + h + r + 1, 0, "bone_block[axis=y]")
    for x in (-r, r):
        b.fill(x, y + 2, 0, x, y + 2, 0, "air")
    b.fill(0, y + 1, r, 0, y + 2, r, "air")
    z = r + 2
    b.fill(0, 0, z - 1, 0, y, z - 1, b.post("y", wood)), climb(b, 0, z, 1, y), b.set(0, 0, z, "mud"), b.set(0, y + 1, z - 1, "air")
    room = Room(b, -r + 1, -r + 1, r - 1, r - 1, y + 1, h - 1)
    for zz in range(0, r + 1):
        room.keep(0, zz)
    furnish(room, ["lamp", "bed:green", "chest:" + STORE, "barrel:" + STORE, "crafting_table", "pots", "brewing_stand"][:b.pick(4, 6, 7)])
    for s in (-1, 1):
        b.fill(s * 2, y + 1, r + 1, s * 2, y + 1, r + 1, b.fence()), b.set(s * 2, y + 2, r + 1, "lantern") if b.get(s * 2, y, r + 1).name != "air" else b.set(s * 2, y + 1, r + 1, "air")
    b.entry = (0, z + 1)
    surroundings(b, 1, trees=1, lamps=0)
    reeds(b, r + 4)


@kind("mud_fort", WET)
def mud_fort(b: Build) -> None:
    """Walls of mud between trunks, around a pool and a roof of leaves."""
    r = b.pick(7, 10, 13)
    bog(b, r + 1, b.pick(2, 3, 4), 0, 1)
    wood = b.style.post if b.style.post in B.WOODS else "mangrove"
    n = round(r * 7)
    for i in range(n):
        a = i * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        if not (z > 0 and abs(x) < 2):
            b.fill(x, 0, z, x, 4 + (x + z) % 2, z, MUD)
    for i in range(b.pick(4, 6, 8)):       # trunks with fires
        a = (i + .5) * 2 * math.pi / b.pick(4, 6, 8)
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        if z < 0 or abs(x) > 3:            # not in the gate
            b.disc(x, z, 1, 0, 7, b.post("y", wood)), b.set(x, 8, z, "campfire[lit=true]")
    for s in (-1, 1):
        b.fill(s * 2, 0, r, s * 2, 7, r, b.post("y", wood)), b.set(s * 2, 8, r, "skeleton_skull[rotation=0]")
    b.fill(-2, 6, r, 2, 6, r, b.post("x", wood)), b.fill(-1, 0, r - 1, 1, 0, r + 1, "packed_mud")
    q, z0 = b.pick(2, 3, 4), -r + 2        # the hall of the chief
    b.fill(-q, 0, z0, q, 0, z0 + q + 1, B.full(b.style.floor)), b.fill(-q, 1, z0, q, 3, z0 + q + 1, "air")
    for x in (-q, q):
        for z in (z0, z0 + q + 1):
            b.fill(x, 1, z, x, 4, z, b.post("y", wood))
    b.fill(-q, 1, z0, q, 3, z0, MUD)
    for i in range(q + 1):
        b.fill(-q - 1 + i, 4 + i, z0 - 1 + i // 2, q + 1 - i, 4 + i, z0 + q + 2 - i // 2, [("moss_block", 3), ("hay_block[axis=y]", 2)])
    room = Room(b, -q + 1, z0 + 1, q - 1, z0 + q + 1, 1, 3)
    room.keep(0, z0 + q + 1), room.keep(0, z0 + q)
    furnish(room, ["lamp", "chest:" + STORE, "barrel:" + STORE, "bed:green", "smithing_table"])
    b.entry = (0, r + 1)
    surroundings(b, 1, trees=1, lamps=0)
    reeds(b, r - 1)


@kind("hydra", WET)
def hydra(b: Build) -> None:
    """A beast with many heads that rises from the water."""
    n, r, h = b.pick((3, 7, 9), (5, 9, 12), (7, 11, 16))
    bog(b, r + 1, r - 1.5)
    q = b.pick(2.2, 3, 3.8)
    blob(b, 0, 1, -2, q + 1, q, q + 1, SCALE), blob(b, 0, 1, -1, q * .7, q * .8, q + .6, BELLY, keep=False)
    snake(b, [(0, 1, -q - 2), (q, 0, -r + 2), (q + 3, 1, -r + 3), (q + 4, 3, -r + 4)], 1.1, .4)
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        x = round(t * r)
        y = round(h * (1 - .6 * t * t)) - (i % 2)
        z = round(1 + (i % 2) * 3)
        snake(b, [(t * q * .7, q * .7, -1), (t * q * 1.4, q + h * .2, -2), (x * .9, y * .75, -2), (x, y, z - 1)], .7, .5, NECK), maw(b, x, y, z)
    for i in range(b.pick(2, 3, 5)):       # bones of those who came too near
        x, z = b.rng.randint(-r + 1, r - 1), r - b.rng.randint(0, 2)
        if b.empty(x, 1, z) and b.get(x, 0, z).name not in ("water", "air"):
            b.set(x, 1, z, b.rng.choice(("bone_block[axis=x]", "skeleton_skull[rotation=3]")))
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)
    reeds(b, r + 1)


@kind("serpent_nest", WET)
def serpent_nest(b: Build) -> None:
    """A great snake around its eggs."""
    r, turns = b.pick((5, 1.4), (7, 1.6), (9, 1.8))
    bog(b, r + 2, 0)
    b.disc(0, 0, r + 1, 0, 0, [("mud", 2), ("moss_block", 2), ("hay_block[axis=y]", 1)])
    thick = b.pick(.8, 1.1, 1.5)
    points, n = [], round(turns * 16)
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi + math.pi / 2 - turns * 2 * math.pi
        points.append((math.cos(a) * r, 1 + max(0, t - .35) * thick * 3.4 * turns, math.sin(a) * r))
    for i in range(n):
        line(b, points[i], points[i + 1], "green_terracotta" if i // 2 % 3 else "yellow_terracotta", .3 + thick * min(1, i / n * 2.5))
    x, y, z = points[-1]
    top = round(y) + b.pick(3, 4, 6)
    snake(b, [(x, y, z), (x, y + 2, z - 1), (0, top, z + 1)], thick * .9, thick * .7), maw(b, 0, top, round(z) + 2, b.pick(0, 1, 1))
    for i in range(b.pick(3, 5, 7)):       # eggs
        a = i * 2 * math.pi / b.pick(3, 5, 7)
        ex, ez = round(math.cos(a) * r * .3), round(math.sin(a) * r * .3) - 1
        b.fill(ex, 1, ez, ex, 2 if i % 2 else 1, ez, b.rng.choice(("bone_block[axis=y]", "lime_terracotta", "white_terracotta")))
    b.chest(0, 1, r + 3, "south", OLD), b.set(0, 0, r + 3, "mud")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)
    reeds(b, r + 2)


@kind("frog_idol", WET)
def frog_idol(b: Build) -> None:
    """A fat stone frog; what people throw into its mouth stays there."""
    k = b.pick(1, 1.4, 1.9)
    p = lambda v: round(v * k)  # noqa: E731
    bog(b, p(7), 0), b.disc(0, 0, p(5), 0, 0, STONE)
    blob(b, 0, p(3), -1, 4.4 * k, 3.4 * k, 4 * k, STONE), blob(b, 0, p(5.4), p(1), 3.8 * k, 2.4 * k, 3.4 * k, STONE)
    for s in (-1, 1):
        blob(b, s * p(4), p(1.4), -p(1), 1.8 * k, 1.8 * k, 3 * k, STONE), line(b, (s * p(3), p(2.4), p(2.4)), (s * p(3.6), 1, p(4)), STONE, .6 * k), b.fill(s * p(3), 1, p(4), s * p(4.6), 1, p(5), STONE)
        blob(b, s * p(2.4), p(7.6), p(1.6), 1.3 * k, 1.3 * k, 1.3 * k, STONE)
        z = max(z for x, y, z in b.cells if (x, y) == (s * p(2.4), p(7.6)))
        b.set(s * p(2.4), p(7.6), z, "gold_block"), b.set(s * p(2.4), p(7.6), z - 1, "gold_block")
    for c in [c for c in b.cells if c[1] < -1]:
        b.drop(*c)
    b.disc(0, 0, p(5), -1, -1, "mud")
    w = p(2.2)                             # the open mouth, with a red tongue as a stair
    b.fill(-w, p(3.6), 0, w, p(5), p(6), "air"), b.fill(-w, p(3.6) - 1, 0, w, p(3.6) - 1, p(3), "red_terracotta")
    z, y = p(3) + 1, p(3.6) - 1
    while y > 0:
        b.fill(-1, 1, z, 1, y, z, "red_terracotta"), b.fill(-1, y + 1, z, 1, y + 3, z, "air")
        z, y = z + 1, y - 1
    b.fill(-1, 0, p(3) + 1, 1, 0, z, "red_terracotta")
    b.chest(0, p(3.6), 0, "south", STORE), b.set(-1, p(3.6), 0, "gold_block"), b.set(1, p(3.6), 0, "candle[candles=4,lit=true]")
    b.entry = (0, z)
    surroundings(b, 1, trees=1, lamps=0)
    reeds(b, p(7))


@kind("witch_cauldron", WET)
def witch_cauldron(b: Build) -> None:
    """A kettle for a whole coven, and stumps for them to sit on."""
    r, h = b.pick((3, 4), (4, 5), (5, 7))
    R = r + b.pick(4, 5, 6)
    bog(b, R, 0), b.disc(0, 0, r + 1, 0, 0, "blackstone")
    for a in range(4):                     # legs and fire
        x, z = round(math.cos(a * 1.571 + .78) * r * .8), round(math.sin(a * 1.571 + .78) * r * .8)
        b.fill(x, 1, z, x, 3, z, "polished_blackstone")
    b.set(0, 1, 0, "netherrack"), b.set(0, 2, 0, "fire")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.set(dx, 1, dz, "campfire[lit=true]")
    b.disc(0, 0, r - 1, 3, 3, "black_concrete")
    for y in range(4, 4 + h):
        q = r + (.6 if 4 < y < 2 + h else 0)
        b.disc(0, 0, q, y, y, "black_concrete" if y % 2 else "polished_blackstone"), b.disc(0, 0, q - 1, y, y, "lime_concrete") if y > 4 else None
    top = 3 + h
    b.disc(0, 0, r + .8, top, top, "polished_blackstone", inner=r - .4), b.disc(0, 0, r - .6, top, top, [("lime_stained_glass", 3), ("verdant_froglight[axis=y]", 1)])
    for i in range(b.pick(3, 5, 7)):       # bubbles and a spoon
        x, z = b.rng.randint(-r + 2, r - 2), b.rng.randint(-r + 2, r - 2)
        b.fill(x, top, z, x, top + b.rng.randint(1, 2), z, "lime_stained_glass")
    line(b, (-1, top, -1), (r, top + b.pick(4, 5, 6), 1), b.post("y"))
    n = b.pick(4, 6, 8)
    for i in range(n):                     # stumps, and bent trees with lamps
        a = (i + .5) * 2 * math.pi / n
        x, z = round(math.cos(a) * (R - 1)), round(math.sin(a) * (R - 1))
        if i % 2:
            b.set(x, 1, z, b.post("y"))
        else:
            tx, tz = round(math.cos(a) * (R - 3)), round(math.sin(a) * (R - 3))
            b.fill(x, 0, z, x, 4, z, b.post("y")), line(b, (x, 4, z), (tx, 7, tz), b.post("y")), b.set(tx, 6, tz, "soul_lantern[hanging=true]")
    b.barrel(R - 2, 1, 0, "up", OLD), b.set(R - 2, 0, 1, "mud"), b.set(R - 2, 1, 1, "brewing_stand")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)
    reeds(b, R)


@kind("boardwalk", WET)
def boardwalk(b: Build) -> None:
    """Planks from trunk to trunk over dark water, lit by lanterns."""
    st = b.style
    r = b.pick(7, 10, 14)
    bog(b, r + 1, r - 1.2)
    wood = st.tree[0] if st.tree[0] in B.WOODS else "mangrove"
    leaves = B.leaves(st.tree[1] if st.tree[1] in B.WOODS else "mangrove")
    way = lambda z: round(math.sin(z * .42) * r * .28)  # noqa: E731
    for z in range(-r - 1, r + 2):         # the winding walk
        x = way(z)
        for dx in (-1, 0, 1):
            b.set(x + dx, 2, z, b.slab(st.floor) if b.chance(.93) or dx else "air")
        if z % 4 == 0:
            for dx in (-2, 2):
                b.fill(x + dx, -1, z, x + dx, 3, z, b.post("y", wood)), b.set(x + dx, 4, z, "lantern") if (z // 4 + (dx > 0)) % 2 else None
            b.fill(x - 1, 1, z, x + 1, 1, z, b.post("x", wood))
        for dx in (-1, 0, 1):              # it holds together where it bends
            b.set(x + dx, 1, z, B.full(st.floor), keep=True) if way(z + 1) != x or abs(z) >= r else None
    for i in range(b.pick(2, 4, 6)):       # trees on high roots
        a = i * 2 * math.pi / b.pick(2, 4, 6) + .5
        cx, cz = round(math.cos(a) * r * .68), round(math.sin(a) * r * .68)
        if abs(cx - way(cz)) < 4:
            cx += 4 if cx >= way(cz) else -4
        h = b.rng.randint(7, 10)
        for t in range(5):
            line(b, (cx, 4, cz), (cx + math.cos(t * 1.257) * 2.4, -1, cz + math.sin(t * 1.257) * 2.4), b.post("y", wood))
        b.fill(cx, 4, cz, cx, h, cz, b.post("y", wood)), blob(b, cx, h + 1, cz, 3.2, 1.9, 3.2, leaves, keep=True)
    x = way(0) + (4 if r > 7 else 3)       # a landing with a store
    b.fill(way(0) + 2, 2, -1, x + 1, 2, 1, B.full(st.floor)), b.fill(x + 1, -1, -1, x + 1, 1, -1, b.post("y", wood)), b.fill(x + 1, -1, 1, x + 1, 1, 1, b.post("y", wood)), b.barrel(x + 1, 3, 0, "up", STORE), b.set(x + 1, 3, 1, "lantern"), b.fill(way(0) + 2, 3, 0, way(0) + 2, 4, 0, "air")
    b.entry = None
    surroundings(b, 0, lamps=0)
    reeds(b, r)
