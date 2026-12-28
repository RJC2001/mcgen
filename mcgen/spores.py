"""Where fungi rule: dwellings that have grown by themselves out of the mycelium."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .growth import Form, grown, patches
from .parts import surroundings
from .shapes import dress

HOME = ("mushroom", "dark_forest", "swamp", "mangrove", "jungle", "forest", "taiga", "pale_garden", "lush_caves", "crimson_forest", "warped_forest", "plains", "birch_forest")
STEM = "mushroom_stem"
GILLS = [("mushroom_stem", 3), ("bone_block[axis=y]", 1)]
GLOW = "shroomlight"


def begin(b: Build) -> str:
    """Dresses the build and tells the colour of the caps."""
    warm = b.style.key == "crimson_forest"
    dress(b, floor="warped" if not warm else "crimson", post="warped" if not warm else "crimson", glass="orange_stained_glass", dye="red" if not warm else "orange", dye2="white", base="mossy_cobblestone" if not b.style.hot else "polished_blackstone_bricks",
          stone="mossy_cobblestone" if not b.style.hot else "polished_blackstone_bricks", trim="warped" if not warm else "crimson", light="lantern")
    if b.style.key == "warped_forest":
        return "warped"
    return b.rng.choice(("red", "red", "brown", "warped", "crimson", "purple")) if not warm else "crimson"


def cap_of(b: Build, dye: str):
    """The skin of a cap: warts on toadstools, stripes on others."""
    main = {"red": "red_mushroom_block", "brown": "brown_mushroom_block", "warped": "warped_wart_block", "crimson": "nether_wart_block", "purple": "purple_terracotta"}[dye]
    spot = {"red": "white_wool", "brown": "brown_terracotta", "warped": "shroomlight", "crimson": "shroomlight", "purple": "magenta_wool"}[dye]
    s = b.rng.randint(0, 99)
    return lambda x, y, z: spot if ((x // 2) * 7 + (z // 2) * 11 + (y // 2) * 5 + s) % 9 == 0 and (x + z + y) % 3 else main


def shroom(f: Form, x, z, high, stem, cap, skin, flat: float = .62, room: bool = True, door: bool = False, tilt: tuple = (0, 0), ladder: bool = True) -> None:
    """A mushroom with a room in its foot and another below its cap."""
    b = f.b
    tx, tz = x + tilt[0], z + tilt[1]
    low = 0 if tilt == (0, 0) else None
    f.lathe(x, z, 0, high + 1, lambda t: stem * (1.25 - .35 * math.sin(t * 2.4)), bend=lambda t: (tilt[0] * t, tilt[1] * t))
    f.raise_(STEM, (0,) if room else ())
    trunk = set(f.hollow)
    f.ball(tx, high, tz, cap, cap * flat, cap, low=high)
    levels = (high,) if room else ()
    f.raise_(lambda px, py, pz: b.mix(GILLS) if py == f.n(high) else skin(px, py, pz), levels, STEM)
    if room and ladder and low == 0:
        lx, lz = f.n(x), f.n(z)
        for y in range(1, f.n(high) + 1):
            b.set(lx, y, lz - 1, STEM), b.set(lx, y, lz, "ladder[facing=south]")
        b.set(lx, f.n(high) + 1, lz, "air")
    f.hollow |= trunk
    f.spots(.05, GLOW, lambda px, py, pz: py == f.n(high))
    if room:                               # windows under the warts
        for px, py, pz in sorted(f.shell):
            if py == f.n(high) + 2 and (px * 3 + pz * 5) % 7 < 2:
                b.set(px, py, pz, b.style.glass)


def sprout(b: Build, x: int, z: int, high: int, dye: str) -> None:
    """A mushroom as tall as a man."""
    y = 1
    if not b.empty(x, 1, z) and b.get(x, 1, z).name not in B.PLANTS:
        return
    b.fill(x, y, z, x, y + high - 1, z, STEM)
    r = 1 if high < 4 else 2
    skin = cap_of(b, dye)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if abs(dx) + abs(dz) < 2 * r or r == 1 and high > 2:
                b.set(x + dx, y + high, z + dz, skin(x + dx, 0, z + dz), keep=True)
    if r > 1:
        b.fill(x - 1, y + high + 1, z - 1, x + 1, y + high + 1, z + 1, skin(1, 1, 1), keep=True)


def carpet(b: Build, dye: str, few: int = 5) -> None:
    """Mycelium and young mushrooms around."""
    surroundings(b, 2, lamps=0)
    soil = "warped_nylium" if b.style.key == "warped_forest" else "crimson_nylium" if b.style.key == "crimson_forest" else "mycelium"
    patches(b, soil, .55, ("red_mushroom", "brown_mushroom") if not b.style.hot else ("crimson_fungus", "warped_fungus"))
    x0, _, z0, x1, _, z1 = b.bounds()
    door = getattr(b, "entry", (99, 99))
    for _ in range(few * 12):
        x, z = b.rng.randint(x0 + 2, x1 - 2), b.rng.randint(z0 + 2, z1 - 2)
        if few and abs(x - door[0]) > 3 and all(b.get(x + i, y, z + j).name in B.PLANTS | {"air"} for i in range(-2, 3) for j in range(-2, 3) for y in range(1, 7)) and (x, 0, z) in b.cells:
            sprout(b, x, z, b.rng.randint(2, 4), dye if b.chance(.6) else b.rng.choice(("red", "brown")) if not b.style.hot else dye), b.set(x, 0, z, "dirt" if not b.style.hot else "netherrack")
            few -= 1


@grown("toadstool_palace", HOME)
def toadstool_palace(b: Build) -> None:
    """One huge toadstool with a court of smaller ones, joined by walks under the caps."""
    dye, f = begin(b), Form(b)
    skin = cap_of(b, dye)
    side = ((-8, -1, 6), (8, -2, 8), (-4, -8, 9), (5, 6.5, 5))[:b.pick(2, 3, 4)]
    for x, z, h in side:
        f.vein([(x * .3, 1, z * .3), (x * .7, 1.2, z * .7), (x, 1, z)], STEM, 1.6)
        shroom(f, x, z, h, 2.1, 4.2, cap_of(b, dye), .7, room=False)
    shroom(f, 0, 0, 13, 4, 9.5, skin, .62)
    f.levels = [0]
    f.door(0, 2, frame=STEM, real="warped" if dye != "crimson" else "crimson")
    for i in range(7):                     # roots that hold it
        a = i * .9 + .5
        f.vein([(math.cos(a) * 4, 2.2, math.sin(a) * 4), (math.cos(a) * 6, .8, math.sin(a) * 6), (math.cos(a) * 7.6, 0, math.sin(a) * 7.6)], STEM, .7, .3) if abs(math.cos(a)) > .35 or math.sin(a) < 0 else None
    carpet(b, dye)


@grown("morel_tower", HOME)
def morel_tower(b: Build) -> None:
    """A morel: a tall cap full of pits, with floors one above another."""
    begin(b)
    f = Form(b)
    f.lathe(0, 0, 0, 24, lambda t: 3.7 - 1.0 * t if t < .3 else 6.4 * max(0, math.sin((t - .3) / .7 * 2.5 + .62)) ** .8, 9, .05, 2)
    comb = lambda x, y, z: "brown_mushroom_block" if y > f.n(7) and ((round(math.atan2(z, x) * 5) + y // 2) % 2 == 0 or y % 4 == 0) else "brown_terracotta" if y > f.n(7) else STEM  # noqa: E731
    f.raise_(comb, (0, 7, 13, 18), "warped_planks", (0, -1))
    f.spots(.35, ["shroomlight", "shroomlight", b.style.glass][b.rng.randrange(3)], lambda x, y, z: y > f.n(8) and comb(x, y, z) == "brown_terracotta" and y % 4 == 2)
    f.panes(b.style.glass, 5)
    f.door(0, 1, frame=STEM, real="warped")
    f.hoop(0, 7, 0, 4.6, STEM, thick=.6)
    carpet(b, "brown", 6)


@grown("puffball_house", HOME)
def puffball_house(b: Build) -> None:
    """White puffballs of all sizes; the ripest one smokes with spores."""
    begin(b)
    f = Form(b)
    skin = [("white_wool", 5), ("mushroom_stem", 3), ("calcite", 1), ("light_gray_wool", .5)]
    f.ball(0, 5, 0, 7.6, 6.6)
    f.ball(8, 2.8, 2, 4.4, 4), f.ball(-7.5, 3, -2.4, 4.8, 4.4), f.ball(2, 3, -8, 4, 4)
    f.raise_(skin, (0, 6), "warped_planks", (0, -2))
    f.panes(b.style.glass, 4)
    f.spots(.04, GLOW, lambda x, y, z: y > 2)
    top = f.n(11.6)
    b.disc(0, 0, 1.3, top - 1, top + 1, "air"), b.disc(0, 0, 2, top, top + 1, "brown_mushroom_block", inner=1.2)
    for i in range(b.pick(8, 14, 22)):     # the spores
        a, h = b.rng.uniform(0, 6.3), b.rng.uniform(1, 6)
        x, z = round(math.cos(a) * h * .6), round(math.sin(a) * h * .6)
        b.set(x, top + 2 + round(h), z, b.rng.choice(("white_stained_glass", "shroomlight", "yellow_stained_glass")))
    f.door(0, 2, frame=STEM)
    carpet(b, "brown", 5)


@grown("bracket_village", tuple(h for h in HOME if h not in ("lush_caves", "plains")))
def bracket_village(b: Build) -> None:
    """A dead trunk as wide as a house: shelves of bracket fungi go round it, and a ladder joins the rooms within."""
    dye, f = begin(b), Form(b)
    wood = b.style.tree[0]
    bark = {"crimson": "crimson_hyphae[axis=y]", "warped": "warped_hyphae[axis=y]"}.get(wood, (wood if wood in B.WOODS and wood != "bamboo" else "dark_oak") + "_wood[axis=y]")
    f.lathe(0, 0, 0, 24, lambda t: 5.4 - 1.2 * math.sin(min(1, t * 1.6) * 1.57), 5, .12, 1.5)
    f.raise_(lambda x, y, z: b.mix([(bark, 9), ("moss_block" if not b.style.hot else GLOW, .7)]), (0, 6, 12, 18), "warped_planks", (0, -1))
    for x, y, z in sorted(f.shell):        # broken off at the top
        if y > f.n(24) - 2 - 2 * math.sin(math.atan2(z, x) * 3) or y > f.n(22) and (x, y, z) in f.shell and math.hypot(x, z) < f.n(3):
            b.set(x, y, z, "air")
    f.panes(b.style.glass, 5)
    skin = {"red": ("orange_terracotta", "red_mushroom_block", "white_wool")}.get(dye, ("brown_mushroom_block", "orange_terracotta", "mushroom_stem"))
    for i in range(b.pick(7, 11, 16)):     # half discs that climb in a spiral
        a, y, r = i * 1.25 + .8, 4 + i * (17 / b.pick(7, 11, 16)), 3.6 - .08 * i
        cx, cz = math.cos(a) * 4.6 * f.k, math.sin(a) * 4.6 * f.k
        q = r * f.k
        for x in range(round(cx - q), round(cx + q) + 1):
            for z in range(round(cz - q), round(cz + q) + 1):
                d = math.hypot(x - cx, z - cz)
                if d <= q + .2 and (x, f.n(y), z) not in f.hollow and (x, f.n(y), z) not in f.shell:
                    b.set(x, f.n(y), z, skin[2] if d > q - .9 else skin[1] if d > q - 1.9 else skin[0])
                    if d < q - 1.6:
                        b.set(x, f.n(y) - 1, z, GLOW if b.chance(.12) else STEM)
    f.door(0, 1, frame="stripped_" + bark if "hyphae" not in bark else STEM, real="warped")
    carpet(b, dye, 5)


@grown("mycelium_mound", (*HOME, "dripstone"))
def mycelium_mound(b: Build) -> None:
    """A hill of threads: chambers below a knotted roof through which light runs."""
    dye, f = begin(b), Form(b)
    f.ball(0, 0, 0, 10, 7.5), f.ball(-6, 0, 4, 6, 5), f.ball(7, 0, -3, 6.5, 6), f.ball(2, 5, -2, 5, 5)
    f.raise_([("mycelium", 4), ("rooted_dirt", 3), ("mushroom_stem", 1)] if not b.style.hot else [("netherrack", 4), ("soul_soil", 3), ("mushroom_stem", 1)], (0,), [("podzol", 2), ("warped_planks", 5)] if not b.style.hot else "warped_planks")
    for i in range(b.pick(6, 9, 13)):      # threads over it
        a = i * 6.283 / b.pick(6, 9, 13)
        f.vein([(math.cos(a) * 12, 0, math.sin(a) * 10.5), (math.cos(a) * 9, 4.6, math.sin(a) * 8.6), (math.cos(a) * 4.6 + 1, 8.6, math.sin(a) * 4.6 - 1), (2, 10.4, -2)], [("mushroom_stem", 4), ("shroomlight", 1)], .4)
    for x, z in ((-4, -4), (4, 3), (-5, 4), (5, -4)):              # pillars within
        for y in range(1, f.n(9)):
            if (f.n(x), y, f.n(z)) in f.hollow:
                b.set(f.n(x), y, f.n(z), STEM if y % 3 else GLOW)
    shroom(f, 2, -2, 14, 1.4, 4.6, cap_of(b, dye), .7, room=False) if b.size != "small" else None
    f.levels = [0]
    f.hollow = {p for p, s in b.cells.items() if s == B.AIR}
    f.door(0, 4, w=1, frame=STEM)
    carpet(b, dye, 5)


@grown("spore_chimney", HOME)
def spore_chimney(b: Build) -> None:
    """Trumpets that open to the sky and puff out glowing spores."""
    dye, f = begin(b), Form(b)
    skin = {"red": "orange_terracotta", "brown": "yellow_terracotta", "warped": "warped_wart_block", "crimson": "nether_wart_block", "purple": "purple_terracotta"}[dye]
    lip = {"red": "red_mushroom_block", "brown": "honeycomb_block", "warped": "cyan_terracotta", "crimson": "red_terracotta", "purple": "magenta_terracotta"}[dye]
    for x, z, h, r in ((8, 3, 11, 2.2), (-8, 1, 14, 2.4), (-3, -8, 9, 2))[:b.pick(2, 3, 3)]:
        f.lathe(x, z, 0, h, lambda t, r=r: r * (.8 + 1.3 * t ** 3))
        f.raise_(lambda px, py, pz, h=h: lip if py > f.n(h) - 2 else skin, ())
        cut = f.n(h)
        for px, py, pz in sorted(f.shell | f.hollow):
            if py >= cut - 1 and math.hypot(px - f.n(x), pz - f.n(z)) < f.n(r * 2.1) - 1:
                b.set(px, py, pz, "air" if py == cut else GLOW)
    f.lathe(0, 0, 0, 20, lambda t: 4.4 - 1.2 * math.sin(t * 3.14) + 5.2 * max(0, t - .55) ** 1.6 * 2.2, 7, .07, .8)
    f.raise_(lambda x, y, z: lip if y > f.n(18) else skin if (round(math.atan2(z, x) * 4) + 20) % 2 else STEM, (0, 6, 12), "warped_planks", (0, -1))
    cut = f.n(20)
    for x, y, z in sorted(f.shell | f.hollow):
        if y >= cut - 1 and math.hypot(x, z) < f.n(7) - .6:
            b.set(x, y, z, "air" if y == cut else "warped_planks")
    b.set(0, cut - 1, f.n(-1), "ladder[facing=south]")
    for y in range(f.n(12) + 1, cut):
        b.set(0, y, f.n(-1), "ladder[facing=south]"), b.set(0, y, f.n(-1) - 1, STEM)
    f.panes(b.style.glass, 4)
    f.door(0, 1, frame=STEM, real="warped")
    for i in range(b.pick(10, 18, 30)):
        a, h, q = b.rng.uniform(0, 6.3), b.rng.uniform(1, 6), b.rng.uniform(0, 4)
        b.set(round(math.cos(a) * q), cut + 1 + round(h), round(math.sin(a) * q), b.rng.choice(("shroomlight", "orange_stained_glass", "lime_stained_glass")))
    carpet(b, dye, 4)


@grown("myconid", HOME)
def myconid(b: Build) -> None:
    """A mushroom that has got up and walks; a room is under its hat."""
    dye, f = begin(b), Form(b)
    skin = cap_of(b, dye)
    for s in (-1, 1):                      # legs and feet
        f.limb([(s * 2.6, 8, 0), (s * 3.6, 4, 1), (s * 3.2, 1, s * 1.4)], 1.7, 1.9), f.ball(s * 3.2, .6, s * 1.4 + 1.2, 2.2, 1.2, 3)
        f.limb([(s * 4.2, 12, 0), (s * 7.4, 10, 1), (s * 8, 6.5, 3.4)], 1.4, 1.1), f.ball(s * 8, 6, 3.6, 1.7)
    f.lathe(0, 0, 6, 16, lambda t: 5 - 1.4 * t)
    f.raise_([("mushroom_stem", 8), ("bone_block[axis=y]", 1)], (8,), "warped_planks")
    trunk = set(f.hollow)
    f.ball(0, 15, 0, 9, 6.4, 9, low=15)
    f.raise_(lambda x, y, z: STEM if y == f.n(15) else skin(x, y, z), (15,), STEM)
    f.hollow |= trunk
    y0, y1 = f.n(8), f.n(15)
    for y in range(1, y1 + 1):             # a ladder up its back
        if y > y0:
            b.set(f.n(2), y, f.n(-1), "ladder[facing=south]"), b.set(f.n(2), y, f.n(-1) - 1, STEM)
    zb = f.n(-5) - 1
    for y in range(1, y0 + 3):
        b.set(0, y, zb + 1, STEM), b.set(0, y, zb, "ladder[facing=north]") if y <= y0 + 1 else None
    b.set(0, y0 + 2, zb, STEM)
    for z in range(zb + 1, f.n(-2)):
        b.fill(0, y0 + 1, z, 0, y0 + 2, z, "air")
    b.set(0, y0 + 2, zb, "air"), b.set(0, y0, zb + 1, STEM)
    face = f.n(3.8)
    for s in (-1, 1):                      # it looks at you
        for x, y in ((s * f.n(1.8), f.n(12.4)), (s * f.n(1.8), f.n(12.4) + 1)):
            for z in range(face + 2, 0, -1):
                if B.is_full(b.get(x, y, z).name):
                    b.set(x, y, z, "black_concrete" if y == f.n(12.4) else GLOW)
                    break
    for x in range(-f.n(1), f.n(1) + 1):
        for z in range(face + 2, 0, -1):
            if B.is_full(b.get(x, f.n(10.4), z).name):
                b.set(x, f.n(10.4), z, "brown_terracotta")
                break
    carpet(b, dye, 5)
