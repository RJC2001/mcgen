"""The horde: stakes, hides, skulls and drums."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .kit import flag
from .parts import Room, furnish, surroundings
from .shapes import blob, line, rock

WILD = ("savanna", "badlands", "plains", "taiga", "swamp", "jungle", "mountains", "desert", "forest", "dark_forest", "snowy", "crimson_forest")
STORE, ARMS = "pillager_outpost", "village/village_weaponsmith"
TUSK = "bone_block[axis=y]"
HIDE = [("brown_wool", 5), ("orange_terracotta", 1), ("brown_terracotta", 2)]


def wood(b: Build) -> str:
    return b.style.post if b.style.post in B.WOODS else "spruce"


def dirt(b: Build, r: float, cx: int = 0, cz: int = 0) -> None:
    b.disc(cx, cz, r, 0, 0, [("coarse_dirt", 4), ("packed_mud", 2), (b.style.ground, 2)])


def stake(b: Build, x, z, high: int) -> None:
    b.fill(x, 0, z, x, high, z, b.post("y", wood(b))), b.set(x, high + 1, z, b.fence(wood(b)))


def skull(b: Build, x, y, z, k: int = 1) -> None:
    """A beast's skull that looks south, 2k+1 wide."""
    b.fill(x - k, y + 1, z, x + k, y + 1 + k, z, TUSK), b.fill(x - k + 1, y, z, x + k - 1, y, z, TUSK)
    for s in (-1, 1):
        b.set(x + s * max(1, k - 1) if k > 1 else x + s, y + 1, z, "black_concrete" if k > 1 else TUSK)
        b.set(x + s * (k + 1), y + 1 + k, z, TUSK), b.set(x + s * (k + 2), y + 2 + k, z, TUSK)


def hut(b: Build, cx, cz, r: int, h: int, things=(), door: bool = True) -> Room:
    """A round tent of hides held by tusks."""
    dirt(b, r + .5, cx, cz)
    for y in range(1, h + 1):
        q = r + .3 if y < 3 else (r + .3) * (1 - (y - 2) / (h - 1)) + .6
        b.disc(cx, cz, q, y, y, HIDE), b.disc(cx, cz, q - 1.1, y, y, "air") if y < h - 1 else None
    b.set(cx, h + 1, cz, b.post("y", wood(b)))
    for a in range(6):
        c, s = math.cos(a * math.pi / 3 + math.pi / 6), math.sin(a * math.pi / 3 + math.pi / 6)
        line(b, (cx + c * (r + 1), 0, cz + s * (r + 1)), (cx + c * 1.2, h + 1, cz + s * 1.2), TUSK if a % 2 else b.post("y", wood(b))) if not (door and abs(c) < .2 and s > 0) else None
    if door:
        b.fill(cx, 1, cz + r - 1, cx, 2, cz + r + 1, "air")
        for s in (-1, 1):
            b.fill(cx + s, 1, cz + r + 1, cx + s, 3, cz + r + 1, TUSK)
        b.set(cx, 3, cz + r + 1, "bone_block[axis=x]"), b.set(cx, 4, cz + r + 1, "skeleton_skull[rotation=0]"), b.set(cx, 0, cz + r + 1, "coarse_dirt")
    room = Room(b, cx - r + 1, cz - r + 1, cx + r - 1, cz + r - 1, 1, 2)
    for z in range(cz, cz + r):
        room.keep(cx, z)
    furnish(room, things)
    return room


@kind("orc_fort", WILD)
def orc_fort(b: Build) -> None:
    """Sharp stakes around a hut and a tower to look for prey."""
    r = b.pick(7, 10, 13)
    dirt(b, r)
    n = round(r * 6.4)
    for i in range(n):
        a = i * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        if not (z > 0 and abs(x) < 2):
            stake(b, x, z, 4 + (x * 7 + z * 3) % 2)
    for s in (-1, 1):                      # the gate
        b.fill(s * 2, 0, r, s * 2, 7, r, b.post("y", wood(b))), line(b, (s * 2, 7, r), (s * 4, 10, r), TUSK)
    b.fill(-2, 6, r, 2, 6, r, b.post("x", wood(b))), skull(b, 0, 7, r, 1), b.fill(-1, 0, r, 1, 0, r + 1, "coarse_dirt")
    hut(b, 0, -r // 2 + 1, b.pick(2, 3, 4), b.pick(5, 6, 8), ["bed:brown", "chest:" + STORE, "barrel:" + STORE, "smithing_table", "bed:brown", "chest:" + ARMS])
    x, z, h = r - 3, -1, b.pick(7, 9, 11)  # the look-out
    for dx in (-1, 1):
        for dz in (-1, 1):
            b.fill(x + dx, 0, z + dz, x + dx, h + 3, z + dz, b.post("y", wood(b)))
    b.fill(x - 1, h, z - 1, x + 1, h, z + 1, B.full(wood(b))), b.ring(x - 2, z - 2, x + 2, z + 2, h, h, b.slab(wood(b), "top")), b.fill(x - 2, h + 4, z - 2, x + 2, h + 4, z + 2, HIDE), b.fill(x - 1, h + 5, z - 1, x + 1, h + 5, z + 1, HIDE)
    for y in range(1, h + 1):
        b.set(x, y, z - 1, B.full(wood(b))), b.set(x, y, z, "ladder[facing=south]")
    b.barrel(x, h + 1, z - 1, "up", STORE)
    b.set(-r // 2, 0, 2, "cobblestone"), b.set(-r // 2, 1, 2, "campfire[lit=true]"), b.set(-r // 2 - 1, 1, 0, "hay_block[axis=x]")
    if b.size != "small":
        hut(b, -r + 5, -2 if r < 12 else 3, 2, 5, ["bed:brown", "barrel:" + STORE])
    b.entry = (0, r + 1)
    surroundings(b, 1, lamps=0)


@kind("orc_hut", WILD)
def orc_hut(b: Build) -> None:
    r, h = b.pick((3, 6), (4, 8), (5, 10))
    hut(b, 0, 0, r, h, ["bed:brown", "chest:" + STORE, "crafting_table", "barrel:" + STORE, "smithing_table", "bed:brown", "logs", "chest:" + ARMS][:b.pick(4, 6, 8)])
    b.set(0, 1, 0, "campfire[lit=true]") if r > 3 else None
    x = r + 3                              # weapons, meat and trophies outside
    dirt(b, 2, x, 1), b.fill(x, 1, 0, x, 3, 0, b.fence(wood(b))), b.fill(x, 1, 3, x, 3, 3, b.fence(wood(b))), b.fill(x, 4, 0, x, 4, 3, b.post("z", wood(b))), b.set(x, 3, 1, "red_wool"), b.set(x, 3, 2, "brown_wool"), b.set(x, 1, 1, "campfire[lit=true]")
    for s in range(b.pick(1, 2, 3)):
        z = -r + s * 3
        b.set(-r - 3, 0, z, "coarse_dirt"), b.fill(-r - 3, 1, z, -r - 3, 3, z, b.fence(wood(b))), b.set(-r - 3, 4, z, "skeleton_skull[rotation=%d]" % (s * 4))
    b.entry = (0, r + 2)
    surroundings(b, 2, trees=1, lamps=0)


@kind("orc_totem", WILD)
def orc_totem(b: Build) -> None:
    """Faces of beasts, one on another, with wings at the top."""
    n, k = b.pick((2, 1), (3, 1), (3, 2))
    high = 3 + k
    dirt(b, 4 + k), b.fill(-k - 1, 0, -k - 1, k + 1, 1, k + 1, [("cobblestone", 3), ("mossy_cobblestone", 1)])
    paint = ("red_terracotta", "yellow_terracotta", "green_terracotta", "blue_terracotta", "orange_terracotta")
    y = 2
    for i in range(n):
        main = paint[(i + b.rng.randint(0, 1)) % 5]
        b.fill(-k, y, -k, k, y + high - 1, k, B.stripped(wood(b))), b.fill(-k, y + high - 1, -k, k, y + high - 1, k, main), b.fill(-k, y, k, k, y, k, main)
        for s in (-1, 1):
            b.set(s * k, y + 2, k, "white_concrete" if k == 1 else "black_concrete"), b.set(s * k, y + high - 1, k + 1, "black_terracotta")
            if k > 1:
                b.set(s, y + 2, k, "white_concrete")
            b.set(s * (k + 1), y + high - 2, 0, main), b.set(s * (k + 1), y + high - 1, 0, main)
        if i % 2:                          # a beak, or a mouth with tusks
            b.set(0, y + 1, k + 1, "yellow_terracotta"), b.set(0, y + 2, k + 1, "yellow_terracotta")
        else:
            b.fill(-k, y + 1, k, k, y + 1, k, "black_concrete"), b.set(-k, y + 1, k + 1, TUSK), b.set(k, y + 1, k + 1, TUSK)
        y += high
    for s in (-1, 1):                      # wings
        for i in range(1, 4 + k):
            b.fill(s * (k + i), y - 3 + i // 2, 0, s * (k + i), y - 1 + i // 2, 0, paint[i % 3])
        line(b, (s * k, y, 0), (s * (k + 2), y + 3, 0), TUSK)
    b.fill(-k, y, -k, k, y, k, "red_terracotta"), b.set(0, y + 1, 0, "campfire[lit=true]")
    for a in range(b.pick(3, 5, 6)):
        t = a * 2 * math.pi / b.pick(3, 5, 6) + .5
        x, z = round(math.cos(t) * (4 + k)), round(math.sin(t) * (4 + k))
        b.set(x, 0, z, "coarse_dirt"), b.set(x, 1, z, b.fence(wood(b))), b.set(x, 2, z, "skeleton_skull[rotation=%d]" % (a * 3 % 16) if a % 2 else "torch")
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)


@kind("wolf_den", WILD)
def wolf_den(b: Build) -> None:
    """Pens of the wolves that the riders sit on, under a big rock."""
    r = b.pick(6, 8, 10)
    dirt(b, r + 1)
    h = b.pick(6, 8, 10)
    blob(b, 0, 0, -r // 2, r - 1, h, r // 2 + 1, rock(b))
    blob(b, 0, 1, -r // 2 + 2, r - 4, h - 4, r // 2, "air")
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    b.disc(0, -r // 2 + 2, r - 4, 0, 0, [("coarse_dirt", 2), ("hay_block[axis=y]", 1)])
    b.fill(-1, 1, -1, 1, 3, r // 2, "air")
    for i, x in enumerate(range(-r + 4, r - 2, 2)):            # teeth over the way in
        z = 1
        while z > -r // 2 and b.empty(x, 4 + (abs(x) < 2), z):
            z -= 1
        b.set(x, 3 + (abs(x) < 2), z, TUSK) if b.get(x, 4 + (abs(x) < 2), z).name != "air" and abs(x) > 1 else None
    f = r - 1
    for x in range(-f, f + 1):             # the fence of the run
        z = round(math.sqrt(max(0, f * f - x * x)))
        for zz in range(1, z + 1):
            edge = round(math.hypot(x, zz)) == f or zz == z
            b.set(x, 1, zz, b.fence(wood(b)), keep=True) if edge and abs(x) > 1 else None
    for i in range(b.pick(2, 4, 6)):
        x, z = b.rng.randint(-r + 4, r - 4), b.rng.randint(0, r - 3)
        if b.empty(x, 1, z) and x:
            b.set(x, 1, z, b.rng.choice(("bone_block[axis=x]", "skeleton_skull[rotation=5]", "hay_block[axis=x]")))
    b.chest(0, 1, -r // 2 - max(0, r // 2 - 3) + 1, "south", STORE), b.set(1, 1, -r // 2 + 1, "cauldron")
    for i in range(b.pick(1, 2, 3)):
        x, z = -2 + 2 * i, r // 2 - 1 if i != 1 else 1
        b.set(x, 1, z, "air"), b.set(x, 2, z, "air"), b.entity(x, 1, z, "wolf")
    for s in (-1, 1):
        b.fill(s * 2, 0, f, s * 2, 4, f, b.post("y", wood(b))), b.set(s * 2, 5, f, "skeleton_skull[rotation=0]")
    b.entry = (0, f + 1)
    surroundings(b, 1, trees=1, lamps=0)


@kind("cyclops_cave", WILD)
def cyclops_cave(b: Build) -> None:
    """A cave with one eye, and a store of big bones and stones."""
    r, h = b.pick((6, 8), (9, 12), (12, 16))
    dirt(b, r + 1)
    blob(b, 0, 0, -2, r, h, r - 1, rock(b))
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    blob(b, 0, 0, -2, r - 2.4, h - 3, r - 3.4, "air")
    dirt(b, r - 2, 0, -2)
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    m = b.pick(1, 2, 3)
    b.fill(-m, 1, 0, m, 3 + m, r, "air")
    z = max(z for x, y, z in b.cells if x == 0 and y == 5 + m and not b.empty(x, y, z))
    for x in range(-m - 1, m + 2, 2):      # stone teeth
        zz = max((z for zz_x, y, z in b.cells if zz_x == x and y == 4 + m and not b.empty(x, y, z)), default=z)
        b.set(x, 3 + m, zz, TUSK) if abs(x) <= m else None
    e = min(h - 2, 6 + 2 * m)              # the eye
    z = max(z for x, y, z in b.cells if x == 0 and y == e and not b.empty(x, y, z))
    q = b.pick(1, 1.5, 2.2)
    for x in range(-3, 4):
        for y in range(-3, 4):
            if math.hypot(x, y) <= q + .3:
                b.fill(x, e + y, z - 3, x, e + y, z, "white_concrete") if math.hypot(x, y) > q * .55 else b.fill(x, e + y, z - 3, x, e + y, z, "shroomlight" if x or y else "black_concrete")
    b.fill(-round(q) - 1, e + round(q) + 1, z - 2, round(q) + 1, e + round(q) + 1, z + 1, rock(b))
    b.set(0, 0, -2, "cobblestone"), b.set(0, 1, -2, "campfire[lit=true]")
    for i, (x, z, way) in enumerate(((-(r - 4), -3, "east"), (r - 4, -3, "west"))):
        b.chest(x, 1, z, way, STORE)
    b.fill(2, 1, -4, 2, 1, -3, "bone_block[axis=z]"), b.set(-2, 1, -4, "hay_block[axis=x]")
    for i in range(b.pick(3, 5, 7)):       # stones to throw and bones
        x, zz = b.rng.choice((-1, 1)) * b.rng.randint(m + 2, r - 1), r - 1 - b.rng.randint(0, 1)
        if b.empty(x, 1, zz):
            b.set(x, 0, zz, "coarse_dirt"), b.set(x, 1, zz, b.rng.choice(("cobblestone", "bone_block[axis=x]", "andesite")))
    b.entry = (0, r)
    surroundings(b, 1, trees=1, lamps=0)


@kind("war_drums", WILD)
def war_drums(b: Build) -> None:
    """Drums that are heard a day's walk away."""
    n, R = b.pick((3, 4), (5, 6), (7, 8))
    dirt(b, R + 3)
    b.disc(0, 0, 1.5, 0, 0, "cobblestone"), b.set(0, 1, 0, "netherrack"), b.set(0, 2, 0, "fire")
    for x, z, axis in ((0, -1, "x"), (0, 1, "x"), (-1, 0, "z"), (1, 0, "z")):
        b.set(x, 1, z, b.post(axis, wood(b)))
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * 2.0 / max(1, n - 1) * 1.6
        big = i == n // 2
        cx, cz, r = round(math.cos(a) * R), round(math.sin(a) * R), (2.4 if big else 1.2)
        h = 4 if big else 2 + i % 2
        b.disc(cx, cz, r, 0, h, [("red_terracotta", 1), ("brown_terracotta", 1)] if i % 2 else B.full(wood(b)))
        for y in (1, h):
            b.disc(cx, cz, r, y, y, B.full("dark_oak") if y == 1 else "orange_terracotta", inner=r - .9)
        b.disc(cx, cz, r, h + 1, h + 1, "white_wool"), b.set(cx, h + 1, cz, "note_block")
    for s in (-1, 1):
        x = s * (R + 1)
        b.fill(x, 0, 2, x, 5, 2, b.post("y", wood(b))), b.set(x, 6, 2, "skeleton_skull[rotation=0]"), line(b, (x, 4, 2), (x + s, 7, 2), TUSK)
        b.set(x, 4, 3, "red_wall_banner[facing=south]")
    b.barrel(R - 1, 1, 3, "up", STORE)
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("fighting_pit", WILD)
def fighting_pit(b: Build) -> None:
    """A hole with stakes where quarrels end, and benches of logs around it."""
    r, deep = b.pick((4, 3), (6, 4), (8, 5))
    b.disc(0, 0, r + 3, -deep - 1, 0, [("coarse_dirt", 3), ("packed_mud", 2), ("cobblestone", 1)] if not b.style.hot else "blackstone")
    b.disc(0, 0, r, -deep, 0, "air"), b.disc(0, 0, r, -deep - 1, -deep - 1, [("coarse_dirt", 4), ("red_terracotta", 1)])
    n = round(r * 5.6)
    for i in range(n):
        a = i * 2 * math.pi / n
        x, z = round(math.cos(a) * (r + 1)), round(math.sin(a) * (r + 1))
        if not (z > 0 and abs(x) < 1):
            b.set(x, 0, z, b.post("y", wood(b))), b.set(x, 1, z, b.fence(wood(b)))
            if i % 5 == 0:
                b.set(round(math.cos(a) * r * .93), -deep, round(math.sin(a) * r * .93), TUSK)
    for y in range(-deep, 1):
        b.set(0, y, r + 1, B.full(wood(b))), b.set(0, y, r, "ladder[facing=north]")
    m = 6                                  # benches
    for i in range(m):
        a = (i + .5) * 2 * math.pi / m
        x, z = math.cos(a) * (r + 4), math.sin(a) * (r + 4)
        if z < r + 2:
            for t in (-1, 0, 1):
                px, pz = round(x - math.sin(a) * t), round(z + math.cos(a) * t)
                b.set(px, 0, pz, "coarse_dirt"), b.set(px, 1, pz, b.post("x" if abs(math.sin(a)) > .7 else "z", wood(b)))
    for s in (-1, 1):
        x, z = s * (r + 2), -r - 1
        b.set(x, 0, z, "coarse_dirt"), flag(b, x, 1, z, 6, "red" if s > 0 else "brown", 2, 2), b.set(s * (r - 1), -deep, 0, "bone_block[axis=x]")
    b.chest(0, -deep, -r + 1, "south", STORE)
    b.entry = (0, r + 3)
    surroundings(b, 1, lamps=0)
