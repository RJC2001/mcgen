"""Hell: horns, red stone and rivers of fire."""

from __future__ import annotations

import math

from .build import Build
from .kinds import kind
from .kit import arch, hall, keep_, slits, tower
from .parts import Room, battlement, furnish, surroundings
from .places import NETHER
from .shapes import blob, line, pool, round_cells

HELL = (*NETHER, "badlands", "desert", "mountains", "savanna", "dripstone", "deep_dark")
STORE, SMITH = "nether_bridge", "village/village_weaponsmith"
RED = [("red_nether_bricks", 5), ("nether_bricks", 2)]
DARK = [("nether_bricks", 5), ("cracked_nether_bricks", 1), ("polished_blackstone_bricks", 1)]
BURNT = [("netherrack", 5), ("blackstone", 2), ("magma_block", 1)]
HORN = "bone_block[axis=y]"


def scorch(b: Build, r: float) -> None:
    b.disc(0, 0, r, 0, 0, BURNT)


def horn(b: Build, x, y, z, s: int, size: float, stuff=HORN) -> None:
    """A horn that goes out to the side and then up."""
    last = (x, y, z)
    for i in range(1, 7):
        t = i / 6
        now = (x + s * size * .8 * math.sin(t * 1.7), y + size * t * t * 1.3, z)
        line(b, last, now, stuff, .5 if t < .5 and size > 4 else 0)
        last = now


def fire(b: Build, x, y, z) -> None:
    b.set(x, y, z, "netherrack"), b.set(x, y + 1, z, "fire")


@kind("infernal_fortress", HELL)
def infernal_fortress(b: Build) -> None:
    """A red keep with horns, behind walls that burn."""
    r, h, q = b.pick((7, 5, 3), (10, 6, 4), (12, 7, 5))
    scorch(b, r + 2), b.fill(-r, 0, -r, r, 0, r, "polished_blackstone_bricks")
    b.ring(-r, -r, r, r, 1, h, DARK), battlement(b, -r, -r, r, r, h + 1, DARK)
    for x in (-r, r):
        for z in (-r, r):
            b.fill(x - 1, 0, z - 1, x + 1, h + 3, z + 1, RED)
            for dx in (-1, 1):
                for dz in (-1, 1):
                    b.fill(x + dx, h + 4, z + dz, x + dx, h + 5, z + dz, "nether_brick_fence")
            fire(b, x, h + 4, z)
    top = h + b.pick(5, 7, 9)
    room = keep_(b, -q, -q - 1, q, q - 1, 0, top, RED, "polished_blackstone_bricks")
    slits(b, -q, -q - 1, q, q - 1, 3, "orange_stained_glass"), slits(b, -q, -q - 1, q, q - 1, 8, "orange_stained_glass")
    b.fill(-q + 1, 6, -q, q - 1, 6, q - 2, "crimson_planks")
    up = Room(b, -q + 1, -q, q - 1, q - 2, 7, top - 7)
    for y in range(1, 7):
        b.set(-q + 1, y, -q, "ladder[facing=south]")
    for f in (room, up):
        f.keep(-q + 1, -q), f.keep(-q + 1, -q + 1)
    room.h = 5
    b.fill(-1, 1, q - 1, 1, 3, q - 1, DARK), b.door(0, 1, q - 1, wood="crimson"), hall(b, room, 0, q - 2)
    furnish(room, ["lamp", "chest:" + STORE, "banner:red", "banner:red", "stack:" + STORE, "smithing_table", "seat"]), furnish(up, ["lamp", "chest:" + STORE, "shelf", "banner:red", "lectern", "barrel:" + STORE])
    for s in (-1, 1):
        horn(b, s * q, top, 0, s, b.pick(3, 4, 5))
        b.set(s * 2, 10 if top > 11 else 5, q - 1, "shroomlight")
    b.fill(-3, 1, r - 1, 3, h + 2, r + 1, RED), arch(b, -1, 1, 4, r - 1, r + 1)
    for s in (-1, 1):
        b.set(s * 2, h, r + 1, "shroomlight"), horn(b, s * 3, h + 1, r, s, 2.6), b.set(s, 4, r + 1, HORN)
    if r - q > 3 and b.size != "small":    # a moat of fire inside
        for s in (-1, 1):
            pool(b, [(s * (r - 2), z) for z in range(-r + 3, r - 2)], 0, "lava", "nether_bricks")
    b.entry = (0, r + 2)
    surroundings(b, 1, lamps=0)


@kind("demon_gate", HELL)
def demon_gate(b: Build) -> None:
    """The mouth of a beast through which the demons come."""
    w, h = b.pick((4, 8), (5, 11), (7, 15))
    scorch(b, w + 4)
    z1 = b.pick(3, 4, 5)
    for y in range(0, h + 1):              # the head
        q = w + 1.5 * math.sin(y / h * 3)
        b.fill(-round(q), y, -z1, round(q), y, 0, RED)
    b.fill(-w + 1, 1, -z1, w - 1, h // 2, 0, "air"), b.fill(-w + 1, 1, -z1, w - 1, h // 2, -z1, "magenta_stained_glass")
    b.fill(-w + 1, 1, -z1 + 1, w - 1, h // 2, -z1 + 1, "purple_stained_glass")
    for x in range(-w + 1, w, 2):          # teeth
        b.fill(x, h // 2 - (1 if x % 4 else 0), 0, x, h // 2, 0, HORN)
        if abs(x) > 1:
            b.set(x, 1, 0, HORN)
    e = h // 2 + 2
    for s in (-1, 1):                      # eyes, brows, horns
        x = s * (w // 2 + 1)
        b.fill(x - (s > 0), e, 0, x + (s < 0), e + b.pick(0, 1, 1), 0, "shroomlight"), b.set(x, e, 0, "black_concrete")
        line(b, (s, e + 1, 1), (s * (w + 1), e + 3, 1), "nether_bricks"), horn(b, s * (w + 1), h - 1, -z1 // 2, s, b.pick(4, 5, 7))
        b.fill(s * (w + 2), 0, 3, s * (w + 2), 2, 3, "polished_blackstone_bricks"), fire(b, s * (w + 2), 3, 3)
    b.fill(-1, e, 1, 1, e, 1, RED), b.set(-1, e - 1, 1, "black_concrete"), b.set(1, e - 1, 1, "black_concrete"), b.set(0, e - 1, 1, "nether_bricks")
    b.fill(-1, 0, 0, 1, 0, 4, "red_nether_bricks"), b.chest(w - 1, 1, -z1 + 2, "west", STORE) if w > 4 else None
    b.entry = (0, 5)
    surroundings(b, 2, lamps=0)


@kind("hellforge", HELL)
def hellforge(b: Build) -> None:
    """An anvil as big as a cart, over a lake of lava."""
    r = b.pick(6, 8, 11)
    scorch(b, r + 1), b.disc(0, 0, r, 0, 0, "polished_blackstone_bricks")
    pool(b, round_cells(r - 2), 0, "lava", "nether_bricks")
    b.disc(0, 0, b.pick(2, 3, 4), 0, 0, "polished_blackstone")
    b.fill(-1, 0, 0, 1, 0, r, "polished_blackstone_bricks")
    k = b.pick(0, 1, 1)                    # the anvil
    b.fill(-2 - k, 1, -1, 2 + k, 1, 1, "iron_block"), b.fill(-1, 2, 0 - k, 1, 2 + k, 0 + k, "iron_block"), b.fill(-2 - k, 3 + k, -1, 2 + k, 4 + k, 1, "iron_block"), b.fill(-4 - k, 4 + k, 0, -3 - k, 4 + k, 0, "iron_block")
    b.fill(1, 5 + k, 0, 2 + k, 5 + k, 0, "magma_block")
    n = b.pick(4, 6, 8)
    for i in range(n):
        a = (i + .5) * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        h = b.pick(4, 6, 8)
        b.fill(x, 1, z, x, h, z, DARK), b.set(x, h + 1, z, "shroomlight"), line(b, (x, h, z), (x * .75, h + 2, z * .75), HORN)
        if h > 4:
            b.set(round(x * .75), h + 1, round(z * .75), "chain[axis=y]"), b.set(round(x * .75), h, round(z * .75), "lantern[hanging=true]")
    b.set(-1, 1, r - 1, "smithing_table"), b.chest(1, 1, r - 1, "west", SMITH)
    b.entry = (0, r + 1)
    surroundings(b, 1, lamps=0)


@kind("lava_altar", HELL)
def lava_altar(b: Build) -> None:
    """A stepped altar with fire falling down its four sides."""
    n, step = b.pick((3, 2), (4, 2), (5, 2))
    r = n * step + 1
    scorch(b, r + 2)
    for i in range(n):
        q = r - i * step
        b.fill(-q, i * 2 + 1 if i else 0, -q, q, i * 2 + 2, q, RED if i % 2 else DARK)
        for x in (-q, q):
            for z in (-q, q):
                b.set(x, i * 2 + 3, z, "polished_blackstone_wall"), b.set(x, i * 2 + 4, z, "lantern") if i % 2 == 0 else fire(b, x, i * 2 + 3, z)
    top = n * 2
    for i in range(n * 2):                 # a stair up the front
        z = r + 1 - i
        b.fill(-1, 1, z, 1, i + 1, z, DARK), b.fill(-1, i + 1, z, 1, i + 1, z, "nether_brick_stairs[facing=north]"), b.fill(-1, i + 2, z, 1, i + 4, z, "air")
    for i in range(n):                     # and channels of lava at the sides
        q = r - i * step
        for s in (-1, 1):
            b.fill(s * q, i * 2 + 1, 0, s * q, i * 2 + 2, 0, "magma_block"), b.set(s * (q - 1), i * 2 + 2, 0, "magma_block")
    b.fill(0, top, -1, 0, top, -1, "obsidian"), b.set(0, top + 1, -1, "crying_obsidian"), fire(b, 0, top + 2, -1)
    for s in (-1, 1):
        horn(b, s * 2 if n > 3 else s, top + 1, -1, s, b.pick(3, 4, 5)), b.set(s * 2 if n > 3 else s, top + 1, -1, "nether_bricks")
    b.entry = (0, r + 2)
    surroundings(b, 1, lamps=0)


@kind("imp_burrow", HELL)
def imp_burrow(b: Build) -> None:
    """A crooked hill with holes, out of which little eyes look."""
    n = b.pick(1, 2, 3)
    scorch(b, b.pick(6, 9, 11))
    for i in range(n):
        cx, cz, r, h = ((0, 0, 4, 7), (6, 3, 3, 5), (-5, 5, 3, 6))[i]
        h += b.pick(0, 1, 3)
        lean = (.25, -.3, .2)[i]
        for y in range(0, h + 1):
            q = r * (1 - (y / h) ** 1.6) + 1
            b.disc(cx + lean * y, cz, q, y, y, BURNT)
        x = round(cx + lean * h)
        b.set(x, h + 1, cz, "campfire[lit=true]")
        b.fill(cx - 1, 1, cz, cx + 1, 2, cz + 1, "air"), b.fill(cx, 1, cz, cx, 2, cz + r + 1, "air")
        b.chest(cx - 1, 1, cz, "east", STORE), b.barrel(cx + 1, 1, cz, "up", STORE), b.set(cx, 3, cz, "shroomlight")
        for a in (.5, 2.6, 4.2):           # holes with eyes
            y = 3 + i % 2
            q = r * (1 - (y / h) ** 1.6) + 1
            x, z = cx + lean * y + math.cos(a) * q, cz + math.sin(a) * q
            b.set(round(x), y, round(z), "black_concrete"), b.set(round(x), y + 1, round(z), "ochre_froglight[axis=y]")
    for i in range(b.pick(2, 4, 6)):
        a = b.rng.uniform(0, 6.3)
        x, z = round(math.cos(a) * b.pick(6, 9, 11)), round(math.sin(a) * b.pick(6, 9, 11))
        if b.empty(x, 1, z):
            b.set(x, 0, z, "netherrack"), b.fill(x, 1, z, x, b.rng.randint(1, 3), z, HORN)
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("hell_tower", HELL)
def hell_tower(b: Build) -> None:
    """A red tower with a crown of horns and an eye of fire."""
    r, h = b.pick((2, 12), (3, 15), (4, 19))
    scorch(b, r + 4)
    tower(b, 0, 0, r, h, RED, "crimson_planks", things=["chest:" + STORE, "barrel:" + STORE, "banner:red", "bed:red", "shelf", "brewing_stand", "chest:" + STORE, "smithing_table"], glass="orange_stained_glass")
    for y in range(4, h, 5):
        b.disc(0, 0, r + 1, y, y, "nether_bricks", inner=r + .2)
    for a in range(6):
        c, s = math.cos(a * math.pi / 3 + .5), math.sin(a * math.pi / 3 + .5)
        line(b, (c * (r + 3), 0, s * (r + 3)), (c * (r + 1), 5, s * (r + 1)), "nether_bricks")
        last = (c * (r + .6), h, s * (r + .6))
        for i in range(1, 6):
            t = i / 5
            now = (c * (r + 2.5 * math.sin(t * 2.6)), h + t * (4 + r), s * (r + 2.5 * math.sin(t * 2.6)))
            line(b, last, now, HORN)
            last = now
    b.fill(0, h + 1, 0, 0, h + 2, 0, "nether_brick_fence"), blob(b, 0, h + 4, 0, 1.4, 1.4, 1.4, "shroomlight"), b.set(0, h + 4, 1, "black_concrete")
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@kind("demon_statue", HELL)
def demon_statue(b: Build) -> None:
    """A winged demon on a throne of skulls."""
    k = b.pick(1, 1.3, 1.65)
    p = lambda v: round(v * k)  # noqa: E731
    skin, dark = [("red_nether_bricks", 4), ("red_terracotta", 2)], "nether_bricks"
    box = lambda x0, y0, z0, x1, y1, z1, what=skin: b.fill(p(x0), p(y0), p(z0), p(x1), p(y1), p(z1), what)  # noqa: E731
    scorch(b, p(7))
    box(-4, 0, -4, 4, 2, 3, DARK), box(-3, 2, -4, 3, 8, -3, DARK)                        # the throne
    for s in (-1, 1):
        box(s * 3.4, 2, -3, s * 4, 5, 2, DARK), box(s, 3, -2, s * 2.4, 4.4, 3), box(s, 0, 3, s * 2.4, 4, 4), box(s, 0, 4, s * 2.4, 0, 5.4, dark)
        box(s * 3.4, 6, -2, s * 4.6, 10, 0), box(s * 3.4, 5.4, -1, s * 4.6, 6.4, 3), b.set(p(s * 4), p(6.4) + 1, p(3), "netherrack"), b.set(p(s * 4), p(6.4) + 2, p(3), "fire")
        horn(b, p(s * 1.4), p(14), p(-1), s, 3.4 * k)
        a, c = (s * p(2), p(10), p(-3)), (s * p(6), p(15), p(-4))                       # wings
        line(b, a, c, dark, .5)
        for i in range(4):
            e = (s * p(8 - i * 1.7), p(8.5 - i), p(-4))
            line(b, c, e, dark)
            for t in range(1, 8):
                for u in range(0, 4):
                    g = (s * p(8 - (i + u / 4) * 1.7), p(8.5 - i - u / 4), p(-4))
                    b.set(round(c[0] + (g[0] - c[0]) * t / 8), round(c[1] + (g[1] - c[1]) * t / 8), p(-4), "black_wool", keep=True) if i < 3 else None
    box(-2.6, 4.4, -2.4, 2.6, 10, 0), box(-3, 9, -2.4, 3, 10.4, .4), box(-1.5, 10.4, -2, 1.5, 14, 1)
    f = p(1)
    for s in (-1, 1):
        b.set(p(s * .9), p(12.6), f, "shroomlight"), b.set(p(s * .9), p(13.4), f + 1, dark), b.set(p(s * .9), p(11), f + 1, HORN)
        b.set(p(s * .9), p(13.4), f, dark)
    b.fill(p(-.9), p(11), f, p(.9), p(11), f, "black_concrete")
    b.fill(-1, p(5), p(0), 1, p(5), p(0), "gold_block")
    b.entry = None
    surroundings(b, 1, lamps=0)
