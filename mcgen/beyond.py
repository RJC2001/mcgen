"""Whispers from the abyss, and the elements that have built houses out of themselves."""

from __future__ import annotations

import math

from .build import Build
from .growth import Form, grown, patches
from .parts import gable, surroundings
from .places import LAND, NETHER
from .shapes import dress, line

DARK = ("deep_dark", "pale_garden", "dark_forest", "swamp", "mangrove", "mountains", "beach", "end", "soul_valley", "snowy", "taiga", "basalt", "plains", "dripstone")
VOID = [("obsidian", 3), ("blackstone", 3), ("crying_obsidian", 1)]
SLIME = [("dark_prismarine", 4), ("prismarine_bricks", 1), ("warped_wart_block", 1)]
SOUL = "soul_lantern[hanging=false]"


def begin(b: Build) -> None:
    dress(b, floor="warped", post="dark_oak" if not b.style.hot else "warped", glass="cyan_stained_glass", dye="cyan", dye2="black", base="polished_blackstone_bricks", stone="deepslate_tiles", roof="deepslate_tiles", trim="polished_blackstone", accent="polished_blackstone", light="soul_lantern")


def creep(b: Build) -> None:
    surroundings(b, 2, lamps=0)
    patches(b, [("sculk", 5), ("blackstone", 1), ("deepslate", 1)], .42)


def arms(f: Form, many: int, r: float, reach: float, high: float, stuff=SLIME, free: float = .5, thick: float = 1.3, tip: str = "sea_lantern") -> None:
    """Arms out of the ground all around, but not before the door."""
    for i in range(many):
        a = i * 6.283 / many + .3
        if math.sin(a) > 0 and abs(math.cos(a)) < free:
            continue
        f.feeler(math.cos(a) * r, math.sin(a) * r, a, reach, high * (.7 + .3 * math.sin(i * 2.3)), stuff, thick, 1.6 if i % 2 else -1.6, tip)


@grown("tentacle_temple", DARK)
def tentacle_temple(b: Build) -> None:
    """A temple that something below has seized; its pillars are no longer pillars."""
    begin(b)
    f = Form(b)
    w, d = f.n(6), f.n(6)
    for i in range(3):
        b.fill(-w - 3 + i, i, -d - 3 + i, w + 3 - i, i, d + 3 - i, "polished_blackstone_bricks" if i % 2 else "deepslate_tiles")
        for x in range(-1, 2):
            b.set(x, i, d + 4 - i, b.stair("polished_blackstone_bricks", "north")), b.fill(x, i + 1, d + 4 - i, x, i + 4, d + 4 - i, "air")
            b.fill(x, 0, d + 4 - i, x, i - 1, d + 4 - i, "deepslate_tiles") if i else None
    h = 3 + f.n(7)
    b.fill(-w, 3, -d, w, h, d, "air"), b.fill(-w + 1, 2, -d + 1, w - 1, 2, d - 1, "sculk")
    b.ring(-w + 1, -d + 1, w - 1, d - 1, 3, h, [("deepslate_tiles", 4), ("cracked_deepslate_tiles", 1), ("polished_blackstone_bricks", 2)])
    b.fill(-1, 3, d - 1, 1, 6, d - 1, "air"), b.fill(-w - 1, h, -d - 1, w + 1, h, d + 1, "polished_blackstone_bricks")
    for i in range(1, w + 2):              # the gable has an eye
        b.ring(-w - 2 + i, -d - 1, w + 2 - i, d + 1, h + i // 2 + 1, h + i // 2 + 1, "deepslate_tiles") if i % 2 else None
        b.fill(-w - 2 + i, h + 1 + i // 2, -d - 1, w + 2 - i, h + 1 + i // 2, d + 1, "deepslate_tiles")
    f.orb(0, (h + 2) / f.k, (d + 1) / f.k, 1.6, "cyan_concrete"), b.fill(0, h + 1, d + 1 + f.n(1.6), 0, h + 3, d + 1 + f.n(1.6), "black_concrete")
    k = f.k
    for sx in (-1, 1):                     # arms instead of pillars
        for z in (-d - 1, 0, d + 1):
            p = b.rng.uniform(0, 6)
            pts = [((sx * (w + 1.4) + 1.1 * math.sin(t * 5 + p)) / k, t * (h + 4) / k, (z + 1.1 * math.cos(t * 5 + p)) / k) for t in (0, .2, .4, .6, .8)]
            f.vein([*pts, (sx * (w - 2) / k, (h + 5) / k, z * .8 / k), (sx * (w - 4) / k, (h + 4) / k, z * .7 / k)], SLIME, 1.1, .4)
    arms(f, b.pick(7, 9, 11), 10.4, 2.6, 6, thick=.8)
    b.set(0, 3, -d + 3, "crying_obsidian"), b.set(0, 4, -d + 3, "sculk_catalyst[bloom=false]")
    for x in (-2, 2):
        b.set(x, 3, -d + 3, "polished_blackstone"), b.set(x, 4, -d + 3, SOUL)
    b.entry = (0, d + 5)
    creep(b)


@grown("void_spire", DARK)
def void_spire(b: Build) -> None:
    """A spire that winds the wrong way; one goes up, and yet the rooms get larger."""
    begin(b)
    f = Form(b)
    f.lathe(0, 0, 0, 26, lambda t: 3.6 + 3.2 * t if t < .72 else 5.9 * (1 - (t - .72) / .28) + .3, 3, .3, 5.4, lambda t: (1.6 * math.sin(t * 6), 1.6 * math.cos(t * 6) - 1.6))
    f.raise_(lambda x, y, z: "cyan_stained_glass" if (x * 5 + y * 3 + z * 7) % 23 == 0 else b.mix(VOID), (0, 7, 14), "polished_blackstone_bricks", (0, -1))
    f.spots(.05, "sea_lantern", lambda x, y, z: y > 3)
    for i in range(b.pick(6, 10, 14)):     # blocks that have come loose
        a, y = i * 2.4, 6 + i * 18 / b.pick(6, 10, 14)
        x, z = math.cos(a) * (6.6 + y * .13), math.sin(a) * (6.6 + y * .13)
        f.ball(x, y, z, .8, 1.4 + i % 3 * .5, .8, power=1.2), f.solid(VOID)
    f.door(0, 1, frame="polished_blackstone_bricks")
    arms(f, b.pick(5, 7, 9), 6.4, 4, 5, VOID, thick=.8)
    creep(b)


@grown("thousand_eyes", DARK)
def thousand_eyes(b: Build) -> None:
    """A mound that looks. Wherever one stands, some of its eyes are open."""
    begin(b)
    f = Form(b)
    f.lathe(0, 0, 0, 19, lambda t: 9.6 * (1 - t ** 1.6) ** .6 + .4, 5, .1, 1.4)
    f.raise_(lambda x, y, z: b.mix([("black_concrete", 5), ("blackstone", 2)]), (0, 7), "polished_blackstone_bricks", (0, -2))
    hues = ("yellow", "lime", "red", "light_blue", "orange")
    seen: list = []
    cells = sorted(f.shell)
    b.rng.shuffle(cells)
    want = b.pick(12, 24, 40)
    for x, y, z in cells:                  # eyes of three sizes
        if len(seen) >= want:
            break
        big = 1 if len(seen) % 3 else 2
        if y < 3 or z > 0 and abs(x) < 3 and y < 6 or any(math.dist((x, y, z), p) < 2.4 + big for p in seen):
            continue
        seen.append((x, y, z))
        n = math.hypot(x, z) or 1
        ox, oz = x / n, z / n
        hue = b.rng.choice(hues)
        for i in range(-2, 3):
            for j in range(-2, 3):
                p = (round(x - oz * i), y + j, round(z + ox * i))
                if abs(i) + abs(j) <= big and (p in f.shell or big == 1 and abs(i) < 2):
                    b.set(*p, "white_concrete" if abs(i) + abs(j) == big else hue + "_concrete")
        b.set(round(x + ox * .4), y, round(z + oz * .4), "black_concrete" if len(seen) % 2 else "sea_lantern")
    arms(f, b.pick(7, 9, 12), 10.2, 2.4, 7, [("black_concrete", 2), ("warped_wart_block", 1)], .4, .7)
    f.feeler(0, 0, 1, 2.4, 5, [("black_concrete", 1)], .8, 1.4, "sea_lantern", 18.4)
    f.door(0, 2, frame="polished_blackstone_bricks")
    creep(b)


@grown("sleeping_god", (*DARK, "desert", "badlands"))
def sleeping_god(b: Build) -> None:
    """It sits with its head on its breast and waits for the stars; a chapel has been dug into its belly."""
    begin(b)
    f = Form(b)
    skin = b.rng.choice((SLIME, [("tuff", 4), ("polished_tuff", 1), ("dark_prismarine", 1)], [("green_terracotta", 3), ("dark_prismarine", 2), ("warped_wart_block", 1)]))
    f.ball(0, 8, -2, 7, 8.4, 6.4), f.ball(0, 3, -1, 8, 4.4, 7)
    f.raise_(skin, (0,), "polished_blackstone_bricks")
    room, shell = set(f.hollow), set(f.shell)
    for s in (-1, 1):
        f.limb([(s * 5, 3.4, 0), (s * 8.6, 5, 5), (s * 8.4, 1.4, 9)], 2.6, 1.8), f.ball(s * 8.4, .8, 10, 2.4, 1.6, 2.6)       # legs
        f.limb([(s * 6, 13.6, -2), (s * 9.8, 10, 0), (s * 9, 6.4, 5)], 2, 1.4), f.ball(s * 8.8, 6.4, 6, 1.7)                 # hands on the knees
    f.ball(0, 18.4, .6, 4.8, 5, 4.6), f.ball(0, 21.4, -1.4, 4, 3.6, 4)
    f.body -= room
    f.solid(skin)
    for i in range(7):                     # the beard moves
        x = (i - 3) * 1.25
        f.vein([(x, 16.4, 4.4), (x * 1.2, 13, 5.8), (x * 1.3 + math.sin(i) * .8, 10, 5.4), (x * 1.5 + math.sin(i * 2) * 1.4, 7.6 + i % 3, 6.6)], skin, .6, .3)
    for s in (-1, 1):
        for i in range(3):                 # wings folded behind
            f.vein([(s * 4, 13, -6.6), (s * (8 + i), 20 - i * 3, -8.4), (s * (10.4 + i * .4), 14 - i * 4, -8)], VOID, .5, .3)
        for t in range(0, 9):
            line(b, (f.n(s * 4), f.n(12.6 - t * .8), f.n(-7)), (f.n(s * (10.6 - t * .3)), f.n(17.4 - t * 1.5), f.n(-8)), "black_terracotta", keep=True)
        for y in (19, 19.8):
            q = [z for z in range(f.n(8), 0, -1) if not b.empty(f.n(s * 2.4), f.n(y), z)]
            if q:
                b.set(f.n(s * 2.4), f.n(y), q[0], "sea_lantern" if y == 19 else "black_concrete")
    f.hollow, f.shell, f.levels = room, shell, [0]
    f.spots(.05, "sea_lantern", lambda x, y, z: y > 3 and z < 0)
    f.door(0, 0, frame="polished_blackstone_bricks")
    creep(b)


@grown("whisper_cathedral", DARK)
def whisper_cathedral(b: Build) -> None:
    """Pointed ribs of black stone, a nave of sculk, and a window in which something moves."""
    begin(b)
    f = Form(b)
    n, k = f.n(11), f.k
    for z in range(-n, n + 1):
        for x in range(-f.n(8), f.n(8) + 1):
            u = abs(x) / (7.4 * k)
            if u <= 1:
                f.body |= {(x, y, z) for y in range(0, round(18.4 * k * (1 - u ** 1.5) ** .8 * (1 - .12 * (z % 4 != 0))) + 1)}
    f.raise_(lambda x, y, z: "obsidian" if z % 4 == 0 or y < 2 else "cyan_stained_glass" if y in range(4, f.n(9)) and z % 4 == 2 and abs(z) < n else b.mix([("deepslate_tiles", 4), ("cracked_deepslate_tiles", 1)]), (0,), [("sculk", 4), ("deepslate_tiles", 2)])
    top = max(y for _, y, _ in f.shell)
    for z in range(-n, n + 1, 4):
        z -= z % 4 if z % 4 else 0
        if (0, top, z) in f.shell or (0, top - 1, z) in f.shell:
            b.fill(0, top, z, 0, min(top + f.n(3), 30), z, "polished_blackstone_wall")
    cy, r = f.n(11), f.n(3.4)
    for x in range(-r, r + 1):             # the rose
        for y in range(-r, r + 1):
            d = math.hypot(x, y)
            if d <= r + .2 and (x, cy + y, n) in f.shell:
                b.set(x, cy + y, n, "crying_obsidian" if d > r - .8 else "black_stained_glass" if d < 1 else "cyan_stained_glass" if round(math.atan2(y, x) * 2.55 + d) % 2 else "sea_lantern")
    for s in (-1, 1):                      # two horned towers
        x = f.n(s * 8)
        f.lathe(x / k, n / k, 0, 21, lambda t: 2.2 * (1 - t ** 3) + .2, 4, .12, 2), f.solid(VOID)
        for z in range(-n + 2, n - 2, 4):  # buttresses like legs
            f.vein([(s * 5.6, 11, z / k), (s * 9.4, 10, z / k), (s * 10.4, 5, z / k), (s * 9.8, 0, z / k)], VOID, .5, .4)
    f.spots(.04, "sea_lantern", lambda x, y, z: y > 3)
    for y in range(1, f.n(5)):
        b.fill(-1, y, -n + 2, 1, y, -n + 2, "sculk") if y < 3 else b.set(0, y, -n + 2, "crying_obsidian")
    b.set(0, 3, -n + 3, SOUL) if b.get(0, 2, -n + 3).name != "air" else None
    for z in range(-n + 5, n - 3, 3):
        for x in (-f.n(4), f.n(4)):
            b.set(x, 1, z, "polished_blackstone"), b.set(x, 2, z, SOUL)
    f.door(0, 0, h=4, frame="polished_blackstone_bricks")
    creep(b)


@grown("rift_house", (*DARK, "forest", "birch_forest", "savanna"))
def rift_house(b: Build) -> None:
    """An ordinary house until the world split through its middle; the halves no longer match."""
    begin(b)
    f = Form(b)
    w, d, h = f.n(8), f.n(5), f.n(6)
    gap = b.pick(1, 2, 2)
    up = b.pick(2, 3, 4)
    wall = [("deepslate_tiles", 3), ("polished_blackstone_bricks", 3), ("cracked_deepslate_tiles", 1)]
    for s in (-1, 1):
        o = 0 if s < 0 else up             # the right half has risen
        zz = 0 if s < 0 else -f.n(2)
        x0, x1 = (-w - gap, -gap - 1) if s < 0 else (gap + 1, w + gap)
        for x in range(x0, x1 + 1):
            tear = lambda y, z: abs(x) - gap - 1 < 1 + round(1.2 * math.sin(y * 1.1 + z * .8 + s))  # noqa: E731
            for z in range(-d, d + 1):
                roof = o + h + 1 + round((d + 1 - abs(z)) * .9)
                for y in range(o - (2 if s > 0 else 0), roof + 1):
                    p = (x, y, z + zz)
                    edge = abs(z) == d or x == (x0 if s < 0 else x1)
                    if y < o:
                        if y >= 1 and b.chance(.8 if y == o - 1 else .5):
                            b.set(*p, b.mix(VOID))
                    elif y == o:
                        b.set(*p, "warped_planks" if not edge else "polished_blackstone_bricks")
                    elif y == roof:
                        b.set(*p, "deepslate_tiles") if not tear(y, z) or b.chance(.4) else None
                    elif y == o + h:
                        b.set(*p, "warped_planks") if not tear(y, z) or edge else None
                    elif edge and (not tear(y, z) or y < o + 2):
                        b.set(*p, "cyan_stained_glass" if y - o in (2, 3) and (x + z) % 4 == 0 else b.mix(wall))
                    else:
                        b.set(*p, "air")
    q = d + f.n(2)
    for z in range(-q, q + 1):             # the rift
        high = round((h + 9 * f.k) * (1 - (z / (q + 1)) ** 2) ** .6)
        for y in range(0, high + 1):
            x = max(-gap + 1, min(gap - 1, round(math.sin(z * .7 + y * .5) * (gap - .5)))) if gap > 1 else 0
            if y == 0:
                for dx in range(-gap, gap + 1):
                    b.set(dx, 0, z, "crying_obsidian" if dx else "sea_lantern")
            elif y > 3 or abs(z) > 1:
                b.set(x, y, z, b.rng.choice(("purple_stained_glass", "magenta_stained_glass", "purple_stained_glass", "sea_lantern", "black_stained_glass")), keep=True)
    dx = -gap - w // 2 - 1
    b.set(dx, 3, d, "polished_blackstone_bricks"), b.door(dx, 1, d)
    n = up                                 # a step across
    for i in range(1, up + 1):
        for z in (0, 1):
            b.fill(gap - up + i, i + 1, z, gap - up + i, i + 3, z, "air"), b.set(gap - up + i, i, z, b.stair("polished_blackstone_bricks", "east")), b.fill(gap - up + i, 1, z, gap - up + i, i - 1, z, "polished_blackstone_bricks") if i > 1 else None
    for x in range(gap, gap + 4):
        for z in (0, 1):
            b.fill(x, n + 1, z, x, n + 3, z, "air") if x < gap + 3 else None
            b.set(x, n, z, "warped_planks")
    for i in range(b.pick(6, 12, 20)):     # splinters around it
        x, y, z = b.rng.randint(-gap - 3, gap + 3), b.rng.randint(h + 5, h + f.n(10)), b.rng.randint(-d, d)
        b.set(x, y, z, b.rng.choice(("deepslate_tiles", "crying_obsidian", "purple_stained_glass")), keep=True)
    b.entry = (dx, d + 1)
    creep(b)


@grown("chained_orb", DARK)
def chained_orb(b: Build) -> None:
    """A black sun in chains. Four towers hold it, and it still turns."""
    begin(b)
    f = Form(b)
    cy, r = 15, 5.6
    f.ball(0, cy, 0, r)
    f.raise_(lambda x, y, z: "crying_obsidian" if (x * 3 + y * 5 + z * 2) % 7 == 0 else "purple_stained_glass" if (x + y * 2 - z) % 6 == 0 else "obsidian", (), None)
    for x, y, z in sorted(f.hollow):
        b.set(x, y, z, "sea_lantern" if math.dist((x, y, z), (0, f.n(cy), 0)) < f.n(2.4) else "black_stained_glass")
    f.hoop(0, cy, 0, 8, [("gold_block", 2), ("crying_obsidian", 1)], "y", .4)
    f.hoop(0, cy, 0, 9.4, [("polished_blackstone_bricks", 3), ("sea_lantern", 1)], "x", 1.2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z, q = f.n(sx * 9.6), f.n(sz * 9.6), b.pick(1, 2, 2)
            top = f.n(17 if sz < 0 else 14)
            b.fill(x - q, 0, z - q, x + q, top, z + q, [("deepslate_tiles", 4), ("polished_blackstone_bricks", 2)])
            b.fill(x, top + 1, z, x, top + 3, z, "polished_blackstone_wall"), b.set(x, top + 4, z, SOUL)
            for y in range(3, top, 4):
                b.set(x - sx * q, y, z, "cyan_stained_glass"), b.set(x, y, z + (q if sz > 0 else -q), "sea_lantern")
            for h, y in ((top, cy + 1.6), (f.n(5), cy - 2.6)):                                                    # chains of whole blocks
                line(b, (x - sx * q, h, z - sz * q), (f.n(sx * r * .55), f.n(y), f.n(sz * r * .55)), [("iron_block", 2), ("polished_deepslate", 2)], keep=True)
    w = f.n(5)
    b.disc(0, 0, w, 0, 0, "polished_blackstone_bricks"), b.disc(0, 0, w, 1, 1, "polished_blackstone_bricks", inner=w - 2), b.fill(-1, 1, w - 2, 1, 1, w, "air")
    for x in range(-1, 2):
        b.set(x, 0, w + 1, "polished_blackstone_bricks")
    b.disc(0, 0, w - 2, 0, 0, "sculk"), b.set(0, 1, 0, "crying_obsidian"), b.set(0, 2, 0, "sculk_catalyst[bloom=false]"), b.chest(0, 1, 1, "south", "ancient_city")
    b.entry = (0, w + 1)
    creep(b)


# ---------------------------------------------------------------------------
# the elements
# ---------------------------------------------------------------------------
FIRE = (*NETHER, "desert", "badlands", "savanna", "mountains", "dripstone")
COLD = ("snowy", "taiga", "mountains")
WINDY = (*LAND, "end")


def fire(b: Build) -> None:
    dress(b, floor="crimson", post="crimson", glass="orange_stained_glass", dye="orange", dye2="red", base="polished_blackstone_bricks", stone="polished_blackstone_bricks", roof="crimson", trim="polished_blackstone", accent="blackstone", light="lantern")


def flame(f: Form, x, z, y, high, r, lean: float = 0, hollow: bool = False) -> None:
    """A tongue of fire, red at the foot and white at the tip."""
    b = f.b
    lo, hi = f.n(y), f.n(y + high)
    f.lathe(x, z, y, y + high, lambda t: r * (.72 + 1.1 * t if t < .22 else .97 * ((1 - t) / .78) ** 1.15) + .3, 3, .2, 3.4, lambda t: (lean * t * t + r * .22 * math.sin(t * 7), r * .16 * math.sin(t * 6 + 1)))

    def hue(px, py, pz):
        t = (py - lo) / max(1, hi - lo) + b.rng.uniform(-.09, .09)
        return "red_nether_bricks" if t < .05 else "red_concrete" if t < .2 else "orange_concrete" if t < .42 else "orange_stained_glass" if t < .5 else "yellow_concrete" if t < .78 else "yellow_stained_glass" if t < .92 else "white_stained_glass"
    if hollow:
        f.raise_(hue, (0, 7), "polished_blackstone_bricks", (0, 0))
    else:
        f.solid(hue)


@grown("flame_palace", FIRE)
def flame_palace(b: Build) -> None:
    """A palace made of fire that has been told to stand still."""
    fire(b)
    f = Form(b)
    for x, z, h, r, s in ((8, 1, 15, 2.6, 2), (-8, 0, 18, 2.7, -2), (5, -8, 20, 2.8, 2), (-5, -7.6, 14, 2.5, -2), (8.6, 8, 9, 1.6, 1.4), (-8.4, 8, 11, 1.7, -1.4))[:b.pick(4, 6, 6)]:
        flame(f, x, z, 0, h, r, s)
    flame(f, 0, 0, 0, 25, 6.2, 1.4, True)
    f.spots(.06, "shroomlight", lambda x, y, z: 2 < y < f.n(14))
    f.door(0, 1, frame="polished_blackstone_bricks")
    surroundings(b, 2, lamps=0)
    patches(b, [("magma_block", 2), ("blackstone", 3), ("netherrack", 2)], .45)


@grown("ice_palace", COLD)
def ice_palace(b: Build) -> None:
    """Towers of blue ice with needles that point at the wind."""
    dress(b, floor="birch", post="birch", glass="light_blue_stained_glass", dye="light_blue", dye2="white", base="polished_diorite", stone="polished_diorite", roof="birch", trim="birch", accent="polished_diorite", light="soul_lantern")
    f = Form(b)
    ice = [("packed_ice", 5), ("blue_ice", 2), ("light_blue_stained_glass", 1.4), ("white_stained_glass", .6)]
    for x, z, h, r in ((7, -1, 14, 2.8), (-7, 0, 16, 3), (0, -7, 18, 3), (5.4, 6.4, 7, 1.8), (-5.8, 6.4, 8, 1.8))[:b.pick(3, 5, 5)]:
        f.lathe(x, z, 0, h, lambda t, r=r: r * (1 if t < .55 else (1 - t) / .45), 6, .06, .6), f.solid(ice)
        for i in range(4):                 # needles
            a = i * 1.57 + .5
            f.vein([(x, h * .5, z), (x + math.cos(a) * r * 1.3, h * .62, z + math.sin(a) * r * 1.3), (x + math.cos(a) * r * 1.8, h * .82, z + math.sin(a) * r * 1.8)], "blue_ice", .4, .1)
    f.lathe(0, 0, 0, 24, lambda t: 6.2 if t < .5 else 6.2 * (1 - (t - .5) / .5) + .2, 6, .07, .5)
    f.raise_(lambda x, y, z: "snow_block" if y % 6 == 0 else b.mix(ice), (0, 6), "birch_planks", (0, -1))
    f.spots(.05, "sea_lantern", lambda x, y, z: y > 2)
    for x, y, z in sorted(f.hollow):       # icicles
        if (x, y + 1, z) in f.shell and b.chance(.12) and b.empty(x, y, z):
            b.set(x, y, z, "packed_ice")
    f.door(0, 1, frame="snow_block")
    for i in range(b.pick(8, 14, 20)):
        a, q = b.rng.uniform(0, 6.28), b.rng.uniform(8, 11)
        x, z, h = f.n(math.cos(a) * q), f.n(math.sin(a) * q), b.rng.randint(1, 3)
        if abs(x) > 2 and b.empty(x, 1, z):
            b.fill(x, 0, z, x, h, z, "packed_ice")
    surroundings(b, 2, lamps=0)


@grown("wave_house", ("beach", "ocean", "plains", "forest", "cherry", "savanna", "jungle", "swamp", "mangrove"))
def wave_house(b: Build) -> None:
    """A wave that has risen over a small hall and never comes down."""
    dress(b, floor="warped", post="warped", glass="light_blue_stained_glass", dye="cyan", dye2="light_blue", base="prismarine_bricks", stone="prismarine_bricks", roof="dark_prismarine", trim="dark_prismarine", accent="prismarine_bricks", light="lantern")
    f = Form(b)
    k = f.k
    deep = f.n(10)
    for z in range(-deep, deep + 1):       # its section, thinner to the sides
        q = 1 - .35 * (z / deep) ** 2 + .05 * math.sin(z * .9)
        way = [(-12, 0), (-10.4, 5), (-8.4, 11), (-4.4, 16.4), (1.4, 18.6), (6.6, 17), (9, 13), (8, 10.4)]
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(way, way[1:])):
            for s in range(10):
                t = s / 10
                x, y, r = (x0 + (x1 - x0) * t) * k, (y0 + (y1 - y0) * t) * k * q, (3.4 - .38 * (i + t)) * k
                for dx in range(-math.ceil(r), math.ceil(r) + 1):
                    for dy in range(-math.ceil(r), math.ceil(r) + 1):
                        d = math.hypot(dx, dy)
                        px, py = round(x + dx), round(y + dy)
                        if d <= r and py >= 0:
                            foam = i > 4 or i > 2 and dy > r * .5
                            b.set(px, py, z, b.rng.choice(("white_wool", "snow_block", "white_stained_glass")) if foam and (d > r - 1.2 or i > 5) and b.chance(.8) else
                                  ("blue_stained_glass", "light_blue_stained_glass", "light_blue_concrete", "cyan_stained_glass", "blue_concrete")[(round(i * 1.4 + d + z * .3)) % 5])
    f.ball(1, 0, 0, 6.6, 8, 7)             # the hall beneath
    f.raise_(lambda x, y, z: "sea_lantern" if (x + y * 2 + z) % 11 == 0 else b.mix([("prismarine_bricks", 4), ("dark_prismarine", 2), ("prismarine", 1)]), (0,), "warped_planks")
    f.panes("light_blue_stained_glass", 4)
    f.door(1, 2, frame="dark_prismarine")
    for i in range(b.pick(6, 12, 18)):     # spray
        x, y, z = f.n(b.rng.uniform(4, 12)), f.n(b.rng.uniform(14, 21)), b.rng.randint(-deep + 1, deep - 1)
        b.set(x, y, z, b.rng.choice(("white_stained_glass", "light_blue_stained_glass")), keep=True)
    surroundings(b, 2, lamps=0)


@grown("whirlwind_tower", WINDY)
def whirlwind_tower(b: Build) -> None:
    """A whirlwind on a lead: rooms turn in it, along with half a barn."""
    dress(b, floor="birch", post="birch", glass="white_stained_glass", dye="light_gray", dye2="white", base="polished_andesite", stone="polished_andesite", roof="birch", trim="birch", accent="polished_andesite", light="lantern")
    f = Form(b)
    f.lathe(0, 0, 0, 22, lambda t: 3.6 + 2.6 * t)
    f.raise_(lambda x, y, z: "white_stained_glass" if (round(math.atan2(z, x) * 2.55 + y * .7) % 4) else "light_gray_concrete", (0, 6, 12, 17), "birch_planks", (0, 0))
    k = f.k
    for arm in range(3):                   # winds that go round it
        for i in range(round(260 * k)):
            t = i / (260 * k)
            a, y, r = t * 13 + arm * 2.094, t * 25, 5.6 + 5 * t ** 1.4
            x, z = math.cos(a) * r * k, math.sin(a) * r * k
            if y < 5.4 and abs(x) < 3 and z > 0:
                continue
            for d in range(b.pick(1, 2, 2)):
                b.set(round(x), round(y * k) + d + 1, round(z), b.rng.choice(("white_wool", "light_gray_wool", "white_stained_glass", "light_gray_stained_glass")), keep=True)
    for i in range(b.pick(8, 14, 22)):     # what it has carried off
        a, y = b.rng.uniform(0, 6.28), b.rng.uniform(9, 24)
        r = (6.6 + 5 * (y / 25) ** 1.4) * .84
        x, z = f.n(math.cos(a) * r), f.n(math.sin(a) * r)
        b.set(x, f.n(y), z, b.rng.choice(("oak_planks", "hay_block[axis=x]", "stripped_oak_log[axis=z]", "spruce_planks", "barrel[facing=up,open=false]", "pumpkin", "cobblestone")), keep=True)
    f.door(0, 1, frame="polished_andesite", real="birch")
    surroundings(b, 2, lamps=0)


@grown("stone_hand", (*WINDY, "dripstone", "deep_dark", "lush_caves"))
def stone_hand(b: Build) -> None:
    """The mountain holds out its hand, and on the palm stands a house."""
    dress(b, base="stone_bricks" if not b.style.hot else "polished_blackstone_bricks", stone="stone_bricks", light="lantern", flat=False, floor="spruce", post="spruce", glass="glass_pane", roof="dark_oak", trim="spruce")
    f = Form(b)
    skin = [("stone", 5), ("andesite", 2), ("cobblestone", 1), ("mossy_cobblestone", .6)] if b.style.key not in ("end", "deep_dark") else [("end_stone", 4), ("end_stone_bricks", 1)] if b.style.key == "end" else [("deepslate", 4), ("cobbled_deepslate", 2)]
    f.lathe(0, -2, 0, 11, lambda t: 5.6 - 2.4 * math.sin(t * 3) + 1.6 * t, 5, .06, 1)
    f.raise_(skin, (0,), "spruce_planks")
    room, shell = set(f.hollow), set(f.shell)
    f.ball(0, 12, 0, 8, 3, 8)
    for i, (x, z, h) in enumerate(((-6.4, -5.6, 11), (-2.2, -7.6, 13.6), (2.2, -7.6, 13), (6.4, -5.8, 10))):          # fingers
        f.limb([(x, 12, z), (x * 1.24, 12 + h * .45, z * 1.24), (x * 1.16, 12 + h * .8, z * 1.0), (x * .92, 12 + h, z * .62)], 1.7, 1.2)
    f.limb([(7, 12, 3), (11, 14.4, 4.4), (11, 18, 3.4), (9, 20, 2)], 1.9, 1.2)                                       # and the thumb
    f.body -= room
    f.solid(skin)
    y0 = f.n(12) + f.n(3)
    w = b.pick(3, 3, 4)
    b.fill(-w - 1, y0 - 1, -w, w + 1, y0, w + 1, skin), b.fill(-w, y0, -w, w, y0, w, "spruce_planks")
    b.fill(-w, y0 + 1, -w, w, y0 + 7, w, "air")
    b.ring(-w, -w, w, w, y0 + 1, y0 + 3, "white_terracotta")
    for x in (-w, w):
        for z in (-w, w):
            b.fill(x, y0 + 1, z, x, y0 + 3, z, "spruce_log[axis=y]")
        b.set(x, y0 + 2, 0, "glass_pane")
    gable(b, -w, -w, w, w, y0 + 4, "dark_oak", "spruce", "white_terracotta", "z")
    b.door(1, y0 + 1, w), b.set(-1, y0 + 2, w, "glass_pane")
    for y in range(1, y0 + 1):             # up through the wrist into the house
        b.set(-1, y, -1, "ladder[facing=south]"), b.set(-1, y, -2, b.mix(skin))
    b.set(-1, y0 + 1, -1, "air")
    f.hollow, f.shell, f.levels = room, shell, [0]
    f.door(0, 0, frame="stone_bricks", real="spruce")
    surroundings(b, 2, lamps=1)


@grown("storm_spire", (*WINDY, "basalt"))
def storm_spire(b: Build) -> None:
    """A dark cloud with a tower grown into it; the lightning has frozen on its way down."""
    dress(b, floor="dark_oak" if not b.style.hot else "warped", post="dark_oak" if not b.style.hot else "warped", glass="yellow_stained_glass", dye="yellow", dye2="gray", base="polished_deepslate", stone="deepslate_bricks", roof="waxed_cut_copper", trim="waxed_cut_copper", accent="polished_deepslate", light="lantern")
    f = Form(b)
    f.lathe(0, 0, 0, 19, lambda t: 4.6 - 1.2 * t, 8, .07)
    f.raise_(lambda x, y, z: "waxed_copper_block" if y % 6 == 0 else "waxed_oxidized_copper" if (x + z) % 5 == 0 and y % 6 == 3 else b.mix([("deepslate_bricks", 5), ("cracked_deepslate_bricks", 1)]), (0, 6, 12), "polished_deepslate", (0, 0))
    f.panes("yellow_stained_glass", 4)
    cloud = [("gray_wool", 4), ("light_gray_wool", 2), ("gray_concrete", 1), ("black_wool", .6)]
    for i in range(b.pick(6, 8, 10)):
        a = i * 6.283 / b.pick(6, 8, 10)
        f.ball(math.cos(a) * 7, 20 + .8 * math.sin(i * 2), math.sin(a) * 6.4, 4, 2.4, 3.8)
    f.ball(0, 21.4, 0, 7, 3.4, 6.4)
    f.solid(cloud)
    for i in range(b.pick(3, 4, 6)):       # lightning
        a = i * 6.283 / b.pick(3, 4, 6) + .5
        x, z, y = math.cos(a) * 8, math.sin(a) * 8, 18.0
        while y > 0:
            q = (x + b.rng.uniform(-1.6, 1.6), max(0, y - b.rng.uniform(2.4, 4)), z + b.rng.uniform(-1.6, 1.6))
            q = (max(-10, min(10, q[0])), q[1], max(-10, min(10, q[2])))
            line(b, [v * f.k for v in (x, y, z)], [v * f.k for v in q], [("yellow_concrete", 1), ("pearlescent_froglight[axis=y]", 1), ("yellow_stained_glass", 1)], keep=True)
            x, y, z = q
        gx, gz = f.n(x), f.n(z)
        b.set(gx, 0, gz, "coal_block"), b.set(gx, 1, gz, "blackstone", keep=True)
    b.fill(0, f.n(24.8), 0, 0, f.n(24.8) + 1, 0, "waxed_copper_block"), b.set(0, f.n(24.8) + 2, 0, "lightning_rod[facing=up]")
    f.door(0, 1, frame="polished_deepslate", real=b.style.floor)
    surroundings(b, 2, lamps=0)


@grown("sun_temple", ("desert", "savanna", "badlands", "beach", "plains", "jungle", "end", "mountains", "forest", "cherry"))
def sun_temple(b: Build) -> None:
    """A small sun with its rays, held over a temple of gold and white stone."""
    white = "smooth_quartz"
    dress(b, floor="birch", post="birch", glass="yellow_stained_glass", dye="yellow", dye2="white", base="quartz_block", stone="quartz_block", roof="quartz_block", trim="quartz_block", accent="quartz_block", light="lantern")
    f = Form(b)
    r = f.n(11)
    for i in range(3):
        b.disc(0, 0, r - i * b.pick(1, 2, 2), i, i, white if i % 2 else "quartz_bricks")
        for x in (-1, 0, 1):
            z = r - i * b.pick(1, 2, 2)
            b.set(x, i, z, b.stair("quartz_block", "north")), b.fill(x, i + 1, z, x, i + 4, z, "air")
            for q in range(1, b.pick(1, 2, 2)):
                b.set(x, i, z - q, white)
    q = f.n(6)
    f.ball(0, 2.4, 0, 6.4, 7.6, 6.4, low=2 / f.k)
    f.raise_(lambda x, y, z: "gold_block" if round(math.atan2(z, x) * 4) % 4 == 0 or y == 2 else white, (2 / f.k,), "quartz_bricks")
    f.panes("yellow_stained_glass", 5)
    cy = 19
    for i in range(12):                    # rays
        a = i * 6.283 / 12
        n = 10 if i % 2 == 0 else 7.6
        f.vein([(math.cos(a) * 4, cy + math.sin(a) * 4, 0), (math.cos(a) * 6, cy + math.sin(a) * 6, 0), (math.cos(a + .12) * n, cy + math.sin(a + .12) * n, 0)], [("gold_block", 2), ("yellow_concrete", 2), ("orange_stained_glass", 1)], .7, .2)
    f.orb(0, cy, 0, 4.4, [("ochre_froglight[axis=y]", 3), ("yellow_stained_glass", 2), ("yellow_concrete", 2), ("shroomlight", 1)])
    f.hoop(0, cy, 0, 6, "gold_block", "y", .5)
    for i in range(b.pick(4, 6, 8)):       # pillars with fires
        a = (i + .5) * 6.283 / b.pick(4, 6, 8)
        x, z = round(math.cos(a) * (r - 1)), round(math.sin(a) * (r - 1))
        if z > 0 and abs(x) < 3:
            continue
        b.fill(x, 0, z, x, f.n(6), z, "quartz_pillar[axis=y]"), b.set(x, f.n(6) + 1, z, "gold_block"), b.set(x, f.n(6) + 2, z, "campfire[lit=true,signal_fire=false]")
    f.levels = [2]
    f.door(0, 1, frame="quartz_block")
    b.entry = (0, r + 1)
    for x in range(-1, 2):                 # the steps that the way out has covered
        for z in range(q + 1, r + 2):
            for y in range(3, 7):
                if z > f.n(6.4) + 1:
                    b.set(x, y, z, "air")
    b.set(0, 3, -f.n(3), "gold_block"), b.set(0, 4, -f.n(3), "campfire[lit=true,signal_fire=false]"), b.chest(1, 3, -f.n(3), "south", "desert_pyramid")
    surroundings(b, 1, lamps=0)
