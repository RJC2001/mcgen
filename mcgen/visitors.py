"""Those who came from far away: machines and dwellings of beings that never knew a wall or a roof."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .growth import Form, grown, patches
from .parts import surroundings
from .places import LAND
from .shapes import dress, sign

HOME = (*(b for b in LAND if b not in ("mangrove",)), "end", "deep_dark")
SHIP = [("polished_deepslate", 5), ("deepslate_tiles", 2), ("gray_concrete", 1)]
SLEEK = [("cyan_terracotta", 1), ("waxed_oxidized_copper", 5), ("dark_prismarine", 1)]


def begin(b: Build) -> tuple:
    """Dresses the build; tells the hull, the light and the glass of these visitors."""
    glow, glass = b.rng.choice((("verdant_froglight[axis=y]", "lime_stained_glass"), ("sea_lantern", "cyan_stained_glass"), ("pearlescent_froglight[axis=y]", "magenta_stained_glass")))
    hull = b.rng.choice((SHIP, SLEEK, [("purpur_block", 5), ("obsidian", 1)], [("light_gray_concrete", 5), ("iron_block", 1), ("smooth_stone", 1)]))
    dress(b, floor="warped", post="warped", glass=glass, dye=glass.split("_")[0], dye2="black", base="polished_deepslate", stone="polished_deepslate", roof="polished_deepslate", trim="purpur_block", accent="polished_deepslate", light="end_rod")
    return hull, glow, glass


def around(b: Build, glow: str = "", scorched: bool = True) -> None:
    surroundings(b, 2, lamps=0)
    if scorched:
        patches(b, [("blackstone", 3), ("coal_block", 1), ("tuff", 2)], .3)


def bands(f: Form, hull, glow: str, every: int = 5, phase: int = 0):
    """A hull with rings of light."""
    return lambda x, y, z: glow if (y + phase) % every == 0 and (abs(round(math.atan2(z, x) * 8)) % 3) == 0 else f.b.mix(hull)


@grown("star_temple", HOME)
def star_temple(b: Build) -> None:
    """Lenses stacked on a shaft of light; the uppermost hangs free."""
    hull, glow, glass = begin(b)
    f = Form(b)
    for y, r, h in ((2, 10.4, 3.4), (9, 8, 3), (15.4, 5.6, 2.6)):
        f.ball(0, y, 0, r, h, r)
    f.lathe(0, 0, 0, 16, lambda t: 2.6)
    f.raise_(lambda x, y, z: glow if y in (f.n(2), f.n(9), f.n(15.4)) and (abs(round(math.atan2(z, x) * 10)) % 3 == 0) else glass if math.hypot(x, z) < f.n(3.2) and y % 3 else b.mix(hull), (0, 7.4, 14), "purpur_block", (0, 0))
    f.ball(0, 22.4, 0, 3.4, 1.8, 3.4)
    f.solid(lambda x, y, z: glow if math.hypot(x, z) < 1.5 else b.mix(hull))
    for y in range(f.n(18.6), f.n(20.6)):
        b.set(0, y, 0, "end_rod[facing=up]")
    for i in range(b.pick(4, 6, 8)):       # fins
        a = i * 6.283 / b.pick(4, 6, 8) + .4
        x, z = math.cos(a), math.sin(a)
        f.vein([(x * 9, 3, z * 9), (x * 11, 5, z * 11), (x * 10.6, 9.6, z * 10.6)], hull, .4), f.orb(x * 10.6, 10.4, z * 10.6, .3, glow) if abs(x) > .3 or z < 0 else None
    f.door(0, 4, w=1, h=3, frame="polished_deepslate")
    around(b)


@grown("tripod", HOME)
def tripod(b: Build) -> None:
    """It walks on three legs, and its eye has just found somebody."""
    hull, glow, glass = begin(b)
    f = Form(b)
    f.ball(0, 19, 0, 7.4, 4.4, 7.4), f.ball(0, 21.6, 0, 4.6, 4, 4.6)
    f.raise_(lambda x, y, z: glow if y == f.n(19) and (x + z) % 2 == 0 else glass if y > f.n(22) else b.mix(hull), (17,), "polished_deepslate")
    f.spots(.05, glow, lambda x, y, z: y > f.n(17))
    r, y0 = b.pick(2, 3, 3), f.n(19)
    for x in range(-r, r + 1):             # the eye
        for y in range(-r, r + 1):
            for z in range(f.n(10), f.n(3), -1):
                if math.hypot(x, y) <= r and (x, y0 + y, z) in f.shell:
                    b.set(x, y0 + y, z, "red_stained_glass" if math.hypot(x, y) > .9 else "black_concrete")
                    break
    for i in range(3):
        a = i * 2.094 + .52
        x, z = math.cos(a), math.sin(a)
        f.vein([(x * 5, 17, z * 5), (x * 9.4, 18, z * 9.4), (x * 10, 11, z * 10), (x * 8.6, 5, z * 8.6), (x * 10.4, 0, z * 10.4)], hull, .9, .8), f.orb(x * 9.8, 14, z * 9.8, 1.4, b.style.dye + "_concrete")
        f.ball(x * 10.4, 0, z * 10.4, 2, 1.2, 2)
        f.solid(hull)
    for i in range(3):                     # feelers under it
        a = i * 2.094 + 1.57
        f.vein([(math.cos(a) * 3, 15.4, math.sin(a) * 3), (math.cos(a) * 4, 11, math.sin(a) * 4), (math.cos(a + .6) * 5.6, 7, math.sin(a + .6) * 5.6)], [("iron_block", 2), ("gray_concrete", 2)], 0)
    for y in range(1, f.n(17) + 1):        # one gets in through the beam
        b.set(0, y, 0, "ladder[facing=south]"), b.set(0, y, -1, glass if y % 4 else glow)
    b.entry = (0, 3)
    around(b)


@grown("hanging_pyramid", HOME)
def hanging_pyramid(b: Build) -> None:
    """A pyramid upside down, held by nothing but the light below it."""
    hull, glow, glass = begin(b)
    f = Form(b, .75, 1, 1.3)
    top = 22
    for y in range(6, top + 1):
        w = (y - 6) * .62 + 1.2
        f.box(-w, y, -w, w, y, w)
    f.raise_(lambda x, y, z: glow if y % 6 == 3 and (x + z) % 3 == 0 or abs(abs(x) - abs(z)) < 1 and y % 2 else b.mix(hull), (11, 17), "polished_deepslate", (0, 0))
    f.ball(0, top + 1, 0, 6, 4.4, 6, low=top + 1)
    f.raise_(glass, ())
    f.hollow = set()
    b.fill(-f.n(5), f.n(top) - 1, -f.n(5), f.n(5), f.n(top) - 1, f.n(5), "air", keep=True)
    for y in range(1, f.n(11) + 1):        # the shaft of light
        b.set(0, y, 0, "ladder[facing=south]"), b.set(0, y, -1, glass if y < f.n(6) else "polished_deepslate")
        if y < f.n(6) and y % 2 == 0:
            b.set(-1, y, -1, glass), b.set(1, y, -1, glass)
    r = f.n(6)
    b.disc(0, 0, r, 0, 0, "polished_deepslate"), b.disc(0, 0, r - 1, 0, 0, glow, inner=r - 2.2)
    for sx in (-1, 1):                     # what keeps it up
        for sz in (-1, 1):
            f.vein([(sx * 8, 0, sz * 8), (sx * 7, 3, sz * 7), (sx * 4.6, 5.4, sz * 4.6)], hull, .8, .3), b.set(f.n(sx * 4.6), f.n(5.4) + 1, f.n(sz * 4.6), "end_rod[facing=up]")
    b.entry = (0, r + 1)
    around(b)


@grown("orb_colony", HOME)
def orb_colony(b: Build) -> None:
    """Globes on stalks, joined by tubes of glass; every one has weather of its own."""
    hull, glow, glass = begin(b)
    f = Form(b)
    orbs = [(0, 4, 0, 5.2), (8, 10, -3, 4.2), (-7.6, 12, -2, 4.4), (0, 18.4, -5, 4.2)][:b.pick(3, 4, 4)]
    for x, y, z, r in orbs[1:]:
        f.vein([(x, 0, z), (x * 1.1, y * .5, z * 1.1), (x, y - r + 1, z)], hull, .9, .6), f.ball(x, 0, z, 2.4, 1.4, 2.4), f.solid(hull)
    for x, y, z, r in orbs:
        f.ball(x, y, z, r)
    for (x, y, z, r), (u, v, w, q) in ((orbs[0], orbs[1]), (orbs[0], orbs[2]), *(((orbs[2], orbs[3]),) if len(orbs) > 3 else ())):
        f.limb([(x, y, z), (u, v, w)], 1.9)
    ring = {f.n(y) for _, y, _, _ in orbs}
    f.raise_(lambda x, y, z: b.mix(hull) if y in ring or y < 2 else glass if (x + y + z) % 7 else glow, tuple(y - r * .5 if i else 0 for i, (_, y, _, r) in enumerate(orbs)), "polished_deepslate")
    deck = {f.n(y - r * .5): (x, z, r) for x, y, z, r in orbs[1:]}
    for (x, y, z) in sorted(f.hollow):     # a floor belongs to its globe
        if y in deck and math.hypot(x - f.n(deck[y][0]), z - f.n(deck[y][1])) > f.n(deck[y][2]) + .5:
            b.set(x, y, z, "air")
    for x, y, z, r in orbs[1:]:            # a pole through the floor of each
        gx, gz, lv = f.n(x), f.n(z) + 2, f.n(y - r * .5)
        for h in range(1, lv + 1):
            b.set(gx, h, gz, "ladder[facing=south]"), b.set(gx, h, gz - 1, "polished_deepslate" if h % 4 else glow)
    f.door(0, 0, frame="polished_deepslate")
    around(b, scorched=False)


@grown("gate_of_stars", HOME)
def gate_of_stars(b: Build) -> None:
    """A ring as high as a tower, in which another sky can be seen."""
    hull, glow, glass = begin(b)
    f = Form(b)
    r, cy = 9.6, 11
    f.hoop(0, cy, 0, r, hull, "z", 0, 1.5)
    k = f.k
    for x in range(f.n(-r) - 1, f.n(r) + 2):
        for y in range(1, f.n(cy + r) + 2):
            d = math.hypot(x, y - f.n(cy))
            if d < (r - 1.7) * k:          # the other sky: a whirl of dark glass and stars
                a = math.atan2(y - f.n(cy), x)
                arm = math.sin(a * 3 + d * .75)
                b.set(x, y, 0, "black_stained_glass" if arm < -.3 else "purple_stained_glass" if arm < .3 else "blue_stained_glass" if arm < .75 else "light_blue_stained_glass")
                b.set(x, y, -1, "sea_lantern" if b.chance(.07) or d < 1.6 else "black_concrete" if arm < 0 else "blue_concrete")
    for i in range(9):                     # signs around the ring
        a = i * 6.283 / 9 + 1.57
        x, y = math.cos(a) * r, cy + math.sin(a) * r
        if y > 2:
            f.orb(x, y, 1.6, .9, "gold_block" if b.chance(.3) else b.style.dye + "_concrete"), b.set(f.n(x), f.n(y), f.n(1.6) + 1, glow)
    w = f.n(6)
    for i in range(4):                     # steps
        b.fill(-w - i, 0, -2 - i, w + i, 3 - i, 2 + i, "polished_deepslate", keep=True)
        for x in range(-w - i, w + i + 1):
            b.set(x, 3 - i, 3 + i, b.stair("polished_deepslate", "north"))
            b.fill(x, 0, 3 + i, x, 2 - i, 3 + i, "polished_deepslate")
    for s in (-1, 1):
        x = s * f.n(9)
        for h in range(1, f.n(6)):
            b.set(x, h, f.n(7), b.mix(hull))
        b.set(x, f.n(6), f.n(7), glow), b.set(x, f.n(6) + 1, f.n(7), "end_rod[facing=up]")
    b.set(0, 4, 2, "polished_blackstone"), b.set(0, 5, 2, sign("lever", face="floor", facing="south", powered=False)), b.chest(2, 4, 2, "south", "end_city_treasure")
    b.entry = (0, 8)
    around(b, scorched=False)


@grown("star_egg", HOME)
def star_egg(b: Build) -> None:
    """An egg that fell from the sky has cracked, and something within still glows."""
    hull, glow, glass = begin(b)
    f = Form(b)
    shell = b.rng.choice(([("obsidian", 4), ("crying_obsidian", 2)], [("purpur_block", 5), ("purpur_pillar[axis=y]", 1)], [("dark_prismarine", 4), ("prismarine_bricks", 1)]))
    f.lathe(0, 0, 0, 22, lambda t: 8 * math.sin(min(1, t * .94 + .16) * 3.14) ** .62, bend=lambda t: (t * 2.4, 0))
    crack = lambda x, y, z: abs(x - f.n(2) - 1.6 * math.sin(y * .8) - .5 * math.sin(y * 2.1)) < 1 and y > f.n(5) and z > 0  # noqa: E731
    f.raise_(lambda x, y, z: glow if crack(x, y, z) else b.mix(shell), (0, 7.4, 13.4), "polished_deepslate", (0, 0))
    f.spots(.03, glow)
    for i in range(b.pick(5, 8, 12)):      # scales
        a, h = i * 2.4, 3 + i * 14 / b.pick(5, 8, 12)
        r = 8 * math.sin(min(1, h / 22 * .94 + .16) * 3.14) ** .62
        x, z = math.cos(a), math.sin(a)
        if z < .5:
            f.vein([(x * (r - .6) + h / 9, h, z * (r - .6)), (x * (r + 1.4) + h / 9, h + 1.4, z * (r + 1.4)), (x * (r + 1.8) + h / 9, h + 3.4, z * (r + 1.8))], shell, .7, .2)
    for i in range(b.pick(5, 8, 12)):      # pieces that have flown off
        x, z = b.rng.randint(-f.n(11), f.n(11)), f.n(8) + b.rng.randint(0, 4)
        if abs(x) > 2 and b.empty(x, 1, z):
            b.set(x, 1, z, b.mix(shell))
    f.door(0, 2, frame="polished_deepslate")
    around(b)


@grown("specimen_dome", HOME)
def specimen_dome(b: Build) -> None:
    """A collection from many worlds: a cottage, a tree and beings afloat, each in a jar of its own."""
    hull, glow, glass = begin(b)
    f = Form(b)
    f.ball(0, 1, 0, 11, 11, 11, low=0)
    f.raise_(lambda x, y, z: b.mix(hull) if y < 2 or min(abs(x), abs(z)) < 1 or y == f.n(7) else "light_blue_stained_glass" if glass != "cyan_stained_glass" else glass, (0,), "polished_deepslate")
    hollow = set(f.hollow)

    def jar(x, z, r, h, fill=None):
        x, z = f.n(x), f.n(z)
        b.disc(x, z, r, 1, 1, "iron_block"), b.disc(x, z, r, 2, h, "white_stained_glass", inner=r - .9), b.disc(x, z, r, h + 1, h + 1, "iron_block")
        b.set(x, 1, z, glow), b.set(x, h + 1, z, glow)
        if fill:
            b.disc(x, z, r - 1, 2, h, fill)
        return x, z
    r = b.pick(1, 2, 2)
    x, z = jar(-6, -2, r, b.pick(4, 6, 7), "lime_stained_glass")   # something with two heads
    b.set(x, 3, z, "purple_concrete"), b.set(x, 4, z, "purple_concrete"), b.set(x, 5, z, "magenta_glazed_terracotta") if b.size != "small" else None
    x, z = jar(6, -2, r, b.pick(4, 6, 7))  # a tree of ours
    b.set(x, 1, z, "grass_block" if b.style.key != "end" else "chorus_flower[age=5]")
    if b.style.key not in ("end", "deep_dark", "desert", "badlands") and b.style.tree[1] in B.WOODS and b.size != "small":
        b.fill(x, 2, z, x, 4, z, "oak_log[axis=y]"), b.disc(x, z, 1, 4, 5, "green_wool", keep=True)
    else:
        b.set(x, 2, z, "brown_terracotta"), b.set(x, 3, z, "green_wool")
    x, z = jar(0, -7, r, b.pick(4, 6, 7))  # and a cottage
    b.set(x, 2, z, "white_terracotta"), b.set(x, 3, z, "red_terracotta"), b.set(x, 4, z, "red_terracotta") if b.size == "large" else None
    if b.size != "small":
        for s in (-1, 1):
            x, z = jar(s * 5.6, 4.6, 1, 3)
            b.set(x, 2, z, "bone_block[axis=y]"), b.set(x, 3, z, b.rng.choice(("sniffer_egg[hatch=0]", "sponge", "slime_block")))
    f.hollow, f.levels = hollow, [0]
    f.door(0, 5, frame="polished_deepslate")
    around(b, scorched=False)
