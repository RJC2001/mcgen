"""What is built of what: one palette for every biome.

A material is the name of a wood (``oak``) or of a block with stairs, slabs
and walls (``stone_bricks``); a pattern is a list of blocks with weights.
"""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Style:
    key: str
    icon: str                          # block that stands for the biome in the window
    ground: str                        # the block on top of the ground
    under: str                         # and what lies below it
    path: str
    base: str                          # material of foundations
    wall: str                          # block between the posts of a house
    post: str                          # wood of the posts
    floor: str                         # wood of floors, furniture and doors
    roof: str                          # material of roofs
    trim: str                          # material of roof edges
    stone: str                         # material of towers and castles
    accent: str                        # material next to it
    tree: tuple = ("oak", "oak")       # trunk and leaves
    plants: tuple = ("short_grass", "short_grass", "dandelion", "poppy")
    light: str = "lantern"
    glass: str = "glass_pane"
    dye: str = "red"
    dye2: str = "white"
    flat: bool = False                 # flat roofs, as in the desert
    old: tuple = ("vine", "mossy")     # how the place grows over
    cold: bool = False                 # snow lies on the roofs
    hot: bool = False                  # no water: the Nether
    grass: str = "#79c05a"
    foliage: str = "#59ae30"
    water: str = "#3f76e4"
    like: str = ""                     # the biome it is a kind of, which decides what suits it
    since: str = ""                    # the version of the game that has its blocks

    @property
    def family(self) -> str:
        return self.like or self.key


def _s(*args, **kwargs) -> Style:
    return Style(*args, **kwargs)


_MAIN = {s.key: s for s in (
    _s("plains", "grass_block", "grass_block", "dirt", "dirt_path", "cobblestone", "white_terracotta",
       "oak", "oak", "spruce", "dark_oak", "stone_bricks", "cobblestone", grass="#91bd59", foliage="#77ab2f",
       plants=("short_grass", "short_grass", "dandelion", "poppy", "cornflower", "oxeye_daisy", "azure_bluet")),
    _s("forest", "oak_log", "grass_block", "dirt", "dirt_path", "mossy_cobblestone", "oak_planks",
       "oak", "spruce", "dark_oak", "oak", "stone_bricks", "mossy_stone_bricks", dye="green", dye2="yellow",
       plants=("short_grass", "fern", "poppy", "lily_of_the_valley", "dandelion")),
    _s("birch_forest", "birch_log", "grass_block", "dirt", "dirt_path", "andesite", "birch_planks",
       "birch", "birch", "bricks", "birch", "stone_bricks", "polished_andesite", tree=("birch", "birch"),
       dye="orange", dye2="white", grass="#88bb67", foliage="#6ba941",
       plants=("short_grass", "short_grass", "lily_of_the_valley", "allium", "white_tulip")),
    _s("dark_forest", "dark_oak_log", "grass_block", "dirt", "podzol", "cobbled_deepslate", "mushroom_stem",
       "dark_oak", "dark_oak", "deepslate_tiles", "dark_oak", "stone_bricks", "cobbled_deepslate",
       tree=("dark_oak", "dark_oak"), dye="purple", dye2="gray", grass="#507a32",
       plants=("short_grass", "fern", "lily_of_the_valley", "allium")),
    _s("pale_garden", "pale_oak_log", "pale_moss_block", "dirt", "gravel", "tuff_bricks", "pale_oak_planks",
       "pale_oak", "pale_oak", "tuff_bricks", "pale_oak", "tuff_bricks", "polished_tuff",
       tree=("pale_oak", "pale_oak"), dye="orange", dye2="light_gray", light="soul_lantern",
       old=("pale", "pale"), grass="#778272", foliage="#878d76",
       plants=("closed_eyeblossom", "short_grass", "closed_eyeblossom")),
    _s("cherry", "cherry_leaves", "grass_block", "dirt", "dirt_path", "stone_bricks", "white_terracotta",
       "cherry", "cherry", "deepslate_tiles", "cherry", "polished_diorite", "cherry", tree=("cherry", "cherry"),
       dye="pink", dye2="white", grass="#b6db61", foliage="#b6db61",
       plants=("pink_petals", "short_grass", "pink_tulip", "pink_petals")),
    _s("taiga", "spruce_log", "podzol", "dirt", "coarse_dirt", "cobblestone", "spruce_planks",
       "spruce", "spruce", "dark_oak", "spruce", "cobblestone", "stone_bricks",
       tree=("spruce", "spruce"), dye="blue", dye2="light_gray", grass="#86b783", foliage="#68a464",
       plants=("fern", "fern", "short_grass", "sweet_berry_bush")),
    _s("snowy", "snow_block", "snow_block", "dirt", "gravel", "cobblestone", "stripped_spruce_wood",
       "spruce", "spruce", "spruce", "dark_oak", "stone_bricks", "polished_diorite", tree=("spruce", "spruce"),
       dye="light_blue", dye2="white", cold=True, plants=(), grass="#80b497", foliage="#60a17b", old=("snow", "ice")),
    _s("mountains", "stone", "stone", "stone", "gravel", "andesite", "calcite",
       "spruce", "spruce", "cobbled_deepslate", "spruce", "stone_bricks", "andesite", tree=("spruce", "spruce"),
       dye="cyan", dye2="gray", plants=(), grass="#8ab689", foliage="#6da36b"),
    _s("desert", "sand", "sand", "sandstone", "smooth_sandstone", "sandstone", "smooth_sandstone",
       "acacia", "acacia", "sandstone", "smooth_sandstone", "sandstone", "red_sandstone",
       tree=("jungle", "jungle"), plants=("dead_bush", "cactus", "dead_bush"), dye="cyan", dye2="orange", flat=True,
       old=("sand", "sand"), grass="#bfb755", foliage="#aea42a"),
    _s("savanna", "acacia_log", "grass_block", "dirt", "coarse_dirt", "mud_bricks", "orange_terracotta",
       "acacia", "acacia", "acacia", "dark_oak", "mud_bricks", "packed_mud", tree=("acacia", "acacia"),
       dye="orange", dye2="yellow", plants=("short_grass", "short_grass", "short_grass", "orange_tulip"),
       grass="#bfb755", foliage="#aea42a"),
    _s("badlands", "red_sand", "red_sand", "terracotta", "red_sandstone", "red_sandstone", "terracotta",
       "dark_oak", "dark_oak", "red_sandstone", "smooth_red_sandstone", "red_sandstone", "bricks",
       plants=("dead_bush", "cactus", "dead_bush"), dye="yellow", dye2="brown", flat=True, old=("sand", "sand"),
       grass="#90814d", foliage="#9e814d"),
    _s("jungle", "jungle_log", "grass_block", "dirt", "dirt_path", "mossy_cobblestone", "bamboo_mosaic",
       "jungle", "jungle", "bamboo", "jungle", "mossy_stone_bricks", "mossy_cobblestone",
       tree=("jungle", "jungle"), dye="lime", dye2="orange", grass="#59c93c", foliage="#30bb0b",
       plants=("fern", "short_grass", "blue_orchid", "large_fern")),
    _s("swamp", "mud", "grass_block", "dirt", "mud", "mossy_cobblestone", "spruce_planks",
       "oak", "dark_oak", "mud_bricks", "dark_oak", "mossy_stone_bricks", "mud_bricks",
       dye="green", dye2="brown", grass="#6a7039", foliage="#6a7039", water="#617b64",
       plants=("blue_orchid", "short_grass", "fern")),
    _s("mangrove", "mangrove_log", "mud", "mud", "packed_mud", "mud_bricks", "mangrove_planks",
       "mangrove", "mangrove", "mud_bricks", "mangrove", "mud_bricks", "packed_mud",
       tree=("mangrove", "mangrove"), dye="red", dye2="lime", grass="#6a7039", foliage="#8db127", water="#3a7a6a",
       plants=("short_grass", "blue_orchid", "fern")),
    _s("beach", "prismarine", "sand", "sandstone", "gravel", "stone_bricks", "white_concrete",
       "birch", "spruce", "dark_prismarine", "spruce", "prismarine_bricks", "prismarine", tree=("jungle", "jungle"),
       dye="light_blue", dye2="white", plants=("dead_bush",), water="#3d57d6"),
    _s("ocean", "tube_coral_block", "sand", "sandstone", "gravel", "prismarine_bricks", "white_concrete",
       "birch", "birch", "dark_prismarine", "prismarine_bricks", "prismarine_bricks", "dark_prismarine", tree=("jungle", "jungle"),
       dye="cyan", dye2="white", plants=("dead_bush",), water="#3f76e4"),
    _s("mushroom", "red_mushroom_block", "mycelium", "dirt", "podzol", "diorite", "mushroom_stem",
       "oak", "oak", "red_mushroom_block", "oak", "stone_bricks", "mossy_cobblestone", tree=("mushroom", "mushroom"),
       dye="red", dye2="white", plants=("red_mushroom", "brown_mushroom"), grass="#55c93f", foliage="#2bbb0f"),
    _s("lush_caves", "moss_block", "moss_block", "clay", "rooted_dirt", "mossy_cobblestone", "stripped_oak_wood",
       "oak", "oak", "moss_block", "mossy_cobblestone", "mossy_stone_bricks", "mossy_cobblestone",
       tree=("oak", "azalea"), dye="lime", dye2="yellow", plants=("azalea", "flowering_azalea", "short_grass")),
    _s("dripstone", "dripstone_block", "dripstone_block", "stone", "gravel", "granite", "polished_granite",
       "dark_oak", "dark_oak", "bricks", "granite", "granite", "polished_granite",
       dye="brown", dye2="orange", plants=()),
    _s("deep_dark", "sculk", "deepslate", "deepslate", "gravel", "deepslate_bricks", "deepslate_tiles",
       "dark_oak", "dark_oak", "deepslate_tiles", "polished_deepslate", "deepslate_bricks", "deepslate_tiles",
       dye="cyan", dye2="black", light="soul_lantern", plants=(), old=("sculk", "sculk")),
    _s("nether_wastes", "netherrack", "netherrack", "netherrack", "gravel", "nether_bricks", "red_nether_bricks",
       "crimson", "crimson", "nether_bricks", "red_nether_bricks", "nether_bricks", "red_nether_bricks",
       tree=("crimson", "crimson"), plants=(), hot=True, dye="red", dye2="black", old=("lava", "nether")),
    _s("crimson_forest", "crimson_nylium", "crimson_nylium", "netherrack", "netherrack",
       "polished_blackstone_bricks", "crimson_planks", "crimson", "crimson", "red_nether_bricks", "crimson",
       "nether_bricks", "polished_blackstone_bricks", tree=("crimson", "crimson"), hot=True, dye="red",
       dye2="orange", plants=("crimson_roots", "crimson_roots", "crimson_fungus"), old=("crimson", "nether")),
    _s("warped_forest", "warped_nylium", "warped_nylium", "netherrack", "netherrack",
       "polished_blackstone_bricks", "warped_planks", "warped", "warped", "dark_prismarine", "warped",
       "polished_blackstone_bricks", "warped", tree=("warped", "warped"), hot=True, light="soul_lantern",
       dye="cyan", dye2="purple", plants=("warped_roots", "nether_sprouts", "warped_fungus"), old=("warped", "nether")),
    _s("soul_valley", "soul_soil", "soul_soil", "soul_soil", "soul_sand", "polished_blackstone_bricks",
       "bone_block", "warped", "warped", "blackstone", "polished_blackstone", "polished_blackstone_bricks",
       "blackstone", tree=("warped", "warped"), hot=True, light="soul_lantern", dye="light_blue", dye2="gray",
       plants=(), old=("soul", "nether")),
    _s("basalt", "basalt", "blackstone", "basalt", "smooth_basalt", "polished_blackstone_bricks",
       "smooth_basalt", "crimson", "crimson", "blackstone", "polished_blackstone_bricks",
       "polished_blackstone_bricks", "polished_blackstone", tree=("crimson", "crimson"), hot=True,
       dye="gray", dye2="red", plants=(), old=("lava", "nether")),
    _s("end", "end_stone", "end_stone", "end_stone", "end_stone_bricks", "end_stone_bricks", "end_stone_bricks",
       "birch", "birch", "purpur_block", "purpur_block", "end_stone_bricks", "purpur_block",
       tree=("chorus", "chorus"), light="end_rod", dye="magenta", dye2="black", plants=(), old=("end", "end")),
)}


def _kin(key: str, like: str, icon: str, **changes) -> Style:
    """A biome that differs from another in a few things."""
    return replace(_MAIN[like], key=key, like=like, icon=icon, **changes)


_KIN = (
    _kin("sunflower_plains", "plains", "hay_block", wall="yellow_terracotta", dye="yellow", dye2="brown", roof="dark_oak",
         plants=("sunflower", "short_grass", "sunflower", "dandelion", "tall_grass")),
    _kin("meadow", "plains", "mossy_cobblestone", wall="calcite", post="spruce", floor="spruce", roof="spruce", base="stone_bricks", dye="light_blue",
         tree=("birch", "birch"), grass="#83bb6d", foliage="#63a948", water="#0e4ecf",
         plants=("short_grass", "short_grass", "tall_grass", "cornflower", "allium", "azure_bluet", "dandelion")),
    _kin("flower_forest", "forest", "pink_wool", wall="white_terracotta", post="birch", floor="birch", roof="bricks", trim="birch", dye="magenta", dye2="yellow",
         tree=("birch", "birch"), plants=("lilac", "peony", "rose_bush", "allium", "red_tulip", "pink_tulip", "orange_tulip", "azure_bluet", "poppy", "short_grass")),
    _kin("dappled_forest", "birch_forest", "poplar_log", wall="poplar_planks", post="poplar", floor="poplar", roof="mud_bricks", trim="poplar",
         tree=("poplar", "poplar"), plants=("red_shrub", "short_grass", "short_grass", "fern"), dye="red", dye2="yellow", grass="#df6827", foliage="#e68e30",
         water="#375154", since="26.3"),
    _kin("old_growth_taiga", "taiga", "podzol", base="mossy_cobblestone", wall="stripped_spruce_wood", stone="mossy_cobblestone", accent="mossy_stone_bricks",
         dye="brown", dye2="green", plants=("large_fern", "fern", "fern", "brown_mushroom", "dead_bush")),
    _kin("snowy_taiga", "taiga", "powder_snow", ground="snow_block", cold=True, plants=(), old=("snow", "ice"), dye="light_blue", dye2="white", grass="#80b497",
         foliage="#60a17b", water="#3d57d6"),
    _kin("ice_spikes", "snowy", "packed_ice", wall="packed_ice", stone="polished_diorite", accent="stone_bricks", base="stone_bricks", dye="blue"),
    _kin("windswept_hills", "mountains", "gravel", ground="grass_block", under="dirt", wall="spruce_planks", tree=("spruce", "spruce"),
         plants=("short_grass", "short_grass", "fern", "dandelion")),
    _kin("wooded_badlands", "badlands", "coarse_dirt", ground="coarse_dirt", under="terracotta", base="bricks", stone="bricks", accent="terracotta", roof="dark_oak",
         trim="spruce", path="gravel", flat=False, tree=("oak", "oak"), plants=("dead_bush", "short_grass", "short_grass"), old=("vine", "mossy")),
    _kin("bamboo_jungle", "jungle", "bamboo_block", wall="bamboo_planks", post="bamboo", floor="bamboo", trim="bamboo", ground="podzol", dye="green", dye2="yellow"),
    _kin("stony_shore", "mountains", "andesite", base="cobblestone", wall="white_concrete", post="spruce", roof="dark_prismarine", water="#3d57d6", dye="light_blue"),
    _kin("warm_ocean", "ocean", "brain_coral_block", dye="pink", dye2="yellow", water="#43d5ee"),
    _kin("frozen_ocean", "ocean", "blue_ice", ground="gravel", under="stone", plants=(), dye="light_blue", water="#3938c9"),
    _kin("sulfur_caves", "dripstone", "sulfur", ground="sulfur", under="cinnabar", base="cinnabar", wall="polished_sulfur", roof="cinnabar_bricks", trim="polished_cinnabar",
         stone="sulfur_bricks", accent="cinnabar_bricks", dye="yellow", dye2="red", grass="#aba64f", water="#34bf89", since="26.3"),
    _kin("ice_caves", "dripstone", "packed_ice_bricks", ground="packed_ice", under="packed_ice", base="polished_calcite_bricks", wall="snow_bricks", roof="packed_ice_bricks", trim="polished_calcite",
         stone="packed_ice_bricks", accent="polished_calcite", dye="light_blue", dye2="white", light="soul_lantern", water="#14559b", since="26.4"),
    _kin("eroded_badlands", "badlands", "orange_terracotta", under="orange_terracotta", wall="yellow_terracotta", roof="mud_bricks", dye="orange", dye2="yellow"),
    _kin("windswept_savanna", "savanna", "andesite", ground="coarse_dirt", under="stone", base="andesite", stone="andesite", accent="polished_andesite", wall="acacia_planks",
         roof="stone_bricks", dye="orange", dye2="gray"),
)
# In the window every biome stands next to its kin.
STYLES = {s.key: s for main in _MAIN.values() for s in (main, *(k for k in _KIN if k.like == main.key))}
