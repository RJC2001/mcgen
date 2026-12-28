"""The list of everything that can be built, by tabs of the window and in their order."""

from __future__ import annotations

from typing import Callable, NamedTuple

from .places import places

# Every list shown has a length that fills whole rows of eight together with the dice.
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
    "alien": ("star_temple", "tripod", "hanging_pyramid", "orb_colony", "gate_of_stars", "star_egg", "specimen_dome"),
    "swarm": ("queen_chamber", "termite_spire", "honeycomb_house", "paper_nest", "silk_cocoon", "ant_city", "beetle_shell"),
    "living": ("beating_heart", "giant_eye", "rib_hall", "maw_gate", "thinking_house", "hungry_stomach", "cocoon_spine"),
    "whispers": ("tentacle_temple", "void_spire", "thousand_eyes", "sleeping_god", "whisper_cathedral", "rift_house", "chained_orb"),
    "spores": ("toadstool_palace", "morel_tower", "puffball_house", "bracket_village", "mycelium_mound", "spore_chimney", "myconid"),
    "arcane": ("ringed_spire", "flying_academy", "tower_of_books", "crystal_palace", "summoning_circle", "frozen_fall", "potion_house"),
    "dreams": ("upside_down_house", "endless_stairs", "tilted_cube", "moon_house", "doors_to_nowhere", "cloud_bed", "sky_fish"),
    "elements": ("flame_palace", "ice_palace", "wave_house", "whirlwind_tower", "stone_hand", "storm_spire", "sun_temple"),
    "cities": ("market_town", "royal_city", "elf_city", "dwarf_city", "dead_city", "demon_city", "horde_camp",
               "marsh_town", "sultan_city", "ancient_city", "emperor_city", "viking_town", "cowboy_town", "fairy_kingdom", "cursed_town",
               "steam_city", "factory_city", "metropolis", "neon_city", "garden_city", "survivor_town", "space_colony",
               "alien_city", "swarm_city", "living_city", "whisper_city", "spore_city", "arcane_city", "dream_city", "element_city",
               "star_armada", "carrier_fleet", "explorer_fleet", "ark_fleet", "moon_station", "bio_fleet", "great_battle", "ship_graveyard", "fun_park",
               "sky_city", "sky_islands", "canal_city", "pirate_haven", "sea_city", "labyrinth", "hedge_labyrinth", "catacombs"),
    "animals": ("habitat",),
    "monsters": ("spawner",),
}
# The other tabs are divided by theme; every theme has things of its own and may show what is at home elsewhere.
THEMES = {
    "vehicles": {
        "roads": (("car", "taxi", "police_car", "ambulance", "fire_engine", "bus", "tram", "limousine", "camper", "truck", "concrete_mixer", "dump_truck", "excavator", "tractor", "snowplough",
                   "race_car", "monster_truck", "motorcycle", "bicycle", "helicopter", "aeroplane", "jet_fighter"), ("scrap_buggy",)),
        "trails": (("hay_cart", "royal_coach", "ox_wagon", "cage_wagon", "war_chariot", "battering_ram", "ballista_cart"),
                   ("siege_tower", "trebuchet", "covered_wagon", "merchant_wagon", "sand_litter", "north_sled", "orc_mammoth", "dread_coach")),
        "waves": (("sailboat", "motorboat", "ferry", "paddle_steamer", "galley", "swan_boat", "ghost_ship"),
                  ("drakkar", "pirate_ship", "sea_sloop", "east_junk", "raft", "houseboat", "ship", "yacht")),
        "enchanted": (("snail_house", "walking_hut", "dragon_rider", "giant_bee", "caterpillar_train", "witch_broom", "cloud_chariot"),
                      ("fairy_coach", "flying_carpet", "elf_airship", "sky_ship", "marsh_turtle", "hell_beast", "grave_hearse", "pegasus")),
        "engines": (("locomotive", "steam_car", "penny_farthing", "gyrocopter", "drill_machine", "steam_walker"),
                    ("steam_train", "west_train", "dwarf_train", "armoured_train", "airship", "oil_zeppelin", "biplane", "tank", "clockwork_spider")),
        "fleet": (("space_shuttle", "star_fighter", "star_cruiser", "space_freighter", "hover_bike", "star_walker", "moon_lander", "escape_pod",
                   "star_battleship", "star_carrier", "ring_ship", "star_explorer", "battle_moon", "bio_ship", "fighter_squadron", "space_battle"),
                  ("rocket", "ufo", "rover", "mech", "sky_car", "neon_tram", "green_train")),
    },
    "water": {
        "ports": (("fisher", "stilt_house", "water_mill", "lighthouse", "pier", "harbour", "fish_farm", "buoy", "raft", "houseboat", "ship", "yacht"), ("sailboat", "motorboat", "ferry")),
        "depths": (("coral_reef", "kelp_forest", "sea_vents", "sea_stacks", "whale", "sea_turtle", "octopus", "jellyfish", "shark", "manta", "seahorse", "giant_crab", "anglerfish", "sea_snake", "starfish"), ()),
        "sunken": (("shipwreck", "sunken_temple", "sunken_statue", "sunken_village", "mermaid_palace", "giant_shell", "giant_anchor",
                    "sea_throne", "sunken_arena", "trident_gate", "pearl_altar", "sunken_library", "siren_rock", "sunken_galleon"), ("kraken",)),
        "steel": (("oil_rig", "submarine", "sea_dome", "sea_base", "bathysphere", "tidal_turbine", "sea_tunnel", "sea_crawler", "floating_base", "kelp_lab", "sonar_station"),
                  ("paddle_steamer", "motorboat", "ferry", "yacht")),
    },
    "crops": {
        "fields": (("farm", "pumpkin_patch", "berry_field", "sugar_cane", "bamboo_farm", "cactus_farm", "orchard", "vineyard", "cocoa_farm", "apiary", "terraces",
                    "hay_field", "flower_field", "rice_paddies", "tea_garden"), ()),
        "spells": (("nether_garden", "mushroom_farm", "herb_garden", "giant_vegetables", "glow_berries", "chorus_farm",
                    "candy_field", "sculk_garden", "crystal_garden", "singing_flowers", "giant_sunflower", "potion_farm", "mandrake_patch", "star_orchard"), ("beanstalk",)),
        "harvest": (("greenhouse", "vertical_farm", "dome_farm", "water_garden", "mars_farm", "sprinkler_field", "farm_robot", "seed_vault", "grain_silo"),
                    ("auto_farm", "melon_machine", "egg_machine", "algae_tanks", "hanging_gardens", "vertical_forest")),
    },
    "nature": {
        "wilds": (("great_tree", "grove", "fallen_tree", "big_mushrooms", "flower_hill", "baobab", "dead_grove", "pond", "stream", "waterfall", "bog", "oasis", "hot_springs", "island", "termite_mounds"), ()),
        "peaks": (("hill", "rocks", "mountain", "cliff", "rock_arch", "spires", "cave", "ore_outcrop", "geode", "canyon", "sinkhole", "mesa", "balanced_rock", "basalt_columns", "dunes"), ()),
        "marvels": (("floating_island", "volcano", "lava_pool", "geyser", "crater", "iceberg", "glacier", "crystal_field", "fossil",
                     "alien_plants", "meteor", "sculk_rift", "petrified_giant", "spiral_rock", "glowing_grove",
                     "sky_archipelago", "falls_island", "shattered_tower", "sky_stairs", "floating_ruins", "asteroid_field", "cube_islands", "mirror_mountain"), ()),
    },
    "decor": {
        "parks": (("well", "fountain", "statue", "garden", "pavilion", "maze", "bridge", "camp", "signpost", "swan_pond", "topiary", "chessboard", "sundial", "market_cross", "flower_clock"), ()),
        "toys": (("giant_item", "playground", "carousel", "balloon", "train", "snowman", "hourglass", "piano", "rainbow", "open_book",
                  "teddy_bear", "giant_crown", "ice_cream", "rubber_duck", "toy_soldier"), ()),
        "relics": (("pillory", "knight_statue", "broken_columns", "sword_in_stone", "stone_head", "clay_army", "war_trophy"),
                   ("obelisk", "stone_circle", "triumphal_arch", "rune_stones", "burial_mound", "war_drums", "orc_totem", "frog_idol")),
        "sorcery": (("merchant_wagon", "refugee_camp", "treasure_hoard", "key_tent", "border_gate", "monolith", "learning_stone",
                     "knowledge_tree", "youth_fountain", "crystal_pond", "star_axis", "elemental_altar", "wishing_idol", "lantern_tree", "portal"), ()),
        "gloom": (("graveyard", "giant_pumpkin", "giant_skull", "great_coffin", "spider_web", "bone_throne", "raven", "cursed_mirror"),
                  ("haunted_tree", "reaper", "bone_dragon", "soul_altar", "witch_cauldron", "demon_statue", "demon_gate")),
        "tomorrow": (("robot_statue", "satellite_dish", "planet_model", "neon_sign", "charging_station", "laser_fountain", "dna_helix", "arcade_machine"),
                     ("hologram", "teleporter", "energy_tower", "solar_flower", "algae_tanks", "wind_turbine", "brass_telescope")),
    },
    "machines": {
        "workshop": (("auto_farm", "smelter", "bubble_lift", "night_light", "vault_door", "piston_gate", "vanishing_bridge", "code_lock", "lamp_board", "trapdoor_pit", "arrow_trap",
                      "melon_machine", "egg_machine", "music_box", "secret_house"), ()),
        "games": (("roller_coaster", "fortune_wheel", "arena", "shooting_range", "firework_show", "magic_hut", "weather_tower", "teleport_tower",
                   "disco_floor", "airlock", "portcullis_tower", "dart_corridor", "launch_pad", "bell_tower"), ("drawbridge",)),
    },
}
for _tab, _themes in THEMES.items():
    ORDER[_tab] = tuple(key for own, _ in _themes.values() for key in own)
SHOWN = {theme: (*own, *guests) for themes in THEMES.values() for theme, (own, guests) in themes.items()}      # what a theme shows
TAB_OF = {theme: tab for tab, themes in THEMES.items() for theme in themes}
GROUPS = tuple(ORDER)
ERAS = ("medieval", "sword", "elves", "dwarves", "clouds", "necropolis", "inferno", "orcs", "marsh", "arabia", "ancient", "orient", "viking", "pirate", "west", "fairy",
        "gothic", "steam", "diesel", "modern", "cyber", "solar", "wasteland", "future",
        "alien", "swarm", "living", "whispers", "spores", "arcane", "dreams", "elements")      # the styles of buildings
TABS = {"buildings": ERAS, **{g: (g,) for g in ("cities", "vehicles", "decor", "machines", "nature", "water", "crops", "animals", "monsters")}}
AGEING = {*ERAS, "cities", "water", "crops", "decor", "monsters"}    # groups that can be overgrown or ruined
WORKING = {*(g for g in GROUPS if g not in ("machines", "vehicles", "animals", "monsters", "nature", "water"))}      # where there may be doors, lamps and gates
STANDING = {g for g in GROUPS if g not in ("cities", "water")}       # may go up into the air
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
    from . import (abyss, adventure, aloft, ancient, animals, arabia, armada, beyond, clouds, contraptions, crops, cyber, decor, deeps, dwarves, east, elves, fields, follies, future, houses,  # noqa: F401
                   inferno, kindred, knights, lairs, machines, marsh, marvels, modern, nature, necropolis, north, orcs, organs, pirates, plots, realms, sites, solar, sorcery, spores,
                   steam, swarm, tales, trades, trinkets, vehicles, visitors, voyages, wasteland, water, west, wilds, wonders)
    from . import cities  # noqa: F401  it needs all the others
    return {key: KINDS[key] for keys in ORDER.values() for key in keys}
