"""The list of everything that can be built, by tabs of the window and in their order."""

from __future__ import annotations

from typing import Callable, NamedTuple

from .places import places

# Every list has a length that fills whole rows of eight together with the dice.
ORDER = {
    "medieval": ("cottage", "tavern", "town_hall", "church", "library", "market", "warehouse", "blacksmith",
                 "mason", "tailor", "butcher", "bakery", "mill", "stable", "cartographer",
                 "inn", "manor", "guildhall", "monastery", "village_square", "bathhouse", "barn", "granary",
                 "dovecote", "sawmill", "brewery", "pottery", "tannery", "hunter_lodge", "charcoal_burner", "toll_house"),
    "sword": ("castle", "watchtower", "gate", "prison", "wizard_tower", "alchemist", "tree_house",
              "keep", "royal_palace", "barracks", "archery_range", "armoury", "treasury", "mage_guild", "griffin_tower",
              "drawbridge", "signal_tower", "tournament", "war_camp", "trebuchet", "siege_tower", "dungeon_entrance", "hall_of_heroes"),
    "elves": ("elf_house", "elf_tower", "elf_palace", "unicorn_glade", "moon_well", "living_gate", "ent"),
    "dwarves": ("dwarf_hall", "mountain_gate", "great_forge", "crystal_mine", "rune_vault", "dwarf_king", "stone_golem"),
    "clouds": ("cloud_castle", "sky_temple", "gargoyle_tower", "titan", "pegasus", "angel_gate", "storm_altar"),
    "necropolis": ("necro_castle", "lich_tower", "bone_tower", "mausoleum", "black_pyramid", "soul_altar", "bone_dragon"),
    "inferno": ("infernal_fortress", "hell_tower", "demon_gate", "hellforge", "lava_altar", "imp_burrow", "demon_statue"),
    "orcs": ("orc_fort", "orc_hut", "wolf_den", "cyclops_cave", "fighting_pit", "war_drums", "orc_totem"),
    "marsh": ("lizard_hut", "mud_fort", "boardwalk", "hydra", "serpent_nest", "frog_idol", "witch_cauldron"),
    "arabia": ("sultan_palace", "minaret", "bazaar", "caravanserai", "flying_carpet", "genie_lamp", "cave_of_wonders"),
    "ancient": ("pyramid", "sphinx", "obelisk", "tomb", "ziggurat", "step_pyramid", "stone_circle",
                "temple", "roman_villa", "baths", "colosseum", "amphitheatre", "triumphal_arch", "aqueduct", "great_wall"),
    "orient": ("pagoda", "shrine", "tea_house", "dojo", "shogun_castle", "zen_garden", "dragon_gate"),
    "viking": ("longhouse", "stave_church", "turf_house", "palisade_fort", "burial_mound", "rune_stones", "drakkar"),
    "pirate": ("pirate_ship", "hull_tavern", "skull_rock", "cannon_fort", "crows_nest", "treasure_dig", "kraken"),
    "west": ("saloon", "sheriff", "bank", "gold_mine", "water_tank", "covered_wagon", "tipi_camp"),
    "fairy": ("mushroom_house", "candy_house", "teapot_house", "boot_house", "fairy_castle", "beanstalk", "dragon_nest"),
    "gothic": ("haunted_house", "witch_house", "vampire_castle", "gothic_cathedral", "crypt", "haunted_tree", "reaper"),
    "steam": ("inventor_house", "steam_factory", "clock_tower", "airship", "great_engine", "brass_telescope", "clockwork_spider"),
    "diesel": ("deco_tower", "foundry", "bunker", "oil_derrick", "tank", "biplane", "armoured_train"),
    "modern": ("modern_house", "apartments", "skyscraper", "shop", "restaurant", "school", "hospital",
               "fire_station", "gas_station", "factory", "train_station", "cinema", "swimming_pool", "radio_tower", "crane"),
    "cyber": ("neon_tower", "megablock", "noodle_bar", "arcade", "hacker_den", "hologram", "sky_car"),
    "solar": ("vertical_forest", "solar_house", "hanging_gardens", "algae_tanks", "wind_turbine", "solar_flower", "living_bridge"),
    "wasteland": ("scrap_shelter", "bus_home", "survivor_tower", "scrap_wall", "crashed_plane", "broken_highway", "dud_bomb"),
    "future": ("capsule_house", "hover_house", "rover", "habitat_dome", "moon_base", "laboratory", "reactor",
               "energy_tower", "observatory", "teleporter", "hangar", "rocket", "ufo", "space_station", "mech"),
    "cities": ("market_town", "royal_city", "elf_city", "dwarf_city", "dead_city", "demon_city", "horde_camp",
               "marsh_town", "sultan_city", "ancient_city", "emperor_city", "viking_town", "cowboy_town", "fairy_kingdom", "cursed_town",
               "steam_city", "factory_city", "metropolis", "neon_city", "garden_city", "survivor_town", "space_colony", "fun_park",
               "sky_city", "sky_islands", "canal_city", "pirate_haven", "sea_city", "labyrinth", "hedge_labyrinth", "catacombs"),
    "vehicles": ("car", "taxi", "police_car", "ambulance", "fire_engine", "camper", "bus",
                 "truck", "monster_truck", "race_car", "motorcycle", "bicycle", "tractor", "excavator", "dump_truck",
                 "hay_cart", "locomotive", "helicopter", "aeroplane", "space_shuttle", "sailboat", "motorboat", "ferry"),
    "water": ("fisher", "stilt_house", "water_mill", "lighthouse", "pier", "ship", "yacht",
              "oil_rig", "submarine", "sea_dome", "sea_base", "shipwreck", "sunken_temple", "giant_shell", "coral_reef",
              "raft", "houseboat", "fish_farm", "harbour", "buoy", "sea_stacks", "whale", "sea_turtle",
              "jellyfish", "octopus", "kelp_forest", "sea_vents", "mermaid_palace", "sunken_statue", "sunken_village", "giant_anchor"),
    "crops": ("farm", "pumpkin_patch", "berry_field", "sugar_cane", "bamboo_farm", "cactus_farm", "nether_garden",
              "orchard", "vineyard", "cocoa_farm", "apiary", "mushroom_farm", "terraces", "greenhouse", "vertical_farm",
              "hay_field", "flower_field", "rice_paddies", "tea_garden", "herb_garden", "giant_vegetables", "glow_berries", "chorus_farm"),
    "nature": ("great_tree", "grove", "fallen_tree", "big_mushrooms", "flower_hill", "hill", "rocks",
               "mountain", "cliff", "rock_arch", "spires", "cave", "ore_outcrop", "geode", "fossil",
               "pond", "oasis", "geyser", "lava_pool", "volcano", "crater", "iceberg", "floating_island",
               "waterfall", "stream", "canyon", "sinkhole", "hot_springs", "bog", "island", "glacier",
               "mesa", "balanced_rock", "basalt_columns", "dunes", "crystal_field", "termite_mounds", "baobab", "dead_grove"),
    "decor": ("well", "fountain", "statue", "giant_item", "garden", "pavilion", "maze",
              "bridge", "camp", "graveyard", "portal", "playground", "carousel", "balloon", "train",
              "signpost", "merchant_wagon", "refugee_camp", "treasure_hoard", "key_tent", "border_gate", "monolith", "learning_stone",
              "knowledge_tree", "youth_fountain", "swan_pond", "crystal_pond", "star_axis", "elemental_altar", "sundial", "wishing_idol",
              "topiary", "chessboard", "snowman", "hourglass", "piano", "rainbow", "lantern_tree", "open_book"),
    "machines": ("auto_farm", "smelter", "bubble_lift", "night_light", "vault_door", "arrow_trap", "roller_coaster",
                 "magic_hut", "weather_tower", "teleport_tower", "fortune_wheel", "arena", "secret_house", "music_box", "shooting_range",
                 "piston_gate", "vanishing_bridge", "code_lock", "lamp_board", "trapdoor_pit", "firework_show", "melon_machine", "egg_machine"),
    "animals": ("habitat",),
    "monsters": ("spawner",),
}
GROUPS = tuple(ORDER)
ERAS = ("medieval", "sword", "elves", "dwarves", "clouds", "necropolis", "inferno", "orcs", "marsh", "arabia", "ancient", "orient", "viking", "pirate", "west", "fairy",
        "gothic", "steam", "diesel", "modern", "cyber", "solar", "wasteland", "future")      # the styles of buildings
TABS = {"buildings": ERAS, **{g: (g,) for g in ("cities", "vehicles", "decor", "machines", "nature", "water", "crops", "animals", "monsters")}}
AGEING = {*ERAS, "cities", "water", "crops", "decor", "monsters"}    # groups that can be overgrown or ruined
WORKING = {*(g for g in GROUPS if g not in ("machines", "vehicles", "animals", "monsters", "nature", "water"))}      # where there may be doors, lamps and gates
CELLARS = {"medieval", "sword", "west", "modern"}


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
    from . import (adventure, ancient, animals, arabia, clouds, contraptions, crops, cyber, decor, deeps, dwarves, east, elves, fields, follies, future, houses,  # noqa: F401
                   inferno, knights, lairs, machines, marsh, modern, nature, necropolis, north, orcs, pirates, realms, sites, solar,
                   steam, tales, trades, vehicles, wasteland, water, west, wilds, wonders)
    from . import cities  # noqa: F401  it needs all the others
    return {key: KINDS[key] for keys in ORDER.values() for key in keys}
