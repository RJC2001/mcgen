"""More fields and gardens."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .crops import HOME, fenced, plot, store
from .kinds import kind
from .parts import furnish, hip, house, surroundings
from .shapes import blob, line, sign, waves

_MEADOW = ("plains", "forest", "birch_forest", "cherry", "savanna", "taiga", "mountains")


def scarecrow(b: Build, x, y, z) -> None:
    b.fill(x, y, z, x, y + 1, z, b.fence()), b.set(x, y + 2, z, "hay_block[axis=y]"), b.set(x, y + 3, z, b.rng.choice(("carved_pumpkin[facing=south]", "jack_o_lantern[facing=south]")))
    for s in (-1, 1):
        b.set(x + s, y + 2, z, b.fence())


@kind("hay_field", _MEADOW + ("swamp", "jungle"))
def hay_field(b: Build) -> None:
    """A mown field with round bales, stacks and a scarecrow."""
    st = b.style
    w, d = b.pick((11, 9), (17, 13), (25, 21))
    f = waves(b, 6)
    for x in range(w + 1):
        for z in range(d + 1):
            tall = f(x, z) > .62 and 1 < x < w - 1 and 1 < z < d - 1
            if x in (0, w) or z in (0, d) or not tall:
                b.set(x, 0, z, "coarse_dirt" if x % 3 == 0 else st.ground), b.set(x, 1, z, "short_grass") if b.chance(.12) and st.ground in B.SOIL else None
            else:
                b.set(x, 0, z, "farmland[moisture=7]"), b.set(x, 1, z, "wheat[age=7]")
    done: list = []
    for _ in range(300):
        x, z = b.rng.randint(3, w - 3), b.rng.randint(3, d - 3)
        if len(done) >= b.pick(3, 6, 12):
            break
        if any(math.hypot(x - a, z - c) < 5 for a, c in done):
            continue
        done.append((x, z))
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                b.set(x + dx, 0, z + dz, st.ground), b.set(x + dx, 1, z + dz, "air")
        what = len(done) % 3
        if what == 1:                      # a round bale lies on its side
            for dx in range(-1, 2):
                for y in range(1, 4):
                    for dz in (0, 1):
                        if b.pick(0, 1, 1) or not (dx and y != 2):
                            b.set(x + dx, y, z + dz, "hay_block[axis=z]")
        elif what == 2:                    # a stack around a pole
            for y in range(1, b.pick(3, 5, 6)):
                q = max(0, (2 if y < 3 else 1) - (y == b.pick(2, 4, 5)))
                b.disc(x, z, q, y, y, "hay_block[axis=y]")
            b.set(x, b.pick(3, 5, 6), z, b.fence())
        else:
            scarecrow(b, x, 1, z)
    fenced(b, 0, 0, w, d)
    store(b, 1, 1, 1)
    surroundings(b, 2)


@kind("flower_field", _MEADOW + ("jungle", "lush_caves"))
def flower_field(b: Build) -> None:
    """Strips of tulips, lavender or sunflowers beside ditches, with a small hut."""
    st = b.style
    w, d = b.pick((11, 10), (17, 15), (27, 23))
    sorts = {"tulips": ("red_tulip", "orange_tulip", "white_tulip", "pink_tulip"), "lavender": ("allium", "allium", "cornflower"),
             "meadow": ("poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet"), "tall": ("sunflower", "lilac", "peony", "rose_bush")}
    rows = sorts[b.rng.choice(list(sorts))]
    earth = st.ground if st.ground in B.SOIL else "grass_block"
    slant = b.rng.choice((0, 0, .35))
    for x in range(w + 1):
        for z in range(d + 1):
            b.set(x, 0, z, earth)
            i = int((x + z * slant) // 3)
            if x in (0, w) or z in (0, d):
                b.set(x, 0, z, "dirt_path")
            elif int(x + z * slant) % 3 == 2:
                b.set(x, 0, z, "coarse_dirt" if slant or i % 2 or z in (1, d - 1) else "water")
            else:
                name = rows[i % len(rows)]
                if rows == sorts["tall"]:
                    b.set(x, 1, z, sign(name, half="lower")), b.set(x, 2, z, sign(name, half="upper"))
                else:
                    b.set(x, 1, z, name)
    m = d // 2                             # a walk across
    b.fill(0, 1, m, w, 2, m, "air"), b.fill(0, 0, m, w, 0, m, "dirt_path")
    x0, z0 = w - b.pick(4, 5, 6), 1
    q = b.pick(3, 4, 5)
    b.fill(x0, 1, z0, x0 + q, 4, z0 + q, "air"), b.fill(x0, 0, z0, x0 + q, 0, z0 + q, B.full(st.floor))
    for x in (x0, x0 + q):
        for z in (z0, z0 + q):
            b.fill(x, 1, z, x, 3, z, b.post())
    hip(b, x0, z0, x0 + q, z0 + q, 4, st.roof, st.trim)
    b.chest(x0 + 1, 1, z0 + 1, "south", HOME), b.set(x0 + 2, 1, z0 + 1, "crafting_table"), b.lamp(x0 + q // 2, 3, z0 + q // 2, hanging=True)
    b.set(x0 + 1, 1, z0 + q - 1, "composter[level=4]"), b.set(2, 1, m, "bee_nest[facing=south,honey_level=3]")
    b.entry = (w // 2, d + 1)
    surroundings(b, 1)


@kind("rice_paddies", ("jungle", "swamp", "mangrove", "cherry", "plains", "mountains", "lush_caves"))
def rice_paddies(b: Build) -> None:
    """Flooded beds one above another."""
    st = b.style
    r, steps = b.pick(7, 10, 14), b.pick(2, 3, 5)
    f = waves(b, 9)
    tall = {}
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r + .16 * (f(x, z) - .5)
            if far <= .98:
                tall[x, z] = min(steps, int((steps + .99) * max(0, min(1, (-z / r + 1.05) / 2 + .35 * (f(z, x) - .5)))) + 1)
    for (x, z), y in tall.items():
        b.fill(x, 0, z, x, y, z, st.under if st.under not in B.FALLING else "dirt")
        near = [tall.get((x + dx, z + dz), 0) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        if min(near) >= y and not (x % 6 == 0 and max(near) == y):
            b.set(x, y, z, "water"), b.set(x, y - 1, z, "mud")
            if b.chance(.6):
                b.set(x, y, z, "seagrass")
            elif b.chance(.12):
                b.set(x, y + 1, z, "lily_pad")
        else:
            b.set(x, y, z, st.ground if st.ground in B.SOIL else "grass_block"), b.set(x, y + 1, z, "short_grass") if b.chance(.08) else None
    spots = [p for p, y in tall.items() if y == steps and all((p[0] + dx, p[1] + dz) in tall for dx in range(-2, 3) for dz in range(-2, 3))]
    if spots:                              # a shelter at the top
        x, z = b.rng.choice(spots)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                b.fill(x + dx, 0, z + dz, x + dx, steps, z + dz, "packed_mud"), b.fill(x + dx, steps + 1, z + dz, x + dx, steps + 4, z + dz, "air")
        for dx in (-1, 1):
            for dz in (-1, 1):
                b.fill(x + dx, steps + 1, z + dz, x + dx, steps + 2, z + dz, "bamboo_fence")
        hip(b, x - 1, z - 1, x + 1, z + 1, steps + 3, "bamboo", "spruce"), b.chest(x, steps + 1, z, "south", HOME), b.set(x, steps + 2, z, "air")
    b.entry = None
    surroundings(b, 1)


@kind("tea_garden", ("cherry", "jungle", "mountains", "birch_forest", "forest", "lush_caves"))
def tea_garden(b: Build) -> None:
    """Rounded rows of tea bushes and a house for drying."""
    st = b.style
    w, d = b.pick((11, 9), (17, 14), (25, 21))
    leaf = b.rng.choice(("azalea_leaves", "jungle_leaves", "oak_leaves"))
    f = waves(b, 8)
    hut = b.pick(5, 6, 8)
    for x in range(w + 1):
        for z in range(d + 1):
            b.set(x, 0, z, "podzol" if (z + round(2 * f(x, 3))) % 3 == 0 else "grass_block")
            if (z + round(2 * f(x, 3))) % 3 and 0 < x < w and 0 < z < d and not (x > w - hut - 2 and z < hut + 2) and x % 9 != 4:
                b.set(x, 1, z, "flowering_azalea_leaves" if b.chance(.07) else leaf)
    if b.size == "small":
        store(b, w - 2, 1, 2)
        for x in (w - 4, w - 1):
            b.fill(x, 1, 1, x, 2, 1, b.fence()), b.fill(x, 1, 4, x, 2, 4, b.fence())
        b.fill(w - 5, 3, 0, w, 3, 5, b.slab(st.roof))
    else:
        rooms = house(b, w - hut + 1, 1, w - 1, hut - 1, 1, 3, "hip", lift=1)
        furnish(rooms[0], ["lamp", f"chest:{HOME}", f"barrel:{HOME}", "table", "cauldron", "shelf", "plant"])
    for x, z in ((0, 0), (0, d), (w, d)):
        b.set(x, 1, z, b.fence()), b.lamp(x, 2, z)
    for i in range(b.pick(1, 2, 4)):       # baskets
        b.set(4 + 9 * (i % 2), 1, 3 + i * 3, "composter[level=7]") if 4 + 9 * (i % 2) < w and 3 + i * 3 < d else None
    b.entry = (4, d + 1)
    surroundings(b, 2, trees=1)


@kind("herb_garden", _MEADOW + ("swamp", "dark_forest", "lush_caves", "pale_garden", "mushroom"))
def herb_garden(b: Build) -> None:
    """Raised beds around a well, each with other herbs."""
    st = b.style
    r = b.pick(6, 9, 13)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            b.set(x, 0, z, "gravel" if b.chance(.7) else "coarse_dirt")
    herbs = ["fern", "short_grass", "allium", "lily_of_the_valley", "azure_bluet", "beetroots[age=3]", "carrots[age=7]", "potatoes[age=7]", "sweet_berry_bush[age=3]",
             "red_mushroom", "brown_mushroom", "blue_orchid", "torchflower", "wither_rose", "cornflower", "nether_wart[age=3]", "oxeye_daisy", "azalea"]
    b.rng.shuffle(herbs)
    frame, k = b.beam("x"), 0
    size = 3
    for x0 in range(-r + 1, r - size + 1, size + 2):
        for z0 in range(-r + 1, r - size + 1, size + 2):
            if abs(x0 + 1) <= 2 and abs(z0 + 1) <= 2:
                continue
            herb = herbs[k % len(herbs)]
            k += 1
            soil = "soul_sand" if herb.startswith("nether") else "farmland[moisture=7]" if "[age=7]" in herb or herb.startswith(("beet", "torch")) else "podzol"
            for x in range(x0, x0 + size + 1):
                for z in range(z0, z0 + size + 1):
                    if x in (x0, x0 + size) or z in (z0, z0 + size):
                        b.set(x, 1, z, frame)
                    else:
                        b.set(x, 1, z, soil), b.set(x, 2, z, herb)
            if k % 4 == 0:
                b.set(x0, 2, z0, b.fence()), b.lamp(x0, 3, z0)
    b.fill(-2, 1, -2, 2, 3, 2, "air"), b.ring(-1, -1, 1, 1, 1, 1, B.full(st.base)), b.set(0, 1, 0, "water"), b.set(0, 0, 0, B.full(st.base))
    for s in (-1, 1):
        b.fill(s, 2, 0, s, 3, 0, b.fence()), b.set(s * 2, 1, 2, "water_cauldron[level=3]")
    b.fill(-1, 4, -1, 1, 4, 1, b.slab(st.roof)), b.set(2, 1, -2, "brewing_stand"), b.chest(-2, 1, -2, "south", HOME)
    b.fill(0, 1, r - 2, 0, 3, r, "air"), b.fill(0, 1, 3, 0, 3, r, "air")
    fenced(b, -r - 1, -r - 1, r + 1, r + 1)
    surroundings(b, 1)


@kind("giant_vegetables", _MEADOW + ("jungle", "mushroom", "swamp", "dark_forest"))
def giant_vegetables(b: Build) -> None:
    """Carrots, beets, radishes and cabbages as big as a hut."""
    n = b.pick(1, 2, 3)
    step = b.pick(7, 9, 9)
    q = b.pick(2, 2.8, 3)
    b.fill(-step // 2, 0, -step // 2, step * n - step // 2, 0, step * n - step // 2, "coarse_dirt")
    names = ["carrot", "beet", "cabbage", "onion", "corn", "pumpkin", "radish", "leek", "tomato"]
    b.rng.shuffle(names)
    for i in range(n * n):
        x, z, what = i % n * step, i // n * step, names[i]
        green = "lime_concrete"
        if what in ("carrot", "beet", "radish", "onion"):
            c = {"carrot": "orange_concrete", "beet": "magenta_terracotta", "radish": "red_concrete", "onion": "yellow_terracotta"}[what]
            for y in range(0, round(q * 1.6) + 1):
                w = q * math.sqrt(max(0, 1 - (y / (q * 1.6 + .6)) ** 2))
                b.disc(x, z, w, y, y, "white_concrete" if what == "radish" and y < 1 else "terracotta" if what == "carrot" and y % 3 == 1 and b.chance(.4) else c)
            top = round(q * 1.6)
            for k in range(5):
                a = k * 6.283 / 5 + .3
                line(b, (x, top, z), (x + math.cos(a) * q * .7, top + q * 1.7 - k % 2, z + math.sin(a) * q * .7), "green_concrete" if k % 2 else green)
        elif what == "cabbage":
            blob(b, x, q * .8, z, q, q, q, (("lime_terracotta", 3), ("green_concrete", 1), ("lime_concrete", 1)))
            for k in range(6):
                a = k * 6.283 / 6
                line(b, (x + math.cos(a) * q, 0, z + math.sin(a) * q), (x + math.cos(a) * (q + 1), q * .8, z + math.sin(a) * (q + 1)), "green_terracotta")
        elif what == "corn":
            h = b.pick(7, 10, 12)
            b.fill(x, 0, z, x, h, z, green)
            for y in range(h // 2, h):
                b.disc(x, z, 1 if y < h - 1 else 0, y, y, "yellow_concrete" if y % 2 else "yellow_terracotta")
            for s in (-1, 1):
                line(b, (x, 1, z), (x + s * 3, h // 2 + 1, z), "green_concrete"), line(b, (x, 2, z), (x, h // 2, z + s * 3), "green_concrete")
        elif what == "leek":
            h = b.pick(6, 8, 10)
            b.disc(x, z, 1, 0, h // 2, "white_concrete"), b.disc(x, z, 1, h // 2 + 1, h - 2, green)
            for k in range(4):
                a = k * 1.57
                line(b, (x, h - 2, z), (x + math.cos(a) * 3, h + 1, z + math.sin(a) * 3), "green_concrete")
        elif what == "tomato":
            blob(b, x, q * .8, z, q, q * .85, q, "red_concrete"), b.disc(x, z, 1, round(q * 1.65), round(q * 1.65), "green_concrete"), b.set(x, round(q * 1.65) + 1, z, "green_terracotta")
        else:
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    for y in range(0, 7):
                        if math.hypot(dx, dz, (y - q * .8) * 1.1) <= q + .3:
                            b.set(x + dx, y, z + dz, "orange_terracotta" if round(math.atan2(dz, dx) * 2.5) % 2 else "orange_concrete")
            b.fill(x, round(q * 1.8), z, x, round(q * 1.8) + 1, z, b.post())
        for s in (-1, 1):
            b.set(x + s * (step // 2 - 1), 1, z + step // 2 - 1, "composter[level=8]" if s > 0 else "hay_block[axis=y]") if b.chance(.5) else None
    b.entry = None
    e = step * n - step // 2
    store(b, e - 1, 1, e)
    surroundings(b, 2)


@kind("glow_berries", ("lush_caves", "jungle", "forest", "mangrove", "dripstone", "birch_forest", "dark_forest"))
def glow_berries(b: Build) -> None:
    """Pergolas from which glowing vines hang."""
    n, w = b.pick(7, 12, 21), b.pick(3, 4, 4)
    lanes, h = b.pick(1, 2, 3), 5
    for k in range(lanes):
        z0 = k * (w + 4)
        for x in range(0, n + 1):
            for z in range(z0 - 1, z0 + w + 2):
                b.set(x, 0, z, "moss_block" if b.chance(.6) else "rooted_dirt" if z in (z0 - 1, z0 + w + 1) else "gravel")
        for x in range(0, n + 1, b.pick(7, 6, 7)):
            for z in (z0, z0 + w):
                b.fill(x, 1, z, x, h - 1, z, b.post())
            b.fill(x, h, z0 - 1, x, h, z0 + w + 1, b.post("z"))
        for z in range(z0, z0 + w + 1):
            for x in range(0, n + 1):
                if b.empty(x, h, z) and (z in (z0, z0 + w) or (x + z) % 2 == 0):
                    b.set(x, h, z, b.beam("x"))
                    if b.chance(.75) and b.empty(x, h - 1, z):
                        low = b.rng.randint(1, 3) if z not in (z0 + w // 2,) else 1
                        for i in range(low):
                            b.set(x, h - 1 - i, z, sign("cave_vines" if i == low - 1 else "cave_vines_plant", berries=b.chance(.6), **({"age": 5} if i == low - 1 else {})))
        b.set(n // 2, 1, z0 - 1, "azalea"), b.barrel(1, 1, z0 + 1, "up", HOME), b.set(1, 1, z0 + w - 1, "composter[level=5]")
    b.entry = None
    surroundings(b, 2)


@kind("chorus_farm", ("end",))
def chorus_farm(b: Build) -> None:
    """Chorus plants between walls of end stone."""
    n = b.pick(2, 3, 5)
    w = n * 6
    plot(b, w, w)
    for x in range(1, w):
        for z in range(1, w):
            path_ = x % 6 == 0 or z % 6 == 0
            b.set(x, 0, z, "purpur_block" if path_ else "end_stone")
    for i in range(n):
        for j in range(n):
            x, z = i * 6 + 3, j * 6 + 3
            if (i + j) % 3 == 2:
                b.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, "end_stone_brick_slab"), b.set(x, 1, z, "end_stone_bricks"), b.set(x, 2, z, "end_rod[facing=up]")
                continue
            h = b.rng.randint(3, b.pick(5, 7, 10))
            b.fill(x, 1, z, x, h, z, "chorus_plant")       # it only holds when it branches at its top
            for dx, _, dz in b.rng.sample(list(B.SIDES.values()), b.rng.randint(0, 4)):
                up = b.rng.randint(0, 2)
                b.fill(x + dx, h, z + dz, x + dx, h + up, z + dz, "chorus_plant"), b.set(x + dx, h + up + 1, z + dz, "chorus_flower[age=5]")
            if b.empty(x + 1, h, z) and b.empty(x - 1, h, z) and b.empty(x, h, z + 1) and b.empty(x, h, z - 1):
                b.set(x, h + 1, z, "chorus_flower[age=5]")
    store(b, 1, 1, 6), b.set(5, 1, 6, "shulker_box[facing=up]")
    b.entry = (6 * (n // 2), w + 1)
    b.set(b.entry[0], 0, w, "purpur_block")
    surroundings(b, 2)
