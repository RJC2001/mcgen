"""Fields of witches and wonderlands, and farms of tomorrow."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .crops import HOME, fenced, plot, store
from .kinds import kind
from .parts import furnish, hip, surroundings
from .places import CAVES, GREEN, LAND, NETHER
from .shapes import blob, line, shell, sign, waves

GARDEN = (*GREEN, "mountains", "mushroom")
SWEET = ("red", "pink", "yellow", "lime", "light_blue", "orange", "magenta", "purple")


def soil(b: Build) -> str:
    return b.style.ground if b.style.ground in B.SOIL else "grass_block"


def beds(b: Build, w: int, d: int, row, ground: str = "", step: int = 3, path: str = "") -> None:
    """Rows from north to south with walks between; ``row(i, x, z)`` plants a cell."""
    for x in range(1, w):
        for z in range(1, d):
            walk = x % step == 0 or z == d - 1
            b.set(x, 0, z, path or b.style.path if walk else ground or soil(b))
            if not walk:
                row(x // step, x, z)


# ---------------------------------------------------------------------------
# spells
# ---------------------------------------------------------------------------
@kind("candy_field", (*GARDEN, "snowy", "beach"))
def candy_field(b: Build) -> None:
    """Lollipops, sugar canes in stripes and cakes that grow in rows."""
    w, d = b.pick((9, 9), (15, 13), (24, 21))
    plot(b, w, d)

    def row(i, x, z):
        if z % 4 != 2 or x % 3 != 1:
            b.set(x, 0, z, b.rng.choice(("pink_concrete", "white_concrete", "pink_terracotta")))
            return
        what = (i + z // 4) % 4
        c, e = b.rng.sample(SWEET, 2)
        b.set(x, 0, z, "brown_concrete")
        h = b.rng.randint(2, b.pick(3, 5, 7))
        if what == 0:                      # a lollipop
            q = b.pick(1, 1.4, 2) if h > 2 else 1
            b.fill(x, 1, z, x, h, z, "white_concrete")
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if math.hypot(dx, dy) <= q + .2 and 0 < x + dx < w:
                        b.set(x + dx, h + round(q) + dy, z, (c if (math.atan2(dy, dx) * 1.5 + math.hypot(dx, dy)) % 2 < 1 else e) + "_concrete")
        elif what == 1:                    # a cane with stripes
            for y in range(1, h + 2):
                b.set(x, y, z, (c if y % 2 else "white") + "_concrete")
            b.set(x, h + 2, z, "white_concrete"), b.set(x + 1, h + 2, z, c + "_concrete"), b.set(x + 1, h + 1, z, "white_concrete")
        elif what == 2:
            b.set(x, 1, z, "white_wool"), b.set(x, 2, z, "cake[bites=0]")
        else:                              # a jelly
            b.fill(x, 1, z, x + 1, 2 if h > 3 else 1, z + 1, c + "_stained_glass"), b.set(x, 3 if h > 3 else 2, z, "honey_block")
    beds(b, w, d, row, "pink_concrete", path="brown_terracotta")
    fenced(b, 0, 0, w, d), store(b, 1, 1, 1), surroundings(b, 2)


@kind("sculk_garden", ("deep_dark", "dark_forest", "pale_garden", "soul_valley", "dripstone"))
def sculk_garden(b: Build) -> None:
    """Growths of the deep kept behind bars: they listen, so one had better walk on wool."""
    w, d = b.pick((9, 9), (15, 13), (24, 19))
    f = waves(b, 5)
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            edge = x in (0, w) or z in (0, d)
            walk = x == w // 2 or z == d // 2
            b.set(x, 0, z, "polished_deepslate" if edge else "gray_wool" if walk else "sculk" if f(x, z) > .3 else "deepslate")
            if edge:
                b.set(x, 1, z, "deepslate_brick_wall" if (x + z) % 4 == 0 or (x in (0, w) and z in (0, d)) else "iron_bars")
            elif not walk and b.get(x, 0, z).name == "sculk":
                t = b.rng.random()
                if t < .07:
                    b.set(x, 1, z, "sculk_sensor[power=0,sculk_sensor_phase=inactive]")
                elif t < .1:
                    b.set(x, 1, z, "sculk_shrieker[can_summon=false,shrieking=false]")
                elif t < .12:
                    b.set(x, 1, z, "sculk_catalyst[bloom=false]")
                elif t < .15 and 1 < x < w - 1 and 1 < z < d - 1:                     # a stalk with a glowing head
                    h = b.rng.randint(2, b.pick(3, 5, 7))
                    b.fill(x, 1, z, x, h, z, "sculk"), b.set(x, h + 1, z, "sea_lantern")
    for x in (0, w):
        for z in (0, d):
            b.set(x, 1, z, "polished_deepslate"), b.set(x, 2, z, "soul_lantern[hanging=false]")
    b.fill(w // 2, 1, d, w // 2, 1, d, "air")
    x0, z0 = 1, 1                          # a small store of bones and bottles
    b.barrel(x0, 1, z0, "up", "ancient_city"), b.set(x0 + 1, 1, z0, "bone_block[axis=y]"), b.set(x0, 0, z0, "polished_deepslate"), b.set(x0 + 1, 0, z0, "polished_deepslate")
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("crystal_garden", (*GARDEN, *CAVES, "snowy", "end"))
def crystal_garden(b: Build) -> None:
    """Budding amethyst in beds of calcite; clusters are there for the taking."""
    w, d = b.pick((8, 8), (14, 14), (23, 20))
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            b.set(x, 0, z, "smooth_basalt" if x in (0, w) or z in (0, d) else "calcite")
    n = b.pick(4, 9, 20)
    done: list = []
    for _ in range(400):
        x, z = b.rng.randint(2, w - 2), b.rng.randint(2, d - 2)
        if len(done) >= n or any(math.hypot(x - a, z - c) < 3 for a, c in done) or abs(x - w // 2) < 2:
            continue
        done.append((x, z))
        h = b.rng.randint(1, b.pick(2, 4, 6))
        for dx in (0, 1) if h > 3 else (0,):
            b.fill(x + dx, 1, z, x + dx, h - dx, z, "amethyst_block")
        b.set(x, h, z, "budding_amethyst")
        for way, (dx, _, dz) in B.SIDES.items():
            if b.empty(x + dx, h, z + dz) and b.chance(.7):
                b.set(x + dx, h, z + dz, f"{b.rng.choice(('amethyst_cluster', 'large_amethyst_bud', 'amethyst_cluster'))}[facing={way},waterlogged=false]")
        b.set(x, h + 1, z, "amethyst_cluster[facing=up,waterlogged=false]")
    b.ring(0, 0, w, d, 1, 1, "iron_bars")
    for x in (0, w // 2, w):
        for z in (0, d):
            b.set(x, 1, z, "polished_basalt[axis=y]"), b.set(x, 2, z, b.rng.choice(("pearlescent_froglight[axis=y]", "sea_lantern")))
    b.fill(w // 2, 1, d, w // 2, 2, d, "air"), b.barrel(1, 1, 1, "up", "simple_dungeon"), b.set(2, 1, 1, "stonecutter[facing=south]")
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("singing_flowers", (*GARDEN, "lush_caves"))
def singing_flowers(b: Build) -> None:
    """Flowers as tall as trees, with faces; note blocks between them play their song."""
    w, d = b.pick((9, 8), (15, 13), (24, 20))
    plot(b, w, d)
    beds(b, w, d, lambda i, x, z: b.set(x, 1, z, b.rng.choice(("short_grass", "azure_bluet", "oxeye_daisy", "pink_tulip"))) if b.chance(.35) else None)
    spots = [(x, z) for x in range(3, w - 1, b.pick(4, 5, 6)) for z in range(2, d - 1, b.pick(4, 5, 6))]
    for x, z in spots:
        c = b.rng.choice(("red", "yellow", "pink", "white", "purple", "light_blue", "orange"))
        h, q = b.rng.randint(b.pick(2, 4, 6), b.pick(4, 7, 11)), b.pick(1, 1, 2)
        for dx in range(-q - 1, q + 2):
            for dz in range(-q - 1, q + 2):
                if b.get(x + dx, 1, z + dz).name in B.PLANTS:
                    b.set(x + dx, 1, z + dz, "air")
        b.set(x, 0, z, soil(b)), b.fill(x, 1, z, x, h, z, "green_concrete")
        for s in (-1, 1):
            b.set(x + s, max(1, h // 2), z, "lime_concrete")
        cy = h + q + 1                     # petals in the upright plane, a face in the middle
        for dx in range(-q - 1, q + 2):
            for dy in range(-q - 1, q + 2):
                e = math.hypot(dx, dy)
                if e <= q + 1.1 and not (abs(dx) == abs(dy) and abs(dx) > q):
                    b.set(x + dx, cy + dy, z, "yellow_concrete" if e <= q - .1 and c != "yellow" else "brown_concrete" if e <= q - .1 else c + "_concrete")
        for s in (-1, 1):
            b.set(x + s, cy + 1, z + 0, "black_concrete") if q > 1 else None
        b.set(x, cy - (q > 1), z, "red_concrete") if q > 1 else b.set(x, cy, z, "ochre_froglight[axis=z]")
    for i in range(b.pick(3, 5, 8)):       # the song
        x = 2 + i * 2
        if x < w - 1 and b.get(x, 1, d - 1).name in ("air",):
            b.set(x, 1, d - 1, "note_block[instrument=flute,note=%d,powered=false]" % (0, 4, 7, 12, 7, 4, 9, 12)[i])
    fenced(b, 0, 0, w, d), store(b, 1, 1, 1), surroundings(b, 2)


@kind("giant_sunflower", ("plains", "forest", "savanna", "birch_forest", "cherry", "taiga"))
def giant_sunflower(b: Build) -> None:
    """Sunflowers above the roofs; a ladder leads to the largest one's seeds."""
    f = b.pick(1, 2, 3)
    spots = [(0, 0, b.pick(9, 14, 20), b.pick(3, 4, 6))]
    for i in range(b.pick(1, 3, 5)):
        a = i * 2.3 + 2
        spots.append((round(math.cos(a) * b.pick(6, 8, 10)), round(math.sin(a) * b.pick(4, 6, 8)) - 2, b.rng.randint(b.pick(5, 7, 9), b.pick(7, 10, 14)), b.pick(2, 3, 4)))
    for k, (x, z, h, q) in enumerate(spots):
        b.set(x, 0, z, "coarse_dirt"), b.fill(x, 1, z, x, h, z, "green_terracotta")
        for y in range(3, h - 2, 4):
            s = 1 if (y // 4) % 2 else -1
            line(b, (x, y, z), (x + s * (1 + f), y + 1, z), "green_concrete"), b.fill(x + s * (1 + f), y + 1, z - 1, x + s * f, y + 1, z + 1, "green_wool")
        for dx in range(-q - 1, q + 2):    # the head looks south and a bit up
            for dy in range(-q - 1, q + 2):
                e = math.hypot(dx, dy)
                zz = z + 1 - dy // 4
                if e <= q + .4:
                    b.set(x + dx, h + dy, zz, (b.rng.choice(("brown_terracotta", "brown_concrete", "brown_concrete")) if e < q * .6 else "orange_concrete" if e < q * .75 else "yellow_concrete"))
                    b.set(x + dx, h + dy, zz - 1, "green_concrete") if e < q * .7 else None
                elif e <= q + 1.4 and (dx + dy) % 2 == 0:
                    b.set(x + dx, h + dy, zz, "yellow_concrete")
        if k == 0:
            top = h - q - 2
            for y in range(1, top):
                b.set(x, y, z + 1, "ladder[facing=south]")
            b.barrel(x, 1, z - 1, "up", HOME)
    b.set(2, 1, 2, "composter[level=6]"), b.set(-2, 1, 3, "hay_block[axis=x]")
    b.entry = None
    surroundings(b, 2)


@kind("potion_farm", (*GARDEN, "mangrove", "lush_caves", "crimson_forest", "warped_forest", "soul_valley"))
def potion_farm(b: Build) -> None:
    """Beds of nether wart and herbs around kettles, and a witch's shed."""
    st = b.style
    w, d = b.pick((10, 10), (16, 14), (25, 20))
    plot(b, w, d)
    herbs = ("red_mushroom", "brown_mushroom", "fern", "blue_orchid", "wither_rose", "torchflower", "allium", "lily_of_the_valley")

    def row(i, x, z):
        if i % 2:
            b.set(x, 0, z, "soul_sand"), b.set(x, 1, z, "nether_wart[age=%d]" % b.rng.randint(1, 3))
        else:
            b.set(x, 0, z, "podzol"), b.set(x, 1, z, herbs[(i + z // 3) % len(herbs)])
    beds(b, w, d, row, "podzol")
    kettles = ("water_cauldron[level=3]", "lava_cauldron", "water_cauldron[level=2]", "powder_snow_cauldron[level=3]")
    m = d // 2 + 2
    for x in range(1, w):
        for z in range(m - 1, m + 2):
            b.set(x, 0, z, "polished_blackstone_bricks"), b.set(x, 1, z, "air")
    for i, x in enumerate(range(2, w - 1, b.pick(3, 3, 4))):
        b.set(x, 1, m, kettles[i % 4]), b.set(x, 0, m, "magma_block")
        if i % 2:
            b.fill(x + 1, 1, m, x + 1, 1, m, B.full(st.stone)), b.set(x + 1, 2, m, "brewing_stand")
    q = b.pick(3, 4, 5)                    # the shed
    room = shell(b, 1, 0, 1, 1 + q, 4, 1 + q, st.wall, B.full(st.floor), B.full(st.floor))
    hip(b, 1, 1, 1 + q, 1 + q, 4, st.roof, st.trim) if q > 3 else b.fill(0, 5, 0, q + 2, 5, q + 2, b.slab(st.roof))
    b.door(1 + q // 2, 1, 1 + q)
    furnish(room, ["chest:village/village_temple", "lamp", "brewing_stand", "shelf", "pots"])
    b.fill(1 + q // 2, 0, q + 2, 1 + q // 2, 0, d - 1, st.path if st.path != "dirt_path" else "gravel"), b.fill(1 + q // 2, 1, q + 2, 1 + q // 2, 2, m - 2, "air")
    fenced(b, 0, 0, w, d), surroundings(b, 2)


@kind("mandrake_patch", (*GARDEN, "mangrove", "lush_caves"))
def mandrake_patch(b: Build) -> None:
    """Roots with angry faces that somebody has begun to pull out; mufflers hang by the gate."""
    w, d = b.pick((9, 9), (15, 13), (23, 20))
    plot(b, w, d)
    step = b.pick(4, 4, 5)

    def row(i, x, z):
        b.set(x, 0, z, b.rng.choice(("podzol", "coarse_dirt", "rooted_dirt")))
        if b.chance(.2):
            b.set(x, 1, z, b.rng.choice(("fern", "short_grass", "brown_mushroom")))
    beds(b, w, d, row, "podzol", step)
    for x in range(2, w - 1, step):
        for z in range(2, d - 2, b.pick(3, 4, 5)):
            up = b.rng.choice((0, 1, 1, 2))
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    b.set(x + dx, 1, z + dz, "air") if 0 < x + dx < w and 0 < z + dz < d else None
            if up == 0:
                b.set(x, 1, z, "moss_block")
            else:
                skin = b.rng.choice(("brown_terracotta", "packed_mud", "stripped_oak_log[axis=y]"))
                h = up + b.pick(0, 1, 2)
                b.fill(x, 1, z, x, h, z, skin), b.set(x, h, z, "carved_pumpkin[facing=south]")
                if h > 1:
                    for s in (-1, 1):
                        b.set(x + s, h - 1, z, "oak_fence")
                b.set(x, h + 1, z, "moss_block")
                up = h
            top = max(1, up + 1) if up else 1
            b.set(x, top + 1, z, b.rng.choice(("azalea", "fern", "flowering_azalea")))
    for x in (w // 2 - 2, w // 2 + 2):
        b.fill(x, 1, d, x, 2, d, b.fence()), b.set(x, 3, d, b.rng.choice(("red", "blue", "white")) + "_wool")
    fenced(b, 0, 0, w, d), b.fill(w // 2 - 2, 1, d, w // 2 - 2, 2, d, b.fence()), store(b, 1, 1, 1), surroundings(b, 2)


@kind("star_orchard", ("plains", "forest", "birch_forest", "cherry", "taiga", "savanna", "jungle", "dark_forest", "pale_garden", "lush_caves", "swamp"))
def star_orchard(b: Build) -> None:
    """Silver trees whose fruit are little stars."""
    w, d = b.pick((10, 10), (17, 15), (27, 23))
    plot(b, w, d)
    beds(b, w, d, lambda i, x, z: b.set(x, 1, z, b.rng.choice(("white_tulip", "azure_bluet", "short_grass", "lily_of_the_valley"))) if b.chance(.18) else None, step=99)
    leaf = b.rng.choice(("light_blue_stained_glass", "white_stained_glass", "purple_stained_glass", "cyan_stained_glass"))
    gap = b.pick(5, 6, 7)
    for x in range(3, w - 1, gap):
        for z in range(3, d - 1, gap):
            h, q = b.rng.randint(b.pick(3, 4, 5), b.pick(4, 6, 9)), b.pick(1.6, 2, 2.6)
            b.fill(x, 1, z, x, h + 1, z, "quartz_pillar[axis=y]")
            blob(b, x, h + 2, z, q, q * .8, q, leaf, keep=True)
            cells = [p for p, s in b.cells.items() if s.name == leaf and abs(p[0] - x) <= q + 1 and abs(p[2] - z) <= q + 1]
            for p in b.rng.sample(cells, min(len(cells), b.pick(3, 5, 9))):
                b.set(*p, b.rng.choice(("sea_lantern", "ochre_froglight[axis=y]", "pearlescent_froglight[axis=y]")))
            low = min(p[1] for p in cells)
            for s in (-1, 1):
                if (x + s, low, z) in b.cells and not b.empty(x + s, low, z):
                    b.set(x + s, low - 1, z, "end_rod[facing=down]")
    m = w // 2
    b.fill(m, 0, 1, m, 0, d - 1, "smooth_quartz"), b.fill(m, 1, 1, m, 1, d - 1, "air", keep=True)
    for z in range(1, d):
        if b.get(m, 1, z).name in B.PLANTS:
            b.set(m, 1, z, "air")
    fenced(b, 0, 0, w, d), store(b, 1, 1, 1), surroundings(b, 2)


# ---------------------------------------------------------------------------
# harvest of tomorrow
# ---------------------------------------------------------------------------
CROPS = ("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]")


def ditch(b: Build, x: int, z: int, i: int, every: int = 5) -> bool:
    """Water in every fifth row keeps the fields wet."""
    if i % every == 2:
        b.set(x, 0, z, "water"), b.set(x, -1, z, "stone")
        return True
    return False


@kind("dome_farm", (*LAND, *NETHER, "end", "dripstone"))
def dome_farm(b: Build) -> None:
    """Round fields under a dome of glass, for places where nothing grows."""
    r = b.pick(6, 9, 13)
    a = b.rng.choice(("white_concrete", "iron_block", "light_gray_concrete"))
    sort = b.rng.sample(CROPS, 3)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z)
            if far > r + .3:
                continue
            for y in range(0, r + 1):
                d = math.sqrt(far * far + (y * 1.2) ** 2)
                if d <= r + .3:
                    b.set(x, y + 1, z, "air" if d < r - .7 else a if x == 0 or z == 0 or y == 0 else "glass")
            if far >= r - .7:
                b.set(x, 0, z, a)
            elif abs(x) < 1 or abs(z) < 1 or far < 1.5:
                b.set(x, 0, z, "smooth_stone")
            elif round(far) % 5 == 3:
                b.set(x, 0, z, "water"), b.set(x, -1, z, "stone")
            else:
                b.set(x, 0, z, "farmland[moisture=7]"), b.set(x, 1, z, sort[int(far) % 3])
    b.fill(0, 1, 0, 0, r - 2, 0, a), b.set(0, r - 2, 0, "sea_lantern") if r > 6 else b.set(0, 3, 0, "sea_lantern")
    for i in range(4):
        x, z = ((1, 0), (-1, 0), (0, 1), (0, -1))[i]
        q = round(r * .55)
        b.set(x * q, 1, z * q, a), b.set(x * q, 2, z * q, "sea_lantern")
    z = r                                  # a way in
    b.fill(-1, 1, z - 1, 1, 3, z + 1, a), b.fill(0, 1, z - 1, 0, 2, z + 1, "air"), b.door(0, 1, z, wood="birch"), b.set(0, 0, z + 1, a), b.fill(0, 1, z - 2, 0, 2, z - 2, "air")
    b.set(0, 2, round(r * .55), "air"), b.set(0, 1, round(r * .55), "air"), b.set(0, 0, round(r * .55), "sea_lantern")
    b.chest(1, 1, 0, "east", HOME), b.set(-1, 1, 0, "composter[level=6]")
    b.entry = (0, r + 2)
    surroundings(b, 2)


@kind("water_garden", (*LAND, "lush_caves", "end"))
def water_garden(b: Build) -> None:
    """Plants in racks of white pipes, fed by water and lamps."""
    n, rows, floors = b.pick(7, 11, 18), b.pick(2, 3, 5), b.pick(2, 3, 4)
    d = rows * 4
    b.fill(-1, 0, -1, n + 1, 0, d, "smooth_quartz")
    plants = ("potted_fern", "potted_red_tulip", "potted_blue_orchid", "potted_allium", "potted_azalea_bush", "potted_bamboo", "potted_white_tulip")
    for r in range(rows):
        z = r * 4 + 1
        for x in (0, n):
            b.fill(x, 1, z, x, floors * 3 + 1, z, "white_concrete")
        for k in range(floors):
            y = 1 + k * 3
            b.fill(0, y, z, n, y, z, "white_concrete")
            p = plants[(r * 2 + k) % len(plants)]
            for x in range(1, n):
                b.set(x, y + 1, z, p)
            b.fill(1, y + 2, z, n - 1, y + 2, z, "purple_stained_glass"), b.set(n // 2, y + 2, z, "pearlescent_froglight[axis=x]")
        b.fill(0, floors * 3 + 1, z, n, floors * 3 + 1, z, "white_concrete")
    x = n + 1                              # the tank
    b.fill(-1, 1, 0, -1, b.pick(3, 5, 7), 2, "light_blue_stained_glass"), b.set(-1, 1, 1, "sea_lantern"), b.fill(-1, b.pick(4, 6, 8), 0, -1, b.pick(4, 6, 8), 2, "white_concrete")
    b.fill(x, 1, 1, x, 1, d - 3, "light_blue_stained_glass"), b.barrel(x, 1, 0, "up", HOME), b.set(x, 1, d - 1, "lectern[facing=west]")
    b.entry = (n // 2, d + 1)
    surroundings(b, 2)


@kind("mars_farm", ("badlands", "desert", "mountains", "savanna", "end", "snowy", "basalt", "nether_wastes"))
def mars_farm(b: Build) -> None:
    """Long houses of glass between the rocks of a red world, with a pump and a rover."""
    n, many = b.pick(9, 13, 19), b.pick(1, 2, 3)
    a = b.rng.choice(("white", "orange", "light_gray"))
    for k in range(many):
        x0 = k * 8
        for z in range(0, n + 1):
            for x in range(-3, 4):
                for y in range(0, 5):
                    far = math.hypot(x, y - 1) if y else abs(x)
                    if far <= 3.3:
                        wall = far > 2.4 or z in (0, n) or y == 0
                        rib = z % 4 == 0
                        b.set(x0 + x, y, z, (a + "_concrete" if rib or y == 0 or z in (0, n) else "glass") if wall else "air")
            for x in (-2, -1, 1, 2):
                if 0 < z < n:
                    b.set(x0 + x, 0, z, "farmland[moisture=7]"), b.set(x0 + x, 1, z, CROPS[(k + (x > 0)) % 4])
            if 0 < z < n:
                b.set(x0, 0, z, "smooth_stone")
        b.set(x0, 1, 1, "water_cauldron[level=3]"), b.set(x0, 3, n // 2, "sea_lantern") if n // 2 % 4 == 0 else b.set(x0, 4, n // 2, "sea_lantern")
        b.fill(x0, 1, n, x0, 2, n, "air")
        for half, dy in (("lower", 0), ("upper", 1)):
            b.set(x0, 1 + dy, n, sign("iron_door", facing="north", half=half, hinge="left", open=True))
        if k:                              # tubes between
            for y in range(0, 4):
                for z in (2, 3, 4):
                    if y in (0, 3) or z in (2, 4):
                        b.fill(x0 - 5, y, z, x0 - 3, y, z, a + "_concrete" if y in (0, 3) else "glass")
            b.fill(x0 - 6, 1, 3, x0 - 2, 2, 3, "air")
    x = (many - 1) * 8 + 5                 # the pump
    b.fill(x, 1, 2, x + 1, 3, 3, a + "_concrete"), b.set(x, 4, 2, "iron_bars"), b.set(x, 5, 2, "red_stained_glass"), b.set(x + 1, 4, 3, "lightning_rod[facing=up]"), b.fill(x - 1, 1, 3, x - 1, 1, 3, "iron_block")
    b.barrel(x, 1, 5, "up", HOME), b.set(x + 1, 1, 5, "raw_iron_block")
    b.entry = (0, n + 1)
    surroundings(b, 2)


@kind("sprinkler_field", tuple(k for k in GREEN if k not in ("dark_forest", "pale_garden", "swamp")) + ("desert", "badlands"))
def sprinkler_field(b: Build) -> None:
    """A round field watered by a long arm on wheels."""
    r = b.pick(7, 10, 14)
    sort = b.rng.sample(CROPS, 3)
    turn = b.rng.uniform(.2, 1.3)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            d = math.hypot(x, z)
            if d <= r + .3:
                if round(d) % 4 == 3 and d < r - 1:
                    b.set(x, 0, z, "water"), b.set(x, -1, z, "stone")
                elif d < 1.6:
                    b.set(x, 0, z, "smooth_stone")
                else:
                    b.set(x, 0, z, "farmland[moisture=7]"), b.set(x, 1, z, sort[int((math.atan2(z, x) + 3.15) / 2.1) % 3])
    h = b.pick(4, 5, 6)
    b.fill(0, 1, 0, 0, h + 2, 0, "iron_block"), b.set(0, h + 3, 0, "sea_lantern")
    ends = (1, -1) if b.size == "large" else (1,)
    for s in ends:
        dx, dz = math.cos(turn) * s, math.sin(turn) * s
        line(b, (0, h, 0), (dx * (r - 1), h, dz * (r - 1)), "light_gray_concrete"), line(b, (0, h + 2, 0), (dx * r * .5, h, dz * r * .5), "iron_bars")
        for t in range(3, r - 1, 3):
            x, z = round(dx * t), round(dz * t)
            if t % 6 == 0 or t >= r - 3:   # legs with wheels
                b.fill(x, 1, z, x, h - 1, z, "iron_block"), b.set(x, 1, z, "black_concrete"), b.set(x, 0, z, "coarse_dirt")
            else:
                b.set(x, h - 1, z, "chain[axis=y]"), b.set(x, h - 2, z, "light_blue_stained_glass_pane")
    x = r + 1                              # a shed with the pump
    b.fill(x - 1, 0, -1, x + 1, 0, 1, "smooth_stone"), b.fill(x, 1, -1, x + 1, 2, 0, "green_concrete"), b.set(x, 2, 1, "lever[face=wall,facing=south,powered=false]"), b.barrel(x + 1, 1, 1, "up", HOME)
    b.entry = None
    surroundings(b, 1)


@kind("farm_robot", tuple(k for k in GREEN if k not in ("dark_forest", "pale_garden", "swamp")) + ("mountains", "desert"))
def farm_robot(b: Build) -> None:
    """A robot on wheels that sows, waters and picks by itself."""
    from .mould import Mould
    f = Mould(b, .75, 1, 1.35)
    w, d = b.pick((6, 8), (9, 11), (13, 14))
    a = b.rng.choice(("lime", "orange", "yellow", "light_blue"))
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if ditch(b, x, z, x + 50, 6):
                continue
            b.set(x, 0, z, "farmland[moisture=7]"), b.set(x, 1, z, CROPS[(x + 50) // 6 % 4] if z > 0 or abs(x) > f.at(5, 0, 0)[0] else "air")
    y = 5
    for x in (-5, 5):
        for z in (-3, 3):
            f.wheel(x, 1.6, z, 1.6, "black_concrete", "", "iron_block"), f.box(x, 3, z, x, y, z, "iron_block")
    f.box(-5, y, -4, 5, y + 1, 4, "white_concrete"), f.box(-3, y + 2, -4, 3, y + 5, 2, a + "_concrete"), f.box(-2, y + 3, 2, 2, y + 4, 2, "polished_blackstone"), f.dot(1, y + 4, 2, "sea_lantern", twin=True), f.dot(0, y + 6, -1, "iron_bars"), f.dot(0, y + 7, -1, "redstone_block")
    f.box(-3, y + 6, -4, 3, y + 6, -2, "daylight_detector[inverted=false,power=0]")
    f.bar(4, y + 1, 4, 5, y + 2, 7, "iron_block", twin=True), f.bar(5, y + 2, 7, 4, 2, 8, "iron_block", twin=True), f.dot(4, 2, 9, a + "_concrete", twin=True)
    f.box(-4, y + 2, -4, -4, y + 3, 0, "hay_block[axis=y]"), f.barrel(4, y + 2, -2, HOME)
    b.entry = None
    surroundings(b, 1)


@kind("seed_vault", ("snowy", "mountains", "taiga", "ice_caves", "plains", "badlands", "dripstone", "desert"))
def seed_vault(b: Build) -> None:
    """A wedge of concrete in a hill; behind it lie seeds of every plant for a bad day."""
    w, n, h = b.pick(2, 3, 4), b.pick(10, 15, 22), b.pick(5, 7, 9)
    st = b.style
    cover = st.ground if st.ground not in B.FALLING else st.under if st.under not in B.FALLING else "stone"
    under = st.under if st.under not in B.FALLING else "stone"
    for x in range(-w - 4, w + 5):         # the hill
        for z in range(0, n + 1):
            top = round((h + 1) * min(1, (1 - ((abs(x) - w) / 5 if abs(x) > w else 0)) * 1.2) * min(1, .5 + z / n) * (1 if z < n - 3 else .8))
            for y in range(0, top + 1):
                b.set(x, y, z, cover if y == top else under)
    b.fill(-w, 0, 1, w, h - 2, n + 1, "light_gray_concrete"), b.fill(-w + 1, 1, 2, w - 1, h - 3, n, "air"), b.fill(-w + 1, 0, 2, w - 1, 0, n + 1, "smooth_stone")
    b.fill(-1, 0, n + 1, 1, h + 2, n + 3, "light_gray_concrete"), b.fill(0, h - 1, n + 3, 0, h + 1, n + 3, "light_blue_stained_glass"), b.fill(0, h - 1, n + 2, 0, h + 1, n + 2, "sea_lantern")
    b.fill(0, 1, n + 1, 0, 2, n + 3, "air")
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(0, 1 + dy, n + 2, sign("iron_door", facing="north", half=half, hinge="left", open=False))
    b.set(1, 2, n + 3, "light_gray_concrete"), b.set(1, 2, n + 4, "stone_button[face=wall,facing=south,powered=false]"), b.set(1, 2, n + 1, "light_gray_concrete"), b.set(1, 2, n, "stone_button[face=wall,facing=north,powered=false]") if w > 1 else None
    b.set(1, 2, n + 2, "light_gray_concrete")
    sorts = ("hay_block[axis=y]", "pumpkin", "melon", "dried_kelp_block", "moss_block", "barrel[facing=east]", "nether_wart_block", "composter[level=6]")
    for z in range(3, n - 1):
        for s in (-1, 1):
            if z % 3 and w > 1:
                x = s * (w - 1)
                b.set(x, 1, z, sorts[(z // 3 + (s > 0) * 4) % 8]), b.set(x, 2, z, "barrel[facing=%s]" % ("east" if s < 0 else "west"))
                if h > 6:
                    b.set(x, 3, z, sorts[(z // 3 + 2 + (s > 0) * 3) % 8])
        b.set(0, h - 2, z, "sea_lantern") if z % 4 == 0 else None
    b.fill(0, 1, 2, 0, 2, n, "air"), b.chest(0, 1, 2, "south", "village/village_snowy_house"), b.barrel(-w + 1, 2, 4, "east", HOME)
    b.entry = (0, n + 5)
    surroundings(b, 2)


@kind("grain_silo", tuple(k for k in GREEN if k not in ("dark_forest", "pale_garden", "swamp", "jungle")) + ("desert", "badlands", "mountains"))
def grain_silo(b: Build) -> None:
    """Steel silos with a ladder, a lift for the grain and a lorry's place."""
    many, r, h = b.pick(1, 2, 3), b.pick(2, 3, 3), b.pick(8, 12, 19)
    gap = 2 * r + 3
    a = b.rng.choice(("light_gray_concrete", "white_concrete", "iron_block"))
    c = b.rng.choice(("red", "green", "blue")) + "_concrete"
    w = (many - 1) * gap
    b.fill(-r - 1, 0, -r - 1, w + r + 1, 0, r + 5, "smooth_stone")
    for i in range(many):
        x = i * gap
        top = h - i * 2
        b.disc(x, 0, r, 1, top, a, inner=r - .9), b.disc(x, 0, r - 1, 1, round(top * .7), "hay_block[axis=y]"), b.disc(x, 0, r - 1, round(top * .7) + 1, top, "air")
        for y in range(3, top, 4):
            b.disc(x, 0, r, y, y, c if y > top - 5 else "smooth_stone", inner=r - .9)
        for k in range(r + 1):
            b.disc(x, 0, r - k, top + 1 + k, top + 1 + k, c)
        for y in range(1, top + 1):
            b.set(x, y, r + 1, "ladder[facing=south]")
        b.set(x + r + 1, 1, 0, "composter[level=7]") if i == many - 1 else None
        if i:
            b.fill(x - gap, h - 2 * i + 1, 0, x, h - 2 * i + 1, 0, "iron_block", keep=True)
    x = w + r + 1                          # the lift
    line(b, (x, 1, r + 4), (w, h - (many - 1) * 2 + r + 1, 1), "iron_block"), b.fill(x - 1, 1, r + 4, x, 1, r + 5, "hopper[facing=down,enabled=true]"), b.fill(x, 0, r + 4, x, 0, r + 4, "iron_block")
    b.barrel(-r - 1, 1, r + 4, "up", HOME), b.set(-r, 1, r + 4, "hay_block[axis=x]"), b.set(-r - 1, 1, r + 5, "hay_block[axis=z]")
    b.entry = None
    surroundings(b, 2)
