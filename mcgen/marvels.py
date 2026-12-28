"""Land from other worlds, and more redstone to play with."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import battlement, surroundings
from .places import CAVES, END, GREEN, LAND, NETHER
from .shapes import blob, land, line, pool, rock, shell, sign, waves
from .works import _byte, button, dispenser, sliding_gate, strong_door

HOME = "village/village_plains_house"
WILD = (*GREEN, "mountains", "mushroom", "mangrove", "lush_caves")


# ---------------------------------------------------------------------------
# land
# ---------------------------------------------------------------------------
@kind("alien_plants", (*LAND, *END, "lush_caves", "warped_forest"))
def alien_plants(b: Build) -> None:
    """A meadow of plants that nobody has named: glowing bulbs, feelers and traps."""
    r = b.pick(6, 10, 14)
    f = waves(b, 6)
    lev = land(b, r, lambda x, z, far: 2.4 * f(x, z) * (1 - far))
    a, c = b.rng.sample(("purple", "cyan", "magenta", "lime", "light_blue", "orange"), 2)
    glow = b.rng.choice(("pearlescent_froglight[axis=y]", "verdant_froglight[axis=y]", "sea_lantern", "shroomlight"))
    done: list = []
    for _ in range(500):
        x, z = b.rng.randint(-r, r), b.rng.randint(-r, r)
        if len(done) >= b.pick(5, 10, 18):
            break
        if (x, z) not in lev or math.hypot(x, z) > r - 2.6 or any(math.hypot(x - p, z - q) < 4 for p, q in done):
            continue
        done.append((x, z))
        y, h, what = lev[x, z], b.rng.randint(b.pick(3, 4, 5), b.pick(5, 8, 13)), len(done) % 4
        if what == 0:                      # a bulb on a bent stalk
            e = (x + b.rng.uniform(-1.6, 1.6), y + h, z + b.rng.uniform(-1.6, 1.6))
            line(b, (x, y, z), e, a + "_terracotta"), blob(b, *e, 1.6, 1.4, 1.6, c + "_stained_glass"), b.set(*(round(v) for v in e), glow)
        elif what == 1:                    # feelers that curl
            for i in range(5):
                t = i * 1.257
                p = (x, y, z)
                for k in range(1, h + 1):
                    u = k / h
                    q = (x + math.cos(t + u) * 2.6 * math.sin(u * 2.4), y + k * .8, z + math.sin(t + u) * 2.6 * math.sin(u * 2.4))
                    line(b, p, q, (c if k % 3 else a) + "_concrete")
                    p = q
                b.set(*(round(v) for v in p), glow)
        elif what == 2:                    # a trap with teeth
            b.fill(x, y + 1, z, x, y + max(1, h // 2), z, "green_terracotta")
            yy = y + max(1, h // 2) + 1
            for dx in range(-2, 3):
                for dz in range(-1, 3):
                    if abs(dx) + abs(dz) < 4:
                        b.set(x + dx, yy, z + dz, a + "_concrete")
                        b.set(x + dx, yy + 1 + max(0, (3 - dz)), z + dz, a + "_concrete")
                b.fill(x + dx, yy, z - 1, x + dx, yy + 4, z - 1, "magenta_concrete" if a != "magenta" else "purple_concrete") if abs(dx) < 2 else None
                b.set(x + dx, yy + 1, z + 1, "bone_block[axis=y]") if dx % 2 == 0 and abs(dx) < 3 else None
        else:                              # plates one above another
            b.fill(x, y + 1, z, x, y + h, z, c + "_terracotta")
            for k in range(1, h + 1, 2):
                q = max(1, 3 - k // 3)
                for t in range(q * 8):
                    line(b, (x, y + k, z), (x + math.cos(t) * q, y + k, z + math.sin(t) * q), a + "_wool", keep=True) if k > 1 else None
            b.set(x, y + h + 1, z, glow)
    for (x, z), y in lev.items():
        if b.empty(x, y + 1, z) and b.chance(.12) and B.is_full(b.get(x, y, z).name):
            b.set(x, y, z, b.rng.choice((a, c)) + "_concrete")


@kind("meteor", (*LAND, *END, *NETHER, "dripstone"))
def meteor(b: Build) -> None:
    """A burning stone from the sky in the furrow it has torn."""
    k = b.pick(.65, 1, 1.4)
    r = round(9 * k)
    f = waves(b, 5)
    lev = land(b, r, lambda x, z, far: (1 + 3 * k * math.exp(-((far - .68) / .16) ** 2) * (.6 + .8 * f(x, z))) if not (z < -r * .3 and abs(x) < 3 * k) else .3, plants=.05)
    for (x, z), y in lev.items():
        d = math.hypot(x, z)
        if d < 6 * k:
            b.set(x, y, z, b.rng.choice(("blackstone", "basalt[axis=y]", "magma_block", "blackstone", "smooth_basalt")))
    cy = 2.6 * k
    for x in range(-7, 8):
        for y in range(-1, 15):
            for z in range(-7, 8):
                d = math.sqrt(x * x + (y - cy) ** 2 + z * z) + 1.6 * k * (f(x * 1.7 + y, z * 1.7 - y) - .5)
                if d <= 3.9 * k:
                    b.set(x, y, z, "amethyst_block" if d < 1.4 * k else b.rng.choice(("raw_iron_block", "magma_block", "obsidian", "blackstone", "blackstone", "raw_gold_block" if b.chance(.3) else "crying_obsidian")))
    for i in range(b.pick(5, 11, 22)):     # splinters and fires
        a, q = b.rng.uniform(0, 6.283), b.rng.uniform(4.4 * k, r - 1)
        x, z = round(math.cos(a) * q), round(math.sin(a) * q)
        if (x, z) in lev and b.empty(x, lev[x, z] + 1, z):
            if i % 3 == 0:
                b.set(x, lev[x, z], z, "netherrack"), b.set(x, lev[x, z] + 1, z, "fire")
            else:
                b.set(x, lev[x, z] + 1, z, b.rng.choice(("obsidian", "blackstone", "raw_iron_block", "magma_block")))


@kind("sculk_rift", ("deep_dark", "dark_forest", "pale_garden", "mountains", "plains", "forest", "taiga", "dripstone", "swamp", "birch_forest"))
def sculk_rift(b: Build) -> None:
    """The ground has split, and something from the deep creeps out."""
    r = b.pick(7, 10, 14)
    f = waves(b, 5)
    way = lambda z: 2.4 * math.sin(z * .45 + f(0, z) * 3)  # noqa: E731
    lev = land(b, r, lambda x, z, far: 1 + 2 * f(x, z) * (1 - far))
    for (x, z), y in lev.items():
        d = abs(x - way(z)) / (1 - abs(z) / (r + 2)) if abs(z) < r else 9
        if d < b.pick(1, 1.6, 2.4):
            b.fill(x, 0, z, x, y + 1, z, "air"), b.set(x, -1, z, "sculk"), b.set(x, -2, z, "deepslate")
            if b.chance(.12):
                b.set(x, -1, z, "sea_lantern")
            b.set(x, 0, z, "deepslate") if b.chance(.1) else None
        elif d < b.pick(2.6, 4, 6) + 3 * f(x + 9, z):
            b.fill(x, 0, z, x, y, z, "deepslate"), b.set(x, y, z, "sculk")
            t = b.rng.random()
            b.set(x, y + 1, z, "sculk_sensor[power=0,sculk_sensor_phase=inactive]" if t < .05 else "sculk_shrieker[can_summon=false,shrieking=false]" if t < .07 else "sculk_catalyst[bloom=false]" if t < .09 else "air")
    for i in range(b.pick(3, 5, 9)):       # feelers that climb out
        z = b.rng.randint(-r + 3, r - 3)
        s = b.rng.choice((-1, 1))
        x = way(z)
        h = b.rng.randint(3, b.pick(4, 7, 11))
        p = (x, -1, z)
        for k in range(1, h + 1):
            q = (x + s * 3.4 * math.sin(k / h * 2.2), -1 + k * 1.1, z + .6 * math.sin(k))
            line(b, p, q, "sculk")
            p = q
        b.set(*(round(v) for v in p), "sea_lantern")


@kind("petrified_giant", (*LAND, "dripstone", "deep_dark", "end"))
def petrified_giant(b: Build) -> None:
    """A troll whom the sun has caught: he sits, overgrown, on the hillside."""
    k = b.pick(.7, 1, 1.45)
    stone = [p for p in rock(b) if p[0] not in B.FALLING]
    r = round(8 * k)
    land(b, r, lambda x, z, far: 1.6 * (1 - far))
    y0 = 1

    def ball(x, y, z, *q):
        blob(b, x * k, y0 + y * k, z * k, *(v * k for v in q), stone)

    ball(0, 4, -1, 3.4, 4.2, 2.8), ball(0, 7, -1, 4, 2.4, 2.8), ball(0, 11, 0, 2.2, 2.4, 2.2)
    for s in (-1, 1):
        for p, q, t in (((s * 2, 2, 1), (s * 3, 3.6, 5), 1.5), ((s * 3, 3.6, 5), (s * 3, 0, 6.4), 1.2), ((s * 4, 7.6, -1), (s * 5.4, 4.6, 1.6), 1.3), ((s * 5.4, 4.6, 1.6), (s * 3, 5, 5), 1.1)):
            n = 8
            for i in range(n + 1):
                x, y, z = (p[m] + (q[m] - p[m]) * i / n for m in range(3))
                ball(x, y, z, t, t, t)
        ball(s * 2.6, 11.6, 0, .6, 1, .5), ball(s * 3, 0, 7.6, 1.2, .8, 1.6)
    ball(0, 10.6, 2.6, .7, .9, 1)          # nose and brows
    yy = y0 + round(11.6 * k)
    for s in (-1, 1):
        x = s * max(1, round(1.1 * k))
        z = max((p[2] for p in b.cells if p[0] == x and p[1] == yy), default=0)
        b.set(x, yy, z, "polished_blackstone"), b.set(x, yy + 1, z + 1, b.mix(stone))
    top: dict = {}
    for x, y, z in b.cells:
        top[x, z] = max(y, top.get((x, z), -9))
    if not b.style.cold and b.style.ground in B.SOIL:
        for (x, z), y in top.items():      # moss and grass on his shoulders
            if y > 3 and b.chance(.5):
                b.set(x, y, z, "moss_block"), b.set(x, y + 1, z, b.rng.choice(("short_grass", "fern", "azalea"))) if b.chance(.4) else None


@kind("spiral_rock", (*LAND, *CAVES, *END, *NETHER))
def spiral_rock(b: Build) -> None:
    """A rock wound like a horn; one can walk up to its tip."""
    h, r = b.pick(9, 15, 23), b.pick(3, 4.4, 6.4)
    stone = [p for p in rock(b) if p[0] not in B.FALLING]
    land(b, round(r + b.pick(3, 4, 5)), lambda x, z, far: 1.4 * (1 - far))
    turns = b.pick(1.4, 2, 2.6)
    for y in range(0, h + 1):
        u = y / h
        q = r * (1 - u) ** .7
        blob(b, 0, y, 0, max(.6, q * .7), .6, max(.6, q * .7), stone)
    n = round(turns * 40)
    for i in range(n + 1):                 # the walk around it
        u = i / n
        a = u * turns * 6.283 + 1.571
        q = r * (1 - u) ** .7 + 1
        x, y, z = math.cos(a) * q, 1 + u * (h - 1), math.sin(a) * q
        blob(b, x, y, z, 1.1, .4, 1.1, stone)
        for up in (1, 2):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    p = (round(x) + dx, round(y) + up, round(z) + dz)
                    if p in b.cells and abs(dx) + abs(dz) < 2 and math.hypot(p[0], p[2]) > 1.2 and u < .9:
                        b.set(*p, "air")
    gem = b.rng.choice(("amethyst_block", "sea_lantern", "gold_block", "shroomlight"))
    b.fill(0, h - 1, 0, 0, h, 0, b.mix(stone)), b.set(0, h + 1, 0, gem)


@kind("glowing_grove", (*WILD, "deep_dark", "warped_forest", "dripstone", "end"))
def glowing_grove(b: Build) -> None:
    """Pale trunks with crowns of light around a pool that shines at night."""
    r = b.pick(7, 10, 14)
    f = waves(b, 6)
    q = b.pick(2, 3, 4)
    lev = land(b, r, lambda x, z, far: 1 + 1.8 * f(x, z) * min(1, max(0, far * 2 - .6)))
    c = b.rng.choice(("light_blue", "cyan", "purple", "lime", "magenta"))
    glow = {"light_blue": "sea_lantern", "cyan": "sea_lantern", "purple": "pearlescent_froglight[axis=y]", "magenta": "pearlescent_froglight[axis=y]", "lime": "verdant_froglight[axis=y]"}[c]
    cells = [(x, z) for x, z in lev if math.hypot(x, z) <= q + .8 * f(x * 3, z * 3)]
    for x, z in cells:
        for y in range(2, 4):
            b.set(x, y, z, "air")
    if not b.style.hot:
        pool(b, cells, 1, "water", [("sea_lantern", 1), ("smooth_basalt", 2), ("calcite", 1)])
    done: list = []
    for _ in range(300):
        x, z = b.rng.randint(-r, r), b.rng.randint(-r, r)
        if len(done) >= b.pick(3, 6, 11):
            break
        if (x, z) not in lev or not q + 1.6 < math.hypot(x, z) < r - 2 or any(math.hypot(x - p, z - s) < 4.4 for p, s in done):
            continue
        done.append((x, z))
        h, y = b.rng.randint(b.pick(3, 5, 7), b.pick(5, 8, 14)), lev[x, z]
        lean = (x + b.rng.uniform(-1, 1), y + h, z + b.rng.uniform(-1, 1))
        line(b, (x, y, z), lean, "bone_block[axis=y]")
        for i in range(b.pick(3, 4, 6)):   # hanging threads of light
            a = i * 6.283 / b.pick(3, 4, 6)
            e = (lean[0] + math.cos(a) * 1.8, lean[1], lean[2] + math.sin(a) * 1.8)
            line(b, lean, e, c + "_wool")
            low = b.rng.randint(1, max(1, h - 3))
            for t in range(1, low + 1):
                b.set(round(e[0]), round(e[1]) - t, round(e[2]), glow if t == low else c + "_stained_glass", keep=True)
        blob(b, lean[0], lean[1] + .6, lean[2], 1.8, .9, 1.8, c + "_wool", keep=True)
    for (x, z), y in lev.items():
        if b.chance(.05) and b.empty(x, y + 1, z) and (x, z) not in cells and B.is_full(b.get(x, y, z).name):
            b.set(x, y, z, glow)


# ---------------------------------------------------------------------------
# games
# ---------------------------------------------------------------------------
@kind("disco_floor", (*LAND, *CAVES, *NETHER, *END))
def disco_floor(b: Build) -> None:
    """A floor that lights up under every step, with a mirror ball and a jukebox."""
    n = b.pick(5, 7, 11)
    m, h = n // 2, b.pick(5, 6, 8)
    b.fill(-2, 0, -2, n + 1, 0, n + 1, "polished_blackstone")
    for x in range(n):
        for z in range(n):
            if (x + z) % 2 == 0:           # a plate powers the lamp it lies on
                b.set(x, 0, z, "redstone_lamp[lit=false]"), b.set(x, 1, z, sign("light_weighted_pressure_plate" if (x + z) % 4 else "heavy_weighted_pressure_plate", power=0))
            else:
                b.set(x, 0, z, b.rng.choice(("magenta", "light_blue", "lime", "yellow", "orange", "purple")) + "_concrete")
    for x in (-2, n + 1):
        for z in (-2, n + 1):
            b.fill(x, 1, z, x, h, z, "polished_blackstone"), b.set(x, h, z, "pearlescent_froglight[axis=y]")
    b.ring(-2, -2, n + 1, n + 1, h + 1, h + 1, "polished_blackstone")
    b.fill(m, h + 1, -1, m, h + 1, n, "polished_blackstone"), b.fill(-1, h + 1, m, n, h + 1, m, "polished_blackstone")
    b.set(m, h, m, "chain[axis=y]"), blob(b, m, h - 1 - b.pick(0, 1, 1), m, *(b.pick(.4, 1, 1),) * 3, "sea_lantern")
    b.set(m, h, m, "chain[axis=y]") if b.pick(0, 1, 1) else None
    b.fill(1, 1, -2, n - 2, 1, -2, "purple_concrete"), b.set(m, 1, -2, "jukebox[has_record=false]"), b.set(m - 1, 2, -2, "note_block[instrument=harp,note=5,powered=false]"), b.set(m + 1, 2, -2, "note_block[instrument=harp,note=12,powered=false]")
    b.chest(-2, 1, 0, "east", HOME)
    if b.loot:
        p = (-2, 1, 0)
        b.data[p] = {"id": "minecraft:chest", "Items": [{"Slot": _byte(i * 2), "id": "minecraft:music_disc_" + d, "count": 1} for i, d in enumerate(("cat", "blocks", "chirp", "mall"))]}
    b.entry = (m, n + 2)
    surroundings(b, 2)


@kind("airlock", (*LAND, *END, *NETHER, "dripstone", "deep_dark"))
def airlock(b: Build) -> None:
    """Two iron doors one behind the other, each with its own buttons, and a room of a space station behind."""
    w, d = b.pick(3, 4, 5), b.pick(4, 7, 11)
    a = b.rng.choice(("orange", "blue", "red", "lime"))
    wall = "white_concrete"
    b.fill(-w - 1, 0, -d - 8, w + 1, 0, 2, "smooth_stone")
    shell(b, -w, 0, -d - 7, w, 5, -6, wall, "smooth_stone", wall)
    shell(b, -2, 0, -6, 3, 4, 0, wall, "polished_deepslate", wall)
    for z in (0, -6):
        b.fill(-1, 1, z, 2, 3, z, wall), strong_door(b, 0, 1, z, wall), b.fill(-1, 3, z, 2, 3, z, a + "_concrete")
    for z in (-2, -4):
        b.fill(-2, 1, z, -2, 3, z, a + "_concrete"), b.fill(3, 1, z, 3, 3, z, a + "_concrete")
    b.set(-1, 3, -3, "sea_lantern"), b.set(2, 3, -3, "sea_lantern"), b.set(-1, 1, -3, "iron_block"), b.set(-1, 2, -3, "iron_bars")
    b.set(-2, 2, -3, "light_blue_stained_glass"), b.set(3, 2, -3, "light_blue_stained_glass")
    for x in (-w, w):
        for z in range(-d - 5, -7, 2):
            b.fill(x, 2, z, x, 3, z, "light_blue_stained_glass")
    zz = -d - 6
    b.set(-w + 1, 1, zz, "crafting_table"), b.bed(w - 1, 1, zz + 1, "north"), b.chest(0, 1, zz, "south", "end_city_treasure"), b.set(1, 1, zz, "brewing_stand"), b.set(-w + 1, 1, zz + 1, "furnace[facing=east,lit=false]")
    b.set(0, 4, -d // 2 - 6, "sea_lantern"), b.set(w - 1, 1, -7, "potted_bamboo"), b.fill(-w, 5, -d - 7, -w, 5, -6, a + "_concrete"), b.fill(w, 5, -d - 7, w, 5, -6, a + "_concrete")
    b.set(0, 6, -d - 5, "iron_block"), b.set(0, 7, -d - 5, "lightning_rod[facing=up]")
    b.entry = (0, 2)
    surroundings(b, 2)


@kind("portcullis_tower")
def portcullis_tower(b: Build) -> None:
    """A gatehouse with two gates in a row: who opens but the first is caught between them."""
    st = b.style
    stone, whole = b.aged(st.stone), B.full(st.stone)
    h, d = b.pick(6, 8, 11), b.pick(7, 9, 12)
    x0, x1 = -5, 6
    b.fill(x0, 0, -d, x1, 0, 1, whole)
    b.ring(x0, -d - 1, x1, 1, 0, h, stone), b.fill(x0 + 1, 1, -d, x1 - 1, h - 1, 0, "air")
    for z in (0, -d):
        sliding_gate(b, 0, z, stone, B.full(st.accent))
        b.fill(x0, 5, z - 1, x1, h, z + 1, stone)
    for z in range(-d + 2, -1):            # a yard with walks above, from which one looks down
        for x in (x0, x1):
            b.fill(x, 1, z, x, h, z, stone)
        for x in (x0 + 1, x1 - 1):
            b.set(x, h, z, whole)
    battlement(b, x0, -d - 1, x1, 1, h + 1, st.stone)
    for y in range(1, h + 1):
        b.set(x0 + 1, y, -d // 2, "ladder[facing=east]")
    b.fill(-2, 0, -d + 2, 3, 0, -2, B.full(st.path) if B.is_full(st.path) and st.path not in B.FALLING else whole)
    b.chest(x1 - 1, 1, -d // 2, "west", "village/village_weaponsmith")
    for z in range(-d + 3, -2, 3):
        b.torch(x1 - 1, 4, z, "west") if z != -d // 2 else None
    for x in (-2, 3):
        b.torch(x, 4, 2, "south")
    b.entry = (0, 3)
    surroundings(b, 2)


@kind("dart_corridor", (*LAND, *CAVES, *NETHER, *END))
def dart_corridor(b: Build) -> None:
    """A passage whose floor shoots; marks on the walls betray the safe side."""
    st = b.style
    n = b.pick(8, 13, 21)
    stone, whole = b.aged(st.stone), B.full(st.stone)
    b.fill(-3, 0, -n - 5, 3, 5, 0, stone), b.fill(-1, 1, -n, 1, 3, 0, "air"), b.fill(-2, 1, -n - 4, 2, 3, -n - 1, "air")
    b.fill(-1, 0, -n, 1, 0, 0, whole)
    for i, z in enumerate(range(-2, -n + 1, -2)):
        safe = b.rng.choice((-1, 0, 1))
        for x in (-1, 0, 1):               # the plate feeds the dispenser in the wall beside it
            if x != safe:
                b.set(x, 1, z, "stone_pressure_plate[powered=false]")
                if x == 0:                 # that one shoots from below
                    dispenser(b, 0, 0, z, "up", [("arrow", 16)])
        s = -1 if safe != -1 else 1
        dispenser(b, s * 2, 1, z, "east" if s < 0 else "west", [("arrow", 16)])
        if safe == 0:
            dispenser(b, 2, 1, z, "west", [("arrow", 16)])
        b.set(safe * 2 if safe else 0, 2 if safe else 4, z, "chiseled_stone_bricks") if safe else b.set(0, 4, z, "chiseled_stone_bricks")
        if i % 3 == 0:
            b.torch(-1, 3, z - 1, "east")
    z = -n - 4
    b.chest(0, 1, z, "south", "simple_dungeon"), b.chest(-2, 1, z + 1, "east", "stronghold_corridor") if b.size != "small" else None
    b.set(1, 1, z, "gold_block"), b.set(2, 1, z, "decorated_pot[facing=south]"), b.lamp(0, 3, z + 2, hanging=True) if B.is_full(b.get(0, 4, z + 2).name) else None
    b.fill(-2, 4, 0, 2, 6, 1, stone), b.fill(-2, 1, 1, -2, 5, 1, whole), b.fill(2, 1, 1, 2, 5, 1, whole), b.set(0, 5, 1, "chiseled_stone_bricks")
    for x in (-2, 2):
        b.torch(x, 3, 2, "south")
    b.entry = (0, 2)
    surroundings(b, 2)


@kind("launch_pad", (*LAND, *END, "dripstone"))
def launch_pad(b: Build) -> None:
    """Slime on pistons: a push of the button throws you into the air, and into a pool."""
    n, r = b.pick(1, 2, 3), b.pick(3, 4, 5)
    a, c = b.rng.sample(("red", "yellow", "blue", "lime", "orange"), 2)
    w = n * 5
    b.fill(-1, 0, -2, w, 0, 3, "smooth_stone"), b.fill(-1, -1, -2, w, -1, 3, "stone")
    for i in range(n):
        x = i * 5 + 2
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                b.set(x + dx, 0, dz, (a if (dx + dz) % 2 else c) + "_concrete")
        b.set(x, 0, 0, "piston[extended=false,facing=up]"), b.set(x, 1, 0, "slime_block")
        b.set(x + 1, 0, 0, a + "_concrete"), button(b, x + 1, 1, 0)         # it powers the block below, and that the piston
        b.fill(x - 2, 1, -2, x - 2, b.pick(3, 4, 6), -2, a + "_concrete"), b.set(x - 2, b.pick(4, 5, 7), -2, "sea_lantern")
        b.set(x - 1, 1, 1, b.slab("smooth_quartz")), b.set(x, 1, 1, b.slab("smooth_quartz"))
    z0 = -3 - r                            # the pool behind
    m = w // 2
    for x in range(m - r - 1, m + r + 2):
        for z in range(z0 - r - 1, z0 + r + 1):
            edge = x in (m - r - 1, m + r + 1) or z in (z0 - r - 1, z0 + r)
            b.fill(x, -1, z, x, 0, z, "smooth_quartz"), b.set(x, 1, z, "smooth_quartz" if edge else "water")
    b.chest(m, 1, 3, "south", HOME) if b.empty(m, 1, 3) else None
    b.entry = (w // 2, 4)
    surroundings(b, 2)


@kind("bell_tower", (*LAND, *END, "lush_caves"))
def bell_tower(b: Build) -> None:
    """A carillon: every button rings its own bell, and a row of note blocks plays below."""
    st = b.style
    n, tiers = b.pick(2, 4, 7), b.pick(1, 2, 3)
    w = n * 2
    beam, wood = B.full(st.stone), b.post()
    b.fill(-1, 0, -1, w + 1, 0, 2, B.full(st.base))
    for t in range(tiers):
        y = 3 + t * 3
        b.fill(0, y + 1, 0, w, y + 1, 0, beam)
        for i in range(n):
            x = i * 2 + 1
            if t == 0:                     # within reach: a button on the beam above its bell
                b.set(x, y, 0, "bell[attachment=ceiling,facing=north]"), button(b, x, y + 1, 1, "south")
            else:
                b.set(x, y, 0, "bell[attachment=ceiling,facing=north]") if (i + t) % 2 == 0 else b.lamp(x, y, 0, hanging=True)
    top = 3 + (tiers - 1) * 3 + 2
    for x in (0, w):
        b.fill(x, 1, 0, x, top, 0, wood)
    for i in range(w // 2 + 2):            # a pointed roof
        b.fill(-1 + i, top + i, -1, w + 1 - i, top + i, 1, B.full(st.roof)) if -1 + i <= w + 1 - i and i < b.pick(3, 4, 5) else None
    for i in range(n):                     # note blocks one can press
        x = i * 2 + 1
        b.set(x, 1, 0, "note_block[instrument=basedrum,note=%d,powered=false]" % (0, 4, 7, 12, 9, 5, 2)[i % 7]), button(b, x, 1, 1, "south")
    for x in range(1, w, 1):               # a bench to stand on by the upper buttons
        b.set(x, 1, 2, b.slab(st.floor)) if x % 2 == 0 else None
    b.barrel(w + 1, 1, 1, "up", "village/village_temple"), b.set(-1, 1, 1, "lectern[facing=south]")
    b.entry = (w // 2, 3)
    surroundings(b, 2)
