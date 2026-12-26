"""The city of the dead: black spires, green fire and bones."""

from __future__ import annotations

import math

from .build import Build
from .kinds import kind
from .kit import arch, hall, keep_, slits, tower
from .parts import Room, battlement, cone, furnish, surroundings
from .shapes import blob, line

DEAD = ("dark_forest", "pale_garden", "swamp", "mountains", "snowy", "badlands", "taiga", "plains", "desert", "soul_valley", "basalt", "nether_wastes", "deep_dark", "end")
STORE, BOOKS = "simple_dungeon", "stronghold_library"
BLACK = [("polished_blackstone_bricks", 6), ("cracked_polished_blackstone_bricks", 1), ("deepslate_bricks", 1)]
BONE = "bone_block[axis=y]"
GLOW = "verdant_froglight[axis=y]"


def soil(b: Build, r: float) -> None:
    """Dead ground."""
    b.disc(0, 0, r, 0, 0, [("soul_soil", 3), ("coarse_dirt", 2), ("soul_sand", 1)])


def tomb(b: Build, x, z) -> None:
    b.set(x, 0, z, "soul_soil"), b.set(x, 1, z, b.rng.choice(("stone_brick_wall", "polished_blackstone_wall", "mossy_stone_brick_wall"))), b.set(x, 0, z + 1, "soul_soil"), b.set(x, 1, z + 1, "polished_blackstone_slab[type=bottom]")


def ribs(b: Build, x0, x1, y, r, way: str = "x") -> None:
    """Hoops of bone along a line, open below."""
    for i, x in enumerate(range(x0, x1 + 1, 2)):
        q = r * (1 - .25 * abs(2 * i / max(1, (x1 - x0) // 2) - 1))
        for a in range(0, 25):
            t = math.pi * (a / 24 * 1.5 - .25)
            u, v = round(math.cos(t) * q), round(y + math.sin(t) * q)
            if v >= 0:
                b.set(*((x, v, u) if way == "x" else (u, v, x)), BONE)


@kind("necro_castle", DEAD)
def necro_castle(b: Build) -> None:
    """Black walls with teeth, and green light in every window."""
    r, h, q = b.pick((7, 6, 3), (10, 7, 4), (12, 8, 5))
    soil(b, r + 2), b.fill(-r, 0, -r, r, 0, r, "polished_blackstone_bricks")
    b.ring(-r, -r, r, r, 1, h - 2, BLACK), battlement(b, -r, -r, r, r, h - 1, BLACK)
    for x in (-r, r):
        for z in (-r, r):
            b.disc(x, z, 2.2, 0, h + 2, BLACK), cone(b, x, z, 2, h + 3, "deepslate_tiles", "deepslate_tiles", 2.2)
            b.set(x, h, z + (2 if z > 0 else -2), GLOW), b.set(x + (2 if x > 0 else -2), h, z, GLOW)
    top = h + b.pick(6, 8, 10)
    room = keep_(b, -q, -q - 1, q, q - 1, 0, top, BLACK, "polished_blackstone_bricks")
    slits(b, -q, -q - 1, q, q - 1, 4, "lime_stained_glass"), slits(b, -q, -q - 1, q, q - 1, 8, "lime_stained_glass")
    b.fill(-q + 1, 6, -q, q - 1, 6, q - 2, "dark_oak_planks")
    up = Room(b, -q + 1, -q, q - 1, q - 2, 7, top - 7)
    for y in range(1, 7):
        b.set(-q + 1, y, -q, "ladder[facing=south]")
    for f in (room, up):
        f.keep(-q + 1, -q), f.keep(-q + 1, -q + 1)
    room.h = 5
    b.fill(-1, 1, q - 1, 1, 3, q - 1, BLACK), b.door(0, 1, q - 1, wood="dark_oak"), hall(b, room, 0, q - 2)
    furnish(room, ["lamp", "chest:" + STORE, "banner:black", "barrel:" + STORE, "stack", "banner:lime", "shelf", "brewing_stand"])
    furnish(up, ["lamp", "shelf", "chest:" + BOOKS, "lectern", "enchanting_table", "shelf", "bed:black"])
    cone(b, 0, -1, q - 2 if q > 3 else 1, top + 1, "deepslate_tiles", "deepslate_tiles", 2.4)
    b.fill(-3, 1, r - 1, 3, h + 1, r + 1, BLACK), arch(b, -1, 1, 4, r - 1, r + 1)          # a gate like a skull
    for s in (-1, 1):
        b.set(s * 2, h - 1, r + 1, GLOW), b.fill(s, 4, r + 1, s, 4, r + 1, BONE), b.set(s * 3, h + 2, r + 1, BONE)
    for s in (-1, 1):
        for z in range(q + 1, r - 2, 3):
            tomb(b, s * (r - 2), z) if r - 2 > 3 else None
    b.entry = (0, r + 2)
    surroundings(b, 1, lamps=0)


@kind("lich_tower", DEAD)
def lich_tower(b: Build) -> None:
    """A thin tower with claws at the top that hold a green light."""
    r, h = b.pick((2, 12), (3, 16), (3, 20))
    soil(b, r + 4)
    tower(b, 0, 0, r, h, BLACK, "dark_oak_planks", things=["chest:" + STORE, "barrel:" + STORE, "shelf", "brewing_stand", "bed:black", "shelf", "chest:" + BOOKS, "enchanting_table"], glass="lime_stained_glass")
    b.disc(0, 0, r + 1.6, 0, 0, BLACK)
    for y, more in ((h, 1.2), (h - 1, .6)):
        b.disc(0, 0, r + more, y, y, BLACK, inner=r + .2)
    for a in range(4):                     # claws
        t = a * math.pi / 2 + math.pi / 4
        c, s = math.cos(t), math.sin(t)
        line(b, (c * (r + 1), h, s * (r + 1)), (c * (r + 2.4), h + 4, s * (r + 2.4)), "polished_blackstone_bricks"), line(b, (c * (r + 2.4), h + 4, s * (r + 2.4)), (c * 1.2, h + 8, s * 1.2), BONE)
        line(b, (c * (r + 4), 0, s * (r + 4)), (c * (r + .6), 6, s * (r + .6)), "polished_blackstone_bricks")
    b.fill(0, h + 1, 0, 0, h + 3, 0, "polished_blackstone_wall"), blob(b, 0, h + 5, 0, 1.3, 1.5, 1.3, GLOW)
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1, lamps=0)


@kind("mausoleum", DEAD)
def mausoleum(b: Build) -> None:
    """Pillars, a heavy roof and coffins in the dark."""
    w, d, h = b.pick((4, 7, 5), (5, 10, 6), (7, 14, 7))
    wall = [("polished_blackstone_bricks", 4), ("deepslate_tiles", 1)]
    b.fill(-w - 1, 0, -d - 1, w + 1, 0, 4, "polished_deepslate")
    room = keep_(b, -w, -d, w, 0, 0, h, wall, "polished_blackstone_bricks", False)
    for x in range(-w, w + 1, 2):          # a porch with columns
        if x:
            b.fill(x, 1, 3, x, h - 1, 3, BONE)
    b.fill(-w, h, 1, w, h, 3, wall)
    for i in range(w + 2):                 # gables of black stairs
        for s in (-1, 1):
            x = s * (w + 1 - i)
            if x:
                b.fill(x, h + 1 + i // 2, -d - 1, x, h + 1 + i // 2, 4, "polished_blackstone_brick_slab[type=%s]" % ("top" if i % 2 else "bottom"))
                b.fill(x, h + 1, 3, x, h + i // 2, 3, wall) if i > 1 else None
                b.fill(x, h + 1, -d, x, h + i // 2, -d, wall) if i > 1 else None
    b.fill(0, h + 1 + (w + 1) // 2, -d - 1, 0, h + 1 + (w + 1) // 2, 4, "polished_blackstone_bricks"), b.fill(0, h + 1, 3, 0, h + (w + 1) // 2, 3, wall), b.fill(0, h + 1, -d, 0, h + (w + 1) // 2, -d, wall)
    b.fill(0, 1, 0, 0, 2, 0, "air"), b.door(0, 1, 0, wood="dark_oak")
    hall(b, room, 0, -1)
    for z in range(-d + 2, -1, 3):         # coffins
        for s in (-1, 1):
            x = s * (w - 2)
            b.fill(x - 1 if s < 0 else x, 1, z, x if s < 0 else x + 1, 1, z, "polished_blackstone_slab[type=top]")
            for dx in (0, s):
                room.keep(x + dx, z)
            b.set(x, 2, z, "candle[candles=2,lit=true]") if b.chance(.5) else None
        room.keep(0, z)
    b.set(0, 1, -d + 1, "skeleton_skull[rotation=8]"), b.set(0, h - 1, -d // 2, "soul_lantern[hanging=true]"), b.set(0, h - 1, 2, "soul_lantern[hanging=true]")
    furnish(room, ["chest:" + STORE, "chest:" + STORE, "barrel:" + STORE][:b.pick(1, 2, 3)])
    for s in (-1, 1):
        b.set(s * (w + 1), 1, 4, "polished_blackstone_bricks"), b.set(s * (w + 1), 2, 4, "soul_campfire[lit=true]")
    for i in range(b.pick(1, 3, 4)):
        tomb(b, -w - 3 if i % 2 else w + 3, -d + 1 + i * 2)
    b.entry = (0, 5)
    surroundings(b, 1, trees=1, lamps=0)


@kind("soul_altar", DEAD)
def soul_altar(b: Build) -> None:
    """Hooks of bone around a flame that eats souls."""
    r, h = b.pick((5, 7), (7, 10), (9, 14))
    soil(b, r + 1), b.disc(0, 0, r, 0, 0, [("polished_blackstone_bricks", 4), ("gilded_blackstone", .4), ("soul_soil", 1)])
    for i in range(3):
        b.disc(0, 0, r - 2 - i * 1.4, i + 1, i + 1, BLACK)
    b.set(0, 4, 0, "soul_soil"), b.set(0, 5, 0, "soul_fire"), b.disc(0, 0, 1.4, 4, 4, "polished_blackstone_wall", inner=.5)
    for z in range(3):                     # steps
        b.set(0, 3 - z, r - 4 + round(z * 1.4) if r > 5 else 1 + z, "polished_blackstone_brick_stairs[facing=north]")
    n = b.pick(4, 6, 8)
    for i in range(n):                     # claws bend over the middle
        a = (i + .5) * 2 * math.pi / n
        c, s = math.cos(a), math.sin(a)
        last = (c * r, 0, s * r)
        for k in range(1, 7):
            t = k / 6
            now = (c * (r + math.sin(t * 2.2) * 1.4 - t * t * r * .75), h * t, s * (r + math.sin(t * 2.2) * 1.4 - t * t * r * .75))
            line(b, last, now, BONE, .5 if t < .4 and r > 6 else 0)
            last = now
        x, z = round(c * (r - 1.6)), round(s * (r - 1.6))
        b.set(x, 1, z, "soul_lantern") if b.empty(x, 1, z) else None
    b.set(-1, 0, r, "soul_soil"), b.chest(-r + 1, 1, 0, "east", STORE)
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)


@kind("bone_dragon", DEAD)
def bone_dragon(b: Build) -> None:
    """What is left of a dragon; its eyes still burn."""
    long, r = b.pick((9, 2.6), (13, 3.6), (16, 4.4))
    y = round(r + 2)
    soil(b, long * .75)
    x0, x1 = -long // 2, long // 2 - 1
    b.fill(x0, y + round(r), 0, x1, y + round(r), 0, "bone_block[axis=x]")                   # spine, ribs, tail, neck
    ribs(b, x0 + 1, x1, y, r)
    top = y + round(r)
    for x in range(x0, x1 + 1, 2):
        b.set(x, top + 1, 0, BONE)
    line(b, (x0, top, 0), (x0 - 4, 1, 2), BONE), line(b, (x0 - 4, 1, 2), (x0 - 5, 1, 6), BONE)
    hx, hy = x1 + 4, min(28, top + b.pick(2, 4, 5))
    line(b, (x1, top, 0), (x1 + 2, top + 2, 0), BONE), line(b, (x1 + 2, top + 2, 0), (hx, hy, 0), BONE)
    k = b.pick(1, 1, 2)
    b.fill(hx, hy, -k, hx + 3 + k, hy + 1, k, BONE), b.fill(hx, hy + 2, -k, hx + 1 + k, hy + 1 + k, k, BONE), b.fill(hx, hy - 1, -k, hx + 2 + k, hy - 1, k, "bone_block[axis=x]")
    b.fill(hx + 1, hy, -k, hx + 3 + k, hy, k, "air"), b.fill(hx, hy, 0, hx, hy, 0, BONE)
    for s in (-1, 1):
        b.set(hx + 1 + k, hy + 1, s * k, GLOW), line(b, (hx, hy + 2, s * k), (hx - 3, hy + 4 + k // 2, s * (k + 1)), BONE)
        for t in range(0, k + 2, 2):
            b.set(hx + 3 + k - t, hy, s * k, BONE)
        for x in (x0 + 1, x1 - 1):         # legs
            line(b, (x, top, 0), (x, y, s * r), BONE), line(b, (x, y, s * r), (x + 1, max(2, y - 2), s * (r + 1.6)), BONE), line(b, (x + 1, max(2, y - 2), s * (r + 1.6)), (x, 0, s * (r + 1.4)), BONE), b.fill(x, 0, s * round(r + 1.4), x + 2, 0, s * round(r + 1.4), "bone_block[axis=x]")
            b.fill(x, 1, s * round(r + 1.4), x + 1, 1, s * round(r + 1.4), "bone_block[axis=x]")
        w = b.pick(7, 10, 11)              # wings with rags of skin
        a, c = (x1 - 2, top, s), (x1 - 3, top + b.pick(5, 7, 8), s * (w - 3))
        line(b, a, c, BONE)
        for i in range(b.pick(3, 4, 5)):
            e = (x1 - 4 - i * 3, top + 3 - i, s * (w - i * 1.2))
            line(b, c, e, BONE)
            for t in range(1, 6):
                p = tuple(c[j] + (e[j] - c[j]) * t / 6 for j in range(3))
                b.set(round(p[0]) - 1, round(p[1]), round(p[2]), "gray_wool", keep=True) if b.chance(.7) else None
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("bone_tower", DEAD)
def bone_tower(b: Build) -> None:
    """A tower of bones and skulls, from which the dead keep watch."""
    r, h = b.pick((3, 10), (3, 14), (4, 19))
    soil(b, r + 3)
    wall = [(BONE, 6), ("calcite", 1), ("smooth_basalt", 1)]
    tower(b, 0, 0, r, h, wall, "dark_oak_planks", things=["chest:" + STORE, "barrel:" + STORE, "logs", "chest:" + STORE, "crafting_table", "banner:black", "bed:black", "fletching_table"])
    for a in range(8):                     # ribs outside
        c, s = math.cos(a * math.pi / 4 + .4), math.sin(a * math.pi / 4 + .4)
        line(b, (c * (r + 2), 0, s * (r + 2)), (c * (r + 1), h // 2, s * (r + 1)), BONE), line(b, (c * (r + 1), h, s * (r + 1)), (c * (r + 2), h + 4, s * (r + 2)), BONE), line(b, (c * (r + 1), h // 2, s * (r + 1)), (c * (r + 1), h, s * (r + 1)), "smooth_basalt")
    y = h - 3                              # a great skull over the door
    for s in (-1, 1):
        b.fill(s, y, r, s, y + 1, r, "black_concrete"), b.set(s, y, r - 1, GLOW)
    b.set(0, y - 1, r, "black_concrete")
    for x in range(-1, 2):
        b.set(x, y - 2, r + 1, BONE if x else "black_concrete")
    b.fill(-1, y + 2, r + 1, 1, y + 2, r + 1, BONE)
    b.set(0, h + 1, 0, "soul_soil"), b.set(0, h + 2, 0, "soul_fire")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1, lamps=0)


@kind("black_pyramid", DEAD)
def black_pyramid(b: Build) -> None:
    """Smooth, dark and with a line of green fire; its tip hangs loose."""
    r = b.pick(7, 10, 14)
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, "polished_blackstone")
    cut = b.pick(5, 7, 10)
    for y in range(1, cut + 1):
        q = r - y + 1
        b.fill(-q, y, -q, q, y, q, [("polished_blackstone", 5), ("blackstone", 1), ("obsidian", .7)])
        for x in (-q, q):
            for z in (-q, q):
                b.set(x, y, z, "crying_obsidian" if y % 2 else GLOW)
    q = r - cut
    b.fill(-q + 1, cut, -q + 1, q - 1, cut, q - 1, GLOW), b.fill(0, cut + 1, 0, 0, cut + 2, 0, "end_rod[facing=up]")
    for i in range(q + 1):                 # the tip, on a ray of light
        b.fill(-q + i, cut + 3 + i, -q + i, q - i, cut + 3 + i, q - i, "polished_blackstone" if i % 2 else [("obsidian", 2), ("crying_obsidian", 1)])
    k = b.pick(3, 4, 6)                    # the chamber
    room = Room(b, -k + 1, -k + 1, k - 1, k - 1, 1, 3)
    b.fill(-k + 1, 1, -k + 1, k - 1, 3, k - 1, "air"), b.fill(-1, 1, k, 1, 3, r, "air"), b.fill(-2, 1, r - 2, 2, 4, r, BLACK), b.fill(-1, 1, r - 2, 1, 3, r, "air"), b.fill(-2, 4, k, 2, 4, r, BLACK), b.fill(-2, 5, r, 2, 5, r, "polished_blackstone")
    for s in (-1, 1):
        b.fill(s * 2, 1, k, s * 2, 3, r, BLACK), b.set(s * 2, 3, r, GLOW)
    b.set(0, 1, -k + 2, "polished_blackstone_bricks"), b.set(0, 2, -k + 2, "soul_lantern"), room.keep(0, -k + 2, 1), hall(b, room, 0, k - 1)
    furnish(room, ["lamp", "chest:ancient_city", "barrel:" + STORE, "banner:lime", "banner:lime", "chest:" + STORE])
    b.entry = (0, r + 2)
    surroundings(b, 1, lamps=0)
