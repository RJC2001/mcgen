"""Which biomes suit what: nothing is built where it would make no sense."""

from __future__ import annotations

LAND = ("plains", "forest", "birch_forest", "dark_forest", "pale_garden", "cherry", "taiga", "snowy", "mountains",
        "desert", "savanna", "badlands", "jungle", "swamp", "mangrove", "beach", "mushroom")
GREEN = ("plains", "forest", "birch_forest", "dark_forest", "pale_garden", "cherry", "taiga", "savanna", "jungle", "swamp")
WOODED = GREEN + ("mangrove", "mushroom", "snowy", "lush_caves", "crimson_forest", "warped_forest")
CAVES = ("lush_caves", "dripstone", "deep_dark")
NETHER = ("nether_wastes", "crimson_forest", "warped_forest", "soul_valley", "basalt")
END = ("end",)

# What is not listed by the kind itself stands on open land; these also go below, or to other worlds.
_MORE = {
    "cottage": ("lush_caves", "crimson_forest", "warped_forest"),
    "library": ("deep_dark", *END), "alchemist": (*CAVES, *NETHER), "wizard_tower": (*NETHER, *END),
    "blacksmith": ("dripstone", *NETHER), "mason": ("dripstone",), "warehouse": ("dripstone", *NETHER),
    "watchtower": (*NETHER, *END), "gate": ("deep_dark", *NETHER, *END), "prison": ("deep_dark", *NETHER), "castle": (*NETHER, *END),
    "obelisk": ("deep_dark", *NETHER, *END), "ziggurat": NETHER, "stone_circle": ("deep_dark", *NETHER, *END),
    "temple": (*CAVES, *NETHER, *END), "colosseum": NETHER, "great_wall": (*NETHER, *END),
    "capsule_house": END, "habitat_dome": (*NETHER, *END), "laboratory": ("deep_dark", *NETHER, *END),
    "reactor": ("deep_dark", *NETHER, *END), "teleporter": ("deep_dark", *NETHER, *END), "rocket": END, "mech": (*NETHER, *END),
    "hover_house": END, "hangar": END,
    "rocks": (*CAVES, *NETHER, *END), "geode": CAVES, "crater": (*NETHER, *END), "hill": (*NETHER, *END),
    "floating_island": ("crimson_forest", "warped_forest", *END),
    "well": ("lush_caves",), "fountain": ("lush_caves", "deep_dark", *NETHER), "statue": (*CAVES, *NETHER, *END),
    "giant_item": (*CAVES, *NETHER, *END), "pavilion": ("lush_caves",), "maze": ("deep_dark", *NETHER, *END),
    "bridge": (*CAVES, *NETHER, *END), "camp": (*CAVES, *NETHER), "graveyard": ("deep_dark", "soul_valley", "crimson_forest"),
    "portal": (*CAVES, *NETHER),
    "smelter": ("dripstone", *NETHER), "bubble_lift": (*CAVES, *END), "vault_door": (*CAVES, *NETHER, *END),
    "magic_hut": ("lush_caves", "crimson_forest", "warped_forest"), "secret_house": ("lush_caves", "crimson_forest", "warped_forest"),
    "teleport_tower": (*CAVES, *NETHER, *END), "fortune_wheel": (*CAVES, *NETHER, *END), "arena": (*CAVES, *NETHER, *END),
    "music_box": (*CAVES, *NETHER, *END), "shooting_range": (*CAVES, *NETHER, *END),
    "arrow_trap": (*CAVES, *NETHER, *END), "roller_coaster": (*CAVES, *NETHER, *END),
}
# And these only here.
_ONLY = {
    "great_tree": tuple(b for b in WOODED if b != "snowy"), "grove": (*WOODED, *END),
    "garden": (*GREEN, "lush_caves"), "farm": tuple(b for b in LAND if b not in ("mushroom", "beach", "mountains")),
    "swimming_pool": tuple(b for b in LAND if b not in ("snowy", "mountains", "pale_garden", "dark_forest")),
    "mill": tuple(b for b in LAND if b not in ("jungle", "mangrove", "pale_garden", "mushroom")),
    "auto_farm": tuple(b for b in LAND if b not in ("snowy", "mountains")),
}


# Kinds of the biomes above take after them, but for these.
_KIN = {"sunflower_plains": "plains", "meadow": "plains", "flower_forest": "forest", "dappled_forest": "birch_forest", "old_growth_taiga": "taiga",
        "snowy_taiga": "taiga", "ice_spikes": "snowy", "windswept_hills": "mountains", "wooded_badlands": "badlands", "bamboo_jungle": "jungle",
        "stony_shore": "beach", "warm_ocean": "ocean", "frozen_ocean": "ocean", "sulfur_caves": "dripstone",
        "ice_caves": "dripstone", "eroded_badlands": "badlands", "windswept_savanna": "savanna"}
_NOT = {"wooded_badlands": ("sphinx", "tomb", "pyramid", "oasis", "cactus_farm", "spires", "husk", "camel_husk", "camel"),
        "stony_shore": ("tomb", "turtle", "sugar_cane", "oasis", "volcano"), "frozen_ocean": ("coral_reef", "giant_shell", "tropical_fish", "pufferfish", "dolphin"),
        "warm_ocean": ("iceberg", "polar_bear", "salmon", "cod"), "ice_spikes": ("berry_field", "farm", "terraces", "villager", "zombie_villager"),
        "snowy_taiga": ("geyser", "mushroom_farm"), "windswept_hills": ("dripstone",), "dappled_forest": ("bamboo_farm",),
        "ice_caves": ("smelter", "cave_spider", "geyser", "volcano", "lava_pool", "mushroom_farm"), "eroded_badlands": ("oasis", "farm", "orchard", "terraces"),
        "windswept_savanna": ("oasis", "terraces")}
_TOO = {"sulfur_cube": ("sulfur_caves",), "geyser": ("sulfur_caves",), "polar_bear": ("ice_spikes",), "bat": ("sulfur_caves", "ice_caves"), "frostbite": ("ice_caves",), "stray": ("snowy_taiga", "ice_spikes")}


def with_kin(who: str, biomes: tuple) -> tuple:
    """The biomes together with those that take after them."""
    more = [k for k, main in _KIN.items() if main in biomes and who not in _NOT.get(k, ())]
    return tuple(dict.fromkeys((*biomes, *more, *_TOO.get(who, ()))))


def places(kind: str, own: tuple = ()) -> tuple:
    """The biomes that suit a kind; ``own`` is the list the kind came with."""
    return with_kin(kind, own or _ONLY.get(kind) or (*LAND, *_MORE.get(kind, ())))
