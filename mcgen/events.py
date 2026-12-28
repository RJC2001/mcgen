"""Things that happen to one building: its gate shuts, its lights go out, its walls turn to glass.

A structure may be turned, mirrored or put down twice, so nothing here knows a place in the world.
Every command works on a square around itself, which looks the same whichever way it is turned,
and changes only blocks of one sort, so that the building is all it touches.
"""

from __future__ import annotations

from collections import Counter
from typing import NamedTuple

from . import blocks as B
from .build import Build
from .gadgets import GADGETS, NEAR, PAY, ROCKET, effect, prize, sound
from .kinds import ORDER

GONE = "light[level=0]"                    # can be walked through and keeps the place of a gate that is open


class Fill(NamedTuple):
    """Changes ``old`` into ``new`` between two levels, wherever the command stands."""
    cells: tuple                           # the places it has to reach
    old: str
    new: str

    def at(self, x: int, y: int, z: int) -> str:
        r = max(max(abs(p[0] - x), abs(p[2] - z)) for p in self.cells)
        low, high = min(p[1] for p in self.cells) - y, max(p[1] for p in self.cells) - y
        return f"fill ~-{r} ~{low} ~-{r} ~{r} ~{high} ~{r} {self.new} replace {self.old}"


def _slabs(cells, spot) -> list[tuple]:
    """One command changes at most 32768 blocks: tall buildings go in layers."""
    r = max(max(abs(p[0] - spot[0]), abs(p[2] - spot[2])) for p in cells) + 4         # the commands lie a little aside
    high = max(1, 32768 // (2 * r + 1) ** 2)
    low = min(p[1] for p in cells)
    parts: dict[int, list] = {}
    for p in cells:
        parts.setdefault((p[1] - low) // high, []).append(p)
    return [tuple(v) for _, v in sorted(parts.items())]


def _swap(cells, spot, *ring: str) -> list[Fill]:
    """Each block of the ring but the last turns into the next one, round and round; the last one is free for the moment."""
    *ring, spare = ring
    out = []
    for part in _slabs(cells, spot):
        out.append(Fill(part, ring[0], spare))
        for i in range(len(ring) - 1, 0, -1):
            out.append(Fill(part, ring[i], ring[(i + 1) % len(ring)]))
        out.append(Fill(part, spare, ring[1]))
    return out


def _count(b: Build) -> Counter:
    return Counter(s.name for s in b.cells.values())


def _of(b: Build, name: str) -> list[tuple]:
    return [p for p, s in b.cells.items() if s.name == name]


def _free(b: Build, names, many: int = 1) -> list[str]:
    """Blocks that the building does not use itself."""
    used = _count(b)
    return [n for n in names if n not in used][:many]


# ---------------------------------------------------------------------------
# what happens; each tells the commands for a post at ``spot``, or None if there is nothing to do it with
# ---------------------------------------------------------------------------
def _opening(b: Build) -> list[tuple]:
    """The wide way in: open cells between two walls and under a lintel."""
    if not getattr(b, "entry", None):
        return []
    ex, ez = b.entry
    free = lambda x, y, z: (s := b.get(x, y, z).name) in ("air", "iron_bars", "snow") or s.endswith("_carpet")  # noqa: E731
    for z in range(ez, ez - 9, -1):
        for y0 in (1, 2):
            if not free(ex, y0, z) or not free(ex, y0 + 1, z):
                continue
            x0 = x1 = ex
            while free(x0 - 1, y0 + 1, z) and ex - x0 < 5:
                x0 -= 1
            while free(x1 + 1, y0 + 1, z) and x1 - ex < 5:
                x1 += 1
            if not 1 <= x1 - x0 <= 6 or ex - x0 > 4 or x1 - ex > 4:
                continue
            cells = []
            for x in range(x0, x1 + 1):
                y = y0
                while free(x, y, z) and y < y0 + 8:
                    if b.get(x, y, z).name in ("air", "iron_bars"):
                        cells.append((x, y, z))
                    y += 1
                if y >= y0 + 8 or (x, y, z) not in b.cells:
                    break
            else:
                return cells
    return []


def _gate(b: Build, spot) -> list | None:
    cells = _opening(b)
    bars = _free(b, ("iron_bars", "nether_brick_fence", "dark_oak_fence", "spruce_fence", "warped_fence"))
    if not cells or not bars:
        return None
    for p in cells:
        b.cells[p] = B.parse(GONE)
    return _swap(cells, spot, bars[0], GONE, "light[level=1]") + [sound("block.iron_door.close", .6)]


def _lights(b: Build, spot) -> list | None:
    lamps = [n for n, k in _count(b).most_common() if n in ("sea_lantern", "glowstone", "shroomlight") or n.endswith("_froglight")][:2]
    dark = _free(b, ("black_stained_glass", "gray_stained_glass", "brown_stained_glass", "blue_stained_glass"), len(lamps) + 1)
    if sum(len(_of(b, n)) for n in lamps) < 3 or len(dark) <= len(lamps):
        return None
    return [f for lamp, off in zip(lamps, dark) for f in _swap(_of(b, lamp), spot, lamp, off, dark[-1])] + [sound("block.lever.click", .7)]


def _fire(b: Build, spot) -> list | None:
    out = []
    for name, spare in (("campfire", "soul_campfire"), ("soul_campfire", "campfire")):
        if cells := _of(b, name):
            out += _swap(cells, spot, name + "[lit=true]", name + "[lit=false]", spare + "[lit=false,signal_fire=true]")
    return out + [sound("item.flintandsteel.use")] if out else None


RIPE = {"wheat": 7, "carrots": 7, "potatoes": 7, "beetroots": 3, "nether_wart": 3, "sweet_berry_bush": 3}


def _grow(b: Build, spot) -> list | None:
    crops = [n for n in RIPE if len(_of(b, n)) > 2]
    fills = [Fill(part, n, f"{n}[age={RIPE[n]}]") for n in crops for part in _slabs(_of(b, n), spot)]
    return fills + [sound("item.bone_meal.use")] if crops else None


def _bloom(b: Build, spot) -> list | None:
    leaves = [n for n, k in _count(b).most_common() if n.endswith("_leaves") and k > 4]
    if not leaves:
        return None
    spring = _free(b, ("cherry_leaves", "flowering_azalea_leaves", "pale_oak_leaves"), 2)
    if len(spring) < 2:
        return None
    ring = [n + "[persistent=true]" for n in (leaves[0], *spring)]
    return [Fill(f.cells, f.old.split("[")[0], f.new) for f in _swap(_of(b, leaves[0]), spot, *ring)] + [sound("block.cherry_leaves.place")]


DYES = ("red", "orange", "yellow", "lime", "light_blue", "blue", "purple", "magenta", "pink", "white", "cyan", "green", "brown", "gray", "black", "light_gray")


def _paint(b: Build, spot) -> list | None:
    """The main colour goes round among four."""
    for stuff in ("wool", "concrete", "terracotta"):
        found = [(k, n) for n, k in _count(b).most_common() if n.endswith("_" + stuff) and "glazed" not in n and k >= 12
                 and n[:-len(stuff) - 1] not in ("white", "light_gray", "gray", "black")]
        if found:
            name = found[0][1]
            others = _free(b, [f"{d}_{stuff}" for d in b.rng.sample(DYES[:8], 8)], 3)
            spare = _free(b, [d + "_stained_glass" for d in DYES])
            if len(others) == 3 and spare:
                return _swap(_of(b, name), spot, name, *others, spare[0]) + [sound("item.dye.use")]
    return None


_PLAIN = ("planks", "bricks", "concrete", "terracotta", "quartz_block", "smooth_quartz", "smooth_stone", "sandstone", "cobblestone", "blackstone", "tiles", "purpur_block")


def _xray(b: Build, spot) -> list | None:
    """The commonest wall turns to glass and back; what hangs on it holds on to glass as well."""
    walls = [(k, n) for n, k in _count(b).most_common() if n.endswith(_PLAIN) and B.is_full(n) and "glazed" not in n and n != b.style.ground]
    glass = _free(b, [d + "_stained_glass" for d in ("white", "light_gray", "light_blue", "yellow", "pink")], 2)
    if not walls or walls[0][0] < 40 or len(glass) < 2:
        return None
    return _swap(_of(b, walls[0][1]), spot, walls[0][1], *glass) + [sound("block.amethyst_block.chime")]


def _come(who: str, many: int, noise: str) -> list[str]:
    """Some of a sort, unless there are any about."""
    call = f"summon minecraft:{who} ~ ~4 ~"
    return [f"execute unless entity @e[type=minecraft:{who},distance=..32] run {call}"] + ["?" + call] * (many - 1) + ["?" + sound(noise)]


FOES = {"clouds": "phantom", "marsh": "bogged", "medieval": "pillager", "sword": "vindicator", "elves": "witch", "dwarves": "cave_spider", "necropolis": "skeleton", "inferno": "magma_cube",
        "orcs": "vindicator", "arabia": "husk", "ancient": "husk", "orient": "zombie", "viking": "stray", "pirate": "drowned", "west": "pillager",
        "fairy": "witch", "gothic": "vex", "steam": "silverfish", "diesel": "zombie", "modern": "zombie", "cyber": "endermite", "solar": "slime",
        "wasteland": "husk", "future": "phantom", "alien": "endermite", "swarm": "silverfish", "living": "magma_cube", "whispers": "vex", "spores": "slime", "arcane": "vex",
        "dreams": "phantom", "elements": "blaze", "decor": "skeleton"}
FRIENDS = {"clouds": "allay", "marsh": "frog", "medieval": "villager", "sword": "wolf", "elves": "fox", "dwarves": "goat", "necropolis": "bat", "inferno": "strider", "orcs": "wolf", "arabia": "camel",
           "ancient": "camel", "orient": "fox", "viking": "goat", "pirate": "parrot", "west": "horse",
           "fairy": "rabbit", "gothic": "bat", "steam": "armadillo", "diesel": "cat", "modern": "cat", "cyber": "allay", "solar": "bee",
           "wasteland": "donkey", "future": "allay", "alien": "axolotl", "swarm": "bee", "living": "frog", "whispers": "bat", "spores": "mooshroom", "arcane": "allay",
           "dreams": "sheep", "elements": "fox", "crops": "chicken", "decor": "cat", "nature": "fox"}
LOOT = {"alien": "end_city_treasure", "swarm": "simple_dungeon", "living": "nether_bridge", "whispers": "ancient_city", "spores": "simple_dungeon", "arcane": "stronghold_library", "dreams": "woodland_mansion", "elements": "ruined_portal",
        "clouds": "end_city_treasure", "marsh": "jungle_temple", "pirate": "buried_treasure", "viking": "shipwreck_supply", "west": "abandoned_mineshaft", "gothic": "woodland_mansion", "ancient": "desert_pyramid",
        "fairy": "igloo_chest", "sword": "stronghold_corridor", "wasteland": "simple_dungeon", "dwarves": "abandoned_mineshaft", "necropolis": "ancient_city",
        "inferno": "nether_bridge", "orcs": "pillager_outpost", "arabia": "buried_treasure", "decor": "simple_dungeon", "vehicles": "shipwreck_treasure", "machines": "simple_dungeon"}
FOOD = (("cooked_beef", 5, 4), ("bread", 5, 6), ("cooked_chicken", 5, 5), ("pumpkin_pie", 4, 4), ("cookie", 4, 12), ("cake", 2, 1), ("mushroom_stew", 2, 1), ("honey_bottle", 2, 3))
PUFF = "particle minecraft:%s ~ ~5 ~ %s"


def _group(kind: str) -> str:
    return next(g for g, keys in ORDER.items() if kind in keys)


def _raid(b: Build, spot) -> list:
    return _come(FOES[_group(b.kind)], 4, "event.raid.horn")


def _guests(b: Build, spot) -> list:
    return _come(FRIENDS[_group(b.kind)], 3, "entity.experience_orb.pickup")


def _treasure(b: Build, spot) -> list:
    return [PAY] + [f"?loot spawn ~ ~4 ~ loot minecraft:chests/{LOOT[_group(b.kind)]}"] * 2 + ["?" + sound("block.ender_chest.open")]


def _feast(b: Build, spot) -> list:
    return [PAY, "?" + prize(FOOD), "?" + prize(FOOD), "?" + sound("entity.player.burp")]


def _scare(b: Build, spot) -> list:
    return [f"effect give @a[distance=..16] minecraft:darkness 8 0", "summon minecraft:bat ~ ~4 ~", "summon minecraft:bat ~ ~5 ~", PUFF % ("soul", "3 2 3 0.05 80"),
            sound("entity.ghast.scream", .5), sound("ambient.cave", .8)]


def _salvo(b: Build, spot) -> list:
    return [PUFF % ("explosion", "2 1 2 0 12"), PUFF % ("campfire_signal_smoke", "1.5 1 1.5 0.03 50"), sound("entity.generic.explode", .8), sound("entity.firework_rocket.large_blast", .5),
            ROCKET % ("large_ball", 16733440, 16766720, 5592405)]


def _launch(b: Build, spot) -> list:
    return [effect("levitation", 3, 11), effect("slow_falling", 45), "particle minecraft:flame ~ ~3 ~ 0.6 0.6 0.6 0.08 120", "particle minecraft:campfire_cosy_smoke ~ ~2 ~ 1 0.3 1 0.04 60",
            sound("entity.firework_rocket.launch", .5)]


def _alarm(b: Build, spot) -> list:
    return ["effect give @e[type=!minecraft:player,distance=..32] minecraft:glowing 20 0", sound("block.bell.use", .7), sound("block.bell.resonate"), sound("block.note_block.pling", 2)]


# What is written on the post, a sign, and who makes the commands.
EVENTS: dict[str, tuple] = {
    "gate": ("block.minecraft.iron_door", "\u2195", _gate),
    "lights": ("block.minecraft.light", "\u263c / \u263d", _lights),
    "fire": ("block.minecraft.campfire", "\u2668", _fire),
    "xray": ("block.minecraft.glass", "\u25a0 / \u25a1", _xray),
    "paint": ("item.minecraft.brush", "\u2192", _paint),
    "bloom": ("biome.minecraft.cherry_grove", "\u273f", _bloom),
    "grow": ("item.minecraft.bone_meal", "\u2191", _grow),
    "guests": ("soundCategory.neutral", "\u2665", _guests),
    "raid": ("event.minecraft.raid", "\u2694", _raid),
    "alarm": ("block.minecraft.bell", "!", _alarm),
    "treasure": ("block.minecraft.chest", "1 \u2192 ?", _treasure),
    "feast": ("effect.minecraft.saturation", "1 \u2192 ?", _feast),
    "scare": ("effect.minecraft.darkness", "\u2620", _scare),
    "salvo": ("block.minecraft.tnt", "\u2737", _salvo),
    "launch": ("effect.minecraft.levitation", "\u21d1", _launch),
}

# Which kinds each can happen to.
_PICKED = {
    "raid": [k for g in FOES for k in ORDER[g]],
    "guests": [k for g in FRIENDS for k in ORDER[g]],
    "alarm": "town_hall church castle watchtower gate prison great_wall shogun_castle palisade_fort cannon_fort sheriff bank clock_tower bunker armoured_train hospital "
             "police_car ambulance fire_engine fire_station hacker_den survivor_tower scrap_wall moon_base laboratory reactor lighthouse spawner monastery village_square toll_house keep royal_palace "
             "barracks treasury drawbridge signal_tower war_camp mountain_gate necro_castle infernal_fortress orc_fort border_gate cloud_castle mud_fort "
             "sonar_station star_cruiser portcullis_tower royal_coach",
    "treasure": "castle pyramid sphinx tomb ziggurat step_pyramid longhouse burial_mound drakkar pirate_ship hull_tavern skull_rock cannon_fort crows_nest treasure_dig "
                "bank gold_mine beanstalk dragon_nest haunted_house vampire_castle crypt survivor_tower crashed_plane keep royal_palace treasury dungeon_entrance "
                "hall_of_heroes mountain_gate crystal_mine rune_vault dwarf_king necro_castle mausoleum black_pyramid bone_dragon infernal_fortress lava_altar "
                "orc_fort cyclops_cave sultan_palace genie_lamp cave_of_wonders treasure_hoard key_tent wishing_idol cloud_castle sky_temple titan "
                "hydra serpent_nest frog_idol mud_fort "
                "dragon_rider ghost_ship clay_army giant_skull great_coffin bone_throne giant_crown dart_corridor",
    "feast": "camper hay_cart cottage tavern butcher bakery market roman_villa tea_house longhouse hull_tavern saloon covered_wagon tipi_camp candy_house restaurant cinema noodle_bar "
             "solar_house bus_home fisher farm orchard camp inn manor monastery village_square brewery hunter_lodge royal_palace war_camp tournament elf_house "
             "dwarf_hall orc_hut bazaar caravanserai sultan_palace merchant_wagon refugee_camp lizard_hut witch_cauldron "
             "walking_hut steam_walker paddle_steamer market_cross ice_cream candy_field potion_farm galley",
    "scare": "prison wizard_tower tomb pyramid stone_circle burial_mound skull_rock haunted_house witch_house vampire_castle gothic_cathedral crypt haunted_tree reaper "
             "crashed_plane cave graveyard dungeon_entrance necro_castle lich_tower bone_tower mausoleum black_pyramid soul_altar bone_dragon demon_gate "
             "demon_statue hell_tower imp_burrow cyclops_cave cave_of_wonders monolith gargoyle_tower storm_altar "
             "hydra serpent_nest witch_cauldron boardwalk "
             "ghost_ship walking_hut giant_skull great_coffin spider_web bone_throne raven cursed_mirror giant_pumpkin sculk_garden sculk_rift dart_corridor mandrake_patch pillory",
    "salvo": "castle great_wall pirate_ship cannon_fort great_engine foundry bunker tank armoured_train dud_bomb mech ship volcano geyser "
             "keep trebuchet siege_tower war_camp great_forge hellforge infernal_fortress orc_fort war_drums "
             "galley battering_ram ballista_cart jet_fighter star_fighter star_cruiser star_walker toy_soldier meteor war_trophy",
    "launch": "helicopter aeroplane space_shuttle dragon_nest beanstalk airship biplane wind_turbine sky_car radio_tower hover_house teleporter hangar rocket ufo space_station moon_base balloon floating_island "
              "griffin_tower mage_guild star_axis flying_carpet genie_lamp monolith bone_dragon cloud_castle sky_temple titan pegasus "
              "angel_gate storm_altar "
              "jet_fighter gyrocopter star_fighter star_cruiser space_freighter moon_lander escape_pod hover_bike dragon_rider witch_broom cloud_chariot giant_bee launch_pad airlock",
}
# Those that need a gate, lamps, leaves and the like: the kinds that have them in most biomes and sizes.
_FOUND = {
    "gate": "monastery barn castle gate drawbridge elf_watch elf_gate crystal_mine dwarf_watch dwarf_gate gargoyle_tower sky_spire sky_gate "
            "black_pyramid grave_gate infernal_fortress hell_spire hell_gate orc_fort cyclops_cave orc_watch orc_gate lizard_hut mud_fort "
            "marsh_watch marsh_gate sultan_palace caravanserai sand_spire sand_gate pyramid tomb temple baths colosseum amphitheatre "
            "triumphal_arch shogun_castle zen_garden dragon_gate east_spire east_gate palisade_fort north_watch north_gate north_sled "
            "skull_rock cannon_fort sea_watch sea_gate west_watch west_gate fairy_castle fairy_spire fairy_gate dread_gate steam_spire "
            "steam_gate oil_tower oil_gate neon_relay neon_gate green_tower green_gate scrap_tower scrap_gate star_temple orb_colony star_egg "
            "specimen_dome pod_cluster alien_council clone_lab alien_beacon queen_chamber termite_spire honeycomb_house silk_cocoon "
            "beetle_shell larva_nest swarm_hall jelly_works drone_tower beating_heart giant_eye rib_hall thinking_house cocoon_spine "
            "breathing_house living_hall gland_works throat_tower void_spire thousand_eyes sleeping_god whisper_cathedral cultist_house "
            "cult_hall dream_distillery watcher_tower morel_tower puffball_house bracket_village mycelium_mound spore_chimney toadstool_home "
            "spore_hall spore_brewery toadstool_tower ringed_spire crystal_palace potion_house apprentice_house spell_hall elixir_works "
            "upside_down_house cloud_bed crooked_home lullaby_hall dream_works pillow_tower flame_palace ice_palace wave_house whirlwind_tower "
            "stone_hand storm_spire element_home element_hall element_works element_tower garden border_gate piston_gate arena",
    "lights": "unicorn_glade moon_well living_gate ent great_forge rune_vault stone_golem titan angel_gate storm_altar necro_castle lich_tower "
            "black_pyramid infernal_fortress hell_tower demon_gate hellforge imp_burrow hydra witch_cauldron cave_of_wonders rune_stones "
            "haunted_tree clockwork_spider shop cinema neon_tower megablock noodle_bar arcade hacker_den hologram sky_car neon_home neon_hall "
            "neon_shop neon_relay neon_gate neon_bridge neon_tram solar_house algae_tanks solar_flower capsule_house hover_house rover "
            "moon_base laboratory reactor energy_tower teleporter hangar rocket ufo space_station mech star_temple tripod hanging_pyramid "
            "orb_colony star_egg specimen_dome pod_cluster alien_council clone_lab alien_beacon alien_gate alien_bridge alien_bazaar "
            "alien_reliquary queen_chamber termite_spire honeycomb_house paper_nest silk_cocoon ant_city beetle_shell larva_nest swarm_hall "
            "jelly_works drone_tower swarm_gate swarm_bridge nectar_fair pheromone_shrine beating_heart giant_eye rib_hall maw_gate "
            "thinking_house hungry_stomach cocoon_spine breathing_house living_hall gland_works throat_tower bone_gate sinew_bridge tissue_fair "
            "pulse_shrine tentacle_temple void_spire thousand_eyes sleeping_god whisper_cathedral rift_house chained_orb cultist_house "
            "cult_hall dream_distillery watcher_tower whisper_gate tentacle_bridge forbidden_fair whisper_altar toadstool_palace puffball_house "
            "mycelium_mound spore_chimney toadstool_home spore_hall spore_brewery toadstool_tower spore_gate spore_bridge spore_fair "
            "spore_shrine ringed_spire flying_academy crystal_palace summoning_circle frozen_fall potion_house apprentice_house spell_hall "
            "elixir_works arcane_gate arcane_bridge scroll_fair mana_well endless_stairs tilted_cube moon_house doors_to_nowhere crooked_home "
            "lullaby_hall dream_works pillow_tower dream_gate dream_bridge wish_fair moon_shrine flame_palace ice_palace wave_house storm_spire "
            "sun_temple element_home element_hall element_works element_tower element_gate element_bridge element_fair element_shrine taxi "
            "police_car ambulance fire_engine monster_truck nether_garden vertical_farm cave volcano maze carousel border_gate monolith "
            "learning_stone knowledge_tree youth_fountain star_axis fortune_wheel",
    "fire": "cottage tavern blacksmith butcher bakery inn bathhouse brewery pottery tannery hunter_lodge charcoal_burner alchemist armoury "
            "war_camp hall_of_heroes elf_bowyer dwarf_hall mountain_gate great_forge rune_vault dwarf_king dwarf_mint dwarf_train sky_forge "
            "mausoleum grave_shop imp_burrow hell_shop orc_fort orc_hut cyclops_cave orc_totem orc_smith mud_fort witch_cauldron marsh_shop "
            "sand_shop temple east_shop longhouse palisade_fort rune_stones north_smith skull_rock sea_shop covered_wagon tipi_camp west_shop "
            "west_train teapot_house fairy_shop witch_house vampire_castle crypt dread_lab inventor_house steam_factory great_engine "
            "clockwork_spider steam_home steam_hall steam_shop steam_spire steam_gate steam_train foundry tank armoured_train oil_home oil_hall "
            "oil_shop oil_tower oil_gate factory neon_shop green_shop scrap_shelter bus_home scrap_wall crashed_plane broken_highway scrap_shop "
            "reactor sun_temple camper ferry houseboat apiary hot_springs geyser camp balloon train refugee_camp",
    "xray": "cottage tavern town_hall church library market warehouse blacksmith mason tailor butcher bakery mill stable cartographer inn manor "
            "guildhall monastery village_square bathhouse barn granary dovecote sawmill brewery pottery tannery hunter_lodge toll_house castle "
            "watchtower gate prison wizard_tower alchemist tree_house keep royal_palace barracks archery_range armoury treasury mage_guild "
            "griffin_tower drawbridge signal_tower tournament siege_tower dungeon_entrance hall_of_heroes elf_house elf_tower elf_palace "
            "unicorn_glade moon_well elf_home elf_council elf_bowyer elf_fair elf_watch elf_gate elf_bridge elf_airship dwarf_hall "
            "mountain_gate great_forge crystal_mine rune_vault dwarf_king stone_golem dwarf_home dwarf_throne dwarf_mint dwarf_watch dwarf_gate "
            "dwarf_bridge dwarf_train cloud_castle sky_temple gargoyle_tower titan pegasus angel_gate sky_home sky_hall sky_forge sky_fair "
            "sky_spire sky_gate sky_bridge sky_ship necro_castle lich_tower bone_tower mausoleum black_pyramid soul_altar grave_home grave_hall "
            "grave_shop grave_fair grave_spire grave_gate grave_bridge grave_hearse infernal_fortress hell_tower demon_gate hellforge "
            "lava_altar imp_burrow demon_statue hell_home hell_hall hell_shop hell_fair hell_spire hell_gate hell_bridge hell_beast "
            "cyclops_cave fighting_pit war_drums orc_totem orc_home orc_hall orc_smith orc_fair orc_watch orc_gate orc_bridge orc_mammoth "
            "lizard_hut mud_fort hydra serpent_nest frog_idol witch_cauldron marsh_home marsh_hall marsh_shop marsh_fair marsh_watch marsh_gate "
            "marsh_bridge marsh_turtle sultan_palace minaret bazaar caravanserai flying_carpet genie_lamp cave_of_wonders sand_home sand_hall "
            "sand_shop sand_fair sand_spire sand_gate sand_bridge sand_litter pyramid sphinx obelisk tomb ziggurat step_pyramid temple "
            "roman_villa baths colosseum amphitheatre triumphal_arch aqueduct great_wall pagoda shrine tea_house dojo shogun_castle zen_garden "
            "dragon_gate east_home east_hall east_shop east_fair east_spire east_gate east_bridge east_junk longhouse stave_church turf_house "
            "palisade_fort burial_mound north_home north_hall north_smith north_fair north_watch north_gate north_bridge north_sled pirate_ship "
            "hull_tavern skull_rock cannon_fort crows_nest kraken sea_home sea_hall sea_shop sea_fair sea_watch sea_gate sea_bridge sea_sloop "
            "saloon sheriff bank gold_mine water_tank west_home west_hall west_shop west_fair west_watch west_gate west_bridge west_train "
            "mushroom_house candy_house teapot_house boot_house fairy_castle beanstalk dragon_nest fairy_home fairy_hall fairy_shop fairy_spire "
            "fairy_gate fairy_bridge fairy_coach haunted_house witch_house vampire_castle gothic_cathedral crypt reaper dread_home dread_hall "
            "dread_lab dread_fair dread_spire dread_gate dread_bridge dread_coach inventor_house steam_factory brass_telescope steam_home "
            "steam_hall steam_shop steam_spire steam_gate steam_bridge deco_tower foundry bunker oil_derrick tank biplane armoured_train "
            "oil_home oil_hall oil_shop oil_tower oil_gate oil_bridge oil_zeppelin modern_house apartments skyscraper shop restaurant school "
            "hospital fire_station gas_station factory train_station cinema swimming_pool radio_tower crane neon_tower megablock noodle_bar "
            "arcade hacker_den hologram sky_car neon_home neon_hall neon_shop neon_fair neon_relay neon_gate neon_bridge neon_tram "
            "vertical_forest solar_house hanging_gardens algae_tanks wind_turbine solar_flower living_bridge green_home green_hall green_shop "
            "green_fair green_tower green_gate green_bridge green_train bus_home crashed_plane broken_highway dud_bomb scrap_home scrap_hall "
            "scrap_shop scrap_tower scrap_gate scrap_bridge scrap_buggy capsule_house hover_house rover habitat_dome moon_base laboratory "
            "reactor energy_tower observatory teleporter hangar rocket ufo space_station mech star_temple tripod hanging_pyramid orb_colony "
            "gate_of_stars specimen_dome pod_cluster alien_council clone_lab alien_beacon alien_gate alien_bridge alien_bazaar alien_reliquary "
            "queen_chamber termite_spire honeycomb_house paper_nest silk_cocoon ant_city beetle_shell larva_nest swarm_hall jelly_works "
            "drone_tower swarm_gate swarm_bridge nectar_fair pheromone_shrine beating_heart giant_eye rib_hall maw_gate thinking_house "
            "hungry_stomach cocoon_spine breathing_house living_hall gland_works throat_tower bone_gate sinew_bridge tissue_fair pulse_shrine "
            "tentacle_temple void_spire thousand_eyes sleeping_god whisper_cathedral rift_house chained_orb cultist_house cult_hall "
            "dream_distillery watcher_tower whisper_gate tentacle_bridge forbidden_fair whisper_altar toadstool_palace morel_tower "
            "puffball_house bracket_village mycelium_mound spore_chimney myconid toadstool_home spore_hall toadstool_tower spore_gate "
            "spore_bridge spore_fair spore_shrine ringed_spire flying_academy tower_of_books summoning_circle frozen_fall potion_house "
            "apprentice_house spell_hall elixir_works arcane_gate arcane_bridge scroll_fair mana_well upside_down_house endless_stairs "
            "tilted_cube moon_house doors_to_nowhere cloud_bed sky_fish crooked_home lullaby_hall dream_works pillow_tower dream_gate "
            "dream_bridge wish_fair moon_shrine flame_palace ice_palace wave_house whirlwind_tower stone_hand storm_spire sun_temple "
            "element_home element_hall element_works element_tower element_gate element_bridge element_fair element_shrine fisher stilt_house "
            "water_mill lighthouse ship yacht oil_rig submarine",
    "paint": "barn tournament war_camp siege_tower unicorn_glade moon_well elf_fair elf_airship mountain_gate dwarf_king dwarf_fair sky_fair "
            "sky_ship grave_fair demon_statue hell_fair orc_fort orc_hut fighting_pit war_drums orc_totem orc_home orc_hall orc_smith orc_fair "
            "orc_watch orc_gate hydra serpent_nest frog_idol witch_cauldron marsh_fair marsh_turtle sultan_palace minaret bazaar caravanserai "
            "flying_carpet genie_lamp cave_of_wonders sand_home sand_hall sand_shop sand_fair sand_spire sand_gate sand_litter ziggurat "
            "roman_villa baths great_wall dojo east_fair east_junk north_fair north_sled kraken sea_fair sea_sloop tipi_camp west_fair "
            "west_bridge candy_house teapot_house boot_house fairy_castle beanstalk dragon_nest fairy_home fairy_hall fairy_shop fairy_fair "
            "fairy_spire fairy_gate fairy_coach witch_house dread_fair airship steam_fair oil_derrick tank biplane oil_fair oil_zeppelin "
            "modern_house apartments shop restaurant school hospital fire_station gas_station train_station cinema swimming_pool radio_tower "
            "crane neon_tower megablock noodle_bar arcade hacker_den sky_car neon_home neon_hall neon_fair neon_relay neon_gate solar_flower "
            "green_fair scrap_shelter bus_home scrap_wall crashed_plane broken_highway dud_bomb scrap_home scrap_hall scrap_shop scrap_fair "
            "scrap_tower scrap_gate scrap_buggy rover reactor rocket mech tripod gate_of_stars alien_bridge alien_bazaar queen_chamber "
            "termite_spire honeycomb_house paper_nest ant_city beetle_shell swarm_hall swarm_gate swarm_bridge nectar_fair beating_heart "
            "giant_eye rib_hall maw_gate thinking_house hungry_stomach cocoon_spine breathing_house living_hall gland_works throat_tower "
            "bone_gate sinew_bridge tissue_fair pulse_shrine tentacle_temple forbidden_fair morel_tower bracket_village spore_chimney "
            "toadstool_home spore_hall spore_fair ringed_spire tower_of_books summoning_circle potion_house scroll_fair endless_stairs "
            "tilted_cube moon_house doors_to_nowhere cloud_bed sky_fish crooked_home lullaby_hall dream_works pillow_tower dream_gate "
            "dream_bridge wish_fair moon_shrine flame_palace wave_house storm_spire sun_temple element_bridge element_fair car taxi police_car "
            "ambulance fire_engine bus camper truck excavator tractor race_car monster_truck motorcycle bicycle helicopter aeroplane sailboat "
            "motorboat ferry locomotive lighthouse buoy yacht whale sea_turtle oil_rig submarine pumpkin_patch orchard vineyard "
            "giant_vegetables termite_mounds geyser camp giant_item playground carousel balloon train snowman open_book merchant_wagon "
            "refugee_camp key_tent border_gate youth_fountain shooting_range",
    "bloom": "bakery manor guildhall monastery village_square bathhouse barn granary dovecote sawmill brewery tannery hunter_lodge "
            "charcoal_burner watchtower wizard_tower tree_house royal_palace archery_range griffin_tower signal_tower war_camp dungeon_entrance "
            "hall_of_heroes elf_house elf_tower elf_palace unicorn_glade moon_well living_gate ent elf_home elf_council elf_bowyer elf_watch "
            "elf_gate dwarf_gate grave_gate hell_gate orc_hut wolf_den cyclops_cave war_drums orc_totem orc_gate lizard_hut mud_fort boardwalk "
            "hydra serpent_nest frog_idol witch_cauldron marsh_gate sultan_palace caravanserai sand_gate ziggurat shrine tea_house dojo "
            "zen_garden dragon_gate east_home east_spire east_gate longhouse stave_church rune_stones north_home north_watch north_gate "
            "hull_tavern cannon_fort crows_nest treasure_dig sea_home sea_gate saloon sheriff gold_mine water_tank covered_wagon tipi_camp "
            "west_gate mushroom_house candy_house teapot_house boot_house fairy_castle beanstalk fairy_home fairy_spire fairy_gate "
            "haunted_house witch_house vampire_castle dread_gate inventor_house steam_gate oil_gate modern_house apartments restaurant school "
            "hospital neon_gate vertical_forest solar_house hanging_gardens algae_tanks wind_turbine solar_flower living_bridge green_home "
            "green_hall green_shop green_tower green_gate scrap_home scrap_gate habitat_dome water_mill orchard vineyard cocoa_farm apiary "
            "tea_garden great_tree grove fallen_tree baobab pond stream waterfall bog oasis island hill canyon garden maze signpost swan_pond "
            "topiary playground merchant_wagon refugee_camp knowledge_tree lantern_tree",
    "grow": "alchemist solar_house habitat_dome farm berry_field terraces hay_field nether_garden herb_garden greenhouse vertical_farm",
}
FITS: dict[str, frozenset] = {k: frozenset(v.split() if isinstance(v, str) else v) for k, v in {**_PICKED, **_FOUND}.items()}
