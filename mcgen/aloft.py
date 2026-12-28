"""What hangs in the air: islands under any building, buildings without any ground, and things that float by nature.

Only sand, gravel and the like fall in the game; everything else stays where it is put.
"""

from __future__ import annotations

import math
from collections import deque

from . import blocks as B
from .blocks import AIR
from .build import LIMIT, Build
from .kinds import kind
from .parts import plant, tree
from .places import CAVES, LAND, NETHER, with_kin
from .shapes import blob, rock, waves

STANDS = ("ground", "island", "air")
NATIVE = ("floating_island", "sky_archipelago", "falls_island", "shattered_tower", "sky_stairs", "floating_ruins", "asteroid_field", "cube_islands", "mirror_mountain")      # never on the ground
HOVER = ("star_cruiser", "star_battleship", "star_carrier", "ring_ship", "star_explorer", "battle_moon", "bio_ship", "fighter_squadron", "space_battle", "star_fighter", "space_freighter",
         "hover_bike", "airship", "elf_airship", "sky_ship", "oil_zeppelin", "balloon", "ufo", "sky_car", "hover_house", "hanging_pyramid", "moon_house", "sky_fish", "flying_academy",
         "tilted_cube", "cloud_bed", "cloud_chariot")                         # better without any ground
SOARING = ("flying_carpet",)            # only a part of these flies
ROOFED = {b for b in with_kin("", (*CAVES, *NETHER))}
SOLID = {"sand": "sandstone", "red_sand": "red_sandstone", "suspicious_sand": "sandstone", "gravel": "andesite"}
NEAR = [(a, c, d) for a in (-1, 0, 1) for c in (-1, 0, 1) for d in (-1, 0, 1) if a or c or d]
SIX = tuple(B.FACES.values())


def soil(b: Build) -> set:
    st = b.style
    return {st.ground, st.under, st.path, "grass_block", "dirt", "coarse_dirt", "podzol", "mycelium", "dirt_path", "sand", "red_sand", "gravel", "snow_block", "rooted_dirt"}


def _light(name: str) -> bool:
    return name in B.PLANTS or name in ("air", "snow") or name.endswith(("_carpet", "_leaves"))


def _firm(b: Build) -> None:
    """Nothing that could fall or run out lies over the empty air."""
    for (x, y, z), s in sorted(b.cells.items()):
        if s.name in B.FALLING or s.name.endswith("_concrete_powder"):
            if not B.is_full(b.get(x, y - 1, z).name):
                b.set(x, y, z, SOLID.get(s.name, s.name.replace("_powder", "") if s.name.endswith("_powder") else s))
        elif s.name in ("water", "lava") and y <= 0:
            if any((x + d[0], y + d[1], z + d[2]) not in b.cells for d in SIX if d[1] < 1):
                b.set(x, y, z, "grass_block" if b.style.ground == "grass_block" else B.full(b.style.stone))


def isle(b: Build) -> None:
    """The ground becomes the top of an island with rock and roots below."""
    if not any(p[1] == 0 for p in b.cells):
        return
    x0, y0, z0, x1, y1, z1 = b.bounds()
    mine, f, g = soil(b), waves(b, 6), waves(b, 3)
    for x, z in [(x, z) for x, y, z in b.cells if y == 0]:     # its corners are rounded
        u, v = (2 * x - x0 - x1) / (x1 - x0 + 1), (2 * z - z0 - z1) / (z1 - z0 + 1)
        if (abs(u) ** 3.4 + abs(v) ** 3.4) ** (1 / 3.4) + .22 * (f(x, z) - .5) > .97 and b.get(x, 0, z).name in mine and (x, -1, z) not in b.cells and all(_light(b.get(x, y, z).name) for y in range(1, y1 + 1)):
            for y in range(0, y1 + 1):
                b.drop(x, y, z)
    top = {(x, z) for x, y, z in b.cells if y == 0}
    far, queue = {}, deque()
    for x, z in top:                       # how far it is to the edge
        if any((x + d[0], z + d[2]) not in top for d in B.SIDES.values()):
            far[x, z] = 1
            queue.append((x, z))
    while queue:
        x, z = queue.popleft()
        for dx, _, dz in B.SIDES.values():
            if (p := (x + dx, z + dz)) in top and p not in far:
                far[p] = far[x, z] + 1
                queue.append(p)
    low = b.bounds()[1]                    # cellars reach down
    room = LIMIT - 1 - b.bounds()[4]
    deepest = max(far.values(), default=1)
    stone = [("end_stone", 1)] if b.style.family == "end" else rock(b)
    under = b.style.under if b.style.under not in B.FALLING else SOLID.get(b.style.under, "stone")
    for x, z in sorted(top):
        t = far[x, z] / deepest
        deep = min(room, 1 + round(min(deepest * 1.15, 13) * t ** .8 * (.5 + .8 * g(x, z))))
        if low < 0:
            deep = max(deep, min(room, 1 - low)) if any((x + dx, low, z + dz) in b.cells for dx in (-1, 0, 1) for dz in (-1, 0, 1)) else deep
        for y in range(1, deep + 1):
            if (x, -y, z) not in b.cells:
                b.set(x, -y, z, under if y < 3 and deep > 3 else b.mix(stone))
        if deep < room and b.chance(.1):
            b.set(x, -deep - 1, z, "hanging_roots" if not b.style.hot else "weeping_vines")
    _firm(b)


def bare(b: Build, hover: bool) -> bool:
    """Takes the land away and leaves what was built; tells whether enough is left to be worth it."""
    before = dict(b.cells), dict(b.data), list(b.entities)
    whole = sum(s != AIR for (_, y, _), s in b.cells.items() if y > 0)
    mine = soil(b)
    if hover:
        for p in [p for p in b.cells if p[1] <= 0]:
            b.drop(*p)
    else:
        roofed = {(x, z) for (x, y, z), s in b.cells.items() if y > 0 and not _light(s.name)}
        for p in [p for p, s in b.cells.items() if p[1] <= 0 and s.name in mine and (p[0], p[2]) not in roofed]:
            b.drop(*p)
    left, groups = {p for p, s in b.cells.items() if s != AIR}, []
    while left:                            # trees, posts and the like that stood on the land go with it
        queue = [left.pop()]
        group = set(queue)
        while queue:
            x, y, z = queue.pop()
            for a, c, d in NEAR:
                if (p := (x + a, y + c, z + d)) in left:
                    left.discard(p), group.add(p), queue.append(p)
        groups.append(group)
    big = max((len(g) for g in groups), default=0)
    for g in groups:
        if min(p[1] for p in g) <= 1 and len(g) < big * .25:
            for p in g:
                b.drop(*p)
    solid = {p for p, s in b.cells.items() if s != AIR}
    for p in [p for p, s in b.cells.items() if s == AIR and p[1] <= 1 and not any((p[0] + d[0], p[1] + d[1], p[2] + d[2]) in solid for d in SIX)]:
        b.drop(*p)
    if sum(p[1] > 0 for p in solid) < max(12, whole * .5):
        b.cells, b.data, b.entities = before
        return False
    while loose := [p for p, s in b.cells.items() if s != AIR and not B.held(b.cells, p)]:
        for p in loose:
            b.drop(*p)
    _firm(b)
    rest = {(x, z) for x, y, z in solid if y <= 1}
    b.entities = [e for e in b.entities if e[0][1] > 2 or (e[0][0], e[0][2]) in rest and (e[0][0], e[0][1] - 1, e[0][2]) in solid]
    return True


def lift(b: Build, up: int) -> None:
    """Everything goes up; what lies below stays as it is in the world."""
    b.cells = {(x, y + up, z): s for (x, y, z), s in b.cells.items()}
    b.data = {(x, y + up, z): d for (x, y, z), d in b.data.items()}
    b.entities = [((x, y + up, z), *rest) for (x, y, z), *rest in b.entities]


def soar(b: Build) -> None:
    """What does not touch the ground hangs as high above it as chance and the limit allow."""
    solid = {p for p, s in b.cells.items() if s != AIR}
    queue = [p for p in solid if p[1] <= 0]
    left = solid - set(queue)
    while queue:
        x, y, z = queue.pop()
        for a, c, d in NEAR:
            if (p := (x + a, y + c, z + d)) in left:
                left.discard(p), queue.append(p)
    if not left:
        return
    x0, y0, z0, x1, y1, z1 = b.bounds()
    room = LIMIT - 1 - (max(p[1] for p in solid) - y0)
    if room < 1 or max(p[1] for p in left) < y1 or len(left) < 40:
        return
    up, low = b.rng.randint((room + 1) // 2, room), min(p[1] for p in left)
    stay = {p for p, s in b.cells.items() if p not in left and (s != AIR or p[1] < low)}
    move = [p for p in b.cells if p not in stay]
    cells, data = {p: b.cells[p] for p in stay}, {p: d for p, d in b.data.items() if p in stay}
    for x, y, z in move:
        if (x, y + up, z) not in cells:
            cells[x, y + up, z] = b.cells[x, y, z]
            if (x, y, z) in b.data:
                data[x, y + up, z] = b.data[x, y, z]
    b.cells, b.data = cells, data
    b.entities = [((x, y + up * (y >= low), z), *rest) for (x, y, z), *rest in b.entities]


def stand(b: Build, how: str, key: str) -> str:
    """Puts the finished building on its island or into the bare air; tells what became of it."""
    if how == "air" and not bare(b, key in HOVER):
        how = "island"
    if how == "island":
        isle(b)
    if how == "ground" and key in (*HOVER, *SOARING):
        soar(b)
    if how != "ground" or key in NATIVE:
        low = b.style.key in ROOFED                   # a cave has a ceiling
        lift(b, (b.rng.randint(3, 6) if low else b.rng.randint(12, 20)) - b.bounds()[1])
    return how


# ---------------------------------------------------------------------------
# land and ruins that float by nature
# ---------------------------------------------------------------------------
SKY = (*LAND, "end", "crimson_forest", "warped_forest")


def clod(b: Build, x: float, y: int, z: float, r: float, deep: float = 1.1, plants: float = .25) -> dict:
    """An islet: green on top, bare rock that ends in a point below."""
    st, f, g = b.style, waves(b, 5), waves(b, 3)
    stone = "end_stone" if st.family == "end" else rock(b)
    ground = SOLID.get(st.ground, st.ground)
    under = SOLID.get(st.under, st.under)
    tops = {}
    for i in range(math.floor(x - r), math.ceil(x + r) + 1):
        for j in range(math.floor(z - r), math.ceil(z + r) + 1):
            far = math.hypot(i - x, j - z) / (r + .3) + .24 * (f(i, j) - .5)
            if far > 1:
                continue
            up, down = round(r * .22 * f(j, i) * (1 - far)), round(r * deep * (1 - far) ** .8 * (.55 + .8 * g(i, j)))
            for h in range(y - down, y + up + 1):
                b.set(i, h, j, ground if h == y + up else under if h > y + up - 3 else b.mix(stone))
            tops[i, j] = y + up
            if st.plants and b.chance(plants) and b.empty(i, y + up + 1, j) and st.ground == ground:
                plant(b, i, y + up + 1, j, b.rng.choice(st.plants))
    return tops


def grow(b: Build, tops: dict, x: float, z: float, high: int = 4) -> None:
    p = (round(x), round(z))
    if p in tops and b.style.family not in ("end", "desert", "badlands") and SOLID.get(b.style.ground, b.style.ground) == b.style.ground:
        b.set(p[0], tops[p] + 1, p[1], "air"), tree(b, *p, tops[p] + 1, high)


@kind("sky_archipelago", SKY)
def sky_archipelago(b: Build) -> None:
    """Islets at many heights, each with a tree or a stone of its own, and nothing between them."""
    many, wide = b.pick(4, 7, 9), b.pick(7, 10, 12)
    for i in range(many):
        a = i * 2.4 + b.rng.uniform(-.2, .2)
        q = wide * math.sqrt((i + .2) / many)
        x, z, r = math.cos(a) * q, math.sin(a) * q, b.rng.uniform(2, b.pick(2.6, 3.4, 3.8)) * (1.35 if i == 0 else 1)
        tops = clod(b, x, 4 + (i * 5) % b.pick(9, 14, 17), z, r)
        if i % 3 != 2:
            grow(b, tops, x, z, b.rng.randint(3, 5))
        else:
            y = tops.get((round(x), round(z)), 5)
            b.fill(round(x), y + 1, round(z), round(x), y + b.rng.randint(1, 3), round(z), "amethyst_block"), b.lamp(round(x) + 1, y + 1, round(z))


@kind("falls_island", SKY)
def falls_island(b: Build) -> None:
    """A lake in the sky that runs over its edge into the depth."""
    r = b.pick(6, 9, 12)
    y = b.pick(12, 15, 18)
    tops = clod(b, 0, y, 0, r)
    wet, q = "lava" if b.style.hot else "water", r * .5
    for (x, z), t in sorted(tops.items()):
        d = math.hypot(x, z)
        if d <= q + 1.2:
            b.fill(x, y - 2, z, x, y, z, b.style.under if b.style.under not in B.FALLING else SOLID[b.style.under]), b.fill(x, y + 1, z, x, max(t, y) + 1, z, "air")
            if d <= q:
                b.set(x, y, z, wet), b.set(x, y - 1, z, wet) if d < q - 1.5 else None
    for a in b.rng.sample((0, 1.5708, 3.1416, 4.7124), b.pick(1, 2, 3)):                       # channels to the edge
        dx, dz = round(math.cos(a)), round(math.sin(a))
        edge = max(i for i in range(r + 3) if (dx * i, dz * i) in tops)
        for i in range(int(q), edge + 1):
            for s in (-1, 0, 1):
                x, z = dx * i + dz * s, dz * i + dx * s
                if (x, z) in tops:
                    b.fill(x, y + 1, z, x, y + 3, z, "air"), b.set(x, y, z, wet if s == 0 else B.full(b.style.stone)), b.set(x, y - 1, z, B.full(b.style.stone))
        for h in range(y, 0, -1):          # the fall
            b.set(dx * (edge + 1), h, dz * (edge + 1), wet + "[level=8]")
    for i in range(b.pick(2, 4, 6)):
        a = i * 6.283 / b.pick(2, 4, 6) + .8
        grow(b, tops, math.cos(a) * r * .72, math.sin(a) * r * .72, b.rng.randint(4, 6))


@kind("shattered_tower", (*SKY, *NETHER, "deep_dark"))
def shattered_tower(b: Build) -> None:
    """A tower that broke into slices, and not one of them came down."""
    st, r = b.style, b.pick(3, 4, 6)
    wall, whole = b.aged(st.stone), B.full(st.stone)
    y, n = b.pick(6, 7, 8), 3
    clod(b, 0, y - 1, 0, r + b.pick(2, 3, 4), .6)
    each = (LIMIT - 2 - y - r) // n
    x = z = 0.0
    for i in range(n):
        h = min(each - 3, 4) if each > 5 else 3
        cx, cz = round(x), round(z)
        b.disc(cx, cz, r, y, y, B.full(st.floor)), b.disc(cx, cz, r, y + 1, y + h, wall, inner=r - .9)
        for a in range(0, 360, 60):        # windows and a broken rim
            u, v = round(cx + math.cos(math.radians(a)) * r), round(cz + math.sin(math.radians(a)) * r)
            b.set(u, y + 2, v, st.glass if b.chance(.6) else "air")
            b.set(u, y + h, v, "air") if b.chance(.6) else None
        what = (("lectern[facing=south]", "bookshelf"), ("crafting_table", "barrel[facing=up]"), ("enchanting_table", "bookshelf"), ("cauldron", "brewing_stand"))[i % 4]
        for j, name in enumerate(what):
            b.set(cx - 1 + 2 * j, y + 1, cz - r + 2, name)
        b.lamp(cx, y + 1, cz)
        if i == n - 1:
            b.chest(cx, y + 1, cz + 1, "south", "stronghold_library")
        for _ in range(b.pick(2, 4, 7)):   # pieces around the gap
            a, q = b.rng.uniform(0, 6.28), b.rng.uniform(.3, 1.5) * r
            b.set(round(cx + math.cos(a) * q), y + h + b.rng.randint(1, 2), round(cz + math.sin(a) * q), b.rng.choice((whole, b.mix(wall), b.slab(st.stone))), keep=True)
        y += max(each, h + 2)
        a = b.rng.uniform(0, 6.28)
        x, z = math.cos(a) * b.pick(1.4, 2, 3), math.sin(a) * b.pick(1.4, 2, 3)
    for q in range(r, -1, -1):             # its roof goes on ahead
        if y + r - q < LIMIT - 1:
            b.disc(round(x), round(z), q, y + r - q, y + r - q, B.full(st.roof), inner=q - 1.2 if q > 1 else -1)


@kind("sky_stairs", (*SKY, *NETHER, "deep_dark"))
def sky_stairs(b: Build) -> None:
    """Steps that wind up through the empty air to a door without a house."""
    st = b.style
    r, turns = b.pick(5, 8, 10), b.pick(1, 1.25, 1.4)
    top = b.pick(13, 20, 24)
    glow = b.rng.choice(("sea_lantern", "shroomlight", "pearlescent_froglight[axis=y]"))
    look = b.rng.choice(("smooth_quartz", "purpur_block", "polished_blackstone", B.full(st.stone)))
    for y in range(1, top + 1):
        a = y / top * turns * 6.283
        for q in (r - 1, r, r + 1):
            for d in (-.09, 0, .09):
                b.set(round(math.cos(a + d) * q), y, round(math.sin(a + d) * q), look if y % 4 else glow if q == r else look)
        if y % 5 == 0:                     # small platforms with something on them
            u, v = math.cos(a + .1) * (r + 3), math.sin(a + .1) * (r + 3)
            b.disc(round(u), round(v), 1, y, y, look), b.set(round(u), y + 1, round(v), b.rng.choice(("candle[candles=3,lit=true]", "decorated_pot", "amethyst_block", "bookshelf", "lodestone")))
    a = turns * 6.283
    x, z = round(math.cos(a + .35) * r), round(math.sin(a + .35) * r)
    b.disc(x, z, b.pick(2, 3, 3), top + 1, top + 1, look), b.disc(x, z, 1, top + 1, top + 1, glow, inner=.5)
    for s in (-1, 1):
        b.fill(x + s, top + 2, z - 1, x + s, top + 5, z - 1, look)
    b.fill(x - 1, top + 5, z - 1, x + 1, top + 5, z - 1, look), b.set(x, top + 4, z - 1, look), b.door(x, top + 2, z - 1)
    b.chest(x + 1, top + 2, z + 1, "south", "end_city_treasure")
    f = b.pick(1.6, 2.4, 3)                # what they wind around
    blob(b, 0, top * .55, 0, f, f * 1.7, f, [("amethyst_block", 4), ("purple_stained_glass", 2), (glow, 1)])


@kind("floating_ruins", (*SKY, *NETHER, "deep_dark"))
def floating_ruins(b: Build) -> None:
    """A temple torn out of the ground: floors, columns and pieces of its roof hang where they once were."""
    st = b.style
    w, d, h = b.pick(5, 8, 11), b.pick(6, 10, 13), b.pick(5, 7, 9)
    stone = "quartz_block" if st.stone in ("cobblestone", "stone_bricks") and b.chance(.5) else B.full(st.stone)
    y, f = b.pick(6, 8, 10), waves(b, 4)
    base = "end_stone" if st.family == "end" else rock(b)
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            n = f(x, z)
            shift = round((f(z + 40, x) - .5) * 3) if n > .62 else 0
            if n > .2 or abs(x) < 3 and abs(z) < 4:
                b.set(x, y + shift, z, stone if (x + z) % 5 else b.mix(b.aged(st.stone)))
                for q in range(1, round(4 * (1 - max(abs(x) / w, abs(z) / d)) + 2 * n) + 1):
                    b.set(x, y + shift - q, z, b.mix(base))
    for x in range(-w + 1, w, max(3, w // 2)):
        for z in (-d + 1, d - 1):
            _column(b, x, y, z, h, stone)
    for z in range(-d + 4, d - 2, 4):
        for x in (-w + 1, w - 1):
            _column(b, x, y, z, h, stone)
    for x in range(-w, w + 1):             # the roof, in pieces
        for z in range(-d, d + 1):
            if f(x + 70, z) > .55 and (abs(x) > w - 3 or abs(z) > d - 4):
                b.set(x, y + h + 2 + round(f(x + 70, z) * 2), z, stone)
    b.fill(-1, y + 1, -2, 1, y + 1, -1, stone), b.set(0, y + 2, -2, "gold_block"), b.chest(0, y + 2, -1, "south", "jungle_temple")
    for s in (-1, 1):
        b.set(s, y + 2, -2, "candle[candles=4,lit=true]")


def _column(b: Build, x: int, y: int, z: int, h: int, stone: str) -> None:
    """A column that may have come apart."""
    gap = b.rng.randint(2, h - 1) if b.chance(.6) else 0
    for i in range(1, h + 1):
        if i == gap:
            continue
        shift = 1 if gap and i > gap else 0
        b.set(x, y + i + shift, z, "quartz_pillar[axis=y]" if stone == "quartz_block" else stone)


@kind("asteroid_field", (*SKY, *NETHER, "deep_dark"))
def asteroid_field(b: Build) -> None:
    """Rocks from the sky that forgot to fall, with ores and crystals in their cracks."""
    many, wide, high = b.pick(6, 11, 16), b.pick(7, 11, 13), b.pick(14, 22, 26)
    spots = []
    for _ in range(300):
        r = b.rng.uniform(1, b.pick(2.2, 3.2, 4.2)) if len(spots) else b.pick(2.8, 4, 5)
        p = (b.rng.uniform(-wide, wide), b.rng.uniform(4, high), b.rng.uniform(-wide, wide)) if spots else (0, high * .5, 0)
        if len(spots) < many and all(math.dist(p, q) > r + t + 2 for q, t in spots):
            spots.append((p, r))
    for i, ((x, y, z), r) in enumerate(spots):
        look = b.rng.choice(([("deepslate", 5), ("tuff", 2), ("cobbled_deepslate", 2)], [("blackstone", 5), ("basalt[axis=y]", 1), ("magma_block", 1)], [("end_stone", 5), ("end_stone_bricks", 1)], [("stone", 4), ("andesite", 2), ("cobblestone", 1)]))
        ore = b.rng.choice(("deepslate_diamond_ore", "deepslate_gold_ore", "raw_iron_block", "deepslate_emerald_ore", "amethyst_block", "glowstone"))
        f = waves(b, 2)
        for u in range(math.floor(x - r - 1), math.ceil(x + r) + 2):
            for v in range(math.floor(y - r - 1), math.ceil(y + r) + 2):
                for w in range(math.floor(z - r - 1), math.ceil(z + r) + 2):
                    far = math.dist((u, v, w), (x, y, z)) + 1.3 * (f(u + v * 3, w - v * 2) - .5)
                    if far <= r + .2 and v > 0 and max(abs(u), abs(w)) < LIMIT // 2:
                        b.set(u, v, w, ore if b.chance(.1 if far > r - 1 else .25) else b.mix(look))
        if i == 0 and r > 3:               # a hollow with a treasure
            blob(b, x, y, z + r * .5, 1.6, 1.6, r * .8, "air"), b.set(round(x), round(y) - 1, round(z), "amethyst_block"), b.chest(round(x), round(y), round(z), "south", "end_city_treasure")
    for _ in range(many * 2):
        b.set(b.rng.randint(-wide, wide), b.rng.randint(3, high), b.rng.randint(-wide, wide), b.rng.choice(("cobbled_deepslate", "tuff", "blackstone")), keep=True)


@kind("cube_islands", SKY)
def cube_islands(b: Build) -> None:
    """The land cut into clean cubes and set out in the air, one higher than the other."""
    side, n = b.pick(4, 5, 6), b.pick(2, 3, 3)
    step = side + b.pick(2, 3, 3)
    st = b.style
    ground, under = SOLID.get(st.ground, st.ground), SOLID.get(st.under, st.under)
    stone = "end_stone" if st.family == "end" else rock(b)
    order = b.rng.sample(range(n * n), n * n)
    for c in range(n * n):
        x0, z0 = c % n * step, c // n * step
        y = 6 + order[c] * b.pick(3, 2, 2) % b.pick(10, 15, 16)
        for x in range(x0, x0 + side):
            for z in range(z0, z0 + side):
                for h in range(side):
                    b.set(x, y - h, z, ground if h == 0 else under if h < 2 else b.mix(stone))
                if st.plants and b.chance(.3) and ground == st.ground:
                    plant(b, x, y + 1, z, b.rng.choice(st.plants))
        mx, mz = x0 + side // 2, z0 + side // 2
        what = order[c] % 4
        if what == 0:                      # a little pond
            wet = "lava" if st.hot else "water"
            b.fill(x0 + 1, y + 1, z0 + 1, x0 + side - 2, y + 2, z0 + side - 2, "air"), b.fill(x0 + 1, y, z0 + 1, x0 + side - 2, y, z0 + side - 2, wet)
        elif what == 1 or what == 3 and b.size != "small":
            grow(b, {(mx, mz): y}, mx, mz, b.rng.randint(3, 5))
        else:
            b.set(mx, y + 1, mz, "chest[facing=south]"), b.chest(mx, y + 1, mz, "south", "simple_dungeon"), b.set(mx, y + 2, mz, "air"), b.lamp(mx - 1, y + 1, mz)


@kind("mirror_mountain", SKY)
def mirror_mountain(b: Build) -> None:
    """A mountain and its reflection, with a line of light in the gap between them."""
    r, h, st = b.pick(6, 10, 13), b.pick(7, 9, 12), b.style
    f = waves(b, 4)
    stone = "end_stone" if st.family == "end" else rock(b)
    mid = h + 2
    top = {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .3 * (f(x, z) - .5)
            if far > 1:
                continue
            up = max(1, round(h * (1 - far) ** 1.25 * (.75 + .45 * f(z, x))))
            top[x, z] = up
            for i in range(min(up, h)):
                last = i == min(up, h) - 1
                b.set(x, mid + 3 + i, z, ("snow_block" if up > h * .72 else SOLID.get(st.ground, st.ground) if up < h * .5 else b.mix(stone)) if last else b.mix(stone))
                b.set(x, mid - 3 - i, z, ("packed_ice" if up > h * .72 else b.mix(stone)))
    glow = b.rng.choice(("light_blue", "magenta", "lime"))
    for i in range(b.pick(16, 28, 40)):
        a, q = i * 2.4, r * .8 * math.sqrt(i / b.pick(16, 28, 40))
        b.set(round(math.cos(a) * q), mid, round(math.sin(a) * q), "sea_lantern" if i % 3 == 0 else glow + "_stained_glass")
    for i in range(b.pick(1, 3, 5)):
        a = i * 2.2
        p = (round(math.cos(a) * r * .75), round(math.sin(a) * r * .75))
        if p in top:
            grow(b, {p: mid + 2 + min(h, top[p])}, *p, 4)


