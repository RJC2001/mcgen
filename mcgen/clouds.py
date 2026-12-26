"""Above the clouds: castles of the titans, angels and winged horses."""

from __future__ import annotations

import math

from .build import Build
from .kinds import kind
from .kit import hall, tower
from .parts import Room, cone, furnish, surroundings
from .places import END, LAND
from .shapes import blob, column, line

SKY = (*LAND, *END)
STORE, BOOKS = "end_city_treasure", "stronghold_library"
CLOUD = [("white_wool", 5), ("snow_block", 2), ("white_concrete", 1)]
WHITE = [("smooth_quartz", 6), ("quartz_bricks", 2)]
AZURE = "blue_stained_glass"


def cloud(b: Build, r: float, y: int, thick: float = 2.2, stuff=CLOUD) -> None:
    """A flat cloud whose top is at level ``y``."""
    b.disc(0, 0, r - .5, y, y, stuff), b.disc(0, 0, r - 1.5, y - 1, y - 1, stuff)
    n = round(r * 1.3)
    for i in range(n):
        a = i * 2 * math.pi / n
        q = b.rng.uniform(1.6, 2.7)
        blob(b, math.cos(a) * (r - 1.6), y - .8, math.sin(a) * (r - 1.6), q, min(q, thick) * .6, q, stuff, keep=True)
    for i in range(3):
        blob(b, b.rng.uniform(-r, r) * .4, y - thick, b.rng.uniform(-r, r) * .4, r * .45, thick * .8, r * .45, stuff, keep=True)
    for c in [c for c in b.cells if c[1] == y + 1 and b.cells[c].name in ("white_wool", "snow_block", "white_concrete") and math.hypot(c[0], c[2]) < r - 2]:
        b.drop(*c)


def stairway(b: Build, z: int, y: int, wide: int = 1) -> int:
    """Broad steps from the ground at the south up to level ``y`` at ``z``; tells where they begin."""
    for i in range(y):
        for x in range(-wide, wide + 1):
            b.set(x, y - i, z + i, "smooth_quartz_stairs[facing=north]"), b.set(x, y - i - 1, z + i, "smooth_quartz")
            for k in range(1, 4):
                b.set(x, y - i + k, z + i, "air")
    return z + y


def legs(b: Build, r: float, y: int, n: int = 3) -> None:
    """Columns of mist that carry a cloud."""
    for i in range(n):
        a = i * 2 * math.pi / n + .5
        x, z = math.cos(a) * r, math.sin(a) * r
        for yy in range(0, y):
            b.disc(round(x), round(z), 1.2 - math.sin(yy / max(1, y - 1) * math.pi) * .8, yy, yy, "white_stained_glass" if 0 < yy < y - 1 else CLOUD, keep=True)


def wing(b: Build, x, y, z, s: int, size: float, stuff="smooth_quartz", lean: float = 0) -> None:
    """Feathers in a fan, out to the side ``s``."""
    n = max(4, round(size * .9))
    for i in range(n):
        t = i / (n - 1)
        a = 1.25 - t * 1.5
        long = size * (1 - .45 * t)
        line(b, (x, y - i * .4, z), (x + s * math.cos(a) * long, y - i * .4 + math.sin(a) * long, z - lean * long), stuff)


@kind("cloud_castle", SKY)
def cloud_castle(b: Build) -> None:
    """A white castle on a cloud, with steps down to the earth."""
    r, y, h, q = b.pick((7, 4, 7, 2), (9, 5, 9, 3), (11, 6, 11, 4))
    legs(b, r * .55, y), cloud(b, r, y)
    b.disc(0, 0, r - 2, y, y, "polished_diorite")
    room = Room(b, -q, -q, q, q, y + 1, 5)
    b.disc(0, 0, q + 1.4, y + 1, y + h - 2, WHITE), b.disc(0, 0, q + .4, y + 1, y + 6, "air")
    b.disc(0, 0, q + 2, y + h - 1, y + h - 1, "smooth_quartz")
    cone(b, 0, 0, q + 1, y + h, "waxed_cut_copper", "gold_block", 1.7)
    for a in range(4):
        t = a * math.pi / 2 + math.pi / 4
        x, z = round(math.cos(t) * (r - 3)), round(math.sin(t) * (r - 3))
        b.disc(x, z, 1.4, y, y + h - 3, WHITE), cone(b, x, z, 1, y + h - 2, "waxed_cut_copper", "smooth_quartz", 1.9)
        b.set(x, y + 4, z + (1 if z > 0 else -1), AZURE)
    for x, z in ((-q - 1, 0), (q + 1, 0), (0, -q - 1)):
        b.fill(x, y + 3, z, x, y + 4, z, AZURE)
    b.fill(0, y + 1, q + 1, 0, y + 3, q + 2, "air"), b.fill(-1, y + 1, q + 1, 1, y + 3, q + 1, WHITE), b.door(0, y + 1, q + 1)
    hall(b, room, 0, q)
    furnish(room, ["lamp", "chest:" + STORE, "bed:white", "shelf", "lectern", "chest:" + BOOKS, "plant", "banner:light_blue"][:b.pick(4, 7, 8)])
    if b.empty(0, y + 5, 0):
        b.lamp(0, y + 6, 0, hanging=True)
    z = r - 1
    b.fill(-1, y, q + 2, 1, y, z, "polished_diorite"), b.fill(-1, y + 1, q + 2, 1, y + 3, z, "air")
    b.entry = (0, stairway(b, z + 1, y))
    surroundings(b, 1, lamps=0)


@kind("titan", SKY)
def titan(b: Build) -> None:
    """A giant of the storm, a bolt of lightning in his hand."""
    k = b.pick(1, 1.4, 1.8)
    p = lambda v: round(v * k)  # noqa: E731
    skin, cloth = [("calcite", 1), ("smooth_quartz", 5)], "white_wool"
    box = lambda x0, y0, z0, x1, y1, z1, what=skin: b.fill(p(x0), p(y0), p(z0), p(x1), p(y1), p(z1), what)  # noqa: E731
    b.disc(0, 0, p(5), 0, 0, "polished_andesite"), b.disc(0, 0, p(4), 1, 1, CLOUD)
    for s in (-1, 1):
        box(s * .8, 1, -.6, s * 2, 6, .8), box(s * .8, 1, -.6, s * 2, 2.4, 1.4, "gold_block")
    box(-2.2, 5, -1, 2.2, 7.4, 1, cloth), box(-2.2, 7, -1, 2.2, 7.4, 1, "gold_block"), box(-2.4, 7.6, -1, 2.4, 12, 1), box(-2.4, 9.6, 1, .4, 11.8, 1.4, cloth)
    box(-1, 12, -.8, 1, 14.6, 1), box(-1, 14.7, -.8, 1, 14.7, 1, "gold_block"), box(-1, 12, 1.3, 1, 13, 1.4, cloth)
    f = p(1)
    for s in (-1, 1):
        b.set(p(s * .6) or s, p(14) - (k > 1), f, "sea_lantern")
    b.set(0, p(14.7) + 1, 0, "gold_block")
    line(b, (p(-3), p(11), 0), (p(-4), p(7), p(1)), skin, .5 * k), blob(b, p(-4), p(7), p(1), k * .8, k * .8, k * .8, skin)
    line(b, (p(3), p(11), 0), (p(5), p(14), p(.6)), skin, .5 * k), blob(b, p(5), p(14), p(.6), k * .8, k * .8, k * .8, skin)
    x, y = p(5), p(14)                     # the bolt
    top = min(30, y + p(5))
    z = p(.6) + 1
    line(b, (x - 1, y - p(4), z), (x + 1, y - 1, z), "yellow_concrete"), line(b, (x + 1, y - 1, z), (x - 1, y, z), "sea_lantern"), line(b, (x - 1, y, z), (x + 1, y + p(2), z), "yellow_concrete"), line(b, (x + 1, y + p(2), z), (x - 1, y + p(2) + 1, z), "sea_lantern"), line(b, (x - 1, y + p(2) + 1, z), (x + 1, top, z), "yellow_concrete")
    b.fill(p(-4), 1, p(1), p(-4), p(6), p(1), "smooth_quartz")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("angel_gate", SKY)
def angel_gate(b: Build) -> None:
    """Gold bars between white pillars with wings."""
    w, h, size = b.pick((3, 8, 5), (4, 10, 7), (5, 13, 9))
    b.fill(-w - 2, 0, -2, w + 2, 0, 2, "polished_diorite"), b.disc(0, 0, w + 4, 0, 0, "polished_diorite", keep=True)
    for s in (-1, 1):
        b.fill(s * (w + 1) - 1, 0, -1, s * (w + 1) + 1, 1, 1, "smooth_quartz"), b.fill(s * (w + 1), 2, 0, s * (w + 1), h, 0, "quartz_pillar[axis=y]"), b.fill(s * (w + 1) - 1, h, -1, s * (w + 1) + 1, h, 1, "smooth_quartz")
        b.fill(s * (w + 1), 2, 1, s * (w + 1), h - 1, 1, "quartz_pillar[axis=y]")
        wing(b, s * (w + 2), h - 2, 0, s, size), b.set(s * (w + 1), h + 1, 0, "gold_block"), b.set(s * (w + 1), h + 2, 0, "sea_lantern")
        for x in range(1, w + 1):          # an open wing of the gate
            top = h - 3 + round(2.4 * math.cos(x / (w + 1) * 1.5))
            b.set(s * x, h - 1 + round(2.2 * math.cos(x / (w + 1) * 1.5)), 0, "gold_block"), b.set(s * x, h - 2 + round(2.2 * math.cos(x / (w + 1) * 1.5)), 0, "gold_block")
            if x == w:
                b.fill(s * x, 1, 1, s * x, top, 2, "iron_bars"), b.fill(s * x, 1, 3, s * x, 1, 3, "gold_block"), b.set(s * x, top + 1, 1, "gold_block"), b.set(s * x, top + 1, 2, "gold_block")
    y = h + 2
    b.fill(0, y - 1, 0, 0, y, 0, "gold_block"), b.set(0, y + 1, 0, "gold_block")
    for i in range(12):                    # a halo
        a = i * math.pi / 6
        b.set(round(math.cos(a) * 1.8), y + 3 + round(math.sin(a) * 1.8), 0, "ochre_froglight[axis=y]")
    b.fill(-1, 0, 2, 1, 0, w + 4, "gold_block" if b.size == "large" else "smooth_quartz")
    b.entry = (0, w + 5)
    surroundings(b, 1, trees=1, lamps=0)


@kind("gargoyle_tower", SKY)
def gargoyle_tower(b: Build) -> None:
    """A tower of the wizards with watchers of stone on every ledge."""
    r, h = b.pick((3, 11), (3, 16), (4, 20))
    tower(b, 0, 0, r, h, WHITE, "polished_andesite", things=["chest:" + STORE, "shelf", "brewing_stand", "bed:light_blue", "chest:" + BOOKS, "shelf", "enchanting_table", "lectern"], glass=AZURE)
    b.disc(0, 0, r + 2, 0, 0, "polished_diorite")
    stone = [("andesite", 2), ("cobbled_deepslate", 1)]
    for i, y in enumerate((5, 10, 15, 20)):
        if y <= h:
            b.disc(0, 0, r + 1, y, y, "smooth_quartz", inner=r + .2)
            for a in range(4 * (i % 2 == 0)):
                t = a * math.pi / 2 + math.pi / 4
                c, s = round(math.cos(t) * 1.2), round(math.sin(t) * 1.2)
                x, z = round(math.cos(t) * (r + 2)), round(math.sin(t) * (r + 2))
                line(b, (round(math.cos(t) * r), y, round(math.sin(t) * r)), (x, y, z), "smooth_quartz")
                b.fill(x, y + 1, z, x, y + 2, z, stone), b.set(x + c, y + 2, z + s, stone[0][0])
                for e in (-1, 1):
                    b.set(x - e * s, y + 2, z + e * c, "cobbled_deepslate"), b.set(x - e * s, y + 3, z + e * c, "cobbled_deepslate")
    b.fill(0, h + 1, 0, 0, h + 3, 0, "lightning_rod[facing=up]")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1)


@kind("sky_temple", SKY)
def sky_temple(b: Build) -> None:
    """A round temple on a cloud, and a rainbow to climb."""
    r, y, h = b.pick((6, 4, 5), (8, 5, 6), (10, 7, 7))
    legs(b, r * .5, y), cloud(b, r, y), b.disc(0, 0, r - 2, y, y, "smooth_quartz"), b.disc(0, 0, r - 3, y + 1, y + 1, "smooth_quartz")
    n, q = b.pick(6, 8, 10), r - 3
    for i in range(n):
        a = (i + .5) * 2 * math.pi / n
        column(b, round(math.cos(a) * q), round(math.sin(a) * q), y + 2, y + 1 + h, "smooth_quartz", "quartz_pillar[axis=y]")
    b.disc(0, 0, q + 1, y + h + 2, y + h + 2, "smooth_quartz")
    for i in range(q + 1):
        b.disc(0, 0, math.sqrt(max(0, q * q - i * i)), y + h + 3 + i * 2 // 3, y + h + 3 + i * 2 // 3, "waxed_cut_copper")
    b.set(0, y + 2, 0, "smooth_quartz"), b.set(0, y + 3, 0, "beacon"), b.chest(-1, y + 2, 0, "south", STORE), b.set(1, y + 2, 0, "potted_blue_orchid"), b.set(0, y + h + 1, 0, "lantern[hanging=true]")
    for i, dye in enumerate(("red", "orange", "yellow", "lime", "light_blue", "purple")):        # the rainbow
        R = b.pick(7, 9, 10) + b.pick(3, 4, 5) - i
        for a in range(0, 61):
            t = math.pi * a / 60
            x, v = round(math.cos(t) * R), round(math.sin(t) * R)
            b.set(x, v, -r - 1, dye + "_stained_glass")
    z = r - 1
    b.fill(-1, y + 1, q, 1, y + 1, z - 1, "air"), b.fill(-1, y, q, 1, y, z, "smooth_quartz"), b.fill(-1, y + 1, q - 1, 1, y + 1, q - 1, "smooth_quartz_stairs[facing=north]"), b.fill(-1, y + 1, z, 1, y + 3, z, "air")
    b.entry = (0, stairway(b, z + 1, y))
    surroundings(b, 1, lamps=0)


@kind("pegasus", SKY)
def pegasus(b: Build) -> None:
    """A winged horse that rears on its rock."""
    k = b.pick(1, 1.5, 2)
    p = lambda v: round(v * k)  # noqa: E731
    white, gold = "smooth_quartz", "gold_block"
    b.disc(0, 0, p(5), 0, 0, "polished_andesite"), b.disc(0, 0, p(3.6), 1, p(1), [("andesite", 2), ("stone", 2), ("polished_andesite", 1)]), b.disc(0, 0, p(3), p(1) + 1, p(1.8), CLOUD)
    y = p(1.8)
    thick = .55 * k
    for s in (-1, 1):
        z = p(s * .8)
        line(b, (-p(1.6), y + p(4), z), (-p(2.4), y + p(2), z), white, thick * .8), line(b, (-p(2.4), y + p(2), z), (-p(1.6), y, z), white, thick * .6), b.set(-p(1.6), y, z, gold)
        line(b, (p(1.6), y + p(6), z), (p(3.4), y + p(5.6) + s, z), white, thick * .7), line(b, (p(3.4), y + p(5.6) + s, z), (p(3.2), y + p(4) + s, z), white, thick * .5), b.set(p(3.2), y + p(4) + s, z, gold)
        for i in range(max(4, p(4.5))):    # wings to both sides
            t = i / max(3, p(4.5) - 1)
            a, long = 1.2 - t * 1.3, (7 - 3 * t) * min(k, 1.7)
            line(b, (p(.4) - i * .7, y + p(6.4) - i * .3, s * p(1)), (p(.4) - i * 1.1, y + p(6.4) + math.sin(a) * long, s * (p(1) + math.cos(a) * long)), "white_concrete" if i % 2 else white)
    line(b, (-p(1.8), y + p(4), 0), (p(1.4), y + p(6.4), 0), white, 1.25 * k), line(b, (p(1.6), y + p(6.6), 0), (p(2.6), y + p(9.6), 0), white, .85 * k)
    line(b, (p(2.6), y + p(9.8), 0), (p(4.6), y + p(9), 0), white, .75 * k)
    for s in (-1, 1):
        b.set(p(3.2), y + p(10), s * max(1, p(.75)), "black_concrete")
    line(b, (p(1), y + p(7.6), 0), (p(1.8), y + p(10.4), 0), gold, .3 * k), line(b, (-p(2.6), y + p(4.4), 0), (-p(4), y + p(2), 0), gold, .4 * k)
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("storm_altar", SKY)
def storm_altar(b: Build) -> None:
    """Rods of copper call the lightning out of a dark cloud."""
    r, h = b.pick((5, 9), (7, 12), (9, 16))
    b.disc(0, 0, r + 1, 0, 0, "polished_andesite"), b.disc(0, 0, r - 1, 1, 1, "polished_deepslate"), b.disc(0, 0, r - 3, 2, 2, "polished_andesite")
    n = b.pick(4, 6, 8)
    for i in range(n):
        a = (i + .5) * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 0, z, x, 4, z, "polished_deepslate"), b.fill(x, 5, z, x, 5, z, "waxed_weathered_copper"), b.fill(x, 6, z, x, 7, z, "lightning_rod[facing=up]")
        line(b, (x, 1, z), (x * .4, 2, z * .4), "waxed_oxidized_copper")
    b.fill(0, 3, 0, 0, 3, 0, "waxed_copper_block"), blob(b, 0, 5, 0, 1.3, 1.3, 1.3, [("light_blue_stained_glass", 1), ("sea_lantern", 1)])
    points = [(0, 6, 0), (1, 6 + (h - 6) * .35, 0), (-1, 6 + (h - 6) * .4, 0), (1, 6 + (h - 6) * .75, 1), (0, 6 + (h - 6) * .8, 0), (0, h, 0)]
    for p, q in zip(points, points[1:]):   # the bolt
        line(b, p, q, "sea_lantern" if p[0] else "light_blue_stained_glass")
    dark = [("gray_wool", 4), ("light_gray_wool", 2), ("gray_concrete", 1)]
    for i in range(b.pick(4, 6, 8)):
        a = i * 2 * math.pi / b.pick(4, 6, 8)
        blob(b, math.cos(a) * r * .5, h + 1 + b.rng.uniform(-.4, .8), math.sin(a) * r * .5, r * .42, b.pick(1.4, 1.9, 2.5), r * .42, dark)
    blob(b, 0, h + 1, 0, r * .55, b.pick(1.6, 2.4, 3.2), r * .55, dark)
    b.chest(0, 3, 2, "south", STORE)
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)
