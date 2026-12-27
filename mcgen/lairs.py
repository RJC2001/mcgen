"""Places where a spawner stands, each made to suit its monster."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .places import GREEN
from .shapes import blob
from .parts import Room, battlement, furnish, gable, ground, hip, house, lamp_post, surroundings


@dataclass(frozen=True)
class Lair:
    shape: str
    stone: str                         # material of walls
    mix: tuple                         # blocks of walls with weights
    floor: tuple
    accent: str
    litter: tuple = ()                 # what lies on the floor
    loot: str = "simple_dungeon"
    biomes: tuple = ()                 # where chance puts it
    tags: dict = field(default_factory=dict)


def _held(item: str) -> list:
    """What a monster has in its hand; the game arms only those that come without any settings."""
    return [{"id": "minecraft:" + item, "count": 1}, {}]


_MOSSY = (("cobblestone", 3), ("mossy_cobblestone", 4), ("stone", 1))
_BRICK = (("stone_bricks", 5), ("cracked_stone_bricks", 2), ("mossy_stone_bricks", 2))
_NETHER = (("nether_bricks", 6), ("cracked_nether_bricks", 2), ("red_nether_bricks", 1))
_BLACK = (("polished_blackstone_bricks", 4), ("cracked_polished_blackstone_bricks", 2), ("blackstone", 3),
          ("gilded_blackstone", .5))
_COLD = ("snowy", "taiga", "mountains")
_FIRE = ("nether_wastes", "crimson_forest", "basalt", "soul_valley")
_GREEN = GREEN + ("mountains", "beach", "mangrove", "lush_caves", "dripstone")

LAIRS = {
    "zombie": Lair("crypt", "mossy_cobblestone", _MOSSY, (("cobblestone", 2), ("coarse_dirt", 2), ("mossy_cobblestone", 2)),
                   "mossy_stone_bricks", ("zombie_head[rotation=2]", "cobweb", "decorated_pot"), biomes=_GREEN),
    "skeleton": Lair("crypt", "stone_bricks", _BRICK, (("stone_bricks", 2), ("gravel", 1), ("andesite", 1)), "polished_andesite",
                     ("skeleton_skull[rotation=6]", "bone_block", "cobweb", "candle[candles=2,lit=false]"), biomes=_GREEN),
    "husk": Lair("crypt", "sandstone", (("sandstone", 3), ("cut_sandstone", 2), ("smooth_sandstone", 1)),
                 (("sand", 2), ("smooth_sandstone", 2)), "red_sandstone", ("decorated_pot", "cobweb", "bone_block"),
                 "desert_pyramid", ("desert", "badlands")),
    "stray": Lair("den", "cobblestone", (("packed_ice", 4), ("snow_block", 3), ("blue_ice", 1)),
                  (("packed_ice", 2), ("snow_block", 2)), "diorite", ("skeleton_skull[rotation=6]", "bone_block",
                                                                     "blue_ice"), "igloo_chest", _COLD),
    "bogged": Lair("den", "mud_bricks", (("mud", 3), ("moss_block", 3), ("packed_mud", 2), ("mossy_cobblestone", 1)),
                   (("mud", 3), ("moss_block", 1)), "mud_bricks", ("skeleton_skull[rotation=6]", "bone_block",
                                                                  "brown_mushroom_block"), biomes=("swamp", "mangrove")),
    "wither_skeleton": Lair("crypt", "nether_bricks", _NETHER, (("soul_sand", 2), ("nether_bricks", 2), ("soul_soil", 1)),
                            "red_nether_bricks", ("wither_skeleton_skull[rotation=6]", "bone_block",
                                                  "candle[candles=3,lit=false]"), "nether_bridge", _FIRE),
    "drowned": Lair("pool", "mossy_stone_bricks", (("mossy_stone_bricks", 3), ("stone_bricks", 2), ("cracked_stone_bricks", 1)),
                    (("gravel", 2), ("sand", 1), ("clay", 1)), "prismarine", (), "underwater_ruin_big",
                    ("beach", "swamp", "mangrove", "jungle")),
    "guardian": Lair("pool", "prismarine_bricks", (("prismarine_bricks", 3), ("prismarine", 3)),
                     (("prismarine", 2), ("dark_prismarine", 1)), "dark_prismarine", (), "buried_treasure", ("beach",)),
    "spider": Lair("den", "cobblestone", (("cobblestone", 3), ("dirt", 2), ("coarse_dirt", 2), ("mossy_cobblestone", 1)),
                   (("coarse_dirt", 2), ("dirt", 1), ("gravel", 1)), "cobblestone", ("cobweb", "cobweb", "bone_block"),
                   biomes=_GREEN),
    "cave_spider": Lair("mine", "cobblestone", (("stone", 5), ("andesite", 1), ("cobblestone", 1), ("coal_ore", .3),
                                                ("iron_ore", .2)), (("gravel", 1), ("stone", 2)), "cobblestone",
                        ("cobweb", "cobweb"), "abandoned_mineshaft", ("mountains", "badlands", "dripstone", "taiga")),
    "creeper": Lair("face", "mossy_cobblestone", (("lime_terracotta", 3), ("green_terracotta", 2), ("moss_block", 2)), (("coarse_dirt", 2), ("moss_block", 1)),
                    "mossy_cobblestone", ("tnt", "cobweb"), biomes=_GREEN),
    "silverfish": Lair("crypt", "stone_bricks", (("stone_bricks", 3), ("infested_stone_bricks", 2), ("mossy_stone_bricks", 1),
                                                 ("infested_cracked_stone_bricks", 1)), (("stone_bricks", 2),
                                                                                       ("infested_cobblestone", 1)),
                       "stone_bricks", ("bookshelf", "cobweb", "iron_bars"), "stronghold_corridor", ("mountains", "plains", "dripstone")),
    "slime": Lair("den", "mossy_cobblestone", (("moss_block", 3), ("slime_block", 2), ("mossy_cobblestone", 2)),
                  (("slime_block", 1), ("moss_block", 2), ("mud", 1)), "mossy_cobblestone", ("slime_block",),
                  biomes=("swamp", "lush_caves", "jungle")),
    "magma_cube": Lair("den", "blackstone", (("basalt", 3), ("magma_block", 1.5), ("blackstone", 3)),
                       (("magma_block", 1), ("blackstone", 2)), "polished_blackstone", ("magma_block",),
                       "bastion_other", ("basalt", "nether_wastes")),
    "blaze": Lair("altar", "nether_bricks", _NETHER, (("nether_bricks", 3), ("cracked_nether_bricks", 1)),
                  "red_nether_bricks", (), "nether_bridge", _FIRE),
    "ghast": Lair("altar", "polished_blackstone_bricks", (("bone_block", 1), ("polished_blackstone_bricks", 4)),
                  (("soul_soil", 2), ("soul_sand", 1)), "blackstone", (), "nether_bridge", ("soul_valley", "nether_wastes")),
    "enderman": Lair("hall", "end_stone_bricks", (("end_stone_bricks", 4), ("end_stone", 1)), (("end_stone", 1), ("purpur_block", 2)),
                     "purpur_block", ("cobweb",), "end_city_treasure", ("end", "warped_forest")),
    "witch": Lair("hut", "mossy_cobblestone", _MOSSY, (("spruce_planks", 1),), "mossy_cobblestone", (), "simple_dungeon",
                  ("swamp", "mangrove", "dark_forest", "mushroom")),
    "pillager": Lair("outpost", "cobblestone", _MOSSY, (("dark_oak_planks", 1),), "cobblestone", (), "pillager_outpost",
                     ("plains", "savanna", "taiga", "snowy", "desert", "cherry")),
    "vindicator": Lair("manor", "cobblestone", _MOSSY, (("dark_oak_planks", 1),), "cobblestone", (), "woodland_mansion",
                       ("dark_forest", "pale_garden", "forest")),
    "piglin": Lair("altar", "polished_blackstone_bricks", _BLACK, _BLACK, "polished_blackstone", ("gold_block",),
                   "bastion_treasure", ("crimson_forest", "nether_wastes", "basalt"),
                   {"IsImmuneToZombification": True, "HandItems": _held("golden_sword")}),
    "zombified_piglin": Lair("altar", "blackstone", (("netherrack", 3), ("blackstone", 2), ("magma_block", .7), ("nether_bricks", 1)),
                             (("netherrack", 3), ("magma_block", .5)), "polished_blackstone_bricks", ("crying_obsidian",),
                             "ruined_portal", ("nether_wastes", "crimson_forest", "badlands")),
    "hoglin": Lair("den", "blackstone", (("netherrack", 3), ("nether_wart_block", 3), ("blackstone", 1)),
                   (("crimson_nylium", 2), ("netherrack", 1)), "polished_blackstone", ("bone_block", "nether_wart_block"),
                   "bastion_hoglin_stable", ("crimson_forest",), {"IsImmuneToZombification": True}),
    "evoker": Lair("manor", "cobblestone", _MOSSY, (("dark_oak_planks", 1),), "cobblestone", (), "woodland_mansion",
                   ("dark_forest", "pale_garden")),
    "shulker": Lair("hall", "purpur_block", (("purpur_block", 4), ("end_stone_bricks", 2)), (("purpur_block", 2), ("end_stone_bricks", 1)),
                    "end_stone_bricks", ("purple_shulker_box",), "end_city_treasure", ("end",)),
    "warden": Lair("crypt", "deepslate_bricks", (("deepslate_bricks", 3), ("deepslate_tiles", 2), ("sculk", 2), ("cracked_deepslate_bricks", 1)),
                   (("sculk", 3), ("deepslate_tiles", 1)), "polished_deepslate", ("sculk_shrieker", "candle[candles=2,lit=true]", "sculk_catalyst"),
                   "ancient_city", ("deep_dark",)),
    "breeze": Lair("hall", "tuff_bricks", (("tuff_bricks", 4), ("polished_tuff", 2), ("waxed_oxidized_cut_copper", 1)),
                   (("polished_tuff", 2), ("chiseled_tuff_bricks", .4), ("waxed_cut_copper", .8)), "polished_tuff",
                   ("decorated_pot", "waxed_copper_block"), "trial_chambers/corridor", ("mountains", "dripstone", "savanna", "deep_dark")),
    "zombie_villager": Lair("manor", "cobblestone", _MOSSY, (("oak_planks", 1),), "cobblestone", (), "simple_dungeon",
                            ("plains", "forest", "birch_forest", "taiga", "savanna", "snowy", "swamp", "desert")),
    "zombie_horse": Lair("paddock", "mossy_cobblestone", _MOSSY, (("coarse_dirt", 3), ("podzol", 1)), "mossy_cobblestone",
                         ("hay_block", "bone_block"), biomes=("plains", "savanna", "forest", "dark_forest")),
    "skeleton_horse": Lair("paddock", "stone_bricks", _BRICK, (("coarse_dirt", 2), ("gravel", 2)), "polished_andesite",
                           ("bone_block", "skeleton_skull[rotation=6]"), biomes=("plains", "savanna", "taiga", "snowy", "mountains")),
    "parched": Lair("crypt", "sandstone", (("cut_sandstone", 3), ("sandstone", 3), ("bone_block", .5)), (("sand", 1), ("sandstone", 2)), "smooth_sandstone",
                    ("skeleton_skull[rotation=6]", "bone_block", "decorated_pot"), "desert_pyramid", ("desert",)),
    "camel_husk": Lair("paddock", "sandstone", (("sandstone", 3), ("cut_sandstone", 2)), (("sand", 1), ("sandstone", 1)), "cut_sandstone",
                       ("bone_block", "hay_block"), "desert_pyramid", ("desert", "badlands")),
    "elder_guardian": Lair("pool", "dark_prismarine", (("dark_prismarine", 3), ("prismarine_bricks", 3)), (("prismarine", 2), ("dark_prismarine", 1)),
                           "gold_block", (), "buried_treasure", ("beach",)),
    "zombie_nautilus": Lair("pool", "prismarine_bricks", (("prismarine", 3), ("mossy_stone_bricks", 2), ("dead_brain_coral_block", 1)),
                            (("sand", 2), ("gravel", 1)), "prismarine_bricks", (), "shipwreck_treasure", ("beach",)),
    "phantom": Lair("roost", "stone_bricks", _BRICK, (("stone_bricks", 2), ("cobblestone", 1)), "polished_andesite", ("cobweb", "bone_block"),
                    biomes=("mountains", "plains", "taiga", "snowy", "savanna", "beach", "forest")),
    "creaking": Lair("heartwood", "pale_oak", (("pale_oak_wood", 1),), (("pale_moss_block", 3), ("resin_block", 1)), "resin_bricks", ("resin_block",),
                     "woodland_mansion", ("pale_garden",)),
    "vex": Lair("hall", "polished_diorite", (("polished_diorite", 3), ("calcite", 2), ("light_blue_stained_glass", .6)), (("gray_wool", 1), ("dark_oak_planks", 2)),
                "polished_andesite", ("bookshelf",), "woodland_mansion", ("dark_forest", "pale_garden", "forest")),
    "ravager": Lair("paddock", "cobblestone", _MOSSY, (("coarse_dirt", 2), ("dirt", 1)), "dark_oak", ("hay_block", "bone_block"), "pillager_outpost",
                    ("plains", "savanna", "taiga", "dark_forest", "snowy")),
    "endermite": Lair("den", "end_stone_bricks", (("end_stone", 4), ("purpur_block", 1), ("end_stone_bricks", 2)), (("end_stone", 2), ("purple_terracotta", 1)),
                      "purpur_block", ("cobweb", "purpur_block"), "end_city_treasure", ("end", "warped_forest")),
    "piglin_brute": Lair("hall", "polished_blackstone_bricks", (*_BLACK, ("gilded_blackstone", .7)), _BLACK, "gold_block", ("gold_block",), "bastion_treasure",
                         ("nether_wastes", "crimson_forest", "soul_valley", "warped_forest"),
                         {"IsImmuneToZombification": True, "HandItems": _held("golden_axe")}),
    "zoglin": Lair("den", "blackstone", (("warped_wart_block", 1), ("netherrack", 3), ("bone_block", .5), ("blackstone", 2)), (("soul_soil", 2), ("netherrack", 1)),
                   "polished_blackstone", ("bone_block",), "bastion_hoglin_stable", ("nether_wastes", "crimson_forest", "soul_valley")),
    "sulfur_cube": Lair("den", "sulfur", (("sulfur", 4), ("cinnabar", 2), ("sulfur_bricks", 1)), (("sulfur", 2), ("cinnabar", 1), ("magma_block", .3)),
                        "polished_cinnabar", ("sulfur", "chiseled_sulfur"), "simple_dungeon", ("sulfur_caves",)),
    "spider_jockey": Lair("den", "cobblestone", (("cobblestone", 3), ("bone_block", .7), ("stone", 2), ("mossy_cobblestone", 1)),
                          (("gravel", 2), ("coarse_dirt", 1)), "polished_andesite", ("cobweb", "bone_block", "skeleton_skull[rotation=6]"), biomes=_GREEN,
                          tags={"id": "minecraft:spider", "Passengers": [{"id": "minecraft:skeleton", "HandItems": _held("bow")}]}),
    "chicken_jockey": Lair("paddock", "mossy_cobblestone", _MOSSY, (("coarse_dirt", 2), ("podzol", 1)), "mossy_cobblestone", ("hay_block",),
                           biomes=("plains", "forest", "birch_forest", "taiga", "savanna", "swamp", "cherry"),
                           tags={"id": "minecraft:chicken", "IsChickenJockey": True, "Passengers": [{"id": "minecraft:zombie", "IsBaby": True}]}),
    "baby_zombie": Lair("crypt", "cobblestone", (("cobblestone", 4), ("mossy_cobblestone", 1), ("oak_planks", 1)), (("coarse_dirt", 2), ("cobblestone", 1)), "mossy_cobblestone",
                        ("zombie_head[rotation=2]", "cobweb", "decorated_pot"), biomes=("plains", "forest", "birch_forest", "taiga", "savanna", "swamp"), tags={"id": "minecraft:zombie", "IsBaby": True}),
    "charged_creeper": Lair("face", "mossy_cobblestone", (("lime_concrete", 3), ("light_blue_stained_glass", 1), ("sea_lantern", .5), ("green_concrete", 2)), (("coarse_dirt", 2), ("moss_block", 1)),
                            "mossy_cobblestone", ("tnt", "cobweb"), biomes=_GREEN, tags={"id": "minecraft:creeper", "powered": True}),
    "frostbite": Lair("den", "cobblestone", (("packed_ice", 4), ("snow_block", 2), ("packed_ice_bricks", 2)), (("packed_ice", 2), ("snow_block", 2)), "diorite", ("zombie_head[rotation=2]", "blue_ice", "cobweb"),
                      "igloo_chest", ("ice_caves",)),
}


@kind("spawner")
def spawner(b: Build) -> None:
    lair = LAIRS[b.mob]
    SHAPES[lair.shape](b, lair)


def _spawner(b: Build, lair: Lair, x, y, z) -> None:
    b.spawner(x, y, z, b.mob, **lair.tags)


def _litter(b: Build, lair: Lair, room: Room, many: int) -> None:
    for _ in range(many):
        spot = room.place()
        if spot and lair.litter:
            x, z, way = spot
            thing = b.rng.choice(lair.litter)
            b.set(x, room.y, z, State(thing, (("facing", way),)) if thing == "decorated_pot" else thing)


def crypt(b: Build, lair: Lair) -> None:
    """A tomb on the ground and a stair down to the chamber."""
    r, half = b.pick(4, 5, 7), b.pick(3, 4, 5)
    walls, floor = list(lair.mix), list(lair.floor)
    bottom = -7
    z1, z0 = 0, -2 * r                     # the chamber, north of the stair
    b.fill(-half - 2, bottom, z0 - 2, half + 2, -2, z1, walls)
    b.fill(-half - 1, bottom + 1, z0 - 1, half + 1, bottom + 4, z1 - 1, "air")
    b.fill(-half - 1, bottom, z0 - 1, half + 1, bottom, z1 - 1, floor)
    for x in (-half, half):                # pillars along both sides with arches
        for z in range(z0, z1, 4):
            b.fill(x, bottom + 1, z, x, bottom + 4, z, B.full(lair.accent))
            b.set(x - (1 if x > 0 else -1), bottom + 4, z, b.stair(lair.stone, "east" if x > 0 else "west", "top"))
    cz = (z0 + z1) // 2
    b.fill(-1, bottom, cz - 1, 1, bottom, cz + 1, B.full(lair.accent))
    _spawner(b, lair, 0, bottom + 1, cz)
    room = Room(b, -half - 1, z0 - 1, half + 1, z1 - 1, bottom + 1, 4)
    room.keep(0, z1 - 1, 1)
    # coffins against the back wall and the loot between them
    for x in (-half + 1, half - 1):
        if abs(x) > 1:
            b.set(x, bottom + 1, z0 - 1, B.full(lair.accent))
            b.set(x, bottom + 1, z0, b.slab(lair.accent))
            room.keep(x, z0 - 1), room.keep(x, z0)
    b.chest(0, bottom + 1, z0 - 1, "south", lair.loot)
    room.keep(0, z0 - 1)
    spot = room.place()
    if spot:
        b.chest(spot[0], bottom + 1, spot[1], spot[2], lair.loot)
    _litter(b, lair, room, b.pick(5, 7, 11))
    for x, z in ((-half - 1, z0 - 1), (half + 1, z0 - 1), (-half - 1, z1 - 1), (half + 1, z1 - 1)):
        if b.chance(.7):
            b.set(x, bottom + 4, z, "cobweb")
    # the stair
    for i in range(0, 8):
        y, z = bottom + i, i - 1
        b.fill(-2, y - 1 if y > bottom else y, z, 2, y + 5, z, walls, keep=True)
        for x in (-1, 0, 1):
            b.set(x, y, z, b.stair(lair.stone, "south") if i else b.mix(floor))
            for yy in range(y + 1, y + 5):
                b.set(x, yy, z, "air")
    # the tomb above it
    zz0, zz1 = 1, 10
    b.fill(-3, 0, zz0, 3, 0, zz1, walls, keep=True)
    b.ring(-3, zz0, 3, zz1, 1, 4, walls)
    for x in range(-2, 3):
        for z in range(zz0 + 1, zz1):
            if b.get(x, 0, z).name == "air" and z > 6:
                b.set(x, 0, z, b.mix(floor))
            for y in range(1, 5):
                b.set(x, y, z, "air")
    for x in (-2, 2):
        b.fill(x, 0, 2, x, 0, 6, B.full(lair.accent))
        for z in range(2, 6):
            b.set(x, 1, z, b.fence(lair.stone))
    b.set(0, 0, 7, B.full(lair.accent))
    for x in (-3, 3):
        for z in (zz0, zz1):
            b.fill(x, 0, z, x, 5, z, B.full(lair.accent))
    for x in (-1, 0, 1):
        for y in (1, 2, 3):
            b.set(x, y, zz1, "air" if not (x and y == 3) else b.stair(lair.stone, "west" if x < 0 else "east", "top"))
    if b.style.flat or b.chance(.3):
        b.fill(-3, 5, zz0, 3, 5, zz1, walls)
        battlement(b, -3, zz0, 3, zz1, 6, lair.stone)
    else:
        gable(b, -3, zz0, 3, zz1, 5, lair.stone, lair.accent, walls, along="z", over=1)
    for x in (-2, 2):
        b.torch(x, 3, zz1 + 1, "south")
    b.entry = (0, zz1 + 1)
    surroundings(b, 3, lamps=0)
    for x, z in ((-5, 8), (5, 8), (-5, 5), (5, 5)):        # old graves
        if b.get(x, 1, z).name in ("air", *B.PLANTS) and B.is_full(b.get(x, 0, z).name):
            b.set(x, 1, z, b.fence(lair.stone))


def _mound(b: Build, lair: Lair, r: int, squash: float = .8) -> tuple:
    """A hollow hill; tells the inner radius and the free height."""
    phases = [(b.rng.uniform(0, 6.3), k) for k in (2, 3, 5)]
    inner = r - 1.7
    ground(b, -r - 2, -r - 2, r + 2, r + 2)
    walls = list(lair.mix)
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            a = math.atan2(z, x)
            bump = .45 * sum(math.sin(a * k + p) for p, k in phases) / 1.7
            for y in range(0, math.ceil(r * squash) + 2):
                d = math.sqrt(x * x + z * z + (y / squash) ** 2)
                if d <= r + bump:
                    if y == 0:
                        b.set(x, y, z, b.mix(list(lair.floor)) if d < inner else b.mix(walls))
                    elif d < inner:
                        b.set(x, y, z, "air")
                    else:
                        b.set(x, y, z, b.mix(walls))
    for z in range(int(inner) - 1, r + 2):                 # the way in
        for x in range(-2, 3):
            for y in range(1, 5):
                if abs(x) <= 1 and y <= 3 - (abs(x) == 1):
                    b.set(x, y, z, "air")
        if (0, 0, z) in b.cells:
            for x in (-1, 0, 1):
                b.set(x, 0, z, b.mix(list(lair.floor)))
    return inner, int(inner * squash)


def den(b: Build, lair: Lair) -> None:
    r = b.pick(6, 8, 11)
    inner, high = _mound(b, lair, r)
    b.set(0, 0, -1, B.full(lair.accent))
    _spawner(b, lair, 0, 1, -1)
    q = int(inner * .72)
    room = Room(b, -q, -q, q, q, 1, 3)
    room.keep(0, q, 1)
    room.keep(0, -1, 1)
    b.chest(0, 1, -int(inner) + 1, "south", lair.loot)
    b.set(0, 0, -int(inner) + 1, B.full(lair.accent))
    _litter(b, lair, room, b.pick(5, 9, 14))
    spikes = {"stray": "packed_ice", "frostbite": "packed_ice", "magma_cube": "basalt", "hoglin": "nether_wart_block", "zoglin": "bone_block", "sulfur_cube": "yellow_terracotta", "endermite": "purpur_block"}.get(b.mob, "")
    for x in range(-int(inner), int(inner) + 1):           # things hang from the ceiling
        for z in range(-int(inner), int(inner) + 1):
            if not b.chance(.16) or (x, z) == (0, -1) or abs(x) <= 1 and z > 0:
                continue
            for y in range(1, high + 3):
                if b.empty(x, y, z) and B.is_full(b.get(x, y + 1, z).name) and y > 2:
                    if spikes:
                        b.set(x, y, z, spikes)
                    elif b.mob == "slime":
                        b.set(x, y, z, "slime_block")
                    elif b.mob in ("spider", "spider_jockey"):
                        b.set(x, y, z, "cobweb")
                        if b.chance(.4) and y > 3:
                            b.set(x, y - 1, z, "cobweb")
                    else:
                        b.set(x, y, z, "hanging_roots")
                    break
    if b.mob in ("spider", "spider_jockey"):                  # eggs wrapped in webs
        for x, z in ((-2, -2), (2, -3), (3, 1)):
            if b.empty(x, 1, z) and B.is_full(b.get(x, 0, z).name):
                b.set(x, 1, z, "white_wool")
                b.set(x, 2, z, "cobweb")
        for x in (-2, 2):
            b.set(x, 2, r, "cobweb", keep=True)
    b.entry = (0, r + 1)
    _fringe(b)


def _fringe(b: Build) -> None:
    """Plants and lights around a den."""
    z1 = b.bounds()[5]
    for s in (-1, 1):
        x, z = 3 * s, z1 - 1
        if (x, 0, z) in b.cells and b.get(x, 1, z).name in ("air", *B.PLANTS) and B.is_full(b.get(x, 0, z).name):
            lamp_post(b, x, z, 2)
    b.entry = None


def mine(b: Build, lair: Lair) -> None:
    """A hill with a gallery on wooden props and a rail."""
    r = b.pick(6, 8, 11)
    inner, _ = _mound(b, lair, r, .75)
    wood = "dark_oak" if b.style.family == "badlands" else "oak"
    for z in range(-int(inner), r + 1):
        if abs(z) % 3 == 0 and z != 0:
            tall = 3
            for x in (-2, 2):
                if B.is_full(b.get(x, 0, z).name):
                    b.fill(x, 1, z, x, tall - 1, z, wood + "_fence")
                    b.set(x, tall, z, wood + "_planks")
            for x in (-1, 0, 1):
                b.set(x, tall, z, wood + "_planks")
            if z > inner - 1:
                b.set(-1, 2, z, "air")
        if z > 0 and b.chance(.8):
            b.set(0, 1, z, "rail[shape=north_south]")
    _spawner(b, lair, 0, 1, -2)
    for x in range(-2, 3):                 # a cocoon of webs
        for y in range(1, 4):
            for z in range(-4, 1):
                if b.empty(x, y, z) and b.chance(.55) and max(abs(x), abs(z + 2)) == 1:
                    b.set(x, y, z, "cobweb")
    b.chest(int(inner) - 2, 1, -1, "west", lair.loot)
    b.barrel(-int(inner) + 2, 1, 1, "up", lair.loot)
    q = int(inner * .7)
    room = Room(b, -q, -q, q, q, 1, 3)
    for z in range(-1, q + 1):
        room.keep(0, z)
    _litter(b, lair, room, b.pick(3, 6, 9))
    _fringe(b)


def face(b: Build, lair: Lair) -> None:
    """The head of a creeper with a door for a mouth."""
    k = b.pick(4, 5, 7)
    side = 2 * k
    walls = list(lair.mix)
    b.fill(-k, 0, 0, k, side, side, walls)
    b.fill(-k + 1, 1, 1, k - 1, side - 1, side - 1, "air")
    b.fill(-k + 1, 0, 1, k - 1, 0, side - 1, list(lair.floor))
    for x in range(-k, k + 1):             # the face is eight by eight
        for y in range(0, side + 1):
            px, py = int(min(7, (x + k) / (side + 1) * 8)), int(min(7, y / (side + 1) * 8))
            eyes = py in (4, 5) and px in (1, 2, 5, 6)
            mouth = (px in (3, 4) and py in (1, 2, 3)) or (px in (2, 5) and py in (0, 1, 2))
            if eyes or mouth:
                b.set(x, y, side, "black_concrete")
                b.set(x, y, side - 1, "black_wool" if eyes else "air")
    for x in (-1, 0, 1):
        for y in (1, 2, 3):
            b.set(x, y, side, "air")
    b.fill(-1, 0, side, 1, 0, side, "black_concrete")
    cz = k - 1
    b.set(0, 0, cz, "mossy_cobblestone")
    _spawner(b, lair, 0, 1, cz)
    b.chest(0, 1, 1, "south", lair.loot)
    if b.size != "small":
        b.chest(-k + 1, 1, cz, "east", lair.loot)
    room = Room(b, -k + 1, 1, k - 1, side - 1, 1, side - 2)
    room.keep(0, side - 1, 1)
    room.keep(0, cz, 1)
    _litter(b, lair, room, b.pick(3, 5, 8))
    b.entry = (0, side + 1)
    surroundings(b, 3, trees=1, lamps=2)


def pool(b: Build, lair: Lair) -> None:
    """A sunken court full of water with ruins in it."""
    r = b.pick(5, 7, 10)
    deep = b.pick(5, 6, 8)
    walls = list(lair.mix)
    b.fill(-r - 1, -deep, -r - 1, r + 1, 0, r + 1, walls)
    b.fill(-r, -deep + 1, -r, r, -1, r, "water")
    b.fill(-r, 0, -r, r, 0, r, "air")
    b.fill(-r, -deep, -r, r, -deep, r, list(lair.floor))
    for x in range(-r - 1, r + 2):         # a rim of slabs
        for z in range(-r - 1, r + 2):
            if x in (-r - 1, r + 1) or z in (-r - 1, r + 1):
                if b.chance(.75):
                    b.set(x, 1, z, b.slab(lair.stone))
    b.fill(-1, -deep + 1, -1, 1, -deep + 1, 1, B.full(lair.accent))
    _spawner(b, lair, 0, -deep + 2, 0)
    for x in (-r + 2, r - 2):              # broken columns
        for z in (-r + 2, r - 2):
            top = b.rng.randint(-2, 4)
            b.fill(x, -deep + 1, z, x, top, z, walls)
            if top > 1:
                b.set(x, top + 1, z, b.slab(lair.accent))
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                b.set(x + dx, -deep + 1, z + dz, B.full(lair.accent))
    for x, z in ((0, -r), (-r, 0), (r, 0)):                # loot in niches
        way = "south" if z < 0 else "east" if x < 0 else "west"
        if (x, z) == (0, -r) or b.size == "large":
            b.chest(x, -deep + 1, z, way, lair.loot)
        side = (1, 0) if z else (0, 1)
        for s in (-1, 1):
            b.fill(x + side[0] * s, -deep + 1, z + side[1] * s, x + side[0] * s, -deep + 3, z + side[1] * s,
                   B.full(lair.accent))
            b.set(x + side[0] * s, -deep + 4, z + side[1] * s, "sea_lantern")
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if b.get(x, -deep + 1, z).name == "water" and b.chance(.22):
                if b.chance(.75):
                    b.set(x, -deep + 1, z, "seagrass")
                else:
                    b.set(x, -deep + 1, z, "sea_pickle[pickles=%d,waterlogged=true]" % b.rng.randint(1, 4))
    if "guardian" in b.mob:                # an arch over the water
        for x in range(-r - 1, r + 2):
            y = 1 + round(math.sqrt(max(0, 1 - (x / (r + 1.4)) ** 2)) * b.pick(4, 5, 7))
            b.fill(x, y, 0, x, y + 1, 0, walls)
            if x in (-r - 1, r + 1):
                b.fill(x, 1, 0, x, y, 0, walls)
        b.set(0, max(p[1] for p in b.cells if p[0] == 0 and p[2] == 0), 0, "sea_lantern")
    for y in range(-3, 1):
        b.set(0, y, r, "ladder[facing=north,waterlogged=%s]" % ("true" if y < 0 else "false"))
    b.set(0, 1, r + 1, b.slab(lair.stone))
    b.entry = (0, r + 2)
    surroundings(b, 3, lamps=2)


def altar(b: Build, lair: Lair) -> None:
    """Steps up to a platform with pillars, chains and a spawner in the middle."""
    r = b.pick(5, 7, 10)
    tiers = b.pick(1, 2, 3)
    walls = list(lair.mix)
    ground(b, -r - 2, -r - 2, r + 2, r + 2)
    for t in range(tiers):
        k = r - 2 * t
        b.fill(-k, 0, -k, k, t, k, walls)
        for x in range(-k, k + 1):
            for z in range(-k, k + 1):
                if x in (-k, k) or z in (-k, k):
                    way = "south" if z == -k else "north" if z == k else "east" if x == -k else "west"
                    b.set(x, t + 1, z, b.stair(lair.stone, way))
        b.fill(-k + 1, t + 1, -k + 1, k - 1, t + 1, k - 1, walls)
    top, k = tiers, r - 2 * (tiers - 1) - 1
    b.fill(-k, top, -k, k, top, k, list(lair.floor))
    b.ring(-k, -k, k, k, top, top, B.full(lair.accent))
    high = b.pick(5, 7, 9)
    fence = b.fence(lair.stone) if b.mob != "blaze" else "nether_brick_fence"
    for x in (-k, k):
        for z in (-k, k):
            b.fill(x, top + 1, z, x, top + high, z, walls)
            b.set(x, top + 1, z, B.full(lair.accent))
            b.set(x, top + high, z, B.full(lair.accent))
            b.set(x, top + high + 1, z, "soul_campfire[lit=true]" if b.mob in ("ghast",) else "campfire[lit=true]")
            sx, sz = -1 if x > 0 else 1, -1 if z > 0 else 1
            b.set(x + sx, top + high, z, b.stair(lair.stone, "east" if x > 0 else "west", "top"))
            b.set(x, top + high, z + sz, b.stair(lair.stone, "south" if z > 0 else "north", "top"))
    if b.mob != "ghast":                   # beams with chains; a ghast needs the room
        for i in range(-k + 1, k):
            for x, z, axis in ((i, -k, 0), (i, k, 0), (-k, i, 1), (k, i, 1)):
                b.set(x, top + high + 1, z, b.slab(lair.stone))
                b.set(x, top + high, z, B.full(lair.stone), keep=True)
        for x, z in ((-k, 0), (k, 0), (0, -k), (0, k)):
            for y in range(top + high - 1, top + high - 3, -1):
                b.set(x, y, z, "chain[axis=y]")
            b.set(x, top + high - 3, z, "soul_lantern[hanging=true]" if b.style.light == "soul_lantern" else
                  "lantern[hanging=true]")
    for i in range(-k + 1, k):             # a parapet with gaps for the steps
        for x, z in ((i, -k), (i, k), (-k, i), (k, i)):
            if abs(i) > 1:
                b.set(x, top + 1, z, fence)
    b.set(0, top + 1, 0, B.full(lair.accent))
    _spawner(b, lair, 0, top + 2, 0)
    for x, z in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        b.set(x, top + 1, z, b.stair(lair.stone, "east" if x < 0 else "west" if x else "south" if z < 0 else "north"))
    q = k - 1
    for x in (-q, q):
        for z in (-q, q):
            if q > 2:
                b.set(x, top, z, "lava" if b.mob in ("blaze", "zombified_piglin") else
                      "soul_sand" if b.mob == "ghast" else "gilded_blackstone")
                if b.mob == "ghast":
                    b.set(x, top + 1, z, "nether_wart[age=3]")
                elif lair.litter:
                    b.set(x, top + 1, z, b.rng.choice(lair.litter))
    b.chest(0, top + 1, -k + 1, "south", lair.loot)
    if b.size == "large":
        b.chest(-k + 1, top + 1, 0, "east", lair.loot)
        b.chest(k - 1, top + 1, 0, "west", lair.loot)
    b.entry = None


def hall(b: Build, lair: Lair) -> None:
    """A dark round hall under a dome."""
    r = b.pick(6, 8, 11)
    walls = list(lair.mix)
    ground(b, -r - 2, -r - 2, r + 2, r + 2)
    b.disc(0, 0, r, 0, 0, list(lair.floor))
    side = b.pick(3, 4, 4)
    b.disc(0, 0, r, 1, side, walls, inner=r - 1)
    b.disc(0, 0, r - 1, 1, side, "air")
    b.disc(0, 0, r + .8, side + 1, side + 1, b.slab(lair.accent))
    for y in range(0, int(r * .75) + 1):
        far = math.sqrt(max(0, 1 - (y / (r * .75 + .6)) ** 2)) * r
        nxt = math.sqrt(max(0, 1 - ((y + 1) / (r * .75 + .6)) ** 2)) * r if y + 1 <= r * .75 + .6 else -1
        b.disc(0, 0, far, side + 1 + y, side + 1 + y, "air")
        b.disc(0, 0, far, side + 1 + y, side + 1 + y, walls if y % 3 else B.full(lair.accent),
               inner=max(-1, min(nxt - .6, far - 1)))
    n = 8
    for i in range(n):                     # pillars outside and inside
        a = 2 * math.pi * (i + .5) / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 0, z, x, side + 2, z, B.full(lair.accent))
        x, z = round(math.cos(a) * (r - 3)), round(math.sin(a) * (r - 3))
        if b.size != "small":
            b.fill(x, 1, z, x, side, z, "purpur_pillar[axis=y]" if b.mob == "enderman" else B.full(lair.stone))
    b.disc(0, 0, 1.6, 0, 0, "crying_obsidian" if b.mob == "enderman" else "waxed_oxidized_copper" if b.mob == "breeze" else B.full(lair.accent))
    b.set(0, 1, 0, "obsidian" if b.mob == "enderman" else "chiseled_tuff" if b.mob == "breeze" else B.full(lair.stone))
    _spawner(b, lair, 0, 2, 0)
    for y in (1, 2, 3):
        for x in (-1, 0, 1):
            for z in (r - 1, r, r + 1):
                b.set(x, y, z, "air" if not (y == 3 and x and z == r) else
                      b.stair(lair.stone, "west" if x < 0 else "east", "top"))
    b.chest(0, 1, -r + 2, "south", lair.loot)
    if b.size != "small":
        b.chest(-r + 2, 1, 0, "east", lair.loot)
        b.chest(r - 2, 1, 0, "west", lair.loot)
    for s in (-1, 1):
        if b.mob == "breeze":
            b.set(s * 2, 1, -r + 3, "decorated_pot[facing=south]")
        else:
            b.set(s * 2, 1, -r + 3, b.fence(lair.stone))
    b.entry = (0, r + 1)
    surroundings(b, 1, lamps=2)


def hut(b: Build, lair: Lair) -> None:
    """A hut on stilts; the spawner stands among kettles and mushrooms."""
    w, d = b.pick((6, 6), (8, 8), (10, 10))
    y = b.pick(2, 3, 4)
    liquid = "lava" if b.style.hot else "water"
    for x in range(-3, w + 4):             # a marsh below
        for z in range(-3, d + 5):
            far = ((x - w / 2) / (w / 2 + 3.5)) ** 4 + ((z - d / 2 - .5) / (d / 2 + 4)) ** 4
            if far <= 1:
                wet = far < .75 and math.sin(x * .9) + math.cos(z * .8) > -.2
                b.set(x, -1, z, "clay" if not b.style.hot else b.style.under)
                b.set(x, 0, z, liquid if wet else b.style.ground)
                if wet and not b.style.hot and b.chance(.13):
                    b.set(x, 1, z, "lily_pad")
    wood = "spruce" if not b.style.hot else b.style.floor
    b.fill(0, y, 0, w, y, d + 1, wood + "_planks")
    for x in (0, w):
        for z in (0, d):
            b.fill(x, -1, z, x, y + 4, z, "oak_log[axis=y]")
    b.ring(0, 0, w, d, y + 1, y + 4, wood + "_planks", keep=True)
    b.fill(1, y + 1, 1, w - 1, y + 4, d - 1, "air")
    mid = w // 2
    b.set(1 if w < 8 else 2, y + 2, d, "air")
    b.set(1 if w < 8 else 2, y + 2, d, wood + "_fence")
    b.door(mid, y + 1, d, wood=wood)
    for x in range(0, w + 1):
        if x != mid:
            b.set(x, y + 1, d + 1, wood + "_fence")
    hip(b, 0, 0, w, d, y + 5, wood, "dark_oak", steep=b.chance(.6))
    for i in range(y):                     # steps down
        b.set(mid, y - i, d + 2 + i, b.stair(wood, "north"))
        for low in range(0, y - i):
            b.set(mid, low, d + 2 + i, "oak_log[axis=y]" if i % 2 == 0 else wood + "_planks")
    room = Room(b, 1, 1, w - 1, d - 1, y + 1, 4)
    room.keep(mid, d - 1)
    room.keep(mid, d - 2)
    _spawner(b, lair, mid, y + 1, d // 2)
    room.keep(mid, d // 2)
    furnish(room, ["cauldron", "brewing_stand", "potted_red_mushroom", "chest:" + lair.loot, "crafting_table",
                   "shelf", "potted_brown_mushroom", "cobweb", "water_cauldron[level=2]", "carved_pumpkin[facing=south]",
                   *(["chest:" + lair.loot, "shelf"] if b.size == "large" else [])])
    b.entry = None
    surroundings(b, 1)


def outpost(b: Build, lair: Lair) -> None:
    """A tower of dark oak and cobblestone, as pillagers build them."""
    r, high = b.pick(3, 4, 5), b.pick(10, 14, 18)
    b.fill(-r, 0, -r, r, 4, r, list(lair.mix))
    b.fill(-r + 1, 1, -r + 1, r - 1, 4, r - 1, "air")
    b.fill(-r + 1, 5, -r + 1, r - 1, high, r - 1, "air")
    b.ring(-r, -r, r, r, 5, high, "birch_planks")
    for x in (-r, r):
        for z in (-r, r):
            b.fill(x, 0, z, x, high + 3, z, "dark_oak_log[axis=y]")
    levels = [y for y in range(5, high, 5)]
    for y in levels:
        b.ring(-r, -r, r, r, y, y, "dark_oak_planks", keep=False)
        b.fill(-r + 1, y, -r + 1, r - 1, y, r - 1, "dark_oak_planks")
        for i in (-r + 2, r - 2):
            for x, z in ((i, -r), (i, r), (-r, i), (r, i)):
                b.set(x, y + 2, z, "dark_oak_fence")
    b.fill(-r - 1, high, -r - 1, r + 1, high, r + 1, "dark_oak_planks")
    b.ring(-r - 1, -r - 1, r + 1, r + 1, high + 1, high + 1, "dark_oak_fence")
    for y in range(1, high + 1):
        b.set(-r + 1, y, -r + 1, "ladder[facing=south]")
        if not B.is_full(b.get(-r + 1, y, -r).name):
            b.set(-r + 1, y, -r, "birch_planks")
    hip(b, -r, -r, r, r, high + 4, "dark_oak", "cobblestone")
    b.ring(-r, -r, r, r, high + 3, high + 3, "dark_oak_log[axis=x]", keep=True)
    b.fill(0, high + 3, -r + 1, 0, high + 3, r - 1, "dark_oak_log[axis=z]")
    b.set(0, high + 2, 0, "lantern[hanging=true]")
    b.chest(r - 1, high + 1, r - 1, "west", lair.loot)
    b.door(0, 1, r, wood="dark_oak")
    _spawner(b, lair, 0, (levels[0] if levels else 0) + 1, 0)
    for i, y in enumerate([0, *levels]):
        room = Room(b, -r + 1, -r + 1, r - 1, r - 1, y + 1, 4)
        room.keep(-r + 1, -r + 1)
        room.keep(-r + 1, -r + 2)
        room.keep(0, r - 1)
        room.keep(0, 0, 1)
        furnish(room, ["barrel:" + lair.loot, "hay_block", "chest:" + lair.loot if i else "crafting_table",
                       "carved_pumpkin[facing=south]", "logs"])
    for s in (-1, 1):
        b.set(s * 2, 4, r + 1, "white_wall_banner[facing=south]")
        b.torch(s, 2, r + 1, "south")
    b.entry = (0, r + 1)
    surroundings(b, 3)
    x1 = b.bounds()[3]
    x, z = r + 3, r + 1                    # a cage
    if b.size != "small" and x + 2 <= x1:
        b.fill(x, 0, z - 2, x + 2, 0, z, "dark_oak_planks")
        b.ring(x, z - 2, x + 2, z, 1, 2, "dark_oak_fence")
        b.fill(x, 3, z - 2, x + 2, 3, z, "dark_oak_slab[type=bottom]")
        b.set(x + 1, 1, z - 1, "air")


def manor(b: Build, lair: Lair) -> None:
    """A house gone bad: boarded up, dark, with the spawner on the ground floor."""
    w, d = b.pick((8, 8), (12, 10), (16, 12))
    rooms = house(b, 0, 0, w, d, floors=b.pick(1, 2, 2), high=4, roof="side", stone_first=True, wall="dark_oak_planks")
    for pos, state in list(b.cells.items()):
        if state.name == b.style.glass:
            b.cells[pos] = State("dark_oak_planks" if b.chance(.6) else "iron_bars")
    room = rooms[0]
    x, z = w // 2, d // 2
    _spawner(b, lair, x, room.y, z)
    room.keep(x, z, 1)
    furnish(room, ["chest:" + lair.loot, "shelves", "banner:gray", "shelves", "barrel:" + lair.loot, "cobweb", "seat",
                   "banner:gray", "anvil", "target", "cobweb"])
    for up in rooms[1:]:
        furnish(up, ["bed:gray", "chest:" + lair.loot, "shelves", "bed:gray", "cobweb", "shelf", "cobweb", "logs"])
    surroundings(b, 3, trees=1, lamps=0)


def paddock(b: Build, lair: Lair) -> None:
    """A corral with a broken fence and a shed, long left alone."""
    w, d = b.pick((12, 11), (17, 15), (23, 20))
    wood = b.style.floor if not b.style.flat else "acacia"
    b.fill(0, 0, 0, w, 0, d, list(lair.floor))
    for x in range(w + 1):
        for z in range(d + 1):
            if (x in (0, w) or z in (0, d)) and abs(x - w // 2) > (1 if z == d else -1) and b.chance(.85):
                b.set(x, 1, z, b.fence(wood))
    for x in (0, w):
        for z in (0, d):
            b.fill(x, 1, z, x, 3, z, list(lair.mix)), b.lamp(x, 4, z)
    k = b.pick(5, 7, 10)                   # the shed
    b.fill(1, 1, 1, k, 4, 1, list(lair.mix))
    for x in (1, k):
        b.fill(x, 1, 2, x, 4, 4, list(lair.mix))
    b.fill(1, 5, 1, k, 5, 5, b.slab(wood)), b.fill(2, 0, 2, k - 1, 0, 4, B.full(wood))
    b.chest(2, 1, 2, "south", lair.loot), b.set(k - 1, 1, 2, "hay_block")
    if b.size == "large":
        b.chest(3, 1, 2, "south", lair.loot)
    x, z = w // 2 + 1, d // 2 + 2
    b.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, B.full(lair.accent))
    _spawner(b, lair, x, 1, z)
    room = Room(b, 1, 6, w - 1, d - 1, 1, 3)
    room.keep(x, z, 2), room.keep(w // 2, d - 1, 1)
    _litter(b, lair, room, b.pick(3, 5, 8))
    b.entry = (w // 2, d + 1)
    surroundings(b, 2, trees=1, lamps=0)


def heartwood(b: Build, lair: Lair) -> None:
    """A huge pale oak, hollow inside, with resin in its cracks."""
    r, high = b.pick(3, 4, 5), b.pick(10, 15, 20)
    wood = [("pale_oak_wood[axis=y]", 9), ("resin_block", 1)]
    ground(b, -r - 5, -r - 5, r + 5, r + 5)
    for y in range(high + 1):
        q = r + max(0, 1.6 - y * .6) - y / high * 1.2
        b.disc(0, 0, q, y, y, wood)
        if y < 5:
            b.disc(0, 0, r - 1, y, y, "air" if y else list(lair.floor))
    for i in range(6):                     # roots
        a = i * math.pi / 3 + .5
        for t in range(r, r + 4):
            x, z = round(math.cos(a) * t), round(math.sin(a) * t)
            b.fill(x, 0, z, x, max(0, r + 3 - t), z, "pale_oak_wood[axis=y]")
    for i in range(b.pick(3, 5, 7)):       # boughs with crowns
        a = i * 2.4
        y = high - i % 3
        x, z = round(math.cos(a) * (r + 1)), round(math.sin(a) * (r + 1))
        for t in range(1, r + 2):
            b.set(round(math.cos(a) * t), y, round(math.sin(a) * t), "pale_oak_wood[axis=y]")
        blob(b, x, y + 1, z, b.pick(3, 4, 5), 2.4, b.pick(3, 4, 5), "pale_oak_leaves", keep=True)
    blob(b, 0, high + 1, 0, r + 1, 3, r + 1, "pale_oak_leaves", keep=True)
    for (x, y, z), s in list(b.cells.items()):
        if s.name == "pale_oak_leaves" and y > 6 and (x, y - 1, z) not in b.cells and b.chance(.2):
            b.set(x, y - 1, z, "pale_hanging_moss[tip=true]")
    for z in range(r - 2, r + 3):
        b.fill(-1, 1, z, 1, 2, z, "air"), b.set(0, 3, z, "air"), b.fill(-1, 0, z, 1, 0, z, "pale_moss_block")
    b.set(0, 0, -1, "chiseled_resin_bricks")
    _spawner(b, lair, 0, 1, 0)
    b.chest(0, 1, -r + 2, "south", lair.loot)
    b.entry = None


def roost(b: Build, lair: Lair) -> None:
    """A high stand under the open sky between broken pillars; what flies needs the room."""
    r, top = b.pick(8, 11, 14), b.pick(6, 9, 13)
    ground(b, -r, -r, r, r)
    b.disc(0, 0, r - 2, 0, 0, list(lair.floor))
    n = b.pick(4, 6, 8)
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        x, z = round(math.cos(a) * (r - 2)), round(math.sin(a) * (r - 2))
        tall = b.rng.randint(top // 2, top - 1)
        b.disc(x, z, b.pick(.5, 1, 1.3), 0, tall, list(lair.mix))
        thing = b.rng.choice((*lair.litter, b.style.light))
        b.set(x, tall + 1, z, thing)
    for y in range(top):                   # steps wind up a round tower
        b.disc(0, 0, 2.3 if y < top - 1 else 3.2, y, y, list(lair.mix))
    ring_ = [(3, 1), (3, 0), (3, -1), (2, -2), (1, -3), (0, -3), (-1, -3), (-2, -2), (-3, -1), (-3, 0), (-3, 1), (-2, 2), (-1, 3), (0, 3), (1, 3), (2, 2)]
    for y in range(1, top):
        x, z = ring_[(y - 1) % 16]
        b.fill(x, max(0, y - 1), z, x, y, z, list(lair.mix))
        for up in (1, 2, 3):
            if y + up >= top - 1 and (x, y + up, z) in b.cells:
                b.set(x, y + up, z, "air")
    b.set(0, top - 1, 0, B.full(lair.accent))
    _spawner(b, lair, 0, top, 0)
    b.chest(0, 1, r - 4, "north", lair.loot)
    if b.size != "small":
        b.chest(0, 1, -r + 4, "south", lair.loot)
    b.entry = None


SHAPES = {"paddock": paddock, "heartwood": heartwood, "roost": roost, "crypt": crypt, "den": den, "mine": mine, "face": face, "pool": pool, "altar": altar, "hall": hall,
          "hut": hut, "outpost": outpost, "manor": manor}
