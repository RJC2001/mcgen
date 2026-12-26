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


def places(kind: str, own: tuple = ()) -> tuple:
    """The biomes that suit a kind; ``own`` is the list the kind came with."""
    return own or _ONLY.get(kind) or (*LAND, *_MORE.get(kind, ()))
