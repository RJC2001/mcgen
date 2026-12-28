"""What a swarm builds: wax, silk, paper and earth, and chambers without a single straight wall."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .growth import Form, grown, patches
from .parts import surroundings
from .shapes import dress

HOME = ("savanna", "desert", "badlands", "jungle", "plains", "forest", "dark_forest", "mangrove", "end", "dripstone", "lush_caves", "nether_wastes", "crimson_forest", "mushroom", "birch_forest")
WAX = [("honeycomb_block", 5), ("yellow_terracotta", 2), ("orange_terracotta", 1)]
CHITIN = [("polished_blackstone", 3), ("black_terracotta", 2), ("black_concrete", 1)]
SILK = [("white_wool", 6), ("mushroom_stem", 2), ("light_gray_wool", .7)]
EARTH = [("packed_mud", 5), ("mud_bricks", 1), ("brown_terracotta", 2), ("coarse_dirt", 1)]
GLOW = "ochre_froglight[axis=y]"


def begin(b: Build) -> None:
    dress(b, floor="acacia" if not b.style.hot else "crimson", post="acacia" if not b.style.hot else "crimson", glass="orange_stained_glass", dye="yellow", dye2="orange", base="mud_bricks", stone="mud_bricks", roof="acacia", trim="acacia", accent="mud_bricks", light="lantern")


def brood(b: Build, f: Form, share: float = .06) -> None:
    """Eggs on the floors of the chambers and combs on their walls."""
    for x, y, z in sorted(f.hollow):
        if y - 1 in f.levels and b.empty(x, y, z) and b.chance(share):
            near = sum((x + d[0], y, z + d[2]) in f.shell for d in B.SIDES.values())
            if near:
                b.set(x, y, z, b.rng.choice(("sniffer_egg[hatch=0]", "turtle_egg[eggs=4,hatch=0]", "sniffer_egg[hatch=1]")))


def around(b: Build, stuff=EARTH) -> None:
    surroundings(b, 2, lamps=0)
    patches(b, stuff, .35)


@grown("queen_chamber", HOME)
def queen_chamber(b: Build) -> None:
    """The dome of the queen, who fills it nearly to the roof, with cells of the brood around."""
    begin(b)
    f = Form(b)
    f.ball(0, 0, 0, 10, 12, 10)
    m = b.pick(4, 6, 8)
    for i in range(m):
        a = (i + .5) * 6.283 / m - 1.57
        if math.sin(a) < .8:
            f.ball(math.cos(a) * 9.6, 0, math.sin(a) * 9.6, 3.8, 5, 3.8)
    f.raise_(EARTH, (0,), [("honeycomb_block", 3), ("packed_mud", 2)])
    f.spots(.05, GLOW, lambda x, y, z: y > 2)
    f.spots(.05, b.style.glass, lambda x, y, z: y > 5)
    k = f.k
    for z, r in ((-6.4, 2.6), (-3.6, 3.2), (-.6, 2.6), (1.8, 1.7), (3.6, 1.3)):                       # her body, ring by ring
        for x in range(-6, 7):
            for y in range(1, 9):
                if math.hypot(x, y - r * k * .8) <= r * k:
                    for zz in range(f.n(z), f.n(z) + b.pick(1, 2, 3)):
                        b.set(x, y, zz, "yellow_concrete" if (f.n(z) + zz) % 2 else "black_terracotta", keep=True)
    hz, hy = f.n(3.6) + b.pick(1, 2, 3), max(2, f.n(2))
    b.set(-1, hy, hz, "red_concrete"), b.set(1, hy, hz, "red_concrete"), b.set(0, hy, hz, "black_concrete"), b.set(0, hy + 1, hz, "gold_block")
    for s in (-1, 1):
        b.set(s, hy + 1, hz, "gold_block"), b.set(s, hy + 2, hz, "lightning_rod[facing=up]")
    for i in range(b.pick(6, 10, 16)):     # spires on the roof
        a, q = i * 2.4, 2 + i * .5
        x, z = f.n(math.cos(a) * q), f.n(math.sin(a) * q)
        ys = [y for y in range(1, 32) if (x, y, z) in f.shell]
        if ys:
            b.fill(x, max(ys) + 1, z, x, max(ys) + b.rng.randint(1, 3), z, "packed_mud")
    f.door(0, (hz + 1) / f.k, w=1, h=3, frame="packed_mud")
    brood(b, f, .12)
    around(b)


@grown("termite_spire", HOME)
def termite_spire(b: Build) -> None:
    """A ribbed spire of hard earth with galleries up to its top."""
    begin(b)
    f = Form(b)
    f.lathe(0, 0, 0, 27, lambda t: 7.4 * (1 - t) ** .75 + .5, 7, .2, 1.4)
    for x, z, h, r in ((8, 2, 13, 2.6), (-7, 5, 10, 2.4), (-5, -7, 16, 2.8), (6, -7, 11, 2.2))[:b.pick(2, 3, 4)]:
        f.lathe(x, z, 0, h, lambda t, r=r: r * (1 - t) ** .8 + .4, 5, .18, 2)
    f.raise_(EARTH, (0, 6, 12), "packed_mud", (0, 0))
    f.spots(.05, "air", lambda x, y, z: y > 3 and (x + y + z) % 2 == 0 and y % 6 > 2)
    f.spots(.04, GLOW, lambda x, y, z: y > 2)
    f.door(0, 1, frame="mud_bricks")
    brood(b, f, .08)
    around(b)


@grown("honeycomb_house", HOME)
def honeycomb_house(b: Build) -> None:
    """Six-sided cells stacked on their sides; some are rooms, some are full of honey."""
    begin(b)
    f = Form(b)
    r = b.pick(3.4, 4, 4.4)
    deep = b.pick(5, 7, 9)
    rows = b.pick(((0, 0), (1, 0), (.5, 1)), ((-1, 0), (0, 0), (1, 0), (-.5, 1), (.5, 1), (0, 2)), ((-1, 0), (0, 0), (1, 0), (-.5, 1), (.5, 1), (-1, 2), (0, 2), (1, 2)))
    px, py = 2 * r - 1, round(2 * r * .87) - 1
    inside = lambda u, v, q: abs(u) <= q and abs(u) * .5 + abs(v) * .87 <= q  # noqa: E731
    shift = -px / 2 if b.size == "small" else 0
    for n, (i, j) in enumerate(rows):
        cx, cy = i * px + shift, r - .6 + j * py
        full = n not in (0, 1) and n % 3 == 2 and j > 0
        for x in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 2):
            for y in range(0, math.ceil(cy + r) + 2):
                if not inside(x - cx, y - cy, r + .1):
                    continue
                wall = not inside(x - cx, y - cy, r - .9)
                for z in range(-deep, deep + 1):
                    p = (x, y, z)
                    if wall:
                        b.set(*p, b.mix(WAX), keep=True)
                        f.shell.add(p)
                    elif z == -deep:
                        b.set(*p, "honeycomb_block"), f.shell.add(p)
                    elif full:
                        b.set(*p, "orange_stained_glass" if z == deep else GLOW if b.chance(.08) and z < deep - 1 else "honeycomb_block" if z < deep - 2 else "honey_block" if z < deep else "orange_stained_glass", keep=True)
                    elif y <= cy - r + 1.4 or y == 0:
                        b.set(*p, "acacia_planks" if not b.style.hot else "crimson_planks")
                    else:
                        b.set(*p, "air" if z < deep - 1 else "yellow_stained_glass" if z == deep - 1 and (abs(x - cx) > .6 or y > cy + .6 or j > 0) else "air")
    for x, y, z in list(f.shell):          # rough edges
        if abs(z) == deep and b.chance(.2) and y > 0 and b.get(x, y, z).name in ("honeycomb_block", "yellow_terracotta", "orange_terracotta") and z == deep:
            b.set(x, y, z, "air")
    home = [(round(i * px + shift), round(r - .6 + j * py - r + 1.4)) for n, (i, j) in enumerate(rows)]
    lo = home[1] if b.size != "small" else home[0]
    for (i, j), (cx, y0) in zip(rows, home):                       # ladders from cell to cell and lamps
        lamp = round(r - .6 + j * py)
        b.set(cx, lamp, -deep, GLOW)
        if j > 0 and b.get(cx, lamp, 0).name == "air":
            sx = cx + 1
            for y in range(1, y0 + 1):
                b.set(sx, y, -deep + 1, "ladder[facing=south]"), b.set(sx, y, -deep, "honeycomb_block")
    cx = lo[0]
    for z in range(deep - 2, deep + 1):
        b.fill(cx, 1, z, cx, 3, z, "air")
    for (i, j), (hx, _) in zip(rows, home):
        if j == 0 and hx != cx:            # doors between the lower cells
            step = 1 if hx > cx else -1
            for x in range(cx, hx, step):
                b.fill(x, 1, 1, x, 2, 1, "air"), b.set(x, 0, 1, b.style.floor + "_planks")
    b.entry = (cx, deep + 1)
    around(b, WAX[:2])


@grown("paper_nest", ("plains", "forest", "birch_forest", "dark_forest", "savanna", "jungle", "swamp", "taiga", "mangrove"))
def paper_nest(b: Build) -> None:
    """A wasps' nest of grey paper that hangs from a dead tree; a rope ladder leads to its mouth."""
    begin(b)
    f = Form(b)
    wood = "stripped_dark_oak_wood[axis=y]"
    f.vein([(9, 0, -5), (9.6, 8, -5), (8, 16, -4), (3, 22.6, -2), (-3, 23, 0), (-8, 21.6, 1)], wood, 1.7, .7)
    for pts in ([(9.4, 9, -5), (11, 13, -7), (10.6, 17, -9)], [(3, 22, -2), (2, 24.4, -5), (0, 25, -8)], [(9, 0, -5), (11, 0, -3), (12, 0, -1)], [(9, 1, -5), (7, 0, -8), (6, 0, -10)], [(-3, 23, 0), (-5, 25, 3), (-7, 26, 4)]):
        f.vein(pts, wood, .8, .2)
    paper = lambda x, y, z: ("light_gray_wool", "white_wool", "light_gray_terracotta", "stripped_pale_oak_wood[axis=y]")[(y + round(.8 * math.sin(math.atan2(z, x) * 3) * 1.5)) % 4]  # noqa: E731
    f.lathe(0, 0, 4, 22, lambda t: 7.4 * math.sin(max(.02, t) ** .8 * 3.0) ** .7)
    f.raise_(paper, (6, 12), "birch_planks", (0, -2))
    f.spots(.05, GLOW)
    f.panes("orange_stained_glass", 5)
    y0 = f.n(6)
    for x in (0, 1):                       # the mouth is below
        for y in range(1, y0 + 1):
            b.set(x, y, f.n(3), "ladder[facing=south]"), b.set(x, y, f.n(3) - 1, b.mix(SILK))
    b.fill(0, y0, f.n(3) + 1, 1, y0, f.n(3) + 1, "birch_planks")
    for x in (0, 1):
        for y in range(1, y0):
            for z in (f.n(3) + 1, f.n(3) + 2):
                b.set(x, y, z, "air") if (x, y, z) not in f.hollow else None
    b.entry = (0, f.n(3) + 3)
    brood(b, f, .1)
    around(b)


@grown("silk_cocoon", HOME)
def silk_cocoon(b: Build) -> None:
    """A cocoon spun between four horns; whoever sleeps inside wakes up as somebody else."""
    begin(b)
    f = Form(b)
    horns = [(sx * 9, sz * 7.6) for sx in (-1, 1) for sz in (-1, 1)]
    for x, z in horns:
        f.vein([(x, 0, z), (x * 1.18, 6, z * 1.18), (x * 1.1, 12, z * 1.1), (x * .8, 17, z * .8)], CHITIN, 1.4, .4)
    f.ball(0, 7.4, 0, 6, 8, 6.8), f.ball(0, 2, 0, 4.4, 4, 4.8)
    f.raise_(SILK, (0, 6.4), "birch_planks" if not b.style.hot else "crimson_planks", (0, -2))
    for x, z in horns:                     # threads
        for h, y in ((16, 14), (12, 10), (7, 6)):
            f.vein([(x * (.8 if h == 16 else 1.1), h, z * (.8 if h == 16 else 1.1)), (x * .72, (h + y) / 2 - .8, z * .72), (x * .4, y, z * .4)], "white_wool", 0, keep=True)
    f.spots(.09, "white_stained_glass", lambda x, y, z: y > 2)
    f.spots(.05, "pearlescent_froglight[axis=y]", lambda x, y, z: y > 2)
    f.door(0, 2, frame="white_wool")
    for x, y, z in sorted(f.hollow):
        if b.empty(x, y, z) and (x, y + 1, z) in f.shell and b.chance(.2):
            b.set(x, y, z, "cobweb")
    around(b, SILK[:1])


@grown("ant_city", HOME)
def ant_city(b: Build) -> None:
    """An anthill cut open like a loaf: halls, a granary, a garden of fungi and tunnels between them."""
    begin(b)
    f = Form(b)
    f.lathe(0, -2, 0, 17, lambda t: 11.4 * (1 - t) ** .7 + 1.2, 5, .06, .6)
    f.raise_(EARTH, ())
    hill = f.shell | f.hollow
    cut = f.n(4)
    for x, y, z in sorted(hill):
        if z > cut:
            b.drop(x, y, z)
        elif z == cut:
            b.set(x, y, z, b.mix(EARTH))
    halls = [(-5, 1.6, 1.4, 4.4, 3), (4.6, 1.8, 1.4, 4.4, 3.2), (0, 7.4, 1.2, 4, 2.8), (-1, 12.6, .6, 2.6, 2.2)]
    for i, (x, y, z, rx, ry) in enumerate(halls):
        q = f.n(y - 1.6)
        for px in range(f.n(x - rx), f.n(x + rx) + 1):
            for py in range(q, q + f.n(ry * 1.9) + 1):
                for pz in range(f.n(-3), cut + 1):
                    d = ((px - x * f.k) / (rx * f.k)) ** 2 + ((py - q) / (ry * 1.9 * f.k)) ** 2 + max(0, (-pz - 0) / (3.4 * f.k)) ** 2
                    if d <= 1 and (px, py, pz) in hill:
                        b.set(px, py, pz, ("packed_mud", "hay_block[axis=y]", "honeycomb_block", "mud_bricks")[i] if py == q else "air")
                        if py > q:
                            f.hollow.add((px, py, pz)), f.shell.discard((px, py, pz))
        b.set(f.n(x), q + max(3, f.n(ry * 1.9)), f.n(-1), GLOW)
        f.levels.append(q)
    for x, y, y1 in ((-2, 0, f.n(5.8)), (1, f.n(5.8), f.n(11))):   # tunnels
        for h in range(y + 1, y1 + 1):
            b.set(f.n(x), h, 0, "ladder[facing=south]"), b.set(f.n(x), h, -1, "packed_mud"), b.set(f.n(x), h, 1, "air")
    b.fill(f.n(-3), 1, 1, f.n(3), 2, 1, "air")
    for i in range(b.pick(3, 5, 7)):       # what they have gathered
        x = f.n(3) + i % b.pick(2, 3, 4)
        b.set(x, 1 + i // b.pick(2, 3, 4), f.n(-1), b.rng.choice(("hay_block[axis=y]", "melon", "pumpkin", "dried_kelp_block")))
    for x in range(f.n(-7), f.n(-3)):
        if b.empty(x, 1, 0) and b.get(x, 0, 0).name == "packed_mud":
            b.set(x, 0, 0, "mycelium"), b.set(x, 1, 0, b.rng.choice(("red_mushroom", "brown_mushroom")))
    for x, z in ((f.n(-1), cut + 2), (f.n(4), cut + 3), (f.n(-6), cut + 3)):               # and some of the ants
        b.fill(x, 1, z, x + 2, 1, z, "black_concrete"), b.set(x + 1, 1, z, "red_terracotta"), b.set(x + 3, 1, z, "polished_blackstone_button[face=wall,facing=east,powered=false]")
        for i in (0, 2):
            b.set(x + i, 1, z + 1, "polished_blackstone_button[face=wall,facing=south,powered=false]")
    b.entry = (0, cut + 5)
    around(b)


@grown("beetle_shell", HOME)
def beetle_shell(b: Build) -> None:
    """A beetle of the size of a barn; its wing cases gleam, and it is hollow."""
    begin(b)
    f = Form(b)
    dye = b.rng.choice(("dark_prismarine", "waxed_oxidized_copper", "purpur_block", "lapis_block", "emerald_block"))
    f.ball(0, 4.4, -1, 8, 7.6, 10, low=1)
    f.raise_(lambda x, y, z: "polished_blackstone" if y < f.n(3) or x == 0 else "polished_blackstone" if z > f.n(5) else dye, (1,), "polished_blackstone")
    body = set(f.hollow)
    f.ball(0, 4, 9.6, 4.6, 4.2, 3.8, low=1)
    f.raise_(CHITIN, (1,), "polished_blackstone")
    f.hollow |= body
    for x, y, z in sorted(f.hollow):       # the head and the body are one room
        if f.n(4) < z < f.n(9) and abs(x) <= f.n(2.4) and f.n(1) < y < f.n(6):
            b.set(x, y, z, "air")
    for s in (-1, 1):
        for z, d in ((-6, -3), (-.6, .6), (4.4, 3.4)):
            f.vein([(s * 6, 3, z), (s * 9.4, 6, z + d * .6), (s * 11.4, 0, z + d)], CHITIN, .8, .4)
        f.vein([(s * 1.6, 5.4, 12.4), (s * 3.6, 7.4, 13.4), (s * 2, 10.6, 14.6)], CHITIN, .5, .2)
        f.orb(s * 3.2, 5, 11.8, 1, "red_concrete")
    f.spots(.05, GLOW, lambda x, y, z: y > 3)
    f.panes("orange_stained_glass", 6)
    f.levels = [f.n(1)]
    f.door(0, 9, w=0, h=2, frame="polished_blackstone")
    around(b)
