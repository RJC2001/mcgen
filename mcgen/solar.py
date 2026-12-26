"""A green tomorrow: houses that grow and engines that need only sun and wind."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .modern import block
from .parts import Room, furnish, plant, surroundings
from .shapes import blob, dress, line, pool, round_cells

GREEN = ("plains", "forest", "birch_forest", "cherry", "taiga", "jungle", "savanna", "swamp", "beach", "mangrove", "dark_forest")
HOME = "village/village_plains_house"


def bright(b: Build) -> str:
    """White walls, warm wood and plenty of glass; tells the leaves of the place."""
    st = b.style
    leaf = B.leaves(st.tree[0]) if st.tree[0] in B.WOODS else "oak_leaves"
    dress(b, wall="white_concrete", base="smooth_quartz", trim="smooth_quartz", roof="smooth_quartz", stone="smooth_quartz", accent=st.floor, dye="lime", dye2="yellow",
          glass="glass_pane", flat=True, light="lantern", path="smooth_stone")
    return leaf


def shrub(b: Build, x, y, z, leaf: str, high: int = 3) -> None:
    """A small tree in its own soil."""
    b.set(x, y - 1, z, "rooted_dirt"), b.fill(x, y, z, x, y + high - 1, z, b.post("y", b.style.tree[0] if b.style.tree[0] in B.WOODS else "oak"))
    blob(b, x, y + high, z, 1.4, 1, 1.4, leaf, keep=True)


def hang(b: Build, x, y, z, leaf: str, n: int) -> None:
    """Greenery that hangs over an edge."""
    for i in range(n):
        if b.empty(x, y - i, z):
            b.set(x, y - i, z, leaf)
        else:
            break


@kind("vertical_forest", GREEN)
def vertical_forest(b: Build) -> None:
    """A tower with a tree on every balcony."""
    leaf = bright(b)
    r, floors = b.pick((3, 3), (4, 5), (5, 6))
    wood = B.full(b.style.floor)
    rooms = block(b, -r, -r, r, r, floors, 3, "curtain", wall="white_concrete")
    for i, room in enumerate(rooms):
        room.keep(0, r - 1), room.keep(0, r - 2)
        furnish(room, ["lamp", "bed", "chest:" + HOME, "plant", "bookshelf", "crafting_table", "plant", "smoker"][:b.pick(5, 6, 8)])
        if not i:
            continue
        y, turn = i * 4, i % 4
        for side in (turn, (turn + 2) % 4):                    # balconies change sides from floor to floor
            way = ("south", "west", "north", "east")[side]
            dx, _, dz = B.SIDES[way]
            for s in range(-r, r + 1):
                for out in (1, 2):
                    x, z = dx * (r + out) + abs(dz) * s, dz * (r + out) + abs(dx) * s
                    b.set(x, y, z, "smooth_quartz")
                x, z = dx * (r + 2) + abs(dz) * s, dz * (r + 2) + abs(dx) * s
                b.set(x, y + 1, z, leaf if s % 3 else "glass_pane"), hang(b, x + dx, y, z + dz, leaf, 1 + (s * 7 + i) % 3) if s % 2 else None
            for s in (-r + 1, r - 1):
                x, z = dx * (r + 1) + abs(dz) * s, dz * (r + 1) + abs(dx) * s
                shrub(b, x, y + 1, z, leaf, 2)
            b.fill(dx * r, y + 1, dz * r, dx * r, y + 2, dz * r, "air")
            room.keep(dx * (r - 1), dz * (r - 1))
    top = b.top
    b.fill(-r + 1, top, -r + 1, r - 1, top, r - 1, "moss_block")
    for x, z in ((-r + 2, -r + 2), (r - 2, r - 2)):
        shrub(b, x, top + 1, z, leaf, 3)
    for x in range(-r + 1, r):
        b.set(x, top + 1, 0, "daylight_detector") if b.empty(x, top + 1, 0) else None
    b.entry = (0, r + 1)
    surroundings(b, 3, trees=2)


@kind("solar_house", GREEN)
def solar_house(b: Build) -> None:
    leaf = bright(b)
    st = b.style
    w, d = b.pick((8, 7), (12, 9), (17, 11))
    wood = B.full(st.floor)
    b.fill(0, 0, 0, w, 0, d, "smooth_quartz"), b.fill(1, 0, 1, w - 1, 0, d - 1, wood), b.fill(0, 1, 0, w, 10, d, "air")
    for x in range(0, w + 1):              # one sloping roof: garden behind, panels in front
        for z in range(0, d + 1):
            h = 4 + round((d - z) * .45)
            wall = x in (0, w) or z in (0, d)
            for y in range(1, h):
                if wall:
                    open_ = z == d and x % 4 and y < h or z == 0 and 1 < y < 4 and x % 4
                    b.set(x, y, z, "glass" if open_ else "white_concrete" if x % 4 or z not in (0, d) else B.stripped(st.post) + "[axis=y]")
            b.set(x, h, z, "smooth_quartz" if wall else wood)
            if 0 < x < w and 0 < z < d:
                if z > d * .45:
                    b.set(x, h + 1, z, "daylight_detector")
                else:
                    b.set(x, h, z, "moss_block"), b.set(x, h + 1, z, b.rng.choice(("short_grass", "fern", "dandelion", "azalea", "air", "moss_carpet")))
    m = w // 2
    b.fill(m - 1, 1, d, m + 1, 3, d, "white_concrete"), b.door(m, 1, d)
    room = Room(b, 1, 1, w - 1, d - 1, 1, 3)
    room.keep(m, d - 1, 1)
    furnish(room, ["bed", "chest:" + HOME, "crafting_table", "smoker", "table", "bookshelf", "plant", "composter[level=5]", "tank", "bed", "plant", "chest:" + HOME][:b.pick(8, 10, 12)])
    for x in range(2, w - 1, 4):
        b.set(x, 4 + round((d - d // 2) * .45), d // 2, "ochre_froglight[axis=y]")
    x0 = w + 2                             # beds and a rain barrel
    for z in range(1, d, 3):
        b.fill(x0, 0, z, x0 + 4, 0, z + 1, "farmland[moisture=7]"), b.set(x0 + 2, 0, z, "water"), b.set(x0 + 2, -1, z, "dirt")
        crop = b.rng.choice(("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]"))
        for x in range(x0, x0 + 5):
            for zz in (z, z + 1):
                if b.get(x, 0, zz).name == "farmland":
                    b.set(x, 1, zz, crop)
    b.set(w + 1, 0, 0, "smooth_quartz"), b.set(w + 1, 1, 0, "water_cauldron[level=3]"), b.set(-1, 0, d // 2, "smooth_quartz"), b.set(-1, 1, d // 2, "composter[level=7]")
    b.entry = (m, d + 1)
    surroundings(b, 3, trees=2)


@kind("hanging_gardens", GREEN)
def hanging_gardens(b: Build) -> None:
    """Terraces on arches with water falling from one to the next."""
    leaf = bright(b)
    st = b.style
    n, w0, deep = b.pick((3, 7, 4), (4, 11, 4), (5, 14, 4))
    for i in range(n):                     # the highest is at the back
        y, z1 = (n - i) * 4, i * deep
        w = w0 - (n - 1 - i)
        b.fill(-w, y, z1 - deep, w, y, z1 - 1, "smooth_quartz"), b.fill(-w + 1, y, z1 - deep, w - 1, y, z1 - 2, "moss_block")
        b.fill(-w, y + 1, z1 - 1, w, y + 1, z1 - 1, leaf)
        for x in range(-w, w + 1):
            if (x + w) % 4 == 0 or x == w:
                b.fill(x, 0, z1 - 1, x, y - 1, z1 - 1, "quartz_pillar[axis=y]")
            elif (x + w) % 4 in (1, 3) and (x + w + 1) // 4 * 4 - w <= w:
                b.set(x, y - 1, z1 - 1, b.stair("smooth_quartz", "west" if (x + w) % 4 == 1 else "east", "top"))
            if x % 3 and b.chance(.7):
                hang(b, x, y, z1, leaf, b.rng.randint(1, 3))
        b.fill(-w, 0, z1 - deep, w, 0, z1 - 1, [("smooth_stone", 2), ("moss_block", 1)])
        for x in range(-w + 1, w):
            for z in range(z1 - deep, z1 - 1):
                if abs(x) > 1 and b.empty(x, y + 1, z) and b.chance(.35):
                    plant(b, x, y + 1, z, b.rng.choice(("azalea", "flowering_azalea", "short_grass", "allium", "cornflower", "poppy", "fern", "oxeye_daisy")))
        for x in (-w + 2, w - 2):
            if (i + (x > 0)) % 2 or b.size == "large":
                b.set(x, y + 1, z1 - 3, "air"), shrub(b, x, y + 1, z1 - 3, leaf, 3)
    b.fill(-w0 + n - 1, 0, -deep, w0 - n + 1, n * 4 - 1, -deep, "white_concrete")
    for i in range(n):                     # the water runs down in glass
        y, z1 = (n - i) * 4, i * deep
        b.fill(-1, y, z1 - deep, 1, y, z1 - 1, "smooth_quartz"), b.fill(0, y, z1 - deep + (0 if i else 1), 0, y, z1 - 2, "light_blue_stained_glass")
        b.set(0, y + 1, z1 - 1, "smooth_quartz"), b.fill(0, y - 3, z1 - 1, 0, y, z1 - 1, "light_blue_stained_glass"), b.set(0, y + 1, z1 - 1, "light_blue_carpet")
    z = (n - 1) * deep + 2
    pool(b, round_cells(b.pick(1.5, 2, 3), 0, None, 0, z + 1), 0, "water", "smooth_quartz")
    for y in range(1, n * 4 + 1):          # up at the back
        b.set(2, y, -deep - 1, "ladder[facing=north]"), b.set(2, y, -deep, "white_concrete") if y < n * 4 else None
    b.set(2, n * 4, -deep, "smooth_quartz")
    b.chest(-2, 1, -1, "south", HOME), b.set(-3, 1, -1, "composter[level=4]"), b.set(3, 1, -1, "crafting_table")
    b.entry = None
    surroundings(b, 2, trees=1)


@kind("algae_tanks", GREEN)
def algae_tanks(b: Build) -> None:
    """Tall jars where something green makes light and fuel."""
    bright(b)
    n, h, r = b.pick((2, 7, 1.6), (4, 9, 2.2), (5, 13, 2.4))
    R = b.pick(5, 7, 9)
    b.disc(0, 0, R + 3, 0, 0, "smooth_stone"), b.disc(0, 0, R + 1, 0, 0, "moss_block")
    for i in range(n):
        a = i * 2 * math.pi / n + (math.pi / 2 if n % 2 == 0 else -math.pi / 2) + (math.pi / n if n % 2 == 0 else 0)
        cx, cz = round(math.cos(a) * R * (.8 if n == 2 else 1)), round(math.sin(a) * R * (.8 if n == 2 else 1))
        tall = h + (i % 3) * 2
        b.disc(cx, cz, r + .6, 0, 1, "smooth_quartz")
        b.disc(cx, cz, r, 2, tall, "lime_stained_glass"), b.disc(cx, cz, r - 1, 2, tall - 1, [("water", 1)])
        b.fill(cx, 2, cz, cx, tall - 1, cz, "verdant_froglight[axis=y]")
        for y in range(4, tall, 4):
            b.disc(cx, cz, r, y, y, "white_concrete", inner=r - .9)
        b.disc(cx, cz, r + .3, tall, tall, "smooth_quartz"), blob(b, cx, tall + 1, cz, r - .4, 1, r - .4, "green_stained_glass")
        b.set(cx, tall + 1, cz, "verdant_froglight[axis=y]")
        line(b, (cx, 1, cz), (0, 1, 0), "waxed_oxidized_copper", keep=True)
    b.disc(0, 0, 1.4, 1, 3, "smooth_quartz"), b.set(0, 4, 0, "verdant_froglight[axis=y]")          # the machine they feed
    for s in (-1, 1):
        b.set(s, 4, 0, "daylight_detector"), b.set(0, 4, s, "daylight_detector")
    b.chest(1, 1, 3, "south", HOME), b.set(-1, 1, 3, "brewing_stand"), b.set(0, 1, 3, "composter[level=8]")
    b.entry = (0, R + 4)
    surroundings(b, 2, trees=2)


@kind("wind_turbine", (*GREEN, "mountains", "desert", "snowy", "badlands"))
def wind_turbine(b: Build) -> None:
    bright(b)
    tall, reach = b.pick((12, 6), (17, 10), (20, 11))
    b.disc(0, 0, 3, 0, 0, "smooth_stone")
    for y in range(1, tall):
        b.disc(0, 0, 1.5 if y < tall * .3 else 1 if y < tall * .65 else .3, y, y, "white_concrete")
    b.fill(-1, tall, -3, 1, tall + 1, 2, "white_concrete"), b.fill(0, tall + 2, -2, 0, tall + 2, 1, "light_gray_concrete"), b.set(0, tall, 3, "light_gray_concrete"), b.set(0, tall + 1, 3, "light_gray_concrete")
    cy, turn = tall, b.rng.uniform(0, 2)
    for i in range(3):
        a = turn + i * 2 * math.pi / 3
        for t in range(0, reach * 3):
            t /= 3
            broad = 1 if .15 < t / reach < .6 else 0
            for s in range(0, broad + 1):
                x, y = round(math.cos(a) * t - math.sin(a) * s), cy + round(math.sin(a) * t + math.cos(a) * s)
                if y < 32 and y > 1:
                    b.set(x, y, 4, "red_concrete" if t > reach - 1.4 else "white_concrete")
    b.set(0, cy, 5, "light_gray_concrete")
    b.fill(0, 1, 1, 0, 2, 2, "air") if b.size != "small" else None
    k = b.pick(3, 4, 5)                    # panels and a store for the power
    for i in range(b.pick(1, 2, 3)):
        x = k + i * 4
        for z in (-3, 1):
            b.fill(x + 1, 0, z + 1, x + 1, 1, z + 1, "iron_block"), b.fill(x, 2, z, x + 2, 2, z + 2, "smooth_quartz_slab[type=bottom]"), b.fill(x, 2, z, x + 2, 2, z + 2, "daylight_detector")
    b.set(-3, 0, 1, "smooth_stone"), b.set(-3, 1, 1, "waxed_copper_bulb[lit=true]"), b.set(-3, 0, 0, "smooth_stone"), b.set(-3, 1, 0, "smooth_quartz")
    b.set(-3, 0, 2, "smooth_stone"), b.chest(-3, 1, 2, "south", HOME)
    b.entry = None
    surroundings(b, 2, trees=2)


@kind("solar_flower", GREEN)
def solar_flower(b: Build) -> None:
    """A flower of panels that a whole village sits under."""
    leaf = bright(b)
    tall, r = b.pick((9, 6), (13, 9), (17, 12))
    petal = b.rng.choice(("yellow", "orange", "pink", "light_blue"))
    b.disc(0, 0, r - 1, 0, 0, [("smooth_stone", 3), ("moss_block", 1)])
    for y in range(0, tall):
        x = math.sin(y / tall * math.pi) * r * .16
        b.disc(round(x), 0, b.pick(.5, 1, 1.4), y, y, "lime_concrete" if y % 4 else "verdant_froglight[axis=y]")
    n = b.pick(6, 8, 10)
    for x in range(-r - 1, r + 2):         # petals, a dish that looks up
        for z in range(-r - 1, r + 2):
            far, a = math.hypot(x, z), math.atan2(z, x)
            edge = r * (.72 + .3 * abs(math.cos(a * n / 2)))
            if far <= edge:
                y = tall + round((far / r) ** 2 * r * .28)
                rim_ = far > edge - 1.2
                b.set(x, y, z, petal + "_concrete" if rim_ else "smooth_quartz")
                b.set(x, y - 1, z, petal + "_concrete" if rim_ else "smooth_quartz", keep=True) if far > 2 else None
                if not rim_:
                    b.set(x, y + 1, z, "daylight_detector" if far > r * .3 else "ochre_froglight[axis=y]" if far > r * .15 else "gold_block")
    for s in (-1, 1):                      # leaves lower down
        y = round(tall * .35)
        bow = round(math.sin(y / tall * math.pi) * r * .16)
        for t in range(1, round(r * .7)):
            y = round(tall * .35 + math.sin(t / (r * .7) * math.pi) * 2)
            for q in range(-1 if 1 < t < r * .6 else 0, 2 if 1 < t < r * .6 else 1):
                b.set(bow + s * t, y, q, "green_concrete" if q == 0 else leaf, keep=True)
    for i in range(b.pick(3, 5, 7)):       # benches
        a = i * 2 * math.pi / b.pick(3, 5, 7) + .4
        x, z = round(math.cos(a) * r * .6), round(math.sin(a) * r * .6)
        if b.empty(x, 1, z):
            b.set(x, 0, z, "smooth_stone"), b.set(x, 1, z, b.stair(b.style.floor, "east" if x > abs(z) else "west" if -x > abs(z) else "south" if z > 0 else "north"))
    b.set(0, 0, 3, "smooth_stone"), b.chest(0, 1, 3, "south", HOME), b.set(1, 0, 3, "smooth_stone"), b.set(1, 1, 3, "beehive[facing=south,honey_level=5]")
    b.entry = None
    surroundings(b, 1, lamps=1)


@kind("living_bridge", GREEN)
def living_bridge(b: Build) -> None:
    """Two trees that hold a bridge between them, with a home in each."""
    leaf = bright(b)
    st = b.style
    trunk = st.tree[0] if st.tree[0] in B.WOODS else "oak"
    half, y = b.pick((7, 6), (9, 8), (11, 10))
    wood = B.full(st.floor)
    for s in (-1, 1):
        cx = s * half
        for yy in range(0, y + 7):         # hollow trunks
            q = 2.4 + (1.2 if yy < 2 else 0)
            b.disc(cx, 0, q, yy, yy, b.post("y", trunk), inner=1.5 if yy else -1), b.disc(cx, 0, 1.4, yy, yy, "air") if yy else None
        b.disc(cx, 0, 1.4, y, y, wood)
        for yy in range(1, y + 1):
            b.set(cx, yy, -1, "ladder[facing=south]")
        blob(b, cx, y + 8, 0, b.pick(3.6, 4.4, 4.4), 3, b.pick(4, 5, 5.5), leaf, keep=True)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for yy in range(y + 1, y + 5):
                    b.set(cx + dx, yy, dz, "air")
        b.disc(cx, 0, 1.4, y + 5, y + 5, wood), b.set(cx, y + 5, 0, "ochre_froglight[axis=y]")
        for yy in (1, 2):
            b.set(cx, yy, 2, "air"), b.set(cx, yy, 3, "air")
        b.set(cx - s * 2, y + 1, 0, "air"), b.set(cx - s * 2, y + 2, 0, "air")
        b.set(cx, y + 2, 2, "glass"), b.set(cx, y + 2, -2, "glass")
        b.chest(cx + s, y + 1, -1, "south", HOME), b.set(cx + s, y + 1, 1, "crafting_table" if s > 0 else "bookshelf")
        for i in range(5):                 # roots
            a = i * 1.26 + .9
            line(b, (cx + math.cos(a) * 2.4, 2, math.sin(a) * 2.4), (cx + math.cos(a) * 4.2, 0, math.sin(a) * 4.2), b.post("y", trunk), keep=True)
    for x in range(-half + 2, half - 1):   # the bridge sags and blooms
        h = y - round(1.4 * (1 - (x / (half - 2)) ** 2))
        for z in (-1, 0, 1):
            b.set(x, h, z, wood if z == 0 or x % 2 else b.post("x", trunk))
            b.fill(x, h + 1, z, x, h + 3, z, "air") if abs(x) < half - 2 else None
        for z in (-2, 2):
            b.set(x, h, z, b.post("x", trunk)), b.set(x, h + 1, z, leaf if x % 3 == 0 else b.fence())
            if x % 2:
                hang(b, x, h - 1, z, leaf, b.rng.randint(1, 3))
        if abs(x) % 4 == 2:
            b.set(x, h - 1, 0, "lantern[hanging=true]")
    b.entry = None
    surroundings(b, 2, lamps=0)
