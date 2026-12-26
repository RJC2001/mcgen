"""A thousand and one nights: domes, bazaars, lamps and carpets that fly."""

from __future__ import annotations

import math

from .build import Build
from .kinds import kind
from .kit import hall, keep_, tower
from .parts import Room, battlement, furnish, surroundings
from .shapes import blob, line, pool, round_cells

SANDS = ("desert", "savanna", "badlands", "beach")
STORE, GOLD = "desert_pyramid", "buried_treasure"
WHITE = [("smooth_quartz", 6), ("white_terracotta", 2)]
CLAY = [("white_terracotta", 4), ("yellow_terracotta", 1)]
TILE = ("cyan_glazed_terracotta", "light_blue_glazed_terracotta", "blue_glazed_terracotta")


def palm(b: Build, x, z, y: int = 1, high: int = 6) -> None:
    b.set(x, y - 1, z, b.style.ground)
    for i in range(high):
        b.set(x + (i > high * .6), y + i, z, "jungle_log[axis=y]")
    x += 1
    b.set(x, y + high, z, "jungle_leaves")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.set(x + dx, y + high, z + dz, "jungle_leaves", keep=True), b.set(x + 2 * dx, y + high, z + 2 * dz, "jungle_leaves", keep=True), b.set(x + 3 * dx, y + high - 1, z + 3 * dz, "jungle_leaves", keep=True)


def onion(b: Build, cx, y, cz, r: float, stuff, tip: str = "gold_block") -> int:
    """A dome that swells and then runs to a point."""
    h = max(3, round(r * 2.3))
    for i in range(h + 1):
        t = i / h
        q = r * (1 + .28 * math.sin(t * 3.6)) * (1 - t ** 2.4)
        b.disc(cx, cz, max(0, q), y + i, y + i, stuff)
    b.set(cx, y + h + 1, cz, tip), b.set(cx, y + h + 2, cz, "lightning_rod[facing=up]")
    return y + h + 2


def pointed(b: Build, x, y1, z0, z1, half: int = 1, frame: str = "") -> None:
    """A way in with a point at the top."""
    for z in range(z0, z1 + 1):
        if frame:
            b.fill(x - half - 1, 1, z, x + half + 1, y1 + 2, z, frame)
        b.fill(x - half, 1, z, x + half, y1, z, "air")
        for i in range(half):
            b.fill(x - half + 1 + i, y1 + 1 + i, z, x + half - 1 - i, y1 + 1 + i, z, "air")


@kind("sultan_palace", SANDS)
def sultan_palace(b: Build) -> None:
    """A golden dome between four towers and a pool before the steps."""
    q, h = b.pick((5, 6), (6, 8), (8, 9))
    b.fill(-q - 3, 0, -q - 3, q + 3, 0, q + 2, "smooth_quartz")
    room = keep_(b, -q, -q, q, q, 0, h, WHITE, "polished_diorite", False)
    battlement(b, -q, -q, q, q, h + 1, "smooth_quartz")
    b.ring(-q, -q, q, q, h - 1, h - 1, TILE[0])
    for s in range(-q + 2, q - 1, 3):
        for x, z in ((s, -q), (-q, s), (q, s), (s, q)):
            if not (z == q and abs(x) < 3):
                b.fill(x, 2, z, x, 4, z, "light_blue_stained_glass_pane"), b.set(x, 5, z, "blue_terracotta")
    r = q - 2
    b.disc(0, 0, r, h + 1, h + 2, "smooth_quartz"), b.disc(0, 0, r - .9, h, h + 2, "air"), onion(b, 0, h + 3, 0, r - .4, "yellow_terracotta" if b.chance(.3) else "waxed_oxidized_cut_copper")
    b.fill(0, h + 2, 0, 0, h + 3, 0, "waxed_oxidized_cut_copper"), b.set(0, h + 1, 0, "chain[axis=y]"), b.set(0, h, 0, "chain[axis=y]"), b.set(0, h - 1, 0, "lantern[hanging=true]"), b.disc(0, 0, r, h + 3, h + 3, "smooth_quartz")
    top = h + b.pick(4, 6, 8)
    for x in (-q - 2, q + 2):              # minarets
        for z in (-q - 2, q + 1):
            b.disc(x, z, 1.4, 0, top, WHITE), b.disc(x, z, 2.2, top - 2, top - 2, "smooth_quartz"), b.disc(x, z, 1.4, top // 2, top // 2, TILE[1]), onion(b, x, top + 1, z, 1.2, "waxed_oxidized_cut_copper")
    pointed(b, 0, 3, q, q, 1, TILE[2]), hall(b, room, 0, q - 1), hall(b, room, 1, q - 1), hall(b, room, -1, q - 1)
    b.fill(-1, 1, -q + 1, 1, 1, -q + 2, "smooth_quartz"), b.set(0, 2, -q + 1, "red_wool"), b.fill(-1, 2, -q + 1, -1, 3, -q + 1, "gold_block")
    b.fill(1, 2, -q + 1, 1, 3, -q + 1, "gold_block"), b.set(0, 3, -q + 1, "red_wool"), room.keep(0, -q + 1, 2)
    b.fill(0, 1, -q + 3, 0, 1, q - 1, "red_carpet")
    for z in range(-q + 3, q):
        room.keep(0, z)
    furnish(room, ["chest:" + GOLD, "plant", "seat", "pots", "chest:" + STORE, "banner:orange", "plant", "pots", "bed:magenta", "shelf"][:b.pick(6, 8, 10)])
    b.entry = (0, q + 3)
    k = b.pick(1, 2, 2)
    if q + 3 + 6 - (-q - 4) < 31:
        b.fill(-k - 1, 0, q + 4, k + 1, 0, q + 9, "smooth_quartz"), pool(b, [(x, z) for x in range(-k, k + 1) for z in range(q + 5, q + 9)], 0, "water", "cyan_terracotta"), palm(b, -k - 4, q + 6), palm(b, k + 3, q + 6)
        b.fill(-k, 0, q + 7, k, 0, q + 7, "smooth_quartz")
    surroundings(b, 1, lamps=0)


@kind("minaret", SANDS)
def minaret(b: Build) -> None:
    """A slim tower with two balconies and a dome like a drop."""
    r, h = b.pick((2, 12), (2, 15), (3, 17))
    b.fill(-r - 2, 0, -r - 2, r + 2, 2, r + 2, CLAY), b.ring(-r - 2, -r - 2, r + 2, r + 2, 2, 2, TILE[0])
    tower(b, 0, 0, r, h, WHITE, "smooth_quartz", things=["chest:" + STORE, "bed:cyan", "lectern", "barrel:" + STORE, "shelf", "pots", "crafting_table", "banner:cyan"])
    b.fill(-1, 1, r, 1, 3, r + 2, CLAY), b.fill(0, 1, r, 0, 2, r + 2, "air"), b.door(0, 1, r + 2), b.set(0, 3, r + 2, TILE[1])
    for y in (round(h * .55), h):
        b.disc(0, 0, r + .8, y - 1, y - 1, "smooth_quartz", inner=r + .2), b.disc(0, 0, r + 1.6, y, y, "smooth_quartz", inner=r + .2), b.disc(0, 0, r + 1.6, y + 1, y + 1, "birch_fence", inner=r + .9)
    for y in range(4, h - 2, 4):
        b.disc(0, 0, r, y, y, TILE[y // 4 % 3], inner=r - .9)
    for y in range(h + 1, h + 4):          # an open lantern room below the dome
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if r - .9 < math.hypot(x, z) <= r + .3:
                    b.set(x, y, z, "quartz_pillar[axis=y]" if (x + z) % 2 or not x or not z else "air") if y > h + 1 else b.set(x, y, z, "smooth_quartz")
    b.disc(0, 0, r + .5, h + 4, h + 4, "smooth_quartz"), b.set(0, h + 3, 0, "lantern[hanging=true]"), onion(b, 0, h + 5, 0, r - .3, "waxed_oxidized_cut_copper")
    for y in range(1, h + 1):
        b.set(0, y, -r + 1, "ladder[facing=south]"), b.set(0, y, -r, "smooth_quartz")
    b.entry = (0, r + 3)
    surroundings(b, 3)


@kind("bazaar", SANDS)
def bazaar(b: Build) -> None:
    """Stalls under cloths of all colours, between spices and carpets."""
    n, d = b.pick((2, 3), (3, 4), (4, 4))
    w = n * 6
    z1 = 2 * d + 4
    b.fill(0, 0, 0, w, 0, z1, [("smooth_quartz", 1), ("white_terracotta", 2), ("yellow_terracotta", 1)])
    goods = ("pumpkin", "melon", "hay_block[axis=y]", "orange_wool", "cyan_wool", "honeycomb_block", "dried_kelp_block", "red_wool", "yellow_concrete_powder", "orange_concrete_powder", "red_concrete_powder", "lapis_block")
    dyes = ["red", "orange", "yellow", "cyan", "magenta", "lime", "blue", "purple"]
    b.rng.shuffle(dyes)
    for i in range(n):
        for side in (0, 1):
            x0, z0 = i * 6 + 1, side * (d + 4)
            zf, zb = (z0 + d, z0) if side == 0 else (z0, z0 + d)
            for x in (x0, x0 + 4):
                b.fill(x, 1, zf, x, 3, zf, b.fence()), b.fill(x, 1, zb, x, 4, zb, b.fence())
            for x in range(x0, x0 + 5):
                for z in range(z0, z0 + d + 1):
                    far = abs(z - zf)
                    b.set(x, 4 + (far > 1), z, (dyes[(i * 2 + side) % 8] if (x - x0) % 2 == 0 else "white") + "_wool")
                b.set(x, 1, zf, b.rng.choice(goods) if x not in (x0, x0 + 4) else b.fence()) if x != x0 + 2 else b.set(x, 1, zf, b.slab(b.style.floor, "top"))
                b.set(x, 1, zb, b.rng.choice(goods)) if x not in (x0, x0 + 4) and b.chance(.7) else None
            b.barrel(x0 + 1, 1, zb, "up", STORE)
            b.set(x0 + 2, 1, zb, "air")
    m = d + 2                              # the way through, with lights on strings
    for x in range(3, w, 6):
        for z in range(d + 1, d + 4):
            b.set(x, 4, z, "chain[axis=z]")
        b.set(x, 3, m, "lantern[hanging=true]")
    for x in (0, w):
        for z in (d, d + 4):
            b.fill(x, 1, z, x, 6, z, CLAY), b.set(x, 7, z, "gold_block")
        b.fill(x, 6, d, x, 6, d + 4, TILE[0])
    b.chest(w - 1, 1, 0, "south", "village/village_cartographer") if b.empty(w - 1, 1, 0) else None
    b.entry = None
    surroundings(b, 2)


@kind("caravanserai", SANDS)
def caravanserai(b: Build) -> None:
    """A walled inn for caravans, its rooms around a yard with a pool."""
    r, h = b.pick((8, 5), (11, 5), (14, 6))
    k = 4
    b.fill(-r, 0, -r, r, 0, r, "white_terracotta"), b.ring(-r, -r, r, r, 1, h, CLAY), battlement(b, -r, -r, r, r, h + 1, "white_terracotta")
    q = r - k
    b.fill(-r + 1, h, -r + 1, r - 1, h, r - 1, "smooth_quartz"), b.fill(-r + 1, 1, -r + 1, r - 1, h - 1, r - 1, "air"), b.fill(-q + 1, h, -q + 1, q - 1, h, q - 1, "air")
    for s in range(-q, q + 1):             # arcades to the yard
        for x, z in ((s, -q), (s, q), (-q, s), (q, s)):
            if (s + q) % 4 == 0 or abs(s) == q:
                b.fill(x, 1, z, x, h - 1, z, "quartz_pillar[axis=y]")
            b.set(x, h - 1, z, TILE[1] if (s + q) % 4 == 2 else "smooth_quartz")
    for a in range(-q, q + 1, 4):          # walls between the rooms
        for t in range(q + 1, r):
            for x, z in ((a, -t), (-t, a), (t, a)):
                b.fill(x, 1, z, x, h - 1, z, CLAY)
    for i, a in enumerate(range(-q, q - 2, 4)):
        for x0, z0, x1, z1 in ((a + 1, -r + 1, a + 3, -q - 1), (-r + 1, a + 1, -q - 1, a + 3), (q + 1, a + 1, r - 1, a + 3)):
            room = Room(b, x0, z0, x1, z1, 1, h - 1)
            furnish(room, [["bed:orange", "chest:" + STORE], ["bed:cyan", "pots"], ["barrel:" + STORE, "logs"]][(i + (x0 > 0)) % 3]), b.lamp((x0 + x1) // 2, h - 1, (z0 + z1) // 2, hanging=True)
    b.disc(0, 0, 3 if q > 5 else 2, 0, 0, "smooth_quartz"), pool(b, round_cells(2 if q > 5 else 1), 0, "water", "cyan_terracotta")
    if q > 5:
        palm(b, -q + 2, -q + 3), palm(b, q - 4, q - 3)
    b.fill(-3, 1, r - 1, 3, h + 3, r + 1, CLAY), b.fill(-1, 1, q + 1, 1, 3, r - 1, "air"), pointed(b, 0, 3, r - 1, r + 1), battlement(b, -3, r - 1, 3, r + 1, h + 4, "white_terracotta"), b.fill(-2, h + 1, r + 1, 2, h + 1, r + 1, TILE[0])
    for x in (-r, r):
        for z in (-r, r):
            b.disc(x, z, 1.4, 0, h + 3, CLAY), onion(b, x, h + 4, z, 1.2, "waxed_oxidized_cut_copper")
    b.fill(-1, 0, r + 1, 1, 0, r + 1, "white_terracotta")
    b.entry = (0, r + 2)
    surroundings(b, 1, lamps=0)


@kind("genie_lamp", SANDS)
def genie_lamp(b: Build) -> None:
    """A golden lamp, and the one who has slept in it for a thousand years."""
    k = b.pick(1, 1.4, 1.8)
    gold = [("gold_block", 5), ("raw_gold_block", .5), ("yellow_glazed_terracotta", .5)]
    b.disc(0, 0, 3 * k + 2, 0, 0, "smooth_quartz"), b.disc(0, 0, 2.2 * k, 1, 1, gold)
    cy = 1 + 2.4 * k
    blob(b, 0, cy, 0, 3.6 * k, 2 * k, 2.6 * k, gold), b.disc(0, 0, 1.6 * k, round(cy + 2 * k), round(cy + 2 * k), gold), b.set(0, round(cy + 2 * k) + 1, 0, "red_concrete")
    line(b, (3 * k, cy, 0), (5.4 * k, cy + .8 * k, 0), "gold_block", .7 * k), line(b, (5.4 * k, cy + .8 * k, 0), (6.4 * k, cy + 2 * k, 0), "gold_block", .3 * k)            # the spout
    for i in range(13):                    # the handle
        a = i / 12 * 4.4 + .9
        b.set(round(-4.4 * k + math.cos(a) * 1.7 * k), round(cy + .4 * k + math.sin(a) * 1.6 * k), 0, "gold_block")
    sx, sy = 6.4 * k, cy + 2 * k           # smoke, and the genie in it
    last, blue = (sx, sy, 0), [("light_blue_stained_glass", 2), ("light_blue_wool", 1)]
    ty = min(20, sy + 4 * k)
    for i in range(1, 9):
        t = i / 8
        now = (sx * (1 - t) + math.sin(t * 6) * 1.2 * k, sy + (ty - sy) * t, math.cos(t * 6) * k - k)
        line(b, last, now, blue, .2 + t * .8 * k)
        last = now
    x, y, z = round(last[0]), round(ty), round(last[2])
    skin = [("light_blue_concrete", 3), ("light_blue_wool", 1)]
    w, u = round(1.4 * k), round(3 * k)
    b.fill(x - w, y, z - 1, x + w, y + u, z + 1, skin), b.fill(x - w, y, z - 1, x + w, y, z + 1, "gold_block"), b.fill(x - w, y + u, z - 1, x + w, y + u, z + 1, skin)
    b.fill(x - 1, y + u + 1, z - 1, x + 1, y + u + 3, z + 1, skin), b.fill(x - 1, y + u + 4, z - 1, x + 1, y + u + 4, z + 1, "blue_wool"), b.set(x, y + u + 5, z, "gold_block")
    for s in (-1, 1):
        b.set(x + s, y + u + 2, z + 1, "white_concrete"), b.fill(x + s * (w + 1), y + u - 1, z, x + s * (w + 1), y + u, z, skin), b.fill(x + s * (w + 1), y + u - 2, z, x + s * (w + 1), y + u - 2, z + 2, "gold_block")
    b.fill(x - w, y + u - 2, z + 2, x + w, y + u - 2, z + 2, skin), b.set(x, y + u + 1, z + 1, "black_wool"), b.set(x, y + u, z + 2, "black_wool")
    b.chest(0, 1, round(2.2 * k) + 1, "south", GOLD)
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("flying_carpet", SANDS)
def flying_carpet(b: Build) -> None:
    """A carpet that rises from the roof of a house, with cushions and gold on it."""
    w, d = b.pick((7, 6), (9, 8), (11, 10))
    rooms = keep_(b, 0, 0, w, d, 0, 5, CLAY, "smooth_quartz")
    b.fill(w // 2, 1, d, w // 2, 2, d, "air"), b.door(w // 2, 1, d), hall(b, rooms, w // 2, d - 1)
    for x in (2, w - 2):
        b.set(x, 2, d, "light_blue_stained_glass"), b.set(x, 2, 0, "light_blue_stained_glass")
    furnish(rooms, ["lamp", "loom", "chest:" + STORE, "bed:magenta", "pots", "barrel:" + STORE, "table", "rug"])
    b.set(1, 5, 1, "air")
    for y in range(1, 6):
        b.set(1, y, 1, "ladder[facing=south]")
    main, edge = b.rng.choice((("red", "yellow"), ("purple", "orange"), ("blue", "yellow"), ("magenta", "cyan")))
    a, long = b.pick((2, 7), (3, 11), (4, 14))
    cx, y0 = w // 2, 9 + b.pick(0, 2, 3)
    yy = lambda i: y0 + round(1.1 * math.sin(i * .5 + 1) + i * .25) + 1  # noqa: E731
    for i in range(long):                  # it waves in the wind
        for x in range(-a, a + 1):
            y = yy(i) - 1
            z = d + 3 - i
            line_ = abs(x) == a or i in (0, long - 1)
            b.set(cx + x, y, z, (edge if line_ else "white" if abs(x) + abs(i - long // 2) in (2, 3) else main) + "_wool")
            if i in (0, long - 1) and x % 2 == 0:
                b.set(cx + x, y, z + (1 if i == 0 else -1), edge + "_wool")
    i = long // 2
    b.set(cx, yy(i), d + 3 - i, "gold_block"), b.set(cx - 1, yy(i - 1), d + 4 - i, "orange_wool"), b.set(cx + 1, yy(i + 1), d + 2 - i, "lantern")
    for x in (-a, a):        # strings that keep it from flying away
        for i in (1, long - 2):
            y, z = yy(i) - 2, d + 3 - i
            while y > 0 and b.empty(cx + x, y, z):
                b.set(cx + x, y, z, "chain[axis=y]")
                y -= 1
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("cave_of_wonders", SANDS)
def cave_of_wonders(b: Build) -> None:
    """The head of a great cat in the sand; gold lies in its throat."""
    st = b.style
    w, h = b.pick((5, 9), (7, 12), (9, 16))
    sand = [(st.ground, 1)] if "sand" in st.ground else [("packed_mud", 3), ("yellow_terracotta", 1)]
    face = [("smooth_sandstone", 4), ("yellow_terracotta", 1)] if "sand" in st.ground and st.key != "badlands" else [("orange_terracotta", 3), ("yellow_terracotta", 1)]
    deep = b.pick(6, 9, 12)
    blob(b, 0, 0, -deep // 2 - 1, w + 2, h - 1, deep // 2 + 3, face)
    blob(b, 0, h * .55, 0, w, h * .52, 3, face)
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    m, t = b.pick(2, 3, 4), b.pick(4, 5, 6)
    for z in range(-deep, 5):              # the throat
        for y in range(1, t + 1):
            b.fill(-m, y, z, m, y, z, "air")
    b.fill(-m, 0, -deep, m, 0, 5, "red_terracotta")
    f = 3
    for x in range(-m, m + 1):             # teeth
        z = next((z for z in range(5, -3, -1) if not b.empty(x, t + 1, z)), 2)
        long = 2 if abs(x) == m - 1 else 1 if abs(x) < m - 1 and x % 2 else 0
        for y in range(long):
            b.set(x, t - y, z, "bone_block[axis=y]")
    for s in (-1, 1):
        b.set(s * m, 1, 4, "bone_block[axis=y]"), b.set(s * m, 0, 4, "red_terracotta")
        e = t + b.pick(3, 4, 5)
        x = s * (m + (w > 5) - 1)
        z = next((z for z in range(6, -4, -1) if not b.empty(x, e, z)), f)
        b.set(x, e, z, "ochre_froglight[axis=z]"), b.set(x - s, e, z, "ochre_froglight[axis=z]") if w > 5 else None
        line(b, (x - 2 * s, e + 1, z + 1), (x + 2 * s, e + 2, z), "brown_terracotta")
        blob(b, s * (w - 1), h, -1, 1.6, 2.2, 1.2, face), b.set(s * (w - 1), h, 1 if w < 7 else 0, "brown_terracotta")
        for y in (t, t - 1):               # whiskers
            line(b, (s * (m + 1), y, 3), (s * (m + 4), y + 1, 4), "white_terracotta")
    nose = next((z for z in range(7, -3, -1) if not b.empty(0, t + 2, z)), f) + 1
    b.fill(-1, t + 2, nose, 1, t + 2, nose, "brown_terracotta"), b.set(0, t + 1, nose, "brown_terracotta")
    for z in range(-deep, -2):             # the hoard
        for x in range(-m, m + 1):
            if x and b.chance(.75):
                b.fill(x, 1, z, x, b.rng.choice((1, 1, 2)) if abs(x) == m else 1, z, b.rng.choices(("gold_block", "raw_gold_block", "yellow_concrete_powder", "emerald_block", "lapis_block"), (5, 2, 2, .3, .3))[0]) if abs(x) > 1 else None
    b.fill(-m, 1, -deep - 1, m, t, -deep - 1, face)
    b.set(0, 1, -deep, "smooth_quartz"), b.chest(0, 2, -deep, "south", GOLD), b.chest(1, 1, -deep + 1, "west", STORE), b.set(0, t, -deep // 2, "lantern[hanging=true]"), b.set(-m, 1, 0, "ochre_froglight[axis=y]")
    for i in range(b.pick(2, 4, 5)):
        x = b.rng.choice((-1, 1)) * b.rng.randint(m + 2, w + 3)
        b.set(x, 0, 6, b.mix(sand)), b.set(x, 1, 6, "bone_block[axis=x]" if i else "decorated_pot[facing=south]")
    b.entry = (0, 6)
    surroundings(b, 1, lamps=0)
