"""Under the mountain: halls, forges and vaults of the dwarves."""

from __future__ import annotations

import math

from .build import Build
from .kinds import kind
from .kit import hall, keep_, slits
from .parts import Room, battlement, furnish, surroundings
from .shapes import blob, column, line, rock

DEEP = ("mountains", "taiga", "snowy", "plains", "forest", "dark_forest", "birch_forest", "badlands", "dripstone", "deep_dark", "lush_caves", "basalt")
STORE, SMITH, MINE = "stronghold_corridor", "village/village_weaponsmith", "abandoned_mineshaft"
WALL = [("deepslate_bricks", 6), ("cracked_deepslate_bricks", 1), ("deepslate_tiles", 1)]
DARK, PALE = "polished_deepslate", "polished_andesite"


def heap(b: Build, r: float, h: float, cz: float = 0, rz: float = 0) -> None:
    """A hill of the rock of the place, with some ground on top."""
    stuff = rock(b)
    blob(b, 0, 0, cz, r, h, rz or r, stuff)
    for x in range(-math.ceil(r), math.ceil(r) + 1):
        for z in range(math.floor(cz - (rz or r)), math.ceil(cz + (rz or r)) + 1):
            for y in range(math.ceil(h), 0, -1):
                if not b.empty(x, y, z):
                    if b.empty(x, y + 1, z) and b.chance(.75):
                        b.set(x, y, z, b.style.ground)
                    break
    for x, y, z in [p for p in b.cells if p[1] < 0]:
        b.drop(x, y, z)


def brazier(b: Build, x, y, z, high: int = 1) -> None:
    b.fill(x, y, z, x, y + high - 1, z, DARK), b.set(x, y + high, z, "campfire[lit=true]")


def bearded(b: Build, x, y, z, k: int, stuff: str = "polished_andesite", metal: str = "gold_block") -> int:
    """A dwarf of stone who leans on an axe and looks south; tells how high he is."""
    w = 1 + k                              # half of his width
    b.fill(x - w, y, z - w // 2, x + w, y + 1 + k, z + w // 2, DARK), b.fill(x, y, z - w // 2, x, y + k, z + w // 2, stuff) if k else None
    y1, y2 = y + 2 + k, y + 4 + 3 * k
    b.fill(x - w, y1, z - w // 2 - (k > 0), x + w, y2, z + w // 2, stuff), b.fill(x - w, y1, z - w // 2 - (k > 0), x + w, y1, z + w // 2, metal)
    for s in (-1, 1):
        b.fill(x + s * (w + 1), y1 + 1, z - w // 2, x + s * (w + 1), y2, z + w // 2, stuff), b.set(x + s * (w + 1), y1 + 1, z + w // 2 + 1, stuff)
    h0, q = y2 + 1, max(1, w - 1)
    b.fill(x - q, h0, z - q // 2, x + q, h0 + 1 + k, z + max(q // 2, 0), "terracotta")
    f = z + max(q // 2, 0) + 1
    b.fill(x - q, h0 - 1 - 2 * k, f, x + q, h0, f, "orange_terracotta"), b.fill(x - max(0, q - 1), h0 - 2 - 2 * k, f, x + max(0, q - 1), h0 - 2 - 2 * k, f, "orange_terracotta")
    for s in (-1, 1):
        b.set(x + s * max(1, q - k // 2), h0 + 1, f - 1 if not k else f, "black_concrete" if not k else "orange_terracotta") if not k else b.set(x + s * max(1, q - 1), h0 + 1, f - 1, "black_concrete")
    if k:
        b.set(x, h0 + 1, f, "terracotta")
    top = h0 + 2 + k
    b.fill(x - q, top, z - q // 2, x + q, top, z + max(q // 2, 0), metal)
    for dx in range(-q, q + 1, 2) if q % 2 == 0 else (-q, 0, q):
        b.set(x + dx, top + 1, z, metal)
    return top + 1


def axe(b: Build, x, y, z, high: int) -> None:
    b.fill(x, y, z, x, y + high, z, b.post("y", "dark_oak"))
    for dy in (0, -1, -2):
        b.set(x - 1, y + high + dy, z, "iron_block"), b.set(x + 1, y + high + dy, z, "iron_block")
    b.set(x - 2, y + high - 1, z, "iron_block"), b.set(x + 2, y + high - 1, z, "iron_block")


@kind("dwarf_hall", DEEP)
def dwarf_hall(b: Build) -> None:
    """A home in a hill, with a round door and columns inside."""
    w, d, h = b.pick((5, 9, 5), (6, 13, 6), (7, 18, 7))
    heap(b, w + 3, h + 4, -d / 2, d / 2 + 3)
    for p in [p for p in b.cells if p[2] > 1]:
        b.drop(*p)
    room = keep_(b, -w, -d, w, 0, 0, h, WALL, PALE, False)
    b.fill(-1, 0, -d + 1, 1, 0, -1, DARK)
    for y in range(0, h + 2):              # the front, a step out of the hill
        q = w + 1 if y < h - 1 else w - (y - h + 1)
        b.fill(-q, y, 1, q, y, 1, WALL)
    b.fill(-w - 1, 0, 1, w + 1, 0, 1, DARK), b.fill(-2, h + 1, 1, 2, h + 1, 1, DARK), b.fill(-2, 1, 1, 2, 4, 1, DARK), b.fill(-2, 1, 0, 2, 4, 0, WALL)
    b.fill(-1, 1, 0, 1, 3, 1, "spruce_planks"), b.fill(0, 1, 0, 0, 2, 0, "air"), b.door(0, 1, 1, wood="spruce"), b.set(0, 3, 1, "gold_block")
    for s in (-1, 1):
        b.set(s * 4, 3, 1, "yellow_stained_glass"), b.set(s * 4, 3, 0, "yellow_stained_glass"), b.fill(s * 3, 1, 1, s * 3, h, 1, DARK), brazier(b, s * 3, 0, 3)
        for z in range(-d + 3, -1, 4):
            column(b, s * (w - 2), z, 1, h - 1, DARK), room.keep(s * (w - 2), z)
    for z in range(-d + 4, 0, 5):
        b.lamp(0, h - 1, z, hanging=True)
    b.set(0, 0, -d // 2, "magma_block"), b.set(0, 1, -d // 2, "iron_bars"), hall(b, room, 0, -1)
    furnish(room, ["bed:orange", "chest:" + STORE, "stack", "smithing_table", "bed:orange", "barrel:" + STORE, "smoker", "banner:orange", "stack", "chest:" + SMITH, "table", "bed:orange", "logs"][:b.pick(7, 10, 13)])
    b.entry = (0, 2)
    surroundings(b, 1, lamps=0)


@kind("mountain_gate", DEEP)
def mountain_gate(b: Build) -> None:
    """Doors as high as a house in the side of a mountain, and two guards of stone."""
    w, h, k = b.pick((8, 13, 0), (11, 18, 1), (14, 25, 2))
    heap(b, w, h, -3, b.pick(6, 8, 9))
    for x, y, z in [p for p in b.cells if p[2] > 0]:
        b.drop(x, y, z)
    half, top = b.pick((3, 8), (4, 11), (5, 15))
    for y in range(0, top + 1):            # the frame
        q = half + 2 - max(0, y - top + 2)
        b.fill(-q, y, -1, q, y, 1, WALL)
    b.fill(-half - 2, 0, 1, half + 2, 0, 5, DARK)
    for i, s in enumerate((half + 2, half)):
        for e in (-1, 1):
            b.fill(e * s, 1, 1, e * s, top - 1 + i, 1, DARK if i else "chiseled_deepslate")
    for y in range(1, top - 1):
        q = half - 1 - max(0, y - top + 3)
        b.fill(-q, y, 0, q, y, 1, "air"), b.fill(-q, y, 0, q, y, 0, "waxed_weathered_copper"), b.set(0, y, 0, "waxed_oxidized_cut_copper")
    for y in range(3, top - 2, 3):
        for e in (-1, 1):
            b.set(e, y, 0, "gold_block")
    b.fill(0, 1, 0, 0, 2, 0, "air")
    depth = b.pick(4, 6, 7)                # a guard room behind the doors
    room = keep_(b, -half, -depth - 1, half, -1, 0, 5, WALL, PALE, False)
    b.fill(0, 1, -1, 0, 2, -1, "air"), hall(b, room, 0, -2)
    furnish(room, ["lamp", "chest:" + STORE, "barrel:" + STORE, "smithing_table", "chest:" + SMITH, "banner:orange", "bed:orange"])
    for s in (-1, 1):
        x = s * (half + 4 + k)
        b.fill(x - 2 - k, 0, 1, x + 2 + k, 1, 4 + k, DARK), bearded(b, x, 2, 2 + k // 2, k, PALE), brazier(b, s * (half + 1), 1, 4)
    b.entry = (0, 6)
    surroundings(b, 1, lamps=0)


@kind("great_forge", DEEP)
def great_forge(b: Build) -> None:
    """Lava runs from a furnace like a tower to the anvils in the yard."""
    w, d, h = b.pick((6, 9, 9), (8, 12, 12), (11, 16, 16))
    b.fill(-w, 0, -d, w, 0, 0, PALE), b.fill(-w, 1, -d, w, 4, 0, "air")
    for x, z in ((-w, 0), (w, 0), (-w, -d), (w, -d), (-w, -d // 2), (w, -d // 2)):
        b.fill(x, 0, z, x, 5, z, DARK), b.set(x, 6, z, "campfire[lit=true]") if z != -d else None
    b.fill(-w, 1, -d, w, 4, -d, WALL), b.fill(-w, 1, -d, -w, 2, 0, WALL), b.fill(w, 1, -d, w, 2, 0, WALL)
    q = w - 3
    for y in range(0, h):                  # the furnace: a face with a burning mouth
        r = q if y < h * .45 else q - (y - h * .45) * .45
        r = max(2, round(r))
        b.fill(-r, y, -d - 1, r, y, -d + 3, WALL)
    b.fill(-1, 1, -d + 1, 1, 3, -d + 3, "air"), b.fill(-1, 1, -d + 1, 1, 1, -d + 3, "lava"), b.fill(-1, 0, -d + 1, 1, 0, -d + 3, DARK), b.fill(-1, 2, -d + 1, 1, 3, -d + 1, "magma_block")
    for s in (-1, 1):
        b.fill(s * 2, 5, -d + 3, s * 2, 6, -d + 3, "shroomlight") if q > 3 else b.set(s, 5, -d + 3, "shroomlight")
        b.fill(s * 2, h, -d, s * 2, h + 3, -d, DARK), b.set(s * 2, h + 4, -d, "campfire[lit=true]")
    b.fill(-1, 1, -d + 4, 1, 1, -d + 4, DARK), b.fill(0, 1, -d + 4, 0, 1, -d + 4, "iron_bars")
    b.fill(0, 0, -d + 5, 0, 0, -3, "lava"), b.fill(-1, -1, -d + 4, 1, -1, -2, DARK), b.fill(-1, 0, -d + 5, -1, 0, -3, DARK), b.fill(1, 0, -d + 5, 1, 0, -3, DARK)
    for i, z in enumerate(range(-d + 6, -2, 3)):
        for s in (-1, 1):
            b.set(s * 3, 1, z, ("anvil[facing=west]", "smithing_table", "grindstone[face=floor,facing=south]", "blast_furnace[facing=south,lit=true]")[(i + (s > 0)) % 4])
            b.set(s * (w - 1), 1, z, ("iron_block", "raw_iron_block", "coal_block", "raw_gold_block")[(i * 2 + (s > 0)) % 4]) if w > 4 else None
        b.set(0, 0, z, PALE) if i % 2 else None
    b.chest(-w + 1, 1, -d + 1, "south", SMITH), b.chest(w - 1, 1, -d + 1, "south", "village/village_armorer"), b.barrel(w - 1, 1, -1, "up", SMITH)
    b.set(-w + 1, 1, -1, "water_cauldron[level=3]" if not b.style.hot else "cauldron")
    b.entry = (0, 1)
    surroundings(b, 2, lamps=0)


@kind("crystal_mine", DEEP)
def crystal_mine(b: Build) -> None:
    """A way on rails into a hill that is full of crystals."""
    r, h = b.pick((6, 7), (9, 10), (12, 13))
    heap(b, r, h, -r, r + 1)
    blob(b, 0, 1, -r - 1, r - 3, h - 3, r - 3, "air")
    b.disc(0, -r - 1, r - 3, 0, 0, [("cobbled_deepslate", 2), ("tuff", 1), ("amethyst_block", .6)])
    b.fill(-1, 1, -r, 1, 3, 2, "air"), b.fill(-1, 0, -r, 1, 0, 3, "gravel")
    for z in range(-r + 2, 2, 3):          # props
        for x in (-2, 2):
            b.fill(x, 0, z, x, 3, z, b.post("y", "spruce"))
        b.fill(-2, 4, z, 2, 4, z, b.post("x", "spruce"))
    b.set(1, 3, 1, "lantern[hanging=true]"), b.set(1, 4, 1, b.post("x", "spruce"))
    for z in range(-r - 1, 4):
        b.set(0, 1, z, "rail[shape=north_south]")
    gems = ("amethyst_block", "purple_stained_glass", "magenta_stained_glass")
    for i in range(b.pick(4, 7, 11)):      # spikes that grow out of the walls
        a = b.rng.uniform(2.2, 7.2)
        x, z = math.cos(a) * (r - 3), -r - 1 - abs(math.sin(a)) * (r - 3) * .8
        long = b.rng.uniform(2, b.pick(3, 4, 6))
        if abs(x) > 1.5 or z < -r - 2:
            line(b, (x, 0, z), (x * (1 - long / r * .7), long, z + b.rng.uniform(-.5, 1)), gems[i % 3], .5)
    for i in range(b.pick(2, 3, 5)):       # and out of the hill
        a = b.rng.uniform(0, 3.1) + 3.14
        x, z = math.cos(a) * r * .6, -r + math.sin(a) * r * .55
        y = next((y for y in range(h + 2, 0, -1) if not b.empty(round(x), y, round(z))), 1)
        line(b, (x, y, z), (x * 1.3, y + 3, z - 1), gems[i % 2], .5)
    b.set(-1, 1, -r - 1, "sea_lantern"), b.chest(1, 1, -r - 2, "south", MINE), b.barrel(-1, 1, -r - 2, "up", MINE)
    for x in (2, 3):
        b.set(x, 0, 3, b.style.under), b.set(x, 1, 3, "raw_gold_block" if x == 2 else "amethyst_block")
    b.entry = (0, 4)
    surroundings(b, 1)


@kind("rune_vault", DEEP)
def rune_vault(b: Build) -> None:
    """Eight walls with glowing signs around what must never be opened."""
    r, h = b.pick((5, 7), (7, 9), (9, 12))
    inside = lambda x, z, q: max(abs(x), abs(z)) <= q and abs(x) + abs(z) <= q * 1.45  # noqa: E731
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            if inside(x, z, r + 1):
                b.set(x, 0, z, DARK)
            if inside(x, z, r):
                wall = not inside(x, z, r - 1)
                for y in range(1, h):
                    b.set(x, y, z, b.mix(WALL) if wall else "air")
                b.set(x, 0, z, PALE if (x + z) % 2 else DARK) if not wall else None
    for i in range(r):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if inside(x, z, r - i * 1.3):
                    b.set(x, h + i, z, "deepslate_tiles")
    top = h + next(i for i in range(r, -1, -1) if not b.empty(0, h + i, 0))
    b.set(0, top + 1, 0, "sea_lantern")
    runes = ("###.#.###", "#.##.###.", ".#.###.#.", "##.#..##.", "#.#.#.#.#")
    for n, (sx, sz) in enumerate(((-1, 0), (1, 0), (0, -1))):           # signs of light in the walls
        mark = b.rng.choice(runes)
        for i, c in enumerate(mark):
            t, y = i % 3 - 1, 5 - i // 3
            if c == "#":
                b.set(sx * r + (t if sz else 0), y, sz * r + (t if sx else 0), "sea_lantern" if n % 2 else "shroomlight")
    room = Room(b, -r + 1, -r + 1, r - 1, r - 1, 1, 3)
    b.fill(-1, 1, -1, 1, 1, 1, DARK), b.chest(0, 2, 0, "south", "ancient_city")
    for x in (-1, 1):
        for z in (-1, 1):
            b.fill(x, 2, z, x, 3, z, "iron_bars"), b.set(x, 4, z, "gold_block")
    for x in range(-2, 3):
        for z in range(-2, r):
            room.keep(x, z)
    furnish(room, ["chest:" + STORE, "banner:orange", "barrel:" + STORE, "smithing_table"])
    b.fill(-2, 1, r, 2, 4, r, DARK), b.fill(0, 1, r, 0, 2, r, "air"), b.door(0, 1, r, wood="spruce"), b.set(0, 4, r, "shroomlight"), b.set(-1, 3, r, "gold_block"), b.set(1, 3, r, "gold_block")
    for s in (-1, 1):
        brazier(b, s * 3, 0, r + 2, 2)
    b.entry = (0, r + 2)
    surroundings(b, 2, lamps=0)


@kind("stone_golem", DEEP)
def stone_golem(b: Build) -> None:
    """A giant of rock with a burning heart."""
    k = b.pick(1, 1.5, 1.9)
    p = lambda v: round(v * k)  # noqa: E731
    stuff = [("cobbled_deepslate", 3), ("deepslate_tiles", 2), ("tuff", 1), ("mossy_cobblestone", .5)]
    box = lambda x0, y0, z0, x1, y1, z1, what=stuff: b.fill(p(x0), p(y0), p(z0), p(x1), p(y1), p(z1), what)  # noqa: E731
    for s in (-1, 1):
        box(s * 1.4, 0, -1, s * 3.4, 5, 1), box(s * 1.2, 0, -1.4, s * 3.8, 1, 2)
        box(s * 4, 11, -1.2, s * 7.4, 13.6, 1.2), box(s * 5.8, 5, -1 + (s > 0), s * 7.2, 11, 1 + (s > 0)), box(s * 5.4, 2, -1 + (s > 0), s * 7.6, 5, 2 + (s > 0))
        for i in range(3):                 # fingers
            b.fill(p(s * (5.5 + i)), p(1.4), p(1.4), p(s * (5.5 + i)), p(2), p(2), "polished_deepslate")
        b.set(p(s * 6), p(13.6) + 1, 0, "amethyst_cluster[facing=up]")
    box(-2.6, 5, -1.4, 2.6, 7, 1.4), box(-3.4, 7, -1.6, 3.4, 9, 1.8), box(-4.2, 9, -2, 4.2, 13, 2), box(-1.6, 13, -1.4, 1.6, 16, 1.8)
    z = p(2)
    b.fill(-p(1), p(9), z, p(1), p(11), z, "magma_block"), b.fill(0, p(9.5), z, 0, p(10.5), z, "shroomlight")
    for s in (-1, 1):
        b.set(p(s), p(14.6), p(1.8), "shroomlight"), b.set(p(s * 2), p(12), z, "gold_block"), b.set(p(s * 3), p(8), z, "gold_block")
    b.fill(-p(1.6), p(15.4), p(1.8) + 1, p(1.6), p(15.4), p(1.8) + 1, "deepslate_tiles")
    b.fill(-p(1.6), p(13) - 1, p(1.8) + 1, p(1.6), p(13.4), p(1.8) + 1, "moss_block") if not b.style.hot else None
    b.entry = None
    surroundings(b, 2, lamps=0)


@kind("dwarf_king", DEEP)
def dwarf_king(b: Build) -> None:
    """The first king, carved in stone, over his own tomb."""
    k = b.pick(0, 1, 2)
    r = b.pick(4, 6, 8)
    b.fill(-r, 0, -r, r, 0, r, PALE), b.fill(-r + 1, 1, -r + 1, r - 1, 4, r - 2, WALL), b.fill(-r + 2, 1, -r + 2, r - 2, 3, r - 3, "air")
    b.fill(-r + 1, 5, -r + 1, r - 1, 5, r - 2, DARK), battlement(b, -r + 1, -r + 1, r - 1, r - 2, 6, WALL, 3)
    room = Room(b, -r + 2, -r + 2, r - 2, r - 3, 1, 3)
    b.fill(0, 1, r - 2, 0, 2, r - 2, "air"), b.door(0, 1, r - 2, wood="spruce"), hall(b, room, 0, r - 3)
    b.fill(0, 1, -r + 2, 0, 1, -r + 3, "chiseled_deepslate"), room.keep(0, -r + 2, 1), room.keep(0, -r + 3, 1), b.set(0, 2, -r + 2, "candle[candles=4,lit=true]")
    furnish(room, ["lamp", "chest:" + STORE, "chest:" + STORE, "banner:orange", "barrel:" + SMITH])
    b.fill(-2 - k, 6, -2, 2 + k, 6, 2 if r > 4 else 1, DARK)
    top = bearded(b, 0, 7, 0, k, PALE)
    z = 1 + (1 + k) // 2 + 1
    axe(b, 2 + 2 * k if k else 3, 6, min(z, r - 2), 6 + 3 * k)
    for s in (-1, 1):
        brazier(b, s * (r - 1), 0, r, 2), b.fill(s * 2, 2, r - 2, s * 2, 3, r - 2, "gold_block")
    slits(b, -r + 1, -r + 1, r - 1, r - 2, 2, "iron_bars", 4) if top and k else None
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)
