"""The sea once more: its great beasts, drowned kingdoms and stations of steel."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .mould import Mould
from .shapes import blob, line, rock
from .vehicles import hull
from .water import RUIN, SEA, WRECK, flood, sea_plant, seabed

DEEP = ("ocean",)
OLD = (("prismarine_bricks", 4), ("prismarine", 2), ("dark_prismarine", 1))
GLOWS = ("sea_lantern", "verdant_froglight[axis=y]", "pearlescent_froglight[axis=y]")


def still(b: Build, margin: int = 1) -> None:
    b.entry = None
    seabed(b, margin)


def reef(b: Build, f: Mould, *spots) -> None:
    """Rocks that carry what swims above them: ``(x, z, height, radius)``."""
    stone = [p for p in rock(b) if p[0] not in B.FALLING]
    for x, z, h, r in spots:
        f.ball(x, 0, z, r + .6, min(h, 1.6), r + .6, stone)
        f.bar(x, 0, z, x, h, z, stone, r * .6)


# ---------------------------------------------------------------------------
# beasts
# ---------------------------------------------------------------------------
@kind("shark", DEEP, "seabed")
def shark(b: Build) -> None:
    """A great shark on the hunt; there is something in its belly."""
    f = Mould(b, .7, 1, 1.25)
    a, belly = b.rng.choice((("gray_concrete", "white_concrete"), ("cyan_terracotta", "light_gray_concrete"), ("blue_terracotta", "white_concrete"), ("light_gray_concrete", "white_concrete")))
    y = 7
    reef(b, f, (0, 0, 4.4, 1), (1, -4, 4, .6))
    f.tube(0, y, -10, 0, .8, a, 3), f.tube(0, y, 0, 5, 3, a, 2.6), f.tube(0, y, 5, 10, 2.6, a, .7)
    for p, s in list(b.cells.items()):
        if s.name == a and p[1] < f.at(0, y, 0)[1] - 1 * f.k:
            b.set(*p, belly)
    f.wings([(0, y + 2, 2), (0, y + 7, -2), (0, y + 6, -3), (0, y + 2, -3)], a), f.wings([(2, y - 1, 2), (8, y - 4, -2), (7.6, y - 4, -3), (2, y - 1, -1)], a)
    f.sheet([(0, y, -9), (0, y + 6, -13), (0, y + 5, -14), (0, y, -11)], a), f.sheet([(0, y, -9), (0, y - 4, -12), (0, y - 3, -13), (0, y, -11)], a)
    f.box(-1, y - 2, 6, 1, y - 1, 9, "red_concrete")
    for x in (-1, 1):
        for z in (6, 8):
            f.dot(x, y - 2, z, "bone_block[axis=y]")
    f.box(2, y + .6, 6, 2.4, y + .6, 6, "black_concrete", twin=True)
    for z in (1, 2.4):
        f.box(3, y - 1, z, 3, y + 1, z, "polished_deepslate", twin=True)
    x, yy, z = f.at(0, y, 0)
    b.barrel(x, yy, z, "up", WRECK)
    still(b)


@kind("manta", DEEP, "seabed")
def manta(b: Build) -> None:
    """A ray that glides above the sand with its young."""
    k0 = b.pick(1, 2, 3)
    dark, pale = b.rng.choice((("black_concrete", "white_concrete"), ("blue_concrete", "light_blue_concrete"), ("purple_terracotta", "pink_terracotta"), ("gray_concrete", "yellow_concrete")))
    for i in range(k0):
        f = Mould(b, .72 if i == 0 else .4, 1.05 if i == 0 else .45, 1.15 if i == 0 else .5)
        ox, oz, y = (0, 0, 6) if i == 0 else (9 * (1 if i == 1 else -1) / .45, -10 if i == 1 else 8, 6)
        ox = 0 if i == 0 else ox * .45 / f.k
        reef(b, f, (ox, oz, y - 1, 1.2 if i == 0 else .6))
        for s in (-1, 1):
            f.sheet([(ox, y, oz + 5), (ox + s * 10, y + 3, oz - 1), (ox + s * 9, y + 2.6, oz - 2.6), (ox + s * 3, y, oz - 5), (ox, y, oz - 5)], dark)
            f.bar(ox + s * 1.4, y, oz + 5, ox + s * 1.6, y, oz + 7, dark), f.dot(ox + s * 2.4, y + 1, oz + 4, pale)
        f.ball(ox, y, oz, 2.6, 1.3, 4.6, dark), f.ball(ox, y - .9, oz, 2.2, .8, 4, pale), f.bar(ox, y, oz - 5, ox, y + .6, oz - (13 if i == 0 else 10), dark)
        for t in range(5):
            f.dot(ox + b.rng.uniform(-2, 2), y + 1.4, oz + b.rng.uniform(-3, 3), pale)
    still(b)


@kind("seahorse", DEEP, "seabed")
def seahorse(b: Build) -> None:
    """A seahorse as tall as a tower that holds on with its tail."""
    f = Mould(b, .7, 1, 1.4)
    a, c = b.rng.choice((("yellow", "orange"), ("pink", "magenta"), ("lime", "yellow"), ("orange", "red"), ("light_blue", "purple"), ("purple", "pink")))
    body = lambda: (a + "_concrete", a + "_terracotta")  # noqa: E731
    pts = [(1, 3, .5), (0, 1.4, .6), (.6, -1, .7), (2.4, -2, .8), (4.6, -1.6, 1.1), (7, -.4, 1.7), (9.6, .4, 2.2), (12, 0, 2), (14, -.6, 1.4), (16, .2, 1.6), (17, 1, 1.8)]
    for i, ((y, z, r), (y1, z1, r1)) in enumerate(zip(pts, pts[1:])):
        for t in range(4):
            u = t / 4
            f.ball(0, y + (y1 - y) * u, z + (z1 - z) * u, r + (r1 - r) * u, r + (r1 - r) * u, r + (r1 - r) * u, body()[(i * 4 + t) % 3 == 0])
    f.bar(0, 16.6, 2, 0, 16, 6, a + "_concrete", .7), f.dot(1.8, 17.4, 2, "black_concrete", twin=True), f.eye(1.4, 17.4, 2)
    for y, z in ((18.6, .6), (18, -1), (16, -1.6), (13.6, -2.4), (11, -2.4), (8.6, -2.4), (6, -2.6)):
        f.bar(0, y, z, 0, y + .8, z - 1.4, c + "_concrete")
    f.sheet([(0, 11, -1.6), (0, 12, -5), (0, 8.6, -5), (0, 8, -1.8)], c + "_stained_glass")
    f.sheet([(1.8, 14.6, 0), (3.6, 15.4, -1.4), (3.4, 14, -1.4)], c + "_stained_glass"), f.sheet([(-1.8, 14.6, 0), (-3.6, 15.4, -1.4), (-3.4, 14, -1.4)], c + "_stained_glass")
    reef(b, f, (0, 0, 1, 2.4), (3, -2, 2, 1))
    for _ in range(b.pick(6, 12, 24)):
        x, z = b.rng.randint(-round(5 * f.k), round(5 * f.k)), b.rng.randint(-round(4 * f.k), round(5 * f.k))
        if (x, 1, z) not in b.cells:
            b.set(x, 0, z, "sand"), sea_plant(b, x, 1, z)
    b.barrel(round(4 * f.k), 1, round(3 * f.k), "up", RUIN)
    still(b)


@kind("giant_crab", ("ocean", "beach"), "seabed")
def giant_crab(b: Build) -> None:
    """A crab as large as a cottage guards a chest."""
    f = Mould(b, .72, 1, 1.3)
    a, c = b.rng.choice((("red", "orange"), ("orange", "yellow"), ("blue", "light_blue"), ("purple", "pink")))
    skin = ((a + "_concrete", 4), (a + "_terracotta", 1))
    f.ball(0, 5, 0, 5.4, 2.4, 4, skin), f.ball(0, 4, .6, 4.4, 1.8, 3.4, c + "_terracotta")
    for z in (-3, -1, 1):
        f.bar(4.4, 4.6, z, 8.4, 7, z * 1.7, a + "_concrete", .5, twin=True), f.bar(8.4, 7, z * 1.7, 10.4, 0, z * 2.4, c + "_concrete", .3, twin=True)
    f.bar(4, 5, 2.6, 7, 6, 6, a + "_concrete", .8, twin=True), f.ball(7, 6, 8, 1.8, 1.5, 2.2, skin, twin=True)
    f.bar(8, 6.6, 9, 7.6, 7, 12, a + "_concrete", .6, twin=True), f.bar(6, 6, 9, 6, 6, 11.4, c + "_concrete", .4, twin=True)
    f.bar(1.4, 7, 3, 1.4, 9, 3.6, a + "_concrete", twin=True), f.ball(1.4, 9.6, 3.8, .6, .6, .6, "white_concrete", twin=True), f.eye(1.4, 9.8, 4.4)
    f.box(-1, 4, 4, 1, 4, 5, "black_concrete")
    for x, z in ((-3, 0), (2, -2), (0, 1)):   # what grows on its back
        f.on_top(x, z, b.rng.choice(("sea_pickle[pickles=3,waterlogged=true]", "moss_block", "prismarine")))
    x, _, z = f.at(0, 0, 9)
    b.barrel(x, 1, z, "up", WRECK), b.set(x + 1, 1, z, "gold_block"), b.set(x - 1, 1, z, "sea_lantern")
    still(b)


@kind("anglerfish", DEEP, "seabed")
def anglerfish(b: Build) -> None:
    """A terror of the deep with a lantern on its brow; its mouth is a cave."""
    f = Mould(b, .72, 1, 1.45)
    a = b.rng.choice(("brown_terracotta", "gray_concrete", "purple_terracotta", "black_concrete", "cyan_terracotta"))
    glow = b.rng.choice(GLOWS)
    y = 6
    reef(b, f, (0, -1, 2, 1.4))
    f.ball(0, y, 0, 4.4, 4.6, 5, a), f.tube(0, y, -8, -3, .8, a, 3)
    q = f.k
    for x in range(-round(4 * q), round(4 * q) + 1):              # the mouth
        for yy in range(1, round(12 * q)):
            for z in range(round(1 * q), round(8 * q)):
                if (x / (3.4 * q)) ** 2 + ((yy - 1 - (y - .6) * q) / (2.4 * q)) ** 2 <= 1 and (x, yy, z) in b.cells:
                    b.drop(x, yy, z)
    f.box(-2, y - 2, 0, 2, y + 1, 0, "red_terracotta", keep=True)
    for x in range(-round(3 * q), round(3 * q) + 1, 2):
        for s, yy in ((1, y - 3), (-1, y + 1.8)):
            py = f.at(0, yy, 0)[1]
            z = max((p[2] for p, c in b.cells.items() if p[0] == x and abs(p[1] - py) < 2 and p[2] > 0), default=0)
            if z:
                b.fill(x, py, z, x, py + s * b.pick(1, 1, 2), z, "bone_block[axis=y]"), b.set(x, py - s, z, a)
    f.bar(0, y + 4.4, 1, 0, y + 7.4, 4, "polished_blackstone"), f.bar(0, y + 7.4, 4, 0, y + 6.6, 8, "polished_blackstone"), f.ball(0, y + 5.6, 8.4, .8, .8, .8, glow)
    f.eye(2.4, y + 2.6, 4, "white_concrete"), f.wings([(3.6, y, -1), (7, y + 2, -4), (7, y - 2, -4)], a.replace("concrete", "wool") if "concrete" in a else a)
    f.sheet([(0, y, -7), (0, y + 4, -11), (0, y - 4, -11)], a), f.bar(0, y + 4, -1, 0, y + 6, -3, "polished_blackstone")
    x, yy, z = f.at(0, y - 2, 1)
    b.barrel(x, yy, z, "up", WRECK)
    still(b)


@kind("sea_snake", DEEP, "seabed")
def sea_snake(b: Build) -> None:
    """A serpent whose coils rise out of the sand like bridges."""
    n, r, high = b.pick(18, 25, 29), b.pick(1, 1.5, 2.1), b.pick(5, 7, 10)
    a, c = b.rng.choice((("green", "lime"), ("blue", "cyan"), ("red", "orange"), ("black", "yellow"), ("purple", "magenta")))
    m = n - round(r * 2) - 4
    wag = b.rng.uniform(1, 2.4)
    for i in range(m * 3 + 1):
        z = i / 3
        t = z / m
        y = 1 + high * abs(math.sin(t * math.pi * b.pick(2, 2.5, 2.5))) * (.45 + .55 * t)
        x = wag * math.sin(t * 7)
        blob(b, x, y, z, r * (.4 + .6 * min(1, t * 2.4)), r * (.4 + .6 * min(1, t * 2.4)), r * (.4 + .6 * min(1, t * 2.4)), c + "_concrete" if round(z) % 4 == 0 else a + "_concrete")
        if i % 9 == 4 and t > .15:
            top = max(p[1] for p in b.cells if p[0] == round(x) and p[2] == round(z))
            b.fill(round(x), top + 1, round(z), round(x), top + 1 + (r > 2), round(z), c + "_concrete")
    q = r + .7                             # the head
    blob(b, x, y, z + r + 1, q, q * .85, q * 1.7, a + "_concrete")
    hx, hy, hz = round(x), round(y), round(z + r + 1)
    zf = max(p[2] for p in b.cells if p[0] == hx and p[1] == hy)
    b.fill(hx - 1, hy - 1, zf, hx + 1, hy - 1, zf, "red_concrete"), b.set(hx - 1, hy - 2, zf, "bone_block[axis=y]"), b.set(hx + 1, hy - 2, zf, "bone_block[axis=y]")
    for s in (-1, 1):
        b.set(hx + s * round(q * .8), hy + 1, hz + 1, "yellow_concrete"), line(b, (hx + s, hy + 1, hz - 1), (hx + s * 3, hy + 3, hz - 4), c + "_concrete")
    b.fill(hx, 1, hz - 1, hx, hy, hz - 1, "prismarine", keep=True)
    b.barrel(hx + 3, 1, hz - 3, "up", RUIN)
    still(b)


@kind("starfish", DEEP, "seabed")
def starfish(b: Build) -> None:
    """Starfish of every colour on a rock, the largest like a square."""
    k = b.pick(.7, 1, 1.25)
    stone = [p for p in rock(b) if p[0] not in B.FALLING]
    blob(b, 0, 0, 0, 7 * k, 3 * k, 7 * k, stone)
    dyes = b.rng.sample(("orange", "red", "pink", "purple", "yellow", "light_blue"), 4)

    def star(cx, cz, r, dye, thick):
        turn = b.rng.uniform(0, 6)
        for i in range(5):
            a = turn + i * 1.2566
            for t in range(round(r * 2) + 1):
                far = t / 2
                q = thick * (1 - far / (r + 1))
                x, z = cx + math.cos(a) * far, cz + math.sin(a) * far
                ground = max((p[1] for p in b.cells if p[0] == round(x) and p[2] == round(z) and not b.get(*p).name.startswith(tuple(dyes))), default=0)
                blob(b, x, ground + 1, z, q, q * .6, q, dye + ("_concrete" if t % 3 else "_terracotta"))
                if t % 4 == 2:
                    top = max((p[1] for p in b.cells if p[0] == round(x) and p[2] == round(z)), default=0)
                    b.set(round(x), top, round(z), "white_concrete")
    star(0, 0, 9 * k, dyes[0], 2 * k)
    for i in range(b.pick(2, 4, 7)):
        a = i * 2.4 + 1
        star(round(math.cos(a) * 9 * k), round(math.sin(a) * 9 * k), b.rng.uniform(2, 3.4) * k, dyes[1 + i % 3], .8 * k)
    b.barrel(round(5 * k), 3 if (round(5 * k), 2, round(5 * k)) in b.cells else 1, round(5 * k), "up", RUIN)
    still(b)


# ---------------------------------------------------------------------------
# drowned kingdoms
# ---------------------------------------------------------------------------
@kind("sea_throne", DEEP, "seabed")
def sea_throne(b: Build) -> None:
    """The throne of the lord of the seas before a shell, with his trident."""
    f = Mould(b, .75, 1.05, 1.5)
    gold = b.rng.choice(("gold_block", "waxed_oxidized_copper"))
    for i in range(4):
        f.box(-6 + i, i, -5, 6 - i, i, 5 - i * 1.6, OLD)
    for i in range(9):                     # the shell
        a = math.pi * (i + .5) / 9
        f.bar(0, 4, -4, math.cos(a) * 7, 4 + math.sin(a) * 9.6, -4.4, ("pink_terracotta", "white_terracotta")[i % 2], .9)
    f.box(-2, 4, -3, 2, 5, -1, "dark_prismarine"), f.box(-2, 6, -3, 2, 10, -3, "prismarine_bricks"), f.box(-1, 6, -2, 1, 9, -2, "blue_wool") if f.k > 1 else None
    f.box(2, 6, -2, 2, 6, -1, gold, twin=True), f.dot(2, 7, -1, "sea_lantern", twin=True), f.box(-1, 11, -3, 1, 11, -3, gold), f.box(0, 12, -3, 0, 12, -3, "sea_lantern")
    x, y, z = f.at(5, 1, 0)
    h = b.pick(8, 11, 16)
    b.fill(x, y, z, x, y + h, z, gold), b.fill(x - 2, y + h - 3, z, x + 2, y + h - 3, z, gold)
    for s in (-2, 2):
        b.fill(x + s, y + h - 3, z, x + s, y + h - 1, z, gold)
    for s in (-1, 1):                      # guards
        gx, _, gz = f.at(s * 5, 0, 5)
        b.fill(gx, 1, gz, gx, b.pick(4, 5, 7), gz, "prismarine_bricks"), b.set(gx, b.pick(5, 6, 8), gz, "sea_lantern")
    b.barrel(0, f.at(0, 0, 0)[1] + round(4 * f.k), f.at(0, 0, 0)[2], "up", RUIN) if f.k < 1 else b.barrel(f.at(3, 0, 0)[0], f._span(3, 3)[1] + 2, -1, "up", RUIN)
    flood(b), still(b)


@kind("sunken_arena", DEEP, "seabed")
def sunken_arena(b: Build) -> None:
    """A ring of seats where only fish still watch."""
    r, rows = b.pick(7, 10, 13), b.pick(2, 3, 4)
    f = math.sin
    p = b.rng.uniform(0, 6)
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            d, a = math.hypot(x, z), math.atan2(z, x)
            if d > r + .4:
                continue
            i = d - (r - rows - .4)
            if i > 0:
                h = max(0, math.ceil(i)) + (1 if d > r - .7 else 0)
                h = round(h * min(1, max(.15, .8 + .6 * f(a * 2 + p) + .3 * f(a * 5 + p))))
                if abs(x) < 2 and z > 0:
                    h = 0
                b.fill(x, 0, z, x, h, z, OLD)
            else:
                b.set(x, 0, z, "sand" if (x + z) % 5 else "prismarine")
    for i in range(b.pick(6, 8, 12)):      # arches on the rim
        a = i * 6.283 / b.pick(6, 8, 12)
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        if .8 + .6 * f(a * 2 + p) > .7 and not (abs(x) < 3 and z > 0):
            b.fill(x, 1, z, x, rows + b.pick(3, 4, 5), z, "prismarine_bricks"), b.set(x, rows + b.pick(4, 5, 6), z, "sea_lantern" if i % 2 else "dark_prismarine")
    b.fill(-1, 1, -1, 1, 1, 1, "dark_prismarine"), b.fill(0, 2, 0, 0, 3, 0, "waxed_oxidized_copper"), b.set(0, 4, 0, "sea_lantern"), b.barrel(0, 1, 2, "up", RUIN)
    flood(b), still(b)


@kind("trident_gate", DEEP, "seabed")
def trident_gate(b: Build) -> None:
    """Two giant tridents crossed above the way to a lost city."""
    f = Mould(b, .7, 1, 1.4)
    metal = b.rng.choice(("gold_block", "waxed_oxidized_copper", "waxed_weathered_copper"))
    f.box(-2, 0, -6, 2, 0, 6, OLD), f.box(5, 0, -2, 9, 1, 2, OLD, twin=True)
    for s in (-1, 1):
        z = .6 * s
        f.bar(s * 7, 1, z, -s * 4, 15, z, metal, .6), f.bar(-s * 1.6, 15.2, z, -s * 6, 12, z, metal, .5)
        for q in (-1, 0, 1):
            x0, y0 = -s * 4 - s * q * -2.2, 13.8 + q * 1.6
            f.bar(x0, y0, z, x0 - s * 2.4, y0 + 3.4, z, metal, .4)
    f.ball(0, 9.6, 0, 1.4, 1.4, 1.4, "sea_lantern")
    for z in (-5, 5):
        f.box(3.4, 0, z, 3.4, 4, z, "prismarine_bricks", twin=True), f.dot(3.4, 5, z, "sea_lantern", twin=True)
    x, _, z = f.at(7, 0, 0)
    b.barrel(x, f._span(1, 1)[1] + 2, z + 2, "up", RUIN)
    still(b)


@kind("pearl_altar", DEEP, "seabed")
def pearl_altar(b: Build) -> None:
    """A shell stands open on steps and shows its glowing pearl."""
    f = Mould(b, .75, 1.05, 1.55)
    a, c = b.rng.choice((("pink_terracotta", "white_terracotta"), ("light_blue_terracotta", "white_concrete"), ("purple_terracotta", "magenta_terracotta"), ("smooth_quartz", "pink_concrete")))
    for i in range(3):
        f.drum(0, 0, 8 - i * 1.6, i, i, OLD)
    for x in range(-round(6 * f.k), round(6 * f.k) + 1):
        for z in range(-round(5 * f.k), round(5 * f.k) + 1):
            d = math.hypot(x / (6 * f.k), z / (5 * f.k))
            if d <= 1.02:                  # the lower half lies, the upper stands behind
                y = f.at(0, 3, 0)[1] + round(1.8 * f.k * d * d)
                skin = a if round(math.atan2(x, z + 5 * f.k) * 7) % 2 else c
                b.fill(x, f.at(0, 3, 0)[1], z, x, y, z, skin)
                b.set(x, y + 0, z, skin)
                yy = f.at(0, 5, 0)[1] + round(5 * f.k) + z
                b.set(x, yy, -round(5 * f.k) - round(1.4 * f.k * (1 - d * d)), skin), b.set(x, yy, -round(5 * f.k), skin) if d > .85 else None
    f.ball(0, 5.6, 0, 1.8, 1.8, 1.8, "pearlescent_froglight[axis=y]"), f.box(-1, 3, -1, 1, 4, 1, "white_wool")
    b.fill(0, 1, -round(5 * f.k), 0, f.at(0, 5, 0)[1], -round(5 * f.k), a)
    for i in range(4):
        t = i * 1.571 + .785
        x, z = round(math.cos(t) * 7.4 * f.k), round(math.sin(t) * 7.4 * f.k)
        h = b.rng.randint(3, b.pick(4, 6, 9))
        b.fill(x, 1, z, x, h, z, "prismarine_bricks"), b.set(x, h + 1, z, "sea_lantern")
    b.barrel(round(4 * f.k), f.at(0, 3, 0)[1] + round(1.8 * f.k), round(2 * f.k), "up", RUIN)
    still(b)


@kind("sunken_library", DEEP, "seabed")
def sunken_library(b: Build) -> None:
    """Shelves of a drowned library between broken walls."""
    w, d, h = b.pick(5, 8, 12), b.pick(7, 10, 14), b.pick(6, 8, 11)
    b.fill(-w, 0, 0, w, 0, d, (("dark_prismarine", 3), ("prismarine_bricks", 2)))
    p = b.rng.uniform(0, 6)
    for x in range(-w, w + 1):
        for z in range(0, d + 1):
            if x in (-w, w) or z in (0, d):
                t = max(1, round(h * (.55 + .5 * math.sin((x + z) * .35 + p))))
                b.fill(x, 1, z, x, min(h, t if z else h), z, OLD) if not (z == d and abs(x) < 2) else None
                if (x + z) % 4 == 2 and t > 4 and x in (-w, w):
                    b.drop(x, 3, z), b.drop(x, 2, z)
    for x in range(-w + 2, w - 1, 3):
        for z0, z1 in ((2, d // 2 - 1), (d // 2 + 1, d - 2)):
            for z in range(z0, z1 + 1):
                for y in range(1, b.rng.randint(1, b.pick(3, 4, 5)) + 1):
                    b.set(x, y, z, "chiseled_bookshelf[facing=east,slot_0_occupied=true]" if b.chance(.2) else "bookshelf") if x else None
    b.fill(-1, 1, 1, 1, 1, 2, "dark_prismarine"), b.set(0, 2, 1, "sea_lantern"), b.set(-1, 2, 1, "lectern[facing=south]"), b.barrel(1, 2, 1, "up", RUIN)
    for x in (-w, w):
        for z in (0, d):
            b.fill(x, 1, z, x, h - (z > 0) * b.rng.randint(0, 3), z, "dark_prismarine"), b.set(x, h + 1, z, "sea_lantern") if z == 0 else None
    b.fill(-w, h, 0, w, h, 1, OLD)
    flood(b), still(b)


@kind("siren_rock", ("ocean", "beach"), "surface")
def siren_rock(b: Build) -> None:
    """A siren combs her hair on a rock, and wrecks lie around."""
    f = Mould(b, .75, 1, 1.4, base=0)
    stone = [p for p in rock(b) if p[0] not in B.FALLING]
    f.ball(0, -1, 0, 6.6, 3.4, 5.4, stone), f.ball(-2, 0, -2, 3.4, 4.4, 3, stone), f.ball(5, -1, 2, 2.6, 2.2, 2.4, stone), f.ball(-6, -1, 3, 2, 1.8, 2, stone)
    skin, tail, hair = b.rng.choice(("white_terracotta", "pink_terracotta", "brown_terracotta")), b.rng.choice(("cyan", "lime", "purple", "blue")), b.rng.choice(("red", "yellow", "black", "orange", "brown"))
    y = max(p[1] for p in b.cells if p[0] == 0 and p[2] == 0) / f.k
    f.bar(0, y + 1, 0, 0, y + 1, 3, tail + "_concrete", 1), f.bar(0, y + 1, 3, .6, y - 1, 6, tail + "_terracotta", .7), f.bar(.6, y - 1, 6, 1, y - 2, 8, tail + "_concrete", .4), f.sheet([(1, y - 2, 8), (4, y - 1.4, 10), (1, y - 2, 9), (-2, y - 1.4, 10)], tail + "_terracotta")
    f.box(-1, y + 2, -1, 1, y + 5, 0, skin), f.box(-1, y + 4, 0, 1, y + 4, 0, tail + "_concrete"), f.box(2, y + 3, -1, 2, y + 5, 0, skin, twin=True), f.ball(0, y + 7.6, -.4, 1.3, 1.4, 1.3, skin), f.box(0, y + 6, 0, 0, y + 6, 0, skin)
    f.box(-1, y + 9, -2, 1, y + 9, 0, hair + "_wool"), f.box(-1, y + 3, -2, 1, y + 9, -2, hair + "_wool"), f.box(2, y + 5, -2, 2, y + 8, -1, hair + "_wool", twin=True), f.eye(.8, y + 7.8, 0, tail + "_concrete")
    f.on_top(0, -.5, "gold_block")
    x, _, z = f.at(5, 0, 2)
    top = max(p[1] for p in b.cells if p[0] == x and p[2] == z)
    b.barrel(x, top + 1, z, "up", WRECK), b.set(x - 1, top + 1, z, "gold_block") if not b.empty(x - 1, top, z) else None
    x, _, z = f.at(-6, 0, 3)
    line(b, (x, 0, z), (x - 2, round(6 * f.k), z + 1), "stripped_spruce_log[axis=y]"), line(b, (x - 4, round(4 * f.k), z + 1), (x + 1, round(5 * f.k), z + 1), "stripped_spruce_log[axis=x]")
    b.entry = None


@kind("sunken_galleon", DEEP, "seabed")
def sunken_galleon(b: Build) -> None:
    """A treasure ship that broke in two on the bottom."""
    n, w = b.pick(16, 21, 27), b.pick(3, 4, 5)
    wood = b.rng.choice(("spruce", "dark_oak", "oak"))
    hull(b, n, w, 4, wood + "_planks", "stripped_%s_log[axis=z]" % wood, wood + "_planks", 0, .35)
    b.fill(-w, 5, 0, w, 7, n // 4, wood + "_planks"), b.fill(-w + 1, 5, 1, w - 1, 6, n // 4 - 1, "air"), b.fill(0, 5, n // 4, 0, 6, n // 4, "air")
    m = n // 2
    cells = {}
    for (x, y, z), s in list(b.cells.items()):                   # the crack; the bow has slid aside
        jag = m + (x * 7 + y * 3) % 3 - 1
        b.drop(x, y, z)
        if z < jag:
            cells[x, y, z] = s
        elif z > jag + 1:
            cells[x + b.pick(1, 2, 3), max(0, y - 1), z + 1] = s
    for p, s in cells.items():
        b.set(*p, s)
    for p, s in list(b.cells.items()):
        if s.name.endswith("planks") and p[1] > 1 and b.chance(.12):
            b.drop(*p)
        elif s.name.endswith("planks") and b.chance(.07):
            b.set(*p, b.rng.choice(("prismarine", "moss_block", "sand" if p[1] == 0 else "mossy_cobblestone")))
    h = b.pick(9, 13, 18)
    b.fill(0, 1, n // 3, 0, h, n // 3, "%s_log[axis=y]" % wood), b.fill(-w, h - 2, n // 3, w, h - 2, n // 3, "stripped_%s_log[axis=x]" % wood)
    for x in range(-w + 1, w):
        for y in range(h - b.pick(5, 7, 10), h - 2):
            if b.chance(.55) and (x, y + 1, n // 3) in b.cells:
                b.set(x, y, n // 3, "white_wool")
    line(b, (w + 1, 1, m), (w + 2, 3, m + b.pick(4, 6, 9)), "%s_log[axis=z]" % wood)
    for x, z in ((1, m), (0, m), (2, m + 1), (-1, m)):
        b.set(x, 1, z, "gold_block" if x else "raw_gold_block")
    b.barrel(0, 1, 2, "up", "shipwreck_treasure"), b.barrel(1, 1, 3, "up", WRECK)
    flood(b), still(b)


# ---------------------------------------------------------------------------
# stations of steel
# ---------------------------------------------------------------------------
def pool_in(b: Build, x: int, y: int, z: int) -> None:
    """A hole in the floor of a dry room: the air keeps the sea out, and divers come in by it."""
    for dx in (0, 1):
        for dz in (0, 1):
            b.set(x + dx, y, z + dz, "water")


@kind("bathysphere", DEEP, "seabed")
def bathysphere(b: Build) -> None:
    """A diving ball with round windows; one swims in from below."""
    r = b.pick(3, 4.4, 6.4)
    metal = b.rng.choice(("waxed_copper_block", "iron_block", "yellow_concrete", "waxed_exposed_copper"))
    cy = r + 4
    blob(b, 0, cy, 0, r, r, r, metal, hollow=1)
    fl = round(cy - r * .55)
    b.disc(0, 0, r - .9, fl - 1, fl, "polished_deepslate")
    for ang in (0, 1.571, 3.1416, 4.712):
        for t in range(20):
            for u in range(20):
                p = (math.cos(ang) * r + math.cos(ang + 1.571) * (t - 10) * .3, cy + (u - 10) * .3, math.sin(ang) * r + math.sin(ang + 1.571) * (t - 10) * .3)
                q = math.hypot((t - 10) * .3, (u - 10) * .3)
                if q <= r * .5:
                    for inn in (0, .5, 1):
                        c = (round(p[0] - math.cos(ang) * inn), round(p[1]), round(p[2] - math.sin(ang) * inn))
                        if b.get(*c).name not in ("air", "polished_deepslate"):
                            b.set(*c, "light_blue_stained_glass" if q < r * .5 - .7 else "polished_deepslate")
    q = math.ceil(r)
    for x in range(-q, q + 1):
        for z in range(-q, q + 1):
            for y in range(fl + 1, round(cy + r)):
                if math.sqrt(x * x + (y - cy) ** 2 + z * z) < r and (x, y, z) not in b.cells:
                    b.set(x, y, z, "air")
    for p in [p for p, s in b.cells.items() if s == B.AIR and p[1] < fl]:
        b.drop(*p)                         # below the floor is the sea
    pool_in(b, 0, fl, 0)
    for y in range(1, fl):
        for dx in (0, 1):
            for dz in (0, 1):
                if (dx, y, dz) in b.cells:
                    b.set(dx, y, dz, "water")
    for i in range(3):                     # legs
        a = i * 2.094 + .5
        x, z = math.cos(a), math.sin(a)
        line(b, (x * r * .7, cy - r * .7, z * r * .7), (x * (r + 1.4), 1, z * (r + 1.4)), "iron_block", .5 if r > 6 else 0)
    top = round(cy + r)
    b.fill(-1, top, 0, 1, top + 1, 0, "polished_deepslate"), b.fill(0, top + 2, 0, 0, min(31, top + b.pick(4, 7, 9)), 0, "chain[axis=y,waterlogged=true]")
    b.set(-1, fl + 1, -1, "barrel[facing=up]"), b.barrel(-1, fl + 1, -1, "up", WRECK), b.set(-1, fl + 1, 1, "sea_lantern"), b.set(1, fl + 1, -1, "crafting_table") if r > 4 else None
    still(b)


@kind("tidal_turbine", DEEP, "seabed")
def tidal_turbine(b: Build) -> None:
    """Wheels that the tides turn, joined by a cable."""
    n = b.pick(1, 2, 2)
    a = b.rng.choice(("yellow", "orange", "white", "lime"))
    r, h = b.pick(5, 6, 9), b.pick(7, 9, 13)
    gap = 2 * r + 2 if n > 1 else 0
    if gap > 18:
        n, gap = 1, 0
    for i in range(n):
        x0, turn = i * gap, b.rng.uniform(0, 2)
        b.disc(x0, 0, 2, 0, 1, "polished_deepslate"), b.disc(x0, 0, 1 if r > 6 else 0, 2, h, a + "_concrete")
        for z in range(-3, 4):
            b.fill(x0 - 1, h - (abs(z) < 3), z, x0 + 1, h + (abs(z) < 3), z, a + "_concrete"), b.fill(x0, h - 1, z, x0, h + 1, z, a + "_concrete")
        b.set(x0, h, 4, "iron_block"), b.set(x0, h, 5, "iron_block"), b.set(x0, h + 2, 0, "sea_lantern")
        for k in range(3):
            t = turn + k * 2.094
            line(b, (x0, h, 4), (x0 + math.cos(t) * r, h + math.sin(t) * r, 4), "white_concrete", .55 if r > 6 else 0)
            b.set(round(x0 + math.cos(t) * r), round(h + math.sin(t) * r), 4, "red_concrete")
    x1 = (n - 1) * gap + r                 # a cable to a cabinet
    b.fill(0, 0, -2, x1, 0, -2, "black_concrete"), b.fill(x1 - 1, 1, -3, x1, 2, -2, "gray_concrete"), b.set(x1, 3, -2, "sea_lantern"), b.barrel(x1 - 1, 1, -1, "up", WRECK)
    still(b)


@kind("sea_tunnel", DEEP, "seabed")
def sea_tunnel(b: Build) -> None:
    """A dry walk under glass, with a lift shaft of water at its end."""
    n, r = b.pick(14, 21, 29), b.pick(2, 3, 4)
    frame = b.rng.choice(("iron_block", "white_concrete", "waxed_copper_block"))
    for z in range(0, n + 1):
        for x in range(-r - 1, r + 2):
            for y in range(0, r + 4):
                d = math.hypot(x, max(0, y - 2))
                if d <= r + 1.3:
                    wall = d > r + .3 or z in (0, n)
                    b.set(x, y + 1, z, ("smooth_quartz" if abs(x) < 2 else "gray_concrete") if y == 0 else (frame if z % 5 == 0 or z in (0, n) and y < 2 else "light_blue_stained_glass") if wall else "air")
        b.set(-r, 1, z, "sea_lantern") if z % 5 == 2 else None
        b.fill(-r - 1, 0, z, r + 1, 0, z, "polished_deepslate")
    for z in range(3, n - 2, 4):
        for s in (-1, 1):
            b.set(s * r, 2, z, b.rng.choice(("potted_bamboo", "potted_fern", "potted_blue_orchid"))) if b.chance(.5) else b.set(s * r, 2, z, b.stair("smooth_quartz", "west" if s < 0 else "east"))
    z = n - 1                              # in from above by a column of water
    top = b.pick(9, 12, 16)
    b.ring(-1, z - 1, 1, z + 1, r + 4, top, frame), b.fill(0, 2, z, 0, top, z, "water")
    for x, zz in ((-1, z), (1, z), (0, z - 1)):
        b.fill(x, 4, zz, x, r + 3, zz, "light_blue_stained_glass")
    b.fill(-1, 2, z, -1, 3, z, "light_blue_stained_glass"), b.fill(1, 2, z, 1, 3, z, "light_blue_stained_glass")
    b.door(0, 2, z - 1, wood="birch"), b.set(0, 1, z, "smooth_quartz")      # it holds the water back
    b.barrel(-1, 2, 1, "south", WRECK), b.set(0, 2, 1, "crafting_table"), b.set(1, 2, 1, "bookshelf")
    still(b)


@kind("sea_crawler", DEEP, "seabed")
def sea_crawler(b: Build) -> None:
    """A lorry on tracks for the ocean floor, with arms and lamps."""
    f = Mould(b, .75, 1, 1.35)
    a = b.rng.choice(("yellow", "orange", "white", "red"))
    f.box(4, 0, -7, 5, 3, 6, "polished_blackstone", twin=True), f.box(4, 1, -6, 5, 2, 5, "gray_concrete", twin=True)
    f.box(-4, 3, -7, 4, 3, 6, "gray_concrete"), f.box(-3, 4, -6, 3, 8, 3, a + "_concrete"), f.ball(0, 6, 3.6, 3.2, 2.6, 2.6, "light_blue_stained_glass")
    f.box(-2, 4, -5, 2, 7, 4, "air"), f.box(-2, 3, -5, 2, 3, 4, "gray_concrete")
    z = f.at(0, 0, -3)[2]
    low, top = f._span(3, 3)               # the way in from below
    for yy in range(low, top + 1):
        for dx in (0, 1):
            for dz in (0, 1):
                b.set(dx, yy, z + dz, "water")
    f.box(3, 9, 2, 3, 9, 2, "sea_lantern", twin=True), f.box(-1, 9, -5, 1, 9, -2, "polished_deepslate"), b.set(0, f._span(3, 3)[1] + 1, f.at(0, 0, 2)[2], "lectern[facing=north]") if f.k >= 1 else None
    f.bar(3, 5, 5, 5, 6, 8, "iron_block", .4, twin=True), f.bar(5, 6, 8, 4, 3, 11, "iron_block", .3, twin=True), f.bar(4, 3, 11, 3, 2, 12, a + "_concrete", twin=True), f.bar(4, 3, 11, 5, 2, 12, a + "_concrete", twin=True)
    y1 = f._span(3, 3)[1] + 2
    x1, _, z1 = f.at(2, 0, -5)
    b.barrel(x1, y1, z1, "up", WRECK), b.set(-x1, y1, z1, "sea_lantern"), b.set(-x1, y1, z1 + 1, "crafting_table")
    still(b)


@kind("floating_base", SEA, "surface")
def floating_base(b: Build) -> None:
    """A round platform with glass domes, gardens and a landing place."""
    r = b.pick(7, 10, 14)
    trim = b.rng.choice(("light_blue", "lime", "orange", "white"))
    b.disc(0, 0, r, -1, 0, "white_concrete"), b.disc(0, 0, r - 2, -3, -2, "gray_concrete"), b.disc(0, 0, r, 0, 0, trim + "_concrete", inner=r - .9), b.disc(0, 0, r - 1, 0, 0, "smooth_stone")
    for i in range(0, 360, 6):
        x, z = round(math.cos(math.radians(i)) * r), round(math.sin(math.radians(i)) * r)
        b.set(x, 1, z, "iron_bars") if not (z > 0 and abs(x) < 2) else None
    q = b.pick(3, 4, 5)                    # the great dome with a garden
    for x in range(-q, q + 1):
        for y in range(0, q + 1):
            for z in range(-q, q + 1):
                d = math.sqrt(x * x + y * y + z * z)
                if d <= q + .3:
                    b.set(x, 1 + y, z - 1, "air" if d < q - .6 else "white_concrete" if x == 0 or z == 0 or y == 0 else "light_blue_stained_glass")
    b.fill(0, 1, q - 1, 0, 2, q, "air"), b.fill(-1, 1, q - 1, -1, 3, q - 1, "white_concrete"), b.fill(1, 1, q - 1, 1, 3, q - 1, "white_concrete"), b.set(0, 3, q - 1, "white_concrete")
    b.set(0, 1, -1, "sea_lantern"), b.set(-q + 1, 1, -1, "crafting_table"), b.bed(q - 1, 1, -1, "north") if q > 3 else None
    b.chest(0, 1, -q, "south", WRECK), b.set(0, 1, -q + 1, "air")
    if r > 7:                              # small domes and a pad
        for s in (-1, 1):
            x0 = s * (r - 3)
            for x in range(-2, 3):
                for y in range(0, 3):
                    for z in range(-2, 3):
                        d = math.sqrt(x * x + y * y + z * z)
                        if d <= 2.3:
                            b.set(x0 + x, 1 + y, z + 2, trim + "_stained_glass" if d > 1.5 else "moss_block" if y == 0 else "azalea" if y == 1 and not x and not z else "air")
        z0 = r - 4
        b.disc(0, z0, 2, 0, 0, "yellow_concrete"), b.disc(0, z0, 1, 0, 0, "gray_concrete")
    h = b.pick(6, 9, 13)
    x, z = -round(r * .6), -round(r * .6)
    b.fill(x, 1, z, x, h, z, "iron_block"), b.set(x, h + 1, z, "sea_lantern"), b.fill(x - 1, h - 1, z, x + 1, h - 1, z, "iron_bars")
    for y in range(-1, 1):
        b.set(0, y, r + 1, "ladder[facing=south,waterlogged=true]")
    b.entry = None


@kind("kelp_lab", DEEP, "seabed")
def kelp_lab(b: Build) -> None:
    """A dome on legs where the plants of the sea are studied, among beds of kelp."""
    r = b.pick(4, 6, 8)
    a = b.rng.choice(("white_concrete", "light_gray_concrete", "yellow_concrete"))
    y0 = 4
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z)
            if far > r + .3:
                continue
            b.set(x, y0, z, a if far > r - 1 else "smooth_stone")
            for y in range(1, r + 1):
                d = math.sqrt(far * far + (y * 1.15) ** 2)
                if d <= r + .3:
                    b.set(x, y0 + y, z, "air" if d < r - .7 else a if x == 0 or z == 0 or y == 1 else "light_blue_stained_glass")
    b.disc(0, 0, r + 1, y0, y0, "polished_deepslate", inner=r + .2)
    for i in range(4):
        t = i * 1.571 + .785
        x, z = round(math.cos(t) * r * .8), round(math.sin(t) * r * .8)
        b.fill(x, 1, z, x, y0 - 1, z, "iron_block")
    pool_in(b, 0, y0, 0)
    q = r - 2
    for x, z, what in ((-q, 0, "crafting_table"), (-q, 1, "sea_lantern"), (q, 0, "lectern[facing=west]"), (q, -1, "bookshelf"), (0, -q, "dried_kelp_block"), (1, -q, "sea_lantern")):
        b.set(x, y0 + 1, z, what)
    b.barrel(-1, y0 + 1, -q, "up", WRECK)
    for s in (-1, 1):                      # beds of kelp beside
        for i in range(b.pick(1, 2, 2)):
            x0 = s * (r + 2 + i * 2)
            for z in range(-r + 1, r):
                b.set(x0, 0, z, "polished_deepslate" if z in (-r + 1, r - 1) else "sand")
                if z not in (-r + 1, r - 1):
                    h = b.rng.randint(2, b.pick(5, 7, 10))
                    b.fill(x0, 1, z, x0, h - 1, z, "kelp_plant"), b.set(x0, h, z, "kelp[age=25]")
                else:
                    b.fill(x0, 1, z, x0, 2, z, "iron_block"), b.set(x0, 3, z, "sea_lantern")
    still(b)


@kind("sonar_station", SEA, "surface")
def sonar_station(b: Build) -> None:
    """A lattice tower on floats that listens above and below."""
    w, h = b.pick(3, 4, 5), b.pick(9, 11, 13)
    a = b.rng.choice(("red", "orange", "yellow", "blue"))
    for x in (-w, w):
        for z in (-w, w):
            b.fill(x - 1, -2, z - 1, x + 1, 0, z + 1, a + "_concrete"), b.fill(x, 1, z, x, 3, z, "iron_block")
    b.fill(-w, 4, -w, w, 4, w, "smooth_stone"), b.ring(-w, -w, w, w, 5, 5, "iron_bars")
    b.fill(-w + 1, 5, -w + 1, w - 2, 7, 0, "white_concrete"), b.fill(-w + 2, 5, -w + 2, w - 3, 6, -1, "air"), b.fill(-w + 2, 6, 0, w - 3, 6, 0, "light_blue_stained_glass") if w > 3 else None
    x = -w + 2
    b.fill(x, 5, 0, x, 6, 0, "air"), b.door(x, 5, 0, wood="birch"), b.barrel(x, 5, -w + 2, "south", WRECK)
    for y in range(-1, 5):                 # a ladder up the front
        b.set(0, y, w + 1, "ladder[facing=south%s]" % (",waterlogged=true" if y < 1 else "")), b.set(0, y, w, "iron_block")
    b.set(0, 5, w, "air")
    for y in range(8, h + 1):              # the mast
        c = "white_concrete" if y % 4 < 2 else a + "_concrete"
        b.set(0, y, -2, c)
        if y % 3 == 2:
            for dx, _, dz in B.SIDES.values():
                b.set(dx, y, -2 + dz, "iron_bars")
    r = b.pick(2, 3, 4)
    b.fill(0, h, -2, 0, h + 1 + r, -2, "white_concrete")
    for x in range(-r, r + 1):             # a dish and a lamp
        for y in range(-r, r + 1):
            d = math.hypot(x, y)
            if d <= r + .3:
                b.set(x, h + 1 + r + y, -2 + round(d * d / (r * 2.2)), "white_concrete" if d < r - .4 else a + "_concrete")
    b.set(0, h + 1 + r, 0, "redstone_block"), b.set(0, h + 1 + r, -1, "iron_bars"), b.set(0, h + 2 + 2 * r, -2 + round((r + 0) ** 2 / (r * 2.2)), "lightning_rod[facing=up]")
    b.fill(0, -b.pick(4, 6, 7), 0, 0, 3, 0, "chain[axis=y,waterlogged=true]"), b.fill(0, 1, 0, 0, 3, 0, "chain[axis=y]"), b.disc(0, 0, 1, -b.pick(5, 7, 8), -b.pick(5, 7, 8), "sea_lantern")
    b.entry = None
