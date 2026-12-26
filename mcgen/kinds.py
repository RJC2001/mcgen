"""The list of everything that can be built, by tabs of the window and in their order."""

from __future__ import annotations

from typing import Callable, NamedTuple

from .places import places

# Every list has a length that fills whole rows of eight together with the dice.
ORDER = {
    "medieval": ("cottage", "tavern", "town_hall", "church", "library", "market", "warehouse",
                 "blacksmith", "mason", "tailor", "butcher", "bakery", "mill", "stable", "cartographer",
                 "alchemist", "wizard_tower", "tree_house", "pagoda", "watchtower", "gate", "prison", "castle"),
    "ancient": ("pyramid", "sphinx", "obelisk", "tomb", "ziggurat", "step_pyramid", "stone_circle",
                "temple", "roman_villa", "baths", "colosseum", "amphitheatre", "triumphal_arch", "aqueduct", "great_wall"),
    "modern": ("modern_house", "apartments", "skyscraper", "shop", "restaurant", "school", "hospital",
               "fire_station", "gas_station", "factory", "train_station", "cinema", "swimming_pool", "radio_tower", "crane"),
    "future": ("capsule_house", "hover_house", "neon_tower", "habitat_dome", "moon_base", "laboratory", "reactor",
               "energy_tower", "observatory", "teleporter", "hangar", "rocket", "ufo", "space_station", "mech"),
    "water": ("fisher", "stilt_house", "water_mill", "lighthouse", "pier", "ship", "yacht",
              "oil_rig", "submarine", "sea_dome", "sea_base", "shipwreck", "sunken_temple", "giant_shell", "coral_reef"),
    "crops": ("farm", "pumpkin_patch", "berry_field", "sugar_cane", "bamboo_farm", "cactus_farm", "nether_garden",
              "orchard", "vineyard", "cocoa_farm", "apiary", "mushroom_farm", "terraces", "greenhouse", "vertical_farm"),
    "nature": ("great_tree", "grove", "fallen_tree", "big_mushrooms", "flower_hill", "hill", "rocks",
               "mountain", "cliff", "rock_arch", "spires", "cave", "ore_outcrop", "geode", "fossil",
               "pond", "oasis", "geyser", "lava_pool", "volcano", "crater", "iceberg", "floating_island"),
    "decor": ("well", "fountain", "statue", "giant_item", "garden", "pavilion", "maze",
              "bridge", "camp", "graveyard", "portal", "playground", "carousel", "balloon", "train"),
    "machines": ("auto_farm", "smelter", "bubble_lift", "night_light", "vault_door", "arrow_trap", "roller_coaster",
                 "magic_hut", "weather_tower", "teleport_tower", "fortune_wheel", "arena", "secret_house", "music_box", "shooting_range"),
    "animals": ("habitat",),
    "monsters": ("spawner",),
}
GROUPS = tuple(ORDER)
ERAS = ("medieval", "ancient", "modern", "future")
TABS = {"buildings": ERAS, **{g: (g,) for g in GROUPS if g not in ERAS}}
AGEING = {*ERAS, "water", "crops", "decor", "monsters"}    # groups that can be overgrown or ruined
CELLARS = {"medieval", "modern"}


class Kind(NamedTuple):
    key: str
    group: str
    make: Callable
    biomes: tuple                      # where it makes sense
    place: str                         # ground, surface (of water) or seabed


KINDS: dict[str, Kind] = {}


def kind(key: str, biomes: tuple = (), place: str = "ground"):
    group = next(g for g, keys in ORDER.items() if key in keys)

    def add(make):
        KINDS[key] = Kind(key, group, make, places(key, biomes), place)
        return make
    return add


def load() -> dict[str, Kind]:
    """All kinds, in the order of the window."""
    from . import (ancient, animals, crops, decor, future, houses, lairs, machines, modern,  # noqa: F401
                   nature, sites, water, wonders)
    return {key: KINDS[key] for keys in ORDER.values() for key in keys}
