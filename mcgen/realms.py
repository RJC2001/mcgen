"""Eight more buildings for every smaller style: the same trades, each in the shapes and stuffs of its people."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import blocks as B
from .build import Build
from .i18n import KIND_NAMES
from .kinds import ORDER, kind
from .kit import flag
from .parts import Room, battlement, dome, gable, hip, lamp_post, surroundings
from .places import LAND, NETHER
from .shapes import blob, column, dress, line, sign
from .works import sliding_bridge, sliding_gate, strong_door


@dataclass(frozen=True)
class Look:
    """How a people builds."""
    biomes: tuple
    wall: object = None                # a block or a pattern; None keeps what the biome gives
    base: str = ""                     # stone of the foot, of stairs and pillars
    roof: str = ""                     # what the roof is of: a wood or a stone with stairs
    trim: str = ""
    top: str = "hip"                   # the shape of the roof
    corner: object = None              # posts
    dress: dict = field(default_factory=dict)
    mark: str = ""                     # what stands on roofs and by the doors
    round: bool = False                # round houses instead of square ones


_ELF = ("plains", "forest", "birch_forest", "dark_forest", "cherry", "taiga", "jungle", "lush_caves", "mushroom")
_EAST = ("cherry", "jungle", "mountains", "birch_forest", "plains", "forest", "taiga", "snowy")
_NORTH = ("taiga", "snowy", "mountains", "plains", "forest", "birch_forest")
_CLOUD = [("white_wool", 5), ("snow_block", 2), ("white_concrete", 1)]

LOOKS = {
    "elves": Look(_ELF, [("birch_planks", 4), ("stripped_birch_log[axis=y]", 1)], "mossy_stone_bricks", "warped", "birch", "leaf", "stripped_birch_log[axis=y]",
                  dict(floor="birch", post="birch", glass="lime_stained_glass_pane", dye="green", dye2="white"), "leaf", True),
    "dwarves": Look(("mountains", "taiga", "snowy", "plains", "forest", "dripstone", "deep_dark", "basalt"), [("deepslate_bricks", 6), ("cracked_deepslate_bricks", 1), ("deepslate_tiles", 1)],
                    "polished_deepslate", "deepslate_tiles", "waxed_cut_copper", "keep", "polished_basalt[axis=y]", dict(floor="spruce", glass="orange_stained_glass_pane", dye="orange", dye2="gray"), "gold"),
    "clouds": Look((*LAND, "end"), [("smooth_quartz", 6), ("quartz_bricks", 2)], "quartz_block", "waxed_cut_copper", "quartz_block", "dome", "quartz_pillar[axis=y]",
                   dict(floor="birch", glass="light_blue_stained_glass_pane", dye="light_blue", dye2="white", light="lantern"), "crystal", True),
    "necropolis": Look(("dark_forest", "pale_garden", "swamp", "mountains", "snowy", "taiga", "plains", "soul_valley", "basalt", "deep_dark", "end"),
                       [("polished_blackstone_bricks", 6), ("cracked_polished_blackstone_bricks", 1), ("deepslate_bricks", 1)], "polished_blackstone_bricks", "deepslate_tiles", "polished_blackstone", "spire",
                       "bone_block[axis=y]", dict(floor="dark_oak", glass="purple_stained_glass_pane", light="soul_lantern", dye="purple", dye2="black"), "skull"),
    "inferno": Look((*NETHER, "badlands", "desert", "mountains", "savanna", "dripstone", "deep_dark"), [("red_nether_bricks", 5), ("nether_bricks", 2)], "nether_bricks", "red_nether_bricks",
                    "polished_blackstone_bricks", "horns", "polished_basalt[axis=y]", dict(floor="crimson", glass="red_stained_glass_pane", dye="red", dye2="black", light="lantern"), "horn"),
    "orcs": Look(("savanna", "badlands", "plains", "taiga", "swamp", "jungle", "mountains", "desert", "forest", "snowy", "crimson_forest"),
                 [("packed_mud", 4), ("mud_bricks", 2), ("stripped_dark_oak_log[axis=y]", 2)], "cobblestone", "dark_oak", "spruce", "hide", "dark_oak_log[axis=y]",
                 dict(floor="dark_oak", post="dark_oak", dye="red", dye2="brown", light="lantern"), "horn", True),
    "marsh": Look(("swamp", "mangrove", "jungle", "lush_caves", "dark_forest", "mushroom"), [("mud_bricks", 4), ("packed_mud", 3), ("mossy_cobblestone", 1)], "mossy_cobblestone", "bamboo", "mangrove", "thatch",
                  "mangrove_log[axis=y]", dict(floor="mangrove", post="mangrove", dye="green", dye2="lime"), "skull", True),
    "arabia": Look(("desert", "savanna", "badlands", "beach"), [("white_terracotta", 4), ("yellow_terracotta", 1), ("smooth_quartz", 2)], "quartz_block", "dark_prismarine", "quartz_block", "onion", "chiseled_quartz_block",
                   dict(floor="acacia", post="acacia", glass="cyan_stained_glass_pane", dye="cyan", dye2="orange", flat=False), "gold"),
    "orient": Look(_EAST, "white_terracotta", "stone_bricks", "dark_oak", "crimson", "pagoda", "stripped_mangrove_log[axis=y]",
                   dict(floor="cherry", post="mangrove", glass="white_stained_glass_pane", dye="red", dye2="white", flat=False), "lantern"),
    "viking": Look(_NORTH, [("spruce_planks", 4), ("stripped_spruce_log[axis=x]", 2)], "cobblestone", "dark_oak", "spruce", "steep", "spruce_log[axis=y]",
                   dict(floor="spruce", post="spruce", dye="blue", dye2="white", flat=False), "horn"),
    "pirate": Look(("beach", "jungle", "mangrove", "swamp", "savanna", "plains"), [("spruce_planks", 3), ("oak_planks", 2), ("stripped_oak_wood[axis=x]", 1)], "cobblestone", "dark_oak", "oak", "hull",
                   "stripped_dark_oak_log[axis=y]", dict(floor="oak", post="oak", dye="black", dye2="red", flat=False), "flag"),
    "west": Look(("badlands", "desert", "savanna", "plains"), [("stripped_oak_wood[axis=x]", 3), ("oak_planks", 3)], "bricks", "spruce", "dark_oak", "front", "stripped_spruce_log[axis=y]",
                 dict(floor="spruce", post="oak", dye="brown", dye2="yellow", flat=False), "flag"),
    "fairy": Look(("forest", "birch_forest", "cherry", "plains", "mushroom", "jungle", "lush_caves", "dark_forest"), [("pink_terracotta", 3), ("white_terracotta", 3), ("calcite", 1)], "diorite", "cherry", "cherry", "cap",
                  "stripped_cherry_log[axis=y]", dict(floor="cherry", post="cherry", glass="yellow_stained_glass_pane", dye="magenta", dye2="yellow"), "crystal", True),
    "gothic": Look(("dark_forest", "pale_garden", "swamp", "taiga", "mountains", "forest", "snowy", "soul_valley", "crimson_forest"), [("stone_bricks", 4), ("cracked_stone_bricks", 2), ("deepslate_bricks", 2)],
                   "deepslate_bricks", "deepslate_tiles", "polished_deepslate", "spire", "polished_deepslate", dict(floor="dark_oak", post="dark_oak", glass="red_stained_glass_pane", light="soul_lantern", dye="black", dye2="red"), "skull"),
    "steam": Look(LAND, [("bricks", 5), ("granite", 1)], "polished_andesite", "waxed_cut_copper", "waxed_oxidized_cut_copper", "barrel", "waxed_copper_block", dict(floor="dark_oak", post="dark_oak", dye="brown", dye2="orange", flat=False), "pipe"),
    "diesel": Look(LAND, [("light_gray_concrete", 4), ("polished_andesite", 1), ("gray_concrete", 1)], "polished_deepslate", "polished_deepslate", "smooth_stone", "saw", "polished_deepslate",
                   dict(floor="spruce", post="spruce", glass="gray_stained_glass_pane", dye="gray", dye2="yellow", flat=False), "pipe"),
    "cyber": Look((*LAND, "deep_dark", "end"), [("gray_concrete", 5), ("black_concrete", 2), ("cyan_terracotta", 1)], "polished_blackstone", "polished_blackstone", "purpur_block", "sign", "black_concrete",
                  dict(floor="warped", post="warped", glass="cyan_stained_glass_pane", dye="magenta", dye2="cyan", light="end_rod", flat=True), "neon"),
    "solar": Look(("plains", "forest", "birch_forest", "cherry", "taiga", "jungle", "savanna", "beach", "mangrove"), [("white_concrete", 4), ("birch_planks", 2), ("smooth_quartz", 1)], "quartz_block", "birch", "quartz_block", "garden",
                  "stripped_birch_log[axis=y]", dict(floor="birch", post="birch", glass="glass_pane", dye="lime", dye2="white", flat=True), "leaf", True),
    "wasteland": Look(tuple(b for b in LAND if b not in ("cherry", "mushroom", "beach")), [("waxed_weathered_copper", 3), ("waxed_exposed_copper", 2), ("light_gray_terracotta", 3), ("brown_terracotta", 2), ("gray_concrete", 2)],
                      "cobbled_deepslate", "waxed_weathered_cut_copper", "spruce", "junk", "stripped_spruce_log[axis=y]", dict(floor="spruce", post="spruce", glass="iron_bars", dye="orange", dye2="gray", flat=True), "skull"),
}


# ---------------------------------------------------------------------------
# pieces
# ---------------------------------------------------------------------------
def _begin(b: Build, era: str) -> Look:
    look = LOOKS[era]
    dress(b, base=look.base, stone=look.base, roof=look.roof, trim=look.trim, accent=look.base, wall=look.wall if isinstance(look.wall, str) else b.style.wall, **look.dress)
    return look


def _mark(b: Build, look: Look, x: int, y: int, z: int) -> None:
    """What the style puts on top of things."""
    put = lambda dy, block: b.set(x, y + dy, z, block)  # noqa: E731
    if look.mark == "leaf":
        put(0, "flowering_azalea_leaves")
    elif look.mark == "gold":
        put(0, "gold_block"), put(1, "lightning_rod[facing=up]")
    elif look.mark == "crystal":
        put(0, "amethyst_block"), put(1, "amethyst_cluster[facing=up]")
    elif look.mark == "skull":
        put(0, B.full(look.trim)), put(1, sign("skeleton_skull", rotation=8))
    elif look.mark == "horn":
        put(0, "bone_block[axis=y]"), put(1, "bone_block[axis=y]")
    elif look.mark == "lantern":
        put(0, b.fence()), b.lamp(x, y + 1, z)
    elif look.mark == "flag":
        flag(b, x, y, z, 3)
    elif look.mark == "pipe":
        put(0, "waxed_cut_copper"), put(1, "lightning_rod[facing=up]")
    elif look.mark == "neon":
        put(0, b.style.dye + "_stained_glass"), put(1, "sea_lantern")


def roof(b: Build, look: Look, x0: int, z0: int, x1: int, z1: int, y: int) -> int:
    """The roof of the style over a house whose walls end below ``y``."""
    rf, tr, cx, cz = look.roof, look.trim, (x0 + x1) // 2, (z0 + z1) // 2
    wide, shape, rng = min(x1 - x0, z1 - z0), look.top, b.rng
    lid = lambda block: b.fill(x0, y, z0, x1, y, z1, block)  # noqa: E731
    if shape == "leaf":                    # a crown of leaves
        lid(B.full(rf)), hip(b, x0, z0, x1, z1, y + 1, rf, tr)
        for _ in range(wide * 2):
            x, z = rng.randint(x0 - 1, x1 + 1), rng.randint(z0 - 1, z1 + 1)
            tops = [q for q in range(y, y + wide) if not b.empty(x, q, z)]
            if tops:
                blob(b, x, tops[-1] + 1, z, 1, .6, 1, [("azalea_leaves", 3), ("flowering_azalea_leaves", 1)], keep=True)
        return y + wide // 2 + 1
    if shape == "keep":
        lid(look.wall), battlement(b, x0, z0, x1, z1, y + 1, look.wall if isinstance(look.wall, list) else look.base)
        b.fill(x0 + 2, y + 1, z0 + 2, x1 - 2, y + 1, z1 - 2, B.full(rf))
        top = hip(b, x0 + 2, z0 + 2, x1 - 2, z1 - 2, y + 2, rf, tr, 0)
        return top
    if shape in ("dome", "onion"):
        lid(B.full(look.base)), b.ring(x0, z0, x1, z1, y + 1, y + 1, b.slab(look.base))
        r = wide / 2 - .6
        top = dome(b, (x0 + x1) / 2, (z0 + z1) / 2, r, y + 1, B.full(rf), 1.15 if shape == "onion" else .9)
        if shape == "onion":
            b.fill(cx, top + 1, cz, cx, top + 1, cz, B.full(rf))
            top += 1
        _mark(b, look, cx, top + 1, cz)
        for x in (x0, x1):
            for z in (z0, z1):
                b.set(x, y + 1, z, B.full(look.base)), b.set(x, y + 2, z, B.wall("andesite") if look.base == "quartz_block" else B.wall(look.base))
        return top + 1
    if shape in ("spire", "horns"):
        lid(B.full(look.base))
        top = hip(b, x0, z0, x1, z1, y + 1, rf, tr, 1, steep=shape == "spire" and wide < 11)
        for x in (x0 - 1, x1 + 1):
            for z in (z0 - 1, z1 + 1):
                if shape == "spire":
                    b.set(x, y, z, B.full(tr)), b.fill(x, y + 1, z, x, y + 2, z, B.wall(look.base))
                else:
                    b.fill(x, y, z, x, y + 2, z, "bone_block[axis=y]"), b.set(x + (1 if x < cx else -1), y + 3, z, "bone_block[axis=x]")
        return top
    if shape in ("hide", "thatch"):
        lid(B.full(look.dress["floor"]))
        stuff = [("brown_wool", 5), ("orange_terracotta", 1), ("brown_terracotta", 2)] if shape == "hide" else [("hay_block[axis=y]", 5), ("moss_block", 1)]
        r, high = wide / 2 + 1.4, round(wide * .75) + 1
        for i in range(high + 1):
            b.disc((x0 + x1) / 2, (z0 + z1) / 2, max(.2, r * (1 - i / (high + .6))), y + i, y + i, stuff)
        for dx, dz in ((-1, 0), (1, 0), (0, 1)):           # poles that stick out
            b.set(cx + dx, y + high + 1, cz + dz, b.fence(), keep=True), b.set(cx + dx, y + high, cz + dz, b.mix(stuff))
        return y + high + 1
    if shape == "pagoda":
        lid(B.full(look.dress["floor"]))
        h = y + 1
        a, c, e, f = x0, z0, x1, z1
        while min(e - a, f - c) >= 2:
            hip(b, a, c, e, f, h, rf, tr, 2, stop=max(1, min(e - a, f - c) - 1))
            for x, sx in ((a - 2, -1), (e + 2, 1)):        # the corners turn up
                for z in (c - 2, f + 2):
                    b.set(x, h, z, b.slab(tr)), b.set(x + sx * 0, h - 1, z, B.full(tr))
            a, c, e, f = a + 2, c + 2, e - 2, f - 2
            if min(e - a, f - c) < 1:
                break
            b.fill(a, h - 1, c, e, h + 2, f, look.wall if min(e - a, f - c) > 1 else B.full(tr))
            for x in (a, e):
                for z in (c, f):
                    b.fill(x, h, z, x, h + 2, z, look.corner)
            h += 3
        b.fill(cx, h - 1, cz, cx, h, cz, B.full(tr)), b.set(cx, h + 1, cz, "lightning_rod[facing=up]")
        return h + 1
    if shape in ("steep", "hull", "barrel", "front", "cap", "saw", "garden", "sign", "junk"):
        return _roof2(b, look, x0, z0, x1, z1, y, shape)
    return hip(b, x0, z0, x1, z1, y, rf, tr)


def _roof2(b: Build, look: Look, x0, z0, x1, z1, y, shape: str) -> int:
    rf, tr, cx, cz, rng, st = look.roof, look.trim, (x0 + x1) // 2, (z0 + z1) // 2, b.rng, b.style
    lid = lambda block: b.fill(x0, y, z0, x1, y, z1, block)  # noqa: E731
    if shape == "steep":
        lid(B.full(st.floor))
        top = gable(b, x0, z0, x1, z1, y + 1, rf, tr, look.wall, "z")
        for z, s in ((z0 - 1, -1), (z1 + 1, 1)):           # beasts at both ends of the ridge
            for i, block in enumerate((b.post("z", "spruce"), b.post("z", "spruce"))):
                b.set(cx, top + i, z + s * i, block)
            b.set(cx, top + 2, z + s, "bone_block[axis=y]")
            b.set(cx, top, z + s, b.post("z", "spruce"))
        return top + 2
    if shape == "hull":                    # a ship turned over
        lid(B.full(st.floor))
        half = (x1 - x0) / 2 + 1.3
        for z in range(z0 - 1, z1 + 2):
            taper = 1 - .5 * max(0, abs(z - (z0 + z1) / 2) / ((z1 - z0) / 2 + 1) - .55)
            for x in range(x0 - 1, x1 + 2):
                u = abs(x - (x0 + x1) / 2) / (half * taper)
                if u <= 1:
                    h = round((half * .85) * math.sqrt(1 - u * u))
                    for i in range(0, h + 1):
                        if i >= h - 1 or z in (z0 - 1, z1 + 1):
                            b.set(x, y + 1 + i, z, B.full(tr if z % 4 == 0 else rf))
                        else:
                            b.set(x, y + 1 + i, z, "air", keep=True)
        top = y + 2 + round(half * .85)
        for z in range(z0 - 1, z1 + 2):
            b.set(cx, top, z, b.slab(tr))
        return top
    if shape == "barrel":                  # half a drum with a chimney
        lid(B.full(look.base))
        r = (z1 - z0) / 2 + .6
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                h = round(math.sqrt(max(0, r * r - (z - (z0 + z1) / 2) ** 2)) * .8)
                for i in range(h + 1):
                    edge = x in (x0, x1)
                    b.set(x, y + 1 + i, z, (B.full(tr) if edge and i == h else "bricks" if edge else B.full(rf if x % 4 else tr)) if edge or i >= h - 1 else "air")
        top = y + 1 + round(r * .8)
        b.fill(x1 - 1, y + 1, z0 + 1, x1 - 1, top + 2, z0 + 1, "bricks"), b.set(x1 - 1, top + 3, z0 + 1, "campfire[lit=true,signal_fire=false]")
        return top + 3
    if shape == "front":                   # a false front
        lid(B.full(st.floor))
        top = gable(b, x0, z0, x1, z1 - 1, y + 1, rf, tr, look.wall, "z")
        high = max(3, (x1 - x0) // 3 + 1)
        b.fill(x0, y + 1, z1, x1, y + high, z1, look.wall)
        for x in range(x0, x1 + 1):
            b.set(x, y + high + 1, z1, b.slab(tr))
        b.fill(cx - 2, y + high + 1, z1, cx + 2, y + high + 1, z1, B.full(tr)), b.fill(cx - 2, y + high + 2, z1, cx + 2, y + high + 2, z1, b.slab(tr))
        return max(top, y + high + 2)
    if shape == "cap":                     # a toadstool
        r = max(x1 - x0, z1 - z0) / 2 + 2
        dye = rng.choice(("red", "red", "brown"))
        top = dome(b, (x0 + x1) / 2, (z0 + z1) / 2, r, y, f"{dye}_mushroom_block", .75, 1.3)
        b.disc((x0 + x1) / 2, (z0 + z1) / 2, r, y, y, "mushroom_stem")
        for (x, h, z), s in list(b.cells.items()):
            if s.name == dye + "_mushroom_block" and h > y and (x * 7 + z * 11 + h * 5) % 13 == 0:
                b.set(x, h, z, "white_wool")
        return top
    if shape == "saw":                     # sheds of glass and steel
        lid(B.full(look.base))
        for x in range(x0, x1 + 1):
            i = (x - x0) % 4
            for h in range(1, i + 1):
                for z in range(z0, z1 + 1):
                    block = "gray_stained_glass" if i == 3 and z0 < z < z1 else B.full(rf) if h == i or z in (z0, z1) else "air"
                    b.set(x, y + h, z, block)
        for z in (z0 + 1, z1 - 1):
            b.fill(x0, y + 1, z, x0, y + 5, z, "bricks"), b.set(x0, y + 6, z, "campfire[lit=true,signal_fire=false]")
        return y + 6
    if shape == "garden":                  # a meadow, a tree and mirrors for the sun
        lid(B.full(look.base)), b.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, "grass_block"), b.ring(x0, z0, x1, z1, y + 1, y + 1, "glass_pane")
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1):
                if x > cx + 1 and z % 2 == 0:
                    b.set(x, y + 1, z, "daylight_detector[inverted=false,power=0]")
                elif b.chance(.45):
                    b.set(x, y + 1, z, rng.choice(("short_grass", "cornflower", "oxeye_daisy", "allium")))
        b.fill(x0 + 2, y + 1, cz, x0 + 2, y + 3, cz, "birch_log[axis=y]"), blob(b, x0 + 2, y + 5, cz, 1.6, 1.4, 1.6, "birch_leaves", keep=True)
        return y + 6
    if shape == "sign":                    # masts and a screen that glows
        lid(B.full(look.base)), b.ring(x0, z0, x1, z1, y + 1, y + 1, b.slab(look.base))
        dye = rng.choice(("magenta", "cyan", "lime"))
        for x in range(x0 + 1, x1):
            for h in range(2, 6):
                b.set(x, y + h, z1 - 1, "black_concrete" if h in (2, 5) or x in (x0 + 1, x1 - 1) else "sea_lantern" if (x + h) % 2 else dye + "_stained_glass")
        for x in (x0 + 1, x1 - 1):
            b.set(x, y + 1, z1 - 1, "black_concrete")
        b.fill(x0 + 1, y + 1, z0 + 1, x0 + 1, y + 5, z0 + 1, "iron_bars"), b.set(x0 + 1, y + 6, z0 + 1, "end_rod[facing=up]")
        b.fill(x1 - 3, y + 1, z0 + 1, x1 - 1, y + 2, z0 + 2, "light_gray_concrete")
        return y + 6
    lid([(w, n) for w, n in look.wall])                    # junk: plates, tyres and a wind wheel
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if b.chance(.8):
                b.set(x, y + 1, z, b.slab(rng.choice((rf, "spruce", "cobbled_deepslate"))))
    b.fill(x0 + 1, y + 1, z0 + 1, x0 + 1, y + 5, z0 + 1, b.fence()), b.set(x0 + 1, y + 6, z0 + 1, "iron_block")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.set(x0 + 1 + dx, y + 6 + dy, z0 + 1, "iron_bars" if dy >= 0 else b.fence())
    b.fill(x1 - 1, y + 1, z1 - 1, x1 - 1, y + 2, z1 - 1, "black_concrete")
    return y + 7


def body(b: Build, look: Look, x0, z0, x1, z1, y0: int, high: int, door: bool = True, foot: bool = True) -> Room:
    """Walls of one storey with posts and windows; the floor is at ``y0``."""
    st, cx, cz = b.style, (x0 + x1) // 2, (z0 + z1) // 2
    b.fill(x0, y0, z0, x1, y0, z1, B.full(st.floor)), b.ring(x0, z0, x1, z1, y0, y0, B.full(look.base))
    b.fill(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y0 + high, z1 - 1, "air")
    b.ring(x0, z0, x1, z1, y0 + 1, y0 + high, look.wall)
    if foot:
        b.ring(x0, z0, x1, z1, y0 + 1, y0 + 1, B.full(look.base))
    cut = look.round and min(x1 - x0, z1 - z0) >= 6
    for x in (x0, x1):
        for z in (z0, z1):
            if cut:                        # corners cut off, so the house is round
                sx, sz = (1 if x == x0 else -1), (1 if z == z0 else -1)
                b.fill(x, y0 + 1, z, x, y0 + high, z, "air")
                for y in range(y0, y0 + high + 1):
                    b.drop(x, y, z)
                b.fill(x + sx, y0 + 1, z + sz, x + sx, y0 + high, z + sz, look.corner)
            else:
                b.fill(x, y0 + 1, z, x, y0 + high, z, look.corner)
    for x in range(x0 + 2, x1 - 1):
        for z in (z0, z1):
            if (x - cx) % 3 == 0 and (x != cx or z == z0 or not door) or (x1 - x0 < 8 and abs(x - cx) == 2):
                b.fill(x, y0 + 2, z, x, y0 + min(3, high - 1), z, st.glass)
    for z in range(z0 + 2, z1 - 1):
        for x in (x0, x1):
            if (z - cz) % 3 == 0:
                b.fill(x, y0 + 2, z, x, y0 + min(3, high - 1), z, st.glass)
    room = Room(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y0 + 1, high)
    if door:
        b.set(cx, y0 + 3, z1, B.full(look.trim)), b.door(cx, y0 + 1, z1)
        for i in range(y0):                # steps up to it
            b.fill(cx - 1, 0, z1 + 1 + i, cx + 1, y0 - 1 - i, z1 + 1 + i, B.full(look.base))
            for x in range(cx - 1, cx + 2):
                b.set(x, y0 - i, z1 + 1 + i, b.stair(look.base, "north"))
        b.entry = (cx, z1 + 1 + y0)
    return room


def _ladder(b: Build, x: int, z: int, y0: int, y1: int) -> None:
    for y in range(y0, y1 + 1):
        b.set(x, y, z, "ladder[facing=south]")
        if not B.is_full(b.get(x, y, z - 1).name):
            b.set(x, y, z - 1, B.full(b.style.floor))


# ---------------------------------------------------------------------------
# the eight
# ---------------------------------------------------------------------------
def dwelling(b: Build, era: str) -> None:
    """A house of one to three storeys with a lower wing."""
    look = _begin(b, era)
    w, d, floors = b.pick((8, 7, 1), (10, 9, 2), (12, 11, 2))
    y = 1
    b.fill(0, 0, 0, w, 0, d, B.full(look.base))
    for i in range(floors):
        body(b, look, 0, 0, w, d, y, 4, door=i == 0)
        if i:
            _ladder(b, w // 2 + 2, 1, 2, y)
        y += 5
    top = roof(b, look, 0, 0, w, d, y)
    if b.size != "small":                  # the wing
        x = w + 1
        b.fill(x, 0, 2, x + 5, 0, d - 1, B.full(look.base))
        body(b, look, x - 1, 1, x + 5, d - 1, 1, 3, door=False)
        b.fill(w, 2, d // 2, w, 3, d // 2, "air"), b.fill(w, 1, 2, w, 1, d - 2, B.full(look.base))
        b.fill(x - 1, 5, 1, x + 5, 5, d - 1, B.full(look.trim), keep=True)
        for i in range(x, x + 6):
            for z in range(1, d):
                if b.empty(i, 6, z):
                    b.set(i, 6, z, b.slab(look.roof))
    b.top = top
    surroundings(b, 2, trees=1)


def great_hall(b: Build, era: str) -> None:
    """A long hall behind pillars, with a strong room at its end."""
    look = _begin(b, era)
    w, d, h = b.pick((10, 13, 6), (12, 18, 7), (16, 22, 8))
    cx = w // 2
    b.fill(-1, 0, -1, w + 1, 1, d + 4, B.full(look.base))
    body(b, look, 0, 0, w, d, 2, h)
    b.fill(cx, 5, d, cx, 5, d, b.style.glass)
    for z in range(3, d - 1, 4):           # two rows of pillars
        for x in (2, w - 2):
            b.fill(x, 3, z, x, 2 + h, z, look.corner)
    for x in range(0, w + 1, 4):           # the porch
        b.fill(x, 2, d + 3, x, 2 + h, d + 3, look.corner)
    b.fill(0, 3 + h, d + 1, w, 3 + h, d + 3, B.full(look.trim))
    b.fill(0, 2, d + 1, w, 2, d + 3, B.full(look.base)), b.fill(cx - 1, 3, d + 1, cx + 1, 5, d + 3, "air")
    for i, y in enumerate((2, 1)):
        for x in range(cx - 1, cx + 2):
            b.set(x, y, d + 4 + i, b.stair(look.base, "north"))
            b.fill(x, 0, d + 4 + i, x, y - 1, d + 4 + i, B.full(look.base)), b.fill(x, y + 1, d + 4 + i, x, y + 3, d + 4 + i, "air")
    b.entry = (cx, d + 6)
    b.fill(1, 3, 4, w - 1, 2 + h, 4, look.wall)            # the strong room and its iron door
    strong_door(b, cx, 3, 4, B.full(look.base))
    b.chest(2, 3, 1, "south", "simple_dungeon"), b.chest(w - 2, 3, 1, "south", "stronghold_corridor"), b.set(cx, 3, 1, "gold_block"), b.lamp(cx, 4, 1)
    roof(b, look, 0, 0, w, d, 3 + h)
    for x in (0, w):
        b.lamp(x, 3, d + 2)
    surroundings(b, 1)


def workshop(b: Build, era: str) -> None:
    """An open forge under a roof on posts, by a closed store."""
    look = _begin(b, era)
    w, d = b.pick((7, 7), (9, 9), (11, 11))
    k = b.pick(5, 7, 9)
    b.fill(0, 0, 0, w + k, 0, d, B.full(look.base))
    body(b, look, 0, 0, w, d, 1, 4)
    top = roof(b, look, 0, 0, w, d, 6)
    x0, x1 = w + 1, w + k
    b.fill(x0, 1, 1, x1, 1, d - 1, B.full(look.base)), b.fill(x0, 2, 1, x1, 5, d - 1, "air")
    for x in (x0 + 1, x1):
        b.fill(x, 2, d - 1, x, 4, d - 1, look.corner)
    b.fill(x1, 2, 1, x1, 4, 1, look.corner)
    for x in range(x0, x1 + 2):
        for z in range(0, d + 1):
            b.set(x, 5, z, B.full(look.trim) if z in (0, d) or x == x1 + 1 else b.slab(look.roof), keep=True)
    b.fill(x0 + 1, 2, 1, x0 + 3, 6, 2, B.full(look.base)), b.set(x0 + 2, 2, 2, "lava_cauldron" if b.style.hot else "campfire[lit=true,signal_fire=false]"), b.set(x0 + 2, 3, 2, "air")
    b.fill(x0 + 2, 6, 1, x0 + 2, 7, 1, B.full(look.base)), b.set(x0 + 2, 8, 1, "campfire[lit=true,signal_fire=false]")
    b.set(x0 + 2, 2, 4, "anvil[facing=east]"), b.set(x1 - 1, 2, 2, "blast_furnace[facing=south,lit=false]"), b.set(x1 - 1, 2, d - 2, "water_cauldron[level=3]" if not b.style.hot else "cauldron")
    b.barrel(x1 - 1, 2, 3, "up", "village/village_weaponsmith"), b.chest(x1 - 1, 2, 4, "west", "village/village_toolsmith")
    b.fill(w, 2, d // 2, w, 3, d // 2, "air")
    b.lamp(x1 - 1, 4, d // 2, hanging=True)
    surroundings(b, 2)
    b.top = top


def stalls(b: Build, era: str) -> None:
    """A square with a well and awnings over goods."""
    look = _begin(b, era)
    n = b.pick(2, 4, 6)
    r = b.pick(7, 9, 12)
    b.disc(0, 0, r, 0, 0, [(B.full(look.base), 4), (b.style.path if b.style.path != "dirt_path" else "gravel", 1)])
    b.disc(0, 0, 1.6, 1, 1, B.full(look.base)), b.set(0, 1, 0, "water" if not b.style.hot else "lava"), b.set(0, 0, 0, B.full(look.base))
    for s in (-1, 1):
        b.fill(2 * s, 1, 0, 2 * s, 3, 0, look.corner)
    b.fill(-2, 4, -1, 2, 4, 1, B.full(look.trim)), _mark(b, look, 0, 5, 0)
    goods = ("melon", "pumpkin", "hay_block[axis=y]", "honeycomb_block", "raw_copper_block", "dried_kelp_block", "red_wool", "blue_wool", "decorated_pot[facing=south]", "lapis_block", "bookshelf", "target[power=0]")
    st = b.style
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        x, z = round(math.cos(a) * (r - 3)), round(math.sin(a) * (r - 3))
        if abs(x) < 3 and z > 0:
            x += 4
        for dx in (-2, 2):
            for dz in (-1, 1):
                b.fill(x + dx, 1, z + dz, x + dx, 3, z + dz, b.fence())
        if i % 2 or look.top in ("saw", "sign", "garden"):
            for dx in range(-2, 3):
                for dz in range(-1, 2):
                    b.set(x + dx, 4, z + dz, (st.dye if dx % 2 == 0 else st.dye2) + "_wool")
        else:                              # a small roof like those of the houses
            b.fill(x - 2, 4, z - 1, x + 2, 4, z + 1, B.full(look.trim)), hip(b, x - 2, z - 1, x + 2, z + 1, 5, look.roof, look.trim)
        for dx in (-1, 0, 1):
            b.set(x + dx, 1, z, b.slab(b.style.floor, "top")), b.set(x + dx, 2, z, b.rng.choice(goods) if b.chance(.8) else "lantern[hanging=false]")
        b.barrel(x - 1, 1, z - 1, "up", "village/village_plains_house"), b.set(x + 1, 1, z - 1, "barrel[facing=up,open=false]")
        if i < 3:
            b.entity(x, 1, z - 1, "villager" if era in ("arabia", "orient", "west", "steam", "solar", "viking", "clouds", "fairy") else "armor_stand", 0)
    b.entry = (0, r + 1)
    surroundings(b, 1)


def high_tower(b: Build, era: str) -> None:
    """A tower that grows narrower, with rooms and a ladder."""
    look = _begin(b, era)
    r, floors = b.pick((3, 2), (4, 3), (4, 4))
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, B.full(look.base))
    y = 1
    for i in range(floors):
        body(b, look, -r, -r, r, r, y, 4, door=i == 0)
        if i:
            b.ring(-r - 1, -r - 1, r + 1, r + 1, y, y, b.slab(look.trim), keep=True)
        y += 5
    _ladder(b, 1, 1 - r, 2, y - 5)
    if look.round:
        b.fill(1, 2, -r, 1, y - 5, -r, B.full(look.base))
    top = roof(b, look, -r, -r, r, r, y)
    if top < 26 and look.top not in ("dome", "onion", "leaf"):
        _mark(b, look, 0, top + 1, 0) if B.is_full(b.get(0, top, 0).name) else None
    b.top = top
    surroundings(b, 3, trees=1)


def gatehouse(b: Build, era: str) -> None:
    """Two towers and a gate that slides shut when a lever is pulled."""
    look = _begin(b, era)
    r, h = b.pick((2, 7), (3, 9), (3, 12))
    far = 5 + r                            # the middle of a tower
    b.fill(-far - r - 1, 0, -r - 1, far + r + 2, 0, r + 1, B.full(look.base))
    for s, cx in ((-1, -far), (1, far + 1)):
        body(b, look, cx - r, -r, cx + r, r, 0, 4, door=False, foot=False)
        body(b, look, cx - r, -r, cx + r, r, 5, h - 5, door=False, foot=False)
        inner = cx - s * r
        _ladder(b, cx, 1 - r, 1, 5)
        if look.round:
            b.fill(cx, 1, -r, cx, 5, -r, B.full(look.base))
        b.fill(cx, 1, r, cx, 2, r, "air"), b.set(cx, 3, r, B.full(look.trim)), b.door(cx, 1, r)
        b.fill(inner, 6, 0, inner, 7, 0, "air")
        roof(b, look, cx - r, -r, cx + r, r, h + 1)
    sliding_gate(b, 0, 0, look.wall, B.full(look.trim))
    b.fill(-4, 5, -1, 5, 5, 1, B.full(look.base))
    for x in range(-4, 6):                 # the walk above the gate
        for z in (-1, 1):
            if b.empty(x, 6, z):
                b.set(x, 6, z, B.full(look.base) if x % 2 == 0 else b.slab(look.base))
    for x in (0, 1):
        b.fill(x, 0, -2, x, 0, 2, B.full(look.base))
    for x in (-2, 3):
        b.torch(x, 2, 2, "south")
    b.entry = (0, r + 2)
    surroundings(b, 2, trees=1)


def moving_bridge(b: Build, era: str) -> None:
    """A bridge over water or a cleft whose middle comes and goes."""
    look = _begin(b, era)
    long, y = b.pick(8, 11, 13), 3
    beam = B.full(look.base)
    rail = B.wall(look.base) if look.base not in ("quartz_block", "polished_andesite", "smooth_stone") else b.fence()
    sliding_bridge(b, 0, y, B.full(b.style.floor), beam, rail)
    for s, z0 in ((-1, -6), (1, 7)):       # both ends come down in steps
        n = 0
        for i in range(abs(long - 5)):
            z = z0 + s * i
            drop = max(0, i - (abs(long - 5) - 4))
            h = y - drop
            if h < 1:
                break
            n = i
            b.fill(-2, 0, z, 2, h - 1, z, beam)
            for x in range(-2, 3):
                b.set(x, h, z, b.stair(look.base, "south" if s < 0 else "north") if drop else B.full(b.style.floor))
            for x in (-3, 3):
                b.fill(x, 0, z, x, h, z, beam), b.set(x, h + 1, z, rail)
    for z in (-6, 7):
        for x in (-3, 3):                  # posts with the mark of the people
            b.fill(x, 0, z, x, y + 4, z, look.corner)
            _mark(b, look, x, y + 5, z) if look.mark != "flag" or x > 0 else b.lamp(x, y + 5, z)
    wet = "lava" if b.style.hot else "water"
    for x in range(-7, 8):
        for z in range(-4, 6):
            edge = z in (-4, 5) or abs(x) == 7
            if b.empty(x, 0, z):
                b.set(x, 0, z, b.style.ground if edge else wet), b.set(x, -1, z, b.style.under)
            if b.get(x, -1, z).name == "air":
                b.set(x, -1, z, b.style.under)
    zs = [p[2] for p in b.cells]
    b.entry = (0, max(zs) + 1)
    surroundings(b, 2)


def statue_square(b: Build, era: str) -> None:
    """A round place with pillars, a basin and the sign of the people."""
    look = _begin(b, era)
    r = b.pick(5, 7, 10)
    b.disc(0, 0, r, 0, 0, B.full(look.base)), b.disc(0, 0, r, 1, 1, b.slab(look.base), inner=r - .9)
    b.disc(0, 0, 3.3, 1, 1, B.full(look.base)), b.disc(0, 0, 2.3, 1, 1, "lava" if b.style.hot else "water")
    b.fill(0, 1, 0, 0, b.pick(5, 7, 9), 0, look.corner), blob(b, 0, b.pick(6, 8, 10), 0, 1.4, 1.4, 1.4, B.full(look.trim))
    _mark(b, look, 0, b.pick(8, 10, 12), 0)
    n = b.pick(4, 6, 8)
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        x, z = round(math.cos(a) * (r - 1)), round(math.sin(a) * (r - 1))
        high = b.pick(4, 5, 6)
        column(b, x, z, 1, high, look.base if look.base in B.WITH_STAIRS else "stone_bricks", look.corner)
        b.set(x, high + 1, z, B.full(look.trim)), b.lamp(x, high + 2, z)
    b.fill(-1, 1, r - 1, 1, 1, r, "air"), b.fill(-1, 1, 4, 1, 3, r, "air")
    for s in (-1, 1):
        for d in (0, 1):
            b.set(4 * s + d * s, 1, 0, b.stair(b.style.floor, "west" if s < 0 else "east")) if r > 5 else None
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1)


# ---------------------------------------------------------------------------
# rides
# ---------------------------------------------------------------------------
def _wheel(b: Build, x, y, z, r, stuff, hub: str = "") -> None:
    """A wheel that stands along ``z``."""
    for dy in range(-r, r + 1):
        for dz in range(-r, r + 1):
            far = math.hypot(dy, dz)
            if r - .5 < far <= r + .35 or r > 1 and (dy == 0 or dz == 0) and far < r:
                b.set(x, y + dy, z + dz, b.mix(stuff))
    b.set(x, y, z, hub or B.full(b.style.trim))


def wagon(b: Build, era: str) -> None:
    """A great wagon of the people, with a cabin one can live in."""
    look = _begin(b, era)
    n, r = b.pick(8, 11, 15), b.pick(1, 2, 2)
    y = r + 1
    for x in (-3, 3):
        for z in (2, n - 2 * r):
            _wheel(b, x, r, z, r, b.post("x") if era not in ("dwarves", "steam", "diesel", "wasteland", "inferno") else "polished_deepslate")
            b.fill(min(x, 0), r, z, max(x, 0), r, z, b.post("x"))
    b.fill(-2, y, 0, 2, y, n, B.full(b.style.floor))
    for z in (0, n):
        b.fill(-2, y, z, 2, y, z, B.full(look.trim))
    k = n - 4
    b.fill(-2, y + 1, 0, 2, y + 4, k, look.wall), b.fill(-1, y + 1, 1, 1, y + 4, k - 1, "air")
    for x in (-2, 2):
        for z in (0, k):
            b.fill(x, y + 1, z, x, y + 4, z, look.corner)
        for z in range(2, k - 1, 2):
            b.set(x, y + 2, z, b.style.glass)
    b.door(0, y + 1, k)
    b.set(0, y + 2, 0, b.style.glass)
    roof(b, look, -2, 0, 2, k, y + 5) if look.top in ("steep", "hull", "junk", "horns", "leaf", "barrel", "front", "saw", "spire") else hip(b, -2, 0, 2, k, y + 5, look.roof, look.trim)
    b.set(-1, y + 1, n - 1, b.stair(b.style.floor, "north")), b.barrel(1, y + 1, n - 1, "up", "village/village_plains_house")
    for x in (-2, 2):
        b.set(x, y + 1, n, b.fence()), b.lamp(x, y + 2, n)
    for x in (-1, 1):                      # the shafts
        b.fill(x, r, n + 1, x, r, n + 4, b.post("z")), b.set(x, r, n, b.post("z")), b.fill(x, 1, n + 4, x, max(1, r - 1), n + 4, b.fence()) if r > 1 else None
    _mark(b, look, 0, y + 1, n) if look.mark in ("skull", "horn", "gold", "crystal") else None
    b.chest(-1, y + 1, 1, "south", "village/village_cartographer"), b.set(1, y + 1, 2, "crafting_table")
    for i in range(y):                     # steps by the driver's seat
        b.fill(3 + i, 0, n - 1, 3 + i, y - i, n - 1, B.full(b.style.floor)) if not (3 + i == 3 and r > 1) else b.fill(3, 0, n - 1, 3, y - i, n - 1, B.full(b.style.floor))
    b.entry = None
    surroundings(b, 2)


def flyer(b: Build, era: str) -> None:
    """A ship below a balloon in the colours of the people, held by a mooring mast."""
    look = _begin(b, era)
    n, r, up = b.pick((6, 2.6, 6), (8, 3.6, 7), (10, 4.6, 8))
    st = b.style
    for z in range(-n, n + 1):             # the hull
        w = round(2.6 * math.sqrt(max(0, 1 - (z / (n + .8)) ** 2)))
        for x in range(-w, w + 1):
            b.set(x, up, z, B.full(st.floor))
            if abs(x) == w:
                b.set(x, up + 1, z, B.full(look.trim)), b.set(x, up + 2, z, b.fence()) if z % 2 else None
            elif abs(x) < w:
                b.set(x, up - 1, z, B.full(look.trim), keep=True)
    b.fill(-1, up + 1, -n + 3, 1, up + 3, -n + 5, look.wall), b.set(0, up + 1, -n + 4, "air"), b.set(0, up + 2, -n + 4, "air"), b.fill(0, up + 1, -n + 5, 0, up + 2, -n + 5, "air")
    b.chest(0, up + 1, -n + 4, "south", "simple_dungeon")
    cy = up + 7 + round(r)
    for z in range(-n - 1, n + 2):
        q = r * math.sqrt(max(0, 1 - (z / (n + 1.6)) ** 2))
        for x in range(-math.ceil(q), math.ceil(q) + 1):
            for y in range(-math.ceil(q), math.ceil(q) + 1):
                far = math.hypot(x, y)
                if far <= q + .3 and (far > q - 1 or abs(z) > n - 1):
                    b.set(x, cy + y, z, st.dye2 + "_wool" if int((math.atan2(y, x) + math.pi) * 6 / math.pi) % 3 == 0 or abs(z) > n - 1 else st.dye + "_wool")
    for z in (-n + 2, 0, n - 2):
        w = round(2.6 * math.sqrt(max(0, 1 - (z / (n + .8)) ** 2)))
        for x in (-w, w):
            y = up + 2
            while b.empty(x, y, z) and y < cy + 1:
                b.set(x, y, z, "chain[axis=y]")
                y += 1
            if y > cy:                     # nothing above to hold it
                for h in range(up + 2, y):
                    b.set(x, h, z, "air")
    b.set(0, up + 1, n - 1, b.fence()), b.lamp(0, up + 2, n - 1), b.barrel(1, up + 1, 1, "up", "village/village_plains_house")
    m = 5                                  # the mast with a ladder and a gangway
    b.fill(m, 0, 0, m, up, 0, look.corner if isinstance(look.corner, str) else b.post()), b.fill(m - 2, up, 0, m, up, 0, B.full(st.floor), keep=True)
    for y in range(1, up + 1):
        b.set(m, y, 1, "ladder[facing=south]")
    b.fill(3, up + 1, 0, m, up + 2, 0, "air"), b.set(2, up + 1, 0, "air"), b.set(3, up + 1, 0, "air")
    b.set(m + 1, up, 0, b.slab(st.floor, "top"), keep=True), b.fill(m - 1, 0, -1, m + 1, 0, 2, B.full(look.base))
    b.entry = (m, 3)
    surroundings(b, 1)


def sled(b: Build, era: str) -> None:
    """Runners, a high back and sacks behind."""
    look = _begin(b, era)
    n = b.pick(7, 10, 13)
    for x in (-3, 3):
        b.fill(x, 1, 0, x, 1, n, B.full(look.trim)), b.set(x, 2, n + 1, B.full(look.trim)), b.set(x, 3, n + 1, b.stair(look.trim, "north")), b.set(x, 1, n + 1, b.stair(look.trim, "north", "top"))
        for z in range(1, n, 3):
            b.fill(x, 2, z, x, 2, z, look.corner)
    b.fill(-3, 3, 0, 3, 3, n - 1, B.full(b.style.floor))
    b.fill(-3, 4, 0, 3, 6, 0, look.wall), b.ring(-3, 0, 3, n - 1, 4, 4, B.full(look.trim), keep=True)
    b.fill(-1, 4, n - 1, 1, 4, n - 1, "air")
    b.fill(-2, 4, 1, 2, 4, 3, "brown_wool"), b.fill(-1, 5, 1, 1, 5, 2, st_wool(b)), b.chest(0, 4, 4, "south", "village/village_taiga_house"), b.barrel(-2, 4, 4, "up", "village/village_taiga_house")
    for x in (-1, 1):
        b.set(x, 4, n - 3, b.stair(b.style.floor, "north"))
    for x in (-3, 3):
        b.fill(x, 5, 0, x, 7, 0, look.corner), b.lamp(x, 8, 0), b.set(x, 5, n - 1, b.fence()), b.lamp(x, 6, n - 1)
    for i, (y, z) in enumerate(((3, n), (2, n + 1), (1, n + 2))):
        for x in (-1, 0, 1):
            b.set(x, y, z, b.stair(b.style.floor, "north")), b.fill(x, 0, z, x, y - 1, z, B.full(b.style.floor))
    _mark(b, look, 0, 7, 0)
    b.entry = (0, n + 3)
    surroundings(b, 2, trees=1)


def st_wool(b: Build) -> str:
    return b.style.dye + "_wool"


def walker(b: Build, era: str) -> None:
    """A beast (or a machine) on four legs with a tower on its back."""
    look = _begin(b, era)
    n, leg = b.pick((4, 4), (5, 6), (7, 8))
    skin = {"orcs": [("gray_terracotta", 3), ("light_gray_terracotta", 2)], "arabia": [("gray_terracotta", 3), ("light_gray_terracotta", 2)], "marsh": [("green_terracotta", 3), ("lime_terracotta", 1)],
            "inferno": [("netherrack", 3), ("magma_block", 1), ("blackstone", 1)], "necropolis": "bone_block[axis=y]", "dwarves": [("waxed_cut_copper", 3), ("polished_deepslate", 1)], "gothic": [("black_concrete", 3), ("gray_wool", 1)]}.get(era, look.wall)
    for x in (-3, 3):
        for z in (-n + 1, n - 1):
            b.fill(x - (x > 0), 1, z, x + (x < 0), leg + 1, z + 1, skin), b.fill(x - (x > 0), 1, z, x + (x < 0), 1, z + 1, B.full(look.base))
    blob(b, 0, leg + 2.6, 0, 3.4, 2.6, n + .6, skin)
    blob(b, 0, leg + 4, n + 2, 2, 2.2, 2.2, skin)
    for x in (-1, 1):
        b.set(x, leg + 5, n + 4, "ochre_froglight[axis=z]" if era != "necropolis" else "verdant_froglight[axis=z]")
        line(b, (2 * x, leg + 3, n + 4), (3 * x, leg + 2, n + 5), "bone_block[axis=z]")
    line(b, (0, leg + 3, n + 4), (0, 2, n + 6 if n < 7 else n + 5), skin)
    top = leg + 5
    b.fill(-3, top, -3, 3, top, 3, B.full(b.style.floor)), b.ring(-3, -3, 3, 3, top + 1, top + 1, b.fence())
    for x in (-3, 3):
        for z in (-3, 3):
            b.fill(x, top + 1, z, x, top + 4, z, look.corner)
    hip(b, -3, -3, 3, 3, top + 5, look.roof, look.trim)
    b.fill(-3, top + 5, -3, 3, top + 5, 3, B.full(look.trim), keep=True)
    b.chest(-2, top + 1, -2, "south", "village/village_weaponsmith"), b.barrel(2, top + 1, -2, "up", "simple_dungeon"), b.set(0, top + 1, -2, "crafting_table"), b.lamp(0, top + 4, 0, hanging=True)
    for y in range(1, top + 1):            # a ladder on a pole by its side
        b.set(4, y, 0, b.post()), b.set(4, y, 1, "ladder[facing=south]")
    b.set(4, top, 1, "ladder[facing=south]"), b.set(3, top + 1, 1, "air"), b.set(4, top + 1, 0, b.fence()), b.fill(4, 0, 0, 4, 0, 1, B.full(look.base))
    b.entry = None
    surroundings(b, 2)


def train(b: Build, era: str) -> None:
    """An engine and a carriage on rails, with a platform."""
    look = _begin(b, era)
    k = b.pick(0, 1, 2)
    body_ = {"dwarves": "polished_deepslate", "steam": "waxed_cut_copper", "west": "black_concrete", "solar": "white_concrete", "cyber": "black_concrete", "diesel": "gray_concrete", "wasteland": "waxed_weathered_cut_copper"}.get(era, "polished_deepslate")
    long = 9 + 9 * k if k < 2 else 28
    for z in range(-1, long + 1):
        b.fill(-2, 0, z, 2, 0, z, "gravel")
        if z % 2 == 0:
            b.fill(-2, 0, z, 2, 0, z, B.full("spruce"))
        for x in (-1, 1):
            b.set(x, 1, z, "polished_andesite") if z % 2 else b.set(x, 1, z, "iron_block")
    z0 = long - 9                          # the engine is in front
    b.fill(-1, 2, z0, 1, 2, z0 + 8, "polished_blackstone")
    if era in ("solar", "cyber"):          # a sleek one
        blob(b, 0, 3.6, z0 + 4, 1.7, 1.9, 4.4, body_), b.fill(-1, 4, z0 + 6, 1, 4, z0 + 8, "light_blue_stained_glass", keep=False)
        for z in range(z0 + 1, z0 + 6, 2):
            for x in (-2, 2):
                b.set(x, 4, z, "sea_lantern" if era == "cyber" else "glass")
    else:
        for z in range(z0 + 3, z0 + 9):
            for x in range(-1, 2):
                for y in range(3, 6):
                    b.set(x, y, z, body_ if z % 3 else B.full(look.trim))
        b.fill(0, 6, z0 + 7, 0, 7, z0 + 7, "polished_blackstone"), b.set(0, 8, z0 + 7, "campfire[lit=true,signal_fire=false]"), b.set(0, 6, z0 + 5, "gold_block"), b.set(0, 4, z0 + 9, "redstone_lamp[lit=true]")
        b.fill(-2, 2, z0 - 1, 2, 2, z0 + 2, B.full(b.style.floor)), b.ring(-2, z0 - 1, 2, z0 + 2, 3, 5, body_), b.fill(-1, 3, z0, 1, 5, z0 + 1, "air")
        for x in (-2, 2):
            b.fill(x, 4, z0, x, 5, z0 + 1, "air")
        b.fill(-2, 6, z0 - 1, 2, 6, z0 + 2, B.full(look.trim)), b.set(0, 3, z0 + 1, "furnace[facing=north,lit=true]"), b.barrel(1, 3, z0, "up", "village/village_toolsmith")
        b.fill(-2, 3, z0, -2, 5, z0, "air")
    for z in range(z0 + 1, z0 + 9, 3):
        for x in (-2, 2):
            b.set(x, 1, z, "polished_blackstone"), b.set(x, 2, z, "polished_blackstone") if era not in ("solar", "cyber") else None
    for c in range(k):                     # carriages
        z1 = z0 - 3 - 9 * c
        a = z1 - 6
        b.fill(-2, 2, a, 2, 2, z1, B.full(b.style.floor)), b.fill(-2, 3, a, 2, 5, z1, look.wall), b.fill(-1, 3, a + 1, 1, 5, z1 - 1, "air"), b.fill(-2, 6, a, 2, 6, z1, B.full(look.roof)), b.fill(-1, 7, a, 1, 7, z1, b.slab(look.trim))
        for z in range(a + 1, z1, 2):
            for x in (-2, 2):
                b.set(x, 4, z, b.style.glass)
        b.fill(-2, 3, a + 3, -2, 4, a + 3, "air"), b.fill(0, 2, z1 + 1, 0, 2, z1 + 1, "polished_blackstone"), b.set(0, 1, z1 + 1, "polished_blackstone")
        for z in (a + 1, z1 - 1):
            for x in (-2, 2):
                b.set(x, 1, z, "polished_blackstone")
            b.set(1, 3, z, b.stair(b.style.floor, "north" if z == a + 1 else "south"))
        b.chest(1, 3, a + 3, "west", "village/village_cartographer"), b.lamp(0, 5, a + 3, hanging=True)
    b.fill(-6, 0, 1, -3, 1, long - 2, B.full(look.base)), b.fill(-6, 2, 1, -3, 2, long - 2, b.slab(look.base))            # the platform
    for z in (2, long - 3):
        b.fill(-6, 2, z, -6, 5, z, look.corner), b.lamp(-5, 5, z, hanging=True)
    b.fill(-7, 6, 1, -4, 6, long - 2, B.full(look.trim))
    for z in range(4, long - 4, 4):
        b.set(-6, 2, z, b.stair(b.style.floor, "west"))
    b.entry = None
    surroundings(b, 1)


def boat(b: Build, era: str) -> None:
    """A vessel of the people under sail, on the water."""
    look = _begin(b, era)
    n = b.pick(7, 10, 13)
    st, wide = b.style, b.pick(2.6, 3.3, 4.1)
    hull = B.full(look.trim)
    for z in range(-n, n + 1):
        w = wide * math.sqrt(max(0, 1 - (abs(z) / (n + .7)) ** 2.4))
        lift = max(0, abs(z) - n + 3)
        for y in range(-1, 2 + lift):
            q = round(w - (.8 if y < 0 else 0))
            for x in range(-q, q + 1):
                if abs(x) == q or y == -1 or abs(z) == n:
                    b.set(x, y, z, hull if y < 1 else B.full(st.floor))
                else:
                    b.set(x, y, z, "air" if y != 0 else B.full(st.floor))
    for s in (-1, 1):                      # stem and stern
        b.fill(0, 1, s * n, 0, 5, s * n, hull)
    _mark(b, look, 0, 6, n)
    high = b.pick(9, 12, 16)
    b.fill(0, 1, 0, 0, high, 0, b.post()), b.fill(-round(wide) - 1, high - 1, 0, round(wide) + 1, high - 1, 0, b.post("x")), b.fill(0, high - 1, 0, 0, high, 0, b.post())
    for y in range(4, high - 1):           # the sail
        for x in range(-round(wide) - 1, round(wide) + 2):
            b.set(x, y, 1, (st.dye if (x + 20) % 4 < 2 else st.dye2) + "_wool")
    b.fill(0, high - 1, 1, 0, high - 1, 1, b.post("z"))
    b.set(0, high + 1, 0, "lightning_rod[facing=up]")
    if b.size != "small":                  # a cabin
        k = round(wide) - 1
        b.fill(-k, 1, -n + 3, k, 3, -n + 6, look.wall), b.fill(1 - k, 1, -n + 4, k - 1, 2, -n + 5, "air"), b.fill(0, 1, -n + 6, 0, 2, -n + 6, "air")
        for x in range(-k, k + 1):
            for z in range(-n + 3, -n + 7):
                b.set(x, 4, z, b.slab(look.roof))
        b.chest(1 - k, 1, -n + 4, "south", "shipwreck_treasure")
    else:
        b.chest(1, 1, -3, "south", "shipwreck_supply")
    b.barrel(-1, 1, 3, "up", "shipwreck_supply"), b.set(1, 1, 4, "barrel[facing=up,open=false]"), b.lamp(0, 1, n - 2)


def roller(b: Build, era: str) -> None:
    """A car, a tank or a rover: wheels, a cabin of glass and lights."""
    look = _begin(b, era)
    n = b.pick(8, 11, 14)
    paint = {"modern": b.rng.choice(("red", "blue", "yellow")), "cyber": "black", "solar": "white", "wasteland": "orange", "diesel": "green"}.get(era, b.style.dye) + "_concrete"
    r = b.pick(1, 1, 2)
    for x in (-3, 3):
        for z in (2, n - 2):
            _wheel(b, x, r, z, r, "black_concrete", "iron_block")
            b.fill(min(x, 0), r, z, max(x, 0), r, z, "polished_deepslate")
    y = r + 1
    b.fill(-2, y, 0, 2, y, n, paint), b.fill(-2, y + 1, 0, 2, y + 1, n, paint), b.fill(-1, y + 1, 2, 1, y + 1, n - 4, "air")
    b.fill(-2, y + 2, 1, 2, y + 3, n - 3, "glass" if era != "wasteland" else "iron_bars"), b.fill(-1, y + 2, 2, 1, y + 3, n - 4, "air")
    for x in (-2, 2):
        for z in (1, n - 3):
            b.fill(x, y + 2, z, x, y + 3, z, paint)
    b.fill(-2, y + 4, 1, 2, y + 4, n - 3, paint)
    b.fill(-2, y + 1, n // 2 - 1, -2, y + 3, n // 2 - 1, "air")
    for x in (-1, 1):
        b.set(x, y + 1, n - 4, b.stair("quartz_block", "north")), b.set(2 * x, y + 1, n, "sea_lantern"), b.set(2 * x, y + 1, 0, "redstone_block")
    b.chest(0, y + 1, 2, "south", "village/village_toolsmith"), b.set(0, y + 5, 3, "lightning_rod[facing=up]")
    b.fill(-3, 0, n // 2 - 1, -3, y - 1, n // 2 - 1, "polished_deepslate"), b.set(-3, y, n // 2 - 1, b.stair("stone_bricks", "east")), b.set(-4, 1, n // 2 - 1, b.stair("stone_bricks", "east"))
    if era == "wasteland":
        for x in range(-2, 3):
            b.set(x, y + 1, n + 1, b.fence())
    if era in ("cyber", "solar"):
        b.fill(-1, y + 5, n - 6, 1, y + 5, n - 4, "daylight_detector[inverted=false,power=0]" if era == "solar" else "pearlescent_froglight[axis=y]")
    b.entry = None
    surroundings(b, 2)


def carpet(b: Build, era: str) -> None:
    """A litter with curtains on long poles."""
    look = _begin(b, era)
    n = b.pick(5, 7, 9)
    for x in (-3, 3):
        b.fill(x, 2, -4, x, 2, n + 4, b.post("z"))
        for z in (-3, n + 3):
            b.set(x, 1, z, b.fence())
    b.fill(-3, 2, 0, 3, 2, n, B.full(look.base)), b.fill(-2, 3, 1, 2, 3, n - 1, st_wool(b))
    for x in (-3, 3):
        for z in (0, n):
            b.fill(x, 3, z, x, 6, z, look.corner)
        for z in range(1, n):
            b.fill(x, 5, z, x, 6, z, (b.style.dye if z % 2 else b.style.dye2) + "_wool")
    b.fill(-3, 7, 0, 3, 7, n, B.full(look.trim))
    dome(b, 0, n / 2, 2.6, 8, B.full(look.roof), .9), _mark(b, look, 0, 11, n // 2)
    b.chest(0, 4, 1, "south", "desert_pyramid"), b.set(-2, 4, 1, "decorated_pot[facing=south]"), b.set(2, 4, 1, "gold_block"), b.lamp(0, 6, n // 2, hanging=True)
    for x in (-1, 0, 1):
        b.set(x, 2, n + 1, b.stair(look.base, "north")), b.fill(x, 0, n + 1, x, 1, n + 1, B.full(look.base)), b.set(x, 1, n + 2, b.stair(look.base, "north")), b.set(x, 0, n + 2, B.full(look.base)), b.set(x, 3, n, "air")
    b.fill(-1, 3, 1, 1, 3, n - 1, st_wool(b)), b.set(0, 3, 0, b.fence())
    b.entry = (0, n + 3)
    surroundings(b, 1)


# key: (style, what it is, Polish, English)
MAKERS = {"home": dwelling, "hall": great_hall, "shop": workshop, "stalls": stalls, "tower": high_tower, "gate": gatehouse, "bridge": moving_bridge, "square": statue_square,
          "wagon": wagon, "flyer": flyer, "sled": sled, "walker": walker, "train": train, "boat": boat, "roller": roller, "litter": carpet}
NAMES = {
    "elf_home": ("elves", "home", "Dom zielarki", "Herbalist's house"), "elf_council": ("elves", "hall", "Sala rady elfów", "Elven council hall"), "elf_bowyer": ("elves", "shop", "Pracownia łuków", "Bowyer's workshop"),
    "elf_fair": ("elves", "stalls", "Leśny targ", "Forest fair"), "elf_watch": ("elves", "tower", "Wieża tkaczki snów", "Dreamweaver's tower"), "elf_gate": ("elves", "gate", "Brama puszczy", "Forest gate"),
    "elf_bridge": ("elves", "bridge", "Szepcząca kładka", "Whispering bridge"), "elf_airship": ("elves", "flyer", "Liściasty sterowiec", "Leaf airship"),
    "dwarf_home": ("dwarves", "home", "Dom górnika", "Miner's house"), "dwarf_throne": ("dwarves", "hall", "Sala przodków", "Hall of ancestors"), "dwarf_mint": ("dwarves", "shop", "Mennica", "Mint"),
    "dwarf_fair": ("dwarves", "stalls", "Targ kruszców", "Ore market"), "dwarf_watch": ("dwarves", "tower", "Wieża bębnów", "Drum tower"), "dwarf_gate": ("dwarves", "gate", "Brama kowali", "Smiths' gate"),
    "dwarf_bridge": ("dwarves", "bridge", "Most nad otchłanią", "Bridge over the abyss"), "dwarf_train": ("dwarves", "train", "Kolej kopalniana", "Mine railway"),
    "sky_home": ("clouds", "home", "Dom wróżbity", "Seer's house"), "sky_hall": ("clouds", "hall", "Pałac wiatrów", "Palace of winds"), "sky_forge": ("clouds", "shop", "Kuźnia piorunów", "Thunder forge"),
    "sky_fair": ("clouds", "stalls", "Podniebny bazar", "Sky bazaar"), "sky_spire": ("clouds", "tower", "Iglica zefiru", "Zephyr spire"), "sky_gate": ("clouds", "gate", "Wrota świtu", "Gates of dawn"),
    "sky_bridge": ("clouds", "bridge", "Most chmur", "Cloud bridge"), "sky_ship": ("clouds", "flyer", "Okręt niebios", "Ship of heaven"),
    "grave_home": ("necropolis", "home", "Dom grabarza", "Gravedigger's house"), "grave_hall": ("necropolis", "hall", "Sala umarłych", "Hall of the dead"), "grave_shop": ("necropolis", "shop", "Pracownia balsamisty", "Embalmer's workshop"),
    "grave_fair": ("necropolis", "stalls", "Targ dusz", "Soul market"), "grave_spire": ("necropolis", "tower", "Wieża upiorów", "Wraith tower"), "grave_gate": ("necropolis", "gate", "Brama cieni", "Gate of shadows"),
    "grave_bridge": ("necropolis", "bridge", "Most westchnień", "Bridge of sighs"), "grave_hearse": ("necropolis", "wagon", "Karawan", "Hearse"),
    "hell_home": ("inferno", "home", "Dom kusiciela", "Tempter's house"), "hell_hall": ("inferno", "hall", "Sala tortur", "Hall of torment"), "hell_shop": ("inferno", "shop", "Kuźnia łańcuchów", "Chain forge"),
    "hell_fair": ("inferno", "stalls", "Targ dłużników", "Debtors' market"), "hell_spire": ("inferno", "tower", "Wieża żaru", "Ember tower"), "hell_gate": ("inferno", "gate", "Brama popiołów", "Gate of ashes"),
    "hell_bridge": ("inferno", "bridge", "Most nad lawą", "Bridge over lava"), "hell_beast": ("inferno", "walker", "Piekielna bestia", "Hell beast"),
    "orc_home": ("orcs", "home", "Chata szamana", "Shaman's hut"), "orc_hall": ("orcs", "hall", "Sala wodza", "Chieftain's hall"), "orc_smith": ("orcs", "shop", "Kuźnia toporów", "Axe smithy"),
    "orc_fair": ("orcs", "stalls", "Targ łupów", "Plunder market"), "orc_watch": ("orcs", "tower", "Wieża zwiadowców", "Scouts' tower"), "orc_gate": ("orcs", "gate", "Brama kłów", "Gate of tusks"),
    "orc_bridge": ("orcs", "bridge", "Zdradliwy most", "Treacherous bridge"), "orc_mammoth": ("orcs", "walker", "Mamut bojowy", "War mammoth"),
    "marsh_home": ("marsh", "home", "Chata wiedźmy bagiennej", "Bog witch's hut"), "marsh_hall": ("marsh", "hall", "Dom starszyzny", "Elders' house"), "marsh_shop": ("marsh", "shop", "Wędzarnia", "Smokehouse"),
    "marsh_fair": ("marsh", "stalls", "Targ ziół", "Herb market"), "marsh_watch": ("marsh", "tower", "Wieża ważek", "Dragonfly tower"), "marsh_gate": ("marsh", "gate", "Brama trzcin", "Reed gate"),
    "marsh_bridge": ("marsh", "bridge", "Znikająca grobla", "Vanishing causeway"), "marsh_turtle": ("marsh", "walker", "Kroczący żółw", "Walking turtle"),
    "sand_home": ("arabia", "home", "Dom kupca", "Merchant's house"), "sand_hall": ("arabia", "hall", "Sala tysiąca kolumn", "Hall of columns"), "sand_shop": ("arabia", "shop", "Warsztat lampiarza", "Lampmaker's workshop"),
    "sand_fair": ("arabia", "stalls", "Targ korzenny", "Spice market"), "sand_spire": ("arabia", "tower", "Wieża astrologa", "Astrologer's tower"), "sand_gate": ("arabia", "gate", "Brama sułtana", "Sultan's gate"),
    "sand_bridge": ("arabia", "bridge", "Most nad kanałem", "Canal bridge"), "sand_litter": ("arabia", "litter", "Lektyka", "Litter"),
    "east_home": ("orient", "home", "Dom ryżowara", "Rice farmer's house"), "east_hall": ("orient", "hall", "Pałac cesarza", "Emperor's palace"), "east_shop": ("orient", "shop", "Pracownia mieczy", "Swordsmith"),
    "east_fair": ("orient", "stalls", "Targ jedwabiu", "Silk market"), "east_spire": ("orient", "tower", "Wieża żurawi", "Crane tower"), "east_gate": ("orient", "gate", "Brama tygrysa", "Tiger gate"),
    "east_bridge": ("orient", "bridge", "Most nad stawem", "Pond bridge"), "east_junk": ("orient", "boat", "Dżonka", "Junk"),
    "north_home": ("viking", "home", "Dom skalda", "Skald's house"), "north_hall": ("viking", "hall", "Dwór jarla", "Jarl's hall"), "north_smith": ("viking", "shop", "Kuźnia run", "Rune smithy"),
    "north_fair": ("viking", "stalls", "Targ futer", "Fur market"), "north_watch": ("viking", "tower", "Strażnica fiordu", "Fjord watch"), "north_gate": ("viking", "gate", "Brama grodu", "Stronghold gate"),
    "north_bridge": ("viking", "bridge", "Tęczowy most", "Bifrost"), "north_sled": ("viking", "sled", "Sanie", "Sled"),
    "sea_home": ("pirate", "home", "Dom przemytnika", "Smuggler's house"), "sea_hall": ("pirate", "hall", "Dwór gubernatora", "Governor's manor"), "sea_shop": ("pirate", "shop", "Szkutnia", "Shipwright"),
    "sea_fair": ("pirate", "stalls", "Czarny rynek", "Black market"), "sea_watch": ("pirate", "tower", "Wieża latarnika", "Lamplighter's tower"), "sea_gate": ("pirate", "gate", "Brama portowa", "Harbour gate"),
    "sea_bridge": ("pirate", "bridge", "Trap", "Gangway"), "sea_sloop": ("pirate", "boat", "Slup", "Sloop"),
    "west_home": ("west", "home", "Dom ranczera", "Rancher's house"), "west_hall": ("west", "hall", "Ratusz miasteczka", "Frontier town hall"), "west_shop": ("west", "shop", "Kowal koni", "Farrier"),
    "west_fair": ("west", "stalls", "Targ bydła", "Cattle market"), "west_watch": ("west", "tower", "Dzwonnica", "Bell tower"), "west_gate": ("west", "gate", "Brama fortu", "Fort gate"),
    "west_bridge": ("west", "bridge", "Most nad kanionem", "Canyon bridge"), "west_train": ("west", "train", "Parowóz", "Steam train"),
    "fairy_home": ("fairy", "home", "Dom krasnali", "Gnomes' house"), "fairy_hall": ("fairy", "hall", "Sala balowa", "Ballroom"), "fairy_shop": ("fairy", "shop", "Warsztat zabawek", "Toy workshop"),
    "fairy_fair": ("fairy", "stalls", "Targ życzeń", "Market of wishes"), "fairy_spire": ("fairy", "tower", "Wieża Roszpunki", "Rapunzel's tower"), "fairy_gate": ("fairy", "gate", "Zaczarowana brama", "Enchanted gate"),
    "fairy_bridge": ("fairy", "bridge", "Most trolla", "Troll's bridge"), "fairy_coach": ("fairy", "wagon", "Kareta z dyni", "Pumpkin coach"),
    "dread_home": ("gothic", "home", "Dom lalkarza", "Doll maker's house"), "dread_hall": ("gothic", "hall", "Opuszczony teatr", "Abandoned theatre"), "dread_lab": ("gothic", "shop", "Pracownia szaleńca", "Madman's lab"),
    "dread_fair": ("gothic", "stalls", "Nocny jarmark", "Night fair"), "dread_spire": ("gothic", "tower", "Wieża kruków", "Raven tower"), "dread_gate": ("gothic", "gate", "Brama cmentarza", "Cemetery gate"),
    "dread_bridge": ("gothic", "bridge", "Most wisielców", "Hangman's bridge"), "dread_coach": ("gothic", "wagon", "Czarna kareta", "Black coach"),
    "steam_home": ("steam", "home", "Dom zegarmistrza", "Watchmaker's house"), "steam_hall": ("steam", "hall", "Klub odkrywców", "Explorers' club"), "steam_shop": ("steam", "shop", "Kotłownia", "Boiler house"),
    "steam_fair": ("steam", "stalls", "Wystawa wynalazków", "Invention fair"), "steam_spire": ("steam", "tower", "Wieża ciśnień", "Pressure tower"), "steam_gate": ("steam", "gate", "Mechaniczna brama", "Mechanical gate"),
    "steam_bridge": ("steam", "bridge", "Most tłokowy", "Piston bridge"), "steam_train": ("steam", "train", "Ekspres parowy", "Steam express"),
    "oil_home": ("diesel", "home", "Dom mechanika", "Mechanic's house"), "oil_hall": ("diesel", "hall", "Hala montażowa", "Assembly hall"), "oil_shop": ("diesel", "shop", "Warsztat silników", "Engine shop"),
    "oil_fair": ("diesel", "stalls", "Demobil", "Army surplus"), "oil_tower": ("diesel", "tower", "Wieża kontrolna", "Control tower"), "oil_gate": ("diesel", "gate", "Brama fabryki", "Factory gate"),
    "oil_bridge": ("diesel", "bridge", "Most zwodzony doków", "Dock bridge"), "oil_zeppelin": ("diesel", "flyer", "Zeppelin", "Zeppelin"),
    "neon_home": ("cyber", "home", "Kapsuła mieszkalna", "Living pod"), "neon_hall": ("cyber", "hall", "Klub nocny", "Night club"), "neon_shop": ("cyber", "shop", "Klinika wszczepów", "Implant clinic"),
    "neon_fair": ("cyber", "stalls", "Nocny targ", "Night market"), "neon_relay": ("cyber", "tower", "Wieża danych", "Data tower"), "neon_gate": ("cyber", "gate", "Śluza dzielnicy", "District gate"),
    "neon_bridge": ("cyber", "bridge", "Laserowa kładka", "Laser walkway"), "neon_tram": ("cyber", "train", "Magnetyczny tramwaj", "Maglev tram"),
    "green_home": ("solar", "home", "Dom ogrodnika", "Gardener's house"), "green_hall": ("solar", "hall", "Dom wspólnoty", "Community hall"), "green_shop": ("solar", "shop", "Punkt napraw", "Repair shop"),
    "green_fair": ("solar", "stalls", "Targ warzywny", "Vegetable market"), "green_tower": ("solar", "tower", "Wieża ptaków", "Bird tower"), "green_gate": ("solar", "gate", "Brama ogrodów", "Garden gate"),
    "green_bridge": ("solar", "bridge", "Most dla zwierząt", "Wildlife bridge"), "green_train": ("solar", "train", "Słoneczny pociąg", "Solar train"),
    "scrap_home": ("wasteland", "home", "Dom zbieracza", "Scavenger's house"), "scrap_hall": ("wasteland", "hall", "Sala ocalałych", "Survivors' hall"), "scrap_shop": ("wasteland", "shop", "Złomowisko", "Scrapyard"),
    "scrap_fair": ("wasteland", "stalls", "Targ wymiany", "Swap market"), "scrap_tower": ("wasteland", "tower", "Wieża radiowa", "Radio post"), "scrap_gate": ("wasteland", "gate", "Brama osady", "Settlement gate"),
    "scrap_bridge": ("wasteland", "bridge", "Prowizoryczny most", "Makeshift bridge"), "scrap_buggy": ("wasteland", "roller", "Pancerny łazik", "Armoured buggy"),
}
for _key, (_era, _what, *_words) in NAMES.items():
    ORDER[_era] = (*ORDER[_era], _key)
    KIND_NAMES[_key] = tuple(_words)


def _add(key: str, era: str, what: str) -> None:
    make = MAKERS[what]
    afloat = what == "boat"
    biomes = ("ocean", "beach") if afloat else LOOKS[era].biomes

    @kind(key, biomes, "surface" if afloat else "ground")
    def build(b: Build) -> None:
        make(b, era)
    build.__doc__ = make.__doc__


for _key, (_era, _what, *_rest) in NAMES.items():
    _add(_key, _era, _what)
