"""More for the water: rafts and harbours, beasts of the sea and what lies at the bottom."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .nature import boulder
from .parts import furnish, hip, tree
from .shapes import column, line, rock, round_cells, shell, waves
from .water import CORALS, RUIN, SEA, WRECK, boat, sea_plant, seabed

FISH = "village/village_fisher"
CALM = SEA + ("swamp", "mangrove", "jungle", "lush_caves")


def shape(b: Build, parts, skin) -> None:
    """Something round put together of ellipsoids; ``skin`` tells the block for each cell."""
    for cx, cy, cz, rx, ry, rz in parts:
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
                for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                    if ((x - cx) / (rx + .3)) ** 2 + ((y - cy) / (ry + .3)) ** 2 + ((z - cz) / (rz + .3)) ** 2 <= 1:
                        b.set(x, y, z, skin(x, y, z))


# ---------------------------------------------------------------------------
# on the water
# ---------------------------------------------------------------------------
@kind("raft", CALM, "surface")
def raft(b: Build) -> None:
    """Logs tied together, with a sail or a tent, or two or three rafts joined by planks."""
    st = b.style
    w, d = b.pick((3, 5), (5, 7), (6, 9))
    many = b.pick(1, 1, 2)
    for k in range(many):
        x0 = k * (w + 4)
        for x in range(x0, x0 + w + 1):
            for z in range(0, d + 1 - (x + k) % 2):
                b.set(x, 0, z, b.post("z")), b.set(x, 1, z, "air")
        for z in (1, d - 2):
            for x in range(x0, x0 + w + 1):
                b.set(x, 1, z, b.slab(st.floor))
        what = b.rng.choice(("sail", "tent", "garden") if k else ("sail", "tent"))
        m = x0 + w // 2
        if what == "sail":
            h = b.pick(5, 7, 9)
            b.fill(m, 1, d // 2, m, h, d // 2, b.fence())
            for y in range(3, h):
                q = min(w // 2 + 1, y - 1)
                for x in range(m - q, m + q + 1):
                    b.set(x, y, d // 2 + 1, (st.dye if (x - m) % 3 == 0 else "white") + "_wool")
        elif what == "tent":
            for i in range(3):
                for z in range(1, d - 2):
                    for s in (-1, 1):
                        b.set(m + s * (2 - i), 1 + i, z, st.dye + "_wool") if w > 3 or i else None
            b.fill(m - 1, 1, 1, m + 1, 1, d - 3, "air"), b.fill(m, 2, 1, m, 2, d - 3, "air")
            b.bed(m, 1, 2, "north")
        else:
            for x in range(x0 + 1, x0 + w):
                for z in range(2, d - 2):
                    b.set(x, 1, z, "farmland[moisture=7]") if (x + z) % 5 else b.set(x, 1, z, "water")
                    b.set(x, 2, z, b.rng.choice(("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]"))) if (x + z) % 5 else None
            b.ring(x0, 1, x0 + w, d - 2, 1, 1, b.fence())
            b.ring(x0 + 1, 2, x0 + w - 1, d - 3, 1, 1, b.beam("x"), keep=True)
        b.barrel(x0, 1, d - 1, "up", FISH), b.set(x0 + w, 1, 0, "barrel[facing=up]"), b.lamp(x0 + w, 2, 0)
        b.set(x0 + w, 1, d - 1, "campfire[lit=true]")
    if many > 1:
        b.fill(w + 1, 0, 3, w + 3, 0, 4, b.slab(st.floor, "top"))


@kind("houseboat", CALM + ("cherry", "plains"), "surface")
def houseboat(b: Build) -> None:
    """A barge with a garden on its roof."""
    st = b.style
    n, w = b.pick(10, 15, 22), b.pick(2, 3, 3)
    hull = B.full(st.trim if st.trim in B.WOODS else "dark_oak")
    for z in range(-1, n + 3):
        q = w if 1 <= z <= n else w - 1 if z in (0, n + 1) else w - 2
        for x in range(-q, q + 1):
            b.set(x, -1, z, hull), b.set(x, 0, z, B.full(st.floor))
            if abs(x) == q or z in (-1, n + 2):
                b.set(x, 1, z, hull)
            else:
                b.set(x, 1, z, "air")
    z1 = n - b.pick(3, 4, 6)
    room = shell(b, -w, 0, 2, w, 5, z1, st.wall, B.full(st.floor), B.full(st.floor))
    for x in (-w, w):
        for z in (2, z1):
            b.fill(x, 1, z, x, 5, z, b.post())
        for z in range(4, z1 - 1, 3):
            b.set(x, 3, z, st.glass if "pane" in st.glass else "glass_pane")
    b.door(0, 1, z1)
    furnish(room, ["bed", "lamp", f"chest:{FISH}", "counter", "table", "shelf", "plant", "oven"])
    b.ring(-w, 2, w, z1, 6, 6, b.fence())
    for x in range(-w + 1, w):
        for z in range(3, z1):
            if (x + z) % 3 == 0:
                b.set(x, 6, z, "moss_block"), b.set(x, 7, z, b.rng.choice(("azalea", "flowering_azalea", "fern", "short_grass")))
    for y in range(1, 6):                  # up to the roof
        b.set(w - 1, y, z1 + 1, "ladder[facing=south]")
    b.set(w - 1, 6, z1, "air")
    b.set(-w + 1, 1, n, "barrel[facing=up]"), b.barrel(-w + 1, 1, n - 1, "up", FISH), b.set(0, 1, n + 1, b.fence()), b.lamp(0, 2, n + 1)
    b.fill(1, 6, 3, 1, 8, 3, "bricks"), b.set(1, 9, 3, "campfire[lit=true]")


@kind("fish_farm", SEA + ("swamp", "mangrove", "warm_ocean"), "surface")
def fish_farm(b: Build) -> None:
    """Round and square pens with nets, walks between them and a hut."""
    st = b.style
    nx, nz, q = b.pick((1, 2, 5), (2, 2, 6), (3, 3, 7))
    for i in range(nx):
        for j in range(nz):
            x0, z0 = i * (q + 2), j * (q + 2)
            hut = i == 0 and j == nz - 1
            for x in range(x0 - 1, x0 + q + 2):
                for z in range(z0 - 1, z0 + q + 2):
                    side = x in (x0 - 1, x0 + q + 1) or z in (z0 - 1, z0 + q + 1)
                    if side or hut:
                        b.set(x, 0, z, B.full(st.floor)), b.set(x, 1, z, "air", keep=True)
            if hut:
                house_ = shell(b, x0, 0, z0, x0 + q - 1, 4, z0 + q - 1, st.wall, B.full(st.floor), B.full(st.floor))
                b.door(x0 + q // 2, 1, z0 + q - 1), hip(b, x0, z0, x0 + q - 1, z0 + q - 1, 4, st.roof, st.trim)
                furnish(house_, [f"barrel:{FISH}", "lamp", f"chest:{FISH}", "crafting_table"])
            else:
                for x in range(x0, x0 + q + 1):
                    for z in range(z0, z0 + q + 1):
                        if x in (x0, x0 + q) or z in (z0, z0 + q):
                            b.fill(x, -4, z, x, -1, z, "iron_bars[waterlogged=true]" if (x + z) % 3 else b.fence()), b.set(x, 0, z, B.full(st.floor))
                        else:
                            b.set(x, -4, z, "iron_bars[waterlogged=true]")
                            b.fill(x, -3, z, x, 0, z, "water")
                fish = b.rng.choice(("cod", "salmon") if st.key != "warm_ocean" else ("tropical_fish", "pufferfish"))
                for _ in range(3):
                    b.entity(x0 + b.rng.randint(2, q - 2), -2, z0 + b.rng.randint(2, q - 2), fish, b.rng.randrange(360))
    x1, z1 = nx * (q + 2) - 1, nz * (q + 2) - 1
    for x in range(-1, x1 + 1, q + 2):
        for z in range(-1, z1 + 1, q + 2):
            b.fill(x, -5, z, x, 0, z, b.post()), b.set(x, 1, z, b.fence()), b.lamp(x, 2, z)


@kind("harbour", SEA, "surface")
def harbour(b: Build) -> None:
    """A stone quay with a crane, cargo and moored boats."""
    st, stone = b.style, None
    stone = b.aged(st.stone)
    n, d = b.pick(6, 10, 15), b.pick(5, 7, 9)
    b.fill(-n, -4, 0, n, 0, d, stone), b.fill(-n, 0, 1, n, 0, d - 1, "smooth_stone"), b.fill(-n, 1, 0, n, 3, d, "air")
    arms = [-n, n] if b.size != "small" else [n]
    for x in arms:                         # moles that embrace the basin
        s = 1 if x > 0 else -1
        b.fill(x, -4, d, x - 2 * s, 0, d + b.pick(5, 8, 12), stone), b.fill(x, 1, d, x - 2 * s, 2, d + b.pick(5, 8, 12), "air")
        z = d + b.pick(5, 8, 12)
        b.fill(x, 1, z, x - 2 * s, 2, z - 2, stone), b.set(x - s, 3, z - 1, "sea_lantern"), b.set(x - s, 4, z - 1, b.slab(st.stone))
    x = -n + 3                             # the crane
    b.fill(x, 1, d - 2, x, b.pick(6, 8, 10), d - 2, b.post())
    h = b.pick(6, 8, 10)
    b.fill(x, h, d - 5, x, h, d + 3, b.post("z")), line(b, (x, h - 3, d - 2), (x, h, d + 1), b.fence())
    b.set(x, h - 1, d + 3, "chain[axis=y]"), b.set(x, h - 2, d + 3, "chain[axis=y]"), b.set(x, h - 3, d + 3, "barrel[facing=up]")
    b.fill(x, h - 1, d - 5, x, h - 1, d - 4, B.full(st.stone))
    for _ in range(b.pick(5, 9, 16)):      # cargo
        x, z = b.rng.randint(-n + 1, n - 1), b.rng.randint(1, 3)
        for y in range(1, b.rng.randint(2, 4)):
            if b.empty(x, y, z) and not b.empty(x, y - 1, z):
                b.barrel(x, y, z, "up", "shipwreck_supply") if b.chance(.3) else b.set(x, y, z, b.rng.choice(("barrel[facing=up]", B.stripped("oak") + "[axis=x]", "hay_block[axis=y]", st.dye + "_wool", "composter")))
    for x in range(-n + 2, n, 4):
        b.set(x, 1, d, "stone_brick_wall"), b.fill(x, -3, d + 1, x, 0, d + 1, "ladder[facing=south,waterlogged=true]")
        b.set(x, 0, d + 1, "ladder[facing=south]")
    for i, x in enumerate(range(-n + 5, n - 5, 6)):
        boat(b, x, 0, d + 3, ("oak", "spruce", "birch")[i % 3])
    for x in (-n + 1, n - 1):
        b.set(x, 1, d - 1, b.fence()), b.set(x, 2, d - 1, b.fence()), b.lamp(x, 3, d - 1)


@kind("buoy", SEA, "surface")
def buoy(b: Build) -> None:
    """A light, a bell or a weather station that floats at its chain."""
    r, h = b.pick(2, 3, 4), b.pick(6, 9, 13)
    what = b.rng.choice(("light", "bell", "weather"))
    a, c = b.rng.choice((("red", "white"), ("lime", "white"), ("yellow", "black"), ("orange", "gray")))
    b.disc(0, 0, r, -1, 1, a + "_concrete"), b.disc(0, 0, r, 0, 0, c + "_concrete"), b.disc(0, 0, r - 1, -2, -2, "gray_concrete")
    b.fill(0, -b.pick(6, 9, 12), 0, 0, -3, 0, "chain[axis=y,waterlogged=true]")
    b.disc(0, 0, 1, -b.pick(6, 9, 12) - 1, -b.pick(6, 9, 12) - 1, "deepslate_bricks")
    for y in range(2, h):
        q = max(1, round((r - 1) * (1 - y / h) + .4))
        for sx in (-q, q):
            for sz in (-q, q):
                b.set(sx, y, sz, (a if y % 4 < 2 else c) + "_concrete")
        if y % 4 == 1:
            b.ring(-q, -q, q, q, y, y, "iron_bars")
    b.fill(-1, h, -1, 1, h, 1, a + "_concrete")
    if what == "light":
        b.set(0, h + 1, 0, "sea_lantern"), b.ring(-1, -1, 1, 1, h + 1, h + 1, "iron_bars"), b.fill(-1, h + 2, -1, 1, h + 2, 1, a + "_concrete"), b.set(0, h + 3, 0, "lightning_rod[facing=up]")
    elif what == "bell":
        b.set(0, h - 1, 0, "bell[attachment=ceiling,facing=north]"), b.lamp(0, h + 1, 0)
    else:
        b.set(0, h + 1, 0, "daylight_detector[inverted=false,power=0]"), b.set(1, h + 1, 0, "lightning_rod[facing=up]"), b.set(-1, h + 1, 0, "iron_bars"), b.set(-1, h + 2, 0, "white_wool")
    for y in range(-1, 2):
        b.set(0, y, r + 1, "ladder[facing=south%s]" % (",waterlogged=true" if y < 1 else ""))


@kind("sea_stacks", ("ocean", "beach", "mountains"), "surface")
def sea_stacks(b: Build) -> None:
    """Rocks that the waves have left standing, with an arch and birds' nests."""
    r, stone = b.pick(6, 9, 13), rock(b)
    f = waves(b, 4)
    spots = [(0, 0, b.pick(8, 12, 18), b.pick(2, 3, 4))]
    for i in range(b.pick(2, 4, 7)):
        a = i * 2.4 + b.rng.uniform(-.3, .3)
        far = r * b.rng.uniform(.55, .85)
        spots.append((round(math.cos(a) * far), round(math.sin(a) * far), b.rng.randint(3, b.pick(6, 9, 13)), b.rng.uniform(1.2, b.pick(1.6, 2.2, 2.8))))
    for x, z, high, q in spots:
        for y in range(-4, high + 1):
            w = q * (1.25 if y < 0 else .8 if y < 3 else 1 + .15 * math.sin(y)) * (1 if y < high - 1 else .7)
            for dx in range(-7, 8):
                for dz in range(-7, 8):
                    if math.hypot(dx, dz) <= w + .8 * (f(x + dx + y, z + dz) - .4):
                        b.set(x + dx, y, z + dz, b.mix(stone))
        if b.style.key != "frozen_ocean":
            b.set(x, high, z, "grass_block"), b.set(x, high + 1, z, b.rng.choice(("short_grass", "fern", "poppy")))
    if b.size != "small":
        x, z, high, q = spots[1]
        line(b, (0, high * .75, 0), (x, high * .75, z), b.mix(stone), 1.1, keep=True)
    for x, z, high, q in spots[1:3]:
        b.set(x, high, z, b.mix(stone)), b.set(x, high + 1, z, "hay_block[axis=y]"), b.set(x, high + 2, z, "turtle_egg[eggs=%d]" % b.rng.randint(1, 4))
    boulder(b, spots[-1][0] + 1, 0, spots[-1][1], 1.5, stone)


@kind("whale", ("ocean",), "surface")
def whale(b: Build) -> None:
    """A great whale that comes up for breath."""
    k = b.pick(.6, .85, 1.15)
    dark, pale = b.rng.choice((("blue_terracotta", "white_terracotta"), ("gray_concrete", "white_concrete"), ("cyan_terracotta", "light_gray_concrete"), ("black_concrete", "white_concrete")))
    orca = dark == "black_concrete"
    long = 11 * k

    def skin(x, y, z):
        if y < -1.4 * k and z > -long * .5:
            return pale if (x % 2 or orca) else "light_gray_concrete"
        return dark
    parts = [(0, 0, z * k, (4.2 * math.sqrt(max(.02, 1 - ((z - 3) / 10) ** 2)) if z > -4 else 4.2 * math.sqrt(.51) * (1 - (-4 - z) / 11)) * k,
              (3.4 * math.sqrt(max(.02, 1 - ((z - 3) / 10) ** 2)) if z > -4 else 3.4 * math.sqrt(.51) * (1 - (-4 - z) / 11)) * k, .8) for z in range(-12, 13)]
    shape(b, parts, skin)
    tz = round(-12 * k)
    for s in (-1, 1):                      # flukes and fins
        for i in range(round(4 * k) + 1):
            b.fill(s * i, 1 + i // 2, tz - 1 - i // 2, s * i, 1 + i // 2, tz + 1 - i // 2, dark)
            b.fill(s * (round(3.4 * k) + i), -1 - i // 2, round(3 * k), s * (round(3.4 * k) + i), -1 - i // 2, round(3 * k) + 2, dark)
        b.set(s * round(3.6 * k), round(.6 * k), round(7 * k), pale), b.set(s * (round(3.6 * k)), round(.6 * k), round(7 * k) + 1, "black_concrete")
    if orca:
        for i in range(round(4 * k) + 1):
            b.fill(0, 3, -1 + i, 0, 3 + round(4 * k) - i, -1 + i, dark)
    y = max(p[1] for p in b.cells if p[0] == 0 and p[2] == round(6 * k))
    for i in range(1, b.pick(3, 5, 7)):    # the spout
        b.set(0, y + i, round(6 * k), "light_blue_stained_glass")
    y += b.pick(3, 5, 7)
    for dx, _, dz in B.SIDES.values():
        b.set(dx, y - 1, round(6 * k) + dz, "white_stained_glass"), b.set(dx * 2, y - 2, round(6 * k) + dz * 2, "white_stained_glass_pane") if k > .8 else None


@kind("sea_turtle", ("ocean", "beach"), "surface")
def sea_turtle(b: Build) -> None:
    """A giant turtle that carries a small island on its back."""
    k = b.pick(.6, .9, 1.25)
    r, q = 7 * k, 8.5 * k
    for x in range(-math.ceil(r), math.ceil(r) + 1):
        for z in range(-math.ceil(q), math.ceil(q) + 1):
            d = math.hypot(x / r, z / q)
            if d > 1:
                continue
            top = round(4.4 * k * math.sqrt(1 - d * d))
            for y in range(-1, top + 1):
                line_ = (round(x / (2.5 * k)) + round(z / (3 * k))) % 2
                b.set(x, y, z, "brown_terracotta" if d > .88 else "green_terracotta" if line_ else "green_concrete")
            b.set(x, -2, z, "yellow_terracotta") if d < .9 else None
            if d < .55:
                b.set(x, top, z, "grass_block" if b.style.key != "frozen_ocean" else "snow_block")
                if b.chance(.3) and b.style.key != "frozen_ocean":
                    b.set(x, top + 1, z, b.rng.choice(("short_grass", "fern", "poppy", "dandelion")))
    zf = round(q)
    shape(b, [(0, 1 * k, zf + 2 * k, 1.9 * k, 1.7 * k, 2.6 * k)], lambda x, y, z: "lime_terracotta")
    for s in (-1, 1):
        b.set(s * round(1.9 * k), round(1.6 * k), zf + round(3 * k), "black_concrete")
        for t in range(round(7 * k)):      # flippers
            w = max(0, round((1.8 - t * .22 / k) * k))
            for d in range(-w, w + 1):
                b.set(s * (round(r * .7) + t), -1 + (t > 3 * k), round(q * .5) + d - round(t * .5), "lime_terracotta")
                if t < 4 * k:
                    b.set(s * (round(r * .55) + t), -1, -round(q * .7) + d - round(t * .4), "lime_terracotta")
    top = round(4.4 * k)
    b.set(0, top + 1, 0, "air")
    if b.size == "large":
        x0, z0 = -2, -2
        b.fill(x0, top, z0, 2, top, 2, "grass_block" if b.style.key != "frozen_ocean" else "snow_block"), b.fill(x0, top + 1, z0, 2, top + 5, 2, "air")
        b.fill(x0, top + 1, z0, 2, top + 3, 2, "oak_planks"), b.fill(-1, top + 1, -1, 1, top + 3, 1, "air"), hip(b, -2, -2, 2, 2, top + 4, "spruce", "dark_oak")
        b.door(0, top + 1, 2), b.bed(-1, top + 1, 0, "north"), b.chest(1, top + 1, -1, "south", FISH), b.lamp(0, top + 3, 0, hanging=True)
    elif b.style.key != "frozen_ocean":
        tree(b, 0, 0, top + 1, 5)


@kind("jellyfish", ("ocean",), "seabed")
def jellyfish(b: Build) -> None:
    """Glowing jellyfish that drift above the bottom."""
    r = b.pick(5, 8, 12)
    for x, z in round_cells(r):
        b.set(x, 0, z, "sand")
    dyes = b.rng.sample(("pink", "light_blue", "purple", "magenta", "white", "cyan"), 3)
    for i in range(b.pick(1, 3, 6)):
        a, far = i * 2.2, 0 if i == 0 else r * b.rng.uniform(.5, .75)
        x, z = round(math.cos(a) * far), round(math.sin(a) * far)
        q = b.pick(2.4, 3.2, 4.4) if i == 0 else b.rng.uniform(1.3, b.pick(1.5, 2, 2.6))
        arms = round(q * 2.4)
        y = arms + 1 + (b.rng.randint(1, b.pick(2, 5, 9)) if i else 1)
        dye = dyes[i % 3]
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                for dy in range(0, 6):
                    d = math.hypot(dx, dy * 1.15, dz)
                    if d <= q + .3:
                        b.set(x + dx, y + dy, z + dz, dye + "_stained_glass" if d > q - .8 else "sea_lantern" if d < 1.2 else dye + "_stained_glass")
        for k in range(8 if q > 2 else 4):
            t = k * 6.283 / (8 if q > 2 else 4)
            px, pz = x + round(math.cos(t) * (q - .4)), z + round(math.sin(t) * (q - .4))
            for dy in range(1, b.rng.randint(2, arms) + 1):
                b.set(px, y - dy, pz, dye + ("_stained_glass" if dy % 2 else "_wool"))
        b.fill(x, 1, z, x, y - 1, z, "chain[axis=y]") if i == 0 else b.fill(x, 1, z, x, y - 1, z, "kelp_plant")
    seabed(b, 1)


@kind("octopus", ("ocean",), "seabed")
def octopus(b: Build) -> None:
    """An octopus that sits on a chest; its arms curl over the sand."""
    k = b.pick(.6, .9, 1.3)
    skin, light = b.rng.choice((("red_terracotta", "pink_terracotta"), ("purple_concrete", "magenta_terracotta"), ("orange_terracotta", "yellow_terracotta"), ("blue_terracotta", "light_blue_terracotta")))
    reach = b.pick(6, 9, 13)
    for x, z in round_cells(reach + 1):
        b.set(x, 0, z, "sand")
    y0 = round(3.5 * k) + 1
    shape(b, [(0, y0 + 2.6 * k, -1 * k, 3.2 * k, 4 * k, 3.4 * k), (0, y0, 0, 2.8 * k, 2 * k, 2.8 * k)], lambda x, y, z: light if b.chance(.12) else skin)
    for i in range(8):
        a, curl = i * 6.283 / 8 + .39, b.rng.choice((-1, 1)) * b.rng.uniform(.5, 1.2)
        last = None
        for t in range(0, 25):
            u = t / 24
            ang = a + curl * u * u * 1.6
            far = 1.5 * k + (reach - 1.5 * k) * u
            p = (math.cos(ang) * far, max(1, y0 * (1 - u * 2.4) + (2.6 * k if u > .85 else 0) + math.sin(u * 9) * .8), math.sin(ang) * far)
            if last:
                line(b, last, p, skin if t % 5 else light, max(0, (1 - u) * .9 * k - .2))
            last = p
    for s in (-1, 1):                      # eyes
        b.set(s * round(1.7 * k), y0 + round(1.5 * k), round(3 * k), "white_concrete"), b.set(s * round(1.7 * k), y0 + round(1.5 * k), round(3 * k) + 1, "black_concrete")
    b.fill(0, 0, 0, 0, 0, 0, "gold_block"), b.chest(0, 1, 0, "south", "buried_treasure"), b.set(0, 2, 0, "water")
    b.set(1, 1, 0, "gold_block"), b.set(-1, 1, 0, "raw_gold_block")
    seabed(b, 1)


# ---------------------------------------------------------------------------
# at the bottom
# ---------------------------------------------------------------------------
@kind("kelp_forest", ("ocean", "beach"), "seabed")
def kelp_forest(b: Build) -> None:
    """Kelp as high as trees between mossy rocks."""
    r, f = b.pick(6, 9, 14), waves(b, 5)
    for x, z in round_cells(r, 1, b):
        y = round(1.6 * f(x, z) * (1 - math.hypot(x, z) / (r + 2)))
        b.fill(x, 0, z, x, y, z, "sand" if f(z, x) > .4 else "gravel")
        if f(x * 3, z * 3) > .42 and b.chance(.5):
            top = y + b.rng.randint(b.pick(4, 6, 8), b.pick(9, 15, 24))
            b.fill(x, y + 1, z, x, top - 1, z, "kelp_plant"), b.set(x, top, z, "kelp[age=25]")
        elif b.chance(.4):
            sea_plant(b, x, y + 1, z)
    for _ in range(b.pick(2, 4, 7)):
        a, far = b.rng.uniform(0, 6.3), b.rng.uniform(.2, .8) * r
        boulder(b, round(math.cos(a) * far), 0, round(math.sin(a) * far), b.rng.uniform(1, b.pick(1.5, 2.2, 3)), (("mossy_cobblestone", 2), ("stone", 2), ("prismarine", 1)))
    fish = "salmon" if b.style.key == "frozen_ocean" else "cod"
    for _ in range(b.pick(1, 3, 5)):
        x, z = b.rng.randint(-r // 2, r // 2), b.rng.randint(-r // 2, r // 2)
        if b.empty(x, 5, z):
            b.set(x, 5, z, "water"), b.entity(x, 5, z, fish, b.rng.randrange(360))


@kind("sea_vents", ("ocean",), "seabed")
def sea_vents(b: Build) -> None:
    """Black chimneys on the sea floor that bubble above hot rock."""
    r, f = b.pick(5, 8, 12), waves(b, 4)
    for x, z in round_cells(r, 1, b):
        b.set(x, 0, z, "magma_block" if f(x, z) > .7 else b.rng.choice(("basalt[axis=y]", "blackstone", "tuff", "gravel")))
    for i in range(b.pick(2, 4, 8)):
        a, far = i * 2.4, r * (0 if i == 0 else b.rng.uniform(.45, .8))
        cx, cz, h = round(math.cos(a) * far), round(math.sin(a) * far), b.rng.randint(4, b.pick(6, 9, 13)) + (3 if i == 0 else 0)
        for y in range(0, h + 1):
            q = (b.pick(1.8, 2.2, 2.8) if i == 0 else 1.6) * (1 - .55 * y / h)
            b.disc(cx, cz, max(1, q), y, y, (("basalt[axis=y]", 3), ("blackstone", 2), ("tuff", 1), ("raw_copper_block", .3), ("raw_iron_block", .2)))
        b.set(cx, h, cz, "magma_block")          # the game makes the bubbles
        for k in range(4):                 # tube worms
            x, z = cx + b.rng.randint(-3, 3), cz + b.rng.randint(-3, 3)
            if (x, 0, z) in b.cells and b.empty(x, 1, z):
                t = b.rng.randint(1, 3)
                b.fill(x, 1, z, x, t, z, "bone_block[axis=y]"), b.set(x, t + 1, z, "fire_coral_block" if b.style.key != "frozen_ocean" else "red_wool")
    seabed(b, 2, .06)


@kind("mermaid_palace", ("ocean",), "seabed")
def mermaid_palace(b: Build) -> None:
    """Towers of prismarine with domes of shell, open to the sea."""
    r, h = b.pick(3, 4, 5), b.pick(5, 7, 9)
    far = r + b.pick(4, 5, 8)
    skin, trim = b.rng.choice((("prismarine_bricks", "dark_prismarine"), ("purpur_block", "smooth_quartz"), ("smooth_quartz", "prismarine_bricks"), ("pink_terracotta", "smooth_quartz")))
    roof = b.rng.choice(("pink_glazed_terracotta", "magenta_concrete", "cyan_concrete", "brain_coral_block" if b.style.key != "frozen_ocean" else "blue_ice"))
    b.disc(0, 0, r + 2, 0, 0, trim)

    def spire(cx, cz, q, top, big=False):
        b.disc(cx, cz, q + 1, 0, 0, trim), b.disc(cx, cz, q, 1, top, skin, inner=q - .9), b.disc(cx, cz, q + 1, top + 1, top + 1, trim)
        for y in range(3, top, 4):
            for dx, _, dz in B.SIDES.values():
                b.set(cx + dx * q, y, cz + dz * q, "sea_lantern")
        for y in range(0, math.ceil(q * 1.6) + 1):
            w = (q + .6) * max(0, math.cos(y / (q * 1.6 + .6) * 1.5)) ** .8
            b.disc(cx, cz, w, top + 2 + y, top + 2 + y, roof if y % 2 else trim)
        y = top + 3 + math.ceil(q * 1.6)
        b.set(cx, y, cz, trim), b.set(cx, y + 1, cz, "sea_lantern"), b.set(cx, y + 2, cz, "end_rod[facing=up]") if big else None
    spire(0, 0, r, h + b.pick(1, 3, 5), True)
    n = b.pick(2, 4, 4)
    for i in range(n):
        a = i * 6.283 / n + (.785 if n == 4 else 0)
        x, z = round(math.cos(a) * far), round(math.sin(a) * far)
        spire(x, z, b.pick(1, 2, 2), h - b.pick(1, 2, 3))
        for t in range(0, 21):             # arches between them
            u = t / 20
            y = 2 + round(math.sin(u * 3.14) * b.pick(2, 3, 4))
            line(b, (x * u, y, z * u), (x * u, y, z * u), trim) if math.hypot(x * u, z * u) > r + .5 and math.hypot(x * (1 - u), z * (1 - u)) > 2 else None
    b.fill(-1, 1, r - 1, 1, 3, r + 1, "air"), b.fill(0, 4, r, 0, 4, r, "sea_lantern")
    b.fill(-1, 1, -r + 1, 1, 1, -r + 1, trim), b.set(0, 1, -r + 2, "quartz_stairs[facing=north,half=bottom,waterlogged=true]"), b.set(0, 2, -r + 1, "gold_block")
    b.chest(-1, 1, -r + 2, "south", RUIN), b.chest(1, 1, -r + 2, "south", RUIN)
    for i, x in enumerate((-r - 2, r + 2)):
        for z in (r + 1,):
            b.set(x, 1, z, (CORALS[i] + "_coral_block") if b.style.key != "frozen_ocean" else "blue_ice")
    seabed(b, 2, .25)


@kind("sunken_statue", ("ocean", "beach"), "seabed")
def sunken_statue(b: Build) -> None:
    """The head and the hand of a giant that once stood by the shore."""
    k = b.pick(.7, 1, 1.45)
    stone = [("stone_bricks", 3), ("mossy_stone_bricks", 2), ("cracked_stone_bricks", 1), ("prismarine", 1)]
    if b.chance(.4) and b.style.ground == "sand":
        stone = [("smooth_sandstone", 3), ("cut_sandstone", 2), ("prismarine", 1)]
    y = round(3 * k)
    shape(b, [(0, y + 1, 0, 4 * k, 5.5 * k, 4.4 * k)], lambda *_: b.mix(stone))
    zf = round(4.4 * k)
    b.fill(0, y - round(k), zf - 1, 0, y + round(2 * k), zf + round(k), "stone_bricks")               # nose
    for s in (-1, 1):
        x = s * max(2, round(1.8 * k))
        b.fill(x, y + round(1.6 * k), zf - 2, x, y + round(1.6 * k) + (k > 1), zf + 1, "air"), b.set(x, y + round(1.6 * k), zf - 2, "sea_lantern")
        b.fill(x - (s < 0), y + round(2.8 * k), zf - 1, x + (s > 0), y + round(2.8 * k), zf, b.mix(stone))
    b.fill(-round(1.5 * k), y - round(2.2 * k), zf - 1, round(1.5 * k), y - round(2.2 * k), zf + 1, "air")
    for i in range(12):                    # a crown of rays
        a = i * 6.283 / 12
        p = (math.cos(a) * 3.6 * k, y + 4.6 * k, math.sin(a) * 3.8 * k)
        line(b, p, (p[0] * 1.15, p[1] + (2 + i % 2) * k, p[2] * 1.15), "gold_block" if i % 3 == 0 else "raw_gold_block")
    x0 = round(4 * k) + b.pick(2, 3, 4)    # the hand reaches out of the sand
    b.fill(x0, 0, 0, x0 + round(2 * k), round(2.5 * k), round(k), stone)
    for i in range(3):
        b.fill(x0 + i * max(1, round(k)), round(2.5 * k), 0, x0 + i * max(1, round(k)), round((4.5 + (i == 1)) * k), 0, b.mix(stone))
    b.chest(-x0 + 1, 1, 2, "south", RUIN), b.set(-x0, 1, 2, "gold_block")
    for i in range(b.pick(1, 2, 4)):
        column(b, -x0 - i % 2 * 2, -2 - i * 2, 1, b.rng.randint(2, 6), "stone_bricks")
    seabed(b, 2, .25)


@kind("sunken_village", ("ocean",), "seabed")
def sunken_village(b: Build) -> None:
    """Houses that the sea has taken, a street and a bell."""
    n = b.pick(1, 2, 3)
    q = 7
    for i in range(n):
        for j in range(b.pick(2, 2, 3)):
            if n == 3 and i == j == 1:
                b.fill(q + 3, 0, q + 3, q + 7, 0, q + 7, "stone_bricks"), b.ring(q + 4, q + 4, q + 6, q + 6, 1, 1, "stone_brick_wall[waterlogged=true]")
                for x in (q + 4, q + 6):
                    b.fill(x, 1, q + 5, x, 4, q + 5, "stripped_oak_log[axis=y]")
                b.fill(q + 4, 5, q + 5, q + 6, 5, q + 5, "stripped_oak_log[axis=x]"), b.set(q + 5, 4, q + 5, "bell[attachment=ceiling,facing=north]")
                continue
            x0, z0 = i * (q + 3), j * (q + 3)
            w, d, h = b.rng.randint(5, 6), b.rng.randint(5, 6), b.rng.randint(3, 4)
            wall = b.rng.choice(([("cobblestone", 2), ("mossy_cobblestone", 2), ("prismarine", 1)], [("stone_bricks", 2), ("mossy_stone_bricks", 2), ("cracked_stone_bricks", 1)], [("oak_planks", 3), ("stripped_oak_log[axis=y]", 1), ("mossy_cobblestone", 1)]))
            b.fill(x0, 0, z0, x0 + w, 0, z0 + d, wall), b.ring(x0, z0, x0 + w, z0 + d, 1, h, wall)
            for x in (x0, x0 + w):
                for z in (z0, z0 + d):
                    b.fill(x, 1, z, x, h, z, "oak_log[axis=y]")
            m = x0 + w // 2
            b.fill(m, 1, z0 + d, m, 2, z0 + d, "air"), b.fill(x0, 2, z0 + 2, x0, 2, z0 + 3, "air"), b.fill(x0 + w, 2, z0 + 2, x0 + w, 2, z0 + 3, "air")
            for t in range(0, w // 2 + 1):     # half a roof is left
                for z in range(z0 - 1, z0 + d + 2):
                    if b.chance(.72):
                        b.set(x0 + t, h + 1 + t, z, "dark_oak_planks"), b.set(x0 + w - t, h + 1 + t, z, "dark_oak_planks") if b.chance(.8) else None
            for _ in range(b.pick(4, 7, 9)):
                p = (x0 + b.rng.randint(0, w), b.rng.randint(2, h), z0 + b.rng.randint(0, d))
                b.set(*p, "air")
            b.barrel(x0 + 1, 1, z0 + 1, "up", RUIN) if j else b.chest(x0 + 1, 1, z0 + 1, "south", RUIN)
            b.set(x0 + w - 1, 1, z0 + 1, b.rng.choice(("crafting_table", "sea_lantern", "decorated_pot", "stonecutter")))
    x0, _, z0, x1, _, z1 = b.bounds()
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, 0, z) not in b.cells and b.chance(.35):
                b.set(x, 0, z, b.rng.choice(("cobblestone", "gravel", "mossy_cobblestone")))
    seabed(b, 1, .2)


@kind("giant_anchor", SEA, "seabed")
def giant_anchor(b: Build) -> None:
    """The anchor of a ship nobody has seen, with its chain."""
    k = b.pick(.6, 1, 1.5)
    stuff = b.rng.choice(([("polished_deepslate", 3), ("deepslate_tiles", 1)], [("oxidized_copper", 2), ("weathered_copper", 1), ("exposed_copper", .5)], [("brown_terracotta", 4), ("brown_concrete", 1), ("terracotta", 1)]))
    lean, h = b.rng.uniform(-.35, .35), 13 * k
    at = lambda x, y: (x * math.cos(lean) - y * math.sin(lean), y * math.cos(lean) + x * math.sin(lean) + 1, 0)  # noqa: E731

    def bar(p, q, r):
        n = max(1, round(max(abs(q[0] - p[0]), abs(q[1] - p[1])) * 2))
        for i in range(n + 1):
            x, y = (p[j] + (q[j] - p[j]) * i / n for j in (0, 1))
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    for z in range(-round(r), round(r) + 1):
                        if math.hypot(dx, dy) <= r + .2 and round(y) + dy >= 0:
                            b.set(round(x) + dx, round(y) + dy, z, b.mix(stuff))
    bar(at(0, 0), at(0, h), .6 * k)
    bar(at(-4 * k, h * .8), at(4 * k, h * .8), .5 * k)
    last = None
    for i in range(-10, 11):
        a = i / 10 * 1.25
        p = at(math.sin(a) * 6.5 * k, 6 * k - math.cos(a) * 6 * k)
        if last:
            bar(last, p, .6 * k)
        last = p
    for s in (-1, 1):
        p = at(s * 6.2 * k, 4.2 * k)
        bar(p, (p[0] - s * 1.5 * k, p[1] - .2, 0), .9 * k)
    top = at(0, h + 1.2 * k)
    for i in range(12):
        a = i * 6.283 / 12
        b.set(round(top[0] + math.cos(a) * 1.3 * k), round(top[1] + math.sin(a) * 1.3 * k), 0, b.mix(stuff))
    n = b.pick(5, 8, 12)                   # the chain lies on the sand
    p = (top[0], top[1])
    for i in range(1, n * 2 + 1):
        t = i / 2
        q = (p[0] + t * .75, max(1, p[1] - t * t * .35))
        z = round(1.4 * math.sin(t * .7))
        line(b, (q[0], q[1], z), (q[0], q[1], z), "polished_deepslate" if i % 4 < 2 else "deepslate_bricks")
        b.fill(round(q[0]), 1, z, round(q[0]), 1, z, "polished_deepslate") if q[1] <= 1 else None
    b.chest(-2, 1, 2, "south", WRECK)
    x0, _, z0, x1, _, z1 = b.bounds()
    for x in range(x0, x1 + 1):
        for z in range(z0 - 2, z1 + 3):
            b.set(x, 0, z, "sand") if (x, 0, z) not in b.cells else None
    seabed(b, 2, .2)
