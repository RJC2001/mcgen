"""Buildings that are alive: they breathe, watch, digest and think."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .growth import Form, grown, patches
from .parts import surroundings
from .shapes import dress

HOME = ("nether_wastes", "crimson_forest", "soul_valley", "basalt", "badlands", "swamp", "dark_forest", "pale_garden", "mushroom", "deep_dark", "mangrove", "end", "plains", "mountains")
FLESH = [("nether_wart_block", 4), ("red_terracotta", 3), ("pink_terracotta", 3), ("netherrack", 1)]
PALE = [("pink_terracotta", 5), ("white_terracotta", 2), ("pink_wool", 1)]
DEEP = [("nether_wart_block", 3), ("red_concrete", 1), ("red_terracotta", 1)]
BONE = "bone_block[axis=y]"
GLOW = "shroomlight"


def begin(b: Build) -> None:
    dress(b, floor="crimson", post="crimson", glass="red_stained_glass", dye="red", dye2="pink", base="red_nether_bricks", stone="red_nether_bricks", roof="crimson", trim="crimson", accent="red_nether_bricks", light="lantern")


def skin(b: Build, main=None, vein: str = "red_concrete", every: int = 5):
    """Flesh with veins that wind over it."""
    main, p = main or FLESH, b.rng.uniform(0, 6)
    return lambda x, y, z: vein if abs(math.sin(x * .55 + math.sin(y * .5 + p) * 1.6) + math.sin(z * .6 + math.sin(y * .4) * 1.4 + p)) < .9 / every else b.mix(main)


def seep(b: Build) -> None:
    surroundings(b, 2, lamps=0)
    patches(b, [("nether_wart_block", 3), ("red_terracotta", 2), ("pink_terracotta", 1)], .4)


def teeth(b: Build, cells, down: bool = True) -> None:
    """Fangs in a row of places."""
    for i, (x, y, z) in enumerate(cells):
        for d in range(2 if i % 2 == 0 else 1):
            b.set(x, y - d if down else y + d, z, BONE)


@grown("beating_heart", HOME)
def beating_heart(b: Build) -> None:
    """A heart as large as a house; the arteries carry light, and one walks from chamber to chamber."""
    begin(b)
    f = Form(b)
    f.ball(-3.6, 11, 0, 5.8, 6.4, 5.6), f.ball(3.8, 10.4, 0, 6, 6.6, 5.8), f.ball(0, 5.6, 1, 5.8, 6.4, 5.4), f.ball(.6, 2, 1.2, 4.6, 4.6, 4.6)
    f.raise_(skin(b, DEEP, "red_terracotta", 4), (0, 6, 11), "crimson_planks", (0, 0))
    f.spots(.05, GLOW, lambda x, y, z: y > 3)
    for pts, r, c in (([(-2, 15, 0), (-3, 19, 0), (1, 21.5, 0), (6, 20, -1), (7, 16.4, -2)], 1.7, "red_concrete"), ([(3.5, 15, 1), (4, 19, 2), (6, 22, 3)], 1.4, "blue_terracotta"),
                      ([(-7, 13, 0), (-10, 14.5, 0), (-11, 9, 1), (-10, 0, 2)], 1.2, "red_concrete"), ([(8, 9, 1), (11, 10, 1), (11, 5, 3), (9.6, 0, 4)], 1.1, "blue_terracotta"),
                      ([(-2, 9, -5), (-4, 8, -8.4), (-5, 0, -9)], 1.1, "red_concrete"), ([(3, 7, -5), (5, 6, -8), (5.6, 0, -9)], 1, "blue_terracotta")):
        f.vein(pts, [(c, 6), (GLOW, .5)], r, r * .8)
    f.vein([(-6, 14, 3), (-2, 11, 6), (1, 7, 6.4), (2, 3, 6)], "red_concrete", 0), f.vein([(6, 14, 3), (4, 10, 6.4), (5, 6, 5)], "blue_terracotta", 0)
    f.door(0, 2, frame="nether_wart_block")
    seep(b)


@grown("giant_eye", HOME)
def giant_eye(b: Build) -> None:
    """An eyeball on its nerve; whoever climbs in sees through the pupil."""
    begin(b)
    f = Form(b)
    dye = b.rng.choice(("light_blue", "lime", "yellow", "purple", "cyan"))
    f.lathe(0, -1, 0, 9, lambda t: 4.2 - 2.2 * math.sin(t * 2.6), 5, .18, 2.4)
    f.raise_(skin(b), (0,), "crimson_planks")
    stem = set(f.hollow)
    cy, r = 15, 8.2
    f.ball(0, cy, 0, r)
    k = f.k

    def white(x, y, z):
        d = math.hypot(x, y - cy * k)
        if z > 0 and d < 5 * k:
            return "black_stained_glass" if d < 2.1 * k else dye + "_stained_glass" if d < 3.6 * k else dye + "_concrete"
        return "red_terracotta" if abs(math.sin(math.atan2(y - cy * k, x) * 6 + z * .5)) < .16 and z < 5 * k else "white_concrete" if (x + y + z) % 5 else "white_wool"
    f.raise_(white, (11, 17), "crimson_planks", (0, -4) if b.size != "small" else (0, -3))
    for y in range(1, f.n(11) + 1):        # up the nerve
        b.set(0, y, f.n(-1), "ladder[facing=south]"), b.set(0, y, f.n(-1) - 1, "nether_wart_block")
    f.spots(.05, GLOW, lambda x, y, z: z < 0)
    for s in (-1, 1):                      # lids
        f.hoop(0, cy, 1.5, r + .4, FLESH, "z", s * .5, .9, lambda a, s=s: (math.sin(a) * s) > .15)
    f.hollow, f.levels = f.hollow | stem, [0]
    f.shell |= {p for p in b.cells if p[1] < f.n(9) and p not in f.hollow and b.cells[p] != B.AIR}
    f.door(0, 0, frame="nether_wart_block")
    for i in range(6):
        a = i * 1.05 + .55
        if abs(math.cos(a)) > .3 or math.sin(a) < 0:
            f.vein([(math.cos(a) * 3, 2.6, math.sin(a) * 3 - 1), (math.cos(a) * 6, 1.6, math.sin(a) * 6), (math.cos(a) * 8.6, 0, math.sin(a) * 8)], FLESH, 1, .4)
    seep(b)


@grown("rib_hall", (*HOME, "desert", "savanna"))
def rib_hall(b: Build) -> None:
    """A nave between ribs, under a spine; skin is stretched where the walls would be."""
    begin(b)
    f = Form(b)
    n = 11
    f.lathe(0, 0, 0, 0, lambda t: .1)
    f.body = set()
    for i in range(-n, n + 1):
        w = 6.6 * math.cos(i / n * 1.05) ** .7
        f.ball(0, 2, i, w, 9.4 * math.cos(i / n * .9) ** .6, .9)
    f.raise_(lambda x, y, z: "pink_stained_glass" if y > 3 and (z + x) % 5 == 0 else b.mix(PALE), (0,), "crimson_planks")
    top = {}
    for x, y, z in f.shell:
        top[z] = max(y, top.get(z, 0))
    for z, y in top.items():               # the spine
        b.set(0, y + 1, z, "bone_block[axis=z]"), b.set(1, y + 1, z, "bone_block[axis=z]"), b.set(-1, y + 1, z, "bone_block[axis=z]")
        if z % 2 == 0:
            b.set(0, y + 2, z, BONE), b.set(0, y + 3, z, BONE) if z % 4 == 0 else None
    for x, y, z in sorted(f.shell):        # the ribs stand out
        if z % b.pick(3, 4, 4) == 0 and abs(z) < f.n(n) and y >= 0:
            s = 1 if x > 0 else -1
            b.set(x, y, z, BONE), b.set(x + s, y, z, BONE) if abs(x) > 1 and (x + s, y, z) not in f.shell else None
    f.spots(.03, GLOW, lambda x, y, z: y > 2)
    f.door(0, 0, w=1, h=4, frame=BONE)
    back = [(0, 4, -n), (0, 3, -n - 2.4), (1, 1.6, -n - 4)]
    f.vein(back, BONE, .6, .2)             # what is left of the tail
    seep(b)


@grown("maw_gate", HOME)
def maw_gate(b: Build) -> None:
    """A mouth that gapes from the ground: over the tongue one gets down the throat."""
    begin(b)
    f = Form(b)
    f.ball(0, 3, -2, 10, 10, 9), f.ball(0, 1, 4, 9, 7, 6)
    f.raise_(skin(b, FLESH, "red_concrete", 6), (0,), [("red_terracotta", 2), ("nether_wart_block", 2)])
    k = f.k
    for x, y, z in sorted(f.shell | f.hollow):                     # opens to the south
        if z > 3 * k and 1 <= y < (7.6 - abs(x) ** 2 / (9 * k)) * k:
            b.set(x, y, z, "air")
    gum = sorted((x, y, z) for x, y, z in f.shell if not b.empty(x, y, z) and b.empty(x, y - 1, z) and z > 3 * k and y > 2)
    front = {}
    for x, y, z in gum:
        if z > front.get(x, (0, -99))[1]:
            front[x] = (y, z)
    teeth(b, [(x, y - 1, z) for x, (y, z) in sorted(front.items()) if abs(x) < f.n(8)])
    low = {}
    for x, y, z in f.shell:
        if y == 0 and z > 3 * k:
            low[x] = max(z, low.get(x, -99))
    teeth(b, [(x, 1, z - 1) for x, z in sorted(low.items()) if 2 < abs(x) < f.n(8)], False)
    for z in range(f.n(-2), max(low.values()) + 1):                # the tongue
        for x in (-1, 0, 1):
            b.set(x, 0, z, "pink_wool" if x else "pink_concrete")
    b.set(0, 1, f.n(3), "air")
    for s in (-1, 1):                      # eyes above and horns
        f.orb(s * 5, 11.4, 2, 1.8, "yellow_concrete"), f.orb(s * 5, 11.4, 3.6, .7, "black_concrete")
        f.vein([(s * 7.6, 9, -2), (s * 10, 12.4, -2), (s * 9.4, 16, 0)], BONE, .9, .3)
    for i in range(b.pick(4, 7, 10)):
        z = -10 + i * 14 / b.pick(4, 7, 10)
        ys = [p[1] for p in f.shell if p[0] == 0 and p[2] == f.n(z)]
        if ys:
            b.set(0, max(ys) + 1, f.n(z), BONE)
    f.spots(.03, GLOW, lambda x, y, z: y > 3 and z < 0)
    b.entry = (0, max(low.values()) + 1)
    seep(b)


@grown("thinking_house", HOME)
def thinking_house(b: Build) -> None:
    """A brain on its stem: folds outside, galleries inside, and thoughts that flash."""
    begin(b)
    f = Form(b)
    f.lathe(0, -3, 0, 9, lambda t: 2.6 + .8 * abs(math.cos(t * 9)))
    f.raise_(BONE, (0,), "crimson_planks")
    stem = set(f.hollow)
    for s in (-1, 1):
        f.ball(s * 3.6, 14, 0, 5.6, 6.4, 9)
    f.ball(0, 13.6, 0, 3, 5.6, 8), f.ball(0, 9.6, -6, 5, 3.4, 4), f.ball(0, 10.4, 3, 5, 3, 5)
    p = b.rng.uniform(0, 6)
    fold = lambda x, y, z: "magenta_terracotta" if abs(x) < 1 and y > f.n(14) else "pink_concrete" if math.sin(x * .9 + 2 * math.sin(z * .5 + p) + y * .3) + math.sin(y * .9 + 2 * math.sin(z * .45)) > -.35 else "magenta_terracotta"  # noqa: E731
    f.raise_(fold, (11, 16) if b.size != "small" else (11,), "crimson_planks", (0, -2))
    for y in range(1, f.n(11) + 1):
        b.set(0, y, f.n(-2), "ladder[facing=south]"), b.set(0, y, f.n(-2) - 1, BONE)
    for p_, s in list(b.cells.items()):    # the folds are deep
        if p_ in f.shell and s.name == "magenta_terracotta" and b.chance(.1):
            b.set(*p_, b.rng.choice(("pearlescent_froglight[axis=y]", "sea_lantern")))
    f.hollow, f.levels = f.hollow | stem, [0]
    f.shell |= {q for q in b.cells if q[1] < f.n(8) and b.cells[q] != B.AIR}
    f.door(0, -2, w=0, h=2, frame=BONE)
    for i in range(b.pick(5, 7, 9)):       # nerves hold it up
        a = i * 6.283 / b.pick(5, 7, 9) + .4
        x, z = math.cos(a), math.sin(a)
        f.vein([(x * 4, 10, z * 5), (x * 6.4, 6, z * 7), (x * 6, 3, z * 6.6), (x * 8, 0, z * 9)], [("yellow_terracotta", 4), ("pearlescent_froglight[axis=y]", .5)], .7, .3) if abs(x) > .35 or z < 0 else None
    seep(b)


@grown("hungry_stomach", HOME)
def hungry_stomach(b: Build) -> None:
    """A stomach that lies in the open: steps lead round a pool that is better left alone."""
    begin(b)
    f = Form(b)
    f.limb([(-6, 15, -3), (-6, 11, -3), (-3, 8, -1), (3, 6, 1), (7, 5.4, 2)], 4, 6)
    f.ball(3, 5, 1, 8, 6.4, 6.6), f.ball(-2, 5, 0, 6.6, 6, 6)
    f.raise_(skin(b, PALE, "red_terracotta", 6), (0,), [("nether_wart_block", 2), ("red_terracotta", 1)])
    f.vein([(-6, 14, -3), (-6.4, 18.4, -3), (-3, 21, -4)], FLESH, 2.2, 1.6)                       # the gullet
    f.vein([(9, 5, 3), (12, 4, 0), (10, 2, -5), (5, 1.6, -9), (-1, 1.6, -8), (-6, 1.4, -9), (-10, 1, -6)], PALE, 1.7, 1.2)     # and the bowels
    r = f.n(3.2)
    for x in range(-r, r + 1):             # the juices glow under glass
        for z in range(-r, r + 1):
            if math.hypot(x, z) <= r + .2 and (x + f.n(4), 1, z) in f.hollow:
                rim = math.hypot(x, z) > r - 1
                b.set(x + f.n(4), 0, z, "nether_wart_block" if rim else "lime_stained_glass"), b.set(x + f.n(4), -1, z, "nether_wart_block" if rim or b.chance(.6) else "verdant_froglight[axis=y]")
                if rim and (x + z) % 2 == 0:
                    b.set(x + f.n(4), 1, z, B.slab("crimson"))
    f.spots(.05, GLOW, lambda x, y, z: y > 4)
    for x, y, z in sorted(f.hollow):       # drops from the ceiling
        if (x, y + 1, z) in f.shell and y > f.n(6) and b.chance(.1):
            f.drop(x, y, z, "lime_stained_glass" if b.chance(.3) else "nether_wart_block", b.rng.randint(1, 2))
    f.door(-2, 2, frame="nether_wart_block")
    seep(b)


@grown("cocoon_spine", HOME)
def cocoon_spine(b: Build) -> None:
    """A spine that stands upright, and on it sacs with somebody's rooms inside."""
    begin(b)
    f = Form(b)
    wave = lambda t: (2.4 * math.sin(t * 5), 0)  # noqa: E731
    f.lathe(0, 0, 0, 26, lambda t: 2.3 + .5 * (int(t * 12) % 2) - .8 * t, bend=wave)
    f.solid(lambda x, y, z: BONE if (y // 2) % 2 else "calcite")
    for y in range(2, 26, 3):              # spikes on the back
        x = wave(y / 26)[0]
        f.vein([(x, y, -2), (x, y + 1, -4), (x, y + 2.4, -5)], BONE, .5, .2)
    way = skin(b, PALE, "red_terracotta", 4)
    low = [(0, 3.4, 5, 4.8), (5.6, 10, 1.6, 4.4), (-5, 15, 1.4, 4.2), (4.6, 20.4, 1, 3.7)][:b.pick(3, 4, 4)]
    for x, y, z, r in low:
        f.ball(x, y, z, r, r * 1.12, r)
        f.raise_(way, (0 if y < 4 else y - r * .62,), "crimson_planks")
        f.spots(.12, "orange_stained_glass" if b.chance(.5) else "pink_stained_glass", lambda px, py, pz, y=y: py > f.n(y - 1))
        f.spots(.05, GLOW)
        if y < 4:
            f.door(x, z, frame="nether_wart_block")
        else:                              # a cord to climb by
            gx, gz, lv = f.n(x), f.n(z), f.levels[0]
            for h in range(1, lv + 1):
                b.set(gx, h, gz, "ladder[facing=south]"), b.set(gx, h, gz - 1, "nether_wart_block" if h < lv - 1 or b.get(gx, h, gz - 1).name == "air" else b.get(gx, h, gz - 1))
    seep(b)
