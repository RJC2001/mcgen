"""Eight more things for every style that is not of this world: the same needs, met by eight sorts of beings."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

from . import blocks as B
from .build import Build
from .growth import Form, grown, patches
from .i18n import KIND_NAMES
from .kinds import ORDER
from .parts import surroundings
from .places import CAVES, LAND, NETHER
from .shapes import dress


@dataclass(frozen=True)
class Folk:
    """How a sort of beings builds."""
    biomes: tuple
    dress: dict
    skins: tuple                       # patterns, one of which is chosen
    cord: object                       # what cords, legs and horns are of
    glow: str
    glass: str
    pod: Callable                      # adds a dwelling to a form: (form, x, y, z, r)
    spire: tuple                       # of a tower: radius(t), lobes, their depth, twist
    soil: list = field(default_factory=list)
    plants: tuple = ()
    top: Callable | None = None        # what sits on a pod or a tower: (form, x, y, z, r)
    wares: tuple = ("barrel[facing=up,open=false]",)


def _lens(f: Form, x, y, z, r) -> None:
    f.ball(x, y + r * .3, z, r, r * .62, r), f.ball(x, y + r * .75, z, r * .62, r * .5, r * .62), f.lathe(x, z, y, y + r * .5, lambda t: r * .8)


def _hive(f: Form, x, y, z, r) -> None:
    f.lathe(x, z, y, y + r * 1.5, lambda t: r * 1.02 * (1 - t ** 2.6) ** .6 + .2, 6, .06)


def _sac(f: Form, x, y, z, r) -> None:
    f.ball(x, y + r * .5, z, r * .96, r * .84, r * .96), f.ball(x + r * .4, y + r * .8, z - r * .3, r * .56, r * .62, r * .56), f.ball(x - r * .5, y + r * .3, z + r * .3, r * .6)


def _twisted(f: Form, x, y, z, r) -> None:
    f.lathe(x, z, y, y + r * 1.8, lambda t: r * (1 - .7 * t ** 2) * .96, 3, .2, 2.6)


def _stem(f: Form, x, y, z, r) -> None:
    f.lathe(x, z, y, y + r * 1.1, lambda t: r * (.8 - .14 * math.sin(t * 3)))


def _gem(f: Form, x, y, z, r) -> None:
    f.lathe(x, z, y, y + r * 1.7, lambda t: r * (.76 + .5 * t if t < .4 else .96 * (1 - (t - .4) / .6) + .06), 6, .05)


def _askew(f: Form, x, y, z, r) -> None:
    f.turned(x, y + r * .62, z, r * .78, f.b.rng.uniform(-.5, .5), f.b.rng.uniform(-.22, .22), f.b.rng.uniform(-.25, .25))


def _crag(f: Form, x, y, z, r) -> None:
    f.ball(x, y + r * .3, z, r * 1.02, r * 1.1, r * 1.02, power=1.5), f.ball(x + r * .3, y + r * .5, z - r * .3, r * .6, r * 1.1, r * .6, power=1.3)


def _dish(f: Form, x, y, z, r) -> None:
    f.vein([(x, y - 1, z), (x, y + 1.6, z), (x + .6, y + 3, z)], f.folk.cord, 0), f.b.set(f.n(x + .6), f.n(y + 3) + 1, f.n(z), f.folk.glow)


def _horns(f: Form, x, y, z, r) -> None:
    for s in (-1, 1):
        f.vein([(x + s * r * .4, y - 1.4, z), (x + s * r * .7, y + 1, z), (x + s * r * .4, y + 2.6, z)], f.folk.cord, .5, .2)


def _cap(f: Form, x, y, z, r) -> None:
    b, q = f.b, max(2.6, r * 1.42)
    dye = b.rng.choice(("red", "red", "brown")) if b.style.key not in ("warped_forest", "crimson_forest") else "warped" if b.style.key == "warped_forest" else "crimson"
    from .spores import cap_of
    skin, low = cap_of(b, dye), f.n(y - r * .3)
    f.ball(x, y - r * .3, z, q, q * .66, q, low=y - r * .3)
    inside = {p for p in f.body if math.hypot(p[0] - f.n(x), p[2] - f.n(z)) <= f.n(r * .8) and p[1] < f.n(y) + 1}
    f.body -= inside
    f.solid(lambda px, py, pz: ("mushroom_stem" if b.chance(.93) else "shroomlight") if py == low else skin(px, py, pz))


def _thorn(f: Form, x, y, z, r) -> None:
    f.lathe(x, z, y - 1, y + 3.6, lambda t: r * .3 * (1 - t) + .1), f.solid(f.folk.cord)


def _float(f: Form, x, y, z, r) -> None:
    f.lathe(x, z, y + 1, y + 4.6, lambda t: 1.1 * min(t * 2, (1 - t) * 2), 0), f.solid([(f.folk.glow, 1), (f.b.style.dye + "_stained_glass", 3)])


def _puff(f: Form, x, y, z, r) -> None:
    from .sorcery import cloud
    cloud(f.b, x * f.k, (y + 1) * f.k, z * f.k, max(1.4, r * .5 * f.k))


_NIGHT = ("deep_dark", "pale_garden", "dark_forest", "swamp", "mangrove", "mountains", "beach", "end", "soul_valley", "snowy", "taiga", "basalt", "plains", "dripstone")
FOLK = {
    "alien": Folk((*(b for b in LAND if b != "mangrove"), "end", "deep_dark"), dict(floor="warped", post="warped", glass="lime_stained_glass", dye="lime", dye2="black", base="polished_deepslate", stone="polished_deepslate", light="end_rod"),
                  ([("polished_deepslate", 5), ("deepslate_tiles", 2)], [("waxed_oxidized_copper", 5), ("dark_prismarine", 1)], [("purpur_block", 5), ("obsidian", 1)], [("light_gray_concrete", 5), ("iron_block", 1)]),
                  [("polished_deepslate", 3), ("gray_concrete", 1)], "verdant_froglight[axis=y]", "lime_stained_glass", _lens, (lambda t: 3.4 + 1.4 * math.cos(t * 6.28), 0, 0, 0),
                  [("blackstone", 2), ("tuff", 2)], (), _dish, ("sponge", "slime_block", "sniffer_egg[hatch=0]", "amethyst_block")),
    "swarm": Folk(("savanna", "desert", "badlands", "jungle", "plains", "forest", "dark_forest", "mangrove", "end", "dripstone", "lush_caves", "nether_wastes", "crimson_forest", "mushroom", "birch_forest"),
                  dict(floor="acacia", post="acacia", glass="orange_stained_glass", dye="yellow", dye2="orange", base="mud_bricks", stone="mud_bricks", light="lantern"),
                  ([("honeycomb_block", 5), ("yellow_terracotta", 2), ("orange_terracotta", 1)], [("packed_mud", 5), ("mud_bricks", 1), ("brown_terracotta", 2)], [("light_gray_wool", 3), ("white_wool", 2), ("light_gray_terracotta", 2)]),
                  [("polished_blackstone", 3), ("black_terracotta", 1)], "ochre_froglight[axis=y]", "orange_stained_glass", _hive, (lambda t: 5 * (1 - t) ** .5 + 1.6, 7, .14, 1.2),
                  [("packed_mud", 3), ("coarse_dirt", 1)], (), _horns, ("honeycomb_block", "hay_block[axis=y]", "melon", "sniffer_egg[hatch=1]")),
    "living": Folk(("nether_wastes", "crimson_forest", "soul_valley", "basalt", "badlands", "swamp", "dark_forest", "pale_garden", "mushroom", "deep_dark", "mangrove", "end", "plains", "mountains"),
                   dict(floor="crimson", post="crimson", glass="red_stained_glass", dye="red", dye2="pink", base="red_nether_bricks", stone="red_nether_bricks", light="lantern"),
                   ([("nether_wart_block", 4), ("red_terracotta", 3), ("pink_terracotta", 3)], [("pink_terracotta", 5), ("white_terracotta", 2), ("pink_wool", 1)], [("red_terracotta", 4), ("nether_wart_block", 2), ("red_concrete", 1)]),
                   "bone_block[axis=y]", "shroomlight", "pink_stained_glass", _sac, (lambda t: 3.9 + .9 * math.sin(t * 16), 0, 0, 0),
                   [("nether_wart_block", 3), ("red_terracotta", 2)], (), _horns, ("bone_block[axis=x]", "nether_wart_block", "pink_wool", "red_wool")),
    "whispers": Folk(_NIGHT, dict(floor="warped", post="warped", glass="cyan_stained_glass", dye="cyan", dye2="black", base="polished_blackstone_bricks", stone="deepslate_tiles", light="soul_lantern"),
                     ([("obsidian", 3), ("blackstone", 3), ("crying_obsidian", 1)], [("deepslate_tiles", 4), ("cracked_deepslate_tiles", 1), ("polished_blackstone_bricks", 2)], [("dark_prismarine", 4), ("prismarine_bricks", 1), ("warped_wart_block", 1)]),
                     [("dark_prismarine", 3), ("warped_wart_block", 1)], "sea_lantern", "cyan_stained_glass", _twisted, (lambda t: 3.6 + 1.8 * t, 3, .24, 4.4),
                     [("sculk", 5), ("blackstone", 1)], (), _thorn, ("sculk", "crying_obsidian", "bone_block[axis=y]", "chiseled_polished_blackstone")),
    "spores": Folk(("mushroom", "dark_forest", "swamp", "mangrove", "jungle", "forest", "taiga", "pale_garden", "lush_caves", "crimson_forest", "warped_forest", "plains", "birch_forest"),
                   dict(floor="warped", post="warped", glass="orange_stained_glass", dye="red", dye2="white", base="mossy_cobblestone", stone="mossy_cobblestone", light="lantern"),
                   ([("mushroom_stem", 6), ("bone_block[axis=y]", 1)], [("mushroom_stem", 4), ("white_terracotta", 1)]), "mushroom_stem", "shroomlight", "orange_stained_glass", _stem, (lambda t: 3.8 - .8 * math.sin(t * 3), 0, 0, 0),
                   [("mycelium", 1)], ("red_mushroom", "brown_mushroom"), _cap, ("red_mushroom_block", "brown_mushroom_block", "hay_block[axis=y]", "pumpkin")),
    "arcane": Folk((*LAND, "end", "lush_caves", "warped_forest"), dict(floor="dark_oak", post="dark_oak", glass="purple_stained_glass_pane", dye="purple", dye2="yellow", base="polished_blackstone_bricks", stone="deepslate_tiles", light="soul_lantern"),
                   ([("calcite", 4), ("diorite", 1), ("purpur_block", 1)], [("purpur_block", 4), ("amethyst_block", 2)], [("deepslate_tiles", 4), ("amethyst_block", 1), ("crying_obsidian", .6)]),
                   [("amethyst_block", 3), ("purpur_block", 2)], "sea_lantern", "purple_stained_glass", _gem, (lambda t: 4.4 - 1.8 * math.sin(t * 3), 4, .1, 3),
                   [], (), _float, ("bookshelf", "amethyst_block", "gold_block", "lapis_block")),
    "dreams": Folk(("plains", "forest", "birch_forest", "cherry", "mushroom", "snowy", "pale_garden", "savanna", "taiga", "beach", "end", "mountains", "jungle"),
                   dict(floor="cherry", post="birch", glass="light_blue_stained_glass_pane", dye="light_blue", dye2="pink", base="diorite", stone="diorite", light="lantern"),
                   ([("white_terracotta", 4), ("pink_terracotta", 1)], [("light_blue_wool", 3), ("white_wool", 3)], [("pink_wool", 3), ("white_concrete", 3)], [("yellow_wool", 2), ("white_wool", 4)]),
                   [("white_wool", 3), ("pink_wool", 1)], "pearlescent_froglight[axis=y]", "light_blue_stained_glass", _askew, (lambda t: 4.2 + .8 * math.sin(t * 9), 4, .12, -2.4),
                   [], (), _puff, ("white_wool", "pink_wool", "jukebox[has_record=false]", "cake[bites=0]")),
    "elements": Folk((*LAND, *NETHER, *CAVES, "end"), {}, (), "", "", "", _crag, (lambda t: 4.8 - 1.6 * t, 5, .16, 1.8)),
}
_ELEMENT = {                               # what an element is of: skin, cords, light, glass, ground, wood, stone, two dyes
    "fire": ([("red_concrete", 2), ("orange_concrete", 3), ("magma_block", 1), ("orange_terracotta", 2)], [("orange_concrete", 2), ("yellow_concrete", 1)], "shroomlight", "orange_stained_glass", [("magma_block", 1), ("blackstone", 3)], "crimson", "polished_blackstone_bricks", "orange", "red"),
    "ice": ([("packed_ice", 5), ("blue_ice", 2), ("snow_block", 1)], [("blue_ice", 2), ("packed_ice", 1)], "sea_lantern", "light_blue_stained_glass", [("packed_ice", 2), ("snow_block", 3)], "birch", "polished_diorite", "light_blue", "white"),
    "water": ([("prismarine_bricks", 4), ("dark_prismarine", 2), ("prismarine", 2)], [("light_blue_concrete", 2), ("blue_stained_glass", 1), ("cyan_concrete", 1)], "sea_lantern", "light_blue_stained_glass", [("prismarine", 2), ("clay", 1)], "warped", "prismarine_bricks", "cyan", "light_blue"),
    "stone": ([("stone", 5), ("andesite", 2), ("tuff", 1)], [("polished_basalt[axis=y]", 3), ("waxed_copper_block", 1)], "ochre_froglight[axis=y]", "yellow_stained_glass", [("andesite", 2), ("gravel", 1)], "spruce", "stone_bricks", "yellow", "gray"),
}


def begin(b: Build, era: str) -> tuple:
    """The form, how its beings build, and the skin of this one."""
    folk = FOLK[era]
    if era == "elements":
        st = b.style
        what = "fire" if st.hot or st.family in ("desert", "badlands", "savanna") else "ice" if st.cold or st.family == "snowy" else "water" if st.family in ("beach", "swamp", "mangrove", "jungle") else "stone"
        skin, cord, glow, glass, soil, wood, stone, dye, dye2 = _ELEMENT[what]
        folk = Folk(folk.biomes, dict(floor=wood, post=wood, glass=glass, dye=dye, dye2=dye2, base=stone, stone=stone, light="lantern"), (skin,), cord, glow, glass, folk.pod, folk.spire, soil, (), _thorn, ("raw_copper_block", "raw_iron_block", "coal_block"))
    changes = dict(folk.dress)
    if b.style.hot and changes["floor"] not in ("crimson", "warped"):
        changes["floor"] = changes["post"] = "crimson"
    changes |= dict(roof=changes["base"], trim=changes["base"], accent=changes["base"], flat=False)
    dress(b, **changes)
    f = Form(b)
    f.folk = folk
    skin = b.rng.choice(folk.skins)
    return f, folk, skin


def end(b: Build, folk: Folk) -> None:
    surroundings(b, 2, lamps=0)
    if folk.soil:
        plants = folk.plants if not b.style.hot else ("crimson_fungus", "warped_fungus") if folk.plants else ()
        patches(b, folk.soil if not (b.style.hot and folk.plants) else b.style.ground, .4, plants)


def _lit(f: Form, folk: Folk, share: float = .05) -> None:
    f.panes(folk.glass, 4), f.spots(share, folk.glow, lambda x, y, z: y > 2)


def _crown(f: Form, folk: Folk, x, z, r) -> None:
    """Puts on a dwelling what belongs on top."""
    ys = [p[1] for p in f.b.cells if p[0] == f.n(x) and p[2] == f.n(z) and f.b.cells[p] != B.AIR]
    if folk.top and ys:
        folk.top(f, x, max(ys) / f.k + .6, z, r)


def home(b: Build, era: str) -> None:
    """A dwelling with a larger room and smaller ones that have grown on it."""
    f, folk, skin = begin(b, era)
    pods = [(0, 0, 6.4), (7.4, -2.6, 4), (-6.8, 2.4, 3.8), (-3, -7.6, 3.6)][:b.pick(2, 3, 4)]
    for x, z, r in pods:
        folk.pod(f, x, 0, z, r)
        f.limb([(0, 1.4, 0), (x, 1.4, z)], 1.9)                # so that one can walk between them
    f.raise_(skin, (0,), None)
    _lit(f, folk)
    f.door(0, 1, frame=folk.cord)
    for x, z, r in pods:
        _crown(f, folk, x, z, r)
    end(b, folk)


def hall(b: Build, era: str) -> None:
    """A long hall in which many can gather."""
    f, folk, skin = begin(b, era)
    pods = [(0, 6.4, 5.6), (0, 0, 7), (0, -6.8, 5.8)]
    for x, z, r in pods:
        folk.pod(f, x, 0, z, r)
    f.box(-1.4, 0, -6, 1.4, 4, 7)
    f.raise_(skin, (0,), None)
    _lit(f, folk)
    f.door(0, 4, frame=folk.cord, h=4 if b.size != "small" else 3)
    for s in (-1, 1):                      # it is held from outside
        for z in (-6, 0, 6):
            f.vein([(s * 6, 6, z), (s * 9, 6.4, z), (s * 10.4, 3, z), (s * 10, 0, z)], folk.cord, .5, .4)
    b.chest(0, 1, f.n(-7), "south", "simple_dungeon"), b.set(-1, 1, f.n(-7), B.full(b.style.base)), b.set(1, 1, f.n(-7), B.full(b.style.base)), b.set(-1, 2, f.n(-7), folk.glow), b.set(1, 2, f.n(-7), folk.glow)
    for x, z, r in pods:
        _crown(f, folk, x, z, r * .7)
    end(b, folk)


def works(b: Build, era: str) -> None:
    """A workshop: something is brewing in tall vessels, and cords lead it inside."""
    f, folk, skin = begin(b, era)
    folk.pod(f, 0, 0, -2, 6.2)
    f.raise_(skin, (0,), None)
    _lit(f, folk)
    hollow, shell, levels = f.hollow, f.shell, f.levels
    f.door(0, 0, frame=folk.cord)
    entry = b.entry
    vats = [(-8, 3, 7), (8, 2, 9), (-6.6, -8, 10), (7, -8, 7)][:b.pick(2, 3, 4)]
    for x, z, h in vats:
        f.lathe(x, z, 0, h, lambda t: 2.5 - .7 * math.cos(t * 6.28))
        f.raise_(lambda px, py, pz, h=h: b.mix(folk.cord) if py < 1 or py >= f.n(h) else folk.glass, ())
        for p in sorted(f.hollow):
            b.set(*p, folk.glow if b.chance(.2) else b.style.dye + "_stained_glass" if p[1] < f.n(h * .75) else "air")
        f.vein([(x, h, z), (x * .8, h + 2, z * .8 - .4), (x * .5, 7, z * .5 - 1), (x * .36, 5, z * .36 - 1.6)], folk.cord, .5, keep=True)
    f.hollow, f.shell, f.levels, b.entry = hollow, shell, levels, entry
    _crown(f, folk, 0, -2, 4.6)
    end(b, folk)


def tower(b: Build, era: str) -> None:
    """A tower with a chamber at the top that is wider than its shaft."""
    f, folk, skin = begin(b, era)
    r, lobes, deep, twist = folk.spire
    f.lathe(0, 0, 0, 18, r, lobes, deep, twist)
    folk.pod(f, 0, 16, 0, 5.6)
    f.raise_(skin, (0, 6, 11.4, 17), None, (0, 0))
    _lit(f, folk, .04)
    f.door(0, 1, frame=folk.cord)
    for i in range(b.pick(4, 5, 6)):       # roots
        a = i * 6.283 / b.pick(4, 5, 6) + .5
        x, z = math.cos(a), math.sin(a)
        if z < 0 or abs(x) > .5:
            f.vein([(x * 3.6, 5, z * 3.6), (x * 6.4, 3, z * 6.4), (x * 8, 0, z * 8)], folk.cord, .7, .3)
    _crown(f, folk, 0, 0, 5)
    end(b, folk)


def gate(b: Build, era: str) -> None:
    """Two spires that lean together over the way."""
    f, folk, skin = begin(b, era)
    r, lobes, deep, twist = folk.spire
    for s in (-1, 1):
        f.lathe(s * 8, 0, 0, 14, lambda t: r(t) * .84, lobes, deep, twist * s, lambda t, s=s: (-s * 1.6 * t * t, 0))
        f.raise_(skin, (0, 7), None, (s * 8, 0))
        _lit(f, folk)
        x = f.n(s * 8) - s * f.n(4.6)      # a way in from under the arch
        for i in range(f.n(4.6) + 2):
            px = f.n(s * 8) - s * i
            if (px, 1, 1) in f.shell or (px, 2, 1) in f.shell:
                b.fill(px, 1, 1, px, 2, 1, "air"), b.set(px, 0, 1, B.full(b.style.floor))
        folk.pod(f, s * 6.4, 13, 0, 3.6)
        f.solid(skin)
        _crown(f, folk, s * 6.4, 0, 3.4)
    f.vein([(-6, 10, 0), (-3, 12.6, 0), (3, 12.6, 0), (6, 10, 0)], skin, 1.5), f.vein([(-5, 9, 1), (-2.4, 10.6, 1.4), (2.4, 10.6, 1.4), (5, 9, 1)], folk.cord, .5)
    f.orb(0, 12.4, 1.4, 1.5, b.style.dye + "_stained_glass", folk.glow), b.set(0, f.n(12.4), f.n(1.4) + max(1, f.n(1.5)), folk.glow)
    w, d = f.n(3), f.n(6)
    for x in range(-w, w + 1):
        for z in range(-d, d + 1):
            if b.empty(x, 1, z) and (x, 0, z) not in f.shell:
                b.set(x, 0, z, B.full(b.style.base) if abs(x) < w else folk.glow if z % 4 == 0 else B.full(b.style.floor))
    b.entry = (0, d + 1)
    end(b, folk)


def bridge(b: Build, era: str) -> None:
    """A walk that arches like the back of an animal, from one lookout to the other."""
    f, folk, skin = begin(b, era)
    n, h = f.n(11), f.n(5.4)
    level = lambda z: round(h * (1 - (z / (n + 1)) ** 2) ** .8)  # noqa: E731
    for z in range(-n, n + 1):
        y = max(1, level(z))
        for x in range(-2, 3):
            b.set(x, y, z, b.mix(skin) if abs(x) == 2 else B.full(b.style.floor))
            if y > 1 and abs(x) < 2:
                b.set(x, y - 1, z, b.mix(skin))
            for q in range(1, 4):
                b.set(x, y + q, z, "air", keep=True) if abs(x) < 2 else None
        for s in (-1, 1):
            b.set(s * 2, y + 1, z, b.fence() if z % 3 else b.mix(folk.cord))
        nxt = max(1, level(z + 1)) if z < n else y
        for x in range(-1, 2):             # steps
            if z < n and nxt != y:
                up, way, zz = (nxt, "south", z) if nxt > y else (y, "north", z + 1)
                b.set(x, up, zz, b.stair(b.style.base, way))
    for x in range(-1, 2):
        b.set(x, 1, n + 1, b.stair(b.style.base, "north")), b.set(x, 1, -n - 1, b.stair(b.style.base, "south"))
    for s in (-1, 1):                      # legs, and what every people puts over the way
        if era not in ("arcane", "dreams"):
            for z in (-9, -4.6, 4.6, 9):
                f.vein([(s * 3, 3, z * .9), (s * 6, 4, z), (s * 7, 0, z)], folk.cord, .7, .4)
        for z in (-6.4, 0, 6.4):
            top = level(z * f.k) / f.k
            if era in ("living", "swarm"):                     # ribs that meet
                f.vein([(s * 2.6, top - .6, z), (s * 5, top + 4, z), (s * 3.4, top + 7.4, z), (0, top + 8.4, z)], folk.cord, .5, .4), b.set(0, f.n(top + 8.4) - 1, f.n(z), folk.glow)
            elif era == "whispers":        # arms that sway
                f.feeler(s * 5, z, 0 if s > 0 else 3.14, 3, 8 + 3 * math.cos(z), folk.cord, .9, 1.8 * s if z else -1.8 * s, folk.glow)
            elif era == "spores" and z:    # mushrooms on both sides
                f.lathe(s * 6.4, z * 1.2, 0, 7 + 1.4 * math.sin(z * s), lambda t: 1.3 - .3 * t), f.solid("mushroom_stem"), _crown(f, folk, s * 6.4, z * 1.2, 1.9)
    if era in ("alien", "elements"):       # masts that carry the deck
        for z in (-5.6, 5.6):
            for s in (-1, 1):
                f.vein([(s * 6, 0, z), (s * 5, 8, z), (s * 3, 16, z)], folk.cord, .9, .5), b.set(f.n(s * 3), f.n(16) + 1, f.n(z), folk.glow)
                for q in (z - 4.6, z + 4.6):
                    f.vein([(s * 3, 15, z), (s * 2.6, 9 + level(q * f.k) / f.k * .3, (z + q) / 2), (s * 2, level(q * f.k) / f.k + 1, q)], b.style.dye + "_concrete", 0, keep=True)
            f.vein([(-3.4, 13.6, z), (0, 15, z), (3.4, 13.6, z)], folk.cord, .4)
    elif era in ("arcane", "dreams"):      # hoops through which one walks
        for i, z in enumerate((-8, -2.8, 2.8, 8)):
            top = level(z * f.k) / f.k
            f.hoop(0, top + 2, z, 4.6 if i % 2 else 5.4, folk.cord if i % 2 else [(b.style.dye + "_stained_glass", 2), (folk.glow, 1)], "z", 0, .4 if i % 2 else 0)
            for x in (-1, 0, 1):           # but not over the deck
                y = max(1, level(f.n(z)))
                b.fill(x, y + 1, f.n(z), x, y + 3, f.n(z), "air")
        for x, y, z in ((-7, 6, 6), (7, 9, 1), (-6.6, 11, -5), (6, 4, -8)):
            folk.top(f, x, y - 3, z, 3)
    b.entry = (0, n + 2)
    end(b, folk)


def fair(b: Build, era: str) -> None:
    """Stalls that have sprouted in a ring; each has something else to offer."""
    f, folk, skin = begin(b, era)
    many = b.pick(4, 5, 7)
    r = 7.6
    b.disc(0, 0, f.n(4), 0, 0, B.full(b.style.base)), b.disc(0, 0, 1, 1, 1, folk.cord), b.set(0, 1, 0, folk.glow)
    f.vein([(0, 1, 0), (.6, 4, 0), (-.4, 7, .3)], folk.cord, .6, .3), b.set(f.n(-.4), f.n(7) + 1, 0, folk.glow)
    for i in range(many):
        a = 1.5708 + (i + .5) * 6.283 / many
        x, z = math.cos(a) * r, math.sin(a) * r
        gx, gz = f.n(x), f.n(z)
        q = b.pick(2, 2, 3)
        dye = b.rng.choice((b.style.dye, b.style.dye2))
        b.fill(gx - q, 0, gz - q, gx + q, 0, gz + q, B.full(b.style.floor)), b.fill(gx - q, 1, gz - q, gx + q, 4, gz + q, "air")
        back = 1 if z > 0 else -1          # the stall opens to the middle
        for s in (-1, 1):
            f.vein([(x + s * 2.4, 0, z + back * 1.6), (x + s * 2.8, 3, z + back * 1.6), (x + s * 1.4, 5.4, z)], folk.cord, .4)
        for dx in range(-q - 1, q + 2):    # a roof like a petal
            for dz in range(-q - 1, q + 2):
                d = math.hypot(dx, dz) / (q + 1.2)
                if d <= 1:
                    b.set(gx + dx, max(4, f.n(4.4)) + round(1.6 * (1 - d * d)), gz + dz, b.mix(skin) if (dx + dz) % 3 else dye + "_wool")
        for dx in range(-q + 1, q):
            b.set(gx + dx, 1, gz - back * (q - 1), b.stair(b.style.floor, "north" if back > 0 else "south", "top"))
            if b.chance(.6):
                b.set(gx + dx, 2, gz - back * (q - 1), b.rng.choice(("candle[candles=2,lit=true,waterlogged=false]", "decorated_pot[facing=south]", "potted_red_mushroom", "potted_azalea_bush")))
        b.set(gx - q + 1, 1, gz + back * (q - 1), b.rng.choice(folk.wares)), b.barrel(gx + q - 1, 1, gz + back * (q - 1), "up", "village/village_plains_house")
        b.set(gx, max(4, f.n(4.4)) + 1, gz, folk.glow)
    b.entry = (0, f.n(9))
    end(b, folk)


def shrine(b: Build, era: str) -> None:
    """A place in the open where they gather around what they hold dear."""
    f, folk, skin = begin(b, era)
    r = f.n(9)
    b.disc(0, 0, r, 0, 0, [(B.full(b.style.base), 1)]), b.disc(0, 0, r - 1, 0, 0, skin, inner=r - 3)
    b.disc(0, 0, f.n(3.4), 1, 1, B.full(b.style.base)), b.disc(0, 0, f.n(2), 2, 2, B.full(b.style.floor))
    many = b.pick(5, 6, 8)
    for i in range(many):
        a = 1.5708 + (i + .5) * 6.283 / many
        x, z = math.cos(a), math.sin(a)
        if era in ("living", "whispers"):  # claws that close over it
            f.vein([(x * 9, 0, z * 9), (x * 11, 6, z * 11), (x * 9, 12, z * 9), (x * 4.6, 15, z * 4.6)], folk.cord, 1.1, .4)
            b.set(f.n(x * 4.6), f.n(15) - 1, f.n(z * 4.6), folk.glow)
        elif era in ("spores", "elements"):                        # a ring of toadstools or of standing stones
            f.lathe(x * 9, z * 9, 0, 5 + 3 * (i % 3), lambda t: 1.5 - .5 * t, 5, .12, 1), f.solid(folk.cord), _crown(f, folk, x * 9, z * 9, 2.2 if era == "spores" else 4)
        elif era in ("alien", "swarm"):    # horns that open to the sky
            f.vein([(x * 6, 0, z * 6), (x * 7, 5, z * 7), (x * 9.4, 10, z * 9.4), (x * 10, 15 - i % 2 * 3, z * 10)], folk.cord, 1, .3), f.orb(x * 10, 16 - i % 2 * 3, z * 10, .8, folk.glow)
        else:                              # steps of light that wind up
            for j in range(4):
                t = i + j * many
                q, y = 9 - t * .55 * 6 / many, 1.6 + t * 3.4 / many
                f.orb(math.cos(a + j * .3) * max(5, q), y, math.sin(a + j * .3) * max(5, q), 1, folk.cord if t % 2 else b.style.dye + "_stained_glass")
    f.orb(0, 7.6, 0, 2.8, [(b.style.dye + "_stained_glass", 3), (folk.glow, 1)], folk.glow)
    f.hoop(0, 7.6, 0, 4.4, skin, "y", .4)
    f.vein([(0, 2, 0), (.3, 4, 0), (0, 5.4, 0)], folk.cord, .5)
    if era in ("living", "swarm"):         # threads hold the ring
        for s in (-1, 1):
            f.vein([(s * 4.4, 7.6, 0), (s * 2, 8.6, 0), (0, 7.6, 0)], folk.cord)
    q = f.n(3.4)
    b.fill(-1, 1, q, 1, 1, q, "air")
    for x in (-1, 0, 1):
        b.set(x, 1, q, b.stair(b.style.base, "north"))
    b.chest(0, 2, f.n(2), "south", "simple_dungeon") if B.is_full(b.get(0, 1, f.n(2)).name) else None
    b.entry = (0, r + 1)
    end(b, folk)


MAKERS = {"home": home, "hall": hall, "works": works, "tower": tower, "gate": gate, "bridge": bridge, "fair": fair, "shrine": shrine}
NAMES = {                                  # in the order of MAKERS
    "alien": (("pod_cluster", "Skupisko kapsuł", "Pod cluster"), ("alien_council", "Sala obcej rady", "Alien council"), ("clone_lab", "Laboratorium klonów", "Clone laboratory"), ("alien_beacon", "Nadajnik obcych", "Alien beacon"),
              ("alien_gate", "Brama obcych", "Alien gate"), ("alien_bridge", "Grawitacyjna kładka", "Gravity walkway"), ("alien_bazaar", "Galaktyczny bazar", "Galactic bazaar"), ("alien_reliquary", "Relikt przybyszy", "Visitors' relic")),
    "swarm": (("larva_nest", "Gniazdo larw", "Larva nest"), ("swarm_hall", "Sala roju", "Hall of the swarm"), ("jelly_works", "Warzelnia mleczka", "Royal jelly works"), ("drone_tower", "Wieża trutni", "Drone tower"),
              ("swarm_gate", "Brama roju", "Gate of the swarm"), ("swarm_bridge", "Woskowy most", "Wax bridge"), ("nectar_fair", "Targ nektaru", "Nectar fair"), ("pheromone_shrine", "Kapliczka zapachów", "Shrine of scents")),
    "living": (("breathing_house", "Oddychający dom", "Breathing house"), ("living_hall", "Sala trzewi", "Hall of entrails"), ("gland_works", "Gruczoły", "Glands"), ("throat_tower", "Wieża gardzieli", "Throat tower"),
               ("bone_gate", "Kostna brama", "Bone gate"), ("sinew_bridge", "Most ze ścięgien", "Sinew bridge"), ("tissue_fair", "Targ narządów", "Organ market"), ("pulse_shrine", "Ołtarz pulsu", "Altar of the pulse")),
    "whispers": (("cultist_house", "Dom wyznawcy", "Cultist's house"), ("cult_hall", "Sala kultu", "Hall of the cult"), ("dream_distillery", "Destylarnia obłędu", "Madness distillery"), ("watcher_tower", "Wieża obserwatora", "Watcher's tower"),
                 ("whisper_gate", "Brama szeptów", "Gate of whispers"), ("tentacle_bridge", "Most z macek", "Tentacle bridge"), ("forbidden_fair", "Zakazany targ", "Forbidden fair"), ("whisper_altar", "Szepczący ołtarz", "Whispering altar")),
    "spores": (("toadstool_home", "Rodzina muchomorów", "Toadstool family"), ("spore_hall", "Sala pod kapeluszami", "Hall under the caps"), ("spore_brewery", "Warzelnia zarodników", "Spore brewery"), ("toadstool_tower", "Wieża muchomora", "Toadstool tower"),
               ("spore_gate", "Grzybowa brama", "Mushroom gate"), ("spore_bridge", "Most grzybni", "Mycelium bridge"), ("spore_fair", "Grzybowy targ", "Mushroom fair"), ("spore_shrine", "Czarci krąg", "Fairy ring")),
    "arcane": (("apprentice_house", "Dom ucznia maga", "Apprentice's house"), ("spell_hall", "Sala zaklęć", "Hall of spells"), ("elixir_works", "Pracownia eliksirów", "Elixir works"), ("star_tower", "Wieża gwiazd", "Star tower"),
               ("arcane_gate", "Brama z zaklęć", "Gate of spells"), ("arcane_bridge", "Most światła", "Bridge of light"), ("scroll_fair", "Targ zwojów", "Scroll fair"), ("mana_well", "Źródło many", "Mana spring")),
    "dreams": (("crooked_home", "Krzywy domek", "Crooked cottage"), ("lullaby_hall", "Sala kołysanek", "Lullaby hall"), ("dream_works", "Wytwórnia snów", "Dream works"), ("pillow_tower", "Wieża z poduszek", "Pillow tower"),
               ("dream_gate", "Brama snu", "Gate of sleep"), ("dream_bridge", "Most w chmury", "Bridge to the clouds"), ("wish_fair", "Targ marzeń", "Wish fair"), ("moon_shrine", "Lunatyczny krąg", "Sleepwalkers' ring")),
    "elements": (("element_home", "Dom żywiołaka", "Elemental's house"), ("element_hall", "Sala żywiołów", "Hall of elements"), ("element_works", "Kuźnia żywiołów", "Forge of elements"), ("element_tower", "Iglica żywiołów", "Spire of elements"),
                 ("element_gate", "Brama żywiołów", "Gate of elements"), ("element_bridge", "Most żywiołów", "Bridge of elements"), ("element_fair", "Targ esencji", "Essence fair"), ("element_shrine", "Krąg żywiołów", "Circle of elements")),
}


def _add(key: str, era: str, what: str) -> None:
    make = MAKERS[what]

    @grown(key, FOLK[era].biomes)
    def build(b: Build) -> None:
        make(b, era)
    build.__doc__ = make.__doc__


for _era, _names in NAMES.items():
    for _what, (_key, *_words) in zip(MAKERS, _names):
        ORDER[_era] = (*ORDER[_era], _key)
        KIND_NAMES[_key] = tuple(_words)
        _add(_key, _era, _what)
