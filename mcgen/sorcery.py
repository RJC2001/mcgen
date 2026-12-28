"""Pure magic, and places seen only in sleep: here nothing asks leave of weight or of reason."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .growth import Form, grown
from .parts import cone, gable, surroundings
from .places import LAND
from .shapes import blob, dress, line, sign

HOME = (*LAND, "end", "lush_caves", "warped_forest")
CRYSTAL = [("amethyst_block", 5), ("purple_stained_glass", 2), ("magenta_stained_glass", 1)]
RUNE = "crying_obsidian"
DREAM = ("plains", "forest", "birch_forest", "cherry", "mushroom", "snowy", "pale_garden", "savanna", "taiga", "beach", "end", "mountains", "jungle")


def begin(b: Build) -> str:
    """Dresses the build; tells the colour of the magic."""
    dye = b.rng.choice(("purple", "blue", "magenta", "light_blue"))
    dress(b, floor="dark_oak" if not b.style.hot else "warped", post="dark_oak" if not b.style.hot else "warped", glass=dye + "_stained_glass_pane", dye=dye, dye2="yellow", base="polished_blackstone_bricks", stone="deepslate_tiles", roof="deepslate_tiles",
          trim="purpur_block", accent="purpur_block", light="soul_lantern", wall="calcite")
    return dye


def sparks(b: Build, f: Form, many: int, y0: float, y1: float, r: float, dye: str) -> None:
    """Motes of light afloat."""
    for i in range(many):
        a, y, q = b.rng.uniform(0, 6.28), b.rng.uniform(y0, y1), r * b.rng.uniform(.8, 1.1)
        p = (f.n(math.cos(a) * q), f.n(y), f.n(math.sin(a) * q))
        if b.empty(*p):
            b.set(*p, b.rng.choice(("sea_lantern", "amethyst_block", dye + "_stained_glass")))


def shard(f: Form, x, y, z, r, up, down, stuff=None) -> None:
    """A crystal with two points."""
    f.lathe(x, z, max(0, y - down), y + up, lambda t: r * min(t * (up + down) / down, (1 - t) * (up + down) / up) if 0 < t < 1 else 0, 6, .05)
    f.solid(stuff or CRYSTAL)


def isle(f: Form, x, y, z, r, deep, top: str = "", stone=None) -> None:
    """A piece of land that hangs in the air."""
    b = f.b
    k = f.k
    cx, cz, cy = f.n(x), f.n(z), f.n(y)
    p = b.rng.uniform(0, 6)
    for i in range(-math.ceil(r * k) - 1, math.ceil(r * k) + 2):
        for j in range(-math.ceil(r * k) - 1, math.ceil(r * k) + 2):
            q = math.hypot(i, j) / (r * k) + .08 * math.sin(math.atan2(j, i) * 5 + p)
            if q <= 1:
                h = round(deep * k * (1 - q) ** .8 * (.8 + .3 * math.sin(i * 1.3 + j * .9 + p)))
                for d in range(h + 1):
                    if cy - d > 0:
                        b.set(cx + i, cy - d, cz + j, (top or b.style.ground if b.style.ground not in B.FALLING else top or "calcite") if d == 0 else b.mix(stone or [("stone", 4), ("andesite", 1), ("tuff", 1)] if b.style.key != "end" else "end_stone"))


def stones(b: Build, x: int, y1: int, z0: int, z1: int, dye: str) -> None:
    """Slabs afloat, one after the other, that lead up to ``y1`` at ``z1`` from the south."""
    n = y1
    for i in range(n):
        z = z0 - i
        for dx in (-1, 0, 1):
            b.set(x + dx, 1 + i, z, b.stair("purpur_block", "north"))
            b.fill(x + dx, 2 + i, z, x + dx, 4 + i, z, "air")
        if i % 3 == 0 and i:
            b.set(x - 2, 1 + i, z, "sea_lantern"), b.set(x + 2, 1 + i, z, "sea_lantern")
    for z in range(z1, z0 - n + 1):
        for dx in (-1, 0, 1):
            b.set(x + dx, y1, z, "purpur_block") if b.get(x + dx, y1, z).name in ("air", "purpur_stairs") else None


# ---------------------------------------------------------------------------
# magic
# ---------------------------------------------------------------------------
@grown("ringed_spire", HOME)
def ringed_spire(b: Build) -> None:
    """A tower round which rings turn, and a star caught at its top."""
    dye = begin(b)
    f = Form(b)
    f.lathe(0, 0, 0, 21, lambda t: 5.2 - 2.4 * math.sin(t * 2.2) + 2.2 * max(0, t - .6) * 2, 4, .12, 3.4)
    f.raise_(lambda x, y, z: RUNE if (x + z + y) % 11 == 0 else "purpur_block" if (round(math.atan2(z, x) * 1.27 + y * .18 / f.k) % 2) else b.mix([("deepslate_tiles", 4), ("polished_deepslate", 1)]), (0, 7, 14), "dark_oak_planks" if not b.style.hot else "warped_planks", (0, 0))
    f.panes(dye + "_stained_glass", 4)
    f.hoop(0, 9, 0, 9, [("gold_block", 3), (RUNE, 1)], "y", .32, .3), f.hoop(0, 14.6, 0, 7.6, [(dye + "_concrete", 3), ("sea_lantern", 1)], "y", -.4, 0), f.hoop(0, 4.6, 0, 10.4, [("purpur_block", 3), ("sea_lantern", 1)], "y", -.12, 0, lambda a: math.sin(a) < .7)
    for a in range(4):                     # claws and the star
        x, z = math.cos(a * 1.571 + .785), math.sin(a * 1.571 + .785)
        f.vein([(x * 3, 20.6, z * 3), (x * 4.4, 23, z * 4.4), (x * 2.6, 26, z * 2.6)], "purpur_block", .4, .2)
    f.orb(0, 24, 0, 1.7, dye + "_stained_glass", "sea_lantern")
    sparks(b, f, b.pick(6, 12, 20), 3, 24, 9, dye)
    f.door(0, 1, frame="polished_deepslate", real=b.style.floor)
    surroundings(b, 2, lamps=0)


@grown("flying_academy", HOME)
def flying_academy(b: Build) -> None:
    """A school of magic on an island of its own; stairs of light lead up."""
    dye = begin(b)
    f = Form(b, .8, 1, 1.25)
    y0 = f.n(9)
    isle(f, 0, 9, -1, 10.6, 9)
    look = [("calcite", 5), ("diorite", 1), ("white_terracotta", 1)]
    for x, z, q, h in ((0, -3, 3.4, 12), (-6.4, -1, 2.4, 8), (6.4, -2, 2.4, 9.4))[:b.pick(2, 3, 3)]:
        cx, cz, q = f.n(x), f.n(z), max(3, f.n(q))
        top = y0 + f.n(h)
        b.disc(cx, cz, q, y0 + 1, top, "air"), b.disc(cx, cz, q, y0 + 1, top, look, inner=q - .9), b.disc(cx, cz, q, y0, y0, "dark_oak_planks" if not b.style.hot else "warped_planks")
        for y in range(y0 + 5, top - 2, 5):
            b.disc(cx, cz, q - 1, y, y, b.style.floor + "_planks")
        last = y0 + (top - 3 - y0) // 5 * 5
        for y in range(y0 + 1, last + 1):
            b.set(cx, y, cz - q + 1, "ladder[facing=south]"), b.set(cx, y, cz - q, "calcite")
        b.disc(cx, cz, q, top, top, "purpur_block")
        cone(b, cx, cz, q, top + 1, "deepslate_tiles", "purpur_block", 1.5 if b.size != "large" else 1.25)
        for y in range(y0 + 2, top - 1, 5):
            for dx, dz in ((-q, 0), (q, 0)):
                b.fill(cx + dx, y, cz + dz, cx + dx, y + 1, cz + dz, dye + "_stained_glass")
        b.set(cx, y0 + 3, cz + q, "purpur_block"), b.door(cx, y0 + 1, cz + q)
    front = max(z for (x, y, z) in b.cells if y == y0 and abs(x) < 2)
    stones(b, 0, y0, front + y0, front + 1, dye)
    for x, z, h in ((-10, 7, 13), (10, 5, 15), (9, -9, 5), (-10, -8, 6))[:b.pick(2, 3, 4)]:
        shard(f, x, h, z, 1.2, 3, 3)
    shard(f, 0, 0, -1, 2.4, 5, 1)          # what holds the island up
    for x, z in ((3, 1), (-3, -4), (-1, 3)):
        shard(f, x, 0, z, 1.2, 3, 1)
    b.entry = (0, front + y0 + 1)
    surroundings(b, 1, lamps=0)


@grown("tower_of_books", HOME)
def tower_of_books(b: Build) -> None:
    """Books piled as high as a tower, each as thick as a storey, and an open one on the top."""
    dye = begin(b)
    f = Form(b, .8, 1, 1.25)
    y, many = 0, b.pick(2, 3, 4)
    covers = b.rng.sample(("red", "blue", "green", "purple", "brown", "cyan", "orange"), many)
    rooms = []
    for i, c in enumerate(covers):
        w, d, h = f.n(7.4) - b.rng.randint(0, 1), f.n(5.6) - i % 2, b.pick(5, 6, 5)
        ox, oz = b.rng.choice((-1, 0, 1)) if i else 0, b.rng.choice((-1, 0, 1)) if i else 0
        cover = c + "_terracotta" if c in ("brown", "green") else c + "_concrete"
        x0, x1, z0, z1 = ox - w, ox + w, oz - d, oz + d
        b.fill(x0, y, z0, x1, y + h, z1, "air")
        b.fill(x0, y, z0, x1, y, z1, cover), b.fill(x0, y + h, z0, x1, y + h, z1, cover)
        for x in range(x0 + 1, x1):        # leaves of paper on three sides, the back on the fourth
            for yy in range(y + 1, y + h):
                for z in (z0 + 1, z1 - 1):
                    b.set(x, yy, z, "white_wool" if yy % 2 else "birch_planks")
        for z in range(z0 + 1, z1):
            b.fill(x1 - 1, y + 1, z, x1 - 1, y + h - 1, z, "white_wool")
            for yy in range(y + 2, y + h, 2):
                b.set(x1 - 1, yy, z, "birch_planks")
        b.fill(x0, y, z0, x0, y + h, z1, cover)
        for yy in (y + 1, y + h - 1):      # gold on the back
            b.fill(x0, yy, z0, x0, yy, z1, "gold_block")
        b.fill(x0 + 1, y, z0 + 1, x1 - 2, y, z1 - 2, b.style.floor + "_planks")
        for x in (ox - 3, ox + 3):
            b.fill(x, y + 2, z1 - 1, x, y + 3, z1 - 1, dye + "_stained_glass")
        rooms.append((ox, oz, y, h, z1, d))
        y += h + 1
    for h in range(1, y):                  # one ladder through them all
        b.set(-2, h, -1, "ladder[facing=south]"), b.set(-2, h, -2, "bookshelf")
    b.set(-2, y, -2, b.fence())
    w = f.n(5)
    for x in range(-w, w + 1):             # the open book
        if x:
            e = y + round(abs(x) ** .5 * .9)
            for z in range(f.n(-4), f.n(4) + 1):
                if x == -2 and z in (-1, 0, 1, -2):
                    continue
                b.fill(x, y, z, x, e, z, "white_wool"), b.set(x, e, z, "black_wool" if (z % 2 == 0 and abs(x) not in (1, w) and abs(z) < f.n(4)) and b.chance(.8) else "white_wool")
    for i in range(b.pick(4, 7, 9)):       # signs that rise from the pages
        b.set(b.rng.randint(-w, w), y + 3 + i % 4, b.rng.randint(-3, 3), b.rng.choice(("sea_lantern", "gold_block", dye + "_stained_glass")))
    z1 = rooms[0][4]
    b.fill(0, 1, z1 - 1, 0, 2, z1 - 1, "air"), b.door(0, 1, z1 - 1), b.set(0, 1, z1, "air"), b.set(0, 2, z1, "air")
    b.fill(1, 0, z1 + 1, 1, 0, z1 + 3, "red_wool")      # the ribbon
    b.entry = (0, z1 + 1)
    surroundings(b, 2, lamps=0)


@grown("crystal_palace", (*HOME, "dripstone", "deep_dark"))
def crystal_palace(b: Build) -> None:
    """A palace that has grown as crystals do: halls inside the greatest of them."""
    dye = begin(b)
    f = Form(b)
    hue = {"purple": ("amethyst_block", "purple", "magenta"), "blue": ("lapis_block", "blue", "light_blue"), "magenta": ("purpur_block", "magenta", "pink"), "light_blue": ("packed_ice", "light_blue", "white")}[dye]
    if dye == "light_blue" and not b.style.cold:
        hue = ("diamond_block", "light_blue", "cyan")
    stuff = [(hue[0], 4), (hue[1] + "_stained_glass", 3), (hue[2] + "_stained_glass", 2)]
    face = lambda x, y, z: b.mix(stuff) if (round(math.atan2(z, x) * 3 / 3.1416) + y // 5) % 2 else hue[1] + "_stained_glass" if (x + y) % 5 else hue[0]  # noqa: E731
    lean = [(0, 0, 25, 5.4, 0, 0), (7, 2, 15, 3, 2.4, .6), (-7, 1, 17, 3.2, -2.6, .4), (3, -7, 14, 2.8, 1, -2.4), (-4, -6.4, 11, 2.6, -1.6, -2.2), (4.6, 6.6, 8, 1.9, 1.6, 2), (-5, 7, 6.4, 1.7, -1.6, 1.8)]
    for x, z, h, r, dx, dz in lean[1:b.pick(5, 7, 7)]:
        f.lathe(x, z, 0, h, lambda t, r=r: r if t < .7 else r * (1 - t) / .3, 6, .04, 0, lambda t, dx=dx, dz=dz: (dx * t, dz * t))
        f.solid(stuff)
    f.lathe(0, 0, 0, 25, lambda t: 5.6 if t < .72 else 5.6 * (1 - t) / .28, 6, .05)
    f.raise_(face, (0, 6, 12), "calcite", (0, 0))
    f.spots(.08, "sea_lantern", lambda x, y, z: y > 2)
    f.door(0, 1, frame="calcite")
    for i in range(b.pick(8, 14, 22)):     # splinters in the grass
        a, q = b.rng.uniform(0, 6.28), b.rng.uniform(8, 11)
        x, z = f.n(math.cos(a) * q), f.n(math.sin(a) * q)
        if b.empty(x, 1, z) and abs(x) > 2:
            b.set(x, 0, z, hue[0]), b.set(x, 1, z, "amethyst_cluster[facing=up]" if dye in ("purple", "magenta") else hue[1] + "_stained_glass")
    surroundings(b, 2, lamps=0)


@grown("summoning_circle", (*HOME, "deep_dark", "soul_valley", "nether_wastes", "basalt"))
def summoning_circle(b: Build) -> None:
    """A great sign in the ground, seven menhirs, and something bright that is just coming through."""
    dye = begin(b)
    f = Form(b)
    r = f.n(11)
    b.disc(0, 0, r, 0, 0, [("polished_deepslate", 4), ("deepslate_tiles", 2)])
    b.disc(0, 0, r - .4, 0, 0, dye + "_concrete", inner=r - 1.4), b.disc(0, 0, f.n(5), 0, 0, dye + "_concrete", inner=f.n(5) - 1)
    pts = [(math.sin(i * 6.2832 / 7) * (r - 1), -math.cos(i * 6.2832 / 7) * (r - 1)) for i in range(7)]
    for i in range(7):                     # a star of seven points
        (x, z), (u, v) = pts[i], pts[(i + 3) % 7]
        line(b, (x, 0, z), (u, 0, v), "sea_lantern")
        h = f.n(6 + i % 3)
        x, z = round(x), round(z)
        if not (abs(x) < 2 and z > 0):
            b.fill(x, 1, z, x, h, z, [("deepslate_tiles", 3), (RUNE, 1)]), b.set(x, h + 1, z, "soul_lantern[hanging=false]")
            for dx, dz in ((1, 0), (0, 1)):
                b.fill(x + dx, 1, z + dz, x + dx, h - 2, z + dz, "deepslate_tiles")
    shard(f, 0, 13, 0, 3.2, 8, 7)
    for i in range(b.pick(4, 6, 8)):
        a = i * 6.283 / b.pick(4, 6, 8)
        shard(f, math.cos(a) * 6.4, 11 + 3 * math.sin(a * 2), math.sin(a) * 6.4, .9, 2, 2)
    f.hoop(0, 12.6, 0, 8.6, [(dye + "_stained_glass", 3), ("sea_lantern", 1)], "y", .3)
    for y in range(1, f.n(5)):
        b.set(0, y, 0, dye + "_stained_glass")
    b.set(0, 0, f.n(4), "polished_deepslate"), b.set(0, 1, f.n(4), "enchanting_table"), b.set(-1, 1, f.n(4), "lectern[facing=south]"), b.chest(1, 1, f.n(4), "south", "stronghold_library")
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@grown("frozen_fall", HOME)
def frozen_fall(b: Build) -> None:
    """A tower that was falling when somebody stopped the time: its pieces hang where they were."""
    dye = begin(b)
    f = Form(b)
    wall = [("stone_bricks", 5), ("cracked_stone_bricks", 1), ("deepslate_bricks", 1)]
    r = f.n(5)
    cuts = [(0, 0, 0, 7, 0), (2.4, -1, 8.6, 6, .16), (5.4, 0, 16.6, 5, .42), (7.2, 1, 23.4, 3, .8)]
    p = b.rng.uniform(0, 6)
    for n, (ox, oz, y, h, tilt) in enumerate(cuts):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                d = math.hypot(x, z)
                if d > r + .3:
                    continue
                lo = 0 if n == 0 else round(1.4 * math.sin(math.atan2(z, x) * 3 + p + n))
                hi = f.n(h) + round(1.2 * math.sin(math.atan2(z, x) * 4 + p * 2 + n))
                for i in range(lo, hi + 1):
                    px, py = f.n(ox) + round(x * math.cos(tilt) + i * math.sin(tilt)), f.n(y) + round(i * math.cos(tilt) - x * math.sin(tilt))
                    if d > r - .9:
                        b.set(px, py, f.n(oz) + z, dye + "_stained_glass" if i == f.n(3) and (x == 0 or z == 0) else b.mix(wall))
                    elif i == 0 or i == lo and n:
                        b.set(px, py, f.n(oz) + z, b.style.floor + "_planks")
                    elif py > 0:
                        b.set(px, py, f.n(oz) + z, "air", keep=True)
    for i in range(b.pick(12, 24, 40)):    # stones on their way down
        a, q, y = b.rng.uniform(0, 6.28), b.rng.uniform(5.5, 10), b.rng.uniform(3, 26)
        x = f.n(math.cos(a) * q + y * .25)
        if b.empty(x, f.n(y), f.n(math.sin(a) * q)):
            b.set(x, f.n(y), f.n(math.sin(a) * q), b.rng.choice(("stone_bricks", "cracked_stone_bricks", "stone_brick_slab[type=bottom]", dye + "_stained_glass", "deepslate_bricks")))
    f.hoop(2.6, 12, -.6, 9, [(dye + "_stained_glass", 2), ("sea_lantern", 1)], "y", .2, 0, lambda a: math.sin(a * 6) > -.4)
    for y in range(1, f.n(8.6) + 1):       # the way up to the first piece that hangs
        b.set(0, y, -r + 1, "ladder[facing=south]"), b.set(0, y, -r, "stone_bricks")
    b.set(0, 3, r, "stone_bricks"), b.door(0, 1, r), b.fill(0, 1, r - 1, 0, 2, r - 1, "air")
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@grown("potion_house", HOME)
def potion_house(b: Build) -> None:
    """A flask as large as a house; someone has moved in, and the brew still bubbles above."""
    begin(b)
    f = Form(b)
    dye = b.rng.choice(("magenta", "lime", "light_blue", "orange", "purple", "red"))
    f.lathe(0, 0, 0, 21, lambda t: 9 * math.sin(min(1, t * 1.34 + .12) * 2.94) ** .55 if t < .66 else 2.5)
    lv = f.n(8)
    f.raise_(lambda x, y, z: "white_stained_glass" if y > f.n(13) else dye + "_stained_glass" if y > lv else "white_stained_glass" if (x * 3 + z * 5 + y) % 9 else "light_gray_stained_glass", (0, 8), "dark_oak_planks" if not b.style.hot else "warped_planks")
    for x, y, z in sorted(f.hollow):       # the brew, thick as jelly
        if lv < y <= f.n(12):
            b.set(x, y, z, dye + "_stained_glass" if y < f.n(12) or (x + z) % 3 else dye + "_concrete")
            if b.chance(.05):
                b.set(x, y, z, "sea_lantern" if b.chance(.6) else "white_stained_glass")
        elif y > f.n(12) and b.chance(.05):
            b.set(x, y, z, dye + "_stained_glass")
    r, y = f.n(2.5), f.n(21)
    b.disc(0, 0, r + 1, y - 1, y - 1, "white_stained_glass"), b.disc(0, 0, r, y, y + 2, "stripped_oak_wood[axis=y]"), b.disc(0, 0, r - 1, y + 3, y + 3, "oak_planks")
    f.hoop(0, 14.6, 0, 3.2, "brown_wool", thick=.3)
    b.disc(0, 0, f.n(8), 0, 0, "polished_blackstone_bricks", inner=f.n(6))
    f.levels = [0]
    f.door(0, 2, frame="polished_blackstone_bricks", real=b.style.floor)
    surroundings(b, 2, lamps=1)


# ---------------------------------------------------------------------------
# dreams
# ---------------------------------------------------------------------------
def doze(b: Build) -> tuple:
    a, c = b.rng.choice((("light_blue", "pink"), ("magenta", "yellow"), ("cyan", "white"), ("pink", "light_blue"), ("lime", "magenta")))
    dress(b, floor="cherry", post="birch", glass=a + "_stained_glass_pane", dye=a, dye2=c, base="diorite", stone="diorite", roof="cherry", trim="birch", accent="diorite", light="lantern", wall="white_terracotta", flat=False)
    return a, c


def cloud(b: Build, x, y, z, r, flat: float = .5) -> None:
    for i in range(4):
        a = i * 1.571 + b.rng.uniform(-.4, .4)
        blob(b, x + math.cos(a) * r * .8, y, z + math.sin(a) * r * .5, r * .7, r * flat * .8, r * .7, [("white_wool", 4), ("snow_block", 1), ("white_concrete", 1)], keep=True)
    blob(b, x, y + r * .1, z, r, r * flat, r * .8, [("white_wool", 4), ("snow_block", 1)], keep=True)


@grown("upside_down_house", DREAM)
def upside_down_house(b: Build) -> None:
    """A house that stands on its roof: the table hangs from the ceiling, and so does the garden."""
    a, c = doze(b)
    w, d, h = b.pick(4, 6, 8), b.pick(4, 5, 7), b.pick(5, 6, 6)
    rf = b.rng.choice(("crimson", "warped", "dark_oak", "spruce"))
    peak = w + 1
    for x in range(-w - 1, w + 2):         # the roof, ridge down
        y = abs(x)
        for z in range(-d - 1, d + 2):
            edge = abs(z) == d + 1
            if y <= peak:
                b.set(x, y, z, B.full(rf) if not edge else "birch_planks")
                if abs(z) == d:
                    b.fill(x, y + 1, z, x, peak, z, "white_terracotta")
                elif not edge:
                    b.fill(x, y + 1, z, x, peak, z, "air")
    y0, y1 = peak, peak + h                # walls and what used to be the floor
    b.fill(-w, y0, -d, w, y1, d, "air"), b.ring(-w, -d, w, d, y0, y1, "white_terracotta"), b.fill(-w, y1, -d, w, y1, d, "cherry_planks"), b.fill(-w - 1, y1 + 1, -d - 1, w + 1, y1 + 1, d + 1, b.style.under if b.style.under not in B.FALLING else "dirt"), b.fill(-w - 1, y1 + 2, -d - 1, w + 1, y1 + 2, d + 1, "grass_block" if b.style.key not in ("end",) else "end_stone")
    for x in (-w, w):
        for z in (-d, d):
            b.fill(x, y0, z, x, y1, z, "stripped_birch_log[axis=y]")
    b.fill(-w + 1, y0 - 1, -d + 1, w - 1, y0 - 1, d - 1, "birch_planks")                               # a floor for the guests
    for z in range(-d + 2, d - 1, 3):
        for x in (-w, w):
            b.fill(x, y1 - 3, z, x, y1 - 2, z, a + "_stained_glass")
    for x in (-w + 2, w - 2):
        b.fill(x, y1 - 3, d, x, y1 - 2, d, a + "_stained_glass")
    door = [(0, y1 - 1), (0, y1 - 2)]      # the old door, out of reach
    for x, y in door:
        b.set(x, y, d, "cherry_planks"), b.set(x, y, d + 1, sign("cherry_trapdoor", facing="south", half="bottom", open=True))
    for i, (x, z) in enumerate(((-w + 2, -d + 2), (w - 2, -d + 2), (w - 3, d - 2))):                   # furniture overhead
        b.set(x, y1 - 1, z, b.stair("cherry", "north", "top") if i else "bookshelf"), b.set(x + 1, y1 - 1, z, "bookshelf" if i == 0 else b.stair("cherry", "south", "top"))
    b.set(0, y1 - 1, 0, b.fence()), b.set(0, y1 - 2, 0, "birch_planks"), b.set(1, y1 - 2, 0, "birch_planks"), b.set(-1, y1 - 2, 0, "birch_planks"), b.set(0, y1 - 3, 0, "lantern[hanging=true]")
    for x in (-w + 1, w - 1):              # the chimney points down
        if x > 0:
            b.fill(x, abs(x) - 3, -d + 2, x, abs(x) - 1, -d + 2, "bricks", keep=True)
    lift = y0 - 1                          # the way in: a ladder through the ridge
    b.fill(0, 1, 0, 0, lift + 1, 0, "air")
    for y in range(1, lift + 1):
        b.set(0, y, 0, "ladder[facing=south]"), b.set(0, y, -1, "birch_planks")
    for z in range(1, d + 2):
        b.fill(0, 1, z, 0, 2, z, "air"), b.set(0, 0, z, "birch_planks")
        for x in (-1, 1):
            b.set(x, 2, z, B.full(rf)), b.set(x, 1, z, B.full(rf))
    b.set(0, 3, d, "white_terracotta")
    if b.style.key != "end":
        for x, z in ((-w, 0), (w, -2), (3, d)):
            b.set(x, y1 + 3, z, b.rng.choice(("poppy", "dandelion", "allium"))), b.set(x, y1 + 2, z, "grass_block")
    b.entry = (0, d + 2)
    surroundings(b, 2, lamps=1)


@grown("endless_stairs", DREAM)
def endless_stairs(b: Build) -> None:
    """Stairs that lead up, down and into themselves, with doors on every landing and no way to tell where is the top."""
    a, c = doze(b)
    stuff = b.rng.choice(("quartz_block", "purpur_block", "smooth_quartz", "prismarine_bricks", "polished_diorite"))
    w = b.pick(6, 9, 12)
    plain = B.full(stuff)
    high = b.pick(6, 6, 7)
    towers = [(-w, -w), (w, -w), (w, w), (-w, w)]
    lv = [1 + i * high for i in range(b.pick(3, 4, 4))]
    for i, (x, z) in enumerate(towers):    # four pillars with landings
        b.fill(x - 1, 0, z - 1, x + 1, lv[-1] + (3 if i % 2 else 5), z + 1, plain)
        for y in lv:
            b.fill(x - 2, y, z - 2, x + 2, y, z + 2, a + "_concrete"), b.ring(x - 1, z - 1, x + 1, z + 1, y + 1, y + 1, plain)
            way, (dx, _, dz) = list(B.SIDES.items())[(i + y) % 4]
            b.set(x + dx, y + 1, z + dz, sign("cherry_door", facing=B.OPPOSITE[way], half="lower", hinge="left", open=False)), b.set(x + dx, y + 2, z + dz, sign("cherry_door", facing=B.OPPOSITE[way], half="upper", hinge="left", open=False))
            b.set(x - 2, y + 1, z - 2, "lantern[hanging=false]")
    for j, y in enumerate(lv[:-1]):        # flights from pillar to pillar, some of them upside down
        for i in range(4):
            (x, z), (u, v) = towers[i], towers[(i + 1) % 4]
            sx, sz = (u > x) - (u < x), (v > z) - (v < z)
            run = 2 * w - 5
            up = (i + j) % 2 == 0
            for t in range(run + 1):
                px, pz = x + sx * (3 + t), z + sz * (3 + t)
                q = min(high, max(0, t - (run - high) // 2))
                yy = y + q if up else y + high - q
                face = next(k for k, (dx, _, dz) in B.SIDES.items() if (dx, dz) == ((sx, sz) if up else (-sx, -sz)))
                step = 0 < q <= high and t - (run - high) // 2 <= high
                for side in (-1, 0, 1):
                    p = (px + (side if sz else 0), yy, pz + (side if sx else 0))
                    b.set(*p, b.stair(stuff, face) if step else plain, keep=True)
                    b.set(p[0], yy - 1, p[2], b.stair(stuff, B.OPPOSITE[face], "top") if step else c + "_concrete", keep=True)
    b.disc(0, 0, b.pick(2, 3, 4), 0, 0, a + "_concrete")
    mid = lv[1] + 2                        # a moon in the middle
    blob(b, 0, mid + 1, 0, b.pick(2, 3, 4), b.pick(2, 3, 4), b.pick(2, 3, 4), [("ochre_froglight[axis=y]", 1), ("yellow_stained_glass", 3)])
    x, z = towers[3]
    for y in range(2):
        b.fill(x - 1, y, z + 3 - y, x + 1, y, z + 3 - y, b.stair(stuff, "north"))
    b.entry = (x, z + 4)
    surroundings(b, 1, lamps=0)


@grown("tilted_cube", DREAM)
def tilted_cube(b: Build) -> None:
    """A cube that has come to rest on one corner; the floors inside have stayed level."""
    a, c = doze(b)
    f = Form(b)
    f.turned(0, 11, 0, 7, .785, .955, 0)
    face = b.rng.choice((("white_concrete", a + "_concrete"), ("birch_planks", a + "_terracotta"), ("quartz_block", a + "_wool")))
    f.raise_(lambda x, y, z: face[(math.floor(x / 3) + math.floor(y / 3) + math.floor(z / 3)) % 2], (6, 11, 16), "cherry_planks", (0, 0))
    f.spots(1, a + "_stained_glass", lambda x, y, z: y % 5 in (3, 4) and (x * 3 + z * 7) % 11 == 0 and y > f.n(6))
    f.spots(.05, "pearlescent_froglight[axis=y]")
    r = f.n(5)
    b.disc(0, 0, r, 0, 0, "diorite"), b.disc(0, 0, r - 1, 0, 0, c + "_concrete", inner=r - 2)
    for y in range(1, f.n(6) + 1):         # up through the corner
        b.set(0, y, 0, "ladder[facing=south]"), b.set(0, y, -1, face[1])
        for z in range(1, 4):
            if y < 4 and (0, y, z) in f.shell | f.hollow:
                b.set(0, y, z, "air")
    for i in range(4):                     # threads that hold it
        x, z = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i]
        f.vein([(x * 9.4, 0, z * 9.4), (x * 8, 4, z * 8), (x * 5.4, 9, z * 5.4)], [("white_wool", 3), (a + "_wool", 1)], 0, keep=True), f.orb(x * 9.4, 1, z * 9.4, .8, a + "_concrete")
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@grown("moon_house", DREAM)
def moon_house(b: Build) -> None:
    """A crescent that has come down among clouds; a little house stands in its hollow."""
    a, c = doze(b)
    f = Form(b)
    cy = 14
    for x in range(-f.n(12), f.n(12) + 1):
        for y in range(f.n(cy - 12), f.n(cy + 12) + 1):
            u, v = x / f.k, y / f.k - cy
            if math.hypot(u, v) <= 11.4 and math.hypot(u - 3.4, v - 4) > 9.2:
                t = max(1, round((2.8 - .1 * math.hypot(u + 5, v + 6)) * f.k))
                for z in range(-t, t + 1):
                    b.set(x, y, z, "ochre_froglight[axis=y]" if b.chance(.12) and abs(z) == t else b.rng.choice(("yellow_concrete", "yellow_terracotta", "yellow_wool")) if b.chance(.3) else "yellow_wool") if y > 0 else None
    tops = [y for y in range(1, 32) if not b.empty(f.n(2), y, 0) and b.empty(f.n(2), y + 1, 0) and y < f.n(cy)]
    y0, cx = max(tops) + 1, f.n(2)
    w, d = b.pick(3, 3, 4), b.pick(2, 3, 3)
    b.fill(cx - w, y0 - 1, -d, cx + w, y0, d, "birch_planks"), b.ring(cx - w, -d, cx + w, d, y0 + 1, y0 + 3, "white_terracotta"), b.fill(cx - w + 1, y0 + 1, -d + 1, cx + w - 1, y0 + 3, d - 1, "air")
    gable(b, cx - w, -d, cx + w, d, y0 + 4, "warped", "birch", "white_terracotta", "x")
    b.set(cx - w + 1, y0 + 2, d, b.style.glass), b.set(cx + w - 1, y0 + 2, d, b.style.glass), b.door(cx, y0 + 1, d)
    b.fill(cx - 1, y0, d + 1, cx + 1, y0, d + 1, "birch_planks")
    for y in range(1, y0 + 1):             # a rope ladder
        b.set(cx, y, d + 2, "ladder[facing=south]"), b.set(cx, y, d + 1, "birch_planks" if y == y0 or y % 3 else "yellow_wool")
    b.set(cx, y0 + 1, d + 2, "air")
    for x, y, z, r in ((-7, 3, 2, 4), (6, 2, -3, 4), (0, 1.6, -4, 3.6), (9, 17, 1, 2.6)):
        cloud(b, x * f.k, y * f.k, z * f.k, r * f.k)
    for x, y, h in ((-3, 23, 3), (5, 24, 5), (9, 10, 4))[:b.pick(2, 3, 3)]:                            # stars on strings
        b.set(f.n(x + 2), f.n(y), 0, "ochre_froglight[axis=y]")
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b.set(f.n(x + 2) + dx, f.n(y) + dy, 0, "yellow_stained_glass", keep=True)
    b.entry = (cx, d + 4)
    for y in range(1, 4):
        for z in range(d + 3, d + 7):
            for x in (cx - 1, cx, cx + 1):
                if not b.empty(x, y, z):
                    b.set(x, y, z, "air")
    surroundings(b, 2, lamps=0)


@grown("doors_to_nowhere", DREAM)
def doors_to_nowhere(b: Build) -> None:
    """Doors that stand by themselves, each with another land behind it."""
    a, c = doze(b)
    r = b.pick(8, 11, 14)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if math.hypot(x, z) <= r + .3:
                b.set(x, 0, z, "white_concrete" if (x + z) % 2 == 0 else a + "_concrete")
    worlds = [("grass_block", "oak_planks", "blue"), ("sand", "yellow_terracotta", "orange"), ("snow_block", "packed_ice", "white"), ("netherrack", "magma_block", "red"), ("end_stone", "purpur_block", "purple"), ("moss_block", "mossy_cobblestone", "lime"), ("sculk", "deepslate", "black")]
    b.rng.shuffle(worlds)
    many = b.pick(4, 5, 7)
    woods = b.rng.sample(("oak", "spruce", "birch", "cherry", "crimson", "warped", "mangrove", "dark_oak"), many)
    spots = [(round(math.cos(1.5708 + (i + .5) * 6.2832 / many) * (r - 3)), round(math.sin(1.5708 + (i + .5) * 6.2832 / many) * (r - 3.5)) - 1) for i in range(many)]
    for i, (x, z) in enumerate(spots):
        ground, rock, sky = worlds[i]
        y = (0, 0, 2, 0, 3, 0, 2)[i] if z < 0 else 0
        for h in range(y):                 # some have risen a little
            b.fill(x - 1, 1 + h, z + 1 + y - h, x + 1, 1 + h, z + 1 + y - h, b.stair("diorite", "north"))
        b.fill(x - 1, max(y, 0), z - 2, x + 1, max(y, 0), z + 1, "diorite")
        b.fill(x - 1, y + 1, z, x + 1, y + 4, z, sky + "_concrete"), b.fill(x - 1, y + 1, z - 2, x + 1, y + 4, z - 2, sky + "_concrete")
        b.set(x, y + 1, z - 1, "air"), b.set(x, y + 2, z - 1, "sea_lantern")
        b.door(x, y + 1, z, "north", wood=woods[i])
        b.fill(x - 1, y, z - 2, x + 1, y, z - 1, ground if ground not in B.FALLING else "smooth_sandstone" if b.style.family in ("desert", "beach") else "yellow_concrete")
        for h, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, -2), (1, -2), (0, -2))):                   # the other land leaks out
            b.fill(x + dx, y + 1, z + dz, x + dx, y + 1 + h % 3, z + dz, rock)
        b.set(x, y + 5, z, "lantern[hanging=false]"), b.set(x, y + 4, z - 1, sky + "_stained_glass")
    k = b.pick(4, 6, 8)                    # a clock that has melted, in the middle
    b.fill(0, 1, 0, 0, k + 2, 0, "stripped_birch_log[axis=y]")
    for x in range(-k // 2 - 1, k // 2 + 2):
        for y in range(-k // 2 - 1, k // 2 + 2):
            d = math.hypot(x, y)
            if d <= k / 2 + .4:
                b.set(x, k + 2 + y, 1, "gold_block" if d > k / 2 - .6 else "black_concrete" if x == 0 and y >= 0 or y == 0 and x >= 0 else "white_concrete")
    for x, n in ((-1, 2), (1, 3), (2, 1)):
        for h in range(n):
            y = k + 2 - k // 2 - 1 - h
            b.set(x, y, 1, "gold_block" if h == n - 1 else "white_concrete") if y > 0 else None
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@grown("cloud_bed", DREAM)
def cloud_bed(b: Build) -> None:
    """A bed for a giant among the clouds; a door under the pillow leads into the dream itself."""
    a, c = doze(b)
    w, n = b.pick(5, 7, 8), b.pick(7, 9, 10)
    base = b.pick(3, 4, 5)
    for sx in (-1, 1):
        for z in (-n, n):
            b.fill(sx * w, 0, z, sx * w, base + (7 if z < 0 else 4), z, "stripped_cherry_log[axis=y]"), b.set(sx * w, base + (8 if z < 0 else 5), z, "gold_block")
    b.fill(-w, 0, -n, w, 0, n, "cherry_planks"), b.ring(-w, -n, w, n, 1, base, "cherry_planks", keep=True), b.fill(-w + 1, 1, -n + 1, w - 1, base, n - 1, "air")
    b.fill(-w + 1, base + 1, -n + 1, w - 1, base + 2, n - 1, "white_wool")
    for x in range(-w, w + 1):             # the quilt
        for z in range(-n + b.pick(5, 7, 9), n + 1):
            h = base + 3 + (1 if (x + z) % 4 == 0 and abs(x) < w - 1 and b.size != "small" else 0)
            block = (a if (x // 2 + z // 2) % 2 else c) + "_wool"
            if abs(x) < w:
                b.fill(x, base + 3, z, x, h, z, block)
            else:
                b.fill(x, base, z, x, base + 3, z, block, keep=False)
    for s in (-1, 1):                      # pillows
        blob(b, s * w * .48, base + 3.6, -n + 3, w * .42, 1.3, 1.9, "white_wool")
    b.fill(-w + 1, base + 3, -n, w - 1, base + 6, -n, "cherry_planks"), b.fill(-2, base + 7, -n, 2, base + 7, -n, "cherry_planks")
    for x in (-w + 2, 0, w - 2):
        b.set(x, base + 5, -n, "gold_block")
    if b.size != "small":                  # somebody sleeps in it
        blob(b, 0, base + 4, n * .25, 2.2, 1.7, n * .42, (a + "_wool"), keep=False), blob(b, 0, base + 5, -n + 4, 1.6, 1.5, 1.5, "pink_terracotta"), blob(b, 0, base + 5.8, -n + 3, 1.8, 1.2, 1.4, "brown_wool")
    b.set(0, 3, n, "cherry_planks"), b.door(0, 1, n)
    for x, z in ((-w - 1, -n + 3), (w + 1, -n + 4), (-w - 1, n - 3), (w + 1, n - 4), (0, -n - 1)):
        cloud(b, x, 1.4, z, b.pick(2, 3, 4), .6)
    for x, y, z in ((-w, base + 11, 0), (w - 1, base + 12, -3), (1, base + 13, 4)):                      # dreams above
        cloud(b, x * .7, min(y, 26), z, b.pick(1.6, 2, 2.4))
    b.entry = (0, n + 1)
    surroundings(b, 1, lamps=0)


@grown("sky_fish", DREAM)
def sky_fish(b: Build) -> None:
    """A fish that swims through the air with a lit cabin in its belly; an anchor keeps it here."""
    a, c = doze(b)
    f = Form(b)
    cy = 14
    f.ball(0, cy, 0, 11, 6, 4.8), f.ball(-5, cy, 0, 7, 5.4, 4.6)
    scale = lambda x, y, z: b.style.glass.replace("_pane", "") if y in (f.n(cy), f.n(cy) + 1) and x % 4 == 0 and abs(x) < f.n(7) else (a if ((x + (y % 2) * 2) // 2) % 2 else c) + "_terracotta" if abs(z) > 0 and y < f.n(cy + 3) else a + "_concrete"  # noqa: E731
    f.raise_(scale, (cy - 3,), "cherry_planks")
    fins = c + "_stained_glass"
    k = f.k
    for x in range(f.n(9), f.n(16)):       # the tail
        q = (x / k - 9) * 1.05 + 1
        for y in range(-round(q * k), round(q * k) + 1):
            if x < f.n(14) + abs(y) * .3:
                b.set(x, f.n(cy) + y, 0, fins if y % 2 else a + "_concrete", keep=True)
    for x in range(-f.n(5), f.n(6)):       # and the fins
        q = 3.4 * math.sin((x / k + 5) / 11 * 3.14)
        b.fill(x, f.n(cy + 5), 0, x, f.n(cy + 5.4 + q), 0, fins if x % 2 else a + "_concrete", keep=True)
    for s in (-1, 1):
        for i in range(f.n(5)):
            b.fill(-1 + i, f.n(cy - 2) - i // 2, s * (f.n(4.4) + i // 2 + 1), 1 + i, f.n(cy - 2) - i // 2, s * (f.n(4.4) + i // 2 + 1), fins)
        f.orb(-8.6, cy + 1.4, s * 3, 1.5, "white_concrete"), f.orb(-9, cy + 1.4, s * 4.2, .7, "black_concrete")
    b.fill(-f.n(11) - 1, f.n(cy - 2), -1, -f.n(11), f.n(cy - 2) + 1, 1, "pink_concrete"), b.set(-f.n(11) - 1, f.n(cy - 2), 0, "black_concrete")
    y0 = f.n(cy - 3)            # a ladder and a hatch
    for y in range(1, y0 + 1):
        b.set(0, y, 1, "ladder[facing=south]"), b.set(0, y, 0, "stripped_birch_log[axis=y]")
    b.set(0, y0 + 1, 1, "air")
    x = f.n(-8)
    for y in range(3, f.n(cy)):            # the anchor
        if b.empty(x, y, 0):
            b.set(x, y, 0, "chain[axis=y]")
    b.set(x, 2, 0, "iron_block"), b.fill(x - 2, 1, 0, x + 2, 1, 0, "iron_block"), b.set(x - 2, 2, 0, "iron_block"), b.set(x + 2, 2, 0, "iron_block")
    cloud(b, f.n(6), 2, f.n(-4), 3.6 * k), cloud(b, f.n(-4), f.n(21) + 1, f.n(-3), 2.4 * k)
    b.entry = (0, 4)
    surroundings(b, 2, lamps=0)
