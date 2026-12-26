"""More of the village: barns, breweries, guilds and those who live off the woods."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .houses import HOME, _size, _smoke, lean_to
from .kinds import kind
from .kit import arch, climb, hall, keep_, slits, tower
from .parts import Room, chimney, cone, furnish, gable, hip, house, surroundings
from .places import GREEN
from .shapes import pool, round_cells

SMITH = "village/village_toolsmith"


@kind("barn")
def barn(b: Build) -> None:
    """High, red and full of hay."""
    st = b.style
    w, d, h = b.pick((8, 9, 5), (10, 13, 6), (14, 17, 7))
    red = "red_terracotta" if not st.flat else st.wall
    b.fill(0, 0, 0, w, 0, d, B.full(st.floor)), b.fill(0, 1, 0, w, h, d, "air"), b.ring(0, 0, w, d, 1, h, red), b.ring(0, 0, w, d, 1, 1, b.aged(st.base))
    for x in (0, w):
        for z in range(0, d + 1, 4):
            b.fill(x, 1, z, x, h, z, b.post())
    gable(b, 0, 0, w, d, h + 1, st.roof, st.trim, red, along="z")
    m = w // 2
    b.fill(m - 1, 1, d, m + 1, 4, d, "air"), b.fill(m - 2, 1, d, m - 2, 5, d, "smooth_quartz"), b.fill(m + 2, 1, d, m + 2, 5, d, "smooth_quartz"), b.fill(m - 2, 5, d, m + 2, 5, d, "smooth_quartz")
    b.fill(m - 1, h + 1, d, m + 1, h + 2, d, "smooth_quartz"), b.set(m, h + 1, d, "hay_block[axis=z]"), b.set(m, h + 2, d, "hay_block[axis=z]")
    loft = h - 1
    b.fill(1, loft, 1, w - 1, loft, d // 2, B.full(st.floor))
    climb(b, 1, d // 2 + 1, 1, loft)
    for x in range(1, w):
        for z in range(1, d // 2):
            if b.chance(.6):
                b.set(x, loft + 1, z, "hay_block[axis=y]")
    for z in range(2, d - 2, 3):           # stalls
        for x in (1, w - 1):
            b.set(x, 1, z, b.fence()), b.set(x + (1 if x == 1 else -1), 1, z, b.fence())
            b.set(x, 1, z + 1, "hay_block[axis=y]" if b.chance(.5) else "water_cauldron[level=3]" if not st.hot else "cauldron")
    b.set(1, 1, d // 2 + 1, "ladder[facing=south]"), b.chest(w - 1, 1, 1, "west", HOME), b.barrel(w - 2, 1, 1, "up", HOME)
    b.lamp(m, loft - 1, d // 4 + 1, hanging=True)
    b.entry = (m, d + 1)
    surroundings(b, 3, trees=1)


@kind("granary")
def granary(b: Build) -> None:
    """A store on legs, out of the reach of mice."""
    st = b.style
    r, h, n = b.pick((2, 7, 1), (3, 9, 2), (3, 12, 3))
    for i in range(n):
        cx, cz = ((0, 0), (2 * r + 3, 1), (r + 1, -2 * r - 2))[i]
        for x in (-r + 1, r - 1):
            for z in (-r + 1, r - 1):
                b.fill(cx + x, 0, cz + z, cx + x, 2, cz + z, b.mix(b.aged(st.base)))
        b.disc(cx, cz, r, 3, 3, B.full(st.floor)), b.disc(cx, cz, r, 4, h, "air"), b.disc(cx, cz, r, 4, h, st.wall if not st.flat else "terracotta", inner=r - .9)
        for y in (5, h - 1):
            b.disc(cx, cz, r, y, y, b.beam(), inner=r - .9)
        b.disc(cx, cz, r - 1, 4, 3 + h // 4, "hay_block[axis=y]")
        cone(b, cx, cz, r, h + 1, st.roof, st.trim, 1.3)
        top = 4 + h // 4
        climb(b, cx, cz + r + 1, 1, top), b.fill(cx, top, cz + r, cx, top + 1, cz + r, "air")
        b.barrel(cx, 4 + h // 4, cz - r + 1, "up", "village/village_plains_house")
    for i in range(3):
        b.set(-r - 2, 0, i, B.full(st.base)), b.set(-r - 2, 1, i, "hay_block[axis=x]" if i != 1 else "composter[level=5]")
    b.entry = (0, r + 3)
    surroundings(b, 3, trees=1)


@kind("sawmill", GREEN)
def sawmill(b: Build) -> None:
    """Trunks go in on one side and boards come out on the other."""
    st = b.style
    w, d = b.pick((10, 6), (14, 7), (18, 9))
    lean_to(b, 0, 0, w, d, 4, B.full(st.floor))
    b.fill(0, 1, 0, w, 3, 0, B.full(st.floor))
    m, z = w // 2, d // 2
    b.fill(1, 1, z, w - 1, 1, z, b.beam("x")), b.fill(m, 1, z - 1, m, 1, z + 1, "smooth_stone")
    b.fill(1, 2, z, m - 1, 2, z, b.post("x")), b.set(m, 2, z, "stonecutter[facing=east]"), b.set(m, 3, z, "iron_block"), b.fill(m + 1, 2, z, w - 2, 2, z, b.slab(st.floor))
    r = b.pick(3, 4, 5)                    # the wheel that drives it
    for x in range(-r - 1, r + 2):
        for y in range(-r - 1, r + 2):
            far = math.hypot(x, y)
            if r - .7 < far <= r + .4 or far <= r and (x == 0 or y == 0 or abs(x) == abs(y)):
                if y + r > 0:
                    b.set(m + x, y + r, -2, b.post("z") if far < .5 else B.full(st.floor))
    b.fill(m, r, -2, m, r, -1, b.post("z")), b.fill(m, r, 0, m, r, 0, b.post("z"))
    for i in range(b.pick(2, 3, 4)):       # piles
        for k in range(3 - i % 2):
            b.fill(w + 3, 0, 1 + k, w + 5, 0, 1 + k, b.style.ground), b.set(w + 4, 1, 1 + k, b.post("x")), b.set(w + 3, 1, 1 + k, b.post("x")), b.set(w + 5, 1, 1 + k, b.post("x"))
        x = 1 + i * 3
        b.fill(x, 0, d + 3, x + 1, 0, d + 4, b.style.path), b.fill(x, 1, d + 3, x + 1, 1 + i % 2, d + 4, B.full(st.floor))
    b.fill(w + 3, 2, 1, w + 5, 2, 2, b.post("x"))
    b.chest(1, 1, 1, "south", SMITH), b.set(2, 1, 1, "crafting_table"), b.barrel(w - 1, 1, 1, "up", HOME), b.lamp(m, 4, d - 1, hanging=True)
    b.entry = (m, d + 5)
    surroundings(b, 2, trees=1)


@kind("brewery")
def brewery(b: Build) -> None:
    """Copper kettles in the hall and casks as big as a man."""
    st = b.style
    w, d = b.pick((9, 8), (13, 10), (17, 12))
    rooms = house(b, 0, 0, w, d, 1, 5, stone_first=True)
    room = rooms[0]
    for i in range(b.pick(1, 2, 3)):       # kettles
        x = 3 + i * 5
        b.disc(x, 3, 1.2, 2, 3, "waxed_copper_block"), b.set(x, 4, 3, "waxed_cut_copper_slab[type=bottom]"), b.fill(x, 4, 3, x, 5, 3, "waxed_copper_block")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1, 2):
                room.keep(x + dx, 3 + dz)
    furnish(room, ["stack:" + HOME, "stack", "stack", "barrel:" + HOME, "chest:" + HOME, "tank", "brewing_stand", "table", "counter", "stack", "smoker"][:b.pick(6, 9, 11)])
    b.lamp(w // 2, 6, d - 2, hanging=True) if B.is_full(b.get(w // 2, 7, d - 2).name) else None
    x = w + 3                              # casks on their sides
    for i in range(b.pick(1, 2, 2)):
        z = 1 + i * 5
        for y in range(0, 4):
            for dz in range(0, 4):
                if not (y in (0, 3) and dz in (0, 3)):
                    b.fill(x, y + 1, z + dz, x + 3, y + 1, z + dz, B.full(st.floor)), b.set(x + 1, y + 1, z + dz, "spruce_planks" if st.floor != "spruce" else "dark_oak_planks"), b.set(x + 2, y + 1, z + dz, "spruce_planks" if st.floor != "spruce" else "dark_oak_planks")
        b.fill(x, 0, z, x + 3, 0, z + 3, b.aged(st.base)), b.fill(x, 1, z, x + 3, 1, z, b.slab(st.base)), b.fill(x, 1, z + 3, x + 3, 1, z + 3, b.slab(st.base))
    _smoke(b, w, 0, d)
    surroundings(b, 2, trees=1)


@kind("pottery")
def pottery(b: Build) -> None:
    st = b.style
    w, d = _size(b, (7, 7), (9, 8), (11, 10))
    rooms = house(b, 0, 0, w, d)
    furnish(rooms[0], ["lamp", "pots", "pots", "crafting_table", "bed", "chest:" + HOME, "pots", "table", "shelf", "pots"])
    cx, cz, r = w + b.pick(5, 6, 7), d // 2, b.pick(2, 3, 3)                   # the kiln, a bottle of bricks
    h = b.pick(7, 9, 12)
    for y in range(0, h):
        q = r + .3 if y < h * .4 else max(1, r + .3 - (y - h * .4) * .55)
        b.disc(cx, cz, q, y, y, [("bricks", 5), ("granite", 1)]), b.disc(cx, cz, q - 1, y, y, "air") if 0 < y and q > 1.2 else None
    b.set(cx, 1, cz, "campfire[lit=true]"), b.set(cx, h, cz, "campfire[lit=true]")
    b.fill(cx, 1, cz + r, cx, 2, cz + r, "air"), b.set(cx - 1, 1, cz + r + 1, "decorated_pot[facing=south]"), b.set(cx + 1, 1, cz + r + 1, "decorated_pot[facing=south]")
    b.fill(cx - 1, 0, cz + r + 1, cx + 1, 0, cz + r + 2, B.full(st.base))
    for i, dye in enumerate(b.rng.sample(("orange", "red", "brown", "yellow", "white"), 4)):
        b.set(cx - 2 + i, 0, cz - r - 2, "clay"), b.set(cx - 2 + i, 1, cz - r - 2, dye + "_terracotta" if i % 2 else "clay")
    surroundings(b, 2, trees=1)


@kind("tannery")
def tannery(b: Build) -> None:
    """Hides on frames and vats that smell from afar."""
    st = b.style
    w, d = _size(b, (7, 7), (9, 8), (11, 9))
    rooms = house(b, 0, 0, w, d)
    furnish(rooms[0], ["lamp", "cauldron", "chest:village/village_tannery", "bed", "crafting_table", "table", "loom", "barrel:village/village_tannery"])
    x0, n = w + 3, b.pick(2, 3, 4)
    for i in range(n):                     # frames with hides
        x, z = x0 + (i % 2) * 5, 1 + (i // 2) * 4
        b.fill(x, 0, z, x + 3, 0, z, st.path)
        b.fill(x, 1, z, x, 3, z, b.fence()), b.fill(x + 3, 1, z, x + 3, 3, z, b.fence()), b.fill(x, 4, z, x + 3, 4, z, b.fence())
        b.fill(x + 1, 2, z, x + 2, 3, z, b.rng.choice(("brown", "orange", "white", "gray")) + "_wool")
    for i in range(b.pick(2, 4, 5)):       # vats
        x, z = x0 + i * 2, d
        b.set(x, 0, z, B.full(st.base)), b.set(x, 1, z, "water_cauldron[level=%d]" % (1 + i % 3) if not st.hot else "cauldron")
    _smoke(b, w, 0, d)
    surroundings(b, 2, trees=1)


@kind("bathhouse")
def bathhouse(b: Build) -> None:
    st = b.style
    w, d = b.pick((8, 9), (11, 11), (15, 14))
    room = keep_(b, 0, 0, w, d, 0, 5, b.aged(st.stone), "smooth_stone", False)
    hip(b, 0, 0, w, d, 6, st.roof, st.trim) if not st.flat else None
    slits(b, 0, 0, w, d, 2)
    m = w // 2
    b.fill(2, 0, 2, w - 2, 0, d - 4, "polished_andesite")
    b.fill(3, -1, 3, w - 3, -1, d - 5, "smooth_stone"), b.fill(2, -1, 2, w - 2, -1, d - 4, "smooth_stone", keep=True)
    b.fill(3, 0, 3, w - 3, 0, d - 5, "water" if not st.hot else "lava")
    for x in (2, w - 2):
        for z in (2, d - 4):
            b.fill(x, 1, z, x, 4, z, "quartz_pillar[axis=y]")
    b.fill(m, 1, d, m, 2, d, "air"), b.door(m, 1, d)
    for x in range(1, w):
        for z in range(2, d - 3):
            room.keep(x, z) if 2 <= x <= w - 2 else None
    hall(b, room, m, d - 1)
    furnish(room, ["chest:" + HOME, "plant", "seat", "seat", "bed", "plant", "barrel", "seat"])
    b.lamp(m, 4, d - 2, hanging=True)
    chimney(b, w + 1, 2, 0, 9)
    b.entry = (m, d + 1)
    surroundings(b, 3, trees=1)


@kind("dovecote")
def dovecote(b: Build) -> None:
    """A round tower full of holes for the pigeons."""
    st = b.style
    r, h = b.pick((2, 8), (3, 11), (4, 15))
    wall = "white_terracotta" if not st.flat else b.aged(st.stone)
    tower(b, 0, 0, r, h, wall, B.full(st.floor), st.roof if not st.flat else st.trim, st.trim, 1.3, ["chest:" + HOME, "barrel:" + HOME, "crafting_table", "logs"], step=h)
    b.disc(0, 0, r, 1, 1, b.aged(st.base), inner=r - .9), b.door(0, 1, r)
    for y in range(5, h, 2):               # the holes, each with a perch
        for i in range(8):
            a = i * math.pi / 4 + (y % 4) * .2
            for far in (r, r - 1):
                x, z = round(math.cos(a) * far), round(math.sin(a) * far)
                if B.is_full(b.get(x, y, z).name) and (x, z) != (0, -r):
                    b.set(x, y, z, "black_concrete" if b.chance(.5) else "hay_block[axis=y]")
                    break
    b.disc(0, 0, r + 1, 4, 4, b.slab(st.floor), inner=r + .2)
    b.entry = (0, r + 1)
    surroundings(b, 3, trees=2)


@kind("guildhall")
def guildhall(b: Build) -> None:
    """Three gables in a row and the arms of the crafts."""
    st = b.style
    n, w, d, floors = b.pick((2, 6, 8, 2), (3, 6, 10, 2), (3, 7, 12, 3))
    rooms = house(b, 0, 0, n * w, d, floors, 3, "side" if not st.flat else "flat", stone_first=True)
    base = b.eaves
    for i in range(n) if not st.flat else ():
        x0 = i * w
        for k in range(w // 2 + 1):        # stepped gables to the street
            b.fill(x0 + k, base + k * 1, d, x0 + w - k, base + k + 1, d, b.aged(st.stone), keep=False)
        b.set(x0 + w // 2, base + 2, d, st.glass)
    for i in range(n):
        x = i * w + w // 2
        if B.is_full(b.get(x, 5, d).name) and b.empty(x, 5, d + 1):
            b.set(x, 5, d + 1, b.rng.choice(("red", "blue", "yellow", "green", "white")) + "_wall_banner[facing=south]")
    furnish(rooms[0], ["lamp", "table", "counter", "chest:village/village_cartographer", "lectern", "banner", "crafting_table", "shelf", "seat", "seat", "plant"])
    for i, room in enumerate(rooms[1:]):
        furnish(room, ["lamp", "table", "shelves", "cartography_table" if i else "loom", "chest:" + SMITH, "banner", "bed", "bed", "lectern", "smithing_table"])
    surroundings(b, 3, trees=1)


@kind("inn")
def inn(b: Build) -> None:
    """A long house with rooms upstairs, a stable by its side and a sign with a mug."""
    st = b.style
    w, d, floors = b.pick((9, 7, 2), (12, 9, 2), (16, 10, 3))
    rooms = house(b, 0, 0, w, d, floors, 3, stone_first=True)
    furnish(rooms[0], ["lamp", "oven", "counter:cake", "table", "table", "barrel:" + HOME, "stack", "jukebox", "seat", "chest:village/village_butcher", "seat"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed:red", "chest:" + HOME, "bed:blue", "bed:green", "chest:" + HOME, "bed:yellow", "plant", "rug"])
    k = b.pick(4, 5, 6)
    lean_to(b, w + 2, 1, w + 2 + k, d - 1, 3)
    for x in range(w + 2, w + 3 + k, 2):
        b.set(x, 1, 1, "hay_block[axis=x]" if b.chance(.6) else "water_cauldron[level=3]" if not st.hot else "cauldron")
    b.fill(w + 2, 1, d - 1, w + 2 + k, 1, d - 1, b.fence()), b.set(w + 2 + k // 2, 1, d - 1, B.State(st.floor + "_fence_gate", (("facing", "south"),)) if st.floor in B.WOODS else "air")
    b.fill(-2, 0, d + 1, -2, 0, d + 1, st.path), b.fill(-2, 1, d + 1, -2, 4, d + 1, b.fence()), b.set(-3, 4, d + 1, b.fence()), b.set(-3, 3, d + 1, "barrel[facing=south]")
    _smoke(b, w, 0, d)
    surroundings(b, 2, trees=1)


@kind("monastery")
def monastery(b: Build) -> None:
    """Four wings around a garden with a well, and a bell above."""
    st = b.style
    r, k = b.pick((8, 3), (11, 4), (13, 4))
    wall = b.aged(st.stone)
    b.fill(-r, 0, -r, r, 0, r, B.full(st.base)), b.fill(-r, 1, -r, r, 5, r, "air")
    b.ring(-r, -r, r, r, 1, 4, wall), slits(b, -r, -r, r, r, 2)
    q = r - k
    b.fill(-q, 0, -q, q, 0, q, st.ground)
    for s in range(-q, q + 1):             # the cloister
        for x, z in ((s, -q), (s, q), (-q, s), (q, s)):
            if (s + q) % 3 == 0 or abs(s) == q:
                b.fill(x, 1, z, x, 3, z, "quartz_pillar[axis=y]" if not st.hot else "polished_basalt[axis=y]")
            b.set(x, 4, z, b.mix(wall))
    for i in range(k + 3):                 # roofs down to both sides
        y = 5 + min(i, k + 2 - i)
        o = r + 1 - i
        for s in range(-o, o + 1):
            for x, z, way in ((s, -o, "south"), (s, o, "north"), (-o, s, "east"), (o, s, "west")):
                if o >= q - 1:
                    up = i <= (k + 2) / 2
                    b.set(x, y, z, b.stair(st.roof, way if up else B.OPPOSITE[way]) if st.roof in B.WITH_STAIRS and abs(s) != o and i != (k + 2) / 2 else B.full(st.roof))
                    if y > 5 and o not in (r + 1,):
                        b.set(x, y - 1, z, B.full(st.floor), keep=True)
    for s in range(-r, r + 1):             # a ceiling, so that no light is needed
        for t in range(q, r + 1):
            for x, z in ((s, -t), (s, t), (-t, s), (t, s)):
                b.set(x, 4, z, B.full(st.floor), keep=True)
    b.fill(-1, 1, r, 1, 3, r, "air"), arch(b, -1, 1, 3, r, r)
    b.fill(0, 0, -q + 1, 0, 0, q, st.path)
    if not st.hot:
        pool(b, [(0, 0)], 0, "water", B.full(st.base))
    for x in (-1, 1):
        b.set(x, 1, 0, b.fence()), b.set(x, 2, 0, b.fence()), b.set(x, 3, 0, b.slab(st.floor))
    b.set(0, 3, 0, b.slab(st.floor))
    for x0, x1, z0, z1, things in ((-r + 1, r - 1, -r + 1, -q - 1, ["bed", "bed", "bed", "chest:" + HOME, "bed", "chest:village/village_temple", "crafting_table", "bed"]),
                                   (-r + 1, -q - 1, -q, r - 1, ["shelf", "shelf", "lectern", "shelf", "chest:stronghold_library", "shelf", "enchanting_table"]),
                                   (q + 1, r - 1, -q, r - 1, ["smoker", "barrel:" + HOME, "stack", "crafting_table", "brewing_stand", "barrel"])):
        room = Room(b, x0, z0, x1, z1, 1, 3)
        furnish(room, things), b.lamp((x0 + x1) // 2, 3, (z0 + z1) // 2, hanging=True)
    x, z = -r + k // 2, r - k // 2          # the bell tower on a corner
    top = b.pick(11, 14, 17)
    b.fill(x - 2, 5, z - 2, x + 2, top - 3, z + 2, wall), b.fill(x - 1, 5, z - 1, x + 1, top - 3, z + 1, "air"), b.fill(x - 2, top - 3, z - 2, x + 2, top - 3, z + 2, B.full(st.floor))
    for dx in (-2, 2):
        for dz in (-2, 2):
            b.fill(x + dx, top - 2, z + dz, x + dx, top, z + dz, b.mix(wall))
    b.fill(x - 2, top + 1, z - 2, x + 2, top + 1, z + 2, B.full(st.floor)), b.set(x, top, z, "bell[attachment=ceiling,facing=south]")
    hip(b, x - 2, z - 2, x + 2, z + 2, top + 2, st.roof, st.trim, 0, steep=True)
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1)


@kind("manor")
def manor(b: Build) -> None:
    """The house of the squire, with two towers and a hedge."""
    st = b.style
    w, d, floors = b.pick((10, 7, 2), (14, 9, 2), (18, 10, 3))
    rooms = house(b, 0, 0, w, d, floors, 4 if b.size != "large" else 3, "hip" if not st.flat else "flat", stone_first=True)
    furnish(rooms[0], ["lamp", "table", "oven", "counter", "chest:" + HOME, "banner", "shelf", "seat", "plant", "lectern", "jukebox"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "bed", "shelves", "chest:village/village_temple", "banner", "plant", "rug", "chest:" + HOME])
    wall = b.aged(st.stone)
    r = 2
    for cx in (0, w):                      # towers at the front corners
        top = b.eaves + 2
        b.disc(cx, d, r, 0, top, wall)
        for y in (4, 8, 12):
            b.set(cx, y, d + r, st.glass) if y < top else None
        cone(b, cx, d, r, top + 1, st.roof if not st.flat else st.trim, st.trim, 1.8)
    m = w // 2
    if st.tree[0] in B.WOODS and not st.flat:
        for x in range(-1, w + 2):
            if abs(x - m) > 1:
                b.set(x, 0, d + 5, st.ground), b.set(x, 1, d + 5, B.leaves(st.tree[0]))
    surroundings(b, 2, trees=1)


@kind("toll_house", GREEN + ("mountains", "snowy", "badlands"))
def toll_house(b: Build) -> None:
    """A bridge with a house on it, where every traveller pays."""
    st = b.style
    half, w = b.pick((8, 2), (11, 2), (14, 3))
    wall = b.aged(st.stone)
    b.fill(-half - 1, 0, -w - 4, half + 1, 0, w + 4, st.ground), b.fill(-half - 1, -1, -w - 4, half + 1, -1, w + 4, st.under)
    river = [(x, z) for x in range(-half + 3, half - 2) for z in range(-w - 3, w + 4)]
    pool(b, river, 0, "water", st.under)
    for x in range(-half, half + 1):
        y = 3 if abs(x) < half - 3 else 3 - (abs(x) - half + 4)
        y = max(y, 0)
        b.fill(x, y, -w, x, y, w, wall), b.fill(x, y + 1, -w, x, y + 5, w, "air", keep=False) if y else None
        for z in (-w, w):
            b.fill(x, max(0, y - 1), z, x, y + 1, z, b.mix(wall)) if y else None
        if abs(x) in (0, half // 2) or abs(x) == half - 3:
            b.fill(x, 0, -w, x, y, w, wall)
        if y and abs(x) >= half - 3:
            for z in range(-w + 1, w):
                b.set(x, y, z, b.stair(st.stone if st.stone in B.WITH_STAIRS else "stone_bricks", "west" if x > 0 else "east"))
                b.fill(x, 0, z, x, y - 1, z, wall)
    keep_(b, -3, -w, 3, w, 3, 9, wall, B.full(st.floor), False)
    b.fill(-3, 4, -w + 1, -3, 6, w - 1, "air"), b.fill(3, 4, -w + 1, 3, 6, w - 1, "air")
    b.fill(-2, 7, -w + 1, 2, 7, w - 1, B.full(st.floor)), b.fill(-3, 8, -w, 3, 11, w, "air"), b.ring(-3, -w, 3, w, 8, 11, st.wall)
    up = Room(b, -2, -w + 1, 2, w - 1, 8, 3)
    for y in range(4, 8):
        b.set(-2, y, -w + 1, "ladder[facing=south]")
    up.keep(-2, -w + 1), up.keep(-2, -w + 2)
    b.fill(-3, 12, -w, 3, 12, w, B.full(st.floor)), hip(b, -3, -w, 3, w, 13, st.roof, st.trim)
    b.set(0, 9, w, st.glass), b.set(0, 9, -w, st.glass)
    furnish(up, ["lamp", "bed", "chest:village/village_cartographer", "lectern", "barrel:" + HOME])
    b.lamp(0, 6, 0, hanging=True)
    b.entry = None
    surroundings(b, 0, lamps=0)


@kind("hunter_lodge", GREEN + ("snowy", "mountains"))
def hunter_lodge(b: Build) -> None:
    """Logs, antlers and a smoking rack."""
    st = b.style
    w, d = _size(b, (7, 7), (9, 9), (13, 10))
    log = st.post if st.post in B.WOODS else "spruce"
    rooms = house(b, 0, 0, w, d, 1, 4, wall=b.post("x", log))
    furnish(rooms[0], ["lamp", "oven", "bed:brown", "chest:village/village_fletcher", "fletching_table", "barrel:village/village_butcher", "table", "bed:brown", "logs", "chest:" + HOME])
    m = w // 2
    if B.is_full(b.get(m, 5, d).name):
        b.set(m, 5, d + 1, "skeleton_wall_skull[facing=south]")
    x = w + 3
    b.fill(x, 0, 1, x + 3, 0, 3, "coarse_dirt")
    for dx in (0, 3):
        b.fill(x + dx, 1, 2, x + dx, 3, 2, b.fence())
    b.fill(x, 4, 2, x + 3, 4, 2, b.post("x", log)), b.set(x + 1, 1, 2, "campfire[lit=true]"), b.set(x + 1, 3, 2, "brown_wool"), b.set(x + 2, 3, 2, "red_wool")
    for i in range(b.pick(2, 3, 4)):       # firewood
        b.fill(-3, 0, 1 + i, -3, 0, 1 + i, st.path), b.fill(-3, 1, 1 + i, -3, 2 - i % 2, 1 + i, b.post("x", log))
    b.set(x, 0, d, st.path), b.fill(x, 1, d, x, 1, d, b.fence()), b.set(x, 2, d, "target")
    _smoke(b, w, 0, d)
    surroundings(b, 2, trees=2)


@kind("charcoal_burner", GREEN)
def charcoal_burner(b: Build) -> None:
    """Smoking mounds and a hut of branches."""
    st = b.style
    n, r = b.pick((1, 3), (2, 3), (3, 4))
    log = st.post if st.post in B.WOODS else "oak"
    for i in range(n):
        cx, cz = ((0, 0), (2 * r + 3, 2), (r + 1, -2 * r - 1))[i]
        b.disc(cx, cz, r + 1, 0, 0, "coarse_dirt")
        for y in range(r):
            b.disc(cx, cz, r - y * .9, 1 + y, 1 + y, [("coarse_dirt", 4), ("packed_mud", 2), ("coal_block", .7)])
        b.set(cx, r + 1, cz, "campfire[lit=true]"), b.set(cx, r, cz, "hay_block[axis=y]")
        for a in (0, 2, 4):
            x, z = round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
            b.set(x, 1, z, "magma_block")
    x0 = -r - 6                            # the hut
    for i in range(4):
        b.fill(x0 + i, 1 + i, 0, x0 + i, 1 + i, 4, b.post("z", log)), b.fill(x0 + 6 - i, 1 + i, 0, x0 + 6 - i, 1 + i, 4, b.post("z", log))
        b.fill(x0 + i + 1, 1, 0, x0 + 5 - i, 1 + i, 0, b.post("x", log), keep=True) if i < 3 else None
    b.fill(x0, 0, 0, x0 + 6, 0, 4, "coarse_dirt")
    b.bed(x0 + 2, 1, 1, "north", "gray"), b.chest(x0 + 4, 1, 1, "south", "village/village_toolsmith"), b.lamp(x0 + 3, 3, 2, hanging=True)
    for i in range(3):
        b.set(x0 + 1 + i, 0, 7, "coarse_dirt"), b.fill(x0 + 1 + i, 1, 7, x0 + 1 + i, 2 - i % 2, 7, b.post("z", log)), b.set(x0 + 5, 0, 6 + i % 2, "coarse_dirt"), b.set(x0 + 5, 1, 6 + i % 2, "coal_block")
    b.entry = None
    surroundings(b, 2, trees=2)


@kind("village_square")
def village_square(b: Build) -> None:
    """The middle of a village: a well, a bell, stalls and a maypole."""
    st = b.style
    r = b.pick(7, 10, 13)
    b.disc(0, 0, r, 0, 0, [(B.full(st.base), 4), ("gravel" if not st.hot else "blackstone", 1), (st.path if B.is_full(st.path) else "cobblestone", 1)])
    if not st.hot:
        pool(b, round_cells(1), 0, "water", B.full(st.base))
    b.disc(0, 0, 2, 1, 1, b.aged(st.base), inner=1.2)
    for x, z in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        b.fill(x, 1, z, x, 3, z, b.fence()), b.set(x, 1, z, B.full(st.base))
    hip(b, -1, -1, 1, 1, 4, st.roof if st.roof in B.WITH_STAIRS else st.trim, st.trim, 1)
    k = r - 2
    for i, (x, z) in enumerate(((-k + 1, -k // 2), (k - 3, -k // 2), (-k + 1, k // 2), (k - 3, k // 2))[:b.pick(2, 4, 4)]):
        dye = b.rng.choice(("red", "blue", "green", "yellow", "orange"))
        b.fill(x, 1, z, x + 2, 1, z, B.full(st.floor)), b.set(x + i % 3, 2, z, b.rng.choice(("potted_poppy", "cake", "lantern", "candle[candles=3,lit=true]")))
        for dx in (0, 2):
            b.fill(x + dx, 1, z - 1, x + dx, 3, z - 1, b.fence())
        for dx in range(0, 3):
            for dz in (-1, 0):
                b.set(x + dx, 4, z + dz, (dye if dx % 2 == 0 else "white") + "_wool")
        b.barrel(x + 1, 1, z - 1, "up", HOME)
    z = -r + 2                             # the maypole
    h = b.pick(7, 9, 12)
    b.fill(0, 1, z, 0, h, z, b.beam())
    for i, dye in enumerate(("red", "yellow", "blue", "white")):
        dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[i]
        for y in range(4 if i % 2 else 3, h):
            b.set(dx, y, z + dz, dye + "_wool") if y > h - 4 else None
        b.set(2 * dx, h - 4, z + 2 * dz, dye + "_wool"), b.set(dx, h, z + dz, "flowering_azalea_leaves[persistent=true]" if not st.flat and st.tree[0] in B.WOODS else dye + "_wool")
    b.fill(3, 1, r - 2, 3, 2, r - 2, B.full(st.base)), b.set(3, 3, r - 2, "bell[attachment=floor,facing=south]")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1, lamps=2)
