"""Worlds that never were: brass and steam, and the roaring age of diesel."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .modern import entrance
from .parts import Room, furnish, hip, house, surroundings
from .shapes import blob, dress, line, shell, sign, turret

SMITH, ENGINE = "village/village_toolsmith", "village/village_weaponsmith"
BRASS, OLD, GREEN, GRATE = "waxed_cut_copper", "waxed_exposed_copper", "waxed_oxidized_cut_copper", "waxed_copper_grate"


# ---------------------------------------------------------------------------
# brass and steam
# ---------------------------------------------------------------------------
def brass(b: Build) -> None:
    """Bricks and copper; the wood stays that of the biome."""
    dress(b, base="polished_deepslate" if not b.style.hot else "polished_blackstone", wall="bricks" if not b.style.hot else "red_nether_bricks", roof=b.rng.choice((BRASS, "waxed_exposed_cut_copper", GREEN)), trim=BRASS,
          stone="bricks" if not b.style.hot else "red_nether_bricks", accent=BRASS, light="lantern", dye="orange", dye2="brown", flat=False, glass="yellow_stained_glass_pane")


def gear(b: Build, cx, cy, z, r: float, what: str = "", along: str = "x") -> None:
    """A toothed wheel standing in the plane of x (or z) and y."""
    what = what or b.rng.choice((OLD, "waxed_copper_block", "waxed_weathered_copper", "gold_block"))
    n = max(6, round(r * 3))
    for u in range(-math.ceil(r) - 1, math.ceil(r) + 2):
        for v in range(-math.ceil(r) - 1, math.ceil(r) + 2):
            far, a = math.hypot(u, v), math.atan2(v, u)
            tooth = r < far <= r + 1.1 and math.cos(a * n) > .1
            if tooth or r - 1.2 < far <= r + .1 or far < 1 or far < r and min(abs(u), abs(v)) < .5:
                b.set(*((cx + u, cy + v, z) if along == "x" else (z, cy + v, cx + u)), what if far >= 1 else "polished_deepslate")


def stack(b: Build, x, z, y0, y1, r: float = 1) -> None:
    """A tall chimney that smokes."""
    b.disc(x, z, r, y0, y1, "bricks" if not b.style.hot else "nether_bricks")
    for y in range(y0 + 3, y1, 4):
        b.disc(x, z, r, y, y, "waxed_copper_block", inner=r - .9)
    b.disc(x, z, r + .8, y1, y1, "waxed_copper_block"), b.set(x, y1 - 1, z, "hay_block"), b.set(x, y1, z, "campfire[lit=true,signal_fire=true]")


def dial(b: Build, x, y, z, r: int, way: str) -> None:
    """A clock on a wall."""
    dx, _, dz = B.SIDES[way]
    for u in range(-r, r + 1):
        for v in range(-r, r + 1):
            if math.hypot(u, v) <= r + .3:
                hand = u == 0 and 0 <= v < r or v == 0 and 0 <= u < r - 1
                edge = math.hypot(u, v) > r - .7
                b.set(x + (u if dz else 0), y + v, z + (u if dx else 0), "black_concrete" if hand else "waxed_copper_block" if edge else "ochre_froglight[axis=%s]" % ("z" if dz else "x"))


@kind("inventor_house")
def inventor_house(b: Build) -> None:
    brass(b)
    st = b.style
    w, d, floors = b.pick((8, 7, 1), (12, 9, 2), (15, 10, 2))
    rooms = house(b, 0, 0, w, d, floors, 4, "side", gap=4)
    furnish(rooms[0], ["lamp", "smithing_table", "blast_furnace", "chest:" + SMITH, "table", "anvil", "waxed_copper_bulb[lit=true]", "lectern", "grindstone", *(["bed"] if floors == 1 else [])])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "bookshelf", "cartography_table", "chest:" + SMITH, "brewing_stand", "shelf", "waxed_copper_bulb[lit=true]"])
    r = b.pick(2, 3, 3)                    # wheels on the side wall turn into each other
    for i, (z, y, q) in enumerate(((d // 2 - 1, 4, r), (d // 2 + r + 1, 4 + r, r - 1))[:b.pick(1, 2, 2)]):
        gear(b, z, y, w + 1, q, along="z")
    cx, cz = -3, d // 2                    # a boiler with a pipe over the roof
    b.disc(cx, cz, 2, 0, 0, B.full(st.base)), b.disc(cx, cz, 1.4, 1, 4, "waxed_copper_block"), b.disc(cx, cz, 1.4, 2, 2, "polished_deepslate"), b.set(cx, 5, cz, "waxed_copper_block")
    b.set(cx, 1, cz + 2, "blast_furnace[facing=south,lit=true]")
    top = b.top + 2
    b.fill(cx, 5, cz, cx, top, cz, OLD), b.set(cx, top + 1, cz, "campfire[lit=true]")
    b.fill(cx + 1, 4, cz - 1, 0, 4, cz - 1, OLD)
    y = b.top                              # a glass eye on the roof
    b.fill(w - 3, y, d // 2, w - 3, y + 1, d // 2, "waxed_copper_block"), blob(b, w - 3, y + 3, d // 2, 1.2, 1.2, 1.2, "yellow_stained_glass"), b.set(w - 3, y + 3, d // 2, "sea_lantern")
    surroundings(b, 3, trees=1)


@kind("steam_factory")
def steam_factory(b: Build) -> None:
    brass(b)
    st = b.style
    w, d, h = b.pick((11, 9, 6), (17, 12, 7), (22, 15, 8))
    room = shell(b, 0, 0, 0, w, h, d, [(st.wall, 8), ("granite", 1)] if not st.hot else st.wall, "polished_deepslate", B.full(st.floor))
    b.ring(0, 0, w, d, 0, 0, B.full(st.base))
    for x in range(0, w + 1, 4):
        for z in (0, d):
            b.fill(x, 1, z, x, h, z, "waxed_copper_block")
    for x in range(1, w):
        if x % 4 in (2, 3) and x < w:
            for z in (0, d):
                b.fill(x, 3, z, x, h - 2, z, st.glass)
    for x in range(0, w, 4):               # a roof like a saw
        for i in range(4):
            if x + i <= w:
                b.fill(x + i, h, 0, x + i, h + 3 - i, d, st.wall)
                b.fill(x + i, h + 4 - i, 0, x + i, h + 4 - i, d, b.stair(BRASS, "west"))
                b.fill(x + i, h + 1, 1, x + i, h + 3 - i, d - 1, "air") if i < 3 else None
        b.fill(x, h + 1, 1, x, h + 3, d - 1, "yellow_stained_glass")
        b.fill(x + 1, h, 2, min(w - 1, x + 2), h, d - 2, "air")
    m = w // 2
    b.fill(m - 1, 1, d, m + 2, 4, d, B.full(st.floor)), b.door(m, 1, d), b.door(m + 1, 1, d, hinge="right")
    room.keep(m, d - 1, 1), room.keep(m + 1, d - 1, 1)
    for x in range(3, w - 2, 5):           # engines in a row
        b.fill(x, 1, 3, x + 1, 2, 4, "waxed_copper_block"), b.set(x, 1, 5, "blast_furnace[facing=south,lit=true]"), b.set(x + 1, 1, 5, "waxed_copper_grate"), b.fill(x, 3, 3, x, h - 1, 3, OLD)
        b.set(x + 1, 3, 4, "waxed_copper_bulb[lit=true]"), room.keep(x, 4, 2), room.keep(x + 1, 4, 1)
    gear(b, m, h // 2 + 1, 1, min(3, h // 2 - 1))
    furnish(room, ["chest:" + SMITH, "smithing_table", "anvil", "chest:" + ENGINE, "crafting_table", "barrel:" + SMITH, "grindstone"])
    for i in range(b.pick(1, 2, 3)):
        stack(b, 3 + i * 6, -2, 0, h + b.pick(8, 10, 13), 1)
        b.fill(3 + i * 6, 3, -1, 3 + i * 6, 3, 0, "waxed_copper_block")
    b.entry = (m, d + 1)
    surroundings(b, 2)


@kind("clock_tower")
def clock_tower(b: Build) -> None:
    brass(b)
    st = b.style
    r, tall = b.pick((3, 16), (4, 20), (5, 23))
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, B.full(st.base)), b.ring(-r - 1, -r - 1, r + 1, r + 1, 1, 1, b.slab(st.base))
    b.fill(-r, 1, -r, r, tall, r, "air"), b.ring(-r, -r, r, r, 1, tall, st.wall)
    rooms = []
    for x in (-r, r):
        for z in (-r, r):
            b.fill(x, 0, z, x, tall, z, "waxed_copper_block")
    top = tall - r - 1                     # the middle of the clock
    for y in range(0, tall - 3, 5):
        b.fill(-r + 1, y, -r + 1, r - 1, y, r - 1, B.full(st.floor))
        b.ring(-r, -r, r, r, y, y, BRASS) if y else None
        room = Room(b, -r + 1, -r + 1, r - 1, r - 1, y + 1, 4)
        room.keep(-r + 1, -r + 1), room.keep(-r + 1, -r + 2), room.keep(0, r - 1)
        rooms.append(room)
        for x, z in ((0, r), (r, 0), (-r, 0), (0, -r)):
            if y + 3 < top - r and (y or z != r):
                b.fill(x, y + 2, z, x, y + 3, z, st.glass)
    for y in range(1, rooms[-1].y):
        b.set(-r + 1, y, -r + 1, "ladder[facing=south]")
    for (x, z), way in (((0, r), "south"), ((0, -r), "north"), ((r, 0), "east"), ((-r, 0), "west")):
        dial(b, x, top, z, r - 1, way)
    for room in rooms:
        furnish(room, ["lamp", *b.rng.sample(["chest:" + SMITH, "bookshelf", "smithing_table", "waxed_copper_bulb[lit=true]", "lectern", "barrel:" + SMITH, "grindstone"], 4)])
    b.set(0, top - 1, 0, "polished_deepslate"), gear(b, 0, top, 0, max(1.2, r - 2.2), "gold_block")
    b.ring(-r - 1, -r - 1, r + 1, r + 1, tall + 1, tall + 1, B.full(st.trim)), b.fill(-r, tall + 1, -r, r, tall + 1, r, B.full(st.floor))
    end = hip(b, -r, -r, r, r, tall + 2, st.roof, st.trim, over=0, steep=b.size != "large")
    b.set(0, end + 1, 0, "lightning_rod[facing=up]")
    b.fill(-1, 1, r, 1, 3, r, B.full(st.accent)), b.door(0, 1, r), b.set(0, 1, r + 1, "air"), b.set(0, 0, r + 1, B.full(st.base))
    b.fill(-1, 1, r + 1, 1, 1, r + 1, "air")
    b.entry = (0, r + 2)
    surroundings(b, 3, trees=1)


@kind("airship")
def airship(b: Build) -> None:
    """It hangs at its mast, ready to leave."""
    brass(b)
    st = b.style
    long, r = b.pick((8, 4), (12, 5), (15, 6))
    cy = b.pick(15, 19, 23)
    cloth = b.rng.sample(("red", "white", "brown", "orange", "yellow", "black"), 2)
    for x in range(-long, long + 1):       # the bag
        q = r * math.sqrt(max(0, 1 - (abs(x) / (long + .4)) ** 2.4)) + .2
        for y in range(-r, r + 1):
            for z in range(-r, r + 1):
                far = math.hypot(y, z)
                if far <= q:
                    b.set(x, cy + y, z, "air" if far < q - 1.4 and abs(x) < long - 1 else "waxed_copper_block" if x % 6 == 0 else cloth[abs(round(math.atan2(y, z) * 2)) % 2] + "_wool")
    for y in range(-r, r + 1):             # fins at the tail
        for x in range(-long - 1, -long + 4):
            if abs(y) > 0 and abs(y) <= r - (x + long) * .5:
                b.set(x, cy + y, 0, BRASS, keep=True), b.set(x, cy, y, BRASS, keep=True)
    k, gy = b.pick(3, 5, 7), cy - r - 4    # the gondola
    b.fill(-k, gy, -1, k, gy, 1, B.full(st.floor)), b.ring(-k, -2, k, 2, gy, gy, "waxed_copper_block")
    b.ring(-k, -2, k, 2, gy + 1, gy + 1, B.full(st.floor))
    b.fill(-k + 1, gy + 1, -1, k - 1, gy + 3, 1, "air")
    for x in range(-k, k + 1, 2 if k % 2 == 0 else k):
        for z in (-2, 2):
            for y in range(gy + 2, cy + 1):
                if b.empty(x, y, z):
                    b.set(x, y, z, "chain[axis=y]")
    for z in (-1, 1):                      # propellers on arms
        b.set(-k - 1, gy, z, "polished_deepslate"), b.set(-k - 2, gy, z, "waxed_copper_block")
        for d in (-1, 1):
            b.set(-k - 2, gy + d, z, b.fence()), b.set(-k - 2, gy, z + d * 1, b.fence(), keep=True)
    b.set(k - 1, gy + 1, 0, "lectern[facing=west]"), b.chest(-k + 1, gy + 1, 0, "east", SMITH), b.set(-k + 1, gy + 1, 1, "blast_furnace[facing=north,lit=true]"), b.barrel(-k + 1, gy + 1, -1, "up", SMITH)
    if k > 3:
        b.set(0, gy + 1, -1, "crafting_table"), b.bed(1, gy + 1, 1, "east", "orange")
    mx = k + 3                             # the mast with a gangway
    b.fill(mx, 0, 0, mx, gy + 2, 0, "polished_deepslate" if not st.hot else "polished_blackstone"), b.disc(mx, 0, 2.3, 0, 0, B.full(st.base))
    for y in range(1, gy + 1):
        b.set(mx, y, 1, "ladder[facing=south]")
        if y % 4 == 0:
            b.set(mx - 1, y, 0, "waxed_copper_block"), b.set(mx + 1, y, 0, "waxed_copper_block")
    b.fill(k + 1, gy, -1, mx + 1, gy, 2, "waxed_copper_grate", keep=True), b.set(mx, gy, 1, "ladder[facing=south]")
    b.set(k, gy + 1, 0, "air"), b.set(k, gy + 1, 1, "air"), b.set(k - 1, gy + 1, 0, "air"), b.set(k - 1, gy + 1, -1, "lectern[facing=west]")
    b.set(mx, gy + 3, 0, "lantern[hanging=false]")
    b.disc(0, 0, b.pick(4, 5, 6), 0, 0, [("polished_deepslate", 1), ("gravel", 2)], keep=True)
    b.barrel(-2, 1, 1, "up", SMITH), b.set(-1, 1, 1, "barrel[facing=south]"), b.set(-2, 1, -1, "coal_block")
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("great_engine")
def great_engine(b: Build) -> None:
    """A beam engine with a wheel taller than a man."""
    brass(b)
    st = b.style
    k = b.pick(1, 1.3, 1.6)
    w, d = round(9 * k), round(3 * k)
    b.fill(-w - 1, 0, -d - 1, w + 1, 0, d + 1, B.full(st.base)), b.ring(-w - 1, -d - 1, w + 1, d + 1, 0, 0, "waxed_copper_block")
    r = round(3 * k)                       # the wheel turns between two bearings
    cy = r + 2
    for z in (-1, 0, 1) if b.size == "large" else (0,):
        gear(b, round(w * .55), cy, z, r, "waxed_weathered_copper")
    for z in (-2, 2):
        b.fill(round(w * .55), 1, z, round(w * .55), cy, z, "polished_deepslate")
    line(b, (round(w * .55), cy, -2), (round(w * .55), cy, 2), "gold_block")
    x0, q = -round(w * .62), 2.2 * k       # the boiler lies on its side
    for x in range(x0 - round(2.5 * k), x0 + round(2.5 * k) + 1):
        for y in range(1, round(q * 2) + 2):
            for z in range(-math.ceil(q), math.ceil(q) + 1):
                if math.hypot(y - q - 1, z) <= q + .2:
                    b.set(x, y, z, "polished_deepslate" if (x - x0) % 3 == 0 else "waxed_copper_block")
    b.set(x0, 1, round(q) + 1, "blast_furnace[facing=south,lit=true]"), b.set(x0 + 1, 1, round(q) + 1, "coal_block"), b.fill(x0, 2, round(q) + 1, x0, 2, round(q), "waxed_copper_block")
    high = round(9 * k)
    stack(b, x0 - round(1.5 * k), 0, round(q * 2) + 1, high + round(3 * k), .5 if k < 1.8 else 1)
    b.fill(0, 1, -1, 0, high - 1, 1, st.stone), b.set(0, high, 0, "gold_block")                    # the pillar and the beam
    p, e = (x0 + round(2 * k), high - 1, 0), (round(w * .55), high + 1, 0)
    line(b, p, e, B.full(st.floor)), line(b, (p[0], p[1] + 1, 0), (e[0], e[1] + 1, 0), "waxed_copper_block")
    for y in range(round(q * 2) + 1, p[1]):
        b.set(p[0], y, 0, "iron_block")
    for y in range(cy + r, e[1]):
        b.set(e[0], y, 0, "iron_block", keep=True)
    b.chest(1, 1, 2, "south", SMITH), b.set(2, 1, 2, "smithing_table"), b.set(-1, 1, 2, "waxed_copper_bulb[lit=true]")
    b.set(0, 1, 2, "polished_deepslate"), b.set(0, 2, 2, sign("lever", face="floor", facing="north"))
    b.entry = None
    surroundings(b, 2)


@kind("brass_telescope", ("mountains", "plains", "snowy", "desert", "savanna", "taiga", "badlands", "end"))
def brass_telescope(b: Build) -> None:
    brass(b)
    if b.style.key == "end":
        dress(b, stone="end_stone_bricks", wall="end_stone_bricks", base="purpur_block")
    st = b.style
    r, h = b.pick(4, 5, 6), b.pick(6, 10, 11)
    rooms = turret(b, 0, 0, r, 0, h, st.wall, B.full(st.floor), 5)
    b.disc(0, 0, r + 1, h, h, "waxed_copper_block"), b.disc(0, 0, r + 1, h + 1, h + 1, b.fence(), inner=r + .1)
    for y in range(1, h + 1):
        b.set(0, y, -r + 1, "ladder[facing=south]")
    b.set(0, h + 1, -r - 1, b.fence())
    gear(b, -2, h + 3, 0, 2.2, "gold_block", "z"), b.fill(0, h + 1, -1, 0, h + 3, 0, "polished_deepslate")
    k = b.pick(6, 8, 11)                   # the tube
    p, q = (0, h + 2, -2), (0, h + 2 + round(k * .8), k + 1)
    line(b, p, (0, (p[1] + q[1]) // 2, (p[2] + q[2]) // 2), "waxed_copper_block", r=1), line(b, (0, (p[1] + q[1]) // 2, (p[2] + q[2]) // 2), q, BRASS, r=1.4)
    blob(b, q[0], q[1], q[2], 1.9, 1.9, .9, "gold_block"), blob(b, q[0], q[1], q[2] + 1, 1.2, 1.2, .5, "light_blue_stained_glass")
    b.set(0, h + 1, -3 if r > 4 else -2, b.stair(st.floor, "south")) if b.empty(0, h + 1, -3 if r > 4 else -2) and r > 4 else None
    b.fill(-1, 1, r, 1, 3, r, BRASS), b.door(0, 1, r)
    furnish(rooms[0], ["chest:" + SMITH, "cartography_table", "bookshelf", "lectern", "crafting_table"])
    for room in rooms[1:]:
        furnish(room, ["bed", "chest:stronghold_library", "bookshelf", "enchanting_table"])
    b.entry = (0, r + 1)
    surroundings(b, 3)


@kind("clockwork_spider")
def clockwork_spider(b: Build) -> None:
    """A walking machine on eight legs."""
    brass(b)
    k = b.pick(1, 1.5, 2)
    cy = round(6 * k)
    blob(b, 0, cy, -2.2 * k, 2.6 * k, 2 * k, 3 * k, "waxed_copper_block"), blob(b, 0, cy - .3, 2 * k, 1.9 * k, 1.5 * k, 1.8 * k, OLD)
    for z in (-round(3.6 * k), -round(1.4 * k)):                              # hoops
        for x, y, zz in [p for p, s in b.cells.items() if p[2] == z and s != B.AIR]:
            b.set(x, y, z, "polished_deepslate")
    for i in range(4):                     # legs: up to the knee, down to the ground
        for s in (-1, 1):
            z = (-1.5 + i) * 1.1 * k
            knee, foot = (s * 4.4 * k, cy + 2 * k, z * 1.7), (s * 6.8 * k, 0, z * 2.5)
            line(b, (s * 1.2 * k, cy, z), knee, "polished_deepslate"), line(b, knee, foot, "waxed_weathered_copper")
            x, y, z = (round(v) for v in knee)
            b.set(x, y, z, "gold_block"), b.set(round(foot[0]), 0, round(foot[2]), "polished_deepslate")
    front = max(z for (x, y, z), s in b.cells.items() if abs(x) <= 1 and y == cy and s != B.AIR)
    for s in (-1, 1):                      # eyes and jaws
        b.set(s, cy, front, "ochre_froglight[axis=y]"), b.set(s, cy + 1, front - 1, "ochre_froglight[axis=y]")
        b.set(s, cy - 1, front, "iron_block"), b.set(s, cy - 2, front, "pointed_dripstone[thickness=tip,vertical_direction=down]")
    if b.size != "small":                  # a cabin inside, with a hatch below
        z = -round(2.2 * k)
        b.fill(-1, cy - 1, z - 1, 1, cy + 1, z + 1, "air"), b.fill(-1, cy - 2, z - 1, 1, cy - 2, z + 1, "polished_deepslate")
        b.chest(1, cy - 1, z - 1, "south", SMITH), b.set(0, cy - 1, z - 1, "blast_furnace[facing=south,lit=true]"), b.set(-1, cy - 1, z - 1, "waxed_copper_bulb[lit=true]")
        b.set(0, cy - 1, z + 1, b.stair(b.style.floor, "north"))
        for y in range(1, cy - 1):
            b.set(-1, y, z, "ladder[facing=south]"), b.set(-1, y, z - 1, "polished_deepslate")
        b.set(-1, cy - 2, z, "ladder[facing=south]"), b.set(-1, 0, z - 1, "polished_deepslate")
    y = max(y for (x, y, z), s in b.cells.items() if x == 0 and z == -round(3 * k) and s != B.AIR)
    b.set(0, y + 1, -round(3 * k), "campfire[lit=true]")
    b.entry = None
    surroundings(b, 1, lamps=0)


# ---------------------------------------------------------------------------
# oil and steel
# ---------------------------------------------------------------------------
STEEL, DARKSTEEL = "polished_deepslate", "gray_concrete"
DIESEL_LOOT = "village/village_armorer"


def oily(b: Build) -> None:
    dress(b, base="polished_deepslate", wall="light_gray_concrete", roof="deepslate_tiles", trim="polished_blackstone", stone="polished_deepslate", accent="polished_blackstone",
          light="lantern", dye="red", dye2="black", flat=True, glass="light_gray_stained_glass_pane", path="gravel")


def barrel(b: Build, p, way: str, n: int, what: str = "polished_basalt") -> None:
    """The barrel of a gun."""
    dx, dy, dz = B.FACES[way]
    axis = "x" if dx else "z" if dz else "y"
    for i in range(n):
        b.set(p[0] + dx * i, p[1] + dy * i, p[2] + dz * i, f"{what}[axis={axis}]")


@kind("deco_tower")
def deco_tower(b: Build) -> None:
    """Steps, ribs and gold, as on the towers of the twenties."""
    oily(b)
    r, tall = b.pick((4, 19), (6, 24), (8, 27))
    pane = "black_stained_glass"
    steps_, y, q = [(r, .5), (r - 1, .72), (r - 2, .88), (max(1, r - 3), 1)], 0, r
    for q, share in steps_:
        end = round(tall * share)
        b.fill(-q, y, -q, q, end, q, "air"), b.ring(-q, -q, q, q, y, end, "light_gray_concrete")
        for s in range(-q + 1, q):         # ribs run all the way up
            for x, z in ((s, -q), (s, q), (-q, s), (q, s)):
                if s % 2 != q % 2:
                    b.fill(x, y + 2, z, x, end - 1, z, pane)
                else:
                    b.set(x, end, z, "gold_block"), b.set(x, end + 1, z, "gold_block")
        b.fill(-q, end, -q, q, end, q, "smooth_stone", keep=True)
        for f in range(y - y % 5 + (5 if y else 0), end - 2, 5):
            b.fill(-q + 1, f, -q + 1, q - 1, f, q - 1, "smooth_stone")
            room = Room(b, -q + 1, -q + 1, q - 1, q - 1, f + 1, 4)
            for z in range(-1, q):
                room.keep(0, z)
            furnish(room, b.rng.sample(["table", "chest:" + DIESEL_LOOT, "bookshelf", "plant", "lectern", "jukebox", "seat", "cartography_table"], 4 if q > 3 else 2))
        y = end
    b.fill(0, 0, 0, 0, tall, 0, "polished_deepslate")
    for yy in range(1, tall + 1):
        b.set(0, yy, 1, "ladder[facing=south]")
    b.fill(0, tall + 1, 0, 0, tall + 2, 0, "gold_block"), b.set(0, tall + 3, 0, "lightning_rod[facing=up]")
    b.fill(-2, 1, r, 2, 4, r, "polished_blackstone"), b.fill(-1, 5, r, 1, 5, r, "gold_block"), entrance(b, 0, 1, r)
    for s in (-2, 2):
        b.fill(s, 1, r, s, 6, r, "gold_block")
    b.entry = (0, r + 1)
    surroundings(b, 3, trees=1)


@kind("foundry")
def foundry(b: Build) -> None:
    """A pot of molten iron under a crane."""
    oily(b)
    w, d, h = b.pick((11, 9, 8), (16, 12, 10), (21, 15, 12))
    b.fill(0, 0, 0, w, 0, d, [("polished_deepslate", 3), ("gray_concrete", 2)])
    b.fill(0, 1, 0, w, h, d, "air")
    for x in range(0, w + 1):
        for y in range(1, h + 1):
            b.set(x, y, 0, "iron_bars" if y in (4, 5) and x % 4 else "bricks" if x % 4 else "polished_deepslate")
    for z in range(0, d + 1):
        for x in (0, w):
            for y in range(1, h + 1):
                b.set(x, y, z, "polished_deepslate" if z % 4 == 0 else "bricks" if y < 4 else "gray_stained_glass_pane" if y < h - 1 else "gray_concrete")
    b.fill(0, h + 1, 0, w, h + 1, d, "gray_concrete")
    for x in range(0, w + 1, 5):           # beams
        b.fill(x, h, 0, x, h, d, "polished_deepslate"), b.fill(x, 1, d, x, h, d, "polished_deepslate")
    b.fill(0, h, d, w, h, d, "polished_deepslate")
    cx, cz, r = w // 2, d // 2 - 1, b.pick(2, 2, 3)
    y0 = b.pick(1, 3, 3)
    b.disc(cx, cz, r, y0, y0, "blackstone"), b.disc(cx, cz, r, y0 + 1, y0 + 3, "polished_blackstone", inner=r - .9), b.disc(cx, cz, r - 1, y0 + 1, y0 + 2, "lava"), b.disc(cx, cz, r - 1, y0 + 3, y0 + 3, "air")
    if y0 > 1:
        for x, z in ((cx - r, cz), (cx + r, cz), (cx, cz - r)):
            b.fill(x, 1, z, x, y0, z, "polished_deepslate")
    for s in (-1, 1):                      # chains up to the crane
        for y in range(y0 + 4, h):
            b.set(cx + s * r, y, cz, "chain[axis=y]")
    b.fill(cx - r - 1, h, cz, cx + r + 1, h, cz, "yellow_concrete")
    for i, x in enumerate(range(2, w - 1, 3)):                              # moulds and ingots
        if abs(x - cx) > r:
            b.set(x, 1, d - 2, "iron_block" if i % 2 else "raw_iron_block"), b.set(x, 1, d - 3, "magma_block")
    room = Room(b, 1, 1, w - 1, d - 1, 1, 6)
    room.keep(cx, cz, r + 1)
    furnish(room, ["blast_furnace", "blast_furnace", "chest:" + DIESEL_LOOT, "anvil", "smithing_table", "chest:" + SMITH, "coal_block", "blast_furnace", "barrel:" + SMITH, "grindstone"])
    for x in (2, w - 2)[:b.pick(1, 2, 2)]:
        b.disc(x, -2, 1, 0, h + b.pick(5, 6, 8), "bricks"), b.disc(x, -2, 1, h + 4, h + 5, "white_concrete"), b.set(x, h + b.pick(5, 6, 8) + 1, -2, "campfire[lit=true]")
    b.entry = (cx, d + 1)
    surroundings(b, 2)


@kind("bunker")
def bunker(b: Build) -> None:
    oily(b)
    st = b.style
    r = b.pick(5, 7, 9)
    wall = [("gray_concrete", 4), ("light_gray_concrete", 1), ("stone", 1)]
    deep = -7
    b.disc(0, 0, r, deep, 0, wall)
    for y, w in ((1, r), (2, r), (3, r), (4, r - .6), (5, r - 2)):
        b.disc(0, 0, w, y, y, wall)
    b.disc(0, 0, r - 2, 1, 3, "air"), b.disc(0, 0, r - 2, deep + 1, -3, "air"), b.disc(0, 0, r - 2, deep, deep, "smooth_stone")
    for a in range(-150, 31, 30):          # slits all around but by the door
        for q in range(r - 2, r + 2):
            x, z = round(math.cos(math.radians(a)) * q), round(math.sin(math.radians(a)) * q)
            if (x, 2, z) in b.cells and b.get(x, 2, z) != B.AIR:
                b.set(x, 2, z, "air")
        x, z = round(math.cos(math.radians(a)) * (r - 1)), round(math.sin(math.radians(a)) * (r - 1))
    b.fill(-1, 1, r - 2, 1, 3, r + 1, wall), b.fill(0, 1, r - 3, 0, 2, r + 1, "air"), b.fill(-1, 0, r, 1, 0, r + 1, "gray_concrete")
    entrance(b, 0, 1, r + 1)
    b.disc(0, 0, 1.4, 6, 6, STEEL), b.set(0, 7, 0, STEEL), barrel(b, (0, 7, 1), "south", b.pick(3, 4, 6)), b.set(0, 6, 0, STEEL)    # a gun on the roof
    for y in range(deep + 1, 1):
        b.set(0, y, -r + 3, "ladder[facing=south]"), b.set(0, y, -r + 2, "gray_concrete")
    k = int((r - 2) * .7)
    up, low = Room(b, -k, -k, k, k, 1, 3), Room(b, -k, -k, k, k, deep + 1, 4)
    for z in range(-r, r):
        up.keep(0, z), low.keep(0, z)
    furnish(up, ["chest:" + ENGINE, "barrel:" + ENGINE, "tnt", "table"])
    furnish(low, ["bed:green", "bed:green", "chest:" + DIESEL_LOOT, "stack:" + ENGINE, "lectern", "smoker", "bed:green", "cartography_table", "chest:" + ENGINE, "tnt", "crafting_table"])
    b.set(0, 3, 0, "lantern[hanging=true]"), b.set(0, -3, 0, "lantern[hanging=true]")
    for a in range(20, 170, 9):            # sandbags in front
        x, z = round(math.cos(math.radians(a)) * (r + 3)), round(math.sin(math.radians(a)) * (r + 3))
        if abs(x) > 1:
            b.set(x, 0, z, st.ground), b.set(x, 1, z, "brown_wool" if a % 2 else "light_gray_wool"), b.set(x, 2, z, "brown_carpet")
    b.entry = (0, r + 2)
    surroundings(b, 2, lamps=0)


@kind("oil_derrick", ("desert", "badlands", "savanna", "plains", "snowy", "swamp"))
def oil_derrick(b: Build) -> None:
    oily(b)
    tall, r = b.pick((14, 3), (20, 4), (27, 5))
    wood = b.style.post
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, B.full(b.style.floor))
    for y in range(1, tall + 1):           # a lattice that narrows
        q = max(1, round(r * (1 - y / (tall + 3))))
        ring_ = y % 4 == 0
        for x in range(-q, q + 1):
            for z in range(-q, q + 1):
                if abs(x) == q and abs(z) == q:
                    b.set(x, y, z, b.post("y", wood))
                elif ring_ and (abs(x) == q or abs(z) == q):
                    b.set(x, y, z, b.post("x" if abs(z) == q else "z", wood))
                elif (abs(x) == q or abs(z) == q) and (x + z + y) % 4 == 0 and q > 1:
                    b.set(x, y, z, b.fence())
    b.fill(-1, tall + 1, -1, 1, tall + 1, 1, B.full(b.style.floor)), b.set(0, tall + 2, 0, "lantern[hanging=false]")
    b.fill(0, 1, 0, 0, tall, 0, "polished_basalt[axis=y]"), b.fill(0, -2, 0, 0, 0, 0, "polished_basalt[axis=y]")
    if b.size != "small":                  # a nodding pump beside it
        x, h = r + 5, b.pick(5, 5, 7)
        b.fill(x - 1, 0, -4, x + 1, 0, 5, "gray_concrete"), b.fill(x, 1, 0, x, h, 0, STEEL)
        line(b, (x, h + 1, 5), (x, h - 1, -4), "red_concrete"), b.fill(x, h - 1, 5, x, h + 1, 5, "black_concrete")
        b.fill(x, 1, 5, x, h - 2, 5, "chain[axis=y]"), b.fill(x, 1, -4, x, 2, -4, "black_concrete"), b.fill(x, 3, -4, x, h - 2, -4, "iron_bars")
    n = b.pick(1, 2, 3)                    # tanks of oil
    for i in range(n):
        x, z = -r - 4, -r + 1 + i * 5
        b.disc(x, z, 2, 0, 0, "gray_concrete"), b.disc(x, z, 1.6, 1, 4, "red_concrete" if i % 2 else "light_gray_concrete"), b.disc(x, z, 1.6, 2, 2, "black_concrete"), b.disc(x, z, 1.6, 5, 5, "smooth_stone_slab[type=bottom]")
        b.fill(x + 2, 1, z, -r - 1, 1, z, "waxed_oxidized_copper", keep=True)
    b.disc(0, r + 4, 1.6, 0, 0, "black_concrete"), b.chest(2, 1, r, "south", SMITH), b.barrel(-2, 1, r, "up", ENGINE), b.set(2, 1, -2, "crafting_table")
    b.entry = None
    surroundings(b, 2)


@kind("tank")
def tank(b: Build) -> None:
    oily(b)
    paint = {"desert": "yellow", "badlands": "orange", "snowy": "white", "savanna": "brown"}.get(b.style.family, "green") + "_terracotta"
    k = b.pick(1, 1, 2)
    big = b.size != "small"

    def box(x0, y0, z0, x1, y1, z1, what):
        b.fill(x0 * k, 1 + y0 * k, z0 * k, x1 * k + k - 1, y1 * k + k, z1 * k + k - 1, what)
    w, long = (3, 5) if big else (2, 4)
    for s in (-1, 1):                      # tracks with wheels in them
        x = s * w
        box(x - (s < 0), 0, -long, x + (s > 0), 1, long, "black_concrete"), box(x - (s < 0), 1, -long, x + (s > 0), 1, long, STEEL)
        for z in range(-long + 1, long, 2):
            box(x + s, 0, z, x + s, 0, z, "light_gray_concrete")
        box(x - (s < 0), 2, -long, x + (s > 0), 2, long - 1, paint)
        b.fill(min((x - (s < 0)) * k, (x + (s > 0)) * k + k - 1), 1, -long * k, max((x - (s < 0)) * k, (x + (s > 0)) * k + k - 1), 1, -long * k, "air")
    box(-w + 1, 0, -long + 1, w - 1, 0, long - 1, STEEL), box(-w + 1, 1, -long, w - 1, 2, long - 1, paint), box(-w + 1, 1, long, w - 1, 1, long, paint)
    box(-1, 1, -1, 1, 1, 1, "air")
    t = 2 if big else 1                    # the turret and its gun
    box(-t, 3, -t, t, 4, t - (1 if big else 0), paint), box(-t + 1, 3, -t + 1, t - 1, 3, t - 1, "air") if big else None
    box(-t + 1 if big else 0, 5, -1, 0, 5, 0, STEEL)
    n = (b.pick(5, 7, 5)) * k
    for dx in range(k):
        for dy in range(k):
            barrel(b, (dx, 4 + 3 * k - k + 1 + dy - (1 if k == 1 else 2), t * k + k - (k if big else 0)), "south", n)
    z = t * k + k - (k if big else 0) + n
    box(-1, 2, -long, 1, 2, -long, "iron_block"), b.set(0, 1 + 2 * k + k, -long * k, "campfire[lit=true]") if B.is_full(b.get(0, 2 * k + k, -long * k).name) else None
    b.set(t * k + k - 1, 5 * k + 1, -t * k, "lightning_rod[facing=up]")
    if big:
        y = 1 + 3 * k
        b.fill(0, 2 * k + 1 if k > 1 else 3, 0, 0, y - 1, 0, STEEL)
    x = (w + 3) * k                        # shells beside it
    b.set(x, 0, 0, "gravel"), b.chest(x, 1, 0, "east", ENGINE), b.set(x, 0, 1, "gravel"), b.set(x, 1, 1, "barrel[facing=up]"), b.set(x, 0, -1, "gravel"), b.set(x, 1, -1, "tnt")
    b.disc(0, 0, long * k + 1, 0, 0, [(b.style.ground, 3), ("gravel", 1)], keep=True)
    b.entry = None
    surroundings(b, 2, lamps=0)


@kind("biplane")
def biplane(b: Build) -> None:
    """Two wings, one seat and a red coat."""
    oily(b)
    paint = b.rng.choice(("red", "yellow", "blue", "green", "white"))
    skin, other = paint + "_concrete", "white_concrete" if paint != "white" else "red_concrete"
    half, long = b.pick((7, 11), (10, 15), (14, 20))
    y = b.pick(3, 3, 4)
    thick = b.pick(1, 1, 2)
    b.fill(-3, 0, -long, 3, 0, 8, [("gray_concrete", 5), ("light_gray_concrete", 1)])
    for z in range(-long + 4, 5):          # the body tapers to the tail
        t = max(0, -z) / long
        w = thick if t < .45 else (thick - 1 if t < .8 else 0)
        b.fill(-w, y, z, w, y + max(0, round(thick * (1 - t))) + (t < .5), z, skin)
        b.set(0, y + 1, z, skin)
    b.fill(-thick, y, 5, thick, y + thick + (thick == 1), 5, "iron_block"), b.set(0, y + 1, 6, "polished_deepslate")
    for i in range(-3, 4):                 # the propeller
        b.set(i, y + 1, 7, B.full(b.style.floor))
    b.set(0, y + 1, 7, "gold_block")
    chord = b.pick(2, 3, 4)
    up = y + b.pick(4, 5, 6)
    for x in range(-half, half + 1):       # wings with struts between them
        for z in range(3 - chord, 4):
            mark = abs(abs(x) - half + 3) <= 1 and z in (2, 1)
            b.set(x, y, z, skin, keep=True), b.set(x, up, z, other if mark else skin)
    for x in (-half + 2, -half // 2, half // 2, half - 2, -1, 1):
        for z in (3, 4 - chord):
            for yy in range(y + 1, up):
                b.set(x, yy, z, b.fence(), keep=True)
    b.fill(0, y + 1 + (thick > 1), 0 - chord + 1, 0, y + 3, 0 - chord + 1, "air"), b.set(0, y + 1, 1 - chord, b.stair("spruce" if not b.style.hot else "crimson", "south")), b.set(0, y + 2 + (thick > 1), 2 - chord, "glass_pane")
    e = -long + 4
    b.fill(-3, y + 1, e, 3, y + 1, e + 1, skin), b.fill(0, y + 2, e, 0, y + 4, e, other), b.fill(0, y + 2, e + 1, 0, y + 3, e + 1, skin)
    for s in (-1, 1):                      # the landing gear
        b.fill(2 * s, 1, 2, 2 * s, y - 1, 2, "polished_deepslate"), b.set(2 * s, 1, 3, "black_concrete"), b.set(2 * s, 1, 1, "black_concrete"), b.set(2 * s, 1, 2, "iron_block")
    b.fill(0, 1, e, 0, y, e, "polished_deepslate")
    b.chest(4, 1, 6, "south", SMITH), b.set(5, 1, 6, "barrel[facing=up]"), b.barrel(-4, 1, 6, "up", SMITH)
    for x in (4, 5, -4):
        b.set(x, 0, 6, "gray_concrete")
    b.entry = None
    surroundings(b, 1)


@kind("armoured_train")
def armoured_train(b: Build) -> None:
    oily(b)
    n = b.pick(2, 3, 3)
    long = 8
    total = n * (long + 1)
    paint = [("gray_concrete", 6), ("light_gray_terracotta", 1), ("polished_deepslate", 1)]
    for x in range(-1, total + 2):
        b.fill(x, 0, -2, x, 0, 2, "gravel" if x % 2 else "spruce_planks")
        for z in (-1, 1):
            b.set(x, 0, z, "polished_deepslate"), b.set(x, 1, z, sign("rail", shape="east_west"))
    for i in range(n):
        x0 = i * (long + 1)
        x1 = x0 + long - 1
        b.fill(x0, 2, -2, x1, 2, 2, STEEL), b.set(x1 + 1, 2, 0, "iron_block") if i < n - 1 else None
        for x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
            for z in (-1, 1):
                b.set(x, 1, z, "light_gray_concrete")
        b.fill(x0, 3, -2, x1, 5, 2, paint), b.fill(x0 + 1, 3, -1, x1 - 1, 5, 1, "air"), b.fill(x0, 6, -1, x1, 6, 1, "gray_concrete")
        for z, way in ((-2, "south"), (2, "north")):
            b.fill(x0, 6, z, x1, 6, z, b.stair("polished_deepslate", way))
        for x in range(x0 + 2, x1 - 1, 2):
            for z in (-2, 2):
                b.set(x, 4, z, "iron_bars")
        if i == n - 1:                     # the engine, with a ram
            for q in range(0, 3):
                b.fill(x1 + 1, 1 + q, -2 + q, x1 + 1, 1 + q, 2 - q, "polished_deepslate")
            b.fill(x1 - 2, 7, 0, x1 - 2, 8, 0, "polished_blackstone"), b.set(x1 - 2, 9, 0, "campfire[lit=true]"), b.set(x1, 4, 0, "ochre_froglight[axis=x]")
            b.fill(x0, 3, 0, x0, 4, 0, "air"), b.set(x1 - 1, 3, 0, "blast_furnace[facing=west,lit=true]"), b.set(x1 - 1, 3, 1, "coal_block"), b.chest(x1 - 1, 3, -1, "west", SMITH)
        else:                              # a turret on top, a crew inside
            m = (x0 + x1) // 2
            b.fill(m - 1, 7, -1, m + 1, 8, 1, STEEL), b.set(m, 9, 0, "polished_blackstone_slab[type=bottom]")
            barrel(b, (m + 2 if i else m - 2, 8, 0), "east" if i else "west", 4)
            b.door(m, 3, 2, wood="iron"), b.set(m + 1, 4, 3, "stone_button[face=wall,facing=south]"), b.set(m + 1, 4, 2, "gray_concrete"), b.set(m + 1, 4, 1, "stone_button[face=wall,facing=north]")
            b.fill(m - 1, 0, 3, m + 1, 0, 4, "gray_concrete"), b.fill(m, 1, 3, m, 1, 4, "smooth_stone"), b.set(m, 2, 3, "smooth_stone_slab[type=bottom]")
            b.chest(x0 + 1, 3, 0, "east", ENGINE), b.bed(x1 - 1, 3, -1, "west", "green"), b.set(x0 + 1, 3, -1, "tnt"), b.set(x1 - 1, 3, 0, "barrel[facing=up]")
            b.fill(x1, 3, 0, x1, 4, 0, "air") if i else None
            b.set(m, 5, 0, "lantern[hanging=true]")
    b.entry = None
    surroundings(b, 1)
